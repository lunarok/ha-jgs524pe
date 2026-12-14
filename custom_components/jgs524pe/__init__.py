"""The Netgear JGS524PE integration.

This is the repository skeleton: the switch client, the config flow, the
coordinator and the entities are added in the next releases of the 0.1 roadmap.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Netgear JGS524PE from a config entry."""
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return True
