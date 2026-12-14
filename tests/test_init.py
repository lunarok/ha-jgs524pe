"""Tests for the setup of the Netgear JGS524PE integration."""

from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration
from homeassistant.setup import async_setup_component

from custom_components.jgs524pe.const import DOMAIN


async def test_integration_loads(hass: HomeAssistant) -> None:
    """The integration is found and sets up without configuration."""
    integration = await async_get_integration(hass, DOMAIN)
    assert integration.name == "Netgear JGS524PE"
    assert integration.version is not None

    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    assert DOMAIN in hass.config.components
