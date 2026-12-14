"""Diagnostics of the Netgear JGS524PE integration."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST, CONF_PASSWORD
from homeassistant.core import HomeAssistant

from .coordinator import JGS524PEConfigEntry

TO_REDACT = {
    CONF_HOST,
    CONF_PASSWORD,
    "gateway",
    "ip",
    "label",
    "mac",
    "name",
    "serial",
    "unique_id",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: JGS524PEConfigEntry
) -> dict[str, Any]:
    """Return the diagnostics of a config entry."""
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "entry": async_redact_data(
            {"data": dict(entry.data), "options": dict(entry.options)}, TO_REDACT
        ),
        "status": {
            "last_error": coordinator.last_error,
            "connected": coordinator.connected,
            "last_success": coordinator.last_success,
            "next_attempt": coordinator.next_attempt,
            "last_update_success": coordinator.last_update_success,
        },
        "switch": async_redact_data(
            {
                "info": asdict(data.switch.info),
                "ports": [asdict(p) for p in data.switch.ports.values()],
                "statistics": [asdict(s) for s in data.switch.statistics.values()],
                "rates": {port: asdict(rate) for port, rate in data.rates.items()},
            },
            TO_REDACT,
        )
        if data
        else None,
    }
