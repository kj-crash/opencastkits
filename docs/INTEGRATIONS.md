# Integrations and optional dependencies

OpenCastKits (OCK) is the display application. Home Assistant (HA), Browser
Mod, a media server, and Google Cast are integrations around it—not prerequisites
for the core browser dashboard.

## The minimum installation

The smallest useful installation is:

1. OCK running in Docker or from source;
2. a writable `/config` directory;
3. a browser opened to `/live` or `/kiosk`; and
4. a reachable `PAGE_URL` for that browser surface.

No Home Assistant instance, media server, Cast device, MQTT broker, database, or
external dashboard is required. OCK can show its clock, local dashboard shell,
configured built-in contexts, and diagnostics with those integrations absent.

The tested host baseline is Debian Linux with Docker Engine/Compose. DietPi is
not required and is not a dependency of OCK; it is only a possible Debian-based
deployment environment if the operator supplies compatible Docker, networking,
and browser support.

## Optional integration matrix

| Integration | What it adds | Required to run OCK? | Where it runs |
| --- | --- | --- | --- |
| Plex, Emby, or Jellyfin | Active playback, title/artwork, progress, tracks, and player filtering | No | OCK's media service, configured directly in Settings or environment |
| Radarr/Sonarr | Upcoming monitored movie and TV releases | No | OCK provider workers |
| Weather services | Forecast, alerts, radar, and weather context | No | OCK's weather provider; HA weather/radar may enrich it |
| Home Assistant | Household sensors, calendars, presence, HA weather/radar, pushed contexts, and kiosk controls | No | HA plus the optional AppDaemon bridge |
| [Browser Mod](https://github.com/thomasloven/hass-browser_mod) | Opens and closes the OCK iframe/popup inside an HA dashboard kiosk | No | HA custom integration and the browser session |
| Google Cast | Physical Cast/Nest display output | No | OCK's Cast loop and the receiver |
| DashCast | The Cast receiver application used to render an OCK web page | No | Installed/available on the Cast receiver |
| CATT | The command-line Cast controller OCK invokes (`catt cast_site`) | Only for Cast output | OCK container/host |

Every row is independently optional. If an integration is not configured or is
temporarily unavailable, OCK keeps the web service and other providers alive;
the affected source is marked stale or unavailable rather than making HA or a
media server a hidden hard dependency.

## Home Assistant: optional enrichment and control plane

The HA connection has two distinct jobs:

- **Data enrichment:** AppDaemon reads allowlisted HA entities and sends small,
  normalized payloads to OCK. Examples include weather observations/radar,
  presence, doors, locks, calendars, game releases, and household summaries.
- **Presentation control:** Browser Mod and HA automations can open the OCK
  kiosk wrapper, close it, or foreground a new context. This is only needed for
  an OCK screen embedded inside an HA dashboard.

Most sensor IDs in `integrations/homeassistant/` are therefore examples of HA
entities, not sensors created by OCK. The live entity IDs, Browser Mod ID,
dashboard paths, MQTT topics, and tokens belong in the private HA installation;
they must not be copied into this repository.

HA does not own the OCK display state. OCK remains responsible for provider
workers, expiry, arbitration, screen selection, Cast reconciliation, and
rendering. HA can publish an allowlisted context or request a kiosk foreground,
but it cannot make OCK require HA to start.

### Browser Mod is only for an HA-embedded kiosk

Browser Mod is not needed for a standalone `/kiosk` browser, a `/live` browser,
or a Cast receiver. When the kiosk is an HA dashboard surface, the integration
uses a Browser Mod browser ID, a Browser Mod path sensor, and a tagged `ock`
popup. The path sensor lets AppDaemon resend the current OCK surface after the
browser reconnects or reboots.

### Overlay on an existing Linux kiosk

OCK can overlay an existing Home Assistant kiosk instead of replacing it. This
is the tested Linux arrangement:

```text
Linux kiosk browser -> Home Assistant dashboard (resting page)
                    -> Browser Mod tagged `ock` popup
                    -> /local/kiosk-ock.html wrapper
                    -> OCK /kiosk surface
```

The existing HA dashboard stays underneath and remains one close action away.
The wrapper gives OCK a full-screen surface while preserving the HA browser
session, so the household can return to cameras, controls, or the normal HA
dashboard without reopening the browser. The kiosk service starts the browser
on the HA URL; AppDaemon only requests the overlay when the screen is awake and
an OCK context needs foregrounding. This mode requires HA + Browser Mod, but it
does not make HA a dependency for OCK's standalone browser or Cast paths.

## Direct providers and HA fallbacks

OCK should be configured directly for services it can own:

- Plex/Emby/Jellyfin credentials go into OCK Settings or the OCK environment;
- Radarr/Sonarr credentials go into the relevant OCK provider settings;
- latitude/longitude and timezone enable the direct weather provider; and
- OCK's sports, astronomy, and gaming adapters run in OCK when their configured
  source is available. Calendar contexts currently arrive through the optional
  allowlisted HA calendar bridge.

HA can still be the better source when it already has the household data. For
example, the HA bridge can provide a camera-backed radar image, a richer weather
entity, local calendars, or presence-aware room state. OCK accepts that payload,
uses it while it is fresh, and falls back to its direct provider where a safe
fallback exists. A Plex session is never required to pass through HA.

This means a household may start with OCK alone and add HA later without
rewriting the display configuration. Conversely, an HA-heavy household can keep
its existing sensors and dashboards while OCK supplies the display, Cast
reconciliation, and provider arbitration.

## Cast delivery and attribution

OCK discovers receivers with `catt scan` and sends the web page with
`catt -d <device> cast_site <url>`. `cast_site` launches the **DashCast** custom
receiver application on the Google Cast device; it is not an OCK web server and
it is not the Home Assistant DashCast integration. The receiver must be able to
reach the `PAGE_URL` over the household LAN.

The Cast control chain is:

```text
OCK runtime -> CATT (`cast_site`) -> DashCast receiver -> /image on OCK
```

See [CATT](https://github.com/skorokithakis/catt) and
[DashCast](https://github.com/stestagg/dashcast) for the external projects and
their licenses. OCK's own attribution is collected in [`CREDITS.md`](../CREDITS.md).

## Installation choices

### Standalone OCK

Use `/live` or `/kiosk` directly. Configure only the providers and media
services you want. This is the simplest path and has no HA or Browser Mod
dependency.

### OCK plus Google Cast

Install `catt` in the OCK image/host, use host networking, set `PAGE_URL` to an
address the receiver can reach, and select a discovered display in the Cast
layout workspace. HA is optional.

### OCK inside Home Assistant

Install the optional AppDaemon modules, Browser Mod, the private wrapper, and
the HA package/automations described in
[`integrations/homeassistant/README.md`](../integrations/homeassistant/README.md).
Start with only the modules that correspond to the entities available in that
installation. Do not install the HA bundle merely to run a standalone OCK
browser.
