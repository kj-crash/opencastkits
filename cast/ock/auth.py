"""HTTP login for the trusted-LAN web interface.

Authentication is opt-in by configuration, but once a username and PBKDF2
password hash are present every browser/API route except /healthz requires
Basic Auth. The password hash format is ``salt$iterations$digest``.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
from urllib.parse import parse_qs, urlsplit


# The HA producer bridge authenticates with its pinned bearer token. Keep these
# paths explicit so a bearer credential never becomes a general web login.
_BRIDGE_PATHS = frozenset({
    "/ha-weather", "/ha-xbox", "/cast-playback", "/weather-context",
    "/weather-radar", "/ambient", "/secondary-occupancy", "/garage-occupancy", "/presence",
    "/calendar-events", "/gaming-releases", "/contexts", "/kiosk-activity",
    "/api/attention/signals", "/api/attention/bindings", "/now-playing.json",
})

_DISPLAY_PATHS = frozenset({
    "/image", "/kiosk", "/live", "/events", "/now-playing.json",
    "/xbox-now-playing.json", "/weather", "/ha-weather.json", "/ambient.json",
    "/contexts", "/providers",
    "/api/brain", "/api/config", "/api/kiosk-navigation", "/api/attention",
    "/provider-assets/weather-radar.img", "/custom-backdrop", "/xbox-poster",
})


def _credentials(handler):
    expected_user = os.environ.get("OCK_AUTH_USER", "").strip()
    encoded = os.environ.get("OCK_AUTH_PASSWORD_HASH", "").strip()
    if not expected_user or not encoded:
        return None
    supplied = handler.headers.get("Authorization", "")
    if not supplied.startswith("Basic "):
        return False
    try:
        raw = base64.b64decode(supplied[6:], validate=True).decode("utf-8")
        user, password = raw.split(":", 1)
        salt, iterations, digest = encoded.split("$", 2)
        derived = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(iterations))
        valid = (hmac.compare_digest(user, expected_user) and
                 hmac.compare_digest(derived.hex(), digest))
        return valid
    except (ValueError, UnicodeError):
        return False


def require_login(handler):
    """Return true when the request is allowed through the web login."""
    if handler.path.split("?", 1)[0] == "/healthz":
        return True
    path = handler.path.split("?", 1)[0]
    # Display documents and their read-only data APIs are public so a Cast or
    # kiosk receiver never gets a browser Basic-Auth prompt. Keep mutations
    # authenticated even when they share a path with a public GET endpoint.
    public_read = getattr(handler, "command", "GET") in ("GET", "HEAD")
    query = parse_qs(urlsplit(handler.path).query)
    referer_path = urlsplit(getattr(handler, "headers", {}).get("Referer", "")).path
    display_settings_read = (
        path in {"/settings.json", "/live-settings.json"}
        and (
            query.get("display", [""])[0] in {"kiosk", "hubs"}
            # Older kiosk bundles requested the settings JSON without the
            # display query. Keep those already-loaded display documents from
            # surfacing a browser Basic-Auth prompt during an upgrade.
            or referer_path in {"/kiosk", "/live", "/image"}
        )
    )
    if (public_read and (path in _DISPLAY_PATHS or display_settings_read or path.startswith("/scene/") or path.startswith("/brand/") or
            re.fullmatch(r"/assets/fonts/[A-Za-z0-9_-]+\.ttf", path) or
            path.rsplit(".", 1)[-1].lower() in {"css", "js", "svg", "ico", "png", "jpg", "jpeg", "webp", "woff", "woff2"})):
        return True
    if (handler.path.split("?", 1)[0] in _BRIDGE_PATHS and
            handler.headers.get("Authorization", "").startswith("Bearer ")):
        # bridge.authorize() performs the actual constant-time token check
        # immediately after this web-login gate.
        return True
    if not os.environ.get("OCK_AUTH_USER") and not os.environ.get("OCK_AUTH_PASSWORD_HASH"):
        return True
    if _credentials(handler) is True:
        return True
    handler.send_response(401)
    handler.send_header("WWW-Authenticate", 'Basic realm="OpenCastKits", charset="UTF-8"')
    handler.send_header("Content-Type", "text/plain; charset=utf-8")
    handler.send_header("Content-Length", "14")
    handler.end_headers()
    handler.wfile.write(b"login required\n")
    return False
