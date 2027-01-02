# OpenCastKits customization

OpenCastKits has two supported customization paths. The browser editors are the
safe path for household users; validated HTML/CSS scene files are the repeatable path
for a maintainer or a clean installation.

## Browser editors

For screen customization, OpenCastKits highly recommends using a desktop computer
with a mouse. The editors support touch input, but a larger screen gives you a
clearer view of the full display preview and a mouse makes dragging, sizing, and
selecting small controls more precise. A phone or tablet is useful for reviewing
the result and making small changes.

Open **Settings → Layout → Cast cards** to choose a Cast template, add or hide
blocks, move and resize them, change typography and colors, upload a backdrop,
and save a preset. The **Media & sharing** section exports the Cast settings and
presets as text and imports a reviewed copy into a draft. Import is deliberately
draft-only until **Save Cast layout** is pressed.

Open **Settings → Layout → Live / Kiosk screens** to choose the kiosk surface,
select the item to edit, drag it in the preview, change its width, scale, font,
color, alignment, visibility, and screen-wide clock options, then save. The
preview is a draft and does not change the running screen until saved.

The editors are the supported user interface for the built-in Cast and
Live/Kiosk layout schema. Provider-specific capabilities (for example Sonarr,
astronomy, gaming, calendar, radar, or Home Assistant entity discovery) remain
optional source integrations and are configured through their documented
provider or Home Assistant settings. They are not required to use the core
display editors, and the editors do not silently claim to configure them.

## Source configuration

The portable source configuration is `opencastkits.example.json`; the Home Assistant
source templates and their private settings are documented in
`integrations/homeassistant/README.md`. Keep installation-specific URLs,
receiver IDs, entity IDs, credentials, and MQTT topics out of tracked files.
Render private templates before installing them and compare the rendered bytes
with the installed files by hash.

For repeatable layout changes, commit a validated HTML/CSS scene or a reviewed
exported setup alongside the change. Home Assistant YAML is integration wiring,
not the regular-user dashboard authoring surface. The application loads validated declarative HTML/CSS scenes from persistent
user data; JavaScript scene files are deliberately rejected. The exact current GUI-backed data shapes and their
limits are in [LAYOUT_FORMAT.md](LAYOUT_FORMAT.md). The clean break uses OCK
identifiers throughout; persistent Home Assistant entity IDs, unique IDs, MQTT
topics, and browser storage keys require an explicit migration before the live
installation changes.

## Boundaries and release notes

- The Cast editor covers the built-in receiver, media, and card layout options;
  provider-specific options remain outside the core editor.
- The Live / Kiosk editor covers the built-in screen layout, visibility, theme,
  typography, and sizing options; provider-specific scenes remain outside the
  core editor.
- The scene loader currently supports safe HTML/CSS only; a future component/data
  API must extend the manifest and validator before adding GUI bindings.
- Live / Kiosk layout JSON now round-trips through the editor. This supports
  code-authored layout data, but it is not an HTML/CSS/JS scene plugin.
- Home Assistant dashboards, AppDaemon apps, kiosk services, and Cast receiver
  bindings need a private installation migration plan before identifiers change.
- A clean-room install and a browser check of both editors are required before
  a public snapshot is approved.
