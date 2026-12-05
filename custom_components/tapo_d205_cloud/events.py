"""Independent notification filtering and bounded, per-device deduplication."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from typing import Any

from .cloud import Doorbell, timestamp_ms


@dataclass(frozen=True)
class Ring:
    device: Doorbell
    time_ms: int
    message_id: str


class RingBuffer:
    """Never replay old messages after startup or emit missed-call notifications."""

    def __init__(self, devices: dict[str, Doorbell], start_ms: int) -> None:
        self.devices = devices
        self.start_ms = start_ms
        self._seen: OrderedDict[tuple[str, str], None] = OrderedDict()

    def _parse(self, row: dict[str, Any]) -> Ring | None:
        if row.get("msgType") != "ringEvent":
            return None
        attachment = row.get("attachments")
        if not isinstance(attachment, dict):
            return None
        key = str(attachment.get("deviceId") or "").strip().casefold()
        device = self.devices.get(key)
        if device is None and not key and str(attachment.get("deviceModel") or "").upper() == "D205":
            alias = attachment.get("alias")
            matches = [item for item in self.devices.values() if item.alias == alias]
            device = matches[0] if len(matches) == 1 else None
        time_ms = timestamp_ms(row)
        if device is None or not time_ms:
            return None
        message_id = str(row.get("msgId") or attachment.get("msgId") or f"time:{time_ms}")
        return Ring(device, time_ms, message_id)

    def ingest(
        self, rows: list[dict[str, Any]], minimum_ms: int, *, baseline: bool = False
    ) -> list[Ring]:
        """Seed the cache or emit unseen presses in chronological order."""
        parsed = [ring for row in rows if (ring := self._parse(row)) is not None]
        threshold = max(minimum_ms, self.start_ms)
        result = []
        for ring in sorted(parsed, key=lambda item: item.time_ms):
            key = (ring.device.device_id.casefold(), ring.message_id)
            if key in self._seen:
                continue
            self._seen[key] = None
            if not baseline and ring.time_ms >= threshold:
                result.append(ring)
        while len(self._seen) > 1024:
            self._seen.popitem(last=False)
        return result
