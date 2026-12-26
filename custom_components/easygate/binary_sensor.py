"""Binary sensor entities for EasyGate gate online status."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up EasyGate connectivity sensors."""
    bundle = hass.data[DOMAIN][entry.entry_id]
    coordinator = bundle["coordinator"]

    async_add_entities(
        [EasyGateConnectivitySensor(coordinator, device_id) for device_id in coordinator.data]
    )


class EasyGateConnectivitySensor(CoordinatorEntity, BinarySensorEntity):
    """Shows whether the EasyGate controller is currently online."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator)
        self._device_id = device_id
        gate = coordinator.data.get(device_id, {})
        gate_name = gate.get("name", device_id)

        self._attr_name = f"{gate_name} Online"
        self._attr_unique_id = f"{device_id}_online"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=gate_name,
            manufacturer="Creacell",
            model=str(gate["device_hw"]) if gate.get("device_hw") is not None else "EasyGate Controller",
        )

    @property
    def is_on(self) -> bool:
        """Return True if the gate controller is connected."""
        gate = self.coordinator.data.get(self._device_id, {})
        return bool(gate.get("is_listening", False))
