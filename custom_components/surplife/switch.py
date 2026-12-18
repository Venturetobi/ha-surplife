"""SurpLife power switch synchronized with the shared status coordinator."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SurpLifePowerSwitch(data["client"], data["coordinator"])])


class SurpLifePowerSwitch(CoordinatorEntity, SwitchEntity):
    _attr_has_entity_name = True
    _attr_name = "Licht"

    def __init__(self, client, coordinator):
        super().__init__(coordinator)
        self.client = client
        self._attr_unique_id = f"{client.host}_{client.port}_power_switch"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{client.host}_{client.port}")},
            name="SurpLife Controller", manufacturer="SurpLife", model="ZG-BK38",
        )

    @property
    def is_on(self):
        return bool(self.coordinator.data.get("is_on", self.client.is_on()))

    async def async_turn_on(self, **kwargs):
        await self.hass.async_add_executor_job(self.client.set_power, True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs):
        await self.hass.async_add_executor_job(self.client.set_power, False)
        await self.coordinator.async_request_refresh()
