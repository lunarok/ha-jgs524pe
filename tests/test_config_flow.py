"""Tests for the config flow of the Netgear JGS524PE integration."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_HOST, CONF_PASSWORD
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.device_registry import format_mac
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.jgs524pe.const import (
    CONF_EXPECTED_SPEEDS,
    CONF_PROTECTED_PORTS,
    CONF_SCAN_INTERVAL,
    CONF_TRAFFIC_PORTS,
    DOMAIN,
)

from .fake_switch import MAC, PASSWORD, FakeSwitch

pytestmark = pytest.mark.usefixtures("socket_enabled")


async def test_user_flow(hass: HomeAssistant, host: str) -> None:
    """A switch is added with its MAC address as unique id."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: f" {host} ", CONF_PASSWORD: PASSWORD}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Office switch"
    assert result["data"] == {CONF_HOST: host, CONF_PASSWORD: PASSWORD}
    assert result["result"].unique_id == format_mac(MAC)


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ({"password": "wrong"}, "invalid_auth"),
        ({"busy": True}, "invalid_auth"),
        ({"model": "GS108Ev3"}, "unsupported_model"),
    ],
)
async def test_user_flow_errors(
    hass: HomeAssistant, host: str, fake: FakeSwitch, change: dict, error: str
) -> None:
    """Each problem has its own error, and the flow can recover."""
    for key, value in change.items():
        setattr(fake, key, value)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: host, CONF_PASSWORD: PASSWORD}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}

    recovered = FakeSwitch()
    for key in change:
        setattr(fake, key, getattr(recovered, key))
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: host, CONF_PASSWORD: PASSWORD}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_user_flow_cannot_connect(hass: HomeAssistant) -> None:
    """Nothing answers at the address."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "127.0.0.1:9", CONF_PASSWORD: PASSWORD}
    )
    assert result["errors"] == {"base": "cannot_connect"}


async def test_already_configured(
    hass: HomeAssistant, host: str, config_entry: MockConfigEntry
) -> None:
    """The same switch cannot be added twice; its address is updated."""
    config_entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        config_entry, data={**config_entry.data, CONF_HOST: "192.0.2.99"}
    )
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: host, CONF_PASSWORD: PASSWORD}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert config_entry.data[CONF_HOST] == host


async def test_reauth(
    hass: HomeAssistant, fake: FakeSwitch, init_integration: MockConfigEntry
) -> None:
    """A new password is checked and saved."""
    fake.password = "new-password"
    result = await init_integration.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_PASSWORD: "still-wrong"}
    )
    assert result["errors"] == {"base": "invalid_auth"}
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_PASSWORD: "new-password"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert init_integration.data[CONF_PASSWORD] == "new-password"


async def test_reconfigure(
    hass: HomeAssistant, host: str, init_integration: MockConfigEntry
) -> None:
    """The address can change, for the same switch only."""
    result = await init_integration.start_reconfigure_flow(hass)
    assert result["step_id"] == "reconfigure"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: host, CONF_PASSWORD: PASSWORD}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"


async def test_reconfigure_other_switch(
    hass: HomeAssistant, fake: FakeSwitch, host: str, init_integration: MockConfigEntry
) -> None:
    """Another switch (other MAC) is refused."""
    result = await init_integration.start_reconfigure_flow(hass)
    fake.mac = "00:00:5E:00:53:02"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: host, CONF_PASSWORD: PASSWORD}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "wrong_switch"


async def test_options(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """Options are saved and the entry reloaded."""
    result = await hass.config_entries.options.async_init(init_integration.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_SCAN_INTERVAL: 2.0,
            CONF_PROTECTED_PORTS: ["1", "24"],
            CONF_TRAFFIC_PORTS: ["3"],
            CONF_EXPECTED_SPEEDS: {"ports_1000": ["1"], "ports_100": ["2"]},
        },
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert init_integration.options == {
        CONF_SCAN_INTERVAL: 2,
        CONF_PROTECTED_PORTS: ["1", "24"],
        CONF_TRAFFIC_PORTS: ["3"],
        CONF_EXPECTED_SPEEDS: {
            "ports_1000": ["1"],
            "ports_100": ["2"],
            "ports_10": [],
        },
    }


async def test_options_port_expected_twice(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """A port cannot have two expected speeds."""
    result = await hass.config_entries.options.async_init(init_integration.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_SCAN_INTERVAL: 5,
            CONF_EXPECTED_SPEEDS: {"ports_1000": ["1", "2"], "ports_100": ["2"]},
        },
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "expected_speed_twice"}


@pytest.mark.parametrize(
    ("language", "lang"), [("en", "en"), ("fr", "fr"), ("fr-CA", "fr"), ("de", "en")]
)
async def test_docs_link_follows_the_language(
    hass: HomeAssistant, language: str, lang: str
) -> None:
    """The documentation link uses one placeholder, in the user's language."""
    hass.config.language = language
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["description_placeholders"] == {
        "docs_url": "https://github.com/lunarok/ha-jgs524pe/blob/main/docs/"
        f"{lang}/configuration.md"
    }
