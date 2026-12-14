"""Actions of the Netgear JGS524PE integration."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, device_registry as dr
import voluptuous as vol

from .api import link_degraded
from .const import (
    ATTR_DEVICE_ID,
    ATTR_ENABLED,
    ATTR_PORTS,
    DOMAIN,
    SERVICE_GET_PORTS,
    SERVICE_SET_PORT_STATE,
)
from .coordinator import JGS524PECoordinator

SET_PORT_STATE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_DEVICE_ID): cv.string,
        vol.Required(ATTR_PORTS): vol.All(
            cv.ensure_list,
            [vol.All(vol.Coerce(int), vol.Range(min=1))],
            vol.Length(min=1),
        ),
        vol.Required(ATTR_ENABLED): cv.boolean,
    }
)
GET_PORTS_SCHEMA = vol.Schema({vol.Required(ATTR_DEVICE_ID): cv.string})


def _coordinator(hass: HomeAssistant, device_id: str) -> JGS524PECoordinator:
    """Find the coordinator of a switch or port device."""
    device = dr.async_get(hass).async_get(device_id)
    if device is not None and device.config_entry_id is not None:
        entry = hass.config_entries.async_get_entry(device.config_entry_id)
        if (
            entry is not None
            and entry.domain == DOMAIN
            and entry.state is ConfigEntryState.LOADED
        ):
            return entry.runtime_data
    raise ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key="invalid_device",
        translation_placeholders={"device_id": device_id},
    )


def port_name(hass: HomeAssistant, coordinator: JGS524PECoordinator, port: int) -> str:
    """Name of a port: the name given in Home Assistant, the switch label or Port N."""
    entry = coordinator.config_entry
    device = dr.async_get(hass).async_get_child_device_by_identifier(
        (DOMAIN, f"{entry.unique_id}_port_{port}"), entry.entry_id
    )
    if device is not None and (device.name_by_user or device.name):
        return str(device.name_by_user or device.name)
    status = coordinator.data.switch.ports.get(port) if coordinator.data else None
    return (status.label if status else "") or f"Port {port}"


def ports_response(
    hass: HomeAssistant, coordinator: JGS524PECoordinator
) -> list[dict[str, Any]]:
    """Build the port list returned by get_ports."""
    data = coordinator.data
    expected = coordinator.expected_speeds
    ports: list[dict[str, Any]] = []
    for number in coordinator.port_numbers:
        status = data.switch.ports.get(number) if data else None
        stats = data.switch.statistics.get(number) if data else None
        rates = data.rates.get(number) if data else None
        ports.append(
            {
                "port": number,
                "name": port_name(hass, coordinator, number),
                "link": status.link if status else None,
                "speed": (status.speed if status.link else 0) if status else None,
                "setting": status.setting if status else None,
                "enabled": status.enabled if status else None,
                "protected": number in coordinator.protected_ports,
                "expected_speed": expected.get(number),
                "degraded": (
                    link_degraded(status, expected[number])
                    if status and number in expected
                    else None
                ),
                "crc": stats.crc_errors if stats else None,
                "rx_mbps": rates.rx_mbps if rates else None,
                "tx_mbps": rates.tx_mbps if rates else None,
            }
        )
    return ports


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions of the integration."""

    async def set_port_state(call: ServiceCall) -> None:
        coordinator = _coordinator(hass, call.data[ATTR_DEVICE_ID])
        await coordinator.async_set_ports_enabled(
            call.data[ATTR_PORTS], call.data[ATTR_ENABLED]
        )

    async def get_ports(call: ServiceCall) -> ServiceResponse:
        coordinator = _coordinator(hass, call.data[ATTR_DEVICE_ID])
        return {"ports": ports_response(hass, coordinator)}

    hass.services.async_register(
        DOMAIN, SERVICE_SET_PORT_STATE, set_port_state, schema=SET_PORT_STATE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_PORTS,
        get_ports,
        schema=GET_PORTS_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
