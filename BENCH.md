# BENCH — Phase 2.1 sky frame CPU build

Measured 2026-12-25 on the app repo (`~/Projects/skiesabove-blood`).

- Machine: Apple M4 (arm64), macOS 27.2.1 (Darwin 27.2.0), 16 GiB RAM.
- Toolchain: Blood 0.0.19 (`#54f5e63e`, store vintage `#c0ae8ad1`), **release** build (`blood run --release`).
- Command (from repo root):

```sh
export PATH="$HOME/.blood/bin:$PATH"
cd ~/Projects/skiesabove-blood
SKY_BENCH=1 SKY_BENCH_ITERS=41 blood run --release sky.app.main
```

- Method (`sky.app.bench_case`): fixed 1280×880 Chicago view for the day
  (`DEFAULT_JD = 2461213.25`, 2026-06-21T18:00Z, Sun +71.49°) and night
  (`NIGHT_JD = 2461395.75`, 2026-12-21T06:00Z, Sun −71.40°) frames, default
  look/layers, assets loaded once before timing. 5 warm-up builds, then 41
  timed iterations; each iteration times the four pure stages with
  `std.perf.now_ns()` (fresh Vec allocations per iteration included in each
  stage and in total). Median and mean are over the 41 iterations.
- Scope: CPU-side pure frame build = `sky.scene` calls (`scene`; includes the
  web daylight fades and the single-pass `body_field` astro call) + unlit mesh
  tessellation (`geometry`: 24×24 dome, ground disc, ridge curtains, raw
  palette ink) + `micro3d.Frame` projection/clip/sort on three unlit mesh
  frames plus sprite/line frames (`project`) + `ui3d`
  `convert_mesh_tris`/`convert_sprites`/`convert_lines` to
  `ui.engine.TriInst` (`convert`). Window creation, `ui.View` layout/
  `submit_tris`, GUI rasterization and GPU present are **not** included.
- Budget: 16 ms/frame from the Wave-4 plan.

## Result — PASS

| Scene | Median total | Mean total | Budget share (median) | vs 16 ms |
| --- | ---: | ---: | ---: | --- |
| Day (Chicago 2026-06-21T18:00Z) | **0.324 ms** | 0.328 ms | 2.03 % | **PASS** |
| Night (Chicago 2026-12-21T06:00Z) | **0.644 ms** | 0.658 ms | 4.03 % | **PASS** |

Recorded run fades: day `coverage=0.0 day_fade=0.0 planet_fade=0.05
line_alpha=0.021`; night `coverage=0.0 day_fade=1.0 planet_fade=1.0
line_alpha=0.42`.

### Per-stage (ms)

| Stage | Day median | Day mean | Night median | Night mean |
| --- | ---: | ---: | ---: | ---: |
| `scene` (`sky.scene` records + fades) | 0.150 | 0.154 | 0.381 | 0.389 |
| `geometry` (unlit 24×24 dome/ground/ridge meshes) | 0.096 | 0.098 | 0.048 | 0.050 |
| `project` (3 unlit mesh frames + sprite/line frames) | 0.061 | 0.062 | 0.128 | 0.131 |
| `convert` (`ui3d` mesh/sprites/lines → `TriInst`) | 0.014 | 0.014 | 0.084 | 0.088 |
| **total** | **0.324** | **0.328** | **0.644** | **0.658** |

Hot spot (night): the `scene` stage (astronomy + 876 star sprites) is ~59 % of
the frame; day `scene` drops to 0.150 ms because `dayFade = 0` skips the star
list entirely and `convert` has no star fans. No stage is near the 16 ms
budget (~25–49× headroom). Repeat runs of the same command in this session
measured day median 0.313–0.381 ms and night median 0.644–0.744 ms (one
noisier run earlier in the session reached 0.874 ms night; the table is the
last clean run).

### Counts (day / night)

| Count | Day | Night |
| --- | ---: | ---: |
| `total_tris` (`ui.engine.TriInst`) | **1,625** | **5,957** |
| `mesh_screen_tris` (dome + ground + ridge) | 1,125 | 1,125 |
| `dome_screen_tris` / `ground_screen_tris` / `ridge_screen_tris` | 891 / 30 / 204 | 891 / 30 / 204 |
| `dome_faces` / `ground_faces` / `ridge_faces` | 1,152 / 32 / 384 | 1,152 / 32 / 384 |
| mesh verts / input faces / near-clipped / culled | 1,046 / 1,568 / 483 / 24 | 1,046 / 1,568 / 483 / 24 |
| `star_sprites` / `star_tris` (5-seg fans; dayFade) | 0 / 0 | 876 / 4,380 |
| `body_sprites` / `body_tris` (12-seg fans) | 8 / 96 | 4 / 48 |
| `line_segments` / `line_tris` (2 tris per segment) | 202 / 404 | 202 / 404 |

Changes vs Phase 2 (`BENCH.md` at commit f11c8e0: 0.663 ms day / 0.655 ms
night; 5,552 / 5,509 `TriInst`s): the dome doubled from 576 to 1,152 faces
(24 altitude bands) and ridge/ground/dome now project as three unlit frames
(mesh screen tris 677 → 1,125); the day frame loses all 4,375 star tris
(dayFade 0), so day total falls 5,552 → 1,625; night total rises 5,509 → 5,957
from the finer dome, with 876 star fans. Triangle budget `TRI_BUDGET = 12_000`
(documented in `packages/sky.app/README.md`): 1,625 / 5,957 ≤ 12,000. The
bench asserts no budget in software; tests assert `total_tris <= TRI_BUDGET`
and the exact counts/formulas.
