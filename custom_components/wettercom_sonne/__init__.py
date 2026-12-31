"""wetter.com Sonnenstunden."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .const import CONF_FETCH_TIME, DEFAULT_FETCH_TIME
from .coordinator import WettercomCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BUTTON]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = WettercomCoordinator(hass, entry)
    await coordinator.async_load()
    entry.runtime_data = coordinator

    fetch_time = dt_util.parse_time(entry.options.get(CONF_FETCH_TIME, DEFAULT_FETCH_TIME))
    if fetch_time is None:
        fetch_time = dt_util.parse_time(DEFAULT_FETCH_TIME)

    @callback
    def _scheduled(_now) -> None:
        async def _run() -> None:
            try:
                await coordinator.async_fetch(manual=False)
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Geplanter wetter.com-Abruf fehlgeschlagen: %s", err)

        hass.async_create_task(_run())

    entry.async_on_unload(
        async_track_time_change(
            hass,
            _scheduled,
            hour=fetch_time.hour,
            minute=fetch_time.minute,
            second=fetch_time.second,
        )
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_update_listener))
    return True


async def _update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
