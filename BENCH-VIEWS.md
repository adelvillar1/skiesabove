# BENCH-VIEWS — Wave 5a/5b gpu3d view cards (1098×828)

Measured 2026-12-25 on `~/Projects/skiesabove-blood` (committed tree) with
Blood 0.0.19 release (`blood build sky.app.main --release`), macOS 27.2.1,
Apple M4 arm64.

```sh
export PATH="$HOME/.blood/bin:$PATH"
SKY_VIEW_BENCH=1 SKY_STORE_DIR=$(mktemp -d) /tmp/skyapp
```

Method (`run_view_bench` in `sky.app/main.blood`): parses `data/gpu/
galaxies.json` and `milkyway_model.json`, builds each scene once (sample +
512² CPU bake + GPU upload, timed as `build_ms`), then renders 30 consecutive
frames of the same pose into a 1098×828 Rgba8 sRGB target (`draw_scene`:
baked emission plane → additive stars → dust veil → dust points) and reports
median wall (`std.perf.now_ns` around `draw_scene`/`end_frame`), median GPU
(`rt.gpu_ms_last()`) and fps = 1000 / median wall.

| View | Points | Build ms | Median wall ms | Median GPU ms | fps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Galaxy Atlas m31, observed | 207,900 | 169.4 | 4.1 | 3.6 | 241.6 |
| Galaxy Atlas m51, face-on (incl. 5,200 companion) | 280,350 | 202.8 | 2.7 | 2.3 | 365.4 |
| Galaxy Atlas ngc1300, edge-on | 229,300 | 195.8 | 2.2 | 1.9 | 454.1 |
| Milky Way oblique | 320,900 | 196.8 | 3.2 | 2.8 | 312.7 |
| Milky Way face-on | 320,900 | 196.8 | 3.2 | 2.8 | 316.3 |
| Milky Way edge-on | 320,900 | 196.8 | 3.1 | 2.7 | 323.8 |
| Milky Way from the Sun | 320,900 | 196.8 | 2.8 | 2.4 | 360.7 |

Measured 2026-12-25 after Wave 5a.1 polish (gpu3d v0.2 round soft sprites,
retuned star/dust sizes+alpha/bake gains; same point counts). Gate: ≥30 fps
(≤33.3 ms/frame). Worst view = 4.1 ms wall / 3.6 ms GPU (~242 fps), ~8×
headroom; 208k–321k points cost ~1.9–3.6 ms GPU. Full record point counts are
used (no cap); scene building is lazy per open/switch and not on the frame
path. `tests/p7_views_tests.blood` asserts average wall and GPU < 33.3 ms for
m31 (207,900 pts) and Milky Way (320,900 pts) over 12 frames.

The CPU frame bench for the base sky (day/dusk/night HUD pipeline) remains
`BENCH.md`; this file covers the Wave 5a GPU view cards only.


## Wave 5b — Solar System card (re-measured 2026-12-25, same release build)

`run_view_bench` now also parses `data/gpu/solar_system_model.json` +
`data/assets/comets.json`, decodes the 17 committed maps and runs the
procedural bakers (`load_solar_images`: JPEG/PNG decode + 1024×512 Sun
photosphere + Pluto 640×320 + 5 moon surfaces 320×160 + glow/corona/atmo
textures), uploads all textures/meshes/point clouds (`upload_solar`), then
renders 30 frames each of the overview, Earth close-up and COMETS outer view
into the same 1098×828 sRGB target.

Bake breakdown (this run, Apple M4 arm64, macOS 27.2.1, Blood 0.0.19 release):

| Stage | ms |
| --- | ---: |
| Sun photosphere 1024×512 (`make_sun_texture`) | 64.7 |
| 6 baked surfaces — Pluto 640×320 + Io/Europa/Ganymede/Callisto/Titan 320×160 (`bake_solar_in_use`) | 85.4 |
| Halo textures — glow 256², corona 512², Earth atmo 256² | 9.1 |
| Decode 17 committed maps + all bakes (`load_solar_images`) | 231.2 |
| GPU upload (27 textures, sphere/ring/dome, 4 orbit LODs, 4×10 comet LOD ribbons, 4 point clouds) | 35.8 |
| **Total lazy build (decode + bake + upload, once per open)** | **267.0** |

| View | Points | Median wall ms | Median GPU ms | fps |
| --- | ---: | ---: | ---: | ---: |
| Solar overview (PLANETS: Sun + 8 planets + Pluto, 2 belts, stars) | 30,000 | 0.9 | 0.3 | 1092.5 |
| Earth focus (Earth + clouds/shadow/high/atmo + Moon) | 30,000 | 0.8 | 0.4 | 1233.0 |
| Outer view (COMETS tab, 10 dashed paths + markers) | 30,000 | 0.6 | 0.3 | 1540.4 |

Gate: ≥30 fps (≤33.3 ms/frame). Solar frames cost ≤0.9 ms wall (GPU
0.3–0.4 ms), ~33× headroom. Build is lazy on first open (cached in
`ViewGpu.solar_scene` for the session; never at boot) and 267 ms (a second
cold run measured 322.9 ms decode+bake / 35.3 ms upload — same order). The
baked Sun 1024×512 compile took 64.7 ms, well under the 0.4 s budget, so the
1024×512 web resolution was kept.

Same release run, galaxy/milky rows (re-measured; same point counts, CPU
scheduler noise only): m31 observed 207,900 — build 188.2 ms, wall 3.9 ms,
GPU 3.4 ms, 259.5 fps; m51 face 280,350 — 218.3 ms, 2.8 ms, 2.3 ms, 356.1
fps; ngc1300 edge 229,300 — 210.0 ms, 2.3 ms, 1.9 ms, 438.4 fps; Milky Way
320,900 — build 208.0–208.7 ms, wall 2.7–3.3 ms, GPU 2.4–3.0 ms, 300–364 fps.

Galaxy/Milky cards added (same run): `DUST_GAIN 0.20`, `DUST_MAX_ALPHA 0.25`
(Wave 5a.2) — no frame-time change (dust point count unchanged).

Fresh rsync-copy re-run (final verification, same release build): bake sun
41.5 ms / surfaces 83.5 ms / halos 9.3 ms; decode+bake 268.1 ms; upload
37.2 ms; lazy build 305.3 ms; overview/Earth/comets wall 1.1 / 0.8 / 0.6 ms,
GPU 0.6 / 0.4 / 0.3 ms, 938.0 / 1238.4 / 1545.7 fps (run-to-run spread
41–65 ms Sun bake, 267–322 ms total build; same order).
