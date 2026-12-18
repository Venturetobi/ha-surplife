"""SurpLife LAN integration setup."""
import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .client import SurpLifeClient, SurpLifeError

PLATFORMS = ["binary_sensor", "number", "switch"]
_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    client = SurpLifeClient(entry.data["host"], entry.data["port"])
    # Remove the obsolete light platform entity from older versions.
    registry = er.async_get(hass)
    legacy_unique_id = f"{client.host}_{client.port}_light"
    legacy_entity_id = registry.async_get_entity_id("light", DOMAIN, legacy_unique_id)
    if legacy_entity_id:
        registry.async_remove(legacy_entity_id)

    # Give the entities stable, alphabetically sortable IDs.
    # Existing unique IDs are retained; only entity_id values are migrated.
    ordered_entities = [
        ("switch", f"{client.host}_{client.port}_power_switch", "surplife_01_licht"),
        ("number", f"{client.host}_{client.port}_red", "surplife_02_rot"),
        ("number", f"{client.host}_{client.port}_green", "surplife_03_gruen"),
        ("number", f"{client.host}_{client.port}_blue", "surplife_04_blau"),
        ("number", f"{client.host}_{client.port}_white", "surplife_05_weiss"),
        ("binary_sensor", f"{client.host}_{client.port}_power_status", "surplife_06_lichtstatus"),
    ]
    for entity_domain, unique_id, object_id in ordered_entities:
        old_entity_id = registry.async_get_entity_id(entity_domain, DOMAIN, unique_id)
        new_entity_id = f"{entity_domain}.{object_id}"
        if old_entity_id and old_entity_id != new_entity_id:
            if registry.async_get(new_entity_id) is None:
                registry.async_update_entity(old_entity_id, new_entity_id=new_entity_id)
            else:
                _LOGGER.warning(
                    "SurpLife: Ziel-Entitäts-ID %s ist bereits belegt; "
                    "lasse %s unverändert", new_entity_id, old_entity_id
                )

    async def async_update_data():
        try:
            return await hass.async_add_executor_job(client.get_state)
        except Exception as err:
            raise UpdateFailed(f"SurpLife-Statusabfrage fehlgeschlagen: {err}") from err

    coordinator = DataUpdateCoordinator(
        hass, _LOGGER, name="SurpLife",
        update_method=async_update_data,
        update_interval=timedelta(milliseconds=500),
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "client": client,
        "coordinator": coordinator,
    }
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        data = hass.data[DOMAIN].pop(entry.entry_id, None)
        if data:
            await hass.async_add_executor_job(data["client"].close)
    return ok
