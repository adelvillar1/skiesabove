# BENCH — Phase 6a sky frame CPU build (day / dusk / night)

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
  (`geometry`: 48×32 dome, ground disc, ridge curtains, raw palette ink) +
  `micro3d.Frame` projection/clip/sort on three unlit mesh frames plus
  sprite/line frames (`project`) + `ui3d` `convert_mesh_tris` /
  `convert_sprites` / `convert_lines` to `ui.engine.TriInst` (`convert`).
  Window creation, `ui.View` layout/`submit_tris`, GUI rasterization and GPU
  present are **not** included.
- Budget: 16 ms/frame from the Wave-4 plan (all three scenes PASS).

## Result — PASS

| Scene | Median total | Mean total | Budget share (median) | vs 16 ms |
| --- | ---: | ---: | ---: | --- |
| Day (Chicago 2026-06-21T18:00Z) | **0.497 ms** | 0.501 ms | 3.11 % | **PASS** |
| Dusk (Chicago 2026-06-22T01:50Z) | **2.057 ms** | 2.059 ms | 12.86 % | **PASS** |
| Night (Chicago 2026-12-21T06:00Z) | **2.019 ms** | 2.023 ms | 12.62 % | **PASS** |

Recorded run fades: day `coverage=0.0 day_fade=0.0 planet_fade=0.05
line_alpha=0.021`; dusk `coverage=0.0 day_fade=0.2487204442468769
planet_fade=0.7589763553975015 line_alpha=0.25146258658368825`; night
`coverage=0.0 day_fade=1.0 planet_fade=1.0 line_alpha=0.42`.

### Per-stage (ms)

| Stage | Day median | Day mean | Dusk median | Dusk mean | Night median | Night mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `scene` (`sky.scene` records + fades + Milky Way) | 0.165 | 0.167 | 1.388 | 1.391 | 1.393 | 1.402 |
| `geometry` (unlit 48×32 dome/ground/ridge meshes) | 0.210 | 0.213 | 0.163 | 0.164 | 0.158 | 0.160 |
| `project` (3 unlit mesh frames + sprite/line frames) | 0.099 | 0.101 | 0.323 | 0.326 | 0.298 | 0.300 |
| `convert` (`ui3d` mesh/sprites/lines → `TriInst`) | 0.019 | 0.020 | 0.176 | 0.178 | 0.161 | 0.162 |
| **total** | **0.497** | **0.501** | **2.057** | **2.059** | **2.019** | **2.023** |

Hot spot (dusk/night): the `scene` stage is ~68 % of the frame — the Milky Way
pass generates 3,600 seeded points, precesses/projects the visible subset and
builds ~1,000–1,400 sprite records (plus the existing star field). Day is much
cheaper because `dayFade = 0` skips stars and the Milky Way entirely. Geometry
cost rose for the finer 48×32 dome (3,072 faces vs 1,152); project/convert rose
with the extra ~3.5–4.2k sprite triangles. No stage is near the 16 ms budget
(~7.8–32× headroom overall). The three scenes in one run measured day 0.497 /
dusk 2.057 / night 2.019 ms; repeat runs on this machine stayed in the same
range (day 0.47–0.56 ms, dusk/night ~2.0–2.15 ms).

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

Changes vs Phase 2.1 (`BENCH.md` at commit `319283f`: 0.324 ms day / 0.644 ms
night; 1,625 / 5,957 `TriInst`s): the dome went 1,152 → **3,072 faces**
(48 az × 32 alt bands; in-view tris 891 → 2,303), and the default-on seeded
Milky Way adds 1,167 night / 1,405 dusk 3-segment sprites (3,501 / 4,215 tris)
with day hidden (`dayFade = 0`). Dusk is the worst-case frame because civil
twilight keeps 899 star sprites and a 0.249 day fade leaves 1,405 Milky Way
points visible. Triangle budget `TRI_BUDGET = 12_000` (documented in
`packages/sky.app/README.md`): **3,037 / 11,729 / 10,870 ≤ 12,000**. Tests
assert `total_tris <= TRI_BUDGET` and the exact counts/formulas (`p2`, `p3`,
`p6`); the bench prints no verdict of its own.

Documented deviation: the web's `N = 8000` Milky Way GL points are generated as
3,600 seeded points here because every visible point costs 3 `TriInst`s in the
`ui3d` sprite fan (minimum 3 segments) and 8,000 points would push the dusk /
night frames past `TRI_BUDGET`; the band is statistically equivalent and
byte-deterministic, not point-identical to the web `Math.random()` field.
