"""Tests for the Autoterm Air 2D integration: config flow, options flow, setup."""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.autoterm.const import (
    CONF_HYSTERESIS,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    DEFAULT_TARGET_TEMP,
    DOMAIN,
)

PORT = "/dev/ttyUSB0"
STATUS: dict[str, Any] = {
    "status_key": (3, 0),
    "status_text": "Heating",
    "temp_internal": 19,
    "temp_external": 12,
    "temp_heater": 80,
    "voltage": 12.6,
    "fan_rpm_set": 3000,
    "fan_rpm_actual": 2940,
    "fuel_pump_freq": 1.5,
    "is_heating": True,
    "is_fan_only": False,
    "is_off": False,
}


class FakeProtocol:
    """Stands in for the serial protocol (no heater in the test run)."""

    fail_connect = False

    def __init__(self, port: str) -> None:
        self.port = port
        self.connected = False

    def connect(self) -> None:
        if FakeProtocol.fail_connect:
            raise OSError("no such device")
        self.connected = True

    def disconnect(self) -> None:
        self.connected = False

    def get_status(self) -> dict[str, Any]:
        return dict(STATUS)

    def get_version(self) -> dict[str, Any]:
        return {"version": "1.2.3.4", "blackbox_version": 1}


def _entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        unique_id=PORT,
        title=f"Autoterm Air 2D ({PORT})",
        data={CONF_PORT: PORT, CONF_SCAN_INTERVAL: 10},
    )


async def test_user_flow_creates_entry(hass: HomeAssistant) -> None:
    """A reachable heater on the port gives an entry."""
    FakeProtocol.fail_connect = False
    with patch("custom_components.autoterm.config_flow.AutotermProtocol", FakeProtocol):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "user"}
        )
        assert result["type"] is FlowResultType.FORM
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_PORT: PORT}
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_PORT] == PORT


async def test_user_flow_reports_unreachable_heater(hass: HomeAssistant) -> None:
    """If the port cannot be opened the form shows ``cannot_connect``."""
    FakeProtocol.fail_connect = True
    try:
        with patch(
            "custom_components.autoterm.config_flow.AutotermProtocol", FakeProtocol
        ):
            result = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": "user"}
            )
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"], {CONF_PORT: PORT}
            )
    finally:
        FakeProtocol.fail_connect = False

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}


async def test_options_flow_saves_options(hass: HomeAssistant) -> None:
    """The options dialog opens and stores scan interval and hysteresis."""
    entry = _entry()
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SCAN_INTERVAL: 20, CONF_HYSTERESIS: 1.5}
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_SCAN_INTERVAL] == 20
    assert entry.options[CONF_HYSTERESIS] == 1.5


async def test_setup_creates_climate_and_sensors(hass: HomeAssistant) -> None:
    """The heater shows up as a climate entity plus sensors; unload disconnects."""
    FakeProtocol.fail_connect = False
    entry = _entry()
    entry.add_to_hass(hass)

    with patch("custom_components.autoterm.AutotermProtocol", FakeProtocol):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        assert entry.state is ConfigEntryState.LOADED
        (climate,) = hass.states.async_all("climate")
        assert climate.state == "heat"
        # Both temperatures must reach the state on every supported HA version
        # (old API before 2026.11, native_* API from 2026.11 on).
        assert climate.attributes["current_temperature"] == 19
        assert climate.attributes["temperature"] == DEFAULT_TARGET_TEMP
        assert len(hass.states.async_all("sensor")) >= 4
        protocol = entry.runtime_data.protocol
        assert protocol.connected

        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.NOT_LOADED
    assert not protocol.connected
