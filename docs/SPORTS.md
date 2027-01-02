# Sports sources

OpenCastKits has two supported ways to show sports. Choose the smallest setup
that fits the household; Home Assistant is optional.

## Built-in sources

The built-in sports providers read public ESPN schedule data directly from the
OCK host. They do not read Home Assistant and do not require AppDaemon.

The settings page exposes the supported defaults (NHL, UFC, and PFL, plus the
additional basketball and soccer providers when present in this release). Each
provider has its own enable switch, team or league filters, and timing controls.
Use the provider's own field rather than the general `interests.sports_teams`
list when you want live schedule filtering. The interests list is only a
household matching hint used by the selection layer.

## Home Assistant Team Tracker

Home Assistant can remain the source for a sport that OCK does not provide
directly. Install and configure the relevant Team Tracker sensors in HA, then
map them in the private AppDaemon configuration:

```yaml
sports_entities:
  nhl: sensor.example_hockey
  ufc: sensor.example_ufc
  pfl: sensor.example_pfl
  basketball: sensor.example_basketball
  soccer: sensor.example_soccer
```

Only include keys for entities that exist. The AppDaemon bridge publishes the
sanitized event context to OCK; it does not give OCK access to the rest of the
HA state. Keep this mapping private because entity names are installation
specific.

## Adding a new direct provider

For a new league that should work without HA, add a provider under
`cast/ock/providers/`, register it in `cast/ock/providers/registry.py`, add a
validated default in `cast/ock/config.py`, and expose its fields in the Sources
settings page. Add fixture-based tests for schedule filtering, stale data, and
the no-event case before enabling it by default.

The provider must remain read-only, bounded by the configured refresh interval,
and must normalize events into OCK contexts. It must not add arbitrary browser
requests or require HA just to render a display.

## Privacy and connectivity

Built-in ESPN providers and any direct provider make outbound requests by
design. Disable them for a strict LAN-only installation. HA-backed sports are
only as connected as the HA integration that supplies their sensors.
