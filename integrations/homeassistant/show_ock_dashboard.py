#!/usr/bin/env python3
"""Reversible HA dashboard control for reopening the existing OpenCastKits popup.

Run inside the active HA AppDaemon add-on, which has SUPERVISOR_TOKEN and
mounts the HA configuration.
No command writes until ``apply``. ``dry-run --config-json`` also works offline.
"""

import argparse
import asyncio
import copy
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def card(launcher_entity):
    return {
        "type": "custom:mushroom-template-card",
        "primary": "Show OpenCastKits",
        "secondary": "Return to the household display",
        "icon": "mdi:monitor-dashboard",
        "icon_color": "purple",
        "layout": "horizontal",
        "tap_action": {
            "action": "perform-action",
            "perform_action": "input_button.press",
            "data": {"entity_id": launcher_entity},
        },
        "card_mod": {"style": "ha-card { background: transparent !important; box-shadow: none; border: none; }"},
    }


def locate_stacks(config, targets):
    views = config.get("views")
    if not isinstance(views, list):
        raise ValueError("Dashboard view structure changed; no edit made")
    for target in targets:
        index, label = target["index"], target["label"]
        if index < 0 or index >= len(views):
            raise ValueError(f"{label} view index is unavailable")
        view = views[index]
        if not isinstance(view, dict) or not isinstance(view.get("cards"), list):
            raise ValueError(f"{label} view {index} has no cards list")
        if view.get("path") not in target["paths"] or view.get("type") != target["layout"]:
            raise ValueError(f"{label} view path or layout changed")
        if not view["cards"] or not isinstance(view["cards"][0], dict):
            raise ValueError(f"{label} first stack missing")
        stack = view["cards"][0]
        if stack.get("type") != "custom:vertical-stack-in-card":
            raise ValueError(f"{label} first card is no longer the expected stack")
        children = stack.get("cards")
        if not isinstance(children, list) or len(children) < 1:
            raise ValueError(f"{label} first stack has no child cards")
        first_expected = target["header_type"]
        if not isinstance(children[0], dict) or children[0].get("type") != first_expected:
            raise ValueError(f"{label} first stack's header changed")
        yield label, children


def plan(config, browser_id, launcher_entity, targets):
    revised = copy.deepcopy(config)
    changes = []
    expected = card(launcher_entity)
    for label, children in locate_stacks(revised, targets):
        matches = [i for i, child in enumerate(children)
                   if isinstance(child, dict) and child.get("type") == "custom:mushroom-template-card"
                   and child.get("primary") == "Show OpenCastKits"]
        if len(matches) > 1:
            raise ValueError(f"Duplicate OpenCastKits controls on {label}; no edit made")
        if matches:
            existing = children[matches[0]].get("tap_action", {})
            popup = existing.get("data", {})
            current_action = existing.get("perform_action")
            if not (
                current_action == "input_button.press"
                and popup.get("entity_id") == launcher_entity
            ) and not (
                current_action == "browser_mod.popup"
                and popup.get("browser_id") == [browser_id]
                and popup.get("tag") == "ock"
            ):
                raise ValueError(f"Existing OpenCastKits control differs on {label}; no edit made")
            action = "already present" if children[matches[0]] == expected else "route through kiosk launcher"
            children[matches[0]] = copy.deepcopy(expected)
            changes.append({"view": label, "action": action, "index": matches[0]})
        else:
            children.insert(1, copy.deepcopy(expected))
            changes.append({"view": label, "action": "insert", "index": 1})
    return revised, changes


async def command(ws, ident, kind, **kwargs):
    await ws.send_json({"id": ident, "type": kind, **kwargs})
    while True:
        response = await ws.receive_json()
        if response.get("id") == ident:
            if not response.get("success"):
                raise RuntimeError(f"HA {kind} failed: {response.get('error')}")
            return response.get("result")


async def with_config(args):
    import aiohttp

    token = os.environ.get("SUPERVISOR_TOKEN") or os.environ.get("HASSIO_TOKEN")
    if not token:
        raise RuntimeError("Run in the active HA AppDaemon add-on with Supervisor token")
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect("http://supervisor/core/websocket") as ws:
            greeting = await ws.receive_json()
            if greeting.get("type") != "auth_required":
                raise RuntimeError("Unexpected HA websocket greeting")
            await ws.send_json({"type": "auth", "access_token": token})
            if (await ws.receive_json()).get("type") != "auth_ok":
                raise RuntimeError("HA websocket authentication failed")
            current = await command(ws, 1, "lovelace/config", url_path=args.dashboard)
            if args.mode == "rollback":
                manifest_path = Path(args.manifest)
                manifest = json.loads(manifest_path.read_text())
                if manifest.get("dashboard") != args.dashboard:
                    raise RuntimeError("Rollback manifest names a different dashboard")
                backup_storage = manifest_path.parent / "storage-before.json"
                if hashlib.sha256(backup_storage.read_bytes()).hexdigest() != manifest["storage_sha256"]:
                    raise RuntimeError("Storage backup hash mismatch")
                original = json.loads((manifest_path.parent / "config-before.json").read_text())
                if digest(original) != manifest["config_before_sha256"]:
                    raise RuntimeError("Config backup hash mismatch")
                if digest(current) != manifest["config_after_sha256"]:
                    raise RuntimeError("Dashboard changed since apply; refusing to overwrite newer edits")
                await command(ws, 2, "lovelace/config/save", url_path=args.dashboard, config=original)
                verified = await command(ws, 3, "lovelace/config", url_path=args.dashboard)
                if verified != original:
                    raise RuntimeError("Rollback save did not round-trip")
                print(json.dumps({"status": "rolled back", "config_sha256": digest(verified)}))
                return
            revised, changes = plan(current, args.browser_id, args.launcher_entity, args.targets)
            if args.mode == "dry-run":
                print(json.dumps({"status": "dry-run", "changes": changes,
                                  "before_sha256": digest(current), "after_sha256": digest(revised)}))
                return
            if revised == current:
                print(json.dumps({"status": "already applied", "changes": changes}))
                return
            if not args.storage.is_file():
                raise RuntimeError("HA storage file unavailable; refusing save without raw backup")
            raw_storage = args.storage.read_bytes()
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup_dir = args.backup_root / f"show-ock-{stamp}-{digest(current)[:12]}"
            backup_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
            for name, payload in (("storage-before.json", raw_storage),
                                  ("config-before.json", canonical(current))):
                path = backup_dir / name
                with path.open("xb") as output:
                    os.chmod(path, 0o600)
                    output.write(payload)
                    output.flush()
                    os.fsync(output.fileno())
            manifest = {"dashboard": args.dashboard, "storage_sha256": hashlib.sha256(raw_storage).hexdigest(),
                        "config_before_sha256": digest(current), "config_after_sha256": digest(revised),
                        "changes": changes}
            manifest_path = backup_dir / "manifest.json"
            with manifest_path.open("x") as output:
                os.chmod(manifest_path, 0o600)
                json.dump(manifest, output, sort_keys=True, indent=2)
                output.flush()
                os.fsync(output.fileno())
            # Re-read before save to avoid racing another HA dashboard editor.
            latest = await command(ws, 2, "lovelace/config", url_path=args.dashboard)
            if latest != current:
                raise RuntimeError("Dashboard changed after backup; refusing save")
            await command(ws, 3, "lovelace/config/save", url_path=args.dashboard, config=revised)
            verified = await command(ws, 4, "lovelace/config", url_path=args.dashboard)
            if verified != revised:
                raise RuntimeError(f"Save did not round-trip; rollback manifest: {manifest_path}")
            print(json.dumps({"status": "applied", "changes": changes, "manifest": str(manifest_path),
                              "after_sha256": digest(verified)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dry-run", "apply", "rollback"))
    parser.add_argument("--config-json", type=Path, help="offline dry-run fixture only")
    parser.add_argument("--manifest", help="manifest created by apply, required for rollback")
    parser.add_argument("--dashboard")
    parser.add_argument("--storage", type=Path)
    parser.add_argument("--backup-root", type=Path)
    parser.add_argument("--browser-id")
    parser.add_argument("--launcher-entity")
    parser.add_argument("--targets-json", type=Path)
    args = parser.parse_args()
    if not args.config_json and not args.dashboard:
        parser.error("--dashboard is required for live operations")
    if args.mode == "apply" and (not args.storage or not args.backup_root):
        parser.error("--storage and --backup-root are required for apply")
    if args.mode != "rollback":
        if not args.browser_id or not args.launcher_entity or not args.targets_json:
            parser.error("--browser-id, --launcher-entity and --targets-json are required")
        args.targets = json.loads(args.targets_json.read_text())
    if args.config_json:
        if args.mode != "dry-run":
            parser.error("--config-json is only accepted with dry-run")
        before = json.loads(args.config_json.read_text())
        after, changes = plan(before, args.browser_id, args.launcher_entity, args.targets)
        print(json.dumps({"status": "offline dry-run", "changes": changes,
                          "before_sha256": digest(before), "after_sha256": digest(after)}))
        return
    if args.mode == "rollback" and not args.manifest:
        parser.error("rollback requires --manifest")
    asyncio.run(with_config(args))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
