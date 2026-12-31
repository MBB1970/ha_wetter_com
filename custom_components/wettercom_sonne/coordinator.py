"""Coordinator: Abruf der wetter.com-API, Monatszähler und Speicherung."""
from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    API_URL,
    CONF_INCLUDE_TODAY,
    CONF_MONTHLY_LIMIT,
    DEFAULT_INCLUDE_TODAY,
    DEFAULT_MONTHLY_LIMIT,
    DOMAIN,
    MAX_DAYS,
)

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1


class WettercomCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Hält Tageswerte der Sonnenstunden und den Abfragezähler."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=None)
        self.entry = entry
        self._store: Store = Store(hass, STORAGE_VERSION, f"{DOMAIN}_{entry.entry_id}")
        self._lock = asyncio.Lock()
        self.month: str = dt_util.now().strftime("%Y-%m")
        self.request_count: int = 0
        self.last_fetch = None
        self.days: list[dict[str, Any]] = []

    # ---------- Eigenschaften ----------
    @property
    def monthly_limit(self) -> int:
        return int(self.entry.options.get(CONF_MONTHLY_LIMIT, DEFAULT_MONTHLY_LIMIT))

    @property
    def remaining(self) -> int:
        return max(self.monthly_limit - self.request_count, 0)

    def sun_sum(self, n: int) -> float:
        return round(sum(d["sun_hours"] for d in self.days[:n]), 1)

    # ---------- Laden / Speichern ----------
    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.month = data.get("month", self.month)
        self.request_count = int(data.get("count", 0))
        last = data.get("last_fetch")
        self.last_fetch = dt_util.parse_datetime(last) if last else None
        self.days = data.get("days", [])
        self._rollover()
        self.async_set_updated_data(self._snapshot())

    async def _save(self) -> None:
        await self._store.async_save(
            {
                "month": self.month,
                "count": self.request_count,
                "last_fetch": self.last_fetch.isoformat() if self.last_fetch else None,
                "days": self.days,
            }
        )

    def _rollover(self) -> None:
        """Zähler am Monatswechsel zurücksetzen."""
        current = dt_util.now().strftime("%Y-%m")
        if current != self.month:
            self.month = current
            self.request_count = 0

    def _snapshot(self) -> dict[str, Any]:
        return {"count": self.request_count, "days": self.days, "month": self.month}

    async def _async_update_data(self) -> dict[str, Any]:
        return self._snapshot()

    # ---------- Abruf ----------
    async def async_fetch(self, manual: bool = False) -> None:
        """Einmal die API abfragen (zählt gegen das Monatskontingent)."""
        async with self._lock:
            self._rollover()
            if self.request_count >= self.monthly_limit:
                msg = (
                    f"Monatslimit von {self.monthly_limit} Abfragen erreicht, "
                    "es wurde nicht abgefragt."
                )
                _LOGGER.warning(msg)
                self.async_set_updated_data(self._snapshot())
                if manual:
                    raise HomeAssistantError(msg)
                return

            # Zähler vor dem Aufruf erhöhen: auch fehlgeschlagene Aufrufe zählen mit
            self.request_count += 1
            await self._save()
            self.async_set_updated_data(self._snapshot())

            url = API_URL.format(
                lat=self.entry.data[CONF_LATITUDE], lon=self.entry.data[CONF_LONGITUDE]
            )
            headers = {
                "x-api-key": self.entry.data[CONF_API_KEY],
                "Accept-Language": "de-DE",
            }
            session = async_get_clientsession(self.hass)
            try:
                async with session.get(
                    url,
                    params={"frequency": "daily"},
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as resp:
                    if resp.status in (401, 403):
                        raise HomeAssistantError(
                            f"wetter.com API: Zugriff verweigert (HTTP {resp.status}), "
                            "API-Key prüfen."
                        )
                    if resp.status == 429:
                        raise HomeAssistantError(
                            "wetter.com API: zu viele Anfragen (HTTP 429)."
                        )
                    resp.raise_for_status()
                    payload = await resp.json()
            except (aiohttp.ClientError, asyncio.TimeoutError) as err:
                raise HomeAssistantError(f"wetter.com API nicht erreichbar: {err}") from err

            days = self._parse(payload)
            if not days:
                raise HomeAssistantError("wetter.com API: keine Tageswerte in der Antwort.")

            self.days = days
            self.last_fetch = dt_util.utcnow()
            await self._save()
            self.async_set_updated_data(self._snapshot())

    def _parse(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        daily = (payload.get("frequency") or {}).get("daily") or []
        today = dt_util.now().strftime("%Y-%m-%d")
        include_today = self.entry.options.get(CONF_INCLUDE_TODAY, DEFAULT_INCLUDE_TODAY)
        days: list[dict[str, Any]] = []
        for item in daily:
            date = item.get("date")
            sun = (item.get("parameters") or {}).get("sun_hours")
            if date is None or sun is None:
                continue
            if date < today or (date == today and not include_today):
                continue
            days.append({"date": date, "sun_hours": float(sun)})
        return days[:MAX_DAYS]
