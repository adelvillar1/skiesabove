# BENCH — Phase 6d sky frame CPU build (day / dusk / night)

Wave 5a GPU view-card benchmark (Galaxy Atlas + Milky Way at 1098×828,
200k–321k points) lives in `BENCH-VIEWS.md`.

Measured 2026-12-25 on the app repo (`~/Projects/skiesabove-blood`) in a fresh
rsync copy (`--exclude .blood --exclude .git`) built from the committed tree.

- Machine: Apple M4 (arm64), macOS 27.2.1 (Darwin 27.2.0), 16 GiB RAM.
- Toolchain: Blood 0.0.19 (`#54f5e63e`, store vintage `#c0ae8ad1`), **release** build (`blood run --release` / `blood build --release`).
- Command (from a fresh copy / repo root):

```sh
export PATH="$HOME/.blood/bin:$PATH"
cd ~/Projects/skiesabove-blood
SKY_BENCH=1 SKY_BENCH_ITERS=41 blood run --release sky.app.main
```

- Method (`sky.app.bench_case`): fixed 1280×880 Chicago view for the day
  (`DEFAULT_JD = 2461213.25`, 2026-06-21T18:00Z, Sun +71.49°), dusk
  (`DUSK_JD = 2461213.576388889`, 2026-06-22T01:50Z, Sun −3.996°) and night
  (`NIGHT_JD = 2461395.75`, 2026-12-21T06:00Z, Sun −71.40°) frames, default
  look/layers (Milky Way ON), assets loaded once before timing. 5 warm-up
  builds, then 41 timed iterations; each iteration times the four pure stages
  with `std.perf.now_ns()` (fresh Vec allocations per iteration included in
  each stage and in total). Median and mean are over the 41 iterations.
- Scope: CPU-side pure frame build = `sky.scene` calls (`scene`; includes the
  web daylight fades, the single-pass `body_field` astro call, and the Milky
  Way generation from the seeded splitmix64 stream) + unlit mesh tessellation
  (`geometry`: 48×32 dome **gradient faces** — 49×33 = 1,617 vertex palette
  samples through `dome_vertex_ink` → `ink_from_rgb`, `Face.with_gradient`
  corners — plus ground disc, ridge curtains, flat palette ink) +
  `micro3d.Frame` projection/clip/sort on three unlit mesh frames plus
  sprite/line frames (`project`) + `ui3d` `convert_mesh_tris` /
  `convert_sprites` / `convert_lines` to `ui.engine.TriInst` (`convert`).
  Window creation, `ui.View` layout/`submit_tris`, GUI rasterization and GPU
  present are **not** included.
- Budget: 16 ms/frame from the Wave-4 plan (all three scenes PASS).

## Result — PASS

| Scene | Median total | Mean total | Budget share (median) | vs 16 ms |
| --- | ---: | ---: | ---: | --- |
| Day (Chicago 2026-06-21T18:00Z) | **0.665 ms** | 0.671 ms | 4.16 % | **PASS** |
| Dusk (Chicago 2026-06-22T01:50Z) | **2.112 ms** | 2.115 ms | 13.20 % | **PASS** |
| Night (Chicago 2026-12-21T06:00Z) | **2.063 ms** | 2.062 ms | 12.89 % | **PASS** |

Recorded run fades: day `coverage=0.0 day_fade=0.0 planet_fade=0.05
line_alpha=0.021`; dusk `coverage=0.0 day_fade=0.2487204442468769
planet_fade=0.7589763553975015 line_alpha=0.25146258658368825`; night
`coverage=0.0 day_fade=1.0 planet_fade=1.0 line_alpha=0.42`.

### Per-stage (ms)

| Stage | Day median | Day mean | Dusk median | Dusk mean | Night median | Night mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `scene` (`sky.scene` records + fades + Milky Way) | 0.196 | 0.200 | 1.388 | 1.392 | 1.399 | 1.402 |
| `geometry` (unlit 48×32 gradient dome/ground/ridge meshes) | 0.303 | 0.307 | 0.194 | 0.195 | 0.174 | 0.177 |
| `project` (3 unlit mesh frames + sprite/line frames) | 0.134 | 0.138 | 0.347 | 0.350 | 0.320 | 0.321 |
| `convert` (`ui3d` mesh/sprites/lines → `TriInst`) | 0.024 | 0.025 | 0.177 | 0.179 | 0.161 | 0.162 |
| **total** | **0.665** | **0.671** | **2.112** | **2.115** | **2.063** | **2.062** |

Hot spot (dusk/night): the `scene` stage is ~66–68 % of the frame — the Milky
Way pass generates 3,600 seeded points, precesses/projects the visible subset
and builds ~1,000–1,400 sprite records (plus the existing star field). Day is
much cheaper because `dayFade = 0` skips stars and the Milky Way entirely.
Geometry cost rose vs Phase 6a (day 0.210 → 0.303, dusk 0.163 → 0.194, night
0.158 → 0.174 ms): the Phase-6d dome samples the continuous palette
(`dome_vertex_ink`: sin/pow/exp) once per grid vertex (1,617) and builds
`Face.with_gradient` corner triples (3,072 gradient faces), replacing one
palette evaluation per flat face; project/convert are essentially unchanged
(same triangle counts). No stage is near the 16 ms budget (~7.6–24× headroom
overall). Repeat runs on this machine stayed in the same range.

### Counts

| Count | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| `total_tris` (`ui.engine.TriInst`) | **3,037** | **11,729** | **10,870** |
| `mesh_screen_tris` (dome + ground + ridge) | 2,537 | 2,537 | 2,537 |
| `dome_screen_tris` / `ground_screen_tris` / `ridge_screen_tris` | 2,303 / 30 / 204 | 2,303 / 30 / 204 | 2,303 / 30 / 204 |
| `dome_faces` / `ground_faces` / `ridge_faces` | 3,072 / 32 / 384 | 3,072 / 32 / 384 | 3,072 / 32 / 384 |
| mesh verts / input faces / near-clipped / culled | 2,038 / 3,488 / 987 / 48 | same | same |
| `star_sprites` / `star_tris` (5-seg fans) | 0 / 0 | 899 / 4,495 | 876 / 4,380 |
| `milky_sprites` / `milky_tris` (3-seg fans) | 0 / 0 | 1,405 / 4,215 | 1,167 / 3,501 |
| `body_sprites` / `body_tris` (12-seg fans) | 8 / 96 | 5 / 60 | 4 / 48 |
| `line_segments` / `line_tris` (2 tris per segment) | 202 / 404 | 211 / 422 | 202 / 404 |

Changes vs Phase 6a (`BENCH.md` at commit `c7913d7`: day 0.497 ms / dusk 2.057
ms / night 2.019 ms; same counts 3,037 / 11,729 / 10,870): counts are
unchanged — the dome gradient is per-corner ink data on the same 48×32 meshes
(49×33 = 1,617 dome vertices), not extra triangles. The Phase-6d geometry
stage pays the extra vertex palette computation (see above); totals rose by
~0.17 ms day / ~0.06 ms dusk/night and remain far under the 16 ms budget.
Dusk is still the worst-case frame because civil twilight keeps 899 star
sprites and a 0.249 day fade leaves 1,405 Milky Way points visible. Committed
PNG byte sizes grew in Phase 6d (e.g. `chicago_day.png` 76,316 → 545,174 B)
because smooth per-pixel gradient quantization compresses worse in zlib;
frames remain byte-deterministic. Triangle budget `TRI_BUDGET = 12_000`
(documented in `packages/sky.app/README.md`): **3,037 / 11,729 / 10,870 ≤
12,000**. Tests assert `total_tris <= TRI_BUDGET` and the exact
counts/formulas (`p2`, `p3`, `p6`, `p6d`); the bench prints no verdict of its
own.

Documented deviation: the web's `N = 8000` Milky Way GL points are generated as
3,600 seeded points here because every visible point costs 3 `TriInst`s in the
`ui3d` sprite fan (minimum 3 segments) and 8,000 points would push the dusk /
night frames past `TRI_BUDGET`; the band is statistically equivalent and
byte-deterministic, not point-identical to the web `Math.random()` field.

## Wave 9 Phase 4b.1 bench (1280×880 release, phase3 OSM+horizon fixtures)

HDR bench (`SKY_HDR_BENCH=1`, offline):
- day steady **5.4 ms** wall / 2.3 GPU (scene 1.7, post 0.5, ao 0.3, prepass 0.5)
  — was 7.1 / 2.5; fps 184.3 (was 140.3).
- dusk steady **13.0 ms** wall / 6.6 GPU (scene 6.0, post 0.5, ao 0, prepass 0)
  — was 16.7 / 6.7; fps 77.1 (was 59.8).
- night steady **11.1 ms** wall / 5.1 GPU — was 14.1 / 5.8; fps 90.3 (70.7).
- first frame: day 840.6 ms (ground build 747.2), dusk 534.1 (485.9), night
  541.6 (500.0) (was 847 / 582 / 577); shadow pass day 4.0 ms.
Ground bench (`SKY_GROUND_BENCH=1`): day steady 2.0 ms wall / 1.3 GPU (fps 386.7),
night 1.8 / 1.2 (430.0); first frame 536.9 ms (build 508.5, flora 103.5,
cover 0.9, cover tris 1,210 = 11 rocks), tris 471,206.
`SKY_GROUND_COVER=tufts` probe: 250 cap reached at 250 (phase3) / 228 (phase13)
tufts, cover tris +1,500, ground steady 6.3 ms wall (day) — not shipped.

## Wave 12 Phase 4.5 bench + observer-switch rebuild timing (1280×880 release)

Host **LOADED** (`load1` 2.9–3.1, 5-min 4.3–4.5), so numbers are annotated;
`SKY_HDR_BENCH=1`, 3 runs per site, fresh `SKY_STORE_DIR`, offline,
`SKY_SITE=<site> SKY_LAYERS=osm,horizon` (no seeded fixture cache):

| Site | tris | first ms (day / dusk / night, min–med) | steady wall ms (min/med) | steady GPU ms (med) |
| --- | ---: | --- | --- | --- |
| synthetic | 201,217 | 544–562 / 516–538 / 521–544 | 4.2/4.3 · 4.9/5.3 · 5.9/6.3 | 1.5 · 3.5 · 4.2 |
| chicago | 289,923 | 551–570 / 526–527 / 536–549 | 5.1/5.3 · 3.9/4.4 · 5.3/5.3 | 2.0 · 2.0 · 3.4 |
| chicago_res | 673,417 | 727–735 / 687–700 / 702–736 | 5.6/5.8 · 4.1/4.1 · 7.7/9.1 | 2.5 · 2.3 · 6.9 |
| chicago_ind | 283,002 | 492–498 / 468–476 / 488–493 | 5.1/5.2 · 3.7/3.8 · 5.4/7.9 | 1.8 · 1.7 · 5.1 |
| golden | 616,092 | 689–755 / 690–700 / 680–724 | 5.6/7.4 · 6.6/8.3 · 4.0/4.2 | 2.9 · 3.7 · 2.3 |

All targets PASS (day ≤ 8 / dusk ≤ 15 / night ≤ 13 wall ms; first ≤ 900 ms
synthetic / ≤ 1100 ms loc). Tri counts differ from the Phase 7 quiet table
because that run seeded the phase3 fixture cache; raw-store bench only.

Observer-switch rebuild (`ground_rebuild_ms`, synchronous CPU, warm caches;
host LOADED): golden 140–141 ms, chicago_res 134, chicago 126–137, offline far
point 0.6, back to golden 142–144, live cached (16 terrarium tiles) 144, first
cold golden 376. GPU rebuild (terrain chunks/ORM, roads, buildings, trees,
cover, blades) follows on the next ground pump/prepare after `site_rev` bump.
