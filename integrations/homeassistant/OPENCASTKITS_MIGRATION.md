# OpenCastKits / OCK migration

This directory is the source surface for the Home Assistant holder. The live
HA configuration, AppDaemon apps, dashboards, Browser Mod wrapper, and kiosk
services remain owner-managed. This source change prepares a clean break to
OpenCastKits and the `OCK` code/configuration prefix; it does not edit live HA.

## AppDaemon entry points

The AppDaemon modules are now `ock_ambient`, `ock_sources`, and
`ock_attention`, with classes `OpenCastKitsAmbient`, `OpenCastKitsSources`, and
`OpenCastKitsAttention`. Update the private `apps.yaml` and its settings as one
transaction. Existing live `marquee_*` entities and automations are not
rewritten by this repository change; the HA holder must perform that migration
after consumer search, backup, and a rendered-template comparison.

## Persistent bindings

The clean break changes the source identifiers for bridge paths, environment
variables, Browser Mod popup tags, Cast controls, unique IDs, helper entities,
and kiosk service paths to `ock`. This includes `ock_*` entity IDs and
`OCK_*` environment variables. The HA holder must migrate every consumer in
automations, dashboards, scripts, groups, AppDaemon config, MQTT consumers, and
config-entry options before restarting HA. Entity history and user data need a
deliberate migration plan; do not infer that an entity rename is safe from a
source grep alone.

## Customization surface

The built-in Cast and kiosk surfaces provide regular-user customization through
the GUI and validated HTML/CSS scene files. YAML remains integration wiring for
Home Assistant, not the user's primary dashboard authoring format. The GUI
supports the built-in layout schema with examples, validation, export/import,
and draft/save feedback. Provider-specific sources remain optional and are
configured separately from the core display layout.

## Migration order

1. Render private OCK settings and compare installed bytes by hash.
2. Update AppDaemon modules/classes and private settings together.
3. Migrate HA entities, automations, dashboards, helpers, MQTT consumers, and
   Browser Mod bindings after the safe-refactoring consumer search.
4. Update kiosk service paths and environment files, then verify the service.
5. Validate Cast and kiosk customization through both code and GUI paths.

No live HA, kiosk, Cast receiver, production host, Git history, or publishing
destination is changed by this source preparation.
