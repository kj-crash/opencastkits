"""Install local OpenCastKitsSources settings into AppDaemon."""

import argparse
from pathlib import Path

import yaml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apps_file", type=Path, help="AppDaemon apps.yaml")
    parser.add_argument("settings_file", type=Path, help="Private YAML mapping for OpenCastKitsSources")
    args = parser.parse_args()
    config = yaml.safe_load(args.apps_file.read_text()) or {}
    settings = yaml.safe_load(args.settings_file.read_text())
    for key in ("radar_entity", "sensor_prefix"):
        if not settings.get(key):
            parser.error(f"settings_file requires {key}")
    config["ock_sources"] = {
        "game_release_calendar_terms": ["game release", "game releases", "video game"],
        "game_release_lookahead_days": 30,
        **config.get("ock_sources", {}),
        **settings,
        "module": "ock_sources",
        "class": "OpenCastKitsSources",
    }
    args.apps_file.write_text(yaml.safe_dump(config, sort_keys=False))
    print("ock_sources configured")


if __name__ == "__main__":
    main()
