"""Async client for the web interface of the Netgear JGS524PE switch.

The switch (firmware 2.6.0.43) only speaks HTTP and returns its data in
JavaScript variables, so parsing does not depend on the interface language.
It accepts one admin session at a time: every access goes through one lock,
logs in, reads or writes, and always logs out.

After a refused login, the client backs off for one hour so that the switch
does not lock the account.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
import hashlib
import hmac
import logging
import re
import time
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)

HMAC_KEY = b"YOU_CAN_NOT_PASS"
HASH_BLOCK_SIZE = 2048

PAGE_INFO = "/config/status_switch_info.htm"
PAGE_STATUS = "/config/status_status.htm"
PAGE_STATISTICS = "/config/monitoring_port_statistics.htm"
PAGE_LOGIN = "/login.htm"
PAGE_LOGOUT = "/index.htm"

DEFAULT_TIMEOUT = 10.0
LOGIN_BACKOFF = 3600.0
RETRY_DELAY = 3.0
COMMAND_SETTLE_DELAY = 2.0

SETTING_AUTO = "Auto"
SETTING_DISABLE = "Disable"
SPEED_DISABLE = "0"
SPEED_AUTO = "1"

_RE_INFO = re.compile(r"sysGeneInfor\s*=\s*'([^']*)'")
_RE_PORT = re.compile(r"portConfigEntry\[\d+\]\s*=\s*'([^']*)'")
_RE_STAT = re.compile(r"StatisticsEntry\[\d+\]\s*=\s*'([^']*)'")
_RE_RAND = re.compile(r"secureRand\D{0,40}?([0-9A-Fa-f]{8})")
_RE_SPEED = re.compile(r"^(\d+)\s*M", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class ModelSpec:
    """What the client knows about a supported model."""

    ports: int
    poe_ports: tuple[int, ...]


SUPPORTED_MODELS: dict[str, ModelSpec] = {
    "JGS524PE": ModelSpec(ports=24, poe_ports=tuple(range(1, 13))),
}


class JGS524PEError(Exception):
    """Base error of the client."""


class CannotConnect(JGS524PEError):
    """The switch does not answer."""


class InvalidAuth(JGS524PEError):
    """The switch refused the login (wrong password or another admin session)."""


class LoginBackoff(JGS524PEError):
    """The client waits after a refused login before trying again."""

    def __init__(self, until: float) -> None:
        """Remember when the pause ends (time.time() based)."""
        super().__init__(f"Login paused until {until:.0f}")
        self.until = until


class UnsupportedModel(JGS524PEError):
    """The switch is not a supported model."""

    def __init__(self, model: str) -> None:
        """Remember the model name."""
        super().__init__(f"Unsupported model: {model}")
        self.model = model


class InvalidResponse(JGS524PEError):
    """A page does not have the expected format."""


class CommandFailed(JGS524PEError):
    """The switch did not apply a command."""


@dataclass(frozen=True, slots=True)
class SwitchInfo:
    """General information of the switch."""

    model: str
    name: str
    mac: str
    firmware: str
    dhcp: str
    ip: str
    netmask: str
    gateway: str
    serial: str


@dataclass(frozen=True, slots=True)
class PortStatus:
    """Link and configuration of one port."""

    port: int
    label: str
    link: bool
    setting: str
    speed: int
    flow_control: str

    @property
    def enabled(self) -> bool:
        """Tell whether the port is not disabled."""
        return self.setting != SETTING_DISABLE


@dataclass(frozen=True, slots=True)
class PortStatistics:
    """Counters of one port."""

    port: int
    rx_bytes: int
    tx_bytes: int
    crc_errors: int


@dataclass(slots=True)
class SwitchData:
    """One reading of the switch."""

    info: SwitchInfo
    ports: dict[int, PortStatus]
    statistics: dict[int, PortStatistics]
    timestamp: float = field(default_factory=time.time)


@dataclass(frozen=True, slots=True)
class PortRates:
    """Traffic of one port between two readings, in Mbit/s."""

    rx_mbps: float | None
    tx_mbps: float | None

    @property
    def total_mbps(self) -> float | None:
        """Received plus sent."""
        if self.rx_mbps is None or self.tx_mbps is None:
            return None
        return round(self.rx_mbps + self.tx_mbps, 3)


def link_degraded(status: PortStatus, expected_speed: int) -> bool:
    """Tell whether an enabled port links slower than expected, or not at all.

    A disabled port is never degraded: it was turned off on purpose.
    """
    if not status.enabled:
        return False
    return not status.link or status.speed < expected_speed


def hash_password(password: str) -> str:
    """Hash the password like the JavaScript of login.htm.

    HMAC-MD5 keyed with YOU_CAN_NOT_PASS over a 2048-byte block made of the
    password repeated, each copy followed by a NUL, padded with NULs.
    """
    chunk = password + "\0"
    repeat = HASH_BLOCK_SIZE // len(chunk)
    block = chunk * repeat
    block += "\0" * (HASH_BLOCK_SIZE - len(block))
    return hmac.new(HMAC_KEY, block.encode(), hashlib.md5).hexdigest()


def check_model(info: SwitchInfo) -> ModelSpec:
    """Return the spec of a supported model, or raise UnsupportedModel."""
    spec = SUPPORTED_MODELS.get(info.model.strip().upper())
    if spec is None:
        raise UnsupportedModel(info.model)
    return spec


def _to_int(value: str) -> int:
    value = value.strip()
    return int(value) if value.isdigit() else 0


def parse_info(text: str) -> SwitchInfo:
    """Parse sysGeneInfor of status_switch_info.htm."""
    match = _RE_INFO.search(text)
    if not match:
        raise InvalidResponse("sysGeneInfor not found")
    fields = (match.group(1).split("?") + [""] * 9)[:9]
    return SwitchInfo(*(value.strip() for value in fields))


def parse_ports(text: str) -> dict[int, PortStatus]:
    """Parse the portConfigEntry lines of status_status.htm."""
    ports: dict[int, PortStatus] = {}
    for raw in _RE_PORT.findall(text):
        fields = (raw.split("?") + [""] * 6)[:6]
        if not fields[0].strip().isdigit():
            continue
        number = int(fields[0])
        speed = _RE_SPEED.match(fields[4].strip())
        ports[number] = PortStatus(
            port=number,
            label=fields[1].strip(),
            link=fields[2].strip().lower() == "up",
            setting=fields[3].strip(),
            speed=int(speed.group(1)) if speed else 0,
            flow_control=fields[5].strip(),
        )
    if not ports:
        raise InvalidResponse("portConfigEntry not found")
    return ports


def parse_statistics(text: str) -> dict[int, PortStatistics]:
    """Parse the StatisticsEntry lines of monitoring_port_statistics.htm."""
    stats: dict[int, PortStatistics] = {}
    for raw in _RE_STAT.findall(text):
        fields = (raw.split("?") + ["0"] * 4)[:4]
        if not fields[0].strip().isdigit():
            continue
        number = int(fields[0])
        stats[number] = PortStatistics(
            port=number,
            rx_bytes=_to_int(fields[1]),
            tx_bytes=_to_int(fields[2]),
            crc_errors=_to_int(fields[3]),
        )
    if not stats:
        raise InvalidResponse("StatisticsEntry not found")
    return stats


def parse_secure_rand(text: str) -> str | None:
    """Return the secureRand token of a page."""
    match = _RE_RAND.search(text)
    return match.group(1) if match else None


def compute_rates(
    previous: SwitchData | None, current: SwitchData
) -> dict[int, PortRates]:
    """Compute the traffic of each port between two readings.

    A port has no rate on the first reading, or when a counter went down
    (switch restarted or counters cleared).
    """
    rates: dict[int, PortRates] = {}
    elapsed = current.timestamp - previous.timestamp if previous else 0.0
    for number, stat in current.statistics.items():
        before = previous.statistics.get(number) if previous else None
        if (
            before is None
            or elapsed <= 0
            or stat.rx_bytes < before.rx_bytes
            or stat.tx_bytes < before.tx_bytes
        ):
            rates[number] = PortRates(None, None)
            continue
        rates[number] = PortRates(
            rx_mbps=round((stat.rx_bytes - before.rx_bytes) * 8 / elapsed / 1e6, 3),
            tx_mbps=round((stat.tx_bytes - before.tx_bytes) * 8 / elapsed / 1e6, 3),
        )
    return rates


class JGS524PEClient:
    """Talk to one switch, one session at a time."""

    def __init__(  # noqa: PLR0913
        self,
        host: str,
        password: str,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        session_factory: Callable[[], aiohttp.ClientSession] | None = None,
        clock: Callable[[], float] | None = None,
        retry_delay: float | None = None,
        settle_delay: float | None = None,
    ) -> None:
        """Create the client; nothing is sent until a method is called."""
        self.host = host
        self._password = password
        self._timeout = aiohttp.ClientTimeout(total=timeout)
        self._session_factory = session_factory or _new_session
        self._clock = clock or _now
        self._retry_delay = RETRY_DELAY if retry_delay is None else retry_delay
        self._settle_delay = (
            COMMAND_SETTLE_DELAY if settle_delay is None else settle_delay
        )
        self._lock = asyncio.Lock()
        self.backoff_until: float | None = None

    @property
    def base_url(self) -> str:
        """Root URL of the web interface."""
        return f"http://{self.host}"

    def clear_backoff(self) -> None:
        """Allow a login now (after the user changed the password)."""
        self.backoff_until = None

    async def async_get_info(self) -> SwitchInfo:
        """Log in, read the switch information and log out."""
        async with self._admin_session() as session:
            text = await session.read(PAGE_INFO, _RE_INFO)
            return parse_info(text)

    async def async_get_data(self) -> SwitchData:
        """Log in, read the three pages and log out."""
        async with self._admin_session() as session:
            info = parse_info(await session.read(PAGE_INFO, _RE_INFO))
            ports = parse_ports(await session.read(PAGE_STATUS, _RE_PORT))
            stats = parse_statistics(await session.read(PAGE_STATISTICS, _RE_STAT))
            return SwitchData(info, ports, stats, timestamp=self._clock())

    async def async_set_ports_enabled(
        self, ports: Iterable[int], enabled: bool
    ) -> dict[int, PortStatus]:
        """Enable (Auto) or disable ports in one request, then check the result.

        Returns the port status read back from the switch.
        """
        numbers = sorted(set(ports))
        if not numbers:
            raise ValueError("No port given")
        expected = SETTING_AUTO if enabled else SETTING_DISABLE
        async with self._admin_session() as session:
            await session.read(PAGE_STATUS, _RE_PORT)
            form: list[tuple[str, str]] = [
                ("submitId", "sysStatus"),
                ("secureRand", session.secure_rand or ""),
                ("speed", SPEED_AUTO if enabled else SPEED_DISABLE),
                ("flow", "255"),
                ("description", ""),
            ]
            form += [("port", str(number)) for number in numbers]
            form.append(("submitEnd", ""))
            await session.post(PAGE_STATUS, form)
            if self._settle_delay:
                await asyncio.sleep(self._settle_delay)
            status = parse_ports(await session.read(PAGE_STATUS, _RE_PORT))
        wrong = [n for n in numbers if n not in status or status[n].setting != expected]
        if wrong:
            raise CommandFailed(
                f"Ports {', '.join(map(str, wrong))} are not set to {expected}"
            )
        return status

    def _admin_session(self) -> _AdminSession:
        return _AdminSession(self)


def _now() -> float:
    return time.time()


def _new_session() -> aiohttp.ClientSession:
    # unsafe=True: the switch is reached by IP address and its cookie must be kept.
    return aiohttp.ClientSession(
        cookie_jar=aiohttp.CookieJar(unsafe=True),
        headers={"Connection": "close"},
    )


class _AdminSession:
    """One admin session: lock, login, requests, logout."""

    def __init__(self, client: JGS524PEClient) -> None:
        self._client = client
        self._http: aiohttp.ClientSession | None = None
        self.secure_rand: str | None = None

    async def __aenter__(self) -> _AdminSession:
        client = self._client
        await client._lock.acquire()
        try:
            now = client._clock()
            if client.backoff_until is not None and now < client.backoff_until:
                raise LoginBackoff(client.backoff_until)
            client.backoff_until = None
            self._http = client._session_factory()
            await self._login()
        except BaseException:
            await self._close()
            client._lock.release()
            raise
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        try:
            if self.secure_rand:
                try:
                    await self.post(
                        PAGE_LOGOUT,
                        [
                            ("submitId", "logoutBtn"),
                            ("secureRand", self.secure_rand),
                            ("submitEnd", ""),
                        ],
                    )
                except JGS524PEError as err:
                    _LOGGER.debug("Logout failed: %s", err)
        finally:
            await self._close()
            self._client._lock.release()

    async def _close(self) -> None:
        if self._http is not None:
            await self._http.close()
            self._http = None

    async def _login(self) -> None:
        client = self._client
        data = [
            ("submitId", "pwdLogin"),
            ("password", hash_password(client._password)),
            ("submitEnd", ""),
        ]
        await self.post(PAGE_LOGIN, data)

    async def read(self, path: str, expected: re.Pattern[str]) -> str:
        """Read a protected page; log in again once if the session was refused."""
        text = await self._get(path)
        if not expected.search(text):
            _LOGGER.debug("Page %s refused, logging in again", path)
            if self._client._retry_delay:
                await asyncio.sleep(self._client._retry_delay)
            await self._login()
            text = await self._get(path)
            if not expected.search(text):
                client = self._client
                client.backoff_until = client._clock() + LOGIN_BACKOFF
                raise InvalidAuth("The switch refused the admin session")
        self.secure_rand = parse_secure_rand(text) or self.secure_rand
        return text

    async def _get(self, path: str) -> str:
        return await self._request("GET", path)

    async def post(self, path: str, data: list[tuple[str, str]]) -> str:
        """Send a form."""
        return await self._request("POST", path, data)

    async def _request(
        self, method: str, path: str, data: list[tuple[str, str]] | None = None
    ) -> str:
        assert self._http is not None
        kwargs: dict[str, Any] = {
            "timeout": self._client._timeout,
            "allow_redirects": False,
        }
        if data is not None:
            kwargs["data"] = data
        try:
            async with self._http.request(
                method, f"{self._client.base_url}{path}", **kwargs
            ) as response:
                return await response.text(errors="replace")
        except (TimeoutError, aiohttp.ClientError) as err:
            raise CannotConnect(f"{method} {path}: {type(err).__name__}") from err
