"""Button für den manuellen Abruf."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import WettercomCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([WettercomFetchButton(entry.runtime_data)])


class WettercomFetchButton(ButtonEntity):
    _attr_name = "wetter.com jetzt abrufen"
    _attr_icon = "mdi:cloud-download"

    def __init__(self, coordinator: WettercomCoordinator) -> None:
        self._coordinator = coordinator
        self._attr_unique_id = f"{DOMAIN}_fetch_now"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, DOMAIN)},
            name="wetter.com Sonnenstunden",
            manufacturer="Meteonomiqs / wetter.com",
        )

    async def async_press(self) -> None:
        await self._coordinator.async_fetch(manual=True)
