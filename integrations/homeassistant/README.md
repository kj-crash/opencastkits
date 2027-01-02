# Home Assistant integration configuration

This directory contains optional Home Assistant source templates and integration
tools. OCK does not require Home Assistant: Plex/Emby/Jellyfin, direct weather,
Cast control, and the standalone `/live` or `/kiosk` browser can run without it.
HA becomes useful when the household already has sensors, calendars, presence,
weather/radar, or an HA-embedded kiosk to contribute.

The Home Assistant configuration holder owns the live HA package, AppDaemon
apps, hosted wrapper, automation, and dashboards. The kiosk operator owns the
browser and display services. Keep rendered files, tokens, and installation-
specific values in the owners' private configuration. Dashboard edits require
authorization for the selected dashboard and views. For the dependency and
fallback model, see [`docs/INTEGRATIONS.md`](../../docs/INTEGRATIONS.md).

## AppDaemon

AppDaemon is optional. Install only the app blocks whose entities exist in the
HA installation. The OCK core must not be configured to call back into HA just
to render a browser or Cast screen.

Start from [`apps.example.yaml`](apps.example.yaml). It has one complete, sanitized example for each AppDaemon app, using example entity IDs and documentation-only IP addresses. Copy it to the AppDaemon `apps.yaml`, replace every `example-*`, `example_*`, and `192.0.2.*` value with bindings from your installation, and remove the whole app block for features you do not use. The ambient app requires the full `entities`, `cast_receivers`, `sports_entities`, `presence_rooms`, `sleep_entities`, and `presence_timezone` mappings shown there; its example entities are not real entities.

Copy these runtime modules into AppDaemon's configured `app_dir`: `ock_ambient.py`, `ock_attention.py`, `ock_bridge.py`, `ock_kiosk.py`, `ock_presence.py`, and `ock_sources.py`. The apps need AppDaemon's Home Assistant plugin and the Python `requests` package. Do not copy installation settings or credentials into this repository.

Browser Mod is a separate optional dependency. It is required only when HA is
hosting the kiosk surface inside a dashboard popup. A standalone browser at
`/kiosk`, a standalone `/live` display, and OCK's Cast receiver do not use
Browser Mod.

Each app uses a private bridge client file and CA certificate. Put them at `/config/ock-bridge/client.json` and `/config/ock-bridge/server.crt` in the AppDaemon environment, or set the two paths in each app block. The JSON shape is `{"url":"https://OCK_HOST:8085","token":"<private bearer token>"}`. The certificate must be the certificate trusted by the OpenCastKits HTTPS bridge. On the OCK host, the corresponding bridge certificate, private key, and token live under `/config/bridge-security/`; provision those through the OCK host's private setup, then transfer only `server.crt` and the client JSON to HA over a secure channel. Never copy `server.key` to HA, put the token in `apps.yaml`, or commit rendered credentials. The host port (default `8085`) must be reachable from AppDaemon.

Install the starter without overwriting an existing AppDaemon file: save a copy of the current `apps.yaml`, review the example, then merge the edited app blocks into it. The existing `install.py APPS_FILE SETTINGS_FILE` helper only merges settings for `ock_sources`; it is not a replacement for configuring the other apps.

Set `module` and `class` for each app as shown below. The argument values belong in the private AppDaemon configuration.

| Module and class | Settings |
| --- | --- |
| `ock_ambient` / `OpenCastKitsAmbient` | Supply the entity and receiver mappings below. Set `kiosk_browser` to the Browser Mod ID, `kiosk_screen_entity` to the screen light, and `presence_timezone` to the local IANA timezone. Set `ufc_calendar_entity` to include UFC calendar data. Override `opensky_sensor` if the event source has a different name. |
| `ock_sources` / `OpenCastKitsSources` | Supply `radar_entity` (for example, `camera.example_radar`) and `sensor_prefix` (for example, `sensor.example_weather_`). Set `ock_url`, `kiosk_browser`, `kiosk_browser_path_entity`, `kiosk_screen_entity`, and `kiosk_idle_entity` to use the installation's kiosk bindings. The Browser Mod path entity lets a rebooted kiosk receive the current surface again. Carry forward any existing calendar filters and house summary mappings, including `calendar_include_terms` and `calendar_exclude_terms`. |
| `ock_attention` / `OpenCastKitsAttention` | Supply `ock_url`, for example `http://ock.example:8084`. The attention service provides the entity allowlist. |

All three apps accept `bridge_client_config` and `bridge_ca_cert`. The client JSON contains `url` (the HTTPS bridge endpoint) and `token`; the CA file defaults to `server.crt` beside the client JSON. The default client JSON path is `/config/ock-bridge/client.json`.

For `OpenCastKitsAmbient`, the `entities` map takes these keys:

- Ambient and weather: `sensor` (illuminance), `weather`, `feels_like`, `weather_summary`, `cloud_cover`, `visibility`, `moon_phase`, `sun`
- Xbox: `xbox_now_playing`, `xbox_activity`, `xbox_in_game`, `xbox_poster`
- Optional secondary-display occupancy: `secondary_occupancy`

The other ambient mappings use this shape:

```yaml
cast_receivers:
  192.0.2.20: media_player.example_room
sports_entities:
  nhl: sensor.example_hockey
  ufc: sensor.example_ufc
  pfl: sensor.example_pfl
  # Optional Team Tracker bindings for leagues not supplied directly by OCK.
  basketball: sensor.example_basketball
  soccer: sensor.example_soccer
presence_rooms:
  192.0.2.20:
    occupancy_entity: binary_sensor.example_room_occupied
    sleep_protected: true
sleep_entities:
  - input_boolean.example_sleep
presence_timezone: Etc/UTC
```

OCK does not require any room, garage, bedroom, nursery, or household-specific
entity. The secondary-display mapping is optional; remove it when the
installation has only one display. Older private deployments may still have
the former occupancy endpoint or setting names, which are accepted only as
non-user-facing migration aliases.

Use the receiver identifiers configured in OpenCastKits. Set `sleep_protected` on rooms that should be ineligible when anyone in `sleep_entities` is asleep or at and after 22:00 local time.

`install.py APPS_FILE SETTINGS_FILE` merges a private YAML mapping into the `ock_sources` app. For attention policy, `enrich_brain_bindings.py --url URL --bindings BINDINGS_JSON` previews a private JSON file with `boolean` and `numeric` maps from context names to HA entity IDs. The HA holder can add `--apply` to reconcile those bindings.

## Hosted kiosk wrapper and dashboard tools

The wrapper is for the overlay mode, not a replacement HA dashboard. On the
tested Linux kiosk, Firefox starts on the existing HA dashboard URL. Browser
Mod then opens a tagged full-screen `ock` popup containing `/local/kiosk-ock.html`;
closing that popup reveals the HA dashboard underneath. This keeps cameras and
house controls immediately accessible while OCK supplies the at-a-glance
surface when it has a context to show.

Create a private wrapper settings JSON file:

```json
{
  "browser_id": "example-browser",
  "home_path": "/example-dashboard/0",
  "cameras_path": "/example-dashboard/cameras",
  "ock_url": "http://ock.example:8084",
  "cache_version": "example-release"
}
```

Render the wrapper from this directory and give the rendered file to the HA holder for installation in HA's `www` directory as `kiosk-ock.html`:

```sh
python3 kiosk_wrapper.py /path/to/private/wrapper.json > /path/to/staging/kiosk-ock.html
```

`sync_kiosk_overlay.py dry-run` requires `--base-url`, `--automation-id`, `--browser-path-entity`, `--wrapper-config`, and the `HA_TOKEN` environment variable. Apply also requires `--backup-dir` and checks that the installed wrapper matches the render before updating the automation.

`add_cast_controls_card.py` requires `--dashboard`, `--view-index`, and an authorized Supervisor session. `show_ock_dashboard.py` supports offline `dry-run --config-json`; supply `--browser-id`, `--launcher-entity`, and `--targets-json`. Its targets JSON is an array of objects with `index`, `label`, `paths` (allowed HA view paths), `layout`, and `header_type`. Live operations require `--dashboard`. Apply also requires `--storage` and `--backup-root`; rollback requires `--manifest` from apply.

## Cast package

The HA Cast package is a convenience layer for health sensors and button-driven
Cast requests. It is not the Cast engine. OCK itself uses `catt cast_site` to
launch the DashCast receiver, so HA's DashCast integration is not required. See
[`docs/INTEGRATIONS.md`](../../docs/INTEGRATIONS.md) for the external-project
attribution and the direct-vs-HA source boundary.

Install `ock_cast_controls.yaml` through HA packages using these optional keys in private `secrets.yaml`:

```yaml
ock_health_url: http://ock.example:8084/healthz
ock_providers_url: http://ock.example:8084/providers
ock_cast_url: http://ock.example:8084/api/cast
ock_cast_main_payload: '{"target":"192.0.2.20"}'
ock_cast_secondary_payload: '{"target":"192.0.2.21"}'
ock_cast_additional_payload: '{"target":"192.0.2.22"}'
```

## Kiosk host services

Install the browser supervisor as `%h/.local/bin/ock-kiosk-browser-supervisor` for the kiosk account. The browser user service reads `%h/.config/ock/kiosk-browser.env`. Set `OCK_HA_KIOSK_URL` to the full HA kiosk view URL with the matching `BrowserID` query parameter. Set `OCK_FIREFOX_BIN` if Firefox is installed outside `/snap/bin/firefox`.

The service intentionally launches HA as the resting page. It does not need to
launch OCK directly when the overlay arrangement is used; the HA automation and
AppDaemon bridge foreground OCK through Browser Mod. A standalone installation
may instead point the browser directly at `/kiosk` and omit Browser Mod.

Substitute the following placeholders in `kiosk-display-agent.service` and its drop-ins before installation:

| Placeholders | Local values |
| --- | --- |
| `@KIOSK_USER@`, `@KIOSK_GROUP@`, `@KIOSK_UID@`, `@KIOSK_HOME@` | Desktop account, primary group, numeric UID, and absolute home directory |
| `@KIOSK_PYTHON@`, `@DISPLAY_AGENT_PATH@` | Absolute paths to the Python interpreter with the MQTT and YAML dependencies and the installed display agent |
| `@BACKLIGHT_DIR@`, `@BACKLIGHT_GROUP@` | Backlight directory containing `bl_power` and the group allowed to write it |

The display agent reads the kiosk account's LNXlink MQTT settings. Override the settings path with `OCK_LNXLINK_CONFIG` and the MQTT topics with `OCK_DISPLAY_COMMAND_TOPIC` and `OCK_DISPLAY_STATE_TOPIC` as needed. The rendered service sets `OCK_BACKLIGHT_POWER` to the selected backlight's `bl_power` file.
