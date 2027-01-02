"""Validated declarative user scenes for OpenCastKits.

Scenes deliberately do not support JavaScript. They are small HTML/CSS documents
stored under the persistent data directory and served only after validation.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

SCENE_VERSION = 1
SCENE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")
FORBIDDEN = re.compile(
    r"<\s*(script|iframe|object|embed|form|base|meta)\b|\bon[a-z]+\s*=|"
    r"javascript\s*:|@import\b|url\s*\(\s*[^)]*(https?:|//|data:)", re.I,
)


class SceneValidationError(ValueError):
    """A scene manifest or document is outside the safe declarative subset."""


def validate_scene(manifest: Any, markup: str, styles: str = "") -> dict[str, Any]:
    if not isinstance(manifest, dict) or manifest.get("version") != SCENE_VERSION:
        raise SceneValidationError("scene manifest version must be 1")
    scene_id = manifest.get("id")
    if not isinstance(scene_id, str) or not SCENE_ID.fullmatch(scene_id):
        raise SceneValidationError("scene id must use lowercase letters, numbers, _ or -")
    if manifest.get("surface") not in {"cast", "kiosk", "both"}:
        raise SceneValidationError("scene surface must be cast, kiosk, or both")
    if not isinstance(manifest.get("title", scene_id), str) or len(manifest.get("title", scene_id)) > 80:
        raise SceneValidationError("scene title is invalid")
    if not isinstance(markup, str) or not markup.strip() or len(markup.encode()) > 256 * 1024:
        raise SceneValidationError("scene HTML is empty or too large")
    if not isinstance(styles, str) or len(styles.encode()) > 128 * 1024:
        raise SceneValidationError("scene CSS is too large")
    if FORBIDDEN.search(markup) or FORBIDDEN.search(styles):
        raise SceneValidationError("scene contains a forbidden script, resource, or event handler")
    if re.search(r"(?:src|href)\s*=\s*['\"]\s*(?:https?:|//|javascript:|data:)", markup, re.I):
        raise SceneValidationError("external scene resources are not allowed")
    return {"version": 1, "id": scene_id, "title": manifest.get("title", scene_id),
            "surface": manifest["surface"]}


def load_scene(data_dir: str | Path, scene_id: str) -> tuple[dict[str, Any], str]:
    if not isinstance(scene_id, str) or not SCENE_ID.fullmatch(scene_id):
        raise SceneValidationError("invalid scene id")
    root = Path(data_dir) / "scenes" / scene_id
    manifest_path, html_path, css_path = root / "scene.json", root / "index.html", root / "scene.css"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        markup = html_path.read_text(encoding="utf-8")
        styles = css_path.read_text(encoding="utf-8") if css_path.exists() else ""
    except (OSError, json.JSONDecodeError) as exc:
        raise SceneValidationError("scene is missing or malformed") from exc
    clean = validate_scene(manifest, markup, styles)
    title = html.escape(clean["title"], quote=True)
    document = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
                f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
                f"<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:;\">"
                f"<title>{title}</title><style>{styles}</style></head><body>{markup}</body></html>")
    return clean, document
