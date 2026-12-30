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

## Wave 13 Phase A — frame budget ledger (1280×880 and 2× live backing, 2026-12-28)

`SKY_HDR_BENCH=1` now prints, per phase, a `steady:` line (unchanged) plus a
`ledger:` line: `sum_passes_gpu_ms` (shadow when it re-rendered + AO pre-pass +
AO + scene + SSR + post), `cpu_total_ms` (app build + sky scene build + sky draw
encode + ground group encode + post encode), `bubble_ms`
(= `median_wall_ms − ΣGPU − CPU`), the per-group CPU encodes
(`cpu_sky/terrain/flora/facade/roads/post_ms`) and the exact render size read
from `ui.Window.pixel_size` (`SKY_BENCH_SCALE=2x` → **2560×1760** on this host,
not a guess). Env-face capture frames (one face + CPU readback) are excluded
from the steady vectors.

Protocol: 5 sites × day/dusk/night × {1x, 2x}, 3 runs per block, fresh
`SKY_STORE_DIR`, `SKY_OFFLINE=1`, `SKY_SITE=<site> SKY_LAYERS=osm,horizon`,
`SKY_BENCH_FRAMES=20` (19 steady frames after the env-capture skip), site view
envs as in the site captures.

> **NOT QUALIFIED.** `load1` 3.72 / 4.04 / 4.82 (min / median / max) across the
> 30 run blocks — the 8 parallel Wave 13 Phase 0 spikes never let the host below
> the 2.0 gate (a 25-min poll at load1 4–30 preceded this run). Numbers are
> **loaded upper bounds**; a retry runs after the spikes finish. `H` below is
> **provisional**.

| Site | size | phase | wall ms min/med | ΣGPU min/med | CPU med | bubble med | first med |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic | 1x | day | 4.3 / 4.3 | 2.4 / 2.4 | 1.1 | 0.8 | 626 |
| synthetic | 1x | dusk | 5.1 / 5.2 | 3.7 / 3.8 | 1.1 | 0.2 | 633 |
| synthetic | 1x | night | 6.0 / 6.1 | 4.5 / 4.6 | 1.1 | 0.2 | 613 |
| chicago | 1x | day | 5.3 / 5.3 | 3.1 / 3.1 | 1.3 | 0.8 | 771 |
| chicago | 1x | dusk | 6.0 / 6.1 | 4.1 / 4.1 | 1.4 | 0.1 | 730 |
| chicago | 1x | night | 5.7 / 6.0 | 4.1 / 4.1 | 1.4 | 0.2 | 710 |
| chicago_res | 1x | day | 6.4 / 6.4 | 4.1 / 4.1 | 1.3 | 0.9 | 861 |
| chicago_res | 1x | dusk | 7.2 / 7.3 | 5.0 / 5.1 | 1.7 | 0.4 | 831 |
| chicago_res | 1x | night | 7.4 / 7.4 | 4.9 / 4.9 | 1.6 | 0.2 | 831 |
| chicago_ind | 1x | day | 5.4 / 5.4 | 3.4 / 3.4 | 1.2 | 0.7 | 588 |
| chicago_ind | 1x | dusk | 6.5 / 6.5 | 4.5 / 4.5 | 1.3 | 0.4 | 567 |
| chicago_ind | 1x | night | 5.9 / 6.3 | 4.3 / 4.4 | 1.3 | 0.3 | 560 |
| golden | 1x | day | **7.0 / 7.2** | 4.5 / 4.6 | 1.4 | 0.8 | 879 |
| golden | 1x | dusk | 6.9 / 7.2 | 4.5 / 4.6 | 1.5 | 0.8 | 845 |
| golden | 1x | night | 7.4 / 7.5 | 5.3 / 5.3 | 1.5 | 0.3 | 870 |
| synthetic | 2x | day | 9.9 / 10.0 | 7.2 / 7.3 | 1.6 | 0.7 | 730 |
| synthetic | 2x | dusk | 8.0 / 8.0 | 6.2 / 6.3 | 1.5 | 0.1 | 706 |
| synthetic | 2x | night | 9.3 / 9.5 | 7.2 / 7.3 | 1.5 | 0.0 | 705 |
| chicago | 2x | day | 14.2 / 14.6 | 9.6 / 9.7 | 1.9 | 0.7 | 873 |
| chicago | 2x | dusk | 10.2 / 11.2 | 7.7 / 7.8 | 1.9 | 0.0 | 962 |
| chicago | 2x | night | 9.6 / 9.9 | 7.6 / 7.8 | 1.9 | 0.0 | 943 |
| chicago_res | 2x | day | 14.9 / 15.4 | 10.6 / 10.9 | 2.0 | 1.0 | 1106 |
| chicago_res | 2x | dusk | 12.4 / 12.7 | 8.3 / 8.5 | 2.5 | 0.2 | 1096 |
| chicago_res | 2x | night | 12.5 / 13.2 | 8.7 / 8.8 | 2.7 | 0.2 | 1133 |
| chicago_ind | 2x | day | 13.9 / 14.0 | 9.3 / 9.5 | 1.9 | 0.9 | 904 |
| chicago_ind | 2x | dusk | 11.2 / 12.0 | 8.0 / 8.2 | 2.2 | 0.1 | 968 |
| chicago_ind | 2x | night | 9.9 / 12.6 | 8.0 / 8.4 | 2.3 | 0.1 | 851 |
| golden | 2x | day | 14.6 / 15.0 | 10.3 / 10.8 | 2.0 | 0.9 | 1496 |
| golden | 2x | dusk | 15.7 / 16.0 | 10.7 / 10.7 | 2.2 | 1.2 | 1453 |
| golden | 2x | night | 12.5 / 12.8 | 9.0 / 9.0 | 2.7 | 0.3 | 1501 |

Per-group CPU encode (1x medians, ms — sky / terrain / flora / facade / roads / post):

| Site | day | dusk | night |
| --- | --- | --- | --- |
| synthetic | 0.10 / 0.00 / 0.10 / 0.00 / 0.00 / 1.00 | 0.10 / 0.00 / 0.10 / 0.00 / 0.00 / 0.90 | 0.10 / 0.00 / 0.10 / 0.00 / 0.00 / 0.90 |
| chicago | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.90 | 0.10 / 0.00 / 0.10 / 0.30 / 0.00 / 1.30 | 0.10 / 0.00 / 0.10 / 0.30 / 0.00 / 0.90 |
| chicago_res | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.90 | 0.10 / 0.00 / 0.10 / 0.50 / 0.00 / 1.00 | 0.10 / 0.00 / 0.10 / 0.50 / 0.00 / 0.90 |
| chicago_ind | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 1.00 | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 1.00 | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.90 |
| golden | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 1.00 | 0.00 / 0.00 / 0.10 / 0.30 / 0.00 / 0.90 | 0.10 / 0.00 / 0.10 / 0.30 / 0.00 / 0.90 |

**Reading of the ledger.** The Wave 11 "unattributed 2.3–3.2 ms" was not
mystery overhead: with every pass counted, the bubble is **0.0–1.2 ms** and the
rest is CPU encode (1.1–2.7 ms, dominated by the post chain 0.9–1.4 ms and the
facade groups 0.2–0.5 ms) plus the passes the old `median_gpu_ms` never
included (AO pre-pass/AO 0.3–1.6 ms day, shadow 0.0–3.6 ms when it re-renders,
SSR 0.3–1.8 ms). That is exactly the budget `FrameBatch` (gpu3d v0.16.0) has to
recover: the synchronous command-buffer commits sit inside the 0.0–1.2 ms
bubble, not in a 2–3 ms hole.

**Headroom `H = 8.0 ms − day_wall`.** From the loaded day medians
(4.3 / 5.3 / 6.4 / 5.4 / 7.2 ms): synthetic **3.7**, chicago **2.7**,
chicago_res **1.6**, chicago_ind **2.6**, golden **0.8** →
`H_provisional = 0.8 ms` (worst site, golden). Anchored on the Wave 11 quiet
day walls (4.4–5.9 ms at load1 1.45–1.64) the quiet estimate is
`H ≈ 2.1–3.6 ms`, i.e. **≈2.6 ms at golden**, the site that bounds the
allocation. Until the retry, every Wave 13 allocation is against
`H_provisional = 0.8 ms` (hard ceiling) with the quiet expectation ≈2.6 ms.

2× (live backing 2560×1760) is informational, not a gate: day wall 9.9–15.4 ms,
golden dusk 16.0 ms — 2× is where TAA/RT work must not be measured against the
1× budget. First-frame medians (loaded): fixtures 560–879 ms (≤ 900 gate: synthetic
626, chicago 771, res 861, ind 588, golden 879 — golden inside the 1100 ms
loc gate, synthetic/chicago inside 900), 2× 705–1501 ms.

Bench log: `~/.hermes/cache/scratch/w13-phase-a/out/bench_w13.log`
(script `scripts/bench_w13.sh` in the same dir, not committed).

## Wave 13 Phase 3 — engine integration: FrameBatch + radiance dome + probes (2026-12-28)

`SKY_HDR_BENCH=1` ledger on the batched path: the frame is one `FrameBatch`
(gpu3d v0.16.0, default ON; `SKY_BATCH=off` A/B), so the ledger fields come
from `PassTimings`: `sum_passes_gpu_ms` = Σ tagged spans, `wait_ms` = the
single commit + `waitUntilCompleted`, `bubble_ms = wait_ms − total_ms`
(replaces wall − ΣGPU − CPU on the unbatched path; the unbatched path keeps
the Wave 13 Phase A formula). `steady:`/`ledger:` lines also print `wait_ms`,
`pass_total_ms`, per-pass spans (`pass_shadow/prepass/ao/scene/ssr/post_ms`),
`batch=on batch_spans=<n> batch_counters_ok=on`.

Protocol identical to Phase A: 5 sites × day/dusk/night × {1x, 2x}, 3 runs per
block, fresh `SKY_STORE_DIR`, `SKY_OFFLINE=1`, `SKY_SITE=<site>
SKY_LAYERS=osm,horizon`, `SKY_BENCH_FRAMES=20` (19 steady frames), site view
envs as in the site captures, radiance dome + FrameBatch defaults ON.

> **NOT QUALIFIED.** `load1` 3.43 / 4.37 / 6.16 (min / median / max) across the
> 30 run blocks (polled; never below the 2.0 gate — peers still active). Every
> number below is a **loaded upper bound**, annotated as such; `H` is
> **provisional** until a quiet-host retry.

| Site | size | phase | wall ms min/med | ΣGPU min/med | CPU med | bubble med | wait med | first med |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic | 1x | day | 3.6 / 3.6 | 2.4 / 2.4 | 0.2 | 0.6 | 3.2 | 570 |
| synthetic | 1x | dusk | 4.5 / 4.6 | 3.5 / 3.5 | 0.2 | 0.5 | 4.3 | 579 |
| synthetic | 1x | night | 5.3 / 5.3 | 4.3 / 4.3 | 0.2 | 0.4 | 4.6 | 558 |
| chicago | 1x | day | 4.1 / 4.1 | 2.7 / 2.7 | 0.4 | 0.6 | 3.0 | 748 |
| chicago | 1x | dusk | 5.0 / 5.1 | 3.8 / 3.8 | 0.5 | 0.6 | 4.6 | 719 |
| chicago | 1x | night | 5.0 / 5.0 | 3.7 / 3.8 | 0.5 | 0.6 | 4.4 | 717 |
| chicago_res | 1x | day | 5.5 / 5.6 | 3.6 / 3.7 | 0.6 | 0.6 | 4.5 | 962 |
| chicago_res | 1x | dusk | 6.3 / 6.4 | 4.7 / 4.8 | 0.9 | 0.6 | 5.4 | 901 |
| chicago_res | 1x | night | 6.4 / 6.7 | 4.7 / 4.7 | 0.9 | 0.6 | 5.8 | 948 |
| chicago_ind | 1x | day | 4.7 / 4.7 | 3.3 / 3.3 | 0.4 | 0.6 | 3.7 | 585 |
| chicago_ind | 1x | dusk | 5.3 / 5.3 | 4.2 / 4.2 | 0.4 | 0.6 | 4.8 | 583 |
| chicago_ind | 1x | night | 5.0 / 5.0 | 4.1 / 4.1 | 0.4 | 0.4 | 4.8 | 570 |
| golden | 1x | day | **6.1 / 6.3** | 4.5 / 4.6 | 0.5 | 0.6 | 5.4 | 879 |
| golden | 1x | dusk | 6.2 / 6.5 | 4.5 / 4.6 | 0.6 | 0.6 | 5.5 | 860 |
| golden | 1x | night | 6.3 / 6.6 | 5.0 / 5.0 | 0.6 | 0.6 | 5.8 | 853 |
| synthetic | 2x | day | 12.3 / 13.5 | 9.4 / 9.4 | 0.5 | 0.8 | 10.3 | 1201 |
| synthetic | 2x | dusk | 8.2 / 8.2 | 6.5 / 6.6 | 0.5 | 0.8 | 7.7 | 1143 |
| synthetic | 2x | night | 8.8 / 9.1 | 7.1 / 7.1 | 0.5 | 0.8 | 8.0 | 1168 |
| chicago | 2x | day | 13.0 / 13.5 | 9.6 / 9.7 | 0.6 | 0.8 | 13.0 | 1219 |
| chicago | 2x | dusk | 9.4 / 9.4 | 7.7 / 7.7 | 0.7 | 0.8 | 8.5 | 1107 |
| chicago | 2x | night | 9.9 / 10.5 | 7.7 / 7.7 | 0.9 | 0.8 | 11.5 | 1133 |
| chicago_res | 2x | day | 14.5 / 14.6 | 10.3 / 10.9 | 0.8 | 0.8 | 11.7 | 1299 |
| chicago_res | 2x | dusk | 10.6 / 11.3 | 8.0 / 8.2 | 1.2 | 0.8 | 9.2 | 1377 |
| chicago_res | 2x | night | 11.6 / 12.5 | 8.2 / 8.4 | 1.2 | 0.8 | 9.5 | 1366 |
| chicago_ind | 2x | day | 14.6 / 15.2 | 12.0 / 12.2 | 0.5 | 0.4 | 12.9 | 829 |
| chicago_ind | 2x | dusk | 10.0 / 11.5 | 8.4 / 8.5 | 0.7 | 0.5 | 12.2 | 855 |
| chicago_ind | 2x | night | 9.9 / 10.8 | 8.2 / 8.9 | 0.6 | 0.4 | 10.1 | 795 |
| golden | 2x | day | 15.6 / 16.0 | 11.7 / 11.8 | 0.7 | 0.8 | 12.8 | 1208 |
| golden | 2x | dusk | 15.4 / 15.9 | 11.9 / 11.9 | 0.9 | 0.8 | 13.0 | 1230 |
| golden | 2x | night | 12.5 / 12.6 | 8.8 / 9.1 | 1.0 | 0.8 | 11.6 | 1434 |

Per-group CPU encode (1x medians, ms — sky / terrain / flora / facade / roads / post):

| Site | day | dusk | night |
| --- | --- | --- | --- |
| synthetic | 0.10 / 0.00 / 0.10 / 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.10 / 0.00 / 0.00 / 0.00 | 0.10 / 0.00 / 0.10 / 0.00 / 0.00 / 0.10 |
| chicago | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.10 | 0.10 / 0.00 / 0.10 / 0.30 / 0.00 / 0.10 | 0.10 / 0.00 / 0.10 / 0.30 / 0.00 / 0.10 |
| chicago_res | 0.10 / 0.00 / 0.20 / 0.30 / 0.00 / 0.10 | 0.10 / 0.00 / 0.10 / 0.60 / 0.00 / 0.10 | 0.10 / 0.00 / 0.10 / 0.60 / 0.00 / 0.10 |
| chicago_ind | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.10 | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.10 | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.10 |
| golden | 0.10 / 0.00 / 0.10 / 0.20 / 0.00 / 0.10 | 0.00 / 0.00 / 0.10 / 0.30 / 0.00 / 0.10 | 0.10 / 0.00 / 0.10 / 0.40 / 0.00 / 0.10 |

**Reading.** On the batched path each frame is one commit + wait: `wait_ms`
3.0–5.8 ms (1x) and the bubble (`wait − total GPU`) is 0.4–0.8 ms, down from
the Phase A loaded 0.0–1.2 (synchronous commits). Loaded 1x day walls:
synthetic 3.6, chicago 4.1, res 5.6, ind 4.7, golden 6.3 ms (Phase A loaded:
4.3/5.3/6.4/5.4/7.2), i.e. ~0.7–1.2 ms lower with radiance dome ON + FrameBatch.
`H = 8.0 − day_wall(quiet)` cannot be qualified at load1 ≥ 3.43;
**`H_provisional = 1.7 ms`** (8.0 − 6.3 golden, loaded). The first-frame
medians are 558–962 ms (1x; synthetic 570, chicago 748, res 962, ind 585,
golden 879) and 795–1434 ms (2x, live backing 2560×1760).

Probes (`SKY_PROBES=on`, default OFF): bake 1024 probes over 4 frames
(`PROBE_STEP_PER_FRAME 256`), loaded 66–178 ms total in QA runs (variance from
host load), atlas 32,768 B, `probe_valid 921–949` (site/fixture load order),
`bound=true`. gpu3d v0.16.0 measured the sampling cost at +0.125 ms (library
bench, load 7–18); the default stays OFF until a quiet-host run confirms
≤ +0.15 ms and the low-sun vegetation exposure row closes.

Bench log: `~/.hermes/cache/scratch/w13-p3/out/bench/bench_raw.log`
(script `scripts/bench_run.py`; not committed).

## Wave 13 Phase 5 — quiet-window retry: **NOT QUALIFIED** (2026-12-29, v1.4.0)

Protocol: 5 sites × day/dusk/night × 3 runs at 1× and 2× (`SKY_BENCH_FRAMES=20`,
fresh store, `SKY_OFFLINE=1`, `SKY_SITE=<site> SKY_LAYERS=osm,horizon`, site
views) + ABBA pairs on `chicago_res` 1× (cloud off vs SCT fixture, batch off vs
on, probes off vs on). `load1` **1.80 → 2.63**: the first synthetic runs were
below 2.0 but macOS background maintenance (StorageManagementService,
corespotlightd, mediaanalysisd) pushed every later block above the gate — the
protocol requires `load1 < 2.0` in every block, so the table is an **annotated
loaded upper bound / NOT QUALIFIED** and `H = 8.0 − day_wall_quiet` is **not
qualified** (`H_annotated = 2.0 ms`, golden day median 6.0 ms).

| Site | tris | day wall min/med | dusk wall min/med | night wall min/med | day GPU med | dusk GPU med | night GPU med | first d/d/n med |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: | --- |
| synthetic | 201,207 | 3.5 / 3.5 | 4.4 / 4.5 | 5.0 / 5.2 | 1.6 | 3.3 | 4.0 | 537 / 516 / 523 |
| chicago | 451,192 | 4.4 / 4.5 | 5.3 / 5.3 | 5.1 / 5.2 | 2.0 | 3.9 | 3.8 | 660 / 626 / 633 |
| chicago_res | 1,077,804 | 5.2 / 5.4 | 5.9 / 6.1 | 6.0 / 6.1 | 2.8 | 4.5 | 4.5 | 745 / 714 / 715 |
| chicago_ind | 359,190 | 4.4 / 4.5 | 5.3 / 5.4 | 5.2 / 5.3 | 2.6 | 4.0 | 4.0 | 461 / 437 / 434 |
| golden | 1,248,530 | 5.7 / 6.0 | 6.0 / 6.1 | 6.3 / 6.3 | 3.6 | 3.6 | 4.8 | 798 / 761 / 770 |

- 2× (2560×1760): day wall medians 9.8 / 10.8 / 11.3 / 11.3 / 12.0 ms; dusk
  6.7–12.1; night 7.7–9.6; first 452–830 ms (informational).
- Bubble gate: batched `bubble_ms` median **0.50–0.60 ms** (1×), 0.40–0.60
  (2×) — at the ≤ 0.6 ms boundary, annotated loaded; ABBA batch bubble day
  1.15 → 0.60 ms.
- ABBA `SKY_BATCH=off` vs on (`chicago_res`): day wall 7.05 → 5.35 (−1.70 ms),
  GPU 3.50 → 2.75 (−0.75); dusk wall 7.15 → 6.15 (−1.00); night 6.90 → 6.15
  (−0.75).
- ABBA cloud off vs SCT fixture: GPU day 2.80 → 3.40 (+0.60), dusk 4.60 → 5.70
  (+1.10), night 4.50 → 6.00 (+1.50); wall +0.65/+1.10/+1.50.
- ABBA `SKY_PROBES` off vs on: GPU +0.00 day, +0.00 dusk, +0.10 night;
  sum-passes +0.10 all phases; wall +0.05/+0.15/+0.05 — within ≤ +0.15 ms on
  this loaded host; **default stays OFF** (no board flip; quiet gate + gpu3d
  KI-67/68 low-sun vegetation row still open).
- Hard 16 ms gate passes every 1×/2× block (max 12.1 ms); first-frame gates
  pass on every 1× median (≤ 900 ms fixtures / ≤ 1100 ms loc).

Raw log/parser: `~/.hermes/cache/scratch/w13-p5/out/bench_quiet.log`,
`bench_summary.txt`, `bench_quiet.json` (scripts `bench_quiet.py`,
`parse_bench.py`; not committed).

## Wave 14 Phase A.0 — quiet-window attempt: **NOT QUALIFIED** (2026-12-29, waived per D2)

Protocol (unchanged): 5 sites × day/dusk/night × 3 runs at 1× and 2×
(`SKY_BENCH_FRAMES=20`, fresh store, `SKY_OFFLINE=1`,
`SKY_SITE=<site> SKY_LAYERS=osm,horizon`, site views) + ABBA pairs on
`chicago_res` 1× (cloud off vs SCT fixture, `SKY_BATCH` off vs on,
`SKY_PROBES` off vs on), `load1` logged before and after every run plus a
60 s trace. **Three windows attempted, none held `load1 < 2.0`:**

| Window | Time (CST) | Result | Load / contending processes |
| --- | --- | --- | --- |
| w1 | 06:28:45 | **aborted** at run 5 (`chicago` r1 `load_after 2.05`) | loads 1.59–2.05; `Storage.appex` 15 %, WindowServer 27 %, Hermes Agent helpers 10 %+7 % |
| w2 | 06:33:34 | **aborted** at run 4 (`chicago` r0 `load_after 2.05`) | loads 1.88–2.05; WindowServer 37.8 %, **live `SkiesAbove.app` v1.4.0 window (launched via Siri 06:30:11) 16.5–38 % CPU**, `/usr/sbin/screencapture` 6.5 % |
| w3 | 06:57:08 | timed out waiting for `load1 < 2.0` (15 min, zero runs; `load1=3.95` at 07:12:16) | load 3.3–5.0; **StorageManagementService 71.4 %, StorageManagement `ApplicationsStorageExtension` 99 %, WindowServer 43.7 %, `Storage.appex` 28.4 %, Firefox + GPU helper 15–16 %** |
| annotated | 06:35:40–06:38:18 | full protocol, **NOT QUALIFIED** | loads **2.81–3.96**; `StorageManagementService/ApplicationsStorageExtension` 99 % (reappeared 06:35), WindowServer 26–43 %, Hermes Agent helpers 15–25 % |

Per plan Decision 2 the owner chose **waiver only**: the full annotated table
below is recorded as a loaded upper bound / **NOT QUALIFIED**, and the
allocation uses `H_annotated − 0.5 ms` (`H` is **not qualified**:
`H_annotated = 8.0 − 6.3 = 1.7 ms`, golden 1× day median 6.3 ms; waived
headroom **1.2 ms**).

| Site (1×) | tris | day wall min/med | dusk wall min/med | night wall min/med | day GPU min/med | dusk GPU med | night GPU med | first d/d/n med | bubble med |
| --- | ---: | --- | --- | --- | --- | ---: | ---: | --- | ---: |
| synthetic | 201,207 | 3.4 / 3.5 | 4.3 / 4.4 | 5.3 / 5.4 | 1.6 / 1.6 | 3.3 | 4.0 | 541 / 532 / 541 | 0.4 |
| chicago | 451,192 | 4.6 / 4.7 | 5.2 / 5.6 | 5.3 / 5.4 | 2.0 / 2.0 | 3.9 | 3.9 | 677 / 656 / 656 | 0.6 |
| chicago_res | 1,077,804 | 5.4 / 5.6 | 6.5 / 6.7 | 6.1 / 6.3 | 2.8 / 2.8 | 5.0 | 4.5 | 781 / 725 / 772 | 0.6 |
| chicago_ind | 359,190 | 4.6 / 4.7 | 5.3 / 5.4 | 5.2 / 5.2 | 2.6 / 2.6 | 4.0 | 3.9 | 485 / 456 / 458 | 0.4 |
| golden | 1,248,530 | 6.0 / 6.3 | 6.1 / 6.3 | 6.4 / 6.4 | 3.6 / 3.6 | 3.6 | 4.8 | 827 / 805 / 798 | 0.4 |

| Site (2×, 2560×1760) | day wall min/med | dusk wall min/med | night wall min/med | day GPU min/med | dusk GPU med | night GPU med | first d/d/n med |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| synthetic | 10.6 / 11.2 | 7.1 / 7.7 | 8.1 / 8.2 | 5.4 / 5.6 | 5.2 | 6.3 | 581 / 566 / 574 |
| chicago | 11.7 / 11.8 | 8.9 / 10.3 | 9.7 / 10.5 | 5.9 / 5.9 | 7.4 | 7.7 | 720 / 685 / 689 |
| chicago_res | 12.1 / 12.8 | 10.0 / 10.5 | 10.2 / 10.4 | 6.2 / 6.3 | 7.4 | 7.4 | 805 / 762 / 776 |
| chicago_ind | 12.8 / 12.8 | 8.8 / 9.0 | 8.9 / 9.0 | 7.7 / 7.7 | 6.6 | 6.8 | 494 / 459 / 476 |
| golden | 13.6 / 14.1 | 12.7 / 13.8 | 10.1 / 10.3 | 7.9 / 8.2 | 8.0 | 7.8 | 839 / 823 / 810 |

- Hard 16 ms gate passes every 1×/2× block (max 14.1 ms); bubble median
  **0.4–0.6 ms** (at the ≤ 0.6 boundary, loaded).
- ABBA `SKY_BATCH=off` vs on (`chicago_res` 1×, loads 3.03–3.18): day wall
  min 7.3 → 5.5 (**−1.80 ms**), GPU 3.6 → 2.8 (−0.80), bubble 1.1 → 0.4;
  dusk wall −0.70, night wall +0.10 (noise).
- ABBA `SKY_PROBES` off vs on (loads 3.00–3.96): GPU min **+0.20 day /
  +0.10 dusk / +0.00 night**, sum-passes min **+0.10 / +0.10 / +0.00**, wall
  min +0.20 / −0.30 / +0.20 — the day GPU leg reads +0.20 ms loaded (Wave 13
  loaded: +0.00/+0.00/+0.10); **quiet gate still open**, default stays OFF.
- ABBA cloud off vs SCT fixture (loads 3.65–3.88): GPU min **+1.10 day /
  +1.90 dusk / +1.20 night**, sum-passes +1.80 / +1.90 / +0.70, wall
  +1.70 / +1.80 / +0.80 (loaded; Wave 13 loaded +0.60/+1.10/+1.50).
- Raw: `~/.hermes/cache/scratch/w14-phase-a/out/bench_quiet_w3annot.{log,json}`,
  `bench_summary_w3annot.json`, `load_trace_w1..w3.log` (scripts
  `bench_quiet14.py`, `parse_bench14.py`; not committed).

## Wave 15 Phase A — app 1.5.0 (gpu3d v0.32.0, facade v0.10.0, terrain v0.9.0, flora v1.1.0, BCn)

Measured 2026-12-29 on `~/Projects/skiesabove-blood` (release binary of the
1.5.0 tree; `SKY_HDR_BENCH=1 SKY_BENCH_FRAMES=8`, OSM layer, 1280×880 unless
`SKY_BENCH_SCALE=2x`). **Host LOADED: load1 3.49–4.76 (gate < 2.0) — NOT
QUALIFIED.** The harness prints the steady **median** wall/GPU plus the
first-frame breakdown; min/p95 are not exposed by this run (p95 gate is
Wave 16). Raw log: `~/.hermes/cache/scratch/wave15-a/out/bench.log`.

### Steady frames (median wall / GPU ms, day / night)

| site | 1× day wall/GPU | 1× night wall/GPU | 2× day wall/GPU | 2× night wall/GPU | first day (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| chicago | 11.4 / 2.3 | 11.7 / 4.2 | 19.9 / 7.1 | 22.4 / 11.1 | 672.2 |
| chicago_res | 12.3 / 2.9 | 14.6 / 4.5 | 20.0 / 7.9 | 29.0 / 12.6 | 858.2 |
| chicago_ind | 9.1 / 1.8 | 10.1 / 3.7 | — | — | 414.7 |
| golden | 12.7 / 3.0 | 11.4 / 2.9 | — | — | 895.5 |
| phase3 fixture | 11.8 / 3.2 | 13.3 / 6.1 | — | — | 650.3 |

All 1× medians ≤ 16.7 ms and 2× medians ≤ 33 ms on a loaded host; first frame
0.41–0.90 s (the ≤ 1.2 s gate is Wave 16; first frame dominated by
`ground_build_ms`).

### First frame with / without BCn (`chicago_res` 1× day, same load window)

| build | first total ms | `ground_build_ms` | steady median wall |
| --- | ---: | ---: | ---: |
| BCn on (default) | 858.2 | 841.5 | 12.3 |
| `SKY_BCN=off` (PNG twins) | 1213.8 | 1151.9 | 14.4 |

BCn shortens the first frame by ~355 ms on chicago_res day (no PNG decode +
no generated mip chain). `SKY_SIGN_SPILL=off`: first 846.8 ms, steady 13.6 /
13.1 ms (no measurable spill cost).

### Memory (`mem_texture_base_mib` / `mem_render_targets_mib`, QA verbs)

| site / camera | base MiB | render targets MiB | BCn textures / MiB saved |
| --- | ---: | ---: | ---: |
| chicago_res day (doors camera) | 197.69 | 71.78 | 54 / 82.50 |
| chicago night (sign camera) | — | 71.78 | 53 / 82.17 |
| phase3 fixture (FOV 36) | 178.44 | 71.78 | 45 / 45.50 |

Target ≤ 230 MiB, ceiling ≤ 500 MiB — PASS. BCn family table (all 112 ship
rows, decoded mip chain avoided − `.bcn` bytes):

| family | files ship BCn | PNG MB | BCn MB | decoded mip chain avoided MiB |
| --- | ---: | ---: | ---: | ---: |
| facade_kits | 7 | 10.7 | 20.3 | 58.0 |
| facade_tiles | 17 | 7.4 | 4.9 | 14.0 |
| flora_tiles | 9 | 8.4 | 5.7 | 16.2 |
| terrain_materials | 17 | 9.4 | 7.0 | 20.0 |
| terrain_tiles | 31 | 22.1 | 22.4 | 64.0 |
| terrain_tiles/golden | 31 | 24.7 | 22.4 | 64.0 |
| **total** | **112** | **82.6** | **82.6** | **236.2** |

Only the site's used subset loads at runtime (`bcn_mib_saved` above). Disk is
neutral (KI-W15-6); `package_dmg.sh` ships the `.bcn` and drops the PNG twin
for every `ship=bcn` row.
