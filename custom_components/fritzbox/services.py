"""Services for FRITZ!Box SmartHome integration."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import service

from .const import DOMAIN

SERVICE_SET_WINDOW_OPEN = "set_window_open"
SERVICE_SET_WINDOW_CLOSE = "set_window_close"
ATTR_DURATION = "duration"


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions of the integration."""
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_SET_WINDOW_OPEN,
        entity_domain=Platform.CLIMATE,
        schema={
            vol.Required(ATTR_DURATION): vol.All(
                vol.Coerce(int), vol.Range(min=1, max=24 * 60 * 60)
            )
        },
        func="async_set_window_open",
    )
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_SET_WINDOW_CLOSE,
        entity_domain=Platform.CLIMATE,
        schema=None,
        func="async_set_window_close",
    )
