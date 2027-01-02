# OpenCastKits (OCK)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/opencastkits-wordmark-dark.svg">
    <img src="assets/brand/opencastkits-wordmark-light.svg" alt="OpenCastKits" width="520">
  </picture>
</p>

**Information at a glance, so you can rest in peace.**

OpenCastKits is a self-hosted household display for browser kiosks and optional
Google Cast screens.
OpenCastKits brings together a live household dashboard, weather and radar, media
playback, sports, upcoming releases, and configured alerts. It can run as a
browser display without a media server or Cast device. Add those connections
when you want them.

This codebase began with [Jamisonfitz's Marquee](https://github.com/Jamisonfitz/marquee)
and includes contributions from [TRusselo](https://github.com/TRusselo/marquee).
It is now an independently maintained application with different screens,
configuration, and release behavior. Upstream Docker images, screenshots, and
support instructions do not describe this project. The original MIT license
notice and [credits](CREDITS.md) remain.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## What it shows

| Surface | Purpose |
| --- | --- |
| `/live` | Household dashboard and context feed in a browser. |
| `/kiosk` | Full-screen browser display with touch navigation. |
| `/image` | Cast receiver for a compatible display. |
| `/settings` | Displays, Sources, Alerts, and System settings. |
| `/settings/layout?profile=cast` | Cast card templates, blocks, presets, and device choice. |
| `/settings/layout?profile=live` | Independent Live/Kiosk scene layouts. |
| `/settings/attention` | Household alert policy and diagnostics. |
| `/settings/tests` | Temporary screen samples and provider previews. |

OpenCastKits supports Plex, Emby, and Jellyfin now playing; NHL, UFC, and PFL
contexts; weather, radar, and astronomy; monitored TV and movie releases;
calendar and gaming contexts; and optional Home Assistant signals. Providers
stay quiet when their data is missing or no item is relevant. A screen's exact
content depends on the services you configure.

All of those integrations are optional. OCK can run as a standalone browser
dashboard; Home Assistant is an enrichment and kiosk-control integration, not a
runtime prerequisite. See [Integrations and optional dependencies](docs/INTEGRATIONS.md)
for the dependency matrix, HA fallback behavior, Browser Mod boundary, and the
CATT/DashCast Cast delivery chain.

Cast has seven media templates: Spotlight, Split, Hero, Lower Third, Big Clock,
Street, and Fanart. Its visual settings are separate from the Live/Kiosk
layouts. The editors show the real card or scene, with per-block controls and
unsaved draft feedback.

## Run from source

Docker with host networking is the supported installation path. Host networking
lets Cast discovery reach devices on the same LAN. A browser-only installation
can start with the default `PAGE_URL`; to cast, set it to this server's LAN URL
ending in `/image`.

### Host platform

The baseline host used for development and verification is Debian Linux with
Docker Engine/Compose. Debian is the platform requirement we document and
test; DietPi is not required. DietPi may work when it provides a compatible
Debian userland, Docker installation, host networking, and a supported browser,
but it is an optional deployment variant—not a prerequisite or a separate OCK
dependency.

```sh
# From this repository
# For Cast, first put PAGE_URL=http://YOUR-LAN-IP:8084/image in an untracked opencastkits.env file.
docker compose --env-file opencastkits.env -f compose.yaml up -d --build
docker compose --env-file opencastkits.env -f compose.yaml logs -f opencastkits
```

Open `http://YOUR-LAN-IP:8084/settings`. The first start needs no media API key.
Configure sources and display modes in Settings; secrets are stored under
`/config` and are not returned to the browser. The portable `compose.yaml`
uses `./data` for persistent state. The production-specific
`docker-compose.yml` in this private checkout is not a portable quick start.
Do not put real credentials in tracked Compose files or issues.

To use Cast, set `PAGE_URL` to a URL the receiver can reach, run
`docker compose --env-file opencastkits.env -f compose.yaml up -d` to recreate the container with that
environment, then select a discovered Cast display in **Layout → Cast devices**.
`localhost` is only suitable for browser-only use on the server itself. Media
server and provider credentials can be entered after startup in Settings.
For presence-aware Cast rooms, put `LIVING_ROOM_HUB_IP`, `GARAGE_HUB_IP`, and
`BEDROOM_HUB_IP` in the untracked `.env` file as needed. An embedded Home
Assistant kiosk can use `OCK_HA_ORIGIN` (for example,
`http://YOUR-HA-HOST:8123`) for its Home controls and Doorbell messages. The
browser prefers the actual embedding page's origin when available.
`OCK_PERSON_STATUS_LABELS` accepts a JSON object from household status
field names to display names when a bridge supplies individual presence facts.
Keep that mapping in private runtime configuration.
Generate a password hash without storing the password in Git:

```sh
python3 -c 'import hashlib,secrets,getpass; s=secrets.token_hex(16); p=getpass.getpass(); print(f"{s}$310000$" + hashlib.pbkdf2_hmac("sha256", p.encode(), s.encode(), 310000).hex())'
```

Set the output as `OCK_AUTH_PASSWORD_HASH` and choose an `OCK_AUTH_USER` in the
untracked environment file. The browser will prompt once and retain the login
for the session.
For a full configuration shape, see [the example](opencastkits.example.json) and
[provider guide](docs/CONTEXT_PROVIDERS.md). The optional Home Assistant source
templates have their own [configuration guide](integrations/homeassistant/README.md).
The deeper integration model is documented in
[docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Security boundary

OpenCastKits is designed for a **trusted LAN**. Configure `OCK_AUTH_USER` and a
PBKDF2 `OCK_AUTH_PASSWORD_HASH` to require browser/API login on every route
except `/healthz`. Without those settings, the service remains unauthenticated
for local development. Do not port-forward it or expose it to the Internet
without login enabled and an authentication layer you control. The optional Home
Assistant bridge has its own authentication and does not protect the main web
service. Some configured providers contact Internet services for forecasts,
artwork, schedules, or media metadata.

The supplied OpenCastKits brand pack is installed under `assets/brand/` and is
served at `/brand/`. The default interface accent is the approved synthwave
violet (`#A875FF`); individual display profiles can still opt into their own
accent or theme.

## Development and release checks

```sh
python3 -m pip install -r requirements-dev.txt
python3 -m pytest -q
ruff check .
mypy
PYTHONPATH=cast python3 cast/cast.py --selftest
```

The container workflow runs these checks before building an image. A successful
source build or test run does not by itself verify a physical Cast device or a
published registry image. Check the running `/healthz` version and revision,
then test the specific display you plan to use. [Architecture](docs/ARCHITECTURE.md),
[behavioral contract](docs/BEHAVIORAL_INVENTORY.md), and
[release notes](CHANGELOG.md) provide more detail.

## Credits and license

OpenCastKits retains the [MIT license](LICENSE) and attribution to its original
creator. Additional contributor and visual-effect credits are in
[CREDITS.md](CREDITS.md). This project is maintained independently; please use
this repository's source and documentation for its behavior.
