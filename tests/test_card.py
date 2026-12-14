"""Tests for the card: static file, frontend module and websocket command."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.jgs524pe import card
from custom_components.jgs524pe.const import DOMAIN

from .fake_switch import FakeSwitch

pytestmark = pytest.mark.usefixtures("socket_enabled")


async def test_card_is_served_and_loaded(hass: HomeAssistant, hass_client) -> None:
    """The card is served from a versioned path and added as a frontend module."""
    with patch.object(card, "add_extra_js_url") as add_url:
        hass.data[card.DATA_EXTRA_MODULE_URL] = set()
        assert await async_setup_component(hass, DOMAIN, {})
        await hass.async_block_till_done()
    add_url.assert_called_once()
    url = add_url.call_args.args[1]
    assert url.startswith(f"/{DOMAIN}_static/")
    assert url.endswith(f"/{DOMAIN}-card.js")
    client = await hass_client()
    response = await client.get(url)
    assert response.status == 200
    assert "jgs524pe-card" in await response.text()


async def test_subscribe_ports(
    hass: HomeAssistant,
    hass_ws_client,
    fake: FakeSwitch,
    init_integration: MockConfigEntry,
) -> None:
    """The card receives the ports now and after a command."""
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/subscribe_ports", "entry_id": init_integration.entry_id}
    )
    result = await client.receive_json()
    assert result["success"]
    event = (await client.receive_json())["event"]
    assert event["entry_id"] == init_integration.entry_id
    assert event["port_count"] == 24
    assert event["connected"] is True
    port = event["ports"][0]
    assert port["port"] == 1
    assert port["poe"] is True
    assert port["link_entity"].startswith("binary_sensor.")
    assert port["switch_entity"].startswith("switch.")
    # Traffic sensors are disabled by default: no entity to read.
    assert port["total_entity"] is None
    assert event["ports"][12]["poe"] is False

    await hass.services.async_call(
        DOMAIN,
        "set_port_state",
        {"device_id": event["device_id"], "ports": [7], "enabled": False},
        blocking=True,
    )
    event = (await client.receive_json())["event"]
    assert event["ports"][6]["enabled"] is False


async def test_subscribe_unknown_entry(
    hass: HomeAssistant, hass_ws_client, init_integration: MockConfigEntry
) -> None:
    """An unknown entry is refused."""
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": f"{DOMAIN}/subscribe_ports", "entry_id": "nope"}
    )
    result = await client.receive_json()
    assert not result["success"]
    assert result["error"]["code"] == "not_found"
