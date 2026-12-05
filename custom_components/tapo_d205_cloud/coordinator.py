"""Polling lifecycle and Home Assistant event dispatch."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
import logging
from time import time_ns

from homeassistant.helpers.dispatcher import async_dispatcher_send

from .cloud import AuthError, CloudClient, CloudError, SessionExpired
from .const import DOMAIN, EVENT_RING, LOOKBACK_MS
from .events import RingBuffer

_LOGGER = logging.getLogger(__name__)


def now_ms() -> int:
    return time_ns() // 1_000_000


def ring_signal(entry_id: str, device_key: str) -> str:
    return f"{DOMAIN}_{entry_id}_ring_{device_key}"


def status_signal(entry_id: str) -> str:
    return f"{DOMAIN}_{entry_id}_status"


class RingCoordinator:
    """One polling task for an entire enrolled account."""

    def __init__(self, hass, entry, client: CloudClient, period: int) -> None:
        self.hass = hass
        self.entry = entry
        self.client = client
        self.period = period
        self.buffer: RingBuffer | None = None
        self.available = True
        self.task: asyncio.Task | None = None

    async def prime(self) -> bool:
        """Verify account/device and seed the cache, without a bus event."""
        await self.client.login()
        devices = await self.client.devices()
        if not devices:
            return False
        start = now_ms()
        self.buffer = RingBuffer(devices, start)
        rows = await self.client.notifications(start, start)
        self.buffer.ingest(rows, start, baseline=True)
        return True

    def start(self) -> None:
        self.task = self.entry.async_create_background_task(
            self.hass, self._loop(), f"{DOMAIN}_{self.entry.entry_id}"
        )

    async def stop(self) -> None:
        if self.task is None:
            return
        self.task.cancel()
        await asyncio.gather(self.task, return_exceptions=True)
        self.task = None

    def _status(self, available: bool) -> None:
        if available != self.available:
            self.available = available
            async_dispatcher_send(self.hass, status_signal(self.entry.entry_id))

    async def _read(self):
        now = now_ms()
        try:
            rows = await self.client.notifications(now, now - LOOKBACK_MS)
        except SessionExpired:
            await self.client.login()
            now = now_ms()
            rows = await self.client.notifications(now, now - LOOKBACK_MS)
        return now, rows

    async def _loop(self) -> None:
        assert self.buffer is not None
        delay = self.period
        while True:
            await asyncio.sleep(delay)
            try:
                now, rows = await self._read()
            except AuthError:
                self._status(False)
                self.entry.async_start_reauth(self.hass)
                return
            except CloudError as error:
                if self.available:
                    _LOGGER.warning("Lecture Tapo temporairement indisponible : %s", error)
                self._status(False)
                delay = min(max(delay * 2, 15), 300)
                continue
            self._status(True)
            delay = self.period
            for ring in self.buffer.ingest(rows, now - LOOKBACK_MS):
                event_time = datetime.fromtimestamp(ring.time_ms / 1000, tz=timezone.utc)
                data = {"device_name": ring.device.alias, "ring_time": event_time.isoformat()}
                async_dispatcher_send(
                    self.hass, ring_signal(self.entry.entry_id, ring.device.device_id.casefold()), data
                )
                self.hass.bus.async_fire(EVENT_RING, data)
