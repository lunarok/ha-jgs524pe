"""A fake JGS524PE web interface, close to firmware 2.6.0.43, for the tests."""

from __future__ import annotations

from dataclasses import dataclass, field
import secrets

from aiohttp import web

from custom_components.jgs524pe.api import hash_password

PASSWORD = "test-password"
MAC = "00:00:5E:00:53:01"
HOST_IP = "192.0.2.10"
COOKIE = "SID"


def _port(number: int) -> dict:
    return {
        "label": "",
        "link": number in (1, 2, 3, 24),
        "setting": "Auto",
        "speed": {1: "1000M", 2: "100M", 3: "1000M", 24: "1000M"}.get(
            number, "No Speed"
        ),
        "rx": number * 1_000_000,
        "tx": number * 2_000_000,
        "crc": 3 if number == 2 else 0,
    }


@dataclass
class FakeSwitch:
    """State of the fake switch."""

    model: str = "JGS524PE"
    mac: str = MAC
    password: str = PASSWORD
    ports: dict[int, dict] = field(
        default_factory=lambda: {n: _port(n) for n in range(1, 25)}
    )
    sessions: set[str] = field(default_factory=set)
    busy: bool = False
    ignore_commands: bool = False
    logins: int = 0
    logouts: int = 0
    commands: list[list[tuple[str, str]]] = field(default_factory=list)
    rand: str = field(default_factory=lambda: secrets.token_hex(4))

    def app(self) -> web.Application:
        """Build the web application."""
        app = web.Application()
        app.router.add_post("/login.htm", self._login)
        app.router.add_post("/index.htm", self._logout)
        app.router.add_get("/config/status_switch_info.htm", self._info)
        app.router.add_get("/config/status_status.htm", self._status)
        app.router.add_post("/config/status_status.htm", self._set_status)
        app.router.add_get("/config/monitoring_port_statistics.htm", self._statistics)
        return app

    def _authorized(self, request: web.Request) -> bool:
        return request.cookies.get(COOKIE) in self.sessions

    def _page(self, script: str) -> web.Response:
        body = (
            "<html><head><script>\n"
            f"{script}\n"
            "</script></head><body><form>"
            f"<input type=hidden name='secureRand' id='secureRand' value='{self.rand}'>"
            "</form></body></html>"
        )
        return web.Response(text=body, content_type="text/html")

    def _login_page(self) -> web.Response:
        return web.Response(
            text="<html><body><form name='login'>pwdLogin</form></body></html>",
            content_type="text/html",
        )

    async def _login(self, request: web.Request) -> web.Response:
        form = await request.post()
        self.logins += 1
        if self.busy or form.get("password") != hash_password(self.password):
            return self._login_page()
        sid = secrets.token_hex(8)
        self.sessions = {sid}  # one admin session at a time
        response = web.Response(status=302, headers={"Location": "/index.htm"})
        response.set_cookie(COOKIE, sid)
        return response

    async def _logout(self, request: web.Request) -> web.Response:
        form = await request.post()
        if self._authorized(request) and form.get("secureRand") == self.rand:
            self.sessions.discard(request.cookies[COOKIE])
            self.logouts += 1
        return self._login_page()

    async def _info(self, request: web.Request) -> web.Response:
        if not self._authorized(request):
            return self._login_page()
        fields = [
            self.model,
            "Office switch",
            self.mac,
            "V2.6.0.43",
            "Disable",
            HOST_IP,
            "255.255.255.0",
            "192.0.2.1",
            "4XX0000000001",
        ]
        return self._page(f"sysGeneInfor = '{'?'.join(fields)}';")

    async def _status(self, request: web.Request) -> web.Response:
        if not self._authorized(request):
            return self._login_page()
        lines = []
        for index, (number, port) in enumerate(sorted(self.ports.items())):
            link = "Up" if port["link"] and port["setting"] != "Disable" else "Down"
            speed = port["speed"] if link == "Up" else "No Speed"
            fields = [
                str(number),
                port["label"],
                link,
                port["setting"],
                speed,
                "Disable",
            ]
            lines.append(f"portConfigEntry[{index}] = '{'?'.join(fields)}';")
        return self._page("\n".join(lines))

    async def _set_status(self, request: web.Request) -> web.Response:
        if not self._authorized(request):
            return self._login_page()
        form = await request.post()
        items = [(key, str(value)) for key, value in form.items()]
        self.commands.append(items)
        if form.get("secureRand") != self.rand or self.ignore_commands:
            return await self._status(request)
        setting = {"0": "Disable", "1": "Auto"}[str(form["speed"])]
        for value in form.getall("port"):
            self.ports[int(value)]["setting"] = setting
        return await self._status(request)

    async def _statistics(self, request: web.Request) -> web.Response:
        if not self._authorized(request):
            return self._login_page()
        lines = [
            f"StatisticsEntry[{index}] = '{number}?{port['rx']}?{port['tx']}?{port['crc']}';"
            for index, (number, port) in enumerate(sorted(self.ports.items()))
        ]
        return self._page("\n".join(lines))
