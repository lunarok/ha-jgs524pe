"""Buttons of the Netgear JGS524PE integration."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import JGS524PEConfigEntry
from .entity import JGS524PEEntity

PARALLEL_UPDATES = 1

REFRESH = ButtonEntityDescription(key="refresh", translation_key="refresh")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: JGS524PEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the buttons."""
    async_add_entities([JGS524PERefreshButton(entry.runtime_data, REFRESH)])


class JGS524PERefreshButton(JGS524PEEntity, ButtonEntity):
    """Read the switch now."""

    @property
    def available(self) -> bool:
        """Always available, also to retry after a failure."""
        return True

    async def async_press(self) -> None:
        """Read the switch now."""
        await self.coordinator.async_refresh()
