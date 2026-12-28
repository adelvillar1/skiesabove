# sky.app — native sky renderer (`pkg/ui` app)

`sky.app` is the native macOS `pkg/ui` entry for Skies Above: it loads the
committed star/constellation/comet assets once (through `sky.data.load_assets`),
and since Wave 7 Phase 3 renders the main view through the whole-scene gpu3d
v0.8.0 HDR pipeline by default — `sky.gpu.SkyGpu` draws the dome
`CustomShader`, additive HDR sky/Sun point clouds, Moon sphere and line
ribbons, and the shared ground pass into one `Rgba16f` 4× MSAA
`depth_readable` target, then `PostChain` (UnrealBloom + ACES) into an
`Srgba8` image presented on slot raw 3; composite root is `[hdr_layer]` →
`[art_layer slot 2]` → labels/HUD (`SKY_SKY=legacy` restores the Wave 6b
micro3d-sky + RGBA8 ground path). Historical LDR description: it renders one
1280×880 sky frame into `ui.engine.TriInst` triangles with `micro3d` v0.2.0 +
`ui3d` v0.2.0, submits it to the window through `ui.View.tris`
(`ui3d.submit_tris`), renders optional Phase-3 OSM building/road geometry and
the real-horizon curtain when those layers are on and ready, composites the
Wave-5c on-sky constellation ART overlay image between the upper sky and the
ground/ridge (`pump_art` → `sky.gpu.ArtGpu`, external slot raw 2), and owns
the Phase-4 HUD overlay (title, facing dial/strip, observer panel, time dock,
sky-state panel, layers drawer, constellation labels, status/credits strip),
pointer/keyboard interactions, eclipse jump, and the Phase-4b QA hooks
(selftest, scripted driver, golden capture matrix).

## Manifest

`packages/sky.app/package.blood` sets `entry: "sky.app.main"` and depends on
workspace Plasma members (`geom`, `geodesy`, `astro`, `starcat`, `micro3d`,
`ui3d`, `golden`, `osmgeo`, `dem`, `overlay`, `imaging`) plus locked `.Blood`
`ui` (with `blood_ui_live_relayout_cb`) and `ui.app`, and sibling
`sky.{model,data,scene,hud}` path deps.

## Source files

- `src/main.blood` — entry, window/runner wiring, headless capture, bench, QA
  entries (`SKY_QA=selftest`, `SKY_QA_SCRIPT`, `SKY_QA_MATRIX`) and the
  `frame_data` → `build_frame_data` draw path.
- `src/state.blood` — `AppState`/`DataConfig`, `on_msg` update function
  (HUD messages + Phase-5 picker messages + data loads + playback tick),
  `apply_tick`/`apply_now`, observer/layer/eclipses/click helpers, web-parity
  status strings, picker I/O (`open_picker`/`close_picker`,
  `reload_picker_tiles`, `picker_search`, `picker_map_click`,
  `picker_save_place`, `picker_apply`, `flush_picker_uploads`,
  `seed_phase5_fixtures`); Wave 5c adds `AppState.art_gpu:
  sky.gpu.ArtGpu` and `pump_art(mut app, mut window)` (lazy `art.json` parse
  from `app.art_dir`, `sky.gpu.art_pump`; release when ART off; no-op when the
  dirty key is unchanged).
- `src/render.blood` — pure scene/geometry/projection/conversion pipeline,
  `build_frame_data`, `tri_checksum`, `constellation_up_count`, `pick_target`
  (+ `pick_priority` table).
- `src/qa.blood` — line-oriented scripted QA driver (`parse_script`,
  `qa_new`, `qa_apply`, `qa_record_capture`, `qa_result_line`); grammar is
  documented at the top of the file (includes the Phase-5 `picker_*` verbs and
  expectations).
- `src/selftest.blood` — `run_selftest(assets, store_dir, fixtures_dir)` →
  `SelftestReport` with 73 named `CheckResult`s (pure state/effects, callable
  from tests with `provide { std.sys.Host, imaging.ImageIO }`; includes 10
  Phase-5 picker checks, 2 Phase-6a Milky Way checks and Phase-6b card checks
  incl. `click label opens card`). Sub-stores are created under a run-unique
  `selftest-run-<clock ns>` directory so repeated selftests never reuse a
  previous run's saved places/caches.

## Render pipeline contract (`src/render.blood`, namespace `sky.app`)

Pure math only — no `needs`, no I/O, no window. Asset decoding lives in
`sky.data` (`sky.data.load_assets(dir)` in `packages/sky.data/src/assets.blood`;
`Assets` is the type parameter of the pipeline). Phase-3 data geometry enters
through an optional `FrameData { osm: Option<osmgeo.Geometry>, horizon:
Option<dem.Mesh> }`; `build_frame`/`build_geometry` keep their Phase-2
signatures (default `.None`), and `build_frame_data`/`build_geometry_data`
take `Option<FrameData>`.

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

`FrameBuild { tris, sky_tris, ground_tris, stats: RenderStats, sun_alt_deg, render_sun_alt_deg, coverage, day_fade, planet_fade, line_alpha }`.
`sky_tris` is the upper sky stack (dome → Milky Way → stars → lines →
bodies), `ground_tris` the foreground stack (ground → ridge → horizon → OSM),
and `tris` their concatenation in the original paint order (Wave 5c split; the
draw path emits `sky_upper` → ART overlay image → `sky_lower` → labels/HUD).
`RenderStats` records face/sprite/segment/triangle counts (`@derive(Eq)` so two
frames compare directly): `dome/ground/ridge_faces`, `mesh_verts`,
`mesh_tris_in/clipped_out/culled`, `dome/ground/ridge_screen_tris`,
`mesh_screen_tris`, `star_sprites/tris`, `milky_sprites/tris`,
`body_sprites/tris`, `line_segments/tris`, `total_tris`. `tri_checksum` is an
order-sensitive FNV-1a over screen coordinates, flags and inks for
determinism tests.

Stages (also individually timed by the bench):

1. **`build_scene`** — calls `sky.scene`: `body_field` (Sun/Moon/planets/
   comets in fixed order + the visible solar-eclipse coverage `coverage` from
   the same `astro.sky_state_with_comets` call), `day_fade(render_sun_alt,
   coverage)`, `planet_fade(render_sun_alt)`, `line_alpha(render_sun_alt)` —
   the web `src/viewer.ts` formulas; `ground_spec(render_sun_alt,
   coverage)`; `star_sprites_faded(..., day_fade)`; `milky_way(observer, jd,
   view, day_fade)` (Phase 6a, when `layers.milky`, scene returns [] when
   `day_fade * 0.9 < 0.01`); `constellation_lines`
   (when `layers.lines`); `illustrative_ridge` / `illustrative_ridge_near`
   (when `layers.terrain`); planets' `bright` is scaled by `planet_fade`
   (`BodyField.with_planet_fade`, comets unfaded). Layer switches gate only
   draw records; observer/JD/look are never changed. `layers.daylight ==
   false` feeds `-18°` into the palette and fades while keeping the true
   `sun_alt_deg`.
2. **`build_geometry`** — tessellates unlit `micro3d.Mesh`es: dome **48 az ×
   32 alt bands** (−5°..90°, radius 1400, **3,072 gradient faces**, 49×33 =
   1,617 vertices, Phase 6d), ground
   32-segment disc at y = −1.6 (radius 1400), illustrative ridge curtains far
   at radius 1180 and near at radius 540 (96 az samples each, 384 faces; bases
   sit on the ground plane y = −1.6 so the ridge meets the ground with no
   horizon sliver). Face inks are raw `sky.scene` palette colours passed
   through `ink_from_rgb` (display sRGB → linear). Each dome vertex is sampled
   once from the continuous palette `sky.scene.dome_vertex_ink(alt,
   sun_relative_az(sun_az, az), render_sun_alt)` (= `dome_color_at` +
   `dusk_glow` via `dome_rgb`) and faces are built with
   `micro3d.Face.with_gradient(a, b, c, ink_a, ink_b, ink_c)` so pkg/ui
   interpolates the corner inks (smooth gradient + dusk glow); ground/ridge
   faces stay flat (`Face.with_ink`). No lighting pre-compensation exists:
   meshes are pushed unlit in stage 3.
3. **`project_frame`** — each mesh (dome, ground, ridge) goes through its own
   `micro3d.Frame` with `set_unlit(true)` and `set_cull(Back)`: byte-exact
   face ink (no Lambert factor), near clip, back-face cull, painter sort. A
   fresh frame (or `Frame.reset`) restores lit mode, so later lit meshes (OSM
   buildings) keep Lambert shading. Star sprites (skipped when `day_fade <
   STAR_FADE_SKIP = 0.01`) and body sprites are projected as `ScreenSprite`s
   with alpha = `bright` (already faded); Milky Way specs become sprites at
   `0.995 * STAR_SPHERE_RADIUS` with `radius_px`/`bright` from `MilkySpec`;
   constellation segments become `ScreenLine`s with ink alpha = `line_alpha`.
   `ScreenFrame` keeps the three mesh triangle vectors, sprites, lines and
   counts.
4. **`convert_frame`** — `ui3d.convert_mesh_tris` for dome/ground/ridge,
   `ui3d.convert_sprites` for Milky Way (3 segments), stars (5) and bodies
   (12), `ui3d.convert_lines` for constellation lines, concatenated in
   explicit **paint order**: `dome → Milky Way → stars → constellation lines
   → bodies → ground → ridge`. Ground and ridge are last (topmost), so the
   ridge silhouette occludes stars/lines/bodies behind it (the web's depth
   test); pkg/ui paints in submission order. `convert_mesh_tris` sets
   `MESH_SHARP_FLAGS` (all three edges sharp) so shared mesh edges cover
   exactly once (no seams/double blend); no app-side `meta` mutation is
   needed.

Ink and colour space: `sky.scene` palette values are display-referred sRGB
floats in `[0, 1]`; pkg/ui's `ui.Color` / `TriInst.ink_*` are linear sRGB
(f16, premultiplied) on a `BGRA8Unorm_sRGB` surface, and `golden.capture_png`
writes sRGB-encoded bytes. `ink_from_rgb` applies the IEC 61966-2-1
sRGB→linear transfer, so an opaque unlit face reproduces its palette byte
exactly: day ground `(0.86, 0.92, 0.78)` → PNG `(219, 235, 199)`; night
`(0.086, 0.092, 0.078)` → `(22, 23, 20)`; dome faces match
`dome_color_at`/`dome_stops` samples.

## Phase 3 — data layers, status strings and paint order

- **State (`src/state.blood`).** `AppState` adds `osm: OsmLoad { Idle, Ready {
  geometry, buildings, roads, from_cache }, Failed { failure } }`, `horizon:
  HorizonLoad { Idle, Ready { mesh, max_angle_deg, max_azimuth_deg,
  observer_elev_m, from_cache }, Failed { failure } }` and web-parity strings
  `status_osm` / `status_horizon`. `data_config()` reads `SKY_STORE_DIR`,
  `SKY_DATA_FIXTURES` and `SKY_OFFLINE`; `layers_from_env()` reads
  `SKY_LAYERS=<comma list>`.
- **On-demand loading.** Default layers keep `osm`/`horizon` OFF, so boot does
  no data I/O (and `SKY_CAPTURE_PNG` alone reproduces Phase-2 PNGs
  byte-identically; no store dir is created). `sky.app.set_layer(mut app,
  layer, on, cfg)` is the toggle entry point: an off→on edge on `.Osm` or
  `.Horizon` resets that load to Idle and runs the synchronous client
  (`sky.data.load_osm` via `net.get` closure / `sky.data.load_terrain` over
  `tiles.fetch`); toggling off hides the layer (via `frame_data`) and clears
  that layer's status line. Failed loads store a typed failure and the
  unavailable copy; off→on retries. `frame_data(s)` exposes ready geometry/mesh
  only while its layer is on.
- **Status copy (`src/viewer.ts` parity, stored in state; Phase 4 HUD owns the
  real panel).** Loading: `querying OpenStreetMap…` / `reading terrain…`.
  OSM ready: `OSM: N buildings · M roads within R m` (or `OSM: nothing mapped
  within R m`); OSM failure: `OSM unavailable — click the toggle to retry`.
  Horizon ready: `real horizon · max M.M° at A° · ground G m`; horizon
  failure: `terrain unavailable — illustrative ridges remain`. For Phase 3 the
  two strings render as a tiny 11 pt white bottom-left text overlay inside a
  `zstack` only when non-empty (absent → the Phase-2 view tree is unchanged).
- **Render meshes.** When present in `FrameData`, `build_geometry_data` builds
  the real-horizon curtain via `sky.scene.horizon_to_mesh_with_ink(mesh,
  horizon_ink(ground_spec))` (ink = mid of `ground_spec.horizon_low/high`,
  unlit) and OSM structures via `sky.scene.osm_to_mesh_palette(geometry,
  osm_palette(ground_spec), osm_road_ink(ground_spec))` (unlit). The new
  adapter is surface-aware because `osmgeo` stamps road triangles with `tint 0`
  like some buildings; `sky.scene.osm_to_mesh` is unchanged. Paint order
  becomes `dome → Milky Way → stars → lines → bodies → ground → ridge
  (illustrative) → horizon(real) → osm` (OSM topmost). The real-horizon mesh comes from
  `dem.horizon_mesh` with opposite winding to the ridge rings (camera inside
  the strip), so it is projected with `micro3d.CullMode.None`; other meshes
  keep back-face culling. `RenderStats` adds `horizon_faces`, `osm_faces`,
  `horizon_screen_tris`, `osm_screen_tris`; `mesh_screen_tris` includes both.
- **OSM palette approximation (flat unlit, plan R3).** Buildings: wall base
  `#585f68` × the six reference `TINTS`, attenuated by `0.35 + 0.65 * day_amt
  * dim`, plus the warm lit-window tint `#ffb877` × `glow = clamp((1 -
  day_amt) * 1.5, 0, 1) * 0.55` (web `lit` / `emissiveIntensity = lit *
  0.55`); day buildings read dark grey-blue, night buildings warm-lit. Roads:
  web `roadMaterial` formula `k = 0.12 + 0.88 * day_amt * dim`, RGB
  `(0.105k, 0.110k, 0.118k)` (dark asphalt, near-black at night). Roofs share
  the wall palette; no facade window textures (stylized renderer bar).
- **Blocking fetch timing (plan R2).** `net` blocks on curl; Phase-3 loads run
  synchronously when a layer starts on (`SKY_LAYERS`, or `set_layer`) and store
  the loading copy before the call. Phase 4's scheduler must move loads off the
  UI thread with a visible loading/busy state; no network happens at boot.

Triangle budget: `TRI_BUDGET = 12_000`. Phase-6a budget arithmetic (1280×880
Chicago default look/layers): 3,072 dome + 32 ground + 384 ridge = 3,488 mesh
faces → 2,537 screen tris (2,303 dome / 30 ground / 204 ridge) after
near-clip/cull/split; Milky Way `MILKY_SPRITE_SEGMENTS = 3` → day 0 (dayFade
0), dusk 1,405 sprites/4,215 tris, night 1,167/3,501; stars 0 day and
899 dusk / 876 night × `STAR_SPRITE_SEGMENTS = 5` = 4,495 / 4,380 tris;
8/5/4 body sprites × `BODY_SPRITE_SEGMENTS = 12` = 96/60/48 tris; 202/211
constellation segments × 2 = 404/422 tris → **3,037 (day) / 11,729 (dusk) /
10,870 (night)** `TriInst`s, all ≤ 12,000 (dusk is the worst case because the
Milky Way and stars overlap at civil twilight). `NAMES` labels are deferred to
the Phase-4 text overlay (toggling `names` leaves the triangle stream
unchanged); eclipse dimming and OSM/real horizon meshes are later phases.

## App entry and modes (`src/main.blood`)

`pub fn main() -> u8` with `sky.app` state (`AppState { state, assets, width, height }`,
`Msg.Noop`). The single window is 1280×880, with a full-viewport black
container carrying `ui3d.submit_tris(mut v, fb.tris.view_of())`:

- **default** — interactive `ui.Window` 1280×880 via `ui.app.run` (`SKY_JD=<jd>`
  overrides the instant; `SKY_ASSETS_DIR` overrides `data/assets`). No HUD yet.
  `SKY_LAYERS=osm,horizon` enables layers at startup (loads on demand);
  `SKY_DATA_FIXTURES=<dir>` seeds the cache from fixtures and forces offline;
  `SKY_OFFLINE=1` denies transport; `SKY_STORE_DIR=<dir>` overrides the
  store/cache root.
- **capture** — `SKY_CAPTURE_PNG=<path>` `SKY_CAPTURE_JD=<jd>`
  `SKY_CAPTURE_SIZE=WxH`: opens `ui.Window.open(w, h, ..., SurfaceMode.Headless
  { scale: BackingScale.Scale1x })`, builds one `ui.Scene`, calls
  `Scene.step_with` → `draw_app`, `ui.Window.present`, then
  `golden.capture_png(window, path)` (needs `ui.WindowHost`, provided by main),
  closes and exits 0. Headless `Scale1x` means 1 point == 1 backing pixel == 1
  PNG pixel, so micro3d viewport coordinates map 1:1 to image pixels. Exit
  codes: 2 headless window failed to open, 3 capture failed. Non-empty status
  lines are printed as `sky.app: status_osm=…` / `status_horizon=…` before
  capture.
- **bench** — `SKY_BENCH=1 [SKY_BENCH_ITERS=41]`: runs the pure 4-stage build
  (5 warm-up then N iterations) for the day (`DEFAULT_JD`) and night
  (`NIGHT_JD`) Chicago frames and prints medians/means, fades and counts; see
  root `BENCH.md`.

## Deterministic captures

Committed frames: `tests/fixtures/phase2/chicago_day.png` (2026-06-21T18:00Z,
JD 2461213.25, Chicago Sun +71.49°) and `chicago_night.png`
(2026-12-21T06:00Z, JD 2461395.75, Sun −71.40°), both 1280×880, default look
(yaw 0 north, pitch 26.356°, FOV 78°) and default layers. Reproduction and
sha256 table are in `tests/fixtures/phase2/NOTES.md`. Phase 3 adds
`tests/fixtures/phase3/chicago_osm_horizon.png` (same day instant, `SKY_LAYERS=
osm,horizon`, fixture-seeded cache, Phase 6d recapture 515,696 B, sha256
`3a58b0701db1f86b0576c0bdae81c6cadd912dd37f9ef65c4d8253e527de1f0f`) with its
provenance, exact reproduction command, and network-denied QA run in
`tests/fixtures/phase3/NOTES.md`. There is no randomness or clock in the render
path: fixed assets, fixed JD, `ui.Scene.prefer(Instant)`, spectral-independent
arithmetic; two headless runs in an rsync copy reproduce byte-identical PNGs
(verified). `SKY_CAPTURE_PNG` with default layers still reproduces the Phase-2
day PNG byte-identically (no data loading at boot).

## Tests

`tests/p2_render_tests.blood`: determinism (two builds → equal stats/checksum),
all coordinates finite, exact day/night counts and 12k budget, day/night Sun
altitude, fades and palette, layer toggles change only draw content
(astronomy invariant), `sky.scene` fade formulas + star/planet scaling + skip
threshold, eclipse coverage flow from `astro` into fades/ground dim,
`ui3d.convert_mesh_tris`/`MESH_SHARP_FLAGS` + paint order
`dome→MilkyWay→stars→lines→bodies→ground→ridge` (ground/ridge last), committed PNG
decoding (`png.decode`) checking 1280×880, luma variance, palette-exact ground
and dome-top pixels, flat ridge rows (no star/line overlay), and sha256 table
vs actual files. `tests/p6_scene_tests.blood` (Phase 6a): `gal_to_eq` reference
values, Milky Way counts/determinism/cull/projection/fade/layer gating, exact
day/dusk/night frame counts under budget, and dome 48×32 facets (3,072 faces /
2,303 in view). `tests/p6d_dome_gradient_tests.blood` (Phase 6d): dome
palette continuity (`dome_vertex_ink`/`dome_rgb`/`sun_relative_az`,
altitude midpoints + sun-relative dusk asymmetry), `Face.with_gradient`
emission through `micro3d`/`ui3d` (TriInst `ink_a/b/c`), dome vertex corner
inks matching the palette (and flat layers staying flat), counts with gradient
faces, dusk/day scanline smoothness on the committed captures (max adjacent
channel delta 1 on the clear-sky runs), and the regenerated NOTES sha256
tables.

`tests/p3_data_tests.blood` (Phase 3): OSM client pure builders + fixture
parse/extrude/cache-first + typed failure mapping; terrain fixture-seeded
cache, non-flat horizon profile, mesh counts, missing/corrupt tiles; saved
places store; places wrapper against geocode fixtures + cache; `sky.data`
assets loader; render integration (Phase-2 counts preserved with layers off;
horizon/osm added in paint order when on+ready; partial data); palette
formulas + status copy; app toggle/offline state; committed Phase-3 PNG vs
Phase-2 pixel diff, hashes and NOTES check.

`tests/p4_hud_tests.blood` (Phase 4a): formatting/readout/eclipse-search/gauge
plan/label rules, interaction reducers, click-to-face, HUD panel wiring, and
committed HUD capture checks.

`tests/p4b_qa_tests.blood` (Phase 4b): `run_selftest` returns 69 distinct
checks all ok (57 Phase-4 + 10 Phase-5 picker + 2 Phase-6a Milky Way); QA
script parser (verbs/fields/
text/errors) and executor (pass/fail/capture records); matrix `report.json`
decodes as `golden.report.v1` with all 6 rows PASS and zero diff metrics; the
six baselines decode with day > dusk > night mean-luma ordering; NOTES hashes
match actual files; HUD coord copy fix; example script/capture checks; dusk
Sun altitude ≈ −4°.

`tests/p5_picker_tests.blood` (Phase 5, 14 tests): synthetic tile fixture
decode/distinctness/NOTES, placement geometry + clipping, loader offline
fixture/missing/z14/corrupt eviction, picker state machine (open/click/apply/
cancel/reopen), click→lat/lon hand reference, drag pan anchor + click-vs-drag,
wheel zoom anchor + policy clamp, geocode fixture + cache-only search, picker
search state + result pick, saved places TempDir round-trip/dedupe/corrupt
file, modal gate (no sky look/wheel/key leak), offline missing-tile copy,
QA picker verbs parse+execute, committed picker capture + NOTES hash +
existing-capture hashes.

## Phase 4b — QA hooks, selftest, scripted driver, golden matrix

### `SKY_QA=selftest`

`src/selftest.blood` implements `run_selftest(assets, store_dir, fixtures_dir)
-> SelftestReport { checks: Vec<CheckResult { name, ok, detail }> }` — 69 named
checks driving the real `AppState`/`on_msg`/render-frame paths (groups:
presets & observer/APPLY/coords; all 9 layer toggles incl. fixture-backed OSM
68 faces / horizon 1440 faces, offline failures, and the Milky Way night
band/fade/determinism; time slider/ticks 1×/60×/600× with clamp/NOW/±1d/UTC
round-trip; look drag/arrows/wheel/FOV bounds/
snaps/dial/strip/facing copy; click-to-face Sun/Moon/Mars/label/star +
priority table; readout vs `astro` day/night/DAYLIGHT OFF; eclipse none/Dallas
total/Chicago partial/SHOW NEXT ECLIPSE/bounded none; labels fade/cull/
declutter/obstacles; saved-places store missing/round-trip/corrupt; gauge plan
caps and over-cap split; render determinism; layers-never-change-astronomy;
fixtures seeded).

The binary entry opens a headless 1280×880 window, draws one HUD frame through
`step_host_with`, closes it, runs the checks, prints `ok N name` or
`FAIL N name: detail` and `selftest: P/P passed`, and exits 0/1. Store: 
`SKY_STORE_DIR` else `$TMPDIR/skiesabove-qa-store`; fixtures:
`SKY_DATA_FIXTURES` else the committed `tests/fixtures/phase3` relative to cwd.

```sh
SKY_STORE_DIR=$(mktemp -d) SKY_DATA_FIXTURES=tests/fixtures/phase3 \
  SKY_QA=selftest /tmp/skyapp
```

Native `selftest.ts` parity: every in-scope control is covered; the web-only
GRID toggle is dropped with that dead layer (MILKY WAY is ported in Phase 6a);
DOM class/visibility checks are replaced by model state + render triangle
checks.

### `SKY_QA_SCRIPT=<file>`

`src/qa.blood` parses a line-oriented script (documented at the top of the
file): blank/`#` lines ignored; `msg <verb> [args]` drives `on_msg` / the model
reducer / synthetic-clock `advance` and click/drag gestures; `expect <field>
[args]` asserts state or sky readout (`yaw/pitch/fov/jd/lat/lon/draft_lat/
draft_lon/sun_alt/sun_az/moon_alt/moon_az/coverage/speed/tris`, `playing`,
`sky_open`/`layers_open`/`preset_open`, `layer <name> on|off`, and text fields
`observer/facing/sun_phase/sun_alt_text/sun_az_text/planets/constellations/
when/jd_label/eclipse_status/eclipse_note/eclipse_badge/moon_illum/moon_elong/
status_osm/status_horizon` compared exactly with the rest of the line; empty
value allowed); `capture <path.png>` renders the current frame headlessly via
`step_host_with` + `golden.capture_png`. Parse errors are reported with line
numbers and exit 2. Stateful `msg` verbs are refused unless `SKY_STORE_DIR` or
`SKY_DATA_FIXTURES` is set (exit 2) so scripts never touch the real app store.

Example: `tests/fixtures/phase4/qa/qa_day_night.script` (50 assertions +
capture of the post-eclipse frame); run:

```sh
SKY_STORE_DIR=$(mktemp -d) SKY_DATA_FIXTURES=tests/fixtures/phase3 \
  SKY_QA_SCRIPT=tests/fixtures/phase4/qa/qa_day_night.script /tmp/skyapp
# ok N: detail … ; qa script: 50/50 passed
```

### `SKY_QA_MATRIX=1` (golden capture matrix)

`src/main.blood` `qa_matrix` captures the 6-frame HUD matrix (day JD
`2461213.25`, dusk JD `2461213.576388889` — 2026-06-22 01:50 UTC, Sun −3.996°
at Chicago, night JD `2461395.75`; sizes 1280×880 and 1024×768), each with
HUD on, both panels open (`sky`+`layers`), default layers, Chicago preset and
default look. Each fresh capture is compared against the baseline PNG with
`golden.mean_diff` + `golden.Threshold` (thresholds `MATRIX_MAX_MEAN_ABS = 0.5`
and `MATRIX_MAX_CHANGED_FRAC = 0.002`) and evaluated with `golden.evaluate`;
rows go into a `golden.Report` written by `golden.write_report` as
`tests/fixtures/phase4/matrix/report.json` (schema `golden.report.v1`). With no
baseline present the frame self-compares (PASS, zero metrics) — baseline
generation; on a re-capture the verdict is PASS with
`mean_rgb=0.0 changed_fraction=0.0 bytes_identical=true`. On FAIL the committed
baseline bytes are kept on disk. Default out dir is the baseline dir;
`SKY_MATRIX_OUT=<dir>` writes fresh captures + report there instead;
`SKY_MATRIX_DIR=<dir>` overrides the baseline dir.

```sh
SKY_QA_MATRIX=1 /tmp/skyapp
# matrix day_1280x880: 1280x880 mean_rgb=0.0 changed_fraction=0.0 verdict=Pass bytes_identical=true baseline=true
# … (6 rows) … matrix: 6/6 passed, report tests/fixtures/phase4/matrix/report.json
```

### HUD copy fix

`sky.hud.coord_component_text(deg, is_lat)` formats one coordinate as
magnitude + hemisphere (`41.88° N`, `87.63° W`; zero → `N`/`E`).
`observer_coord_text` and the Observer panel draft rows (`draw.blood`) both use
it, so the rows no longer render `-87.63° W`; `tests/fixtures/phase4/
hud_{day,night}.png` were recaptured (new sha256 in `NOTES.md`; the 1280×880
matrix day/night frames share those bytes). Optional credits/layers font bump
was skipped to avoid layout churn.

### QA env reference

`SKY_QA` (`selftest`|`script`|`matrix`), `SKY_QA_SCRIPT=<file>`, `SKY_QA_MATRIX=1`, `SKY_MATRIX_OUT=<dir>`,
`SKY_MATRIX_DIR=<dir>`, `SKY_STORE_DIR=<dir>`, `SKY_DATA_FIXTURES=<dir>`,
`SKY_TILE_FIXTURES=<dir>`, `SKY_SEARCH_FIXTURE=<file>`, `SKY_OFFLINE=1`,
`SKY_ALLOW_NETWORK=1` (live smoke only), `SKY_LAYERS=<csv>`, `SKY_HUD=1`,
`SKY_HUD_PANELS=sky,layers`, `SKY_HUD_PICKER=1`, `SKY_CARD=<name>`,
`SKY_ART_DIR=<dir>`, `SKY_IPLOC_FIXTURE=<file>` (Phase 6c, recorded ipwho.is
body, no network), `SKY_CAPTURE_PNG=<path>` (+ `SKY_CAPTURE_JD`,
`SKY_CAPTURE_SIZE`), `SKY_BENCH=1` (+ `SKY_BENCH_ITERS`), `SKY_JD`,
`SKY_ASSETS_DIR`, `SKY_GPU_DIR=<dir>` (Wave 5a `data/gpu` root),
`SKY_VIEW_BENCH=1` (Wave 5a per-view GPU bench). View QA verbs:
`galaxy_open <id>`, `galaxy_next`, `galaxy_close`, `galaxy_observed|face|edge|closeup`,
`galaxy_preset N`, `galaxy_orbit dy dp`, `galaxy_wheel dy`,
`galaxy_labels on|off`, `milky_open`, `milky_oblique|face|edge|sun`,
`milky_close`; expectations `view_open`, `view_kind`, `view_galaxy`,
`view_preset`, `view_yaw/pitch/dist`, `view_points`, `view_labels`,
`view_label_count`.
Evidence/provenance: `tests/fixtures/phase4/NOTES.md`,
`tests/fixtures/phase4/matrix/NOTES.md`, `tests/fixtures/phase5/NOTES.md`,
`tests/fixtures/phase6/NOTES.md` and `tests/fixtures/phase7/NOTES.md`.

## Phase 5 — map picker, search, saved places

- **State (`src/state.blood`).** `AppState` adds `picker: sky.hud.PickerState`,
  `picker_images: imaging.ImageStore`, `picker_release: Vec<str>`,
  `picker_key_seq: u64` and `picker_ready: bool` (`true` in interactive runs
  and with `SKY_HUD_PICKER=1`; default false preserves Phase-4 HUD capture
  pixels). `on_msg` handles `PickerClose`, `PickerQueryInput(str)`,
  `PickerSearch`, `PickerResultPick(u64)`, `PickerSavedPick(u64)`,
  `PickerSavePlace`, `PickerApply`, `PickerMapDown/Move/Up/Cancel/Wheel`;
  `Msg.PickOnMap` opens the picker. While `picker.open`, `SkyDown/Move/Up/
  Cancel`, `Wheel` and `PanKey` are ignored so no look or click-to-face leaks
  through the modal; the overlay in `sky.hud.draw_picker` also declares
  `blocks_input`. `Msg` lost `Copy` (Phase-5 `PickerQueryInput(str)` carries a
  `str`; `@derive(Eq)` remains).
- **Tile pipeline.** `reload_picker_tiles` calls
  `sky.data.load_map_view(store_dir, vp, allow_network, PICKER_MAX_TILES)` →
  `maptile.load_viewport_capped` over shared `store_dir/cache` with the OSM
  tile source (`https://tile.openstreetmap.org/{z}/{x}/{y}.png`, identifying
  User-Agent, cache key `tiles/v1:47:<template>|z/x/y`) and stores decoded
  `png.Image` RGBA in `PickerTile`s (keys `picker_tN`). `flush_picker_uploads`
  (called each interactive runner turn and before QA captures) uploads new
  RGBA via `imaging.ImageStore.upload` into the main window and releases keys
  queued on close/reload. `open_picker` loads saved places
  (`sky.data.load_saved_places_or_empty`) and centres the viewport on the
  observer; `close_picker` queues tile releases and resets state.
- **Search / reverse.** `picker_search` normalises the query (`sky.data.
  normalize_query`), rejects <2 chars, and calls `sky.data.search_hits`
  (online, cache-first one Nominatim request) or `search_hits_cache_only`
  (offline, never network) via the opened store cache; top 5 rows stored;
  failures set `search unavailable — check network`. Clicking the map sets
  pending through `sky.hud.picker_click_at` (`maptile.screen_to_lonlat`,
  fallback name `picked location`); when online, `picker_map_click` attempts
  one `sky.data.reverse_place_name` and keeps the fallback on failure (both
  blocking single calls per plan R2).
- **Saved places.** `picker_save_place` dedupes (`picker_saved_index`, 1e-5°
  tolerance) and writes via `sky.data.save_saved_places`; feedback in
  `saved_note`. `picker_apply` closes and calls `apply_observer` with the
  pending coords/name (empty zone → LMT readout), reloading ON data layers.
- **QA verbs** (`src/qa.blood`): `picker_open`, `picker_close`, `picker_click
  x y`, `picker_drag x1 y1 x2 y2`, `picker_wheel x y dy`, `picker_search
  <text>`, `picker_pick_result i`, `picker_pick_saved i`, `picker_save`,
  `picker_apply`; expectations `picker_open on|off`, `picker_lat/lon/zoom v
  tol`, integer `picker_tiles/results/saved/missing`, text `picker_status`,
  `picker_search_status`, `picker_saved_note`, `picker_pending_name`,
  `picker_coords`, `picker_result0`, `picker_saved0`. `SKY_QA_SCRIPT` remains
  offline by default; `SKY_ALLOW_NETWORK=1` opts a scratch live smoke into the
  network (ignored when offline/fixture env is present). Example + capture:
  `tests/fixtures/phase5/qa_picker.script` (16 assertions + `picker_open.png`).
- **Fixtures.** `SKY_TILE_FIXTURES=<dir>` (`scripts/gen_phase5_fixtures.py`,
  12 synthetic 256×256 tiles for z13 2101–2102 × 3043–3045 and z12 1050–1051 ×
  1521–1523) and `SKY_SEARCH_FIXTURE=<file>` (read-only reuse of
  `plasma/geocode/tests/fixtures/search_chicago.json`) are seeded by
  `seed_phase5_fixtures`; both force offline. `tests/fixtures/phase5/NOTES.md`
  records hashes, hand click→lat/lon reference, R1 placement technique, the
  live smoke and existing-capture invariance.

## Phase 6b — constellation cards (and selftest isolation)

- **Art assets.** `scripts/gen_art_assets.py` copies the 89 reference
  `card.webp` illustrations (`~/Projects/skiesabove` commit `3250819…`) into
  `data/art/cards/<slug>.card.webp` byte-for-byte and emits
  `data/art/NOTES.md` (per-file sha256 + dimensions + total 8,898,912 bytes;
  mapping `constellations.json` `info.art` → `<slug>.card.webp`, 89/89, 0
  skipped). Attribution is in `NOTICE.md`. `sky.scene.CardInfo` /
  `parse_card_infos_json` parses the catalogue `info` blocks and
  `sky.data.Assets.cards` carries them (same `constellations.json` read).
- **Decode path.** Plasma `imaging.decode_any` (macOS ImageIO WebP) decodes
  the cards in-process; verified headless (Orion 736×1100, Andromeda 1100×877,
  Boötes 550×1100; WebP sniff; RGBA8 `w*h*4`). No offline `sips`/PNG fallback
  was needed. `sky.app` and `tests` depend on `imaging` with
  `allow_ffi: true` and declare `ffi: Ffi { symbols: ["plasma_decode_*"] }`
  so the extern `imaging.ImageIO` service can be provided at their roots.
- **Card state (`src/state.blood`).** `AppState` adds `card: sky.hud.CardState`,
  `card_images: imaging.ImageStore`, `card_release: Vec<str>` and
  `art_dir: str` (`sky.app.art_dir()`: `SKY_ART_DIR`, else `data/art` or
  `../data/art`). `open_card(mut app, name)` looks up the catalogue entry,
  closes the picker if open, queues any previous card key for release, builds
  `CardState.open_for(...)` (`cls` capitalised via `sky.hud.capitalize_first`),
  reads `<art_dir>/cards/<slug>.card.webp` and decodes it into
  `rgba/img_w/img_h` (failure sets `image_error`); unknown names are a no-op.
  `close_card` queues the key and resets to `CardState.closed()`.
  `flush_card_uploads(mut app, mut window)` releases queued keys then uploads
  `rgba` once through `ImageStore.upload` (same machinery as picker tiles),
  called from `flush_runner` (interactive loop), `capture_once`, `qa_script`
  captures and the runner turn; `OpenCard(str)` / `CloseCard` are the new
  `Msg` variants handled in `on_msg`.
- **Click routing change.** `render.blood` adds `PickKind { Body, Star, Label }`,
  `PickHit { az_deg, alt_deg, kind, name }` and `pick_hit(...)`; `pick_target`
  is now a thin wrapper returning `(az, alt)`. `apply_sky_click` inspects the
  hit kind: a **label** hit calls `open_card(name)` (reference web behaviour:
  clicking a name opens its card), while bodies/stars still `LookAt` as
  before (priority table unchanged: planet 4 > Moon/label 3 > Sun/comet 2 >
  star 1). The modal gate in `on_msg` now ignores sky drag/wheel/arrows while
  either `picker.open` or `card.open`; `open_picker` and `open_card` close the
  other modal so only one is open.
- **Modal (`sky.hud`).** `card.blood` (state, constants, copy, `capitalize_first`,
  `card_fit`) and `card_draw.blood` (`draw_card`) render the 820×640 dark panel
  over a dim scrim: kicker `Renaissance-style study`, name title, close `✕`,
  decoded illustration fitted by aspect into the 440×440 clipped figure frame,
  caption, facts (`Name means` / `Figure` / `IAU abbreviation`), note and
  provenance paragraph — copy verbatim from reference
  `src/constellation-card.ts` (the note's "toggle ART to see it on the sky"
  became true in Wave 5c; no deviation remains). Esc (`v.key(.Escape, …, Msg.CloseCard)`), scrim click
  and `✕` all send `CloseCard`; overlay is `blocks_input`.
- **QA.** `qa.blood` adds `msg card_open <name>` / `msg card_close` and
  expectations `card_open on|off`, `card_image_w|h`, text `card_name`,
  `card_slug`, `card_meaning`, `card_class`, `card_abbr`, `card_caption`,
  `card_note`, `card_source`. `SKY_CARD=<name>` opens a card in `prepare_app`
  for captures. Example script `tests/fixtures/phase6/qa_card.script`
  (18/18, offline). Committed capture
  `tests/fixtures/phase6/constellation_card.png` (1280×880, night JD
  2461395.75, `SKY_HUD=1 SKY_HUD_PANELS=sky,layers SKY_CARD=Orion`;
  Phase-6b sha256 `7d997477…`, 507,604 B, byte-reproducible; Phase 6d
  recapture `b0343773…`, 564,179 B — see below) with command + hashes in
  `tests/fixtures/phase6/NOTES.md`; prior PNGs unchanged (card only opens on
  demand; matrix resets `card` closed).
- **Selftest isolation fix.** `run_selftest` now derives a run-unique
  `selftest-run-<clock ns>` root under `store_dir` and places every sub-store
  (fixture cache, picker store, offline sub-stores, saved-places checks) under
  it, so repeated `SKY_QA=selftest` runs pass with or without `SKY_STORE_DIR`
  (previously the second run without it failed `picker saved places store`
  with `save="already saved"`). Selftest **73/73** (4 new card checks;
  `click label opens card` replaces `click face label`), tests **91**
  (`tests/p6b_cards_tests.blood`, 9 tests).

## Phase 6c — local civil clock and `USE MY LOCATION` (IP fix)

- **Local civil clock.** `state.blood` caches the observer-zone clock in
  `AppState.clock_zone` / `clock_jd_sec` / `clock_value: Option<sky.hud.LocalClock>`
  / `clock_valid`; `refresh_clock(mut app)` looks it up once per `(zone, epoch
  second)` via `sky.data.zone_clock(jd, zone)` (Plasma `tz` v0.2.0 `moment`,
  one `/bin/date` spawn; offset + short abbreviation) and stores `.None` for
  zoned-lookup failure or zone-less observers so `sky.hud.local_stamp` falls
  back to LMT from longitude. `on_msg` ends with `refresh_clock(mut app)`
  (ticks/JD cell edits/Apply/preset changes all update it); `prepare_app`
  refreshes after parsing env/args. `readout_of` passes `app.clock_value` as
  the new third argument of `sky.hud.readout`: dock primary `when` and the
  Sky-state stamp become `YYYY-MM-DD HH:MM CST` (or `… LMT`) while `jd_text`
  stays `JD … UTC`. Zone source is `Observer.zone`: presets carry IANA zones
  (`America/Chicago`, `Europe/London`, `Asia/Tokyo`, `Australia/Sydney`,
  `Pacific/Auckland`); manual APPLY and map-picker apply clear the zone (LMT,
  web `presetFor` semantics); a matched preset keeps its name+zone.
- **`USE MY LOCATION`.** `sky.hud` Observer panel shows `USE MY LOCATION`
  beside `APPLY` (`Msg.UseMyLocation`), `PICK ON MAP` on the next row, and a
  status line `HudUi.loc_status` / `loc_status_ok` under them when non-empty.
  `locate_app(mut app)` is a blocking update-path handler, never on boot:
  1. `SKY_IPLOC_FIXTURE` → read + `geocode.parse_ip_locate` offline (no
     network, even if `allow_network == true`);
  2. otherwise `cfg.allow_network == false` (the `SKY_OFFLINE`/QA default) →
     offline warn copy, no network;
  3. otherwise `geocode.ip_locate()` (Plasma `geocode` v0.2.0, keyless
     ipwho.is, UA `plasma-geocode/0.2`, 15 s timeout, 256 KiB cap, no retry).
  The result goes through `apply_ip_location`: provider/transport/HTTP/parse
  failures set a warn `loc_status` and leave the observer untouched; success
  sets observer name (`City, Region` via `located_name`), lat/lon, zone =
  provider `timezone.id` (fallback `sky.data.device_zone()`, else empty →
  LMT), drafts, and the status copy. `located_observer` applies the web
  `presetFor` 0.02° tolerance: a located point within 0.02° of a preset keeps
  that preset's name/zone/coords (and selects it in the preset row); otherwise
  the located name is used. Copy (honest: city-level IP fix, not GPS):
  `Network location · city-level`; failure
  `network location: could not determine a position — try again, or pick a city`;
  offline `network location: offline — pick a city, or use PICK ON MAP`;
  fixture unreadable `network location: fixture unreadable — pick a city, or
  use PICK ON MAP`; provider/transport/HTTP messages are adapted into the
  `network location: … — …` form (`locate_error_text`).
  **Scope decision:** CoreLocation/GPS needs a packaged `.app` with usage
  description and user consent; this phase ships the network IP fallback the
  task scoped (documented, city-level).
- **QA.** `qa.blood` reads `loc_status` / `loc_ok` and `readout_of` now
  `needs { std.sys.Fs, std.sys.Process }` for the zone clock. New committed
  script `tests/fixtures/phase6/qa_locate.script` (`msg locate`, expects
  observer/lat/lon/zone/loc_status/loc_ok/when/drafts, `capture`) runs 18/18
  with `SKY_IPLOC_FIXTURE=plasma/geocode/tests/fixtures/ip_locate_sample.json`
  (`SKY_HUD_PICKER=1 SKY_HUD_PANELS=sky,layers`) and writes the new committed
  capture `tests/fixtures/phase6/located.png` (1280×880, Phase-6c sha256 `f3f67f1d…`,
  196,535 B; Phase 6d recapture `b0f80248…`, 737,439 B — see below). QA scripts default `allow_network = false`; `SKY_ALLOW_NETWORK=1`
  opts into the live path for smoke only.
- **Parity fixture + tests.** `scripts/gen_time_fixtures.mjs` (Node Intl)
  writes `tests/fixtures/phase6/local_stamp_cases.json` (168 zone cases = 8
  zones × 21 instants incl. US/EU/AU/NZ DST boundaries + 50 LMT cases).
  `tests/p6c_clock_locate_tests.blood` (10 tests): Intl offset/wall-clock
  parity 168/168, abbreviation policy (50 match / 118 differ; real system `%Z`
  used and divergences listed in NOTES), LMT math/rounding, `normalize_abbr`,
  DST host lookups, parser/fixtures, observer selection, state glue
  (fixture/offline/provider failure/matched preset), QA verbs/source wiring,
  capture + NOTES hashes + untouched phase-2/3 hashes. Selftest **78/78**
  (5 new: preset zone vs UTC, DST boundaries, LMT, fixture locate, offline/
  failure copy); tests **101**; QA day_night 50/50, picker 16/16, card 18/18,
  locate 18/18; matrix 6/6 PASS byte-identical.
- **Captures.** Local-clock stamps + the Observer button/status row changed
  every HUD frame, so all HUD/matrix captures were regenerated and their
  NOTES/test hashes updated (phase4 `hud_day`/`hud_night`, all 6 matrix
  baselines with `report.json` unchanged, `qa_script_capture.png`,
  picker_open.png, constellation_card.png); phase-2/3 sky-only captures were
  not touched (byte-identical hashes verified). One documented live smoke of
  `msg locate` with `SKY_ALLOW_NETWORK=1` passed 6/6 (scratch, uncommitted;
  recorded in `tests/fixtures/phase6/NOTES.md`).

## Phase 6d — smooth dome via per-vertex gradient inks (micro3d/ui3d v0.3.0)

- **Adaptation**: submodule pins `micro3d` v0.3.0 and `ui3d` v0.3.0 replace
  `ScreenTri.ink` with per-corner `ScreenTri.ink_a/ink_b/ink_c`
  (`Face.corners: Option<Corners>`, `Face.with_gradient`); the app had no
  `ScreenTri.ink` reads and its flat layers (ground, ridge, OSM, horizon) keep
  emitting `Face.with_ink` (three equal corner inks).
- **Continuous palette (`sky.scene/dome.blood`)**: `sun_relative_az(sun_az,
  dir_az)` (wrapped degrees in `[-180, 180)`), `dusk_glow_rel(sun_alt,
  dir_az_rel, h)` (the existing dusk-glow formula over the relative azimuth),
  `dome_rgb(sun_alt, sun_az, dir_az, h)` (the single composition of
  `dome_color_at` + `dusk_glow`), and `dome_vertex_ink(alt_deg, az_rel_sun_deg,
  render_sun_alt_deg)` (`h = clamp(sin(alt), 0, 1)`, `dome_rgb` with Sun at
  azimuth 0). `dome_color_at`/`dome_stops`/`dusk_glow` semantics unchanged
  (Phase-1 parity fixtures pass).
- **Gradient mesh (`render.blood build_dome_mesh`)**: the 48 az × 32 alt dome
  (49×33 = 1,617 vertices, 3,072 faces) samples `dome_vertex_ink` once per
  vertex, converts sRGB → linear with `ink_from_rgb`, and emits
  `Face.with_gradient(a, b, c, ink_a, ink_b, ink_c)`; the seam column samples
  az 0°, so shared-edge corners agree across the wrap. Pushed unlit in the same
  48×32 frames, `micro3d` emits byte-exact corner inks and `ui3d` copies them
  to `TriInst.ink_a/b/c`; pkg/ui's Gouraud interpolation makes the altitude
  gradient and azimuth-relative dusk glow smooth (no bands). Tessellation kept
  (7.5° az segments are adequate for the 0.85 rad dusk-glow width); counts
  unchanged (3,037 day / 11,729 dusk / 10,870 night `TriInst`s; 2,303 dome
  tris in view).
- **Smoothness evidence** (`tests/p6d_dome_gradient_tests.blood` + probe):
  dusk matrix capture x = 640 rows 470..540 (clear sky) — old flat capture had
  6 band steps up to 15 bytes / 7 non-zero adjacent deltas; new capture max
  adjacent channel delta 1 (62/70 transitions non-zero, 20 distinct colours);
  day capture x = 640 rows 500..640 also max delta 1. All committed sky
  captures were regenerated (new hashes in each phase `NOTES.md`): matrix
  baselines refilled from an empty dir then 6/6 PASS byte-identical
  (`report.json` unchanged); QA scripts 50/50, 16/16, 18/18, 18/18.
- **Tests/bench**: tests **107** (`p6d_dome_gradient_tests.blood`: palette
  continuity/relative-azimuth asymmetry, `Face.with_gradient` → ui3d emission,
  dome vertex corner inks vs palette, counts, scanline smoothness, NOTES
  sha256); selftest **82/82** (`dome gradient faces`, `dome gradient palette
  corners`, `dome gradient emission through ui3d`, `dome gradient
  determinism`); `BENCH.md` day 0.665 / dusk 2.112 / night 2.063 ms median
  (PASS vs 16 ms). Accepted limits updated: dome banding fixed; remaining
  stylization is the 48×32 silhouette, flat untextured ridge/ground and seeded
  Milky Way approximation.

## Wave 5a — GPU view cards (Galaxy Atlas + Milky Way)

- **State/services**: `AppState` gains `views: sky.views.ViewState`,
  `view_gpu: sky.views.ViewGpu`, `gpu_dir: str` (`prepare_app` resolves
  `SKY_GPU_DIR` else `data/gpu`/`../data/gpu`). `on_msg` arms:
  `OpenGalaxyAtlas` (default `m31`), `OpenMilkyWay`, `ViewGalaxy(id)` (switch
  when open with a cached catalogue, else open/load), `ViewNextGalaxy`,
  `ViewPreset(0..3)`, `ViewOrbit(dy,dp)`, `ViewWheel(dy)`, `ViewSetLabels`,
  `ViewDown/Move/Up`, `CloseView`. `open_galaxy_view`/`open_milky_view` lazy
  parse `galaxies.json`/`milkyway_model.json` via `read_gpu_text` and close
  the picker/card first (one modal at a time); opening a picker/card closes
  the view. Sky click/drag/wheel/PanKey are gated while `views.open`.
- **Runner + capture**: `pump_view` (`sky.views.pump`) is called from
  `flush_runner`, `capture_once` and QA-script capture steps before drawing;
  `scene.invalidate()` is called before every GPU-driven frame in the
  interactive runner/capture/QA paths. Main roots for interactive, capture,
  QA script and matrix provide `ui.WindowHost`, `ui.MacUnsafeHost`,
  `gpu3d.GpuMetal`, `imaging.ImageIO` (FFI symbols `gpu3d_*` +
  `plasma_decode_*`). `draw_card` overlays the HUD/plain app when
  `views.open`.
- **QA**: `src/qa.blood` adds the view verbs/expects (see env reference
  above) plus `QaAction.GalaxyOpen(id)` (runs `OpenGalaxyAtlas` then
  `ViewGalaxy(id)`); committed `tests/fixtures/phase7/qa_views.script`
  covers all six captures and passes **60/60**.
- **Selftest/bench**: `run_selftest` adds 5 view checks (`st_views`) →
  **87/87**, covering model counts, galaxy/Milky Way sampling determinism,
  card state/presets/selector/close/reopen and input gating; `SKY_VIEW_BENCH=1`
  runs `run_view_bench` (per-view build/wall/GPU ms + fps, recorded in
  `BENCH-VIEWS.md`).
- **Evidence**: `tests/fixtures/phase7/NOTES.md` (six 1280×880 captures,
  commands, sha256, bench, before/after polish probes, regenerated HUD
  capture hashes); Wave 5a.1 polish adds `sky.views` label/chrome layout
  helpers, readable 356 px info panel, unique switcher codes, honest copy and
  retuned gpu3d v0.2 star/dust/bake gains (captures `1366b635…` `2fb2ef2d…`
  `c78a9f88…` `85ecc221…` `d02c4fb8…` `3e42b1cf…`; HUD/matrix captures
  untouched). Tests **129** (`tests/p7_views_tests.blood` 12 tests: JSON
  shape, sampling/bake determinism, pose/orbit/camera math, label
  projection/declutter, QA verbs, polish helpers, GPU Atlas/Milky Way readback
  + ≥30 fps gate, ViewGpu pump/present/labels/release, committed
  capture/NOTES hash audit); QA 50/50, 16/16, 18/18, 18/18, 60/60; matrix 6/6
  byte-identical; fresh-copy sweep green.

## Wave 5b — Solar System view + 5a.2 polish

- `state.blood`: `AppState.assets_dir` (set in `prepare_app` from
  `assets_dir()`: `SKY_ASSETS_DIR` else `data/assets` / `../data/assets`),
  `open_solar_view` (lazy parse/cache `solar_system_model.json` +
  `data/assets/comets.json` at the observer JD, closes picker/card, error
  strings on failure), `on_msg` arms `OpenSolarSystem`, `ViewSolarTab(t)`,
  `ViewSolarBody(name)`, `ViewSolarComet(des)`; `pump_view` forwards
  `gpu_dir` and needs `std.sys.Fs, imaging.ImageIO` (also added to
  `capture_once`/`flush_runner`).
- `qa.blood`: verbs `solar_open`, `solar_close`, `solar_tab planets|comets`,
  `solar_body <name>` (empty allowed), `solar_comet <des>` (empty allowed),
  `solar_orbit dy dp`, `solar_wheel dy`, `solar_labels on|off`; expects
  `solar_tab`, `solar_body`, `solar_comet` (empty expected allowed), and
  `view_kind` now returns `solar`. Generic `view_orbit`/`view_wheel`/
  `view_labels`/`view_close` work on the solar card.
- `selftest.blood`: +3 checks (`st_solar_views`) → **90/90**: solar model +
  sampling determinism, solar card state/framing (open, orbit, wheel, Earth/
  Saturn/Luna focus distances, unknown body ignored, overview reset, comets
  tab/outer framing, comet select/untoggle, close/reopen, card-closes-view),
  and 5a.2 copy/label-offset/dust constants.
- `main.blood`: `run_view_bench` adds the solar bake breakdown
  (`make_sun_texture`, `bake_solar_in_use`, halo textures), decode+bake,
  upload, and 30-frame overview/Earth/comets timings; `SKY_VIEW_BENCH=1`.
- Wave 5a.2 in `sky.gpu`/`sky.views`/`sky.hud`: Milky Way counter now
  `POINTS (SAMPLED)` (honest 320,900 = stars+dust), anchor halo/keyline
  rings, pill offset 14/38 px, `DUST_GAIN 0.20`/`DUST_MAX_ALPHA 0.25`, denser
  readable info panel, new `SOLAR SYSTEM` button. All HUD-on captures,
  phase7 captures and the six matrix baselines were regenerated (hashes in
  the phase4/5/6/7/8 NOTES and tests); `report.json` and phase2/3 sky-only
  captures unchanged.
- Counts: tests **139** (`tests/solar_tests.blood` 10 new), selftest **90**,
  QA 50/50 + 16/16 + 18/18 + 18/18 + 60/60 + 54/54 (phase8), matrix 6/6
  byte-identical. Evidence: `tests/fixtures/phase8/NOTES.md`.

## Wave 5b.1 — Solar System polish

- Six vision-review defects fixed in `sky.gpu`/`sky.views` (see
  `tests/fixtures/phase8/NOTES.md` for probes): (1) sky dome photo map
  CPU-prefiltered 8× + 3×3 blur to 256×128 with gain 7.0 and star sprites
  capped at 0.62×/fade 0.78 (kills the ~27 px JPEG-macroblock mosaic and hard
  square specks in every solar view); (2) Saturn ring drawn after the opaque
  globe with depth test + alpha blend + cull none, ring strip box-filtered 8×
  radially, pre-tint scaled 0.60, opacity 0.80 (near half crosses in front of
  the globe, far half occluded, warm translucent ivory instead of clipped
  white); (3) Earth albedo/cloud maps prefiltered 4×, cloud shadow from the
  prefiltered cloud alpha, night map converted to a 256×128 gated city-lights
  mask (land floor removed, cities boosted), Earth ambient/sun retuned,
  atmosphere ring narrower and bluer; (4) Kuiper belt 1.2× size / 1.6×
  colour / 1.4× alpha, 10-candidate solar label declutter (10/10 overview and
  comets labels, 0 overlaps), selected body row highlighted while the details
  panel is shown, Pluto (dwarf planet) copy, credit split into two readable
  10 px lines, readout `u` unit legend; (5) COMETS tab labels only the ten
  comets, per-comet marker/halo clouds with enlarged highlighted selected
  comet, selected comet label pill/anchor style, open conics sparser dashes;
  (6) no key/value wrapping, readable credit/source text.
- `sky.views.pump` solar GPU scene cache fixed to key on `gpu.solar_scene` +
  `built_key` (no per-frame decode+bake+upload).
- Regenerated all five phase8 captures: `solar_overview.png` 487,609 B
  `c9c282dd…`, `solar_earth.png` 628,673 B `c263241b…`, `solar_saturn.png`
  429,297 B `e127a699…`, `solar_comets.png` 411,123 B `c869f6ad…`,
  `solar_comet_1p.png` 433,384 B `3ec3757f…`; `qa_solar.script` 54/54
  (label counts 10/0/1/10/10). Non-solar captures unchanged (verified by
  hash). Counts: tests **140** (new prefilter test + ring occlusion asserts),
  selftest **90**, QA 50/50+16/16+18/18+18/18+60/60+54/54, matrix 6/6.

## Wave 5c — on-sky constellation ART overlay

- **Model/HUD**: `sky.model` adds `Layer.Art` / `Layers.art` (default
  `false`, matching web `src/viewer.ts:136-139` `art: false`); `sky.hud` adds
  the layers drawer 5th row `DAYLIGHT | ART` (10 toggles in 5 rows) and grows
  the HUD declutter height by 23 px (`330` for the open drawer). `sky.app`
  handles `ToggleLayer(.Art)` with no astronomy/allocation side-effects until
  the next pump; the drawer button reflects the layer state.
- **Pure geometry**: `sky.scene.art` (see `packages/sky.scene/README.md`,
  `tests/art_tests.blood`) ports the web gnomonic plate corners, cull, cap,
  fast path and 8×8 grid, returning free-corner `ArtQuad`s.
- **GPU runtime**: `AppState.art_gpu: sky.gpu.ArtGpu`; `pump_art(mut app, mut
  window)` in `state.blood` is called from `capture_once`, `flush_runner`,
  `qa_script` captures and `draw_art_layer` never decodes at boot. On the
  first on-frame it lazily reads `art.json` (via `app.art_dir`), computes the
  same Sun-altitude/coverage inputs as `frame_data` (`astro.sky_state`), and
  calls `sky.gpu.art_pump(...)` — which decodes/uploads only visible plates
  (LRU cap 24), draws them with `QuadBlend.Screen` and presents external slot
  raw 2 with `premultiplied = true`. `flush_runner`/`capture_once`/`qa_script`
  invalidate the scene when `pump_art` reports a change; the QA capture step
  always invalidates so direct QA state mutations render fresh.
- **Draw split**: `render.blood` `FrameBuild` now carries `sky_tris` (dome →
  milky → stars → lines → bodies), `ground_tris` (ground → ridge → horizon →
  OSM) and `tris` (concat, unchanged order/checksum). `draw_app_plain` and
  `draw_app_hud` emit `sky_upper` → `draw_art_layer` (`art_layer` col holding
  `v.image("art_img", (vw,vh), gpu3d.image_id(art_slot()))` when ART on and
  `image_ready`) → `sky_lower` → status/labels/HUD, so ART sits above the sky
  and below ground/ridge/HUD. ART off renders the exact previous layout
  (`phase2/3` captures byte-identical).
- **QA**: `sky.app` expectations `art_ready on|off`, `art_catalog on|off`,
  `art_plates`, `art_quads`, `art_alpha v [tol]`, `art_cache` (plus `msg
  toggle art`, `msg set_jd`, `msg look`); `tests/fixtures/phase9/qa_art.script`
  (34/34) captures `art_night.png`, `art_orion.png`, `art_day.png`,
  `art_day_off.png`, `art_off.png`. `SKY_ART_BENCH=1` prints the ART bench
  (`BENCH-VIEWS.md`). Selftest **92/92** (+2: `layer art toggle`,
  `art layer night/day projection`; 15 plates / 590 quads at night, alpha
  0.90 vs 0.045 by day).
- **Counts**: tests **147** (`tests/art_tests.blood`, 7 tests), selftest
  **92/92** twice without `SKY_STORE_DIR`, QA 50/50 + 16/16 + 18/18 + 18/18 +
  60/60 + 54/54 + 34/34, matrix 6/6 byte-identical; evidence
  `tests/fixtures/phase9/NOTES.md`; gpu3d v0.3.0 tag `v0.3.0`.
- **Regenerated captures**: phase4 hud/matrix/QA capture (drawer row),
  phase5 picker, phase6 located, phase7 six card captures (HUD strip only),
  phase8 five solar captures (HUD strip + gpu3d v0.3.0 Screen fix on halo
  quads); phase6 constellation_card and phase2/3 sky-only byte-identical.

## Wave 6a — chrome-safe HUD title gutter

- **Window chrome fact**: pkg/ui live windows are `NSWindow` with
  `NSWindowStyleMaskFullSizeContentView` + `Window.titlebarAppearsTransparent`
  + hidden title (`plasma/ui mac/shell_mac.m`) and native traffic lights, so
  the close/minimize/zoom cluster (~`x 8–68, y 8–24`) draws over the content's
  top-left corner. Headless captures never showed this.
- **Layout**: `sky.hud.CHROME_SAFE_LEFT = 88.0` (and `HUD_LEFT_PAD = 16.0`)
  moved the top-left title block to `x = 88` (`y = 14`; ink `x 88..281`,
  `y 15..62`) through a `title_gutter` wrapper in `draw_hud`; the Facing and
  Observer panels and the bottom dock keep `x = 16` and their y positions
  (`71..296`, `304..463` panel runs unchanged). The same layout is used in
  live windows and headless captures; no other HUD element draws in
  `x < 76, y < 28` except the intentional full-viewport modal scrims (behind
  native controls). `hud_obstacles` title rect is `(88, 14, 360, 74)` so
  constellation label declutter avoids the new title block too.
- **Tests**: `tests/p4_hud_tests.blood` new `p4 chrome-safe title gutter` test
  asserts authored x/obstacle rect/non-overlap at 1280 and 1024 widths and
  pixel-probes `hud_night.png` against `phase2/chicago_night.png`: safe box
  `0..76 × 0..28` has zero HUD ink, first ink `x >= 80` (at 88), gold dot
  `(90,19) = (232,196,138)`. Selftest's obstacle check asserts the title rect
  x >= `CHROME_SAFE_LEFT` (count stays 92).
- **Regeneration**: all HUD/matrix captures, phase5 `picker_open.png`, phase6
  `located.png` + `constellation_card.png` (also catches up the Wave 5c drawer
  row behind the card), phase7 six, phase8 five, phase9 five; `report.json`
  unchanged `fa9081d8…`; phase2/3 sky-only byte-identical. Details/hashes in
  each phase `NOTES.md`. QA `qa_day_night.script` capture command has **no**
  `SKY_HUD_PANELS` (its committed state is the default layers-drawer-open HUD;
  adding `SKY_HUD_PANELS=sky,layers` opens both panels and renders a different
  frame while still passing 50/50).
- **Counts**: tests **148** (147 + 1), selftest **92/92** twice without
  `SKY_STORE_DIR`, QA 50/50 + 16/16 + 18/18 + 18/18 + 60/60 + 54/54 + 34/34,
  matrix 6/6 byte-identical; fresh rsync copy `blood check` ok.



## Wave 6b — enhanced gpu3d ground pass (main-sky foreground)

- `AppState` gains `ground_gpu: sky.gpu.GroundGpu`, `ground_legacy: bool`
  (`SKY_GROUND=legacy`), `osm_rev` / `horizon_rev` (bumped on every OSM /
  horizon load outcome; the ground pass rebuilds meshes only when a revision
  changes). `pump_ground(app, window) -> bool` derives the view, sun
  altitude/azimuth, solar coverage and layer flags, passes OSM/horizon
  geometry only when their layer is on and the revision differs from the
  built cache, and calls `sky.gpu.ground_pump`; legacy mode calls
  `ground_release`.
- Draw order: `sky_upper` (micro3d) → `draw_art_layer` (gpu3d slot raw 2) →
  `draw_ground_layer` (gpu3d slot raw 3, `ground_img`) → status/card/HUD.
  When the ground pass owns the foreground, `build_sky_frame` submits only
  the upper sky (`ground_tris` empty); legacy/fallback draws `ground_tris`.
- Pumps run in `capture_once`, the interactive `flush_runner`, the scripted
  QA capture branch and `qa_selftest`; the scene is invalidated when the
  ground pass renders/releases.
- QA expectations: `ground_ready`, `ground_tris`, `ground_buildings`,
  `ground_road_tris`, `ground_wall_tris`, `ground_roof_tris`,
  `ground_horizon_tris`, `ground_trees`, `ground_blocks`; phase10
  `qa_ground.script` 24/24. Env `SKY_GROUND_BENCH=1` runs the ground bench
  (`BENCH-VIEWS.md`); `SKY_GROUND=legacy` is the A/B fallback to micro3d
  ground tris.
- Evidence: `tests/fixtures/phase10/` (five clean 1280×880 captures + three
  QA captures + NOTES), all affected HUD/matrix/view/solar/art captures
  regenerated with updated hashes in their NOTES; matrix 6/6 byte-identical;
  tests 158/158, selftest 92/92.

### Wave 6b.1 — lighting / fog / road polish (on the same pass)

- `pump_ground` unchanged in shape; it now hands the pass a `GroundLight`
  calibrated to the web three-light rig (sun `#fff4e0`, ambient `#223044`,
  hemisphere `#8fa9c8`/`#3a3a30`, `sky.gpu.SUN_GAIN = HEMI_GAIN = 1.83`),
  ground/palette tints computed directly from `GroundSpec` (ground tint =
  palette linear ÷ measured `ground_texture()` linear mean × 0.86; road tint =
  legacy road display colour ÷ horizontal light) and an OSM-only pre-light
  aerial fog (`gpu3d.Fog.new_pre_light`, 35..520 m) — ground disc, ridges and
  trees/blocks draw with `fog = .None` (web parity). Trees/blocks/roads/
  buildings use `gpu3d.Hemi` (gpu3d v0.5.0).
- Evidence: `tests/fixtures/phase10/NOTES.md` (before → after pixel probes:
  ground day/dusk/night means vs palette, road ribbons day/dusk/night, Tower
  A face ratio 1.06 → 1.46, ridge gradient, garage fix). All 38 committed
  PNGs regenerated honestly; new hashes in every NOTES; tests 159/159,
  selftest 92/92, QA 50/50 + 16/16 + 18/18 + 18/18 + 60/60 + 54/54 + 34/34 +
  24/24, matrix 6/6 byte-identical (`report.json` unchanged).

### Wave 6b.2 — directional sun shadows + ground polish

- `sky.gpu` v0.5.0 on gpu3d **v0.6.0** (submodule pin tag `v0.6.0`):
  `ground_pump` runs `ensure_shadow` before the main frame while
  `shadow_active(sun_alt, daylight)` (DAYLIGHT on and rendered Sun alt > 0.5°):
  creates a `gpu3d.ShadowMap` from `shadow_config(sun_dir)` (web camera:
  ortho ±450 m, eye 1000 m toward Sun, near 1, far 1600, 2048², bias −0.0004,
  normal 0.06, slope_bias 0.00035), renders a depth-only pass for casters
  (trees/blocks when terrain; OSM building meshes when osm_on; never
  ground/roads/ridges/horizon), binds it to the ground target, and re-renders
  only when the Sun moved > 0.02° or the caster set changed (cached; 0.2 ms
  GPU). Night/dusk skip the pass and call `rt.set_shadow(.None)`. The ground
  disc (lit path: tint ÷ horizontal light, `receive_shadow`, pre-light horizon
  blend 140..800 m), roads, buildings, trees and blocks receive shadows; only
  the sun term is scaled. `GroundGpu` exposes `shadow_map/shadow_valid/
  shadow_enabled/shadow_sun_alt/shadow_sun_az/shadow_terrain/shadow_osm/
  shadow_osm_rev/shadow_gpu_ms`; `SKY_GROUND_BENCH` prints `shadow_pass_ms` +
  `shadow=on|off`.
- Polish in the same pass: `ground_texture_soft()` uploaded (contrast ×0.62),
  `GROUND_TINT_GAIN 0.83`, `ROAD_NIGHT_FACTOR 0.17`, block `#4c5560`; OSM
  fixture adds near street building G (7 buildings / 56 wall / 14 roof tris,
  78 OSM tris, frame 3010 tris; `overpass_chicago.json` `91375f19…`).
- Evidence: `tests/fixtures/phase10/enhanced_shadows_osm.png` (09:00 CDT:
  near building shadow 0.63× sunlit luminance, blue-grey, attached at base,
  walls free of acne) + before → after probes in `phase10/NOTES.md`; every
  committed PNG/matrix baseline/QA capture regenerated; tests **162/162**, selftest
  92/92 twice without store, QA 50/16/18/18/60/54/34/24, matrix 6/6; bench
  day steady 1.3–1.8 ms combined (555–775 fps), shadow pass 0.2 ms GPU once.

### Wave 6b.3 — literal web physical lighting rig (ground pass)

- `sky.gpu` v0.6.0 (gpu3d v0.6.0 unchanged): `ground_lighting` now reproduces
  `src/viewer.ts` / `src/osm.ts` literally — every light colour is pre-scaled
  by `LIGHT_INV_PI = 1/π` on the CPU (Three.js `MeshStandardMaterial` BRDF;
  gpu3d's shader has no /π): sun `#fff4e0·2.4·(1−cov·0.94)·clamp(day_amt·1.6,0,1)/π`,
  ambient `#223044·(0.10+0.38·(1−day_amt))/π`, hemisphere colours = the web's
  LINEAR `GroundSpec.horizon_rgb` `hz` (sky `hz·2.4·day_amt·dim/π`, ground
  `hz·(0.55,0.55,0.50)·2.4·day_amt·dim/π`), OSM fog `hz·0.95`. Ground material
  = raw web dark ground texture (uploaded sRGB, repeat) × linear
  `(0.86,0.92,0.78)·gk` (`gk = 0.10+0.90·day_amt·dim`) — the ×26/palette tint
  mapping, `ground_texture_soft` contrast compression, `GROUND_TINT_GAIN` and
  the pre-light horizon blend are removed; `ground_tint_lit`, `SUN_GAIN`,
  `HEMI_GAIN`, `AMBIENT_GAIN`, `ROAD_NIGHT_FACTOR` and `GROUND_TEX_MEAN_LINEAR`
  are gone. Roads use linear `(0.105,0.110,0.118)·k` (`k = 0.12+0.88·day_amt·dim`);
  blocks revert to web `#3d444d`; facade material colour is white with the
  per-building TINTS carried as mesh tints. The ground disc is drawn lit
  (sun + ambient + hemisphere) at every phase and receives shadows while
  `shadows_on`; hemi is applied to ground/trees/blocks/roads/buildings.
- Expected vs measured (independent Python calculation): day 13:00 mean texel
  (44,48,37) dark olive → measured pixel (43,47,36), foreground mean
  (42.6,46.3,35.5); 09:00 shadow capture lit (39,43,33)/(41.1,45.5,35.4),
  shadow (25,31,26)/(23.8,29.1,24.2) = **0.63×** display luminance (linear
  0.56), B/R 1.015 vs 0.86; day road (99,102,105)/(96.8,100.4,103.7); Tower A
  fill shade (52,63,74); dusk mean texel (0,1,1) / measured ground (0.6,1,1);
  night (0,0,0)/(0,0,0). Near-horizon ≥235 pixels 728 → 0.
- Shadow ratio stays 0.63× because the web's full-daylight hemisphere
  (2.4·hz/π ≈ 0.46–0.66) dominates a 37° Sun (ndl 0.606 → 0.35–0.46); reported
  as formula-faithful, no invented gain. Ridge palette unchanged; vision reads
  the day near ridge coherent, not too bright vs the dark ground.
- Evidence: `tests/fixtures/phase10/NOTES.md` Wave 6b.3 section; all 40
  committed PNGs regenerated honestly with new sizes/sha256 in every NOTES;
  matrix 6/6 byte-identical (`report.json` unchanged `fa9081d8…`); tests
  **162/162**, selftest 92/92, QA 50/16/18/18/60/54/34/24; bench
  `SKY_GROUND_BENCH=1`: first frame 25.6–32.3 ms, day 1.3–1.6 ms (623–783 fps),
  night 0.8–1.5 ms (671–1210 fps).


### Wave 6b.4 — raw-linear ground texture (web colour-space parity)

- `sky.gpu` v0.6.1 (gpu3d v0.6.0 unchanged). The 6b.3 port uploaded the web
  `groundTexture()` as sRGB; in three r160 a `CanvasTexture` with no
  `colorSpace` is `NoColorSpace` and sampled RAW, so the web's ground bytes
  32..62 are LINEAR albedo (byte/255, mid albedo 0.118..0.243; mean
  0.1717/0.1772/0.1498) rather than sRGB-decoded (0.0252/0.0266/0.0197).
  `ground_gpu.blood` now uploads the ground texture `srgb = false`
  (RGBA8Unorm raw); the facade/window-light maps remain sRGB (web
  `SRGBColorSpace`) and our ridge/horizon gradient textures remain sRGB. The
  6b.3 light-rig formulas (1/π, hz hemisphere, ambient, sun, ground/road
  tints), geometry, roads, buildings, blocks and shadow map are unchanged.
- Expected vs measured (independent Python): day 13:00 mean texel
  (116,123,105) → pixel (115,122,103), foreground mean (114.0,120.8,102.7);
  09:00 sunlit (103,111,96) → (106.7,114.7,99.1), cast shadow (74,85,78) →
  (71.7,82.9,76.3) = 0.715 display luminance / 0.498 linear (sum-byte 0.720;
  Δ ≈ 35 bytes/channel vs 6b.3's 9.6 on near-black); road 13:00 / 09:00
  (96.8,100.4,103.7) / (86.5,91.7,95.9); Tower A box (84.3,95.6,104.4) / side
  (67.6,79.0,87.4); block face (45,53,62); dusk (3,4,4); night (0,0,0);
  near-horizon ≥235 px 0. Shadow reading: the 09:00 shadow band is the same
  ~8-row strip (rows 748..756, x ~710..935) and now sits on mid-tone ground
  with ~35-byte contrast (formula-faithful; hemi dominates a 37° Sun).
- Vision (full frames + crops): `enhanced_day` and `enhanced_day_osm` read as
  coherent mid-tone olive/khaki daylight terrain — neither black-crushed nor
  cream-washed, no pale horizon sliver, no facade acne; `enhanced_shadows_osm`
  shows a darker soft horizontal shadow strip (measurable, visible; thin at
  25 m without MSAA/contact AO); `enhanced_dusk_osm` ground is dark but
  non-zero; `enhanced_night` / `enhanced_night_osm` ground is (0,0,0) as in
  6b.3 (literal rig under LDR sRGB8; parity kept, no lift invented).
- Evidence: `tests/fixtures/phase10/NOTES.md` Wave 6b.4 section; 38 of 40
  committed PNGs regenerated honestly (all sizes/sha256 updated in every
  NOTES; `phase6/constellation_card.png` and `phase9/art_orion.png` stayed
  byte-identical); matrix 6/6 byte-identical (`report.json` unchanged
  `fa9081d8…`); tests **162/162**, selftest 92/92, QA
  50/16/18/18/60/54/34/24; bench `SKY_GROUND_BENCH=1` 3 runs: first frame
  24.7–28.1 ms, day 1.3–1.5 ms (677–794 fps), night 0.9–1.4 ms (737–1122 fps).

## Wave 7 Phase 3 — whole-scene HDR main view (default; 2026-12-26)

- **State:** `AppState` gains `sky_gpu: sky.gpu.SkyGpu`, `sky_legacy: bool`
  (`SKY_SKY=legacy`; default false = HDR). `using_hdr(s) = !s.sky_legacy &&
  s.sky_gpu.image_ready`. `pump_ground` (state.blood) dispatches: HDR default
  → `sky.gpu.sky_hdr_pump` (with `build_scene` sky inputs, `astro.sky_state_with_comets`,
  OSM/horizon revision-keyed geometry, `ground_prepare` + shared frame) and
  `sky.gpu.sky_hdr_release` when switching to legacy; legacy → old micro3d sky
  + RGBA8 `ground_pump` (`SKY_GROUND=legacy` releases the GPU ground back to
  micro3d ground tris), releasing
  any legacy GPU ground before returning to HDR. HDR ignores
  `SKY_GROUND=legacy`.
- **Draw order:** in `draw_app_plain`/`draw_app_hud` `draw_base_stack` draws
  the HDR layer (`image slot raw 3`, full viewport, `hdr_layer`/`hdr_img`) then
  ART slot 2 over it, then labels/HUD — web z-order. Legacy keeps
  `sky_upper` → ART → `sky_lower`/GPU ground.
- **QA verbs/expects:** `sky_hdr_ready on|off`, `sky_points N`, `sky_lines N`,
  `sky_glare <v> <tol>`, `post_bloom on|off`, `sky_engine hdr|legacy`. The
  scripted QA driver now pumps picker/card/view/art/ground after every action
  (so capture-less scripts observe ready counters; same-key pumps no-op).
- **Capture hooks:** `SKY_CAPTURE_YAW=<deg>` + `SKY_CAPTURE_PITCH=<deg>` apply
  a look override before `SKY_CAPTURE_PNG` (used for `hdr_sun_glare` and
  `hdr_eclipse`); Wave 7 Phase 5 adds capture-only `SKY_CAPTURE_FOV=<deg>`
  (`AppState.capture_fov`, `app_view` writes `View.fov_y_deg` directly,
  bypassing the model 20–110° clamp; app zoom limits unchanged; used for
  zoomed `hdr_eclipse` at 12°).
- **Bench:** `SKY_HDR_BENCH=1` (uses `osm,horizon` fixtures) prints first-frame
  (incl. `tex_ms`, `ground_build_ms`, shadow/scene/post GPU ms) and 30-frame
  steady median wall/GPU/fps for day/dusk/night; numbers in `BENCH-VIEWS.md`
  (`2.6–5.1 ms` wall, `196–378 fps`, GPU scene+post `1.0–1.4 ms`).
- **Evidence:** `tests/fixtures/phase11/NOTES.md`; 7 new captures + `qa_hdr`
  19/19; all 40 prior main-view captures regenerated through HDR with NOTES
  sha256/size + hash tests updated (68 PNGs total, 21 static unchanged);
  matrix 6/6 byte-identical after empty-dir regen (`report.json` unchanged);
  legacy `SKY_SKY=legacy` reproduces old day `fabce25f…` / night `08eb891e…`
  hashes. Tests **171/171** (`ph7_sky_tests.blood` 9 new), selftest 92/92 ×2.
  QA 50/16/18/18/60/54/34/24/19. Deviations (Sun as HDR point layers from
  radial stops, HDR-only window emissive gain 3.5, flat-normal Moon sphere,
  no AO yet) in `tests/fixtures/phase11/NOTES.md`.

## Wave 7 Phase 5 — HDR look polish (2026-12-26)

- **Look (HDR path only):** night window `HDR_EMISSIVE_GAIN` 3.0 (halo pixels
  459→3,651, max red 249, no clipping); Milky Way 8,000-point 3-sprite band
  (third ×48/alpha ×0.20 halo + alpha/radius contrast compression, mean
  22.68→29.21, p99 91.8→83.1, reads broad diffuse band); brightest-star glint
  `mag ≤ 2.5` ×3.5 linear (14 in north view, ~8–12 restrained halos); eclipse
  capture zoomed at `SKY_CAPTURE_FOV=12` (~40 px discs, asymmetric crescent,
  no stray specks) via capture-only `AppState.capture_fov`/`app_view`,
  eclipse-only Moon ambient/hemi dim × `(1−cov·0.9)` in `sky_hdr.blood`,
  glow gain `(1−cov·0.9)²`, and `build_scene_hdr` eclipse suppression
  `(1−cov·0.9)²` on stars/Milky Way/planet/comet brightness and `line_alpha`.
- **Evidence:** 19 PNGs regenerated (phase2 night, phase4 HUD night + QA
  capture, matrix dusk/night ×2 sizes, phase6 card, phase9 art_night/off/
  orion, phase10 night/OSM/dusk/QA night, phase11 dusk/night/night_osm/
  eclipse); 49 unchanged; 68 total; affected NOTES sha/size + hash tests
  updated; `qa_hdr` 20/20 (sky_points 10222/8697), all QA scripts pass; tests
  **175/175**, selftest 92/92, matrix 6/6 byte-identical; legacy `SKY_SKY=
  legacy` and `SKY_AO=off` day hashes preserved. Bench `SKY_HDR_BENCH=1`:
  steady wall day 2.8–5.8 / dusk 9.0–10.7 / night 8.8–12.6 ms (worst 12.6 ms
  < 16 ms gate, 79–363 fps), combined GPU 0.7–2.1 / 3.6–4.4 / 3.0–4.4 ms
  (broad halo fill trade-off; post 0.5–1.2, AO 0.2–0.7). Optional ridge/ground
  aerial blend probed and not applied (documented structural limit).

## Views Stage B — animation clocks + showcase migration (2026-12-26)

- **Pins/API:** `plasma/gpu3d` → **v0.9.0** (`f829397`: `PointOpts.model` +
  `cyl_spin`/`CylSpin`), new submodule `plasma/showcase` → **v0.1.0**
  (`70d2814`: `Pose`/`Clock`/`SpinParams`/`PlaqueScene`/`PlaqueDrawOpts.marker`/
  `project_labels`/`spin_labels`). `sky.gpu`/`sky.views`/`sky.app`/`tests`
  depend on `showcase` (`allow_ffi: true`) per showcase KI-10 (consumer
  manifests need `gpu3d` `allow_ffi` + `ffi.symbols ["gpu3d_*"]`).
- **Animated render:** `sky.views.ViewState` owns `spin_myr`, `playing`,
  `diff_on`, `diff_mix`, `solar_speed_ix`; `view_gpu` uploads a
  `sky.gpu.ViewScene` (`showcase.PlaqueScene` + spin profile + Sun-marker
  index/radius) lazily per open view and draws with `vs.clock()`; Milky Way
  extras split static ring/spoke (281) + Sun marker (5) drawn with
  `PlaqueDrawOpts.marker(idx, spin_model_at(clock, spin, R0))`; galaxy/Milky
  labels co-rotate via `spin_labels` when spinning. `apply_tick` advances the
  view after `Tick(clamped)`; the 33 ms tick repaints a bumped `rev`, ~30 fps.
- **Controls:** galaxy/milky chips `PAUSE` (+ `DIFFERENTIAL` on Milky Way);
  solar `PAUSE`/`PLAY`, `NOW`, speed segmented `¼×/1×/8×/60×`; msgs
  `ViewSetPlaying`/`ViewSetDiff`/`ViewSetSolarSpeed`/`ViewSolarNow`.
- **QA:** `view_play`, `view_time`, `view_diff`, `view_speed`, `view_now` +
  expects `view_playing`, `view_diff`, `solar_speed`, `spin_myr`, `solar_jd`,
  `diff_mix`. `tests/fixtures/phase12/qa_anim.script` (30/30, 3 captures).
- **Evidence:** tests (+7 `anim_tests.blood`, + click cases), selftest
  **94/94** ×2, QA all scripts + phase12, matrix 6/6, phase7/8 11 cards
  regenerated for visible controls (t=0 canvas unchanged), phase12 3 new
  captures; all other PNGs byte-identical.

## Wave 8 Phase 3a.1 — vision-review fixes, baked facade tiles, probe tests

- **Baked facade tiles at startup:** main sets
  `app.ground_gpu.facade_tiles_dir = "${assets_dir}/facade_tiles"`; the ground
  pass decodes the 42 committed PNGs in `data/assets/facade_tiles/`
  (`manifest.tsv` pinned shas; generator:
  `blood run --release facade.main -- --tiles-dir data/assets/facade_tiles`)
  instead of generating tiles at runtime. `ground_tiles_png` QA verb reports
  42 when baked tiles were used (0 = runtime fallback). First frame
  541.9 → 105–110 ms (ground bench), 540–579 → 118–121 ms (HDR bench).
- **New env hooks:** `SKY_SHADOWS=off` (shadow A/B; sets
  `app.ground_gpu.shadows_off`), `SKY_CAPTURE_PITCH`, `SKY_CAPTURE_FOV`
  (city vista captures); `SKY_DATA_FIXTURES` seeds `osm_city.json` for phase13.
- **QA verbs:** `ground_gable_tris`, `ground_tiles_png` added to
  `qa.blood`; `qa_city.script` 25/25 (adds `ground_gable_tris 20`,
  `ground_tiles_png 42`; `ground_extra_tris 59148`, `ground_facade_bytes
  39321600`), `qa_ground.script` 30/30 (`ground_gable_tris 4`,
  `ground_extra_tris 26071`).
- **Tests:** `tests/phase3a1_tests.blood` (6 tests: baked PNGs == facade
  v0.3.1 generators byte-for-byte + 39,321,600 B decoded; `city_day` shadow
  band mean 98.2 vs sunlit foreground 117.6; dusk/night ground luma 42 / 14
  and `ground_floor` gating; line HDR compensation matches web (42,58,75) and
  night line energy 184,158 → 76,825; emissive gains + 0 px ≥ 250 + halo ring
  thresholds; gable brick / plinth concrete capture probes). Full suite
  **194/194**; selftest 94/94 ×2; QA all scripts green; matrix 6/6.
- **Captures regenerated:** day OSM at 16:00 CDT (`enhanced_day_osm`,
  `chicago_osm_horizon`, `hdr_day_osm` = `d689dba3…`), `city_day` at
  pitch 16 / FOV 62 JD 2461213.375 (`751ad11e…`), `city_closeup` at 09:00
  (`b9978dac…`), dusk/night captures with twilight ground + line
  compensation + emissive gains (`city_dusk` `f92261a1…`, `city_night`
  `2be196f7…`, `hdr_dusk` `c6ec5562…`, `hdr_night` `66ddf493…`,
  `hdr_night_osm` `54bda31a…`, `enhanced_dusk_osm` `7b40e313…`,
  `enhanced_night_osm` `54bda31a…`). Day captures without OSM unchanged.
  Details in `tests/fixtures/phase{3,10,11,13}/NOTES.md` and the root README.

## Wave 8 Phase 3a — facade buildings + phase13 test city (2026-12-26)

- **Data plumbing:** `OsmLoad.Ready` gains `kinds: Vec<sky.gpu.OsmBuildingHint>`
  (from `sky.data.OsmOutcome.Ready.kinds`); `state.blood` builds `osm_kinds`
  and passes `osm_kinds.view_of()` to `sky.gpu.ground_pump` / `sky_hdr_pump`
  at both pump call sites (legacy ground path + HDR path). `seed_osm_fixture`
  prefers `overpass_chicago.json`, else `osm_city.json` (phase13).
- **QA verbs/expects:** `ground_pitched_tris`, `ground_extra_tris`,
  `ground_styles`, `ground_facade_bytes` (parser + eval in `qa.blood`).
  `qa_ground.script` 28/28; new `tests/fixtures/phase13/qa_city.script` 23/23.
- **Bench hook:** `SKY_GROUND_BENCH=1` now sets `app.sky_legacy = true` before
  the first frame so the first-frame `pump_ground` and the 30 direct legacy
  `ground_pump` steady frames share one GPU context (the HDR path's shared
  context owns the ground handles; mixing them crashed the old bench). First
  frame now prints `osm_build_ms`, `pitched`, `extras`, `styles`,
  `facade_bytes`.
- **QA/captures/tests:** all QA scripts re-run (phase4 50, phase5 16, phase6
  18+18, phase7 60, phase8 54, phase9 34, phase10 28, phase11 20, phase12 30,
  phase13 23), matrix 6/6 byte-identical, `blood test .` 188/188, selftest
  94/94 ×2. Changed captures: phase3/10/11 OSM family (`d689dba3…`,
  `54bda31a…`, `7b40e313…`, `c769101d…`, `dbbb6fd0…`), gpu3d v0.10.0 drift
  `hdr_eclipse.png` (`05201ae0…`) and `art_orion.png` (`8a8c239b…`); phase-13
  `city_{day,dusk,night,closeup}.png`. Details in `tests/fixtures/phase10/`,
  `phase11/`, `phase13/NOTES.md` and root README.

## Wave 8 Phase 3a.2 — lighting/atmosphere calibration (env + captures)

- **New env hook:** `SKY_SPILL=off` sets `GroundGpu.spills_off` (skips the
  dusk/night storefront light-spill pools for A/B probes; default on, gated
  by `light.lit` so day frames never draw them).
- All HDR captures regenerated: shared day sun/fill rebalance + aerial
  horizon gradients change every day capture; night/dusk also carry the night
  ground floor, spill pools, attenuated/twilight-faded constellation lines,
  widened Milky Way (4 sprites/point incl. grain + dust lanes) and upper
  window gain 2.90. Matrix `report.json` unchanged (`fa9081d8…`);
  `qa_hdr.script` sky_points dusk 10,222→13,328, night 8,697→11,303.
- Full probe numbers, deviation (KI-3a2-1: literal web rig read overcast; day
  balance implements the realism bar), bench before/after and capture tables:
  `packages/sky.gpu/README.md` §Wave 8 Phase 3a.2 and
  `tests/fixtures/phase13/NOTES.md`, `phase11/NOTES.md`, `phase10/NOTES.md`.

## Wave 9 Phase 2b — terrain, draped roads, material v2

`prepare_app` now also sets `app.ground_gpu.terrain_tiles_dir` to
`<assets>/terrain_tiles` (or `SKY_TERRAIN_TILES`; `off` = runtime bake) and
reads `SKY_ENV`/`SKY_A2C`/`SKY_TRANSLUCENCY` probe switches. `OsmLoad.Ready`
carries `road_paths: Vec<sky.gpu.OsmRoadPath>` (from `sky.data.load_osm`
outcome) passed to `ground_pump`/`sky_hdr_pump` → `ground_prepare` →
`ground_osm`/draped road mesh. QA verbs added: `ground_terrain_tris`,
`ground_terrain_chunks`, `ground_terrain_png`, `ground_terrain_bytes`.
`qa_city.script` 36/36, `qa_ground.script` 41/41, `qa_hdr.script` 20/20,
new `tests/fixtures/phase15/qa_terrain.script` 30/30. Every ground-showing
capture was regenerated; hashes/sizes live in each phase `NOTES.md` (and
`tests/fixtures/phase15/NOTES.md` for the four new terrain captures + QA).
HDR bench day 4.1 ms wall / 1.4 GPU, dusk 13.8 / 5.6, night 11.5 / 4.2;
first frame 367/338/347 ms incl. ~250–325 ms terrain build.


## Wave 9 Phase 3b — facade v0.4.1 adoption (variants, material v2, 96 baked tiles, signs, Moon gate)

- `prepare_app` sets `app.ground_gpu.facade_tiles_dir = <assets>/facade_tiles`
  (`SKY_FACADE_TILES=off` forces runtime generation) and reads `SKY_NORMAL=off`
  into `app.ground_gpu.normal_on` (new probe switch).
- `data/assets/facade_tiles/` re-baked by `tools/facade_bake` for facade
  v0.4.1: 96 PNGs (12 uploaded (style, variant) sets × 8 components incl.
  linear `wall_normal`) + manifest.tsv + NOTES.md, 16,687,836 B PNG / 91,226,112
  B raw RGBA8 (87.0 MiB). Old 42-file `<style>_<comp>.png` names are gone.
- Per-building variant selection (`sky.gpu.facade_building_variant`) with a
  2-variant-per-style upload cap: phase3 9 sets (72 PNGs, 68,419,584 B),
  phase13 test city 12 sets (96 PNGs, 91,226,112 B), stand-ins 4 sets. New QA
  verb `ground_facade_sets` (`qa.blood`); `ground_tiles_png` now counts real
  PNG decodes (72 / 96).
- Material v2 per facade group (`sky.gpu.facade_group_material`): masonry
  upper walls get the linear wall-normal map (mip/Aniso8, strength 1.0) +
  StyleMaterial masonry params; glass-style upper walls `glass_*` (env
  reflection via per-frame `set_env`); storefront strips `storefront_*`;
  roofs `roof_roughness`; gables masonry scalars; extras 0.75/0.05/0.03.
- HDR facade gains: `HDR_FACADE_UPPER_MULT` 2.90 → 2.40 (effective 7.2);
  stand-in buildings now use the same per-group multipliers; phase3 dusk/night
  have 77/70 px at R 250 (0.007 %), phase13 city captures 0 px ≥ 250.
- Signage: glyph-shaped storefront lightboxes + unique tenants visible at
  dusk/night; lettered hanging blade signs in extras. New capture
  `tests/fixtures/phase13/city_signs.png` (dusk, yaw -30.6, pitch 1.5, FOV 30,
  1,321,277 B, sha256 `df8fffae…`) — readable BAKERY / GARAGE / FLORIST shop
  signs + lit lightboxes. All OSM-showing captures regenerated; QA counts:
  `qa_ground.script` 42/42 (`ground_facade_sets 9`), `qa_city.script` 37/37
  (+`ground_facade_sets 12`), `qa_terrain.script` 32/32 (+`ground_facade_sets
  9`, `ground_facade_bytes 68419584`), `qa_hdr.script` 20/20 (`ground_tris
  177159`). Phase3 counters: `ground_extra_tris 42379`, `ground_tris 239830`;
  phase13: `ground_extra_tris 97316`, `ground_tris 299745`.
- Sky-speck fix: `sky.gpu.moon_render_visible` skips sub-resolution daytime Moon
  discs (< `MOON_DAY_MIN_RADIUS_PX = 6.0` px radius, no eclipse) — removes the
  7×7 charcoal Moon dot in `phase15/terrain_horizon.png`; zoomed/eclipse/
  dusk/night Moons still draw.
- Tests: new `tests/phase3b_facade_tests.blood` (5 tests); updated ground/
  phase3a1/phase3a2/terrain/ph7 tests + QA scripts. Bench/memory:
  `packages/sky.gpu/README.md` §Wave 9 Phase 3b.

## Wave 9 Phase 4b — flora v0.5.1 adoption + 3b residual fixes (2026-12-27)

`plasma/flora` bumped v0.4.0 → **v0.5.1** (`e2a4e74`); `data/assets/flora_tiles`
re-baked to 22 PNGs (9 atlases + rock + 6 bark albedo + 6 bark normal, 45.3 MiB
decoded). `main.blood` gains env switches `SKY_FLORA=legacy4` (frozen v0.4
per-tree merged trees for A/B), `SKY_FOLIAGE_SHADOW=off`, `SKY_GROUND_COVER=off`
and the `SKY_A2C=on` probe (default cutoff); the bench line prints
`tree_draws`, `tree_batches`, `grass_tufts`, `rocks`, `cover_tris`, `cover_ms`,
`pavement_tris`. `qa.blood` adds `ground_tree_draws`, `ground_tree_batches`,
`ground_grass_tufts`, `ground_rocks`, `ground_cover_tris`,
`ground_pavement_tris`. QA scripts: phase10 **48/48**, phase13 **43/43**,
phase15 **32/32**, phase11 **20/20**; selftest unchanged; matrix 6/6; tests
219/219. All render captures regenerated (phase2–15); bench: ground steady day
2.5 ms wall / 1.7 GPU, HDR steady day 6.2 / 2.3 ms (160 fps), first frame
567.7 ms (was 367). See `packages/sky.gpu/README.md` §Wave 9 Phase 4b and the
phase13/14 NOTES for the A/B rationale and residual limits.

## Wave 9 Phase 4c/5 — polish + closeout (2026-12-27)

- **Phase 4c:** storefront pane/room mask + facade night emissive balance
  (`HDR_FACADE_FRONT_MULT 0.40`, `HDR_FACADE_UPPER_MULT` 2.00 → later 1.80,
  glass upper ×0.42), shadow floor (`HEMI_CLEAR_SCALE 0.58`,
  `AMBIENT_CLEAR_SCALE 0.50`), 512² 3-band road texture, capture reframes
  (`city_day` yaw −8° / pitch 12° / FOV 68° / eye 2.5 m at 10:30 CDT;
  `city_signs` yaw −30.6° / pitch 0° / FOV 36° / eye 3.0 m; `trees_day` yaw
  8° / pitch 10° / FOV 90°). `tests/phase4c_tests.blood` (1 test); 220/220.
- **Phase 5 closeout:** `sky_gpu.star_visibility` (star/line altitude gate
  0°..−11°, 0.309 at dusk −4°) + `ground_gpu.window_lights_clamp`
  (`WINDOW_LIGHTS_MAX 185`, `wall_lights` only) + `HDR_FACADE_UPPER_MULT`
  1.80. Dusk captures read as civil twilight (a few faint stars); hot upper
  window max R ≤ 242 with no near-white core; night captures unchanged.
  `tests/phase5_tests.blood` (2 tests: star-field probe + upper-window
  clamp) → **222/222** (`--release`, `BLOOD_NO_VERDICT_CACHE=1`, fresh copy),
  selftest 94/94 ×2, QA 50/16/18/18/60/54/34/48/20/30/43/32, matrix 6/6
  byte-identical. Capture env hooks used by the Wave 9 reframes:
  `SKY_CAPTURE_YAW`, `SKY_CAPTURE_PITCH` (honoured alone since Wave 8 3b),
  `SKY_CAPTURE_FOV` (bypasses model clamp), `SKY_CAPTURE_EYE_Y` (camera eye
  height in metres); all other Wave 9 A/B switches are listed in the root
  `README.md` env table. Bench 1280×880 release OSM+horizon: HDR steady day
  5.4–5.7 ms wall / 2.1 GPU, dusk 13.7–14.0 / 7.0–7.1, night 11.2–11.4 /
  5.1; first frame 559–603 / 546–564 / 557–587 ms; ground bench first 544 ms,
  steady day 2.2/1.3, night 1.9/1.2. Full Wave 9 summary (pins, features,
  memory table, residual known limits) is in the root `README.md` and
  `packages/sky.gpu/README.md`.

## Wave 10 Phase 5 env switches (2026-12-27)

- `SKY_TERRAIN_DEM=fixture|live|off` (default `fixture`): real Chicago z14
  terrarium DEM (`tests/fixtures/dem/chicago`) → heightfield; `live` = cache/
  network (`sky.data.load_dem_grid`); `off` = procedural fallback with visible
  `status_terrain = procedural terrain (no DEM)`.
- `SKY_SITE=chicago|golden` (default chicago): Golden CO (39.7555, −105.2211,
  America/Denver) uses `tests/fixtures/dem/golden` (16 tiles, ~546 m relief)
  for Phase 6 hilly captures.
- `SKY_CLOUDS=off|on`, `SKY_CLOUD_T` (30), `SKY_CLOUD_COVER` (0.38),
  `SKY_CLOUD_DENSITY` (1.0): analytic dome cloud canopy (`Layers.clouds`,
  **default OFF** since Wave 10 Phase 6.1 — opt-in `SKY_CLOUDS=on` or the
  drawer `CLOUDS` toggle; stylised layer, `sky_clouds.png` showcase).
  `SKY_GROUND_COVER=grass` opt-in grass clumps (default OFF); streetscape
  removed (no `SKY_STREETSCAPE`).
- `SKY_ENV=faces|analytic|off` (default `faces`): captured 2D env face-set
  (`gpu3d.capture_env_faces`, 5° sun-altitude buckets) vs analytic `EnvSky`.
- `SKY_CONTACT=on`: opt-in `Ao.full_res` contact shadows (day only; default
  off = cut per plan cut order).
- QA probes: `ground_orms` (`facade_sets + terrain_chunks`), `ground_env_mode`,
  `ground_clouds`, `status_terrain`.
