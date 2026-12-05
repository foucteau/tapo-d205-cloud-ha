"""Tapo D205 V1 reuses Home Assistant's HTTP session and config entry."""

async def async_setup_entry(hass, entry):
    from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, Platform
    from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
    from homeassistant.helpers.aiohttp_client import async_get_clientsession

    from .cloud import AuthError, CloudClient, CloudError, SessionExpired
    from .config_flow import CONF_TERMINAL
    from .const import CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL
    from .coordinator import RingCoordinator

    client = CloudClient(
        async_get_clientsession(hass), entry.data[CONF_EMAIL], entry.data[CONF_PASSWORD],
        entry.data[CONF_TERMINAL],
    )
    coordinator = RingCoordinator(
        hass, entry, client, entry.options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)
    )
    try:
        if not await coordinator.prime():
            raise ConfigEntryNotReady("Aucune sonnette Tapo D205 V1 trouvee sur le compte")
    except SessionExpired as error:
        raise ConfigEntryNotReady(str(error)) from None
    except AuthError as error:
        raise ConfigEntryAuthFailed(str(error)) from None
    except CloudError as error:
        raise ConfigEntryNotReady(str(error)) from None
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.EVENT])
    entry.async_on_unload(entry.add_update_listener(_reload))
    coordinator.start()
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    from homeassistant.const import Platform

    if not await hass.config_entries.async_unload_platforms(entry, [Platform.EVENT]):
        return False
    await entry.runtime_data.stop()
    return True
