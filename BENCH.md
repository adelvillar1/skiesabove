# BENCH — Phase 2 sky frame CPU build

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
- Scope: CPU-side pure frame build = `sky.scene` calls (`scene`) + mesh
  tessellation (`geometry`) + `micro3d.Frame` projection/clip/sort (`project`)
  + `ui3d` conversion to `ui.engine.TriInst` (`convert`). Window creation,
  `ui.View` layout/`submit_tris`, GUI rasterization and GPU present are
  **not** included in this number.
- Budget: 16 ms/frame from the Wave-4 plan.

## Result — PASS

| Scene | Median total | Mean total | Budget share (median) | vs 16 ms |
| --- | ---: | ---: | ---: | --- |
| Day (Chicago 2026-06-21T18:00Z) | **0.663 ms** | 0.690 ms | 4.14 % | **PASS** |
| Night (Chicago 2026-12-21T06:00Z) | **0.655 ms** | 0.656 ms | 4.09 % | **PASS** |

### Per-stage (ms)

| Stage | Day median | Day mean | Night median | Night mean |
| --- | ---: | ---: | ---: | ---: |
| `scene` (`sky.scene` records) | 0.438 | 0.451 | 0.428 | 0.429 |
| `geometry` (dome/ground/ridge meshes) | 0.038 | 0.039 | 0.039 | 0.038 |
| `project` (`micro3d.Frame` ×2 + merge/sort + sprite/line projection) | 0.105 | 0.106 | 0.103 | 0.101 |
| `convert` (`ui3d` → `TriInst`) | 0.092 | 0.094 | 0.088 | 0.088 |
| **total** | **0.663** | **0.690** | **0.655** | **0.656** |

Hot spot: the `scene` stage (astronomy: `sky.scene.bodies` + `star_sprites`
etc.) is ~65 % of the frame; no stage is anywhere near the 16 ms budget
(~24× headroom). Repeat runs in the same session measured 0.648–0.663 ms day
median and 0.655–0.655 ms night median.

### Counts (day / night)

| Count | Day | Night |
| --- | ---: | ---: |
| `total_tris` (`ui.engine.TriInst`) | 5,552 | 5,509 |
| `sky_tris` (dome+ground+ridge screen tris) | 677 | 677 |
| `dome_faces` / `ground_faces` / `ridge_faces` | 576 / 32 / 384 | 576 / 32 / 384 |
| sky mesh verts / input faces / near-clipped / culled | 746 / 992 / 338 / 24 | 746 / 992 / 338 / 24 |
| `star_sprites` / `star_tris` (5-seg fans) | 875 / 4,375 | 876 / 4,380 |
| `body_sprites` / `body_tris` (12-seg fans) | 8 / 96 | 4 / 48 |
| `line_segments` / `line_tris` (2 tris per segment) | 202 / 404 | 202 / 404 |

Triangle budget `TRI_BUDGET = 12_000` (documented in
`packages/sky.app/README.md`): 5,552 / 5,509 ≤ 12,000. The bench asserts no
budget in software; tests assert `total_tris <= TRI_BUDGET` and the exact
count formulas.
