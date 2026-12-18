"""SurpLife RGBW channel controls.

The sliders use a local shared channel cache and do not depend on status polling.
"""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.helpers.device_registry import DeviceInfo
from .const import DOMAIN

CHANNELS = (
    ("red", "Rot", 0),
    ("green", "Grün", 1),
    ("blue", "Blau", 2),
    ("white", "Weiß", 3),
)


async def async_setup_entry(hass, entry, async_add_entities):
    client = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        SurpLifeChannel(client, key, label, index)
        for key, label, index in CHANNELS
    ])


class SurpLifeChannel(NumberEntity):
    _attr_native_min_value = 0
    _attr_native_max_value = 255
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER
    _attr_has_entity_name = True

    def __init__(self, client, key, label, index):
        self.client = client
        self.key = key
        self.index = index
        self._attr_name = label
        self._attr_unique_id = f"{client.host}_{client.port}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{client.host}_{client.port}")},
            name="SurpLife Controller",
            manufacturer="SurpLife",
            model="ZG-BK38 (RGBW experimentell)",
        )

    @property
    def native_value(self):
        return self.client.get_channel(self.index)

    async def async_set_native_value(self, value):
        await self.hass.async_add_executor_job(
            self.client.set_channel, self.index, int(value)
        )
        self.async_write_ha_state()
