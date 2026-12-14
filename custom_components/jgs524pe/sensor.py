"""Sensors of the Netgear JGS524PE integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfDataRate, UnitOfInformation
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import TRAFFIC_KEYS
from .coordinator import ERRORS, JGS524PEConfigEntry, JGS524PECoordinator
from .entity import JGS524PEEntity, JGS524PEPortEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class PortSensorDescription(SensorEntityDescription):
    """Describe a sensor of a port."""

    value_fn: Callable[[JGS524PEPortEntity], Any]


@dataclass(frozen=True, kw_only=True)
class SwitchSensorDescription(SensorEntityDescription):
    """Describe a sensor of the switch."""

    value_fn: Callable[[JGS524PECoordinator], Any]
    attributes_fn: Callable[[JGS524PECoordinator], dict[str, Any]] | None = None
    always_available: bool = False


def _speed(entity: JGS524PEPortEntity) -> int | None:
    status = entity.port_status
    if status is None:
        return None
    return status.speed if status.link else 0


def _rate(name: str) -> Callable[[JGS524PEPortEntity], float | None]:
    def value(entity: JGS524PEPortEntity) -> float | None:
        rates = entity.port_rates
        return getattr(rates, name) if rates else None

    return value


def _counter(name: str) -> Callable[[JGS524PEPortEntity], int | None]:
    def value(entity: JGS524PEPortEntity) -> int | None:
        stats = entity.port_statistics
        return getattr(stats, name) if stats else None

    return value


PORT_SENSORS: tuple[PortSensorDescription, ...] = (
    PortSensorDescription(
        key="speed",
        translation_key="speed",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=_speed,
    ),
    PortSensorDescription(
        key="crc_errors",
        translation_key="crc_errors",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_counter("crc_errors"),
    ),
    PortSensorDescription(
        key="rx_rate",
        translation_key="rx_rate",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_registry_enabled_default=False,
        value_fn=_rate("rx_mbps"),
    ),
    PortSensorDescription(
        key="tx_rate",
        translation_key="tx_rate",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_registry_enabled_default=False,
        value_fn=_rate("tx_mbps"),
    ),
    PortSensorDescription(
        key="total_rate",
        translation_key="total_rate",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_registry_enabled_default=False,
        value_fn=_rate("total_mbps"),
    ),
    PortSensorDescription(
        key="rx_bytes",
        translation_key="rx_bytes",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=_counter("rx_bytes"),
    ),
    PortSensorDescription(
        key="tx_bytes",
        translation_key="tx_bytes",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=_counter("tx_bytes"),
    ),
)


def _connected_ports(coordinator: JGS524PECoordinator) -> int | None:
    if coordinator.data is None:
        return None
    return sum(1 for port in coordinator.data.switch.ports.values() if port.link)


def _crc_total(coordinator: JGS524PECoordinator) -> int | None:
    if coordinator.data is None:
        return None
    return sum(s.crc_errors for s in coordinator.data.switch.statistics.values())


def _crc_ports(coordinator: JGS524PECoordinator) -> dict[str, Any]:
    if coordinator.data is None:
        return {}
    return {
        "ports_with_errors": sorted(
            s.port for s in coordinator.data.switch.statistics.values() if s.crc_errors
        )
    }


def _next_attempt(coordinator: JGS524PECoordinator) -> datetime | None:
    return coordinator.next_attempt


SWITCH_SENSORS: tuple[SwitchSensorDescription, ...] = (
    SwitchSensorDescription(
        key="connected_ports",
        translation_key="connected_ports",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_connected_ports,
    ),
    SwitchSensorDescription(
        key="crc_errors",
        translation_key="crc_errors_total",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_crc_total,
        attributes_fn=_crc_ports,
    ),
    SwitchSensorDescription(
        key="last_error",
        translation_key="last_error",
        device_class=SensorDeviceClass.ENUM,
        options=ERRORS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda coordinator: coordinator.last_error,
        always_available=True,
    ),
    SwitchSensorDescription(
        key="next_attempt",
        translation_key="next_attempt",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_next_attempt,
        always_available=True,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: JGS524PEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [
        JGS524PESwitchSensor(coordinator, description) for description in SWITCH_SENSORS
    ]
    entities += [
        JGS524PEPortSensor(coordinator, description, port)
        for port in coordinator.port_numbers
        for description in PORT_SENSORS
    ]
    async_add_entities(entities)


class JGS524PESwitchSensor(JGS524PEEntity, SensorEntity):
    """A sensor of the switch."""

    entity_description: SwitchSensorDescription

    @property
    def available(self) -> bool:
        """Diagnostic sensors stay available to explain a failure."""
        return self.entity_description.always_available or super().available

    @property
    def native_value(self) -> Any:
        """Return the value."""
        return self.entity_description.value_fn(self.coordinator)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator)


class JGS524PEPortSensor(JGS524PEPortEntity, SensorEntity):
    """A sensor of a port."""

    entity_description: PortSensorDescription

    def __init__(
        self,
        coordinator: JGS524PECoordinator,
        description: PortSensorDescription,
        port: int,
    ) -> None:
        """Enable the traffic sensors of the traffic ports."""
        super().__init__(coordinator, description, port)
        if description.key in TRAFFIC_KEYS and port in coordinator.traffic_ports:
            self._attr_entity_registry_enabled_default = True

    @property
    def native_value(self) -> Any:
        """Return the value."""
        return self.entity_description.value_fn(self)
