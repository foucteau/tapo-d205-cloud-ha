"""Home Assistant configuration, options, and reauthentication."""

from time import time_ns
from uuid import uuid4

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .cloud import AuthError, CloudClient, CloudError, SessionExpired
from .const import CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL, DOMAIN

CONF_TERMINAL = "terminal_uuid"
PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class TapoD205ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up an existing TP-Link account without account changes."""

    VERSION = 1

    async def _validate(self, email, password, terminal):
        client = CloudClient(async_get_clientsession(self.hass), email, password, terminal)
        try:
            await client.login()
            devices = await client.devices()
            if not devices:
                return "no_d205_v1"
            now = time_ns() // 1_000_000
            await client.notifications(now, now)
        except SessionExpired:
            return "cannot_connect"
        except AuthError:
            return "invalid_auth"
        except CloudError:
            return "cannot_connect"
        return None

    @staticmethod
    def _schema(email=""):
        return vol.Schema(
            {
                vol.Required(CONF_EMAIL, default=email): str,
                vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
            }
        )

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            password = user_input[CONF_PASSWORD]
            await self.async_set_unique_id(email.casefold())
            self._abort_if_unique_id_configured()
            terminal = str(uuid4())
            error = await self._validate(email, password, terminal)
            if error is None:
                return self.async_create_entry(
                    title="Tapo D205 V1",
                    data={CONF_EMAIL: email, CONF_PASSWORD: password, CONF_TERMINAL: terminal},
                )
            errors["base"] = error
        return self.async_show_form(
            step_id="user", data_schema=self._schema((user_input or {}).get(CONF_EMAIL, "")), errors=errors
        )

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        entry = self._get_reauth_entry()
        errors = {}
        if user_input is not None:
            email = entry.data[CONF_EMAIL]
            password = user_input[CONF_PASSWORD]
            error = await self._validate(email, password, entry.data[CONF_TERMINAL])
            if error is None:
                return self.async_update_reload_and_abort(entry, data_updates={CONF_PASSWORD: password})
            errors["base"] = error
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR}),
            errors=errors,
        )

    @staticmethod
    def async_get_options_flow(config_entry):
        return PollOptionsFlow()


class PollOptionsFlow(config_entries.OptionsFlow):
    """Set the delay between successful cloud reads."""

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_POLL_INTERVAL,
                        default=self.config_entry.options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL),
                    ): vol.All(vol.Coerce(int), vol.Range(min=5, max=60))
                }
            ),
        )
