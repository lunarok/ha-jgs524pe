"""Port switches of the Netgear JGS524PE integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import JGS524PEConfigEntry
from .entity import JGS524PEPortEntity

# Commands go through the coordinator lock anyway.
PARALLEL_UPDATES = 1

PORT_ENABLED = SwitchEntityDescription(
    key="enabled",
    translation_key="port_enabled",
    entity_category=EntityCategory.CONFIG,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: JGS524PEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up one switch per port, except the protected ports."""
    coordinator = entry.runtime_data
    protected = coordinator.protected_ports
    async_add_entities(
        JGS524PEPortSwitch(coordinator, PORT_ENABLED, port)
        for port in coordinator.port_numbers
        if port not in protected
    )


class JGS524PEPortSwitch(JGS524PEPortEntity, SwitchEntity):
    """Enable (Auto) or disable a port."""

    @property
    def is_on(self) -> bool | None:
        """Return true when the port is not disabled."""
        status = self.port_status
        return status.enabled if status else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable the port."""
        await self.coordinator.async_set_ports_enabled([self.port], True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable the port."""
        await self.coordinator.async_set_ports_enabled([self.port], False)
