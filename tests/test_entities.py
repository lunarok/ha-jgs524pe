"""Tests for the entities, actions and diagnostics."""

from __future__ import annotations

from datetime import timedelta

from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.jgs524pe.const import (
    CONF_EXPECTED_SPEEDS,
    CONF_PROTECTED_PORTS,
    DOMAIN,
)
from custom_components.jgs524pe.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .fake_switch import MAC, PASSWORD, FakeSwitch

pytestmark = pytest.mark.usefixtures("socket_enabled")

UID = dr.format_mac(MAC)


def _entity_id(hass: HomeAssistant, platform: str, key: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{UID}_{key}")
    assert entity_id is not None, key
    return entity_id


def _state(hass: HomeAssistant, platform: str, key: str):
    state = hass.states.get(_entity_id(hass, platform, key))
    assert state is not None, key
    return state


def _switch_device_id(hass: HomeAssistant, entry: MockConfigEntry) -> str:
    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, UID), entry.entry_id
    )
    assert device is not None
    return device.id


async def _next_reading(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    freezer.tick(timedelta(minutes=5))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


@pytest.mark.usefixtures("init_integration")
async def test_port_entities(hass: HomeAssistant) -> None:
    """Link, speed, CRC errors and the switch of a port."""
    link = _state(hass, "binary_sensor", "port_1_link")
    assert link.state == STATE_ON
    assert link.attributes["speed"] == 1000
    assert link.attributes["setting"] == "Auto"
    assert link.name == "Port 1 Link"
    assert _state(hass, "binary_sensor", "port_5_link").state == STATE_OFF
    assert _state(hass, "sensor", "port_2_speed").state == "100"
    assert _state(hass, "sensor", "port_5_speed").state == "0"
    assert _state(hass, "sensor", "port_2_crc_errors").state == "3"
    assert _state(hass, "switch", "port_5_enabled").state == STATE_ON
    # Traffic and byte counters are disabled by default.
    registry = er.async_get(hass)
    assert registry.async_get(_entity_id(hass, "sensor", "port_1_rx_rate")).disabled
    assert registry.async_get(_entity_id(hass, "sensor", "port_1_rx_bytes")).disabled


@pytest.mark.usefixtures("init_integration")
async def test_switch_entities(hass: HomeAssistant) -> None:
    """Summary and diagnostic entities of the switch."""
    assert _state(hass, "sensor", "connected_ports").state == "4"
    crc = _state(hass, "sensor", "crc_errors")
    assert crc.state == "3"
    assert crc.attributes["ports_with_errors"] == [2]
    assert _state(hass, "binary_sensor", "connection").state == STATE_ON
    assert _state(hass, "sensor", "last_error").state == "none"


async def test_traffic_rates(
    hass: HomeAssistant,
    fake: FakeSwitch,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Rates appear from the second reading on."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, options={"traffic_ports": ["1"]}
    )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert _state(hass, "sensor", "port_1_rx_rate").state == "unknown"

    fake.ports[1]["rx"] += 37_500_000  # 300 Mbit in 300 s = 1 Mbit/s
    fake.ports[1]["tx"] += 75_000_000
    await _next_reading(hass, freezer)
    assert float(_state(hass, "sensor", "port_1_rx_rate").state) == 1.0
    assert float(_state(hass, "sensor", "port_1_tx_rate").state) == 2.0
    assert float(_state(hass, "sensor", "port_1_total_rate").state) == 3.0


async def test_rates_survive_a_reload(
    hass: HomeAssistant,
    fake: FakeSwitch,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """The counters are kept on disk: rates are known right after a reload."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, options={"traffic_ports": ["1"]}
    )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert _state(hass, "sensor", "port_1_rx_rate").state == "unknown"

    freezer.tick(timedelta(seconds=60))
    fake.ports[1]["rx"] += 7_500_000  # 60 Mbit in 60 s = 1 Mbit/s
    fake.ports[1]["tx"] += 15_000_000
    assert await hass.config_entries.async_reload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert float(_state(hass, "sensor", "port_1_rx_rate").state) == 1.0
    assert float(_state(hass, "sensor", "port_1_tx_rate").state) == 2.0


async def test_old_counters_are_not_used(
    hass: HomeAssistant,
    fake: FakeSwitch,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Counters saved more than an hour ago give no rate."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, options={"traffic_ports": ["1"]}
    )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.async_block_till_done()

    freezer.tick(timedelta(hours=2))
    fake.ports[1]["rx"] += 7_500_000
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert _state(hass, "sensor", "port_1_rx_rate").state == "unknown"


async def test_disable_and_enable_a_port(
    hass: HomeAssistant, fake: FakeSwitch, init_integration: MockConfigEntry
) -> None:
    """The port switch sends the command and shows the result at once."""
    entity_id = _entity_id(hass, "switch", "port_5_enabled")
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": entity_id}, blocking=True
    )
    assert fake.ports[5]["setting"] == "Disable"
    assert hass.states.get(entity_id).state == STATE_OFF
    assert (
        _state(hass, "binary_sensor", "port_5_link").attributes["setting"] == "Disable"
    )

    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": entity_id}, blocking=True
    )
    assert fake.ports[5]["setting"] == "Auto"
    assert hass.states.get(entity_id).state == STATE_ON


async def test_command_not_applied(
    hass: HomeAssistant, fake: FakeSwitch, init_integration: MockConfigEntry
) -> None:
    """A command the switch ignores raises a translated error."""
    fake.ignore_commands = True
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "switch",
            "turn_off",
            {"entity_id": _entity_id(hass, "switch", "port_5_enabled")},
            blocking=True,
        )
    assert err.value.translation_key == "command_failed"


async def test_protected_ports(
    hass: HomeAssistant, fake: FakeSwitch, config_entry: MockConfigEntry
) -> None:
    """A protected port has no switch and the action refuses to disable it."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, options={CONF_PROTECTED_PORTS: ["1", "24"]}
    )
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    registry = er.async_get(hass)
    assert (
        registry.async_get_entity_id("switch", DOMAIN, f"{UID}_port_1_enabled") is None
    )
    assert registry.async_get_entity_id("switch", DOMAIN, f"{UID}_port_2_enabled")

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "set_port_state",
            {
                "device_id": _switch_device_id(hass, config_entry),
                "ports": [2, 24],
                "enabled": False,
            },
            blocking=True,
        )
    assert err.value.translation_key == "protected_port"
    assert fake.commands == []

    # Enabling a protected port is allowed.
    await hass.services.async_call(
        DOMAIN,
        "set_port_state",
        {
            "device_id": _switch_device_id(hass, config_entry),
            "ports": ["24"],
            "enabled": True,
        },
        blocking=True,
    )
    assert len(fake.commands) == 1


async def test_set_port_state_several_ports(
    hass: HomeAssistant, fake: FakeSwitch, init_integration: MockConfigEntry
) -> None:
    """Several ports in one request; invalid ports are refused."""
    device_id = _switch_device_id(hass, init_integration)
    await hass.services.async_call(
        DOMAIN,
        "set_port_state",
        {"device_id": device_id, "ports": ["16", "17", "18"], "enabled": False},
        blocking=True,
    )
    assert len(fake.commands) == 1
    assert all(fake.ports[p]["setting"] == "Disable" for p in (16, 17, 18))

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "set_port_state",
            {"device_id": device_id, "ports": [25], "enabled": False},
            blocking=True,
        )
    assert err.value.translation_key == "invalid_ports"

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "set_port_state",
            {"device_id": "unknown", "ports": [3], "enabled": False},
            blocking=True,
        )
    assert err.value.translation_key == "invalid_device"


async def test_get_ports(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """The port list for templates and scripts."""
    devices = dr.async_get(hass)
    port_device = devices.async_get_child_device_by_identifier(
        (DOMAIN, f"{UID}_port_3"), init_integration.entry_id
    )
    devices.async_update_child_device(port_device.id, name_by_user="Living room")
    response = await hass.services.async_call(
        DOMAIN,
        "get_ports",
        {"device_id": _switch_device_id(hass, init_integration)},
        blocking=True,
        return_response=True,
    )
    ports = response["ports"]
    assert len(ports) == 24
    assert ports[0] == {
        "port": 1,
        "name": "Port 1",
        "link": True,
        "speed": 1000,
        "setting": "Auto",
        "enabled": True,
        "protected": False,
        "expected_speed": None,
        "degraded": None,
        "crc": 0,
        "rx_mbps": None,
        "tx_mbps": None,
    }
    assert ports[2]["name"] == "Living room"
    assert ports[4]["speed"] == 0


async def test_login_refused_keeps_recent_data_then_unavailable(
    hass: HomeAssistant,
    fake: FakeSwitch,
    init_integration: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """A refused login pauses for an hour; entities survive 15 minutes."""
    fake.busy = True
    await _next_reading(hass, freezer)
    assert fake.logins == 3  # setup + two refused logins
    assert _state(hass, "binary_sensor", "port_1_link").state == STATE_ON
    assert _state(hass, "binary_sensor", "connection").state == STATE_OFF
    assert _state(hass, "sensor", "last_error").state == "invalid_auth"
    assert _state(hass, "sensor", "next_attempt").state != "unknown"
    issue_id = f"login_paused_{init_integration.entry_id}"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None

    # During the pause nothing is sent to the switch.
    fake.busy = False
    await _next_reading(hass, freezer)
    await _next_reading(hass, freezer)
    assert fake.logins == 3
    assert _state(hass, "sensor", "last_error").state == "paused"
    assert _state(hass, "binary_sensor", "port_1_link").state == STATE_UNAVAILABLE
    assert _state(hass, "binary_sensor", "connection").state == STATE_OFF

    # After one hour, the next reading works again and the issue is removed.
    freezer.tick(timedelta(hours=1))
    await _next_reading(hass, freezer)
    assert _state(hass, "binary_sensor", "port_1_link").state == STATE_ON
    assert _state(hass, "sensor", "last_error").state == "none"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


async def test_diagnostics(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """Secrets and identifiers are redacted."""
    diagnostics = await async_get_config_entry_diagnostics(hass, init_integration)
    text = repr(diagnostics)
    assert PASSWORD not in text
    assert MAC not in text
    assert diagnostics["entry"]["data"]["password"] == "**REDACTED**"
    assert diagnostics["switch"]["info"]["model"] == "JGS524PE"
    assert len(diagnostics["switch"]["ports"]) == 24


async def test_degraded_link(
    hass: HomeAssistant, fake: FakeSwitch, config_entry: MockConfigEntry
) -> None:
    """Ports with an expected speed get a degraded link sensor."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry,
        options={
            CONF_EXPECTED_SPEEDS: {
                "ports_1000": ["1", "2", "4"],
                "ports_100": ["3", "5"],
                "ports_10": [],
            }
        },
    )
    fake.ports[5]["setting"] = "Disable"
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    assert (
        registry.async_get_entity_id("binary_sensor", DOMAIN, f"{UID}_port_6_degraded")
        is None
    )
    # 1000 expected, 1000 linked.
    assert _state(hass, "binary_sensor", "port_1_degraded").state == STATE_OFF
    # 1000 expected, 100 linked.
    state = _state(hass, "binary_sensor", "port_2_degraded")
    assert state.state == STATE_ON
    assert state.attributes["expected_speed"] == 1000
    assert state.attributes["speed"] == 100
    # 100 expected, 1000 linked: faster is fine.
    assert _state(hass, "binary_sensor", "port_3_degraded").state == STATE_OFF
    # Expected but no link.
    assert _state(hass, "binary_sensor", "port_4_degraded").state == STATE_ON
    # Disabled on purpose.
    assert _state(hass, "binary_sensor", "port_5_degraded").state == STATE_OFF

    response = await hass.services.async_call(
        DOMAIN,
        "get_ports",
        {"device_id": _switch_device_id(hass, config_entry)},
        blocking=True,
        return_response=True,
    )
    ports = response["ports"]
    assert (ports[1]["expected_speed"], ports[1]["degraded"]) == (1000, True)
    assert (ports[5]["expected_speed"], ports[5]["degraded"]) == (None, None)
