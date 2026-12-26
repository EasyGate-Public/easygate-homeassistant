"""Button entities for EasyGate gates."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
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
    """Set up EasyGate open buttons."""
    bundle = hass.data[DOMAIN][entry.entry_id]
    client = bundle["client"]
    coordinator = bundle["coordinator"]

    entities: list[EasyGateOpenButton] = []
    for device_id, gate in coordinator.data.items():
        entities.append(EasyGateOpenButton(coordinator, client, device_id, relay=1))
        relays = gate.get("relays")
        if isinstance(relays, list) and len(relays) > 1:
            entities.append(EasyGateOpenButton(coordinator, client, device_id, relay=2))

    async_add_entities(entities)


class EasyGateOpenButton(CoordinatorEntity, ButtonEntity):
    """Representation of an EasyGate Open button."""

    @property
    def available(self) -> bool:
        """Disable the Open button when the gate controller is offline."""
        gate = self.coordinator.data.get(self._device_id, {})
        return super().available and bool(gate.get("is_listening", False))

    _attr_icon = "mdi:gate"

    def __init__(self, coordinator, client, device_id: str, relay: int = 1) -> None:
        super().__init__(coordinator)
        self._client = client
        self._device_id = device_id
        self._relay = relay

        gate = coordinator.data.get(device_id, {})
        gate_name = gate.get("name", device_id)
        suffix = f" Relay {relay}" if relay > 1 else ""

        self._attr_name = f"{gate_name} Open{suffix}"
        self._attr_unique_id = f"{device_id}_open_r{relay}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=gate_name,
            manufacturer="Creacell",
            model=str(gate["device_hw"]) if gate.get("device_hw") is not None else "EasyGate Controller",
        )

    async def async_press(self) -> None:
        """Trigger the gate open command."""
        await self._client.async_open_gate(self._device_id, relay=self._relay)
