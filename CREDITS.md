# Credits

## Runtime integrations

OpenCastKits uses the following external projects at runtime:

- [CATT](https://github.com/skorokithakis/catt) (`catt`) controls Google Cast
  receivers and provides the `cast_site` command used by OCK.
- [DashCast](https://github.com/stestagg/dashcast), originally developed by
  [stestagg](https://github.com/stestagg), is the custom Cast receiver launched
  by CATT for web pages. OCK sends its own `/image` page to that receiver; OCK
  does not bundle or modify DashCast.

These projects remain separate dependencies with their own licenses. They are
not Home Assistant dependencies. The full optional-integration model is in
[`docs/INTEGRATIONS.md`](docs/INTEGRATIONS.md).

Marquee began with [Jamison Fitz's original project](https://github.com/Jamisonfitz/marquee),
licensed under the MIT license retained in this repository. This codebase is
now maintained independently. [TRusselo](https://github.com/TRusselo/marquee)
contributed media backends, session controls, Cast recovery, and other fixes
to the earlier project. The original project's images and install instructions
do not describe this application.

Marquee's Street‑scene weather effects were built with technique and inspiration
from these open CodePens. Each was adapted (not copied wholesale) to fit the
scene and to keep the card self‑contained; the authors deserve the credit for
the underlying approaches.

| Effect | Author | Source |
|---|---|---|
| Rain (canvas streaks + splash) | **sheepjs** | https://codepen.io/sheepjs/pen/nXZKLy |
| Snow (canvas flakes, wind drift) | **Ivan Odintsov** | https://codepen.io/ivanodintsov/pen/KVgwRG |
| Fog (rising smoke particles) | **dburrell** | https://codepen.io/dburrell/pen/RNpgRg |
| Neon sign glow + flicker | **Tiff Wong** | https://codepen.io/tiffwong/pen/ErGgxq |

### Notes on the adaptations
- **Rain** — kept the canvas approach (streak length proportional to fall speed,
  splash droplets on impact) but recoloured from blue toward near‑white, and
  dropped the interactive `dat.GUI` controls.
- **Snow** — kept the canvas circle‑flake model (random radius, speed, and wind
  drift); merged into the same canvas/loop as the rain.
- **Fog** — dburrell's "Particle Fog Generator": canvas smoke sprites that
  rise from the bottom, drift sideways, grow, and fade. Marquee ships as a
  single self‑contained card with no external asset fetches, so his smoke PNG
  is replaced with a procedurally drawn sprite (layered soft radial blobs on
  an offscreen canvas), and the one‑shot burst becomes a looping field whose
  density follows the Effect‑intensity setting. An earlier fog adapted
  Braeden Craig's layered CSS approach — thanks to him for the first version.
- **Neon** — used only the neon glow (layered `drop-shadow`/`text-shadow`) and the
  irregular `flicker` keyframes for the "NOW PLAYING" sign; none of the pen's
  layout was used.
