"""Base entities of the Netgear JGS524PE integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import ChildDeviceInfo, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import PortRates, PortStatistics, PortStatus
from .const import DOMAIN
from .coordinator import JGS524PECoordinator


class JGS524PEEntity(CoordinatorEntity[JGS524PECoordinator]):
    """An entity of the switch device."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: JGS524PECoordinator, description: EntityDescription
    ) -> None:
        """Attach the entity to the switch device."""
        super().__init__(coordinator)
        self.entity_description = description
        uid = coordinator.config_entry.unique_id
        self._attr_unique_id = f"{uid}_{description.key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, str(uid))})


class JGS524PEPortEntity(CoordinatorEntity[JGS524PECoordinator]):
    """An entity of one port, attached to the port's child device."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: JGS524PECoordinator,
        description: EntityDescription,
        port: int,
    ) -> None:
        """Attach the entity to the device of its port."""
        super().__init__(coordinator)
        self.entity_description = description
        self.port = port
        uid = coordinator.config_entry.unique_id
        self._attr_unique_id = f"{uid}_port_{port}_{description.key}"
        label = self.port_status.label if self.port_status else ""
        assert coordinator.main_device_id is not None
        # Built in one call: setting keys afterwards is deprecated since device
        # infos became dataclasses (Home Assistant 2026.12).
        identifiers = {(DOMAIN, f"{uid}_port_{port}")}
        parent = coordinator.main_device_id
        self._attr_device_info = (
            ChildDeviceInfo(
                identifiers=identifiers, parent_device_id=parent, name=label
            )
            if label
            else ChildDeviceInfo(
                identifiers=identifiers,
                parent_device_id=parent,
                translation_key="port",
                translation_placeholders={"port": str(port)},
            )
        )

    @property
    def port_status(self) -> PortStatus | None:
        """Last status of the port."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.switch.ports.get(self.port)

    @property
    def port_statistics(self) -> PortStatistics | None:
        """Last counters of the port."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.switch.statistics.get(self.port)

    @property
    def port_rates(self) -> PortRates | None:
        """Last traffic of the port."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.rates.get(self.port)

    @property
    def available(self) -> bool:
        """Available while the port is in the last reading."""
        return super().available and self.port_status is not None
