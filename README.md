<p align="center">
  <img src="https://raw.githubusercontent.com/k3mpaxl/pekaway-ha-autoterm/main/custom_components/autoterm/brand/icon@2x.png" width="120" alt="Autoterm Air 2D">
</p>

# Autoterm Air 2D for Home Assistant

**Your Autoterm diesel heater as a real thermostat in Home Assistant.**

Switch the heater on and off, choose a temperature or a power level, and let any Home Assistant temperature sensor do the regulating – from the dashboard, from automations, from your phone. It talks to the heater through a USB serial adapter on a Raspberry Pi. One of the [Pekaway VAN PI CORE](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant) integrations.

[![Add to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=k3mpaxl&repository=pekaway-ha-autoterm&category=integration)

[![Release](https://img.shields.io/github/v/release/k3mpaxl/pekaway-ha-autoterm)](https://github.com/k3mpaxl/pekaway-ha-autoterm/releases)
[![Validate](https://github.com/k3mpaxl/pekaway-ha-autoterm/actions/workflows/validate.yml/badge.svg)](https://github.com/k3mpaxl/pekaway-ha-autoterm/actions/workflows/validate.yml)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-%E2%89%A52024.12-blue)](https://www.home-assistant.io/)

## Features

- **On/off with a target temperature** (8–35 °C)
- **Temperature mode** – the heater regulates to the target temperature
- **Power mode** – fixed power level 1–9, the target temperature is ignored
- **Fan-only mode** – ventilation without combustion
- **Any room sensor as the thermostat** – a Zigbee or Bluetooth thermometer where you sit drives the heater (two-point control, adjustable hysteresis)
- **Live status** – igniting, heating, cooling down, standby …
- **Burn-out protection** – the heater cannot be switched off during the first ~4 minutes after ignition
- **Sensors** – indoor and outdoor temperature, heater temperature, supply voltage, fan speed, fuel pump
- Set up completely in the UI, no YAML

## Why you need it

| ❌ Without | ✅ With |
| :--- | :--- |
| The heater only listens to its own panel | Start it from the app, a schedule or any automation |
| Its built-in sensor sits in a locker and misjudges the room | It regulates by the sensor where you actually are |
| Status only on the panel | Status, voltage and fan speed on the dashboard, with history |

## Supported hardware

| Hardware | Status |
| :--- | :--- |
| Autoterm Air 2D (Planar 2D) with a USB serial adapter (e.g. CH340, CP2102) | supported |
| "Heat + Ventilation" and "Thermostat" modes of the original panels | not supported – use the room-sensor option for the same effect |

Needs Home Assistant 2024.12 or newer.

## Quick start

1. Click **Add to HACS** above (or HACS → ⋮ → *Custom repositories* → `https://github.com/k3mpaxl/pekaway-ha-autoterm`, category *Integration*), download, restart Home Assistant.
2. **Settings → Devices & Services → Add integration → Autoterm Air 2D**.
3. Enter the serial port (e.g. `/dev/ttyUSB0`). The heater is detected and its climate entity appears.

## Options

After setup, open the integration and click **Configure**:

| Option | Default | Description |
| :--- | :--- | :--- |
| **Poll interval** | 10 s | How often the heater status is read (5–60 s) |
| **Heater temperature source** | Control panel | Which sensor the heater firmware itself uses in temperature mode: *Control panel*, *Heater unit (built-in)* or *External sensor wired to the heater*. Independent of the optional Home Assistant sensor below. |
| **Indoor temperature sensor (Home Assistant)** | – | Optional Home Assistant temperature sensor used as a software thermostat. When set, Home Assistant drives the heater setpoint from this sensor. |
| **Hysteresis** | 1.0 °C | Allowed deviation from the target before the software thermostat switches (0.1–5.0 °C). Only used with the Home Assistant sensor. |

### How the modes work with the sensor options

- **Temperature mode, no Home Assistant sensor** – the heater regulates on its own with the configured *heater temperature source*.
- **Temperature mode, with Home Assistant sensor** – Home Assistant reads the sensor and switches the heater's internal setpoint between minimum and maximum around your target: a real indoor thermostat wherever the heater is mounted.
- **Power mode** – the heater runs at the selected power level 1–9. Target temperature and temperature source are ignored by the firmware, and the software thermostat is not used.

## Examples

Power mode at level 7:

```yaml
actions:
  - action: climate.set_preset_mode
    target:
      entity_id: climate.autoterm_air_2d_parking_heater
    data:
      preset_mode: power
  - action: climate.set_fan_mode
    target:
      entity_id: climate.autoterm_air_2d_parking_heater
    data:
      fan_mode: "7"
```

Back to temperature mode at 21 °C:

```yaml
actions:
  - action: climate.set_preset_mode
    target:
      entity_id: climate.autoterm_air_2d_parking_heater
    data:
      preset_mode: temperature
  - action: climate.set_temperature
    target:
      entity_id: climate.autoterm_air_2d_parking_heater
    data:
      temperature: 21
```

## Good to know

- Only the **Autoterm Air 2D** (Planar 2D) is supported.
- After ignition the heater **cannot be turned off for ~4 minutes** (burn-out protection).
- The **USB serial adapter must stay connected**.
- *External sensor wired to the heater* only works if a hardware sensor is really connected to the heater unit.

## Removal

1. **Settings → Devices & Services** → open the Autoterm integration → **Delete**.
2. Optionally uninstall it in HACS.

## Credits

The serial protocol was reverse-engineered and documented by [schroeder-robert/autoterm-air-2d-serial-control](https://github.com/schroeder-robert/autoterm-air-2d-serial-control).

## License

MIT – see [LICENSE](./LICENSE).
