"""Data update coordinator of the Netgear JGS524PE integration."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    HomeAssistantError,
    ServiceValidationError,
)
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    CannotConnect,
    CommandFailed,
    InvalidAuth,
    InvalidResponse,
    JGS524PEClient,
    JGS524PEError,
    LoginBackoff,
    ModelSpec,
    PortRates,
    PortStatistics,
    SwitchData,
    compute_rates,
)
from .const import (
    CONF_EXPECTED_SPEEDS,
    CONF_PROTECTED_PORTS,
    CONF_SCAN_INTERVAL,
    CONF_TRAFFIC_PORTS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    EXPECTED_SPEEDS,
    ISSUE_LOGIN_PAUSED,
    MAX_RESTORED_AGE,
    REAUTH_AFTER_FAILURES,
    STALE_AFTER,
    STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)


def counters_storage_key(entry_id: str) -> str:
    """Storage key of the saved counters of a switch."""
    return f"{DOMAIN}.{entry_id}.counters"


type JGS524PEConfigEntry = ConfigEntry[JGS524PECoordinator]

ERROR_NONE = "none"
ERROR_CANNOT_CONNECT = "cannot_connect"
ERROR_INVALID_AUTH = "invalid_auth"
ERROR_INVALID_RESPONSE = "invalid_response"
ERROR_PAUSED = "paused"
ERROR_UNKNOWN = "unknown"
ERRORS = [
    ERROR_NONE,
    ERROR_CANNOT_CONNECT,
    ERROR_INVALID_AUTH,
    ERROR_INVALID_RESPONSE,
    ERROR_PAUSED,
    ERROR_UNKNOWN,
]


@dataclass(slots=True)
class JGS524PEData:
    """What the entities read."""

    switch: SwitchData
    rates: dict[int, PortRates] = field(default_factory=dict)


class JGS524PECoordinator(DataUpdateCoordinator[JGS524PEData]):
    """Poll the switch and run the commands, one session at a time."""

    config_entry: JGS524PEConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: JGS524PEConfigEntry,
        client: JGS524PEClient,
        spec: ModelSpec,
    ) -> None:
        """Create the coordinator."""
        minutes = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {client.host}",
            update_interval=timedelta(minutes=minutes),
        )
        self.client = client
        self.spec = spec
        self.main_device_id: str | None = None
        self.last_error: str = ERROR_NONE
        self.last_success: datetime | None = None
        self.next_attempt: datetime | None = None
        self.connected: bool = False
        self._auth_failures = 0
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, counters_storage_key(entry.entry_id)
        )

    @property
    def protected_ports(self) -> set[int]:
        """Ports that can never be disabled from Home Assistant."""
        return {int(p) for p in self.config_entry.options.get(CONF_PROTECTED_PORTS, [])}

    @property
    def traffic_ports(self) -> set[int]:
        """Ports whose traffic sensors are enabled by default."""
        return {int(p) for p in self.config_entry.options.get(CONF_TRAFFIC_PORTS, [])}

    @property
    def expected_speeds(self) -> dict[int, int]:
        """Expected link speed (Mbit/s) of the ports that have one."""
        options = self.config_entry.options.get(CONF_EXPECTED_SPEEDS) or {}
        speeds: dict[int, int] = {}
        # Slowest first, so that the fastest speed wins if a port is listed twice.
        for speed in reversed(EXPECTED_SPEEDS):
            for port in options.get(f"ports_{speed}", []):
                speeds[int(port)] = speed
        return speeds

    @property
    def port_numbers(self) -> range:
        """All the ports of the switch."""
        return range(1, self.spec.ports + 1)

    async def async_set_first_data(self, switch: SwitchData) -> None:
        """Use the reading made at setup as the first data.

        Rates are computed against the counters saved before the reload or the
        restart, when they are recent enough.
        """
        previous = await self._async_load_counters(switch)
        self._mark_success()
        self.async_set_updated_data(
            JGS524PEData(switch=switch, rates=compute_rates(previous, switch))
        )
        await self._async_save_counters(switch)

    async def _async_load_counters(self, switch: SwitchData) -> SwitchData | None:
        """Return the saved counters as a reading, if usable."""
        try:
            stored = await self._store.async_load()
        except (HomeAssistantError, ValueError) as err:
            _LOGGER.debug("Saved counters ignored: %s", err)
            return None
        if not isinstance(stored, dict):
            return None
        try:
            timestamp = float(stored["timestamp"])
            statistics = {
                int(port): PortStatistics(
                    port=int(port),
                    rx_bytes=int(values[0]),
                    tx_bytes=int(values[1]),
                    crc_errors=int(values[2]),
                )
                for port, values in stored["statistics"].items()
            }
        except KeyError, TypeError, ValueError, IndexError, AttributeError:
            return None
        age = switch.timestamp - timestamp
        if age <= 0 or age > MAX_RESTORED_AGE.total_seconds():
            return None
        return SwitchData(switch.info, {}, statistics, timestamp=timestamp)

    async def _async_save_counters(self, switch: SwitchData) -> None:
        """Keep the counters of the last reading on disk."""
        await self._store.async_save(
            {
                "timestamp": switch.timestamp,
                "statistics": {
                    str(port): [stat.rx_bytes, stat.tx_bytes, stat.crc_errors]
                    for port, stat in switch.statistics.items()
                },
            }
        )

    def _mark_success(self) -> None:
        self._auth_failures = 0
        self.last_error = ERROR_NONE
        self.last_success = dt_util.utcnow()
        self.next_attempt = None
        self.connected = True
        ir.async_delete_issue(self.hass, DOMAIN, self._issue_id)

    async def _async_update_data(self) -> JGS524PEData:
        try:
            switch = await self.client.async_get_data()
        except LoginBackoff as err:
            return self._handle_failure(ERROR_PAUSED, err, until=err.until)
        except InvalidAuth as err:
            self._auth_failures += 1
            if self._auth_failures >= REAUTH_AFTER_FAILURES:
                self.last_error = ERROR_INVALID_AUTH
                self.connected = False
                raise ConfigEntryAuthFailed(
                    translation_domain=DOMAIN, translation_key="invalid_auth"
                ) from err
            return self._handle_failure(
                ERROR_INVALID_AUTH, err, until=self.client.backoff_until
            )
        except CannotConnect as err:
            return self._handle_failure(ERROR_CANNOT_CONNECT, err)
        except InvalidResponse as err:
            return self._handle_failure(ERROR_INVALID_RESPONSE, err)
        except JGS524PEError as err:
            return self._handle_failure(ERROR_UNKNOWN, err)

        previous = self.data.switch if self.data else None
        self._mark_success()
        await self._async_save_counters(switch)
        return JGS524PEData(switch=switch, rates=compute_rates(previous, switch))

    @property
    def _issue_id(self) -> str:
        return f"{ISSUE_LOGIN_PAUSED}_{self.config_entry.entry_id}"

    def _handle_failure(
        self, error: str, err: Exception, until: float | None = None
    ) -> JGS524PEData:
        """Keep the last data while it is recent, otherwise fail the update."""
        self.last_error = error
        self.connected = False
        self.next_attempt = (
            dt_util.utc_from_timestamp(until) if until is not None else None
        )
        if until is not None:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                self._issue_id,
                is_fixable=False,
                is_persistent=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=ISSUE_LOGIN_PAUSED,
                translation_placeholders={
                    "host": self.client.host,
                    "until": dt_util.as_local(self.next_attempt).strftime(
                        "%Y-%m-%d %H:%M"
                    ),
                },
            )
        if (
            self.data is not None
            and self.last_success is not None
            and dt_util.utcnow() - self.last_success < STALE_AFTER
        ):
            _LOGGER.debug("Reading failed (%s), keeping the last data", error)
            return self.data
        raise UpdateFailed(
            translation_domain=DOMAIN,
            translation_key=f"update_{error}",
        ) from err

    async def async_set_ports_enabled(
        self, ports: Iterable[int], enabled: bool
    ) -> None:
        """Enable or disable ports, then update the state from the switch."""
        numbers = sorted({int(p) for p in ports})
        invalid = [p for p in numbers if p not in self.port_numbers]
        if invalid or not numbers:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_ports",
                translation_placeholders={
                    "ports": ", ".join(map(str, invalid)) or "-",
                    "count": str(self.spec.ports),
                },
            )
        if not enabled and (protected := self.protected_ports.intersection(numbers)):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="protected_port",
                translation_placeholders={
                    "ports": ", ".join(map(str, sorted(protected)))
                },
            )
        try:
            status = await self.client.async_set_ports_enabled(numbers, enabled)
        except LoginBackoff as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_paused",
                translation_placeholders={
                    "until": dt_util.as_local(
                        dt_util.utc_from_timestamp(err.until)
                    ).strftime("%H:%M")
                },
            ) from err
        except CommandFailed as err:
            await self.async_request_refresh()
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
                translation_placeholders={"ports": ", ".join(map(str, numbers))},
            ) from err
        except JGS524PEError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_error",
                translation_placeholders={"error": type(err).__name__},
            ) from err
        if self.data is not None:
            switch = replace(
                self.data.switch, ports={**self.data.switch.ports, **status}
            )
            self.async_set_updated_data(replace(self.data, switch=switch))
