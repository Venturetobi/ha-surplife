import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from .const import DOMAIN, DEFAULT_PORT
from .client import SurpLifeClient

_LOGGER = logging.getLogger(__name__)


class SurpLifeConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host, port = user_input[CONF_HOST], user_input["port"]
            client = SurpLifeClient(host, port)
            try:
                await self.hass.async_add_executor_job(client.get_state)
                await self.async_set_unique_id(f"{host}_{port}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"SurpLife {host}",
                    data={"host": host, "port": port},
                )
            except Exception as err:
                _LOGGER.warning("SurpLife connection test failed: %s", err)
                errors["base"] = "cannot_connect"
            finally:
                await self.hass.async_add_executor_job(client.close)
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default="192.168.178.101"): str,
                vol.Optional("port", default=DEFAULT_PORT): vol.All(
                    int, vol.Range(min=1, max=65535)
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
