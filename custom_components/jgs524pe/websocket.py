"""Websocket commands of the Netgear JGS524PE integration, used by the card."""

from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
import voluptuous as vol

from .const import DOMAIN
from .coordinator import JGS524PECoordinator
from .services import ports_response

WS_SUBSCRIBE_PORTS = f"{DOMAIN}/subscribe_ports"


@callback
def async_setup_websocket(hass: HomeAssistant) -> None:
    """Register the websocket commands."""
    websocket_api.async_register_command(hass, ws_subscribe_ports)


def _entity_id(
    registry: er.EntityRegistry, platform: Platform, unique_id: str
) -> str | None:
    entity_id = registry.async_get_entity_id(platform, DOMAIN, unique_id)
    if entity_id is None:
        return None
    entry = registry.async_get(entity_id)
    return None if entry is None or entry.disabled else entity_id


def card_payload(
    hass: HomeAssistant, coordinator: JGS524PECoordinator
) -> dict[str, Any]:
    """Everything the card shows, in one message."""
    entry = coordinator.config_entry
    uid = entry.unique_id
    registry = er.async_get(hass)
    poe = set(coordinator.spec.poe_ports)
    ports = ports_response(hass, coordinator)
    for port in ports:
        prefix = f"{uid}_port_{port['port']}"
        port["poe"] = port["port"] in poe
        port["link_entity"] = _entity_id(
            registry, Platform.BINARY_SENSOR, f"{prefix}_link"
        )
        port["switch_entity"] = _entity_id(
            registry, Platform.SWITCH, f"{prefix}_enabled"
        )
        port["rx_entity"] = _entity_id(registry, Platform.SENSOR, f"{prefix}_rx_rate")
        port["tx_entity"] = _entity_id(registry, Platform.SENSOR, f"{prefix}_tx_rate")
        port["total_entity"] = _entity_id(
            registry, Platform.SENSOR, f"{prefix}_total_rate"
        )
    data = coordinator.data
    info = data.switch.info if data else None
    return {
        "entry_id": entry.entry_id,
        "title": entry.title,
        "device_id": coordinator.main_device_id,
        "model": info.model if info else None,
        "firmware": info.firmware if info else None,
        "port_count": coordinator.spec.ports,
        "connected": coordinator.connected,
        "last_error": coordinator.last_error,
        "last_update": (
            coordinator.last_success.isoformat() if coordinator.last_success else None
        ),
        "ports": ports,
    }


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_SUBSCRIBE_PORTS,
        vol.Required("entry_id"): str,
    }
)
@callback
def ws_subscribe_ports(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Send the ports of a switch now and after every reading or command."""
    entry = hass.config_entries.async_get_entry(msg["entry_id"])
    if entry is None or entry.domain != DOMAIN:
        connection.send_error(msg["id"], "not_found", "Unknown switch")
        return
    if entry.state is not ConfigEntryState.LOADED:
        connection.send_error(msg["id"], "not_loaded", "The switch is not loaded")
        return
    coordinator: JGS524PECoordinator = entry.runtime_data

    @callback
    def send() -> None:
        connection.send_message(
            websocket_api.event_message(msg["id"], card_payload(hass, coordinator))
        )

    unsubscribe = coordinator.async_add_listener(send)
    connection.subscriptions[msg["id"]] = unsubscribe
    connection.send_result(msg["id"])
    send()
