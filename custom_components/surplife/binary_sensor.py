"""Live power status from the SurpLife controller."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SurpLifePowerStatus(data["client"], data["coordinator"])])


class SurpLifePowerStatus(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Lichtstatus"
    _attr_device_class = BinarySensorDeviceClass.LIGHT

    def __init__(self, client, coordinator):
        super().__init__(coordinator)
        self._attr_unique_id = f"{client.host}_{client.port}_power_status"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{client.host}_{client.port}")},
            name="SurpLife Controller", manufacturer="SurpLife", model="ZG-BK38",
        )

    @property
    def is_on(self):
        return bool(self.coordinator.data.get("is_on", False))
