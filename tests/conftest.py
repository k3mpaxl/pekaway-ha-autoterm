"""Shared fixtures for the Autoterm Air 2D tests."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Let Home Assistant load the integration from custom_components/."""
    return


@pytest.fixture(autouse=True)
def usb_dependency_is_set_up(hass):
    """The manifest depends on ``usb`` (it provides pyserial on older Home Assistant).

    The tests do not need the real USB discovery, so mark it as set up.
    """
    hass.config.components.add("usb")
