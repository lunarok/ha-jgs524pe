"""Tests for the async client of the switch."""

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass

from aiohttp.test_utils import TestServer
import pytest

from custom_components.jgs524pe.api import (
    LOGIN_BACKOFF,
    CannotConnect,
    CommandFailed,
    InvalidAuth,
    InvalidResponse,
    JGS524PEClient,
    LoginBackoff,
    PortStatistics,
    SwitchData,
    UnsupportedModel,
    check_model,
    compute_rates,
    hash_password,
    parse_info,
    parse_ports,
    parse_secure_rand,
    parse_statistics,
)

from .fake_switch import MAC, PASSWORD, FakeSwitch

# The client talks to a fake switch served on localhost.
pytestmark = pytest.mark.usefixtures("socket_enabled")


@dataclass
class Clock:
    """A clock the tests can move."""

    now: float = 1_000_000.0

    def __call__(self) -> float:
        """Return the current time."""
        return self.now


@pytest.fixture
def fake() -> FakeSwitch:
    """Return the fake switch."""
    return FakeSwitch()


@pytest.fixture
async def server(fake: FakeSwitch) -> AsyncIterator[TestServer]:
    """Serve the fake switch on localhost."""
    async with TestServer(fake.app()) as test_server:
        yield test_server


@pytest.fixture
def clock() -> Clock:
    """Return a controllable clock."""
    return Clock()


def _client(server: TestServer, clock: Clock, password: str = PASSWORD):
    return JGS524PEClient(
        f"{server.host}:{server.port}",
        password,
        clock=clock,
        retry_delay=0,
        settle_delay=0,
    )


def test_hash_password_matches_login_page() -> None:
    """Same hash as the JavaScript of login.htm (and the original script)."""
    # Reference built the way the original script did it, byte by byte.
    password = "secret"
    block, size = "", 0
    while size <= 2048 - (len(password) + 1):
        block += password + "\0"
        size += len(password) + 1
    block += "\0" * (2048 - size)
    import hashlib  # noqa: PLC0415
    import hmac  # noqa: PLC0415

    expected = hmac.new(b"YOU_CAN_NOT_PASS", block.encode(), hashlib.md5).hexdigest()
    assert hash_password(password) == expected
    assert len(hash_password("")) == 32


def test_parsers() -> None:
    """The JavaScript variables are parsed whatever the surrounding HTML."""
    info = parse_info(
        "var sysGeneInfor = 'JGS524PE?sw?AA?V2?Disable?192.0.2.10?m?g?S1';"
    )
    assert (info.model, info.mac, info.ip, info.serial) == (
        "JGS524PE",
        "AA",
        "192.0.2.10",
        "S1",
    )
    ports = parse_ports(
        "portConfigEntry[0] = '1?NAS?Up?Auto?1000M?Disable';\n"
        "portConfigEntry[1] = '2??Down?Disable?No Speed?Disable';"
    )
    assert ports[1].link
    assert ports[1].speed == 1000
    assert ports[1].label == "NAS"
    assert not ports[2].link
    assert ports[2].speed == 0
    assert not ports[2].enabled
    stats = parse_statistics("StatisticsEntry[0] = '7?100?200?5';")
    assert stats[7] == PortStatistics(7, 100, 200, 5)
    assert parse_secure_rand("name='secureRand' value='a1B2c3D4'") == "a1B2c3D4"
    for parser in (parse_info, parse_ports, parse_statistics):
        with pytest.raises(InvalidResponse):
            parser("<html>login</html>")


def test_check_model() -> None:
    """Only the JGS524PE is supported for now."""
    info = parse_info("sysGeneInfor = 'JGS524PE?a?b?c?d?e?f?g?h';")
    assert check_model(info).ports == 24
    with pytest.raises(UnsupportedModel):
        check_model(parse_info("sysGeneInfor = 'GS108E?a?b?c?d?e?f?g?h';"))


def test_compute_rates() -> None:
    """Rates between two readings; none at first or after a counter reset."""
    info = parse_info("sysGeneInfor = 'JGS524PE?a?b?c?d?e?f?g?h';")
    first = SwitchData(info, {}, {1: PortStatistics(1, 0, 0, 0)}, timestamp=0)
    second = SwitchData(
        info,
        {},
        {1: PortStatistics(1, 7_500_000, 15_000_000, 0), 2: PortStatistics(2, 1, 1, 0)},
        timestamp=60,
    )
    rates = compute_rates(first, second)
    assert (rates[1].rx_mbps, rates[1].tx_mbps, rates[1].total_mbps) == (1.0, 2.0, 3.0)
    assert rates[2].rx_mbps is None
    assert rates[2].total_mbps is None
    assert compute_rates(None, first)[1].rx_mbps is None
    reset = SwitchData(info, {}, {1: PortStatistics(1, 10, 10, 0)}, timestamp=120)
    assert compute_rates(second, reset)[1].rx_mbps is None


async def test_get_data_logs_in_reads_and_logs_out(
    server: TestServer, fake: FakeSwitch, clock: Clock
) -> None:
    """A reading is one login, three pages and one logout."""
    data = await _client(server, clock).async_get_data()
    assert data.info.model == "JGS524PE"
    assert data.info.mac == MAC
    assert len(data.ports) == 24
    assert len(data.statistics) == 24
    assert data.ports[1].link
    assert data.ports[1].speed == 1000
    assert not data.ports[5].link
    assert data.ports[5].speed == 0
    assert data.statistics[2].crc_errors == 3
    assert data.timestamp == clock.now
    assert (fake.logins, fake.logouts) == (1, 1)
    assert fake.sessions == set()


async def test_get_info(server: TestServer, fake: FakeSwitch, clock: Clock) -> None:
    """The information page alone, with logout."""
    info = await _client(server, clock).async_get_info()
    assert info.firmware == "V2.6.0.43"
    assert fake.logouts == 1


async def test_refused_login_retries_once_then_backs_off(
    server: TestServer, fake: FakeSwitch, clock: Clock
) -> None:
    """Two refused logins, then a one-hour pause without any request."""
    client = _client(server, clock, password="wrong")
    with pytest.raises(InvalidAuth):
        await client.async_get_data()
    assert fake.logins == 2
    assert client.backoff_until == clock.now + LOGIN_BACKOFF

    clock.now += LOGIN_BACKOFF - 1
    with pytest.raises(LoginBackoff) as err:
        await client.async_get_data()
    assert err.value.until == client.backoff_until
    assert fake.logins == 2

    clock.now += 2
    with pytest.raises(InvalidAuth):
        await client.async_get_data()
    assert fake.logins == 4


async def test_busy_switch_is_refused(
    server: TestServer, fake: FakeSwitch, clock: Clock
) -> None:
    """Another admin session open: the login is refused."""
    fake.busy = True
    with pytest.raises(InvalidAuth):
        await _client(server, clock).async_get_info()


async def test_clear_backoff(
    server: TestServer, fake: FakeSwitch, clock: Clock
) -> None:
    """After a new password, the pause can be lifted."""
    client = _client(server, clock)
    client.backoff_until = clock.now + 100
    client.clear_backoff()
    await client.async_get_info()
    assert fake.logins == 1


async def test_unreachable(clock: Clock) -> None:
    """No answer: CannotConnect, and no pause."""
    client = JGS524PEClient("127.0.0.1:9", PASSWORD, clock=clock, timeout=2)
    with pytest.raises(CannotConnect):
        await client.async_get_data()
    assert client.backoff_until is None


async def test_disable_and_enable_ports(
    server: TestServer, fake: FakeSwitch, clock: Clock
) -> None:
    """Several ports in one request, checked by reading the page again."""
    client = _client(server, clock)
    status = await client.async_set_ports_enabled([5, 8, 5], enabled=False)
    assert not status[5].enabled
    assert not status[8].enabled
    assert status[6].enabled
    assert len(fake.commands) == 1
    command = fake.commands[0]
    assert ("speed", "0") in command
    assert ("flow", "255") in command
    assert [value for key, value in command if key == "port"] == ["5", "8"]
    assert ("secureRand", fake.rand) in command
    assert fake.logouts == 1

    status = await client.async_set_ports_enabled([5], enabled=True)
    assert status[5].enabled
    assert status[5].setting == "Auto"


async def test_command_not_applied(
    server: TestServer, fake: FakeSwitch, clock: Clock
) -> None:
    """The switch ignored the command: CommandFailed, and still logged out."""
    fake.ignore_commands = True
    with pytest.raises(CommandFailed):
        await _client(server, clock).async_set_ports_enabled([3], enabled=False)
    assert fake.logouts == 1


async def test_set_ports_needs_ports(clock: Clock) -> None:
    """An empty list is a programming error."""
    with pytest.raises(ValueError, match="No port"):
        await JGS524PEClient(
            "192.0.2.10", PASSWORD, clock=clock
        ).async_set_ports_enabled([], enabled=True)
