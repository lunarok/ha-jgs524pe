"""The Netgear JGS524PE integration."""

from __future__ import annotations

from homeassistant.const import CONF_HOST, CONF_PASSWORD, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from .api import JGS524PEClient, JGS524PEError, check_model
from .card import async_register_card
from .const import (
    CONF_TRAFFIC_PORTS,
    DOMAIN,
    MANUFACTURER,
    STORAGE_VERSION,
    TRAFFIC_KEYS,
)
from .coordinator import (
    JGS524PEConfigEntry,
    JGS524PECoordinator,
    counters_storage_key,
)
from .services import async_setup_services
from .websocket import async_setup_websocket

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.SENSOR,
    Platform.SWITCH,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the actions, the websocket commands and the card."""
    async_setup_services(hass)
    async_setup_websocket(hass)
    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: JGS524PEConfigEntry) -> bool:
    """Set up a switch from a config entry."""
    client = JGS524PEClient(entry.data[CONF_HOST], entry.data[CONF_PASSWORD])
    # One admin session for the model check and the first reading.
    try:
        switch = await client.async_get_data()
        spec = check_model(switch.info)
    except JGS524PEError as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="setup_failed",
            translation_placeholders={"error": type(err).__name__},
        ) from err

    info = switch.info
    coordinator = JGS524PECoordinator(hass, entry, client, spec)

    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.unique_id or info.mac)},
        connections={(dr.CONNECTION_NETWORK_MAC, dr.format_mac(info.mac))},
        manufacturer=MANUFACTURER,
        model=info.model,
        name=info.name or info.model,
        sw_version=info.firmware,
        serial_number=info.serial or None,
        configuration_url=client.base_url,
    )
    coordinator.main_device_id = device.id
    await coordinator.async_set_first_data(switch)
    entry.runtime_data = coordinator

    _async_enable_traffic_entities(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: JGS524PEConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: JGS524PEConfigEntry) -> None:
    """Delete the saved counters of a removed switch."""
    await Store(
        hass, STORAGE_VERSION, counters_storage_key(entry.entry_id)
    ).async_remove()


def _async_enable_traffic_entities(
    hass: HomeAssistant, entry: JGS524PEConfigEntry
) -> None:
    """Enable the traffic entities of the ports chosen in the options."""
    registry = er.async_get(hass)
    suffixes = tuple(
        f"_port_{port}_{key}"
        for port in entry.options.get(CONF_TRAFFIC_PORTS, [])
        for key in TRAFFIC_KEYS
    )
    if not suffixes:
        return
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if (
            entity.disabled_by is er.RegistryEntryDisabler.INTEGRATION
            and entity.unique_id.endswith(suffixes)
        ):
            registry.async_update_entity(entity.entity_id, disabled_by=None)
