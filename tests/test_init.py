"""Tests for the setup of the Netgear JGS524PE integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.jgs524pe.const import CONF_TRAFFIC_PORTS, DOMAIN

from .fake_switch import MAC, FakeSwitch

pytestmark = pytest.mark.usefixtures("socket_enabled")


async def test_setup_and_unload(
    hass: HomeAssistant, fake: FakeSwitch, init_integration: MockConfigEntry
) -> None:
    """One admin session at setup; one switch device and one device per port."""
    assert init_integration.state is ConfigEntryState.LOADED
    assert (fake.logins, fake.logouts) == (1, 1)
    devices = dr.async_get(hass)
    switch = devices.async_get_device_by_identifier(
        (DOMAIN, dr.format_mac(MAC)), init_integration.entry_id
    )
    assert switch is not None
    assert switch.model == "JGS524PE"
    assert switch.sw_version == "V2.6.0.43"
    assert switch.configuration_url.startswith("http://127.0.0.1:")
    port = devices.async_get_child_device_by_identifier(
        (DOMAIN, f"{dr.format_mac(MAC)}_port_5"), init_integration.entry_id
    )
    assert port is not None
    assert port.parent_device_id == switch.id

    assert await hass.config_entries.async_unload(init_integration.entry_id)
    await hass.async_block_till_done()
    assert init_integration.state is ConfigEntryState.NOT_LOADED


async def test_setup_retry_when_unreachable(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    """An unreachable switch is retried later."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, data={**config_entry.data, CONF_HOST: "127.0.0.1:9"}
    )
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_traffic_ports_are_enabled(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    """Traffic sensors are enabled for the chosen ports only."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, options={CONF_TRAFFIC_PORTS: ["3"]}
    )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    registry = er.async_get(hass)
    uid = dr.format_mac(MAC)

    def disabled(port: int, key: str) -> bool:
        entity_id = registry.async_get_entity_id(
            "sensor", DOMAIN, f"{uid}_port_{port}_{key}"
        )
        assert entity_id is not None
        return registry.async_get(entity_id).disabled

    assert not disabled(3, "rx_rate")
    assert not disabled(3, "total_rate")
    assert disabled(4, "rx_rate")
    assert disabled(3, "rx_bytes")


async def test_traffic_ports_changed_later(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """Choosing a traffic port later enables its existing sensors."""
    registry = er.async_get(hass)
    uid = dr.format_mac(MAC)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{uid}_port_7_tx_rate")
    assert registry.async_get(entity_id).disabled
    hass.config_entries.async_update_entry(
        init_integration, options={CONF_TRAFFIC_PORTS: ["7"]}
    )
    assert await hass.config_entries.async_reload(init_integration.entry_id)
    await hass.async_block_till_done()
    assert not registry.async_get(entity_id).disabled
