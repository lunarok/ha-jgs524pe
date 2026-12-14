"""Common fixtures for the Netgear JGS524PE tests."""

from __future__ import annotations

from collections.abc import AsyncIterator

from aiohttp.test_utils import TestServer
from homeassistant.const import CONF_HOST, CONF_PASSWORD
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import format_mac
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.jgs524pe import api
from custom_components.jgs524pe.const import DOMAIN

from .fake_switch import MAC, PASSWORD, FakeSwitch


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable the custom integration in every test."""
    return


@pytest.fixture(autouse=True)
def no_delays(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the waits of the client."""
    monkeypatch.setattr(api, "RETRY_DELAY", 0)
    monkeypatch.setattr(api, "COMMAND_SETTLE_DELAY", 0)


@pytest.fixture
def fake() -> FakeSwitch:
    """Return the fake switch."""
    return FakeSwitch()


@pytest.fixture
async def server(fake: FakeSwitch, socket_enabled: None) -> AsyncIterator[TestServer]:
    """Serve the fake switch on localhost."""
    async with TestServer(fake.app()) as test_server:
        yield test_server


@pytest.fixture
def host(server: TestServer) -> str:
    """Return the address of the fake switch."""
    return f"{server.host}:{server.port}"


@pytest.fixture
def config_entry(host: str) -> MockConfigEntry:
    """Return a config entry for the fake switch."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Office switch",
        unique_id=format_mac(MAC),
        data={CONF_HOST: host, CONF_PASSWORD: PASSWORD},
        options={},
    )


@pytest.fixture
async def init_integration(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> MockConfigEntry:
    """Set up the integration with the fake switch."""
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry
