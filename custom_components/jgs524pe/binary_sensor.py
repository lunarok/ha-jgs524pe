"""Binary sensors of the Netgear JGS524PE integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import link_degraded
from .coordinator import JGS524PEConfigEntry
from .entity import JGS524PEEntity, JGS524PEPortEntity

PARALLEL_UPDATES = 0

LINK = BinarySensorEntityDescription(
    key="link",
    translation_key="link",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
)
DEGRADED = BinarySensorEntityDescription(
    key="degraded",
    translation_key="degraded",
    device_class=BinarySensorDeviceClass.PROBLEM,
)
CONNECTION = BinarySensorEntityDescription(
    key="connection",
    translation_key="connection",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
    entity_category=EntityCategory.DIAGNOSTIC,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: JGS524PEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    coordinator = entry.runtime_data
    entities: list[BinarySensorEntity] = [JGS524PEConnection(coordinator, CONNECTION)]
    entities += [
        JGS524PELink(coordinator, LINK, port) for port in coordinator.port_numbers
    ]
    # Only the ports with an expected speed get a degraded link sensor.
    entities += [
        JGS524PEDegraded(coordinator, DEGRADED, port)
        for port in sorted(coordinator.expected_speeds)
        if port in coordinator.port_numbers
    ]
    async_add_entities(entities)


class JGS524PEConnection(JGS524PEEntity, BinarySensorEntity):
    """Whether the last access to the switch worked."""

    @property
    def available(self) -> bool:
        """Always available, to show a failure."""
        return True

    @property
    def is_on(self) -> bool:
        """Return true when the last reading worked."""
        return self.coordinator.connected


class JGS524PELink(JGS524PEPortEntity, BinarySensorEntity):
    """Link of a port."""

    @property
    def is_on(self) -> bool | None:
        """Return true when the port has a link."""
        status = self.port_status
        return status.link if status else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Speed and setting of the port."""
        status = self.port_status
        if status is None:
            return None
        return {
            "speed": status.speed if status.link else 0,
            "setting": status.setting,
        }


class JGS524PEDegraded(JGS524PEPortEntity, BinarySensorEntity):
    """A port with an expected speed that links slower, or not at all."""

    @property
    def expected_speed(self) -> int:
        """Expected speed of the port, in Mbit/s."""
        return self.coordinator.expected_speeds.get(self.port, 0)

    @property
    def is_on(self) -> bool | None:
        """Return true when the link is missing or slower than expected."""
        status = self.port_status
        if status is None:
            return None
        return link_degraded(status, self.expected_speed)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Expected and current speed."""
        status = self.port_status
        return {
            "expected_speed": self.expected_speed,
            "speed": (status.speed if status.link else 0) if status else None,
        }
