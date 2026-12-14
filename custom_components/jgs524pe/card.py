"""Serve the Lovelace card of the Netgear JGS524PE integration.

The card is served from a versioned static path and loaded as a frontend
module, so users do not have to add a Lovelace resource and browsers fetch
the new file after every update.
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

CARD_FILE = Path(__file__).parent / "www" / f"{DOMAIN}-card.js"
STATIC_ROOT = f"/{DOMAIN}_static"


def _file_hash(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    except OSError:
        return None


async def async_register_card(hass: HomeAssistant) -> str | None:
    """Serve the card and load it in the frontend; return its URL."""
    if hass.http is None:
        return None
    digest = await hass.async_add_executor_job(_file_hash, CARD_FILE)
    if digest is None:
        _LOGGER.warning("The card file %s is missing", CARD_FILE.name)
        return None
    url = f"{STATIC_ROOT}/{digest}/{CARD_FILE.name}"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(url, str(CARD_FILE), cache_headers=True)]
    )
    if DATA_EXTRA_MODULE_URL in hass.data:
        add_extra_js_url(hass, url)
    return url
