"""Config Flow."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_API_KEY, CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_FETCH_TIME,
    CONF_INCLUDE_TODAY,
    CONF_MONTHLY_LIMIT,
    DEFAULT_FETCH_TIME,
    DEFAULT_INCLUDE_TODAY,
    DEFAULT_MONTHLY_LIMIT,
    DOMAIN,
)


class WettercomConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(
                title="wetter.com Sonnenstunden",
                data={
                    CONF_API_KEY: user_input[CONF_API_KEY].strip(),
                    CONF_LATITUDE: float(user_input[CONF_LATITUDE]),
                    CONF_LONGITUDE: float(user_input[CONF_LONGITUDE]),
                },
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_API_KEY): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required(
                    CONF_LATITUDE, default=self.hass.config.latitude
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=-90, max=90, step="any", mode=selector.NumberSelectorMode.BOX
                    )
                ),
                vol.Required(
                    CONF_LONGITUDE, default=self.hass.config.longitude
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=-180, max=180, step="any", mode=selector.NumberSelectorMode.BOX
                    )
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return WettercomOptionsFlow()


class WettercomOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        opts = self.config_entry.options
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_MONTHLY_LIMIT,
                    default=opts.get(CONF_MONTHLY_LIMIT, DEFAULT_MONTHLY_LIMIT),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=1, max=100000, step=1, mode=selector.NumberSelectorMode.BOX
                    )
                ),
                vol.Required(
                    CONF_FETCH_TIME,
                    default=opts.get(CONF_FETCH_TIME, DEFAULT_FETCH_TIME),
                ): selector.TimeSelector(),
                vol.Required(
                    CONF_INCLUDE_TODAY,
                    default=opts.get(CONF_INCLUDE_TODAY, DEFAULT_INCLUDE_TODAY),
                ): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
