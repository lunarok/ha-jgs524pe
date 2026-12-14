"""Config flow of the Netgear JGS524PE integration."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_HOST, CONF_PASSWORD
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import voluptuous as vol

from .api import (
    CannotConnect,
    InvalidAuth,
    JGS524PEClient,
    JGS524PEError,
    SwitchInfo,
    UnsupportedModel,
    check_model,
)
from .const import (
    CONF_EXPECTED_SPEEDS,
    CONF_PROTECTED_PORTS,
    CONF_SCAN_INTERVAL,
    CONF_TRAFFIC_PORTS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    EXPECTED_SPEEDS,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)
from .coordinator import JGS524PEConfigEntry

_LOGGER = logging.getLogger(__name__)

DOCS_URL = (
    "https://github.com/lunarok/ha-jgs524pe/blob/main/docs/{lang}/configuration.md"
)
DOCS_LANGUAGES = ("en", "fr")


def docs_placeholders(language: str | None) -> dict[str, str]:
    """Link to the configuration page in the language of Home Assistant.

    Every translation uses the same placeholder name; only its value changes.
    """
    lang = (language or "en").split("-")[0].lower()
    return {"docs_url": DOCS_URL.format(lang=lang if lang in DOCS_LANGUAGES else "en")}


PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


async def _validate(
    host: str, password: str
) -> tuple[SwitchInfo | None, dict[str, str]]:
    """Log in and read the switch information."""
    client = JGS524PEClient(host, password)
    try:
        info = await client.async_get_info()
        check_model(info)
    except CannotConnect:
        return None, {"base": "cannot_connect"}
    except InvalidAuth:
        return None, {"base": "invalid_auth"}
    except UnsupportedModel:
        return None, {"base": "unsupported_model"}
    except JGS524PEError:
        _LOGGER.exception("Unexpected answer from the switch")
        return None, {"base": "unknown"}
    return info, {}


class JGS524PEConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a Netgear JGS524PE switch."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(entry: JGS524PEConfigEntry) -> JGS524PEOptionsFlow:
        """Return the options flow."""
        return JGS524PEOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the address and the password."""
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            info, errors = await _validate(host, user_input[CONF_PASSWORD])
            if info is not None:
                await self.async_set_unique_id(dr.format_mac(info.mac))
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})
                return self.async_create_entry(
                    title=info.name or info.model,
                    data={CONF_HOST: host, CONF_PASSWORD: user_input[CONF_PASSWORD]},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_HOST): TextSelector(),
                        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
                    }
                ),
                user_input,
            ),
            description_placeholders=docs_placeholders(self.hass.config.language),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Handle a password refused by the switch."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the new password."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            info, errors = await _validate(
                entry.data[CONF_HOST], user_input[CONF_PASSWORD]
            )
            if info is not None:
                await self.async_set_unique_id(dr.format_mac(info.mac))
                self._abort_if_unique_id_mismatch(reason="wrong_switch")
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD]}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR}),
            description_placeholders={"host": entry.data[CONF_HOST]},
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the address (or the password) of the switch."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            info, errors = await _validate(host, user_input[CONF_PASSWORD])
            if info is not None:
                await self.async_set_unique_id(dr.format_mac(info.mac))
                self._abort_if_unique_id_mismatch(reason="wrong_switch")
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={
                        CONF_HOST: host,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                    },
                )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_HOST): TextSelector(),
                        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
                    }
                ),
                user_input or {CONF_HOST: entry.data[CONF_HOST]},
            ),
            errors=errors,
        )


def expected_speed_key(speed: int) -> str:
    """Option key of the ports expected at a speed."""
    return f"ports_{speed}"


class JGS524PEOptionsFlow(OptionsFlowWithReload):
    """Polling, protected ports, traffic ports and expected speeds."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input[CONF_SCAN_INTERVAL] = int(user_input[CONF_SCAN_INTERVAL])
            speeds = user_input.get(CONF_EXPECTED_SPEEDS, {})
            seen: set[str] = set()
            twice: set[str] = set()
            for speed in EXPECTED_SPEEDS:
                ports = set(speeds.get(expected_speed_key(speed), []))
                twice |= seen & ports
                seen |= ports
            if twice:
                errors["base"] = "expected_speed_twice"
            else:
                return self.async_create_entry(data=user_input)

        entry: JGS524PEConfigEntry = self.config_entry
        count = entry.runtime_data.spec.ports if hasattr(entry, "runtime_data") else 24
        ports = [str(port) for port in range(1, count + 1)]
        port_selector = SelectSelector(
            SelectSelectorConfig(
                options=ports, multiple=True, mode=SelectSelectorMode.DROPDOWN
            )
        )
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=MIN_SCAN_INTERVAL,
                        max=MAX_SCAN_INTERVAL,
                        step=1,
                        unit_of_measurement="min",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Optional(CONF_PROTECTED_PORTS, default=[]): port_selector,
                vol.Optional(CONF_TRAFFIC_PORTS, default=[]): port_selector,
                vol.Required(CONF_EXPECTED_SPEEDS): section(
                    vol.Schema(
                        {
                            vol.Optional(
                                expected_speed_key(speed), default=[]
                            ): port_selector
                            for speed in EXPECTED_SPEEDS
                        }
                    ),
                    {"collapsed": not entry.options.get(CONF_EXPECTED_SPEEDS)},
                ),
            }
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or entry.options
            ),
            errors=errors,
        )
