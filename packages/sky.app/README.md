# sky.app — native sky renderer (`pkg/ui` app)

`sky.app` is the native macOS `pkg/ui` entry for Skies Above (Phase 2, refined
in Phase 2.1): it loads the committed star/constellation/comet assets once,
renders one 1280×880 sky frame into `ui.engine.TriInst` triangles with
`micro3d` v0.2.0 + `ui3d` v0.2.0, and submits it to the window through
`ui.View.tris` (`ui3d.submit_tris`). The interactive window is Phase 4;
`sky.data` network clients and the `sky.hud` controls are intentionally absent
until Phases 3–4 (see the plan
`~/.hermes/plans/2026-12-25_142512-wave4-skiesabove-app.md`).

## Manifest

`packages/sky.app/package.blood` sets `entry: "sky.app.main"` and depends on
workspace Plasma members (`geom`, `geodesy`, `astro`, `starcat`, `micro3d`,
`ui3d`, `golden`, `osmgeo`, `dem`) plus locked `.Blood` `ui` (with
`blood_ui_live_relayout_cb`) and `ui.app`, and sibling `sky.{model,data,scene,hud}`
path deps.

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

`FrameBuild { tris: Vec<ui.engine.TriInst>, stats: RenderStats, sun_alt_deg, render_sun_alt_deg, coverage, day_fade, planet_fade, line_alpha }`.
`RenderStats` records face/sprite/segment/triangle counts (`@derive(Eq)` so two
frames compare directly): `dome/ground/ridge_faces`, `mesh_verts`,
`mesh_tris_in/clipped_out/culled`, `dome/ground/ridge_screen_tris`,
`mesh_screen_tris`, `star_sprites/tris`, `body_sprites/tris`,
`line_segments/tris`, `total_tris`. `tri_checksum` is an order-sensitive
FNV-1a over screen coordinates, flags and inks for determinism tests.

Stages (also individually timed by the bench):

1. **`build_scene`** — calls `sky.scene`: `body_field` (Sun/Moon/planets/
   comets in fixed order + the visible solar-eclipse coverage `coverage` from
   the same `astro.sky_state_with_comets` call), `day_fade(render_sun_alt,
   coverage)`, `planet_fade(render_sun_alt)`, `line_alpha(render_sun_alt)` —
   the web `src/viewer.ts` formulas; `ground_spec(render_sun_alt,
   coverage)`; `star_sprites_faded(..., day_fade)`; `constellation_lines`
   (when `layers.lines`); `illustrative_ridge` / `illustrative_ridge_near`
   (when `layers.terrain`); planets' `bright` is scaled by `planet_fade`
   (`BodyField.with_planet_fade`, comets unfaded). Layer switches gate only
   draw records; observer/JD/look are never changed. `layers.daylight ==
   false` feeds `-18°` into the palette and fades while keeping the true
   `sun_alt_deg`.
2. **`build_geometry`** — tessellates unlit `micro3d.Mesh`es: dome 24 az ×
   **24 alt bands** (−5°..90°, radius 1400, **1,152 faces**), ground
   32-segment disc at y = −1.6 (radius 1400), illustrative ridge curtains far
   at radius 1180 and near at radius 540 (96 az samples each, 384 faces; bases
   sit on the ground plane y = −1.6 so the ridge meets the ground with no
   horizon sliver). Face inks are raw `sky.scene` palette colours passed
   through `ink_from_rgb` (display sRGB → linear); dome faces include the
   additive `sky.scene.dusk_glow` term per face (mid altitude/mid azimuth).
   No lighting pre-compensation exists: meshes are pushed unlit in stage 3.
3. **`project_frame`** — each mesh (dome, ground, ridge) goes through its own
   `micro3d.Frame` with `set_unlit(true)` and `set_cull(Back)`: byte-exact
   face ink (no Lambert factor), near clip, back-face cull, painter sort. A
   fresh frame (or `Frame.reset`) restores lit mode, so later lit meshes (OSM
   buildings) keep Lambert shading. Star sprites (skipped when `day_fade <
   STAR_FADE_SKIP = 0.01`) and body sprites are projected as `ScreenSprite`s
   with alpha = `bright` (already faded); constellation segments become
   `ScreenLine`s with ink alpha = `line_alpha`. `ScreenFrame` keeps the three
   mesh triangle vectors, sprites, lines and counts.
4. **`convert_frame`** — `ui3d.convert_mesh_tris` for dome/ground/ridge,
   `ui3d.convert_sprites` for stars/bodies, `ui3d.convert_lines` for
   constellation lines, concatenated in explicit **paint order**:
   `dome → stars → constellation lines → bodies → ground → ridge`.
   Ground and ridge are last (topmost), so the ridge silhouette occludes
   stars/lines/bodies behind it (the web's depth test); pkg/ui paints in
   submission order. `convert_mesh_tris` sets `MESH_SHARP_FLAGS` (all three
   edges sharp) so shared mesh edges cover exactly once (no seams/double
   blend); no app-side `meta` mutation is needed.

Ink and colour space: `sky.scene` palette values are display-referred sRGB
floats in `[0, 1]`; pkg/ui's `ui.Color` / `TriInst.ink_*` are linear sRGB
(f16, premultiplied) on a `BGRA8Unorm_sRGB` surface, and `golden.capture_png`
writes sRGB-encoded bytes. `ink_from_rgb` applies the IEC 61966-2-1
sRGB→linear transfer, so an opaque unlit face reproduces its palette byte
exactly: day ground `(0.86, 0.92, 0.78)` → PNG `(219, 235, 199)`; night
`(0.086, 0.092, 0.078)` → `(22, 23, 20)`; dome faces match
`dome_color_at`/`dome_stops` samples.

Triangle budget: `TRI_BUDGET = 12_000`. Budget arithmetic: 1,152 dome + 32
ground + 384 ridge = 1,568 mesh faces → 1,125 screen tris (891 dome / 30
ground / 204 ridge) after near-clip/cull/split; stars 0 day (`dayFade = 0`)
and 876 night × `STAR_SPRITE_SEGMENTS = 5` = 4,380 tris; 8/4 body sprites ×
`BODY_SPRITE_SEGMENTS = 12` = 96/48 tris; 202 constellation segments × 2 =
404 tris → **1,625 (day) / 5,957 (night)** `TriInst`s. `NAMES` labels are
deferred to the Phase-4 text overlay (toggling `names` leaves the triangle
stream unchanged); eclipse dimming and OSM/real horizon meshes are later
phases.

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
  (`NIGHT_JD`) Chicago frames and prints medians/means, fades and counts; see
  root `BENCH.md`.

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
all coordinates finite, exact day/night counts and 12k budget, day/night Sun
altitude, fades and palette, layer toggles change only draw content
(astronomy invariant), `sky.scene` fade formulas + star/planet scaling + skip
threshold, eclipse coverage flow from `astro` into fades/ground dim,
`ui3d.convert_mesh_tris`/`MESH_SHARP_FLAGS` + paint order
`dome→stars→lines→bodies→ground→ridge` (ground/ridge last), committed PNG
decoding (`png.decode`) checking 1280×880, luma variance, palette-exact ground
and dome-top pixels, flat ridge rows (no star/line overlay), and sha256 table
vs actual files.
