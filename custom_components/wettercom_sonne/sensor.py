"""Sensoren."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import WettercomCoordinator


@dataclass(frozen=True, kw_only=True)
class WettercomSensorDescription(SensorEntityDescription):
    value_fn: Callable[[WettercomCoordinator], Any]
    attrs_fn: Callable[[WettercomCoordinator], dict[str, Any]] | None = None


SENSORS: tuple[WettercomSensorDescription, ...] = (
    WettercomSensorDescription(
        key="sun_8d",
        name="Sonnenstunden 8 Tage",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=1,
        icon="mdi:weather-sunny",
        value_fn=lambda c: c.sun_sum(8) if c.days else None,
        attrs_fn=lambda c: {"tage_gezaehlt": len(c.days[:8])},
    ),
    WettercomSensorDescription(
        key="sun_14d",
        name="Sonnenstunden 14 Tage",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=1,
        icon="mdi:weather-sunny",
        value_fn=lambda c: c.sun_sum(14) if c.days else None,
        attrs_fn=lambda c: {"tage_gezaehlt": len(c.days[:14])},
    ),
    WettercomSensorDescription(
        key="sun_daily",
        name="Sonnenstunden Tageswerte",
        icon="mdi:calendar-today",
        value_fn=lambda c: len(c.days) if c.days else None,
        attrs_fn=lambda c: {
            "tage": c.days,
            **{d["date"]: d["sun_hours"] for d in c.days},
        },
    ),
    WettercomSensorDescription(
        key="requests",
        name="wetter.com Abfragen Monat",
        icon="mdi:counter",
        value_fn=lambda c: c.request_count,
        attrs_fn=lambda c: {
            "monat": c.month,
            "limit": c.monthly_limit,
            "verbleibend": c.remaining,
        },
    ),
    WettercomSensorDescription(
        key="last_fetch",
        name="wetter.com letzter Abruf",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda c: c.last_fetch,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: WettercomCoordinator = entry.runtime_data
    async_add_entities(WettercomSensor(coordinator, d) for d in SENSORS)


class WettercomSensor(CoordinatorEntity[WettercomCoordinator], SensorEntity):
    entity_description: WettercomSensorDescription

    def __init__(
        self, coordinator: WettercomCoordinator, description: WettercomSensorDescription
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{DOMAIN}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, DOMAIN)},
            name="wetter.com Sonnenstunden",
            manufacturer="Meteonomiqs / wetter.com",
        )

    @property
    def native_value(self):
        return self.entity_description.value_fn(self.coordinator)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        return fn(self.coordinator) if fn else None
