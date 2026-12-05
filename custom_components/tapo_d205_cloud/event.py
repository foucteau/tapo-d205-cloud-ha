"""One event entity for each eligible physical doorbell."""

from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN
from .coordinator import ring_signal, status_signal


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities(
        D205RingEvent(entry.entry_id, coordinator, device)
        for device in coordinator.buffer.devices.values()
    )


class D205RingEvent(EventEntity):
    """Update on each fresh ringEvent, never on a missed ring."""

    _attr_has_entity_name = True
    _attr_translation_key = "doorbell"
    _attr_device_class = EventDeviceClass.DOORBELL
    _attr_event_types = ["ring"]
    _attr_should_poll = False

    def __init__(self, entry_id, coordinator, device):
        self._entry_id = entry_id
        self._coordinator = coordinator
        self._device_key = device.device_id.casefold()
        self._attr_unique_id = f"{entry_id}_{self._device_key}_ring"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._device_key)},
            manufacturer="TP-Link",
            model="Tapo D205 V1",
            name=device.alias,
            hw_version=device.hw_version,
            sw_version=device.fw_version or None,
        )

    @property
    def available(self):
        return self._coordinator.available

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(self.hass, ring_signal(self._entry_id, self._device_key), self._ring)
        )
        self.async_on_remove(
            async_dispatcher_connect(self.hass, status_signal(self._entry_id), self._status)
        )

    @callback
    def _ring(self, data):
        self._trigger_event("ring", {"ring_time": data["ring_time"]})
        self.async_write_ha_state()

    @callback
    def _status(self):
        self.async_write_ha_state()
