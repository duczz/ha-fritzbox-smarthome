<div align="center">

# FRITZ!SmartHome

### A patched & improved FRITZ!SmartHome integration for Home Assistant

[![HACS Custom][hacs-badge]][hacs-url]
[![Home Assistant][ha-badge]][ha-url]
[![Version][version-badge]][release-url]

[![Add to HACS][hacs-add-badge]][hacs-add-url]

</div>

---

This fork of the official Home Assistant [FRITZ!SmartHome integration][ha-url] fixes several upstream bugs that affect reliability in real-world use — including session handling, connection recovery, and edge-case device states.

<p align="center">🚀 <a href="#installation">Installation</a> · ⚙️ <a href="#configuration">Configuration</a> · 📜 <a href="CHANGELOG.md">Changelog</a></p>

## 🔌 Supported Platforms

| Platform | Description |
|---|---|
| 🚨 `binary_sensor` | Alarm, window open, holiday/summer mode, battery low, lock state |
| 🔘 `button` | Apply FRITZ!SmartHome templates |
| 🌡️ `climate` | Control FRITZ!DECT thermostats (target temp, eco/comfort/boost/off, window-open actions) |
| 🪟 `cover` | Control FRITZ!DECT blinds and shutters |
| 💡 `light` | Control FRITZ!DECT smart bulbs (on/off, brightness, color, color temp) |
| 📊 `sensor` | Temperature, humidity, battery, power, voltage, current, energy, schedule |
| 🔁 `switch` | Smart plugs + FRITZ!SmartHome routines (triggers) |

<details>
<summary>📋 Sensor details</summary>

| Sensor | Unit | Device Class |
|---|---|---|
| Temperature | °C | `temperature` |
| Humidity | % | `humidity` |
| Battery level | % | `battery` |
| Power consumption | W | `power` |
| Voltage | V | `voltage` |
| Electric current | A | `current` |
| Total energy | kWh | `energy` |
| Comfort temperature | °C | `temperature` (diagnostic) |
| Eco temperature | °C | `temperature` (diagnostic) |
| Next scheduled temperature | °C | `temperature` (diagnostic) |
| Next schedule change time | — | `timestamp` (diagnostic) |
| Next scheduled preset | — | diagnostic |
| Current scheduled preset | — | diagnostic |

</details>

---

## 📦 Supported Devices

- FRITZ!DECT 200 / 210 — smart plugs with energy metering
- FRITZ!DECT 300 / 301 / 302 — thermostats
- FRITZ!DECT 400 / 440 — buttons and wall switches
- FRITZ!DECT 500 — smart bulb
- Comet DECT thermostat
- HAN-FUN devices (blinds, sensors, etc.)
- FRITZ!SmartHome templates and routines

---

## 🪟 Window-open actions

Report your own window contact to a thermostat, for example from an automation:

| Action | Effect |
|---|---|
| `fritzbox.set_window_open` | The thermostat assumes an open window for `duration` seconds (1 to 86400), then returns to its schedule |
| `fritzbox.set_window_close` | Ends the window-open state |

```yaml
action: fritzbox.set_window_open
target:
  entity_id: climate.living_room
data:
  duration: 600
```

---

## ✅ Requirements

- Home Assistant **2026.11.0** or newer
- A FRITZ!Box with FRITZ!SmartHome support
- **Smart Home** must be enabled in the FRITZ!Box UI

---

<a id="installation"></a>

## 🚀 Installation

### HACS (recommended)

1. Open **HACS** in Home Assistant
2. Go to **Integrations** → three-dot menu → **Custom repositories**
3. Add this repository URL, category: **Integration**
4. Search for **FRITZ!SmartHome** and install
5. Restart Home Assistant

> [!NOTE]
> This integration uses the domain `fritzbox` and replaces the built-in FRITZ!SmartHome integration. Since Home Assistant 2026.11, the **Marketplace** asks you to confirm this before it installs. While this integration is installed, you do not get updates of the built-in one. For the same reason it is not in the default catalog: add it as a custom repository.

### Manual

1. Copy all `.py`, `.json`, `.yaml` files and the `translations/` folder into:
   ```
   <config>/custom_components/fritzbox/
   ```
2. Restart Home Assistant

---

<a id="configuration"></a>

## ⚙️ Configuration

**Settings → Devices & Services → Add Integration → FRITZ!SmartHome**

| Field | Description |
|---|---|
| URL | Address of the FRITZ!Box, e.g. `http://fritz.box`, `http://192.168.178.1` or `https://fritz.box` |
| Username | FRITZ!Box user account |
| Password | Password for the user account |
| Verify SSL certificate | Only used for `https://` URLs. Turn it off if your FRITZ!Box uses a self-signed certificate |

Existing entries are converted automatically on the first start (a plain host such as `fritz.box` becomes `http://fritz.box`). The URL and the certificate check can be changed later via **Reconfigure**.

> **Tip:** Create a dedicated FRITZ!Box user with *Smart Home* permission only — do not use the admin account.

Auto-discovery via SSDP is supported. If your FRITZ!Box is on the local network, it may appear automatically.

---

## 🛠️ Improvements over the official integration

### 🐛 Bug Fixes

- **No ERROR log on session expiry** — When a FRITZ!Box session expires (HTTP 403), the integration re-authenticates and retries the update silently. No ERROR entry appears in the HA log unless the re-login itself fails. The official integration simply reloads on every 403 — causing a brief unavailability each time. (`coordinator.py`)

- **Automatic reauth on password change** — If the FRITZ!Box password changes, HA automatically starts a reauth flow instead of leaving the integration in a silent error state. (`coordinator.py`)

- **Automatic reload on connection loss** — A `ConnectionError` or `TimeoutError` (e.g. during nightly DSL forced reconnects) triggers a clean integration reload so the session is properly re-established. (`coordinator.py`)

- **Readable error messages in the HA UI** — Connection errors now include the original exception message (e.g. `Connection refused`) in the HA UI instead of showing an empty error string. (`coordinator.py`)

- **Trigger entities are preserved during cleanup** — FRITZ!SmartHome routines (triggers) are no longer incorrectly removed from the entity registry during device cleanup. The official integration loses trigger entities whenever the device list changes. (`coordinator.py`, `__init__.py`)

- **Trigger devices protected from accidental removal** — FRITZ!SmartHome routine devices can no longer be accidentally removed via the HA device registry UI. (`__init__.py`)

- **Cover position updates immediately** — After setting a blind/shutter position, the state refreshes right away instead of waiting for the next poll interval. (`cover.py`)

- **No crash for bulbs without color data** — If a FRITZ!DECT 500 returns `None` for hue or saturation, the integration no longer raises a `TypeError`. The official integration removed this guard and will crash in that case. (`light.py`)

- **No stuck error state on malformed XML** — A garbled XML response from the FRITZ!Box during startup (e.g. during reboot) no longer leaves the integration in an error state requiring a manual reload. The integration now automatically retries instead. (`coordinator.py`)

- **Thermostat guard no longer crashes** — Trying to change temperature, HVAC mode, or preset while holiday/summer mode is active, or while the device is locked, previously crashed with an unhandled error instead of showing the intended message. (`climate.py`)

- **Timeouts are now properly detected** — A slow-but-connected FRITZ!Box (a read timeout, as opposed to a dropped connection) now triggers the same automatic reload as a connection loss. Previously only connection-level failures were caught, not read timeouts. (`coordinator.py`)

- **Malformed XML handled during re-login, not just at startup** — A garbled XML response from the FRITZ!Box during the silent re-login that follows a session expiry is now handled the same way as at startup, triggering a clean reload instead of an unhandled error. (`coordinator.py`)

- **Template support check hardened for old Fritz!OS** — The template-support check is now guarded against `HTTPError` the same way the routine/trigger-support check already was. (`coordinator.py`)

- **No crash on incomplete power-meter data** — A device reporting a power-meter glitch (present, but with zero/garbled readings) with a missing energy value no longer aborts the update cycle for all devices. (`coordinator.py`)

- **Device removal guard covers sub-unit-only devices** — Devices that report only a sub-unit without a separate main device (e.g. Energy 250) are now correctly protected from accidental removal via the HA device UI. (`__init__.py`)

- **Entity names follow device renames** — Switch, cover, light, thermostat, and trigger entities now follow a device rename made in Home Assistant, instead of staying frozen to the name reported by the FRITZ!Box. (`entity.py`)

### ✨ Improvements

- **HTTPS and certificate check** — The FRITZ!Box is configured by URL, so `https://` addresses work, and the certificate check can be switched off for self-signed certificates. Existing entries are migrated automatically. (`config_flow.py`, `__init__.py`, `coordinator.py`)

- **Discovery skips devices without Smart Home** — FRITZ!Box devices that definitely cannot control Smart Home devices (e.g. repeaters) are no longer offered during SSDP discovery. If the capability cannot be determined, the device is still offered. Needs `pyfritzhome` 0.6.21. (`config_flow.py`)

- **Translated error messages** — Connection and login errors are translated; connection errors still carry the original error text. The configuration fields have descriptions. (`coordinator.py`, `translations/en.json`)

- **Obsolete devices are removed with the current device registry API** — The previously used `remove_config_entry_id` argument is deprecated in Home Assistant Core. (`coordinator.py`)

- **Routines included in diagnostic exports** — FRITZ!SmartHome triggers (routines) are now part of the HA diagnostic download. (`diagnostics.py`)

- **Readable log messages** — The coordinator name in HA logs shows the FRITZ!Box hostname instead of the internal config entry ID. (`coordinator.py`)

---

## 🤝 Contributing

Pull requests are welcome. For larger changes, please open an issue first to discuss your approach.

---

[hacs-badge]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white
[hacs-url]: https://hacs.xyz
[ha-badge]: https://img.shields.io/badge/Home%20Assistant-2026.11+-41BDF5.svg?style=for-the-badge&logo=homeassistant&logoColor=white
[ha-url]: https://www.home-assistant.io/integrations/fritzbox
[version-badge]: https://img.shields.io/badge/version-1.0.9-22c55e.svg?style=for-the-badge&logo=github&logoColor=white
[release-url]: https://github.com/duczz/ha-fritzbox-smarthome/releases
[license-badge]: https://img.shields.io/badge/license-MIT-94a3b8.svg?style=for-the-badge
[hacs-add-badge]: https://my.home-assistant.io/badges/hacs_repository.svg
[hacs-add-url]: https://my.home-assistant.io/redirect/hacs_repository/?owner=duczz&repository=ha-fritzbox-smarthome&category=integration
