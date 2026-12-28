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

## Wave 5b.1 — Solar System polish (re-measured 2026-12-25, same release build)

Command: `SKY_VIEW_BENCH=1 SKY_STORE_DIR=$(mktemp -d) /tmp/skyapp`.

Bake/build breakdown:

| Stage | ms |
| --- | ---: |
| Sun photosphere 1024×512 (`make_sun_texture`) | 39.5 |
| 6 baked surfaces — Pluto 640×320 + Io/Europa/Ganymede/Callisto/Titan 320×160 (`bake_solar_in_use`) | 84.2 |
| Halo textures — glow 256², corona 512², Earth atmo 256² | 8.9 |
| Decode 17 committed maps + all bakes (`load_solar_images`) | 228.6 |
| GPU upload (27 textures incl. CPU-prefiltered maps, sphere/ring/dome, 4 orbit LODs, 4×10 comet LOD ribbons, 2 shared + 20 per-comet point clouds) | 52.0 |
| **Total lazy build (decode + bake + upload, once per open)** | **280.7** |

| View | Points | Median wall ms | Median GPU ms | fps |
| --- | ---: | ---: | ---: | ---: |
| Solar overview (PLANETS) | 30,000 | 0.9 | 0.4 | 1072.5 |
| Earth focus | 30,000 | 0.5 | 0.2 | 1827.0 |
| Outer view (COMETS) | 30,000 | 0.6 | 0.3 | 1585.7 |

Gate: ≥30 fps. Solar frames cost ≤0.9 ms wall, ~33× headroom. Same run,
galaxy/milky rows: m31 observed 207,900 — build 180.3 ms, wall 3.0 ms, GPU
2.4 ms, 337.2 fps; m51 face 280,350 — 210.5 ms, 3.0 ms, 2.5 ms, 331.3 fps;
ngc1300 edge 229,300 — 209.5 ms, 2.3 ms, 1.9 ms, 443.2 fps; Milky Way 320,900
— build 208.3 ms, wall 3.0–3.4 ms, GPU 2.6–2.9 ms, 295–332 fps. Wave 5b.1
adds CPU prefiltering at upload (sky 8× box + 3×3 blur; albedo/cloud 4× box;
ring strip 8× radial; night mask 8× box + boost) — lazy build 280.7 ms vs
267.0 ms in Wave 5b (prefiltering ~14 ms, still well under the 0.4 s budget).

Galaxy/Milky cards added (same run): `DUST_GAIN 0.20`, `DUST_MAX_ALPHA 0.25`
(Wave 5a.2) — no frame-time change (dust point count unchanged).

Fresh rsync-copy re-run (final verification, same release build):
`bake sun_ms=42.8 surfaces_ms=83.3 halo_ms=8.0`; `decode_bake_ms=271.0`;
`upload_ms=51.4`; `build_ms=322.4`; overview/Earth/comets wall
`1.1 / 0.5 / 0.6 ms`, GPU `0.6 / 0.2 / 0.3 ms`, `947.1 / 1856.6 / 1627.3 fps`
(run-to-run spread: Sun bake 39–64 ms, total lazy build 281–322 ms — same
order).

## Wave 5c — on-sky constellation ART layer (measured 2026-12-25, release build)

Command: `SKY_ART_BENCH=1 /tmp/skyapp` (from the repo root, headless 1280×880,
no network/store needed). Two runs on the same release binary:

| Measurement | Run 1 | Run 2 |
| --- | ---: | ---: |
| First frame total (15 plates lazy decode + upload + draw) | 88.9 ms | 114.5 ms |
| — WebP decode (15 plates, ImageIO) | 54.9 ms | 65.9 ms |
| — GPU upload (15 RGBA textures) | 3.2 ms | 3.6 ms |
| — draw wall (`begin_frame`→`end_frame`) | 8.4 ms | 14.3 ms |
| — GPU time (`rt.gpu_ms_last`) | 1.0 ms | 3.2 ms |
| Cached re-render frame (590 quads, 15 plates) | **1.8 ms** wall / 0.3 ms geo / 0.5 ms GPU | 552.3 fps |
| Same-key no-op pump (100 calls) | 0.0 ms total (<0.01 ms/call) | — |
| 8-azimuth sweep (pitch 15°, FOV 78°, one frame per 45°) | median 19.7–22.7 ms incl. new-plate decodes; GPU 0.4–0.8 ms | max 20 plates / 623 quads |
| Sweep cache | decoded 53 total, evicted 29, cache capped at 24 | never decodes all 89 |

Gate: ≥30 fps (≤33.3 ms). A dirty cached ART frame costs 1.8 ms wall
(0.5 ms GPU, ~552 fps) for the default night view's 15 plates / 590
free-corner quads (8×8 cells each); the worst sweep view is 20 plates / 623
quads. First-use decode of 15 sky.webp plates is 55–66 ms once per session
(cached, LRU cap 24, never at boot because ART defaults off like the web
`gArt`). Full per-line output is in `tests/fixtures/phase9/NOTES.md`.


## Wave 6b — enhanced gpu3d ground pass (measured 2026-12-26, release build)

Command (from the repo root, headless 1280×880, fixture OSM + real horizon):

```sh
SKY_GROUND_BENCH=1 SKY_DATA_FIXTURES=tests/fixtures/phase3 \
  SKY_LAYERS=osm,horizon SKY_STORE_DIR=$(mktemp -d) /tmp/skyapp
```

The pass renders the lit textured ground disc (96 tris), 240-sample far/near
gradient ridge rings (960 tris), 26 cone trees + 6 blocks (436 tris), the
fixture OSM buildings (48 wall + 12 roof tris), 2 roads (8 tris) and the DEM
horizon curtain (1440 tris) = **3000 tris** into a 1280×880 transparent RGBA8
sRGB target presented on external slot raw 3. Steady frames vary the camera
yaw by 0.01°/frame so geometry/gradients stay cached (same-key pump is a no-op
with 0 GPU work).

| Measurement | Run 1 | Run 2 |
| --- | ---: | ---: |
| First frame total (3 textures + 3 gradients + 8 meshes + upload + draw) | 28.4 ms | 26.6 ms |
| — texture gen+upload (`tex_ms`, 3×256² generated once) | 6.3 | 5.7 |
| — geometry build+upload (`build_ms`) | 6.4 | 5.8 |
| — draw wall (`begin_frame`→`end_frame`) | 5.5 | 3.9 |
| — GPU time (`gpu_ms_last`) | 0.5 | 0.5 |
| Day steady frame (3000 tris): ground wall / GPU | 0.7 / 0.1 ms | 0.7 / 0.2 ms |
| Day steady: upper-sky CPU `build_sky_frame` (sky alone) | 0.6 ms | 0.6 ms |
| Day steady: combined frame / fps | 1.3 ms / 754 | 1.3 ms / 791 |
| Night steady frame: ground wall / GPU | 0.4 / 0.1 ms | 0.6 / 0.2 ms |
| Night steady: upper-sky CPU | 0.6 ms | 0.6 ms |
| Night steady: combined frame / fps | 1.0 ms / 1039 | 1.2 ms / 804 |

Gate: 60 fps (16 ms). Sky alone (upper-sky CPU build) is ~0.6 ms; the gpu3d
ground pass adds 0.4–0.9 ms wall (0.1–0.2 ms GPU), so the combined frame is
**1.0–1.4 ms (~700–1000 fps)** — ~11× under the 16 ms budget. The first-frame
27–28 ms is one-time per session (texture generation + mesh build/upload);
night's gradient-texture swap is a one-off ~1 ms inside the first night frame
(30-frame median excludes it). Per-line output is recorded in
`~/.hermes/plans/2026-12-25_175428-gpu3d-wave5.md` and
`tests/fixtures/phase10/NOTES.md`.

## Wave 6b.1 — ground-pass lighting/fog polish (re-measured 2026-12-26, release build)

Same command and fixture as Wave 6b; gpu3d v0.5.0 (`MeshOpts.hemi`, pre-light
`Fog.new_pre_light`). Three runs:

| Measurement | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| First frame total (3 textures + 3 gradients + 8 meshes + upload + draw) | 23.9 ms | 34.1 ms | 29.7 ms |
| — texture gen+upload (`tex_ms`) | 5.8 | 7.1 | 6.5 |
| — geometry build+upload (`build_ms`) | 5.9 | 7.2 | 6.6 |
| — draw wall (`begin_frame`→`end_frame`) / GPU (`gpu_ms_last`) | 3.7 / 0.4 | 7.9 / 4.1 | 4.0 / 0.5 |
| Day steady frame (3000 tris): ground wall / GPU | 0.8 / 0.2 ms | 0.8 / 0.2 ms | 0.8 / 0.2 ms |
| Day steady: upper-sky CPU `build_sky_frame` | 0.5 | 0.7 | 0.6 |
| Day steady: combined frame / fps | 1.3 ms / 755 | 1.5 ms / 667 | 1.4 ms / 709 |
| Night steady frame: ground wall / GPU | 0.4 / 0.1 ms | 0.8 / 0.2 ms | 0.7 / 0.2 ms |
| Night steady: upper-sky CPU | 0.6 | 0.7 | 0.7 |
| Night steady: combined frame / fps | 1.0 ms / 1002 | 1.5 ms / 669 | 1.3 ms / 746 |

Gate: 60 fps (16 ms) — combined **1.0–1.5 ms (~670–1000 fps)**, ~11× under
budget; first frame 24–34 ms once per session (the range is CPU/thermal noise
on first-frame texture gen + mesh upload, same order as Wave 6b's 27–28 ms).

Same release build, `SKY_VIEW_BENCH=1 SKY_STORE_DIR=$(mktemp -d)` (re-measured
once): Milky Way 320,900 pts build 197.9 ms, wall 2.7–3.1 ms, GPU 2.4–2.7 ms,
327–367 fps; solar bake sun 37.8 ms / surfaces 82.6 ms / halo 8.8 ms,
decode+bake 221.1 ms, upload 50.8 ms, build 272.0 ms; solar frames wall
0.6–1.1 ms, GPU 0.3–0.4 ms, 951–1612 fps. `SKY_ART_BENCH=1`: 8-azimuth sweep
median 18.0 ms total / 0.5 ms GPU, max 20 plates / 623 quads, decoded 53 /
evicted 29. All within their gates (unchanged by 6b.1; ground path only).

## Wave 6b.2 — shadow pass + ground polish (re-measured 2026-12-26, release build)

Same command and fixture as Wave 6b (`SKY_GROUND_BENCH=1
SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon
SKY_STORE_DIR=$(mktemp -d) /tmp/skyapp`); gpu3d v0.6.0, fixture now 7 buildings
/ 3010 tris, daytime runs the directional shadow pass (2048² Depth32Float,
514 caster tris: 364 trees + 72 blocks + 78 buildings) once on the first frame
and then caches it (the bench only perturbs camera yaw). Three runs:

| Measurement | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| First frame total | 62.4 ms | 29.8 ms | 29.1 ms |
| — texture gen+upload (`tex_ms`) | 17.5 | 10.2 | 10.3 |
| — geometry build+upload (`build_ms`) | 17.6 | 10.3 | 10.4 |
| — draw wall (`begin_frame`→`end_frame`) / GPU | 2.4 / 0.5 | 1.7 / 0.6 | 1.6 / 0.5 |
| — shadow depth pass GPU (`shadow_pass_ms`, once) | 0.2 | 0.2 | 0.2 |
| Day steady (30 frames, 3010 tris): ground wall / GPU | 1.0 / 0.3 ms | 0.8 / 0.3 ms | 0.7 / 0.3 ms |
| Day steady: upper-sky CPU `build_sky_frame` | 0.9 | 0.6 | 0.6 |
| Day steady: combined frame / fps | 1.8 ms / 555 | 1.4 ms / 716 | 1.3 ms / 775 |
| Night steady (shadow off): ground wall / GPU | 0.7 / 0.2 ms | 0.7 / 0.2 ms | 0.3 / 0.1 ms |
| Night steady: upper-sky CPU | 0.9 | 0.6 | 0.5 |
| Night steady: combined frame / fps | 1.6 ms / 619 | 1.3 ms / 773 | 0.8 ms / 1203 |

Gate: 60 fps (16 ms) — combined **1.3–1.8 ms day (~555–775 fps)** and
**0.8–1.6 ms night (~620–1200 fps)**, ~9–12× under budget. The shadow pass
costs 0.2 ms GPU once per Sun/caster change; day steady wall (0.7–1.0 ms vs
0.8 in 6b.1) includes the 9-tap PCF sampling in the ground fragment shader and
stays inside the same band. First frame is 29–62 ms once per session (run 1
shows a cold-CPU outlier; 29–30 ms typical). gpu3d's own release bench
(1280×880 points/mesh scenes, no shadow bound) is unchanged: `gate: PASS`
(`plasma/gpu3d/BENCH.md`).

## Wave 6b.3 — literal web physical lighting rig (re-measured 2026-12-26, release build)

Same command and fixture as Wave 6b (`SKY_GROUND_BENCH=1
SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon
SKY_STORE_DIR=$(mktemp -d) /tmp/skyapp`); gpu3d v0.6.0, fixture 7 buildings /
3010 tris, day runs the cached shadow pass. Three runs:

| Measurement | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| First frame total | 32.3 ms | 25.6 ms | 28.2 ms |
| — texture gen+upload (`tex_ms`) | 6.9 | 5.7 | 5.7 |
| — geometry build+upload (`build_ms`) | 7.1 | 5.8 | 5.8 |
| — draw wall (`begin_frame`→`end_frame`) / GPU | 1.7 / 0.6 | 1.7 / 0.6 | 1.5 / 0.5 |
| — shadow depth pass GPU (`shadow_pass_ms`, once) | 0.2 | 0.2 | 0.2 |
| Day steady (30 frames, 3010 tris): ground wall / GPU | 0.9 / 0.3 ms | 0.7 / 0.3 ms | 0.7 / 0.3 ms |
| Day steady: upper-sky CPU `build_sky_frame` | 0.7 | 0.6 | 0.6 |
| Day steady: combined frame / fps | 1.6 ms / 624 | 1.3 ms / 750 | 1.3 ms / 784 |
| Night steady (shadow off): ground wall / GPU | 0.7 / 0.2 ms | 0.4 / 0.1 ms | 0.3 / 0.1 ms |
| Night steady: upper-sky CPU | 0.7 | 0.6 | 0.6 |
| Night steady: combined frame / fps | 1.5 ms / 671 | 1.0 ms / 1004 | 0.8 ms / 1210 |

Gate: 60 fps (16 ms) — combined **1.3–1.6 ms day (~620–780 fps)** and
**0.8–1.5 ms night (~670–1210 fps)**, ~10–12× under budget; first frame
25.6–32.3 ms once per session (same band as 6b.2). The lighting-rig change
costs nothing measurable in the shader.

Same release build (re-measured once): `SKY_VIEW_BENCH=1
SKY_STORE_DIR=$(mktemp -d)` — galaxy m31 207,900 pts build 167.1 ms,
wall 3.1 ms / GPU 2.5 ms, 326 fps; m51 280,350 pts wall 2.9 / 2.3 ms, 341 fps;
ngc1300 229,300 pts wall 2.6 / 1.9 ms, 391 fps; Milky Way 320,900 pts build
190.5 ms, wall 3.4/3.1/3.1/2.7 ms, GPU 2.9/2.8/2.7/2.4 ms, 291–366 fps; solar
bake sun 36.9 ms / surfaces 81.3 ms / halo 8.2 ms, decode+bake 227.3 ms,
upload 51.2 ms, build 278.6 ms; solar frames wall 1.2/0.6/0.6 ms, GPU
0.7/0.3/0.3 ms, 806/1619/1573 fps. `SKY_ART_BENCH=1`: first frame 79.0 ms
(decode 49.8, upload 2.3, plates 15 / 590 quads), cached frame 1.4 ms wall /
0.3 ms GPU (724 fps), same-key no-op 0, 8-azimuth sweep median 18.7 ms /
0.4 ms GPU, max 20 plates / 623 quads, decoded 53 / evicted 29, cache 24.
All within their gates; the ground path is the only consumer of the change.


## Wave 6b.4 — raw-linear ground texture (re-measured 2026-12-26, release build)

Same command and fixture as Wave 6b.3 (`SKY_GROUND_BENCH=1
SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon
SKY_STORE_DIR=$(mktemp -d) /tmp/skyapp`); gpu3d v0.6.0, fixture 7 buildings /
3010 tris, day runs the cached shadow pass. Three runs:

| Measurement | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| First frame total | 28.1 ms | 26.0 ms | 24.7 ms |
| — texture gen+upload (`tex_ms`) | 5.8 | 5.7 | 5.6 |
| — geometry build+upload (`build_ms`) | 5.9 | 5.8 | 5.7 |
| — draw wall (`begin_frame`→`end_frame`) / GPU | 1.6 / 0.6 | 1.6 / 0.5 | 1.4 / 0.5 |
| — shadow depth pass GPU (`shadow_pass_ms`, once) | 2.3 | 0.2 | 0.7 |
| Day steady (30 frames, 3010 tris): ground wall / GPU | 0.9 / 0.3 ms | 0.8 / 0.3 ms | 0.7 / 0.3 ms |
| Day steady: upper-sky CPU `build_sky_frame` | 0.6 | 0.6 | 0.6 |
| Day steady: combined frame / fps | 1.5 ms / 677 | 1.4 ms / 718 | 1.3 ms / 794 |
| Night steady (shadow off): ground wall / GPU | 0.7 / 0.2 ms | 0.6 / 0.2 ms | 0.3 / 0.1 ms |
| Night steady: upper-sky CPU | 0.6 | 0.6 | 0.6 |
| Night steady: combined frame / fps | 1.4 ms / 737 | 1.2 ms / 839 | 0.9 ms / 1122 |

Gate: 60 fps (16 ms) — combined **1.3–1.5 ms day (~677–794 fps)** and
**0.9–1.4 ms night (~737–1122 fps)**, ~10–17× under budget; first frame
24.7–28.1 ms once per session (same band as 6b.3). The albedo
colour-space change (`srgb = false`) costs nothing measurable in the shader.

## Wave 7 Phase 3 — whole-scene HDR main view (measured 2026-12-26, release build)

`SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon
SKY_STORE_DIR=$(mktemp -d) SKY_HDR_BENCH=1 /tmp/skyapp` (1280×880, headless).
First frame builds context/targets/dome MSL/Moon texture+mesh/ground uploads
+ shadow pass; steady = 30 frames with view yaw varied 0.01°/frame so the HDR
target, post chain and ground resources stay cached. Day/dusk/night include
`osm,horizon` (3,010 ground tris; day shadow on).

| Measurement | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| First frame total ms | 52.5 | 25.2 | 38.4 |
| — Moon decode/upload `tex_ms` | 15.2 | 9.8 | 11.8 |
| — ground uploads/rebuild `ground_build_ms` | 6.0 | 6.0 | 9.0 |
| — shadow GPU ms (first) | 0.1 | 0.0 | 0.0 |
| — scene HDR GPU ms (first) | 0.4 | 0.4 | 7.3 |
| — post GPU ms (first) | 0.6 | 0.8 | 1.1 |
| Steady wall ms (30 frames) | 2.6 | 4.8 | 5.1 |
| Steady scene GPU ms | 0.4 | 0.6 | 0.4 |
| Steady post GPU ms | 0.6 | 0.8 | 0.6 |
| Steady combined GPU ms | 1.0 | 1.4 | 1.1 |
| Steady fps | 378.1 | 208.3 | 195.7 |
| Points / lines / ground tris | 6–7 / 335 / 3010 | 2309 / 313 / 3010 | 2046–2047 / 335 / 3010 |

First night frame's 7.3 ms scene GPU is first-use pipeline/upload warm; steady
is 0.4 ms. `ground_wall_ms` reads 0.0 because in the shared HDR target the
ground draw only enqueues commands until `end_frame`; steady wall includes the
HDR frame, post chain and presentation. Gate 60 fps (16 ms): steady
2.6–5.1 ms wall (~196–378 fps), ~3–6× under budget; whole frame GPU
(scene + bloom/ACES post) 1.0–1.4 ms. Same M4 / Blood 0.0.19 / gpu3d v0.8.0.

## Wave 7 Phase 5 — HDR look polish (measured 2026-12-26, release build)

Same `SKY_HDR_BENCH=1` command (OSM fixtures + horizon, 1280×880), two runs
after the window-gain 3.0 / 3-sprite Milky Way (×48 broad halo) / star-glint /
eclipse changes. First frame now includes 10,222 (dusk) / 8,697 (night) visible
sky sprites; wall-clock variance on the shared machine is large, GPU medians
stable.

| Measurement | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| First frame total ms | 55.9–62.0 | 27.5–64.3 | 35.9–36.3 |
| — `tex_ms` | 13.9–17.0 | 9.3–14.6 | 9.5–10.8 |
| — `ground_build_ms` | 5.9–6.1 | 6.1–11.7 | 6.6–7.6 |
| — pre-pass GPU ms (first) | 0.8–2.0 | 0.0–0.1 | 0.1–0.9 |
| — AO compute GPU ms (first) | 0.6–0.7 | 0.2–0.7 | 0.3–2.6 |
| — scene GPU ms (first) | 1.0 | 3.1–22.9 | 3.6–7.5 |
| — post GPU ms (first) | 0.9–6.0 | 1.1–1.2 | 1.0 |
| Steady wall ms (30 frames) | 2.8–5.8 | 9.0–10.7 | 8.8–12.6 |
| Steady combined GPU ms | 0.7–2.1 | 3.6–4.4 | 3.0–4.4 |
| — scene GPU ms (steady) | 0.2–1.0 | 3.1–3.7 | 2.5–3.6 |
| — post GPU ms (steady) | 0.5–1.1 | 0.5–0.6 | 0.5–0.7 |
| Steady AO GPU ms | 0.2 | 0.2 | 0.2–0.3 |
| Steady fps | 172–363 | 93–111 | 79–113 |
| Points / lines / ground tris | 7 / 335 / 3010 (steady 6) | 10222 / 313 / 3010 | 8697 / 335 / 3010 |

Gate 60 fps (16 ms): worst steady wall **12.6 ms** (79 fps) — PASS. The
broad ×48 Milky Way halo (8,000 sprites up to ~150 px diameter) raises the
dusk/night scene GPU fill cost from 0.8–2.4 ms (2-sprite Phase 4/3.1) to
2.5–3.7 ms; post (0.5–1.2 ms) and AO (0.2–0.7 ms) are unchanged. Day is
byte-identical to Phase 4/3.1 (no extra sprites: stars only, no Milky Way at
day fade; window gain only affects OSM night). Trade-off accepted: vision
requires the broad diffuse band over a narrow plume; steady frame remains
under the 16 ms gate.

## Wave 7 Phase 4 + 3.1 — SSAO on the HDR pass + look alignment (measured 2026-12-26, release build)

Same command (`SKY_HDR_BENCH=1` with OSM fixtures + horizon, 1280×880); two
runs (shared-machine wall noise is large; GPU medians stable). First frame now
includes AO pass allocation; steady includes `ground_prepass` + `AoPass.compute`
(measured 0.1–1.7 ms pre-pass, 0.2–0.7 ms AO compute GPU).

| Measurement | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| First frame total ms | 48.4–48.7 | 32.6–39.9 | 27.0–29.2 |
| — `tex_ms` | 12.1–13.4 | 10.4–13.9 | 9.7–10.3 |
| — `ground_build_ms` | 6.1–6.2 | 8.1–9.0 | 6.8–7.3 |
| — pre-pass GPU ms (first) | 1.4–4.2 | 0.1–1.7 | 0.1 |
| — AO compute GPU ms | 0.6–0.7 | 0.3–0.6 | 0.3 |
| — scene GPU ms | 0.2–1.0 | 1.1–2.4 | 0.8–1.0 |
| — post GPU ms | 0.6–0.8 | 0.6–0.7 | 0.8–1.1 |
| Steady wall ms (30 frames) | 2.7–5.5 | 8.1–9.9 | 5.9–9.3 |
| Steady combined GPU ms (scene+post) | 0.7–1.9 | 1.5–2.1 | 0.9–1.3 |
| Steady AO GPU ms | 0.2–0.7 | 0.2–0.4 | 0.2–0.3 |
| Steady fps | 182–368 | 101–123 | 108–170 |
| Points / lines / ground tris | 7 / 335 / 3010 (stable steady 6) | 7116 / 313 / 3010 | 6091 / 335 / 3010 |

Bench points in steady reflect view-yaw single-cull at edges
(day 6–7, dusk 7116–7120, night 6091–6092). Gate 60 fps (16 ms): worst steady
wall 9.9 ms (101 fps), still under budget; AO adds ~0.3–0.7 ms GPU (gpu3d
v0.8.0 class 0.31–0.35 pre-pass + 0.75–0.82 compute at 1280×880 on M4).
`SKY_AO=off` removes the pre-pass/AO from the steady frame.

## Views Stage B — showcase migration bench (measured 2026-12-26, release)

Same command (`SKY_VIEW_BENCH=1`, 1098×828, scratch store) after migrating
scene/pose to Plasma `showcase` v0.1.0 + `gpu3d` v0.9.0. Steady `draw_scene`
adds only uniform spin matrices (`plaque_model`/`cyl_spin`/marker model), so
frames stay far under the 16 ms / 60 fps gate; the interactive animation loop
repaints at the existing 33 ms tick (~30 fps).

| View | Points | Build ms | Median wall ms | Median GPU ms | fps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Galaxy Atlas m31, observed | 207,900 | 185.7 | 2.8 | 2.4 | 359.5 |
| Galaxy Atlas m51, face-on | 280,350 | 204.1 | 2.9 | 2.3 | 346.9 |
| Galaxy Atlas ngc1300, edge-on | 229,300 | 208.9 | 2.3 | 1.9 | 434.1 |
| Milky Way oblique/face/edge/Sun (4 presets) | 320,900 | 201.6 | 2.7–3.2 | 2.4–2.8 | 313.8–364.5 |
| Solar overview / Earth / comets (bake: sun 38.5, surfaces 83.2, halo 7.9 ms; decode 255.7, upload 53.9, build 309.6 ms) | 30,000 | 309.6 | 0.6–1.0 | 0.3–0.4 | 1029.3–1615.7 |

## Wave 10 Phase 6 — HDR bench after flora v0.6.0 + streetscape v0.1.0 + kerbs (measured 2026-12-27, release build)

Command (shipping defaults, phase3 fixture + OSM + horizon, 1280×880
headless, Blood 0.0.19, Apple M4 arm64, macOS 27.2.1, host load avg 3.2–4.2
with a GUI app running — wall medians noisy, GPU medians stable):

```sh
SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon \
  SKY_STORE_DIR=$(mktemp -d) SKY_HDR_BENCH=1 /tmp/skyapp
SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon \
  SKY_STORE_DIR=$(mktemp -d) SKY_GROUND_BENCH=1 /tmp/skyapp
```

Two final runs (tris 547,854 day / 547,896 dusk·night with OSM; 51,084 fewer
than the un-tuned first Phase 6 pass 598,938 after street scatter tuning):

| Measurement | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| First frame total ms | 623.3–728.5 | 595.4–610.7 | 567.2–569.6 |
| — tex_ms | 14.4–16.4 | 10.7–15.8 | 10.4–12.0 |
| — ground_build_ms | 479.9–546.6 | 477.9–485.0 | 452.9–460.6 |
| Steady wall ms (30 frames) | 9.0–11.4 | 8.1–8.8 | 8.5–8.9 |
| Steady combined GPU ms | 4.8–6.0 | 5.5–7.5 | 6.9–7.1 |
| — scene GPU ms | 3.7–4.9 | 4.5–6.0 | 5.3–6.3 |
| — post GPU ms | 0.5 | 0.5–0.6 | 0.6–0.7 |
| — AO GPU ms | 0.2–0.3 | 0 | 0 |
| Steady fps | 87.8–111.4 | 113.7–123.4 | 112.5–117.4 |
| Points / lines / tris | 10 / 258 / 547,854 | 20,689 / 187 / 547,896 | 29,455 / 258 / 547,896 |

Ground bench (`SKY_GROUND_BENCH=1`, phase3 fixture): first **585.0 ms** (tex
0.2, build 475.6, osm 126.9, flora 111.7, cover 10.7, shadow 11.0; tris
547,854, 20 flora PNGs, 42,205,184 B); steady day **4.8 ms wall / 4.0 GPU**
(combined 5.4 ms, 184.8 fps, shadow on); night **2.9 / 2.1** (3.5 ms, 286.0
fps, shadow off). Phase 5 reference: first 544.0 ms (build 504.5), steady day
2.2/1.3, night 1.9/1.2.

Targets from the Phase 6 plan: day ≤ 8.0 ms wall, dusk ≤ 15.0, night ≤ 13.0,
16 ms hard gate. Dusk/night and the gate pass with ~1.5–1.9× headroom; **day
wall 9.0–11.4 ms is above the 8.0 target on this loaded host** (GPU 4.8–6.0,
Phase 5 was 5.4–5.7 wall / 2.1 GPU on a quieter host). A paired
`SKY_STREETSCAPE=off` run measured day wall 9.1 vs 8.9 with streets on (GPU
5.2 vs 4.7), so the street layer is within host noise at the tuned density
(186 props / 41,368 tris / 44 draws phase13; 263 / 60,874 / 44 phase3).
Recorded honestly; no further cut-order step (grass 400→150) was applied
because it would not recover the ~1–3 ms host-load delta.

## Wave 10 Phase 6.1 — bench after streetscape removal + grass/clouds default OFF (measured 2026-12-27, release build)

Same command/env as Phase 6 (phase3 fixture + `osm,horizon`, 1280×880
headless). **Host load average 32.9** (two other sessions active while this
run was taken), so wall/first-frame numbers are CPU-starved and **not
comparable** to the Phase 6 row above; GPU medians are less affected:

| Measurement | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| First frame total ms (run 1 / run 2) | 2,082.4 / 1,345.7 | 1,344.8 / 1,238.5 | 1,644.9 / 1,273.9 |
| — ground_build_ms | 1,119.1 / 1,037.5 | 1,078.9 / 1,000.5 | 1,401.4 / 1,026.6 |
| Steady wall ms (30 frames) | 17.0 / 13.5 | 11.2 / 14.2 | 13.1 / 9.4 |
| Steady combined GPU ms | 4.9 / 5.1 | 8.4 / 11.3 | 8.3 / 7.5 |
| — scene GPU ms | 3.6 / 4.1 | 6.8 / 7.1 | 7.1 / 5.9 |
| — post GPU ms | 0.8 / 0.6 | 0.6 / 0.8 | 0.5 / 0.6 |
| — AO GPU ms (day) | 0.5 / 0.4 | 0 | 0 |
| Steady fps | 58.9 / 74.1 | 88.9 / 70.5 | 76.2 / 106.3 |
| Points / lines / tris | 10 / 258 / 501,780 | 20,689 / 187 / 501,780 | 29,455 / 258 / 501,780 |

Tris 501,780 day/dusk/night (was 547,854 / 547,896 / 547,896: −41,368 street
props and −5,476 grass-clump tris, −64 street glow tris at dusk/night; the
folded side-storefront quads stay inside wall tris at 400 phase13). The day
≤ 8.0 ms wall target **could not be confirmed** under this host load; GPU day
(4.9–5.1) is statistically unchanged from Phase 6 (4.8–6.0), so removing the
three clump draws and the street layer is a small GPU saving. Re-measure on a
quiet host before citing day wall again.

## Wave 10 Phase 7 — closeout bench, shipping defaults (measured 2026-12-27, release build)

Same command/env as Phase 6 (phase3 fixture + `osm,horizon`, 1280×880
headless, gpu3d v0.13.1 / facade v0.5.0 / terrain v0.3.0 / flora v0.6.0,
clouds + grass clumps default OFF, streetscape removed). Host load average
**4.31–4.79** (Wave 11 spikes running on the machine; still above the ≤ 2
quiet-host rule) — numbers are recorded with that caveat, but this run came
out **inside every target** (the Phase 6.1 13.5–17.0 ms day wall was the
host-load 32.9 outlier; a true quiet-host number still needs a re-run):

```sh
SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon \
  SKY_STORE_DIR=$(mktemp -d) SKY_HDR_BENCH=1 blood run --release sky.app.main
```

Two runs (load avg 4.79 → 4.65):

| Measurement | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| First frame total ms | 580.6–674.8 | 566.4–575.7 | 556.0–561.3 |
| — ground_build_ms | 448.2–508.6 | 443.7–460.1 | 443.5–447.9 |
| Steady wall ms (30 frames) | 5.2–7.2 | 5.8–6.2 | 6.7–7.0 |
| Steady combined GPU ms | 2.6–3.9 | 4.5–4.7 | 5.1–5.7 |
| — scene GPU ms | 2.1–3.3 | 3.9–4.1 | 4.6–5.0 |
| — post GPU ms | 0.5–0.6 | 0.5 | 0.5 |
| — AO GPU ms (day) | 0.2–0.4 | 0 | 0 |
| Steady fps | 138–193 | 163–172 | 143–150 |
| Points / lines / tris | 10 / 258 / 501,780 | 20,689 / 187 / 501,780 | 29,455 / 258 / 501,780 |

Targets: day ≤ 8.0 ✓ (5.2–7.2), dusk ≤ 15.0 ✓ (5.8–6.2), night ≤ 13.0 ✓
(6.7–7.0), 16 ms gate ✓, first frame ≤ 0.9 s ✓ (556–675 ms) — with the
host-load caveat above. `SKY_GROUND_BENCH=1` (load avg 4.31): first frame
554.1 ms (build 455.1, shadow 3.4, tris 501,780), steady day 2.7 wall / 1.8
GPU (306 fps, `frame_total 3.3 ms`), night 2.3 / 1.4 (344 fps).
