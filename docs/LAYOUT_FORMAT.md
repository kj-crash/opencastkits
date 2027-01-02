# OpenCastKits layout data format

For interactive screen customization, use a desktop computer with a mouse when
possible. OpenCastKits supports touch screens, but the larger preview and mouse
control make precise dragging, sizing, and review easier.

The Cast and Live / Kiosk editors save layout data into application settings.
These are the data shapes the editor supports today. Home Assistant YAML only
configures the HA integration; it is not a dashboard authoring format.

## Cast card setup

The Cast editor's Share Cast setup export uses one JSON document per template.
The document can be reviewed and imported into a draft:

```json
{
  "format": "ock-setup",
  "version": 1,
  "name": "Quiet spotlight",
  "template": "spotlight",
  "blockLayout": {
    "clock": { "x": 50, "y": 8, "width": 22, "scale": 1, "align": "center" },
    "identity": { "x": 50, "y": 52, "width": 46, "scale": 1.1, "align": "center" }
  },
  "blockVisibility": { "plot": false },
  "metaOpts": { "genres": true, "mediainfo": false, "rating": true, "runtime": true },
  "extras": { "clockFormat": "24h", "clockSeconds": false }
}
```

Supported templates are `spotlight`, `split`, `hero`, `lowerthird`, `bigclock`,
`street`, and `fanart`. The server bounds position values and discards unknown
fields or unsupported blocks. Imports only change the editor draft; **Save Cast
layout** persists them. Credentials, device addresses, and provider settings
are excluded from shared setups.

## Live / Kiosk layout data

The Live / Kiosk editor stores positions and visibility under `liveLayout` and
`liveVisibility`, keyed by surface:

| Surface | Editable blocks |
| --- | --- |
| `home` | `greeting`, `clock`, `date`, `weather`, `house`, `activity`, `agenda` |
| `sports` | `clock`, `date`, `weather`, `event`, `matchup`, `status`, `details`, `rows` |
| `weather` | `clock`, `conditions`, `hours`, `forecast`, `radar`, `headline`, `details`, `stats` |
| `media` | `clock`, `weather`, `source`, `artwork`, `title`, `status`, `details`, `rows` |

Position values use `x` and `y` percentages, a `width` percentage, and a
`scale` multiplier. Optional values are `align`, `font`, and `color`.
Visibility is a sparse map of booleans. Example:

```json
{
  "liveLayout": {
    "home": {
      "greeting": { "x": 0, "y": -4, "width": 80, "scale": 1.1, "align": "left" },
      "agenda": { "x": 3, "y": 0, "width": 44, "scale": 0.9 }
    }
  },
  "liveVisibility": { "home": { "activity": false } }
}
```

The editor's **Layout JSON** controls export and import this document shape.
Import validates the format, surface and block names, and boolean visibility
values, then loads a draft into the preview. Save applies it. Position values
are clamped by the application when saved. The full document also carries
clock format, seconds, and the four sports display size values:

```json
{
  "format": "ock-live-layout",
  "version": 1,
  "liveLayout": {
    "home": { "greeting": { "x": 0, "y": -4, "width": 80, "scale": 1.1, "align": "left" } }
  },
  "liveVisibility": { "home": { "activity": false } },
  "clockFormat": "24h",
  "clockSeconds": false,
  "sportsClockSize": 100,
  "sportsArtworkSize": 100,
  "sportsTextSize": 100,
  "sportsWeatherSize": 100
}
```

## Declarative HTML/CSS scenes

The application loads a declarative user scene from
`/config/scenes/<id>/scene.json`, with `index.html` and optional `scene.css`, at
`/scene/<id>`. The manifest uses version `1`, a safe lowercase ID, and a
`surface` of `cast`, `kiosk`, or `both`. HTML and CSS are size-limited and
reject scripts, event handlers, external resources, frames, forms, redirects,
and CSS imports. The route adds a restrictive Content Security Policy.
JavaScript scene files are intentionally not supported.
See `scenes.example/welcome/` for a complete starter scene.

The loader is a safe rendering foundation, not yet a full component/data API.
The GUI-backed layout maps remain the supported way to bind OCK data and
position built-in components. Extend the manifest and validator before adding
new bindings or components.
