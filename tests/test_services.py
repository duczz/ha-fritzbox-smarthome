"""Tests for the window-open actions of the thermostat."""

from collections.abc import Generator
from unittest.mock import MagicMock, patch

import pytest
import voluptuous as vol

from homeassistant.const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_USERNAME,
    CONF_VERIFY_SSL,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.fritzbox.const import DOMAIN

AIN = "12345 1234567"


@pytest.fixture
def thermostat() -> Generator[MagicMock]:
    """Patch the client with a FRITZ!Box that has one thermostat."""
    device = MagicMock()
    device.ain = AIN
    device.device_and_unit_id = (AIN, None)
    device.name = "Living room"
    device.manufacturer = "AVM"
    device.productname = "FRITZ!DECT 301"
    device.fw_version = "1.0"
    device.present = True
    device.has_thermostat = True
    device.has_temperature_sensor = True
    device.has_alarm = False
    device.has_blind = False
    device.has_lightbulb = False
    device.has_powermeter = False
    device.has_switch = False
    device.temperature = 20.5
    device.actual_temperature = 20.0
    device.target_temperature = 21.0
    device.comfort_temperature = 21.0
    device.eco_temperature = 17.0
    device.nextchange_temperature = 17.0
    device.nextchange_endperiod = 0
    device.battery_level = 80
    device.holiday_active = False
    device.summer_active = False
    device.lock = False
    device.device_lock = False
    device.battery_low = False
    device.window_open = False
    device.boost_active = False

    with patch("custom_components.fritzbox.coordinator.Fritzhome") as mock_class:
        client = mock_class.return_value
        client.base_url = "http://fritz.box"
        client.has_templates.return_value = False
        client.has_triggers.return_value = False
        client.get_devices.return_value = [device]
        yield device


async def _setup(hass: HomeAssistant) -> str:
    """Set up the integration and return the entity ID of the thermostat."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_HOST: "http://fritz.box",
            CONF_USERNAME: "admin",
            CONF_PASSWORD: "secret",
            CONF_VERIFY_SSL: True,
        },
        version=1,
        minor_version=2,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    entity_id = er.async_get(hass).async_get_entity_id("climate", DOMAIN, AIN)
    assert entity_id
    return entity_id


async def test_temperatures(hass: HomeAssistant, thermostat: MagicMock) -> None:
    """The thermostat reports current and target temperature."""
    state = hass.states.get(await _setup(hass))

    assert state.attributes["current_temperature"] == 20.5
    assert state.attributes["temperature"] == 21.0


@pytest.mark.parametrize(
    ("action", "data", "seconds"),
    [("set_window_open", {"duration": 600}, 600), ("set_window_close", {}, 0)],
)
async def test_window_actions(
    hass: HomeAssistant,
    thermostat: MagicMock,
    action: str,
    data: dict,
    seconds: int,
) -> None:
    """The window actions are forwarded to the device."""
    entity_id = await _setup(hass)

    await hass.services.async_call(
        DOMAIN, action, {"entity_id": entity_id, **data}, blocking=True
    )

    thermostat.set_window_open.assert_called_once_with(seconds, True)


@pytest.mark.parametrize("duration", [0, 86401])
async def test_window_open_duration_limits(
    hass: HomeAssistant, thermostat: MagicMock, duration: int
) -> None:
    """A duration outside 1 s to 24 h is rejected."""
    entity_id = await _setup(hass)

    with pytest.raises(vol.Invalid):
        await hass.services.async_call(
            DOMAIN,
            "set_window_open",
            {"entity_id": entity_id, "duration": duration},
            blocking=True,
        )

    thermostat.set_window_open.assert_not_called()
