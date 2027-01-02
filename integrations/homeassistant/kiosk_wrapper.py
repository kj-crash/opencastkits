"""Home Assistant kiosk wrapper and one-time navigation popup."""

import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from ock_popup_style import POPUP_STYLE

WRAPPER_PATH = "/local/kiosk-ock.html"
WRAPPER_SOURCE = Path(__file__).with_name("kiosk_ock_wrapper.html")


def render_wrapper(config):
    required = ("browser_id", "home_path", "cameras_path", "ock_url", "cache_version")
    public_config = {key: config[key] for key in required}
    if not all(isinstance(value, str) and value.strip() for value in public_config.values()):
        raise ValueError("Wrapper settings require nonempty strings")
    origin = urlsplit(public_config["ock_url"])
    if (origin.scheme not in ("http", "https") or not origin.hostname or origin.username
            or origin.password or origin.path not in ("", "/") or origin.query or origin.fragment):
        raise ValueError("ock_url must be an HTTP or HTTPS origin")
    for key in ("home_path", "cameras_path"):
        path = public_config[key]
        if not path.startswith("/") or path.startswith("//") or any(c in path for c in "\\?#"):
            raise ValueError(f"{key} must be an absolute HA view path")
    script_config = json.dumps(public_config).replace("<", "\\u003c")
    return WRAPPER_SOURCE.read_text().replace("__OCK_WRAPPER_CONFIG__", script_config)


def redirect_popup_data(browser_id):
    """Leave the HA popup immediately so Firefox can unload it fully."""
    onload = (
        "if(!this.dataset.ockRedirect){this.dataset.ockRedirect='1';"
        f"window.top.location.href='{WRAPPER_PATH}?open='+Date.now()}}"
    )
    content = (
        '<iframe title="Opening OpenCastKits" src="about:blank" '
        f'onload="{escape(onload, quote=True)}" '
        'style="position:fixed;inset:0;width:100vw;height:100dvh;border:0"></iframe>'
        f'<a href="{WRAPPER_PATH}" '
        'style="position:fixed;left:24px;bottom:24px;z-index:2;color:white">'
        'Open OpenCastKits</a>'
    )
    return {
        "browser_id": [browser_id],
        "dismissable": True,
        "tag": "ock",
        "initial_style": "ock-fullscreen",
        "style_sequence": ["ock-fullscreen"],
        "popup_styles": [{
            "style": "ock-fullscreen",
            "include_styles": ["fullscreen"],
            "styles": POPUP_STYLE,
        }],
        "content": content,
    }


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Render the HA-hosted kiosk wrapper")
    parser.add_argument("config", type=Path, help="Private JSON wrapper settings")
    args = parser.parse_args()
    sys.stdout.write(render_wrapper(json.loads(args.config.read_text())))
