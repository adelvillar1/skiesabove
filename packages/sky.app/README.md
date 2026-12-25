# sky.app — native sky renderer (`pkg/ui` app)

`sky.app` is the Phase-2 native macOS `pkg/ui` entry for Skies Above: it loads
the committed star/constellation/comet assets once, renders one 1280×880 sky
frame into `ui.engine.TriInst` triangles with `micro3d` + `ui3d`, and submits
it to the window through `ui.View.tris` (`ui3d.submit_tris`). The interactive
window is Phase 4; `sky.data` network clients and the `sky.hud` controls are
intentionally absent until Phases 3–4 (see the plan
`~/.hermes/plans/2026-12-25_142512-wave4-skiesabove-app.md`).

## Manifest

`packages/sky.app/package.blood` sets `entry: "sky.app.main"` and depends on
workspace Plasma members (`geom`, `geodesy`, `astro`, `starcat`, `micro3d`,
`ui3d`, `golden`, `osmgeo`, `dem`) plus locked `.Blood` `ui` (with
`blood_ui_live_relayout_cb`) and `ui.app`, and sibling `sky.{model,data,scene,hud}`
path deps. `plasma/`, `workspace.blood`, and `package.lock` are unchanged by
Phase 2.

## Render pipeline contract (`src/render.blood`, namespace `sky.app`)

Pure math only — no `needs`, no I/O, no window. Asset decoding is isolated in
`src/assets.blood` (`load_assets(dir)` reads `stars.i16`, `constellations.json`,
`comets.json` through `std.sys.Fs`; pure `starcat`/`sky.scene` parsers).

Public pipeline entry points:

```blood
pub fn view_for(state: sky.model.State, width: f64, height: f64) -> sky.scene.View
pub fn build_scene(state: sky.model.State, view: sky.scene.View, assets: Assets, layers: sky.model.Layers) -> SceneInputs
pub fn build_geometry(view: sky.scene.View, inputs: SceneInputs) -> Geometry
pub fn project_frame(view: sky.scene.View, inputs: SceneInputs, geometry: Geometry) -> ScreenFrame
pub fn convert_frame(screen: ScreenFrame) -> FrameBuild
pub fn build_frame(state: sky.model.State, view: sky.scene.View, assets: Assets, layers: sky.model.Layers) -> FrameBuild
pub fn tri_checksum(tris: [ui.engine.TriInst]) -> u64
```

`FrameBuild { tris: Vec<ui.engine.TriInst>, stats: RenderStats, sun_alt_deg, render_sun_alt_deg }`.
`RenderStats` records face/sprite/segment/triangle counts (`@derive(Eq)` so two
frames compare directly); `tri_checksum` is an order-sensitive FNV-1a over
screen coordinates, flags and inks for determinism tests.

Stages (also individually timed by the bench):

1. **`build_scene`** — calls `sky.scene`: `bodies` (Sun/Moon/planets/comets),
   `ground_spec(render_sun_alt_deg, coverage=0)`, `star_sprites`,
   `constellation_lines` (when `layers.lines`), `illustrative_ridge` /
   `illustrative_ridge_near` (when `layers.terrain`). Layer switches gate only
   draw records; observer/JD/look are never changed. `layers.daylight == false`
   feeds `-18°` into the palette while keeping the true `sun_alt_deg`.
2. **`build_geometry`** — tessellates `micro3d.Mesh`es: dome 24 az × 12 alt
   bands (−5°..90°, radius 1400, 576 faces; omitted top band degenerates),
   ground 32-segment disc at y = −1.6 (radius 1400), illustrative ridge curtain
   far ring at radius 1180 and near ring at radius 540 (96 az samples each, 384
   faces). Dome/ridge use a world light from behind the camera; ground uses a
   world light from straight up, because a flat +Y ground normal cannot be lit
   by the same directional light at a pitched-up camera. `emissive_ink`
   pre-divides each palette colour by the exact Lambert factor micro3d will
   apply (`max(k, 0.02)`), making the flat faces emissive (palette-exact).
3. **`project_frame`** — `micro3d.Frame` per light (sky = dome+ridge; ground),
   `set_cull(Back)`, near clip + back-face cull + painter sort; the two
   frames' `ScreenTri`s are merged, re-numbered and `painter_sort`ed together.
   Star and body `micro3d.Sprite`s are projected with small radii; constellation
   segments become `ScreenLine`s. `ScreenFrame` keeps screen records and counts.
4. **`convert_frame`** — `ui3d.convert_tris`, `ui3d.convert_sprites`,
   `ui3d.convert_lines`, concatenated in explicit paint order: dome, ground,
   ridge, constellation lines, stars, bodies. Mesh triangles additionally get
   `TRI_SHARP_AB|BC|CA` in `TriInst.meta` so adjacent mesh faces use exact
   top-left coverage on shared edges (no background-coloured hairline seams).

Triangle budget: `TRI_BUDGET = 12_000`. Budget arithmetic: 576 dome + 32 ground
+ 384 ridge = 992 mesh faces → 677 screen tris after near-clip/cull/split;
875/876 visible stars × `STAR_SPRITE_SEGMENTS = 5` = 4,375/4,380 tris;
8/4 body sprites × `BODY_SPRITE_SEGMENTS = 12` = 96/48 tris; 202 constellation
segments × 2 = 404 tris → **5,552 (day) / 5,509 (night)** `TriInst`s. Keeping
stars as 5-segment fans is what keeps the ~2,850-star catalog well under budget.
`NAMES` labels are deferred to the Phase-4 text overlay (toggling `names`
leaves the triangle stream unchanged); daylight does not dim stars yet (matches
the Phase-1 neutral scene records); eclipse dimming and OSM/real horizon meshes
are later phases.

## App entry and modes (`src/main.blood`)

`pub fn main() -> u8` with `sky.app` state (`AppState { state, assets, width, height }`,
`Msg.Noop`). The single window is 1280×880, with a full-viewport black
container carrying `ui3d.submit_tris(mut v, fb.tris.view_of())`:

- **default** — interactive `ui.Window` 1280×880 via `ui.app.run` (`SKY_JD=<jd>`
  overrides the instant; `SKY_ASSETS_DIR` overrides `data/assets`). No HUD yet.
- **capture** — `SKY_CAPTURE_PNG=<path>` `SKY_CAPTURE_JD=<jd>`
  `SKY_CAPTURE_SIZE=WxH`: opens `ui.Window.open(w, h, ..., SurfaceMode.Headless
  { scale: BackingScale.Scale1x })`, builds one `ui.Scene`, calls
  `Scene.step_with` → `draw_app`, `ui.Window.present`, then
  `golden.capture_png(window, path)` (needs `ui.WindowHost`, provided by main),
  closes and exits 0. Headless `Scale1x` means 1 point == 1 backing pixel == 1
  PNG pixel, so micro3d viewport coordinates map 1:1 to image pixels. Exit
  codes: 2 headless window failed to open, 3 capture failed.
- **bench** — `SKY_BENCH=1 [SKY_BENCH_ITERS=41]`: runs the pure 4-stage build
  (5 warm-up then N iterations) for the day (`DEFAULT_JD`) and night
  (`NIGHT_JD`) Chicago frames and prints medians/means and counts; see root
  `BENCH.md`.

## Deterministic captures

Committed frames: `tests/fixtures/phase2/chicago_day.png` (2026-06-21T18:00Z,
JD 2461213.25, Chicago Sun +71.49°) and `chicago_night.png`
(2026-12-21T06:00Z, JD 2461395.75, Sun −71.40°), both 1280×880, default look
(yaw 0 north, pitch 26.356°, FOV 78°) and default layers. Reproduction and
sha256 table are in `tests/fixtures/phase2/NOTES.md`. There is no randomness
or clock in the render path: fixed assets, fixed JD, `ui.Scene.prefer(Instant)`,
spectral-independent arithmetic; two headless runs in an rsync copy reproduce
byte-identical PNGs (verified).

## Tests

`tests/p2_render_tests.blood`: determinism (two builds → equal stats/checksum),
all coordinates finite, count formulas and 12k budget, day/night Sun altitude
vs dome palette, layer toggles change only draw content (astronomy invariant),
`ui3d` `TriInst` conversion counts vs screen records + sharp-edge bits, and
committed PNG decoding (`png.decode`) checking 1280×880, luma variance, day
brighter than night, and sha256 table vs actual files.
