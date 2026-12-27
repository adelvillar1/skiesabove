# Skies Above — Blood app (Wave 10 Phase 6 complete: gpu3d v0.13.1, facade v0.5.0, terrain v0.3.0, flora v0.6.0, streetscape v0.1.0)

## Wave 10 Phase 6 — flora v0.6.0 + streetscape v0.1.0 + Golden hills (2026-12-27)

**Pins:** `plasma/flora` **v0.6.0** (`4062d00`), new `plasma/streetscape`
**v0.1.0** (`88267f1`), terrain v0.3.0, gpu3d v0.13.1, facade v0.5.0
(`Dep { name: "streetscape" }` in `sky.gpu`). Full probe/bench/hash record:
`tests/fixtures/phase16/NOTES.md`.

- **Assets:** `data/assets/flora_tiles` rebaked (flora v0.6.0): **23 PNGs**
  (9 leaf/ground atlases + 512² 2×2 grass-blade atlas + rock + 6 bark albedo
  + 6 bark normal), **48,496,640 B decoded** (was 47,448,064), manifest/NOTES
  updated; `data/assets/streetscape_tiles/atlas_streetscape.png` 1,143,833 B
  (+ NOTES; 1024² 4×4 atlas, sRGB mip Aniso8).
- **Trees v0.6.0 + wind + backlight:** `build_tree` v6 (near branch
  scaffolds, raised crown base); instancing kept — phase13 103 trees
  (12/72/19 + 24 shrubs) in 68 draws / 20 batches / 300,888 tris, 20 flora
  PNGs (42,205,184 B); `flora_material.backlight_floor` 0.35 leafy / 0.30
  conifer·pine; bark normals; `MeshOpts.wind = flora.flora_wind(species)` via
  `GpuContext.set_time(t)` once per frame; live ticks advance
  `app.wind_live_s`; captures/bench fixed **`SKY_WIND_T`** (default 0);
  **`SKY_WIND=off`**. Determinism: same t identical, t=1.5 differs.
- **Grass clumps default ON** (`SKY_GROUND_COVER=grass|tufts|off`):
  `flora.ground_cover_batch_clump` ≤ 400 (cut reserve 150 unused) — phase13
  **221 clumps / 5,476 tris** (phase3 224 / 5,552), clumped patches with
  gaps, obstacle/slope gated, terrain `height_at`, olive tint clamped
  0.40–0.55, `grass_clump_wind`, receive shadows on + cast on; rocks 12/11,
  cover tris 6,796 / 6,762.
- **Kerb + sidewalk ribbons + crossings:** both sides of every OSM road via
  `terrain.offset_polyline` + `kerb_ribbon_mesh` (0.20 m × 0.12 m) +
  `sidewalk_ribbon_mesh` (1.80 m, lift 0.12, crown 0.02) draped on
  `height_at`; **painted kerb/sidewalk band removed from the road texture**
  (asphalt shoulder + darker gutter + lane lines only). Phase13 kerb 7,860 /
  sidewalk 5,240 tris (phase3 10,344 / 6,896); flush test: kerb top = lift +
  0.12, sidewalk = lift + crown (0.02 m tol). Zebra crossings via
  `streetscape.zebra_crossing_mesh` at up to 2 OSM road approaches (2 in both
  fixtures). Setback probe ≥ 3.4 m behind sidewalk edge: **Golden fixture 0
  violations** (worst +0.6 m); legacy phase3 1 violation, phase13 10
  violations (fixture buildings predate ribbons — recorded limit).
- **Streetscape scatter + night glow/spill:** `streetscape.scatter_street`
  (lamps 35 m alternating sides tall/short; 1 bollard + signpost per crossing
  corner; seeded benches/bins/hydrants/hedges/fences with halved
  probabilities; parked cars in 11 m bays 2.4–2.6 m offset, 55 % gaps / 40 %
  fill): phase13 **186 props (38 lamps, 32 cars, 2 crossings, 10 kinds) /
  41,368 tris / 44 draws**; phase3 263 props (50 lamps, 53 cars) / 60,874
  tris / 44 draws. Atlas material roughness 0.70 / spec 0.05 / env 0.04;
  `SKY_STREETSCAPE=off` removes street props/draws/glow while kerbs +
  sidewalks stay. Night/dusk: lamp lens emissive (`STREET_LENS_GAIN` 0.88),
  tail lights (`STREET_TAIL_GAIN` 0.68), additive lamp core+halo sprites
  (`STREET_GLOW_GAIN` 0.72, `lamp_glow_list`), Screen spill quads (0.55 ×
  lit, 14 m `spill_quad`). Clip probe: dusk/night max R ≤ 249 (was 255);
  only 2 blue-white window glints at B = 250 per frame (0 px ≥ 251), day 0,
  closeup 1 — street layer contributes no clipped pixels.
- **Golden CO real-DEM site (`SKY_SITE=golden`):** `tests/fixtures/phase16/
  golden_osm.json` (6,020 B, 8 buildings + 2 roads, synthetic layout on the
  real Golden CO z14 DEM `tests/fixtures/dem/golden`; `gen_golden.py`
  deterministic stdlib). `sky.data.seed_osm_fixture` falls back to
  `golden_osm.json`; app heightfield vs fixture grid **< 0.01 m**; capture
  `phase16/terrain_dem_hills.png` (yaw 100°, pitch −4°, FOV 80°, eye 80 m,
  day 09:00 CDT) frames the > 500 m DEM relief with the town on `pad_fit`
  plinths.
- **Cloud + glass tuning:** `DOME_MSL` clouds coverage default 0.45 → 0.38,
  5-octave axis-aligned FBM + billow, stronger sun-offset shading, core
  darkening + lit rim, wider plane flattening; dusk/night on/off byte-
  identical, day differs. **Vision still 2/5 (stylised patches → REVIEW)**;
  kept default ON (not switched default-off), recorded limit. Glass:
  `FACADE_ENV_BOOST_GLASS = 4.0` → glass upper `env_reflect` 3.40 (was 2.38);
  env A/B city_day faces vs analytic mean diff 0.028/255, 3 px > 8, clip 0.
- **Reframes + new fixtures:** `city_day` yaw −28° / pitch 7° / FOV 58° /
  eye 2.2 m (tree out of frame, kerb/sidewalk/furniture/street visible);
  `city_signs` yaw −27° / pitch 1.5° / FOV 40° / eye 1.7 m; `trees_day` yaw
  −140° / pitch 6° / FOV 62° / eye 1.6 m (hero fully framed, no shop
  overlap). New `tests/fixtures/phase16/`: `streetscape_day.png`,
  `streetscape_dusk.png`, `city_walk.png`, `trees_closeup.png`,
  `sky_clouds.png`, `terrain_dem_hills.png`, `qa_streetscape.script` +
  `NOTES.md`; all affected captures regenerated; **matrix re-pinned once**
  (6/6 byte-identical, `report.json` `fa9081d8…`).
- **QA / tests / bench:** `qa_streetscape.script` **50/50**, `qa_city` 58/58,
  `qa_ground` 48/48, `qa_hdr` 20/20, `qa_terrain` 32/32; tests **231/231**
  (`p10p6_tests.blood` 5 new tests); selftest 94/94 ×2; matrix 6/6. HDR
  bench 1280×880 release phase3 + `osm,horizon`, 2 final runs (load avg
  3.2–4.2, GUI app running): first frame day 623.3–728.5 / dusk 595.4–610.7
  / night 567.2–569.6 ms; steady **day 9.0–11.4 ms wall / 4.8–6.0 GPU**,
  **dusk 8.1–8.8 / 5.5–7.5**, **night 8.5–8.9 / 6.9–7.1** (tris 547,854
  day / 547,896 dusk·night). Dusk/night targets (≤15/≤13) and 16 ms gate
  pass; **day wall 9.0–11.4 exceeds the 8.0 target on the loaded host** (GPU
  4.8–6.0, recorded honestly; paired `SKY_STREETSCAPE=off` 9.1 vs on 8.9 —
  street cost is within noise). Ground bench: first 585.0 ms (build 475.6,
  osm 126.9, flora 111.7, cover 10.7), steady day 4.8/4.0, night 2.9/2.1.
- **Changed hashes (prefix):** `phase13/city_day 8890d113` (1,809,660 B),
  `city_dusk 14daa68d`, `city_night 5e69e1a8`, `city_closeup 68cc148e`,
  `city_signs d80ec274`; `phase14/trees_day 83c07bbd`, `trees_dusk 4efed0a6`;
  `phase15/terrain_day 2ac76393`, `terrain_dusk 10356b4c`, `terrain_horizon
  338fb834`, `terrain_map 0c8f99a3`; `phase11/hdr_day 0c28c833`, `hdr_dusk
  f72aa0b7`, `hdr_night e01e4eb9`, `hdr_day_osm 3e97e70f`, `hdr_night_osm
  b8c3add5`; `phase10/enhanced_day_osm 3e97e70f`, `enhanced_dusk_osm
  43f146e1`, `enhanced_night_osm b8c3add5`, `enhanced_shadows_osm 95a0c866`;
  `phase16/streetscape_day 30836d69`, `streetscape_dusk ca83130a`,
  `city_walk cc987f06`, `trees_closeup 1ef70a40`, `sky_clouds f5bfeb96`,
  `terrain_dem_hills 799e54c6`. QA-bundled captures regenerated by their QA
  scripts on the new sky/ground: `phase4/qa/qa_script_capture`,
  `phase5/picker_open`, `phase6/located`, `phase7` 6 galaxy/milky frames,
  `phase8` 5 solar frames, `phase9` 5 ART frames, `phase12` 3 animation
  frames (hashes/sizes in their NOTES.md). Full sha256/size tables in each
  NOTES.md.
- **Remaining limits:** clouds vision 2/5 REVIEW; day wall above 8 ms target
  on loaded host; legacy phase3/phase13 fixtures violate the 3.4 m setback
  (1/10 buildings — rects predate ribbons; Golden obeys); 2 blue-white window
  glint pixels at B = 250 (0 ≥ 251); grass clumps read as low-poly clumped
  cards (no uniform carpet); street-level framings look across a vacant
  corner from the origin observer; first frame 567–729 ms; `SKY_BENCH` CPU
  bench and phase7–12 fixtures untouched.

## Wave 9 Phase 5 — closeout: dusk star gate + hot-window clamp (2026-12-27)

Two final app-side knobs from orchestrator vision of Phase 4c (Plasma pins
unchanged: gpu3d v0.12.0, terrain v0.2.0, facade v0.4.1, flora v0.5.1):

- **Dusk star / constellation-line altitude gate** (`sky.gpu.star_visibility`,
  `STAR_VIS_ALT_START_DEG 0.0`, `STAR_VIS_ALT_FULL_DEG −11.0`): cubic
  smoothstep 1.0 at Sun alt ≥ 0° → 0.309 at −4° → 1.0 at ≤ −11°, multiplied
  into `push_star_points_twilight` and `line_hdr_dim` (lines: 0.39 × twilight
  fade × gate = 0.086 at −4°). Daylight (alt ≥ 0) and astronomical night
  (alt ≤ −11°, incl. all night captures at −71.4°) are bit-identical; the
  Wave 8 Phase 3c Milky Way gate (−2°..−8°) is unchanged. Dusk now reads as
  civil twilight: `hdr_dusk`/`city_dusk` sky bright-star pixels (luma > 80,
  rows 10..420) drop 138 → 20 (luma > 140: 21 → 2); hdr_dusk right-sky line
  energy 48 px / 641 (was 75 / 1,001); `hdr_night` unchanged (251 px > 80,
  glint pixel (248,248,247)).
- **Hot upper-window clamp** (`HDR_FACADE_UPPER_MULT` 2.00 → 1.80, effective
  gain 5.4, plus `window_lights_clamp` — `WINDOW_LIGHTS_MAX 185`,
  hue-preserving proportional texel clamp applied to `wall_lights` at upload
  in both the baked-PNG and runtime paths): hot upper window max R
  `city_signs` 242 (was 245), `city_dusk` 240 (was 245), `city_night` 240;
  near-white px (min channel ≥ 230) in the hot-window boxes 0 (was 985 px
  all > 200 in city_signs); `city_signs` warm-bright rows 300..700 8,002
  (> 7,500); upper halo ring 7,667 px (was 30,717); warm cores dusk 3,726 /
  night 3,446; 0 px ≥ 250 in all captures (night global max R 248 is the
  single-pixel star glint). Sign lightboxes and the Phase 4c storefront pane
  mask live in `storefront_lights` and are untouched (raw sign band max R
  236, brick_v1 `wall_lights` baked PNG untouched at 237).
- **Tests/QA/bench:** new `tests/phase5_tests.blood` (2 tests: star-field
  probe + upper-window clamp) → tests **222/222** (`--release`,
  `BLOOD_NO_VERDICT_CACHE=1`, fresh copy); selftest 94/94 ×2; QA 50/50 ·
  16/16 · 18/18 · 18/18 · 60/60 · 54/54 · 34/34 · 48/48 · 20/20 · 30/30 ·
  43/43 · 32/32; matrix 6/6 byte-identical (`report.json` `fa9081d8…`).
  HDR bench 1280×880 release OSM+horizon: first frame day 559.4–603.2 ms /
  dusk 546.2–564.4 / night 556.9–586.5; steady day **5.4–5.7 ms wall /
  2.1 GPU**, dusk **13.7–14.0 / 7.0–7.1**, night **11.2–11.4 / 5.1**
  (16 ms hard gate; dusk/night stay under the documented ≤14 ms target).
  Ground bench: first 544.0 ms (build 504.5), steady day 2.2/1.3 ms
  (frame 2.8 ms, 361 fps), night 1.9/1.2 (frame 2.4 ms, 409 fps).
- **Changed captures (12 PNGs + NOTES hash/size tables, reproduced
  byte-identically in a fresh copy):** `phase10/enhanced_dusk_osm`
  `816b58fb`, `phase10/enhanced_night_osm` = `phase11/hdr_night_osm`
  `af429807`, `phase11/hdr_dusk` `0bf3b5f3`, `phase13/city_dusk` `a0427a2f`,
  `phase13/city_night` `4c490dd1`, `phase13/city_signs` `d165a2de`,
  `phase14/trees_dusk` `3cd85e80`, `phase15/terrain_dusk` `591c6221`,
  `phase15/qa_terrain_dusk` `8ecae0e4`, `phase4/matrix/dusk_1280x880`
  `0c5ed22b`, `phase4/matrix/dusk_1024x768` `5278ca4d`; day/night-other
  captures (incl. `city_day`, `city_closeup`, `hdr_night`, `hdr_day`,
  `trees_day`, `terrain_day`, HUD/solar/art/view captures)
  byte-identical.
- **Remaining limits:** the star gate is a global altitude ramp layered on
  top of the per-direction twilight extinction (no per-star magnitude
  visibility beyond `day_fade`); the window clamp is a texel cap, not a
  per-room exposure curve — large close-up panes still composite near
  R 240–242; night single-pixel star glints remain R 248.

## Wave 9 summary (complete — 2026-12-27)

**Pins:** `gpu3d` **v0.12.0** (`cda0e40`), new `terrain` **v0.2.0**
(`c57e5e0`), `facade` **v0.4.1** (`1d7882b`), `flora` **v0.5.1**
(`e2a4e74`), `showcase` v0.1.0, `viewcard` v0.1.1 (26 Plasma libraries;
all submodules under `plasma/`).

**Shipped per phase:**
- **1a/1b — renderer (`gpu3d` v0.11.0 → v0.12.0):** opt-in mipmaps +
  Aniso4/8, alpha-to-coverage, material v2 (normal maps with derivative TBN,
  scalar roughness + GGX specular, analytic sky-gradient env with Fresnel,
  foliage translucency), `InstanceBatch` instanced draws (mesh + shadow/AO
  depth).
- **2a/2b/2b.1 — terrain (`terrain` v0.1.0 → v0.2.0 + app integration):**
  seeded 1024² heightfield with five polar LOD rings (app ladder 93,088 tris
  / 27,262,976 B baked tiles in `data/assets/terrain_tiles/`), splat-baked
  albedo + normal + roughness maps, draped roads (3-band kerb/sidewalk/
  carriageway texture), terrain-seated trees + buildings, post-light haze,
  4096² sun shadow map over ±280 m, mip/Aniso8 on every asset, per-frame
  `set_env`, material v2 ground pass.
- **3a/3a.1/3a.2/3b — facades (`facade` v0.4.0 → v0.4.1 + adoption):**
  512² linear wall normal maps, `StyleMaterial` per style, pixel-font
  signage (unique per-bay tenants, glyph-shaped lit lightboxes, 3D hanging
  blades), shaped corbels/glazed bays/variant families, per-building
  2-variant pairs capped at 12 uploaded sets (96 baked PNGs in
  `data/assets/facade_tiles/`), per-group material v2, day/dusk lighting
  calibration, Moon sub-resolution day gate.
- **4a/4a.1/4b/4b.1/4c — flora (`flora` v0.5.0 → v0.5.1 + adoption +
  polish):** growth-skeleton trees with single-envelope crowns + visible
  boles + bark normal maps (22 baked PNGs in `data/assets/flora_tiles/`),
  instanced per (species, LOD) — 112 trees / 72 draws / 20 batches phase3,
  103 / 68 / 18 phase13; boulders, shrubs, paver aprons, deterministic
  scatter; storefront pane/room mask, brick-vs-glass night emissive balance,
  reframed city/terrain/tree captures, road tone, shadow floor.
- **5 — closeout:** dusk star/line altitude gate, hot upper-window clamp,
  docs + NOTES + skill, fresh-copy verification.

**Env switches (all honoured in `sky.app.main`):** `SKY_SKY=legacy`,
`SKY_AO=off`, `SKY_BLOOM=off`, `SKY_NORMAL=off` (normal-map A/B),
`SKY_ENV=off` (analytic sky env A/B), `SKY_SHADOWS=off`, `SKY_SPILL=off`,
`SKY_A2C=on|off` (default cutoff for cards — A2C halftones on 4× MSAA),
`SKY_TRANSLUCENCY=off`, `SKY_TERRAIN_TILES=off`, `SKY_FACADE_TILES=off`,
`SKY_FLORA_TILES=off`, `SKY_FLORA=legacy4` (frozen v0.4 trees A/B),
`SKY_FOLIAGE_SHADOW=off`, `SKY_GROUND_COVER=off|tufts` (default: boulders,
shrubs, aprons on; tufts off), `SKY_CAPTURE_PNG/JD/SIZE/YAW/PITCH/FOV/
EYE_Y`, `SKY_HDR_BENCH=1`, `SKY_GROUND_BENCH=1`, `SKY_BENCH=1`,
`SKY_VIEW_BENCH=1`, `SKY_ART_BENCH=1`.

**Memory (decoded):** facade `data/assets/facade_tiles/` 96 PNGs / 16.7 MB
on disk → **91,226,112 B (87.0 MiB)** raw RGBA per 12-set phase13 (9 sets /
68,419,584 B phase3; 4 sets stand-ins) + ~33 % mip chain (~121.6 MB GPU);
flora `data/assets/flora_tiles/` 22 PNGs / 14.5 MB disk → **47,448,064 B
(45.3 MiB)**; terrain tiles 10 PNGs → **27,262,976 B (26.0 MiB)** (22.5 MiB
upload on the 5-ring terrain builder). Decoded ground assets ≈ **158 MiB**
before mips; runtime **0** texture-generation ms (baked tiles decoded via
`imaging`).

**Bench (Apple M4, release, 1280×880, phase3 OSM+horizon):** HDR steady
day **5.4–5.7 ms wall / 2.1 GPU**, dusk **13.7–14.0 / 7.0–7.1**, night
**11.2–11.4 / 5.1**; first frame day **559–603 ms** / dusk **546–564** /
night **557–587**; ground pass first 544 ms, steady day 2.2/1.3, night
1.9/1.2 (frame 2.8/2.4 ms). All under the 16 ms hard gate (dusk/night under
the documented ≤14 ms target; day ≤ ~6 ms).

**Tests / QA:** tests **222/222** (`--release`, `BLOOD_NO_VERDICT_CACHE=1`,
fresh copy), selftest **94/94** ×2; QA phase4 50 · phase5 16 · phase6
18 + 18 · phase7 60 · phase8 54 · phase9 34 · phase10 48 · phase11 20 ·
phase12 30 · phase13 43 · phase15 32; matrix 6/6 byte-identical; 84
committed PNG fixtures.

## Wave 8 Phase 3a.1 (2026-12-26)

Fixes the Phase 3a orchestrator-vision defects; facade lib bumped to **v0.3.1**
(tag `v0.3.1`, commit `87a5bea`; Plasma `CATALOG.md` updated; app submodule
pin bumped). App repo changes: cast shadows visible on the ground (16:00 side
light for OSM day captures + `SKY_SHADOWS=off` A/B + shadow-band probe),
dusk/night ground twilight floor (no black void; day bytes unchanged),
constellation lines pre-compensated to the web's tone-mapped alpha look
(night line energy −58%), per-group facade HDR emissive gains (no clipping,
visible bloom; 0 → 178,709 / 163,462 facade bloom px), textured gable ends
and concrete plinth via facade v0.3.1, and 42 baked facade tile PNGs
(`data/assets/facade_tiles/`, manifest shas pinned) decoded at startup:
first frame 541.9 → 105–110 ms (ground bench), steady unchanged. Tests
194/194 incl. new `tests/phase3a1_tests.blood`; QA `qa_city` 25/25,
`qa_ground` 30/30; matrix 6/6. New capture hashes are in the phase NOTES
tables and the `plasma/sky.gpu` / `plasma/sky.app` READMEs.

Native macOS `pkg/ui` app: the sky above an observer at an instant, rendered
through the whole-scene gpu3d v0.12.0 HDR pipeline (dome `CustomShader`,
additive HDR stars/Milky Way/planets/Sun, lit Moon sphere, constellation
ribbons, shared `Rgba16f` 4× MSAA ground pass → UnrealBloom + ACES →
`Srgba8`), with `plasma/terrain` v0.2.0 five-ring polar heightfield chunks
(baked albedo/normal/roughness tiles, draped OSM roads + kerbs/sidewalks,
terrain-seated flora/buildings, post-light haze), `plasma/facade` v0.4.1
procedural OSM buildings (per-building variant pairs, material v2 with
linear 512² wall normal maps + glass env, glyph-shaped lit sign lightboxes,
masonry material v2), `plasma/flora` v0.5.1 instanced growth-model trees
(9 leaf atlases + 6 bark albedo/normal sets, instanced per species/LOD,
boulders/shrubs/paver aprons), the real horizon, and live `gpu3d` modal view
cards for the Galaxy Atlas and Milky Way. Consumes the pinned Plasma
libraries as git submodules under `plasma/` (`pkg/ui` v0.0.19 is locked in
`package.lock`). `SKY_SKY=legacy` restores the Wave 6b micro3d-sky + RGBA8
ground path for A/B.

## Layout

- `packages/sky.model` — pure state, observer presets, time controls, saved places schema
- `packages/sky.scene` — pure micro3d scene builders (stars, Milky Way band, lines, bodies, ground, horizon, OSM)
- `packages/sky.data` — OSM/terrain/geocode clients, local clock (`tz`) lookups, cache, settings store, assets
- `packages/sky.hud` — pkg/ui views: dock, gauges, sky-state panel, toggles, map picker, local civil-clock formatting, top-right `GALAXIES`/`MILKY WAY`/`SOLAR SYSTEM` view entries
- `packages/sky.gpu` — `gpu3d` scene builders and the main-scene foreground: JSON model parsing, deterministic Galaxy Atlas/Milky Way/Solar System sampling, CPU diffuse + Solar procedural bakes, camera/pose/projection/scale math, upload/draw/free, Wave 5c on-sky ART overlay, the Wave 6b ground pass (ground texture + literal web physical lighting rig — all light colours /π-scaled on CPU, horizon-driven hemisphere, linear ground/road material colours, raw-linear ground texture upload (`srgb = false`, web NoColorSpace parity); ridge/trees/blocks/horizon geometry; Wave 8 Phase 3a.1 facade v0.3.1 procedural OSM buildings: style policy, 17-slot extras (concrete `SLOT_PLINTH`), baked default tiles in `data/assets/facade_tiles/` + textured gable ends, per-style 1024²/512²/256×128/256²/512×256 tile uploads, groups + `draw_facade_groups`; `ground_gpu.blood` runtime + directional sun shadows via a 4096² depth pass over ±280 m, PCF Normal, bias/normal/slope bias) and **Wave 7 Phase 3 whole-scene HDR** (`sky_gpu.blood` DOME_FRAG MSL `CustomShader`, additive HDR star/Milky Way/planet/comet/Sun point clouds with web sizes/brightness, Moon 40×28 lit textured sphere at true angular size, constellation line ribbons, ACES calibration helpers; `sky_hdr.blood` `SkyGpu` runtime owning the `Rgba16f` 4× MSAA `depth_readable` target, shared ground draws, `PostChain` bloom+ACES → `Srgba8` on slot 3) on gpu3d v0.10.0
- `packages/sky.views` — Wave 5a/5b modal view-card host: `ViewState`, 1098×828 GPU target presented through external texture slot 1, orbit/zoom/presets/tabs/labels/chrome, info panels
- `packages/sky.app` — entry, runner loop, input, render pipeline, IP locate glue, view pump/QA hooks
- `tests` — golden captures, fixtures, state/selftest tests
- `data/gpu/` — Wave 5 GPU data assets (`scripts/gen_gpu_assets.py`): `textures/` (17 Solar System Scope maps + `manifest.json`, 18 files / 8,747,786 bytes, verbatim), `galaxies.json` (10 Galaxy Atlas records from `galaxies-data.js`), `milkyway_model.json` (COUNTS/P/ARMS/rotation/LOOK/VIEWS/labels/HUD rows + line ranges), `solar_system_model.json` (8 planets + Pluto + Sun + 6 moons, belts, constants, prebake inventory), `NOTES.md` (provenance sha256 tables, engine/sampling/prebake inventories, Wave 5a/5b/5c port notes)
- `data/art/` — `cards/` (Phase 6b 89 `card.webp`), `art.json` (W5c: 89 `CONSTELLATION_ART` records from `src/constellation-art.ts` + 89 sky-plate entries), `sky/` (89 `<slug>.sky.webp` plates, 9,537,064 bytes), `NOTES.md` (sha256 tables + layer convention notes)
- `scripts/gen_assets.py` — regenerates `data/assets/*` from `~/Projects/skiesabove`
- `scripts/gen_gpu_assets.py` — regenerates `data/gpu/*` (textures + galaxies/milkyway/solar-system model JSON + NOTES) from `~/Projects/skiesabove` offline (safe literal parser, deterministic)
- `scripts/gen_art_assets.py` — copies the 89 constellation `card.webp` illustrations into `data/art/cards/`, the 89 on-sky `sky.webp` plates into `data/art/sky/`, and emits `data/art/art.json` + `data/art/NOTES.md` (provenance + sha256 tables, 8,898,912 card bytes + 9,537,064 sky bytes)
- `scripts/gen_phase1_fixtures.mjs` — regenerates `tests/fixtures/phase1_parity.json` from `~/Projects/skiesabove`
- `scripts/gen_phase3_fixtures.py` — regenerates `tests/fixtures/phase3/*` (synthetic Overpass body + terrarium tiles, offline, deterministic)
- `tests/fixtures/phase13/gen_city.py` — generates `tests/fixtures/phase13/osm_city.json` (deterministic 25-building / 4-road synthetic facade test city, offline; see `tests/fixtures/phase13/NOTES.md`)
- `scripts/gen_phase5_fixtures.py` — regenerates `tests/fixtures/phase5/tiles/*` (synthetic 256×256 OSM-pattern tile PNGs for the map picker, offline, deterministic)
- `scripts/gen_time_fixtures.mjs` — regenerates `tests/fixtures/phase6/local_stamp_cases.json` (JS `Intl` local civil-clock parity: 168 zone cases + 50 LMT cases)

## Build / test

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood check                 # whole workspace (from repo root)
cd tests && blood test .    # tests run from the tests dir (repo-relative fixtures)
```

## Status

Phase 0 (bootstrap + assets), Phase 1 (pure `sky.model` + `sky.scene` math
parity, fixture `tests/fixtures/phase1_parity.json`) and **Phase 2** with its
**Phase 2.1 fidelity fixes** (`sky.app` `micro3d` + `ui3d` → `pkg/ui` render
pipeline with unlit palette-exact meshes, sharp mesh conversion, web-parity
daylight fades, paint order `dome → stars → lines → bodies → ground → ridge`;
single-window 1280×880 entry; headless `golden.capture_png` captures
`tests/fixtures/phase2/{chicago_day,chicago_night}.png` + `NOTES.md`; measured
`BENCH.md`: CPU build PASS vs 16 ms budget) are
done. **Phase 3** (data layer) is done: `sky.data` OSM client (bbox → combined
Overpass union query → cache-first injected fetch → `osmgeo.parse_overpass` /
`build_geometry`, typed `OsmOutcome` failures), terrarium terrain client
(cache-first `tiles.fetch` → `png`/`dem` decode → `ElevationSet` →
`horizon_profile`/`horizon_mesh`, typed `TerrainOutcome`), saved-places JSON
store + app-support dir helper (`SKY_STORE_DIR` override, atomic
`write_atomic`), thin `geocode` wrapper, moved `Assets` loader, and offline
fixture cache seeding; `sky.app` state holds `OsmLoad`/`HorizonLoad` + web
status strings, loads only on layer toggles (never at boot), renders the
real-horizon curtain and OSM structures unlit in paint order `… → ridge →
horizon → osm`; committed synthetic fixtures + fixture-driven capture
`tests/fixtures/phase3/chicago_osm_horizon.png` and network-denied QA run
(`tests/fixtures/phase3/NOTES.md`).

**Phase 4 is done** (4a HUD + 4b QA):

- `sky.hud` full HUD (title, facing dial + altitude strip on Plasma `gauge`
  canvases, observer panel, time dock, sky-state panel with eclipse search,
  layers drawer, constellation labels, status/credits strip). Phase 4b fixed
  the Observer panel lat/lon rows to magnitude + hemisphere (`41.88° N`,
  `87.63° W`; zero renders `N`/`E`) via `sky.hud.coord_component_text`, shared
  with the title readout; `tests/fixtures/phase4/hud_{day,night}.png` and their
  hashes in `tests/fixtures/phase4/NOTES.md` were regenerated. Phase-2/3
  captures stay byte-identical.
- **Selftest** (`sky.app.run_selftest`, 57 named checks in Phase 4b; 69 after
  Phase 6a) covers presets,
  observer drafts/APPLY/clamps, all layer toggles (state + render tri deltas,
  fixture-backed OSM/horizon, offline failures), time controls/tick math/NOW/
  ±1d/UTC formatting, look drag/keys/wheel/FOV bounds, cardinal snaps, dial +
  strip picks, click-to-face Sun/Moon/planet/label/star + priority table,
  sky-state readout vs `astro`, eclipse flows, label fade/cull/declutter,
  saved-places store, gauge plan caps, determinism and layers-never-change-
  astronomy. Run `SKY_QA=selftest` (see `packages/sky.app/README.md`).
- **Scripted QA driver** (`sky.app.parse_script`/`qa_apply`/`qa_new`):
  line-oriented `msg` / `expect` / `capture` scripting through the real
  `on_msg` path; example `tests/fixtures/phase4/qa/qa_day_night.script`
  (50 assertions + capture). Stateful `msg` verbs require `SKY_STORE_DIR` or
  `SKY_DATA_FIXTURES`.
- **Golden capture matrix**: 6 deterministic HUD-on headless frames (day / dusk
  / night × 1280×880 / 1024×768) under `tests/fixtures/phase4/matrix/` with
  Plasma `golden` thresholds + `report.json` (all PASS, mean_rgb=0 /
  changed_fraction=0, byte-identical re-capture). `SKY_QA_MATRIX=1`
  regenerates/compares all six in one run; `SKY_MATRIX_OUT` selects a fresh
  capture dir. Dusk instant JD `2461213.576388889` (2026-06-22 01:50 UTC, Sun
  −3.996° at Chicago).
- Tests: `tests/p4b_qa_tests.blood` (10 new, **65 total**). Evidence and
  provenance: `tests/fixtures/phase4/NOTES.md` and
  `tests/fixtures/phase4/matrix/NOTES.md`.

**Phase 5 is done** (map picker + search + saved places):

- `sky.hud` picker modal (`picker.blood` state/helpers, `picker_draw.blood`
  drawing, `draw.blood` wiring) opened by the Observer panel's `PICK ON MAP`
  button: 760 px panel over a dimmed scrim with a 468×384 `maptile` map
  (real OSM raster tiles via `maptile.load_viewport_capped` + the shared store
  cache, cache-first, ≤24 tiles), uploaded through Plasma `imaging` and placed
  at absolute rects with the probe-verified `View.image` + zstack/`Box.pad`
  technique; drag pan, wheel zoom at pointer (policy clamp 3..18), click →
  `maptile.screen_to_lonlat` → pending coordinates + gold crosshair, search
  field + top-5 results (Nominatim via `sky.data`/`geocode`, offline-safe
  error copy), saved-places sidebar with `SAVE THIS PLACE` dedupe, and
  `USE THIS LOCATION` / `CANCEL` / Esc. The modal blocks sky look/click/wheel
  interactions while open.
- `sky.data` adds the OSM tile source (`map.blood`, identifying User-Agent),
  cache-only geocode helpers (`search_places_cache_only`, `search_hits_cache_only`,
  `search_hits`) and fixture seeders (`seed_osm_tile_fixtures`,
  `seed_search_fixture`); `sky.app` owns picker tile loads/uploads/release,
  search/reverse, saved-places I/O and QA verbs.
- Selftest **67/67** at Phase 5 (10 picker checks added; **69/69** after
  Phase 6a, **73/73** after Phase 6b); tests **79** at Phase 5 (**82** after
  Phase 6a, **91** after Phase 6b).
  Offline evidence:
  `tests/fixtures/phase5/` — 12 synthetic tiles generated by
  `scripts/gen_phase5_fixtures.py`, `qa_picker.script`, `picker_open.png`
  (1280×880, Phase-6a sha256 `d56b8ac8…`), `NOTES.md` (provenance, hand
  click→lat/lon reference, live-network smoke result). Phase-5 `SKY_HUD_PICKER`
  gates the enabled Phase-5 button look; Phase 6a intentionally changed the
  default visuals and regenerated every earlier capture (hashes in each
  phase's `NOTES.md`). Live smoke with network permitted fetched 6/6 real OSM
  tiles and a Nominatim result into a scratch store (documented in `NOTES.md`,
  not committed).

**Phase 6a is done** (scene polish: Milky Way layer + dome refinement):

- `sky.model` adds `Layer.Milky` / `Layers.milky` (default ON, 9 layers in
  web order; toggles never change astronomy). `sky.scene` adds
  `gal_to_eq`/`milky_way` (`milky.blood`): deterministic splitmix64-seeded
  band (seed `0x5C1E5A8B0E5F7201`, 3,600 points vs web 8,000), galactic
  l/b → equator → precession → alt/az → camera at `0.995·STAR_SPHERE_RADIUS`,
  colour `(0.78, 0.80, 0.86)`, alpha `clamp(bulge·(0.25+0.6u),0,1)·0.30·
  day_fade·0.9`, culled below horizon/behind camera, skipped below fade 0.01.
  `sky.app` draws it as 3-segment sprite fans between dome and stars
  (`dome → Milky Way → stars → lines → bodies → ground → ridge → horizon →
  osm`); `RenderStats` adds `milky_sprites/tris`.
- Sky dome refined 24×24 → **48 azimuth × 32 altitude bands** (3,072 unlit
  faces; 2,303 in view) for finer gradient/dusk-glow steps (still faceted
  flat-shaded; no smooth shader). HUD layers drawer now 5 rows / 9 toggles
  (`LINES/NAMES`, `MILKY WAY/PLANETS`, `TERRAIN/OSM BUILDINGS`,
  `REAL HORIZON/COMETS`, `DAYLIGHT`), fits at 1280×880 and 1024×768.
- Frame counts stay under `TRI_BUDGET = 12_000`: **3,037 day / 11,729 dusk /
  10,870 night** `TriInst`s (Milky Way 0 / 1,405 / 1,167 sprites at 3 tris
  each; web N reduced from 8,000 to 3,600 — statistically equivalent,
  deterministic, documented deviation). Bench re-measured day/dusk/night in
  `BENCH.md`, all well under 16 ms.
- Selftest **69/69** (2 new Milky Way checks), tests **82** (3 new in
  `tests/p6_scene_tests.blood`), QA script 50/50 + picker 16/16, golden matrix
  6/6 PASS byte-identical. Every affected capture regenerated with updated
  sha256 tables (`phase2`, `phase3`, `phase4`, `phase4/matrix`, `phase4/qa`,
  `phase5` NOTES).

**Phase 6b is done** (constellation art cards + selftest store isolation):

- `scripts/gen_art_assets.py` copies all 89 `card.webp` Renaissance-style
  studies from the reference commit `3250819…` into
  `data/art/cards/<slug>.card.webp` (**8,898,912 bytes**, 0 skipped; mapping is
  `data/assets/constellations.json` `info.art` → file slug) and emits
  `data/art/NOTES.md` with the per-file sha256/dimension table; attribution
  lives in `NOTICE.md` (`## Constellation illustrations`).
- Decode path: Plasma `imaging.decode_any` → macOS ImageIO decodes WebP
  in-process (verified 736×1100 Orion, 1100×877 Andromeda, 550×1100 Boötes;
  **no PNG fallback needed**). The `imaging` dep is declared `allow_ffi: true`
  with `ffi: Ffi { symbols: ["plasma_decode_*"] }` on `sky.app` and `tests`.
- Card modal (`sky.hud/card.blood`, `card_draw.blood`, `draw.blood`): dimmed
  scrim + centred **820×640** dark panel, kicker `Renaissance-style study`,
  name title, close `✕`, illustration uploaded via `imaging.ImageStore` →
  `View.image` fitted with aspect preserved into a 440×440 figure box
  (`sky.hud.card_fit`), caption, facts (`Name means` / `Figure` /
  `IAU abbreviation`), note and provenance paragraph ported verbatim from
  `~/Projects/skiesabove/src/constellation-card.ts` (honest AI-generated
  original-work wording). Esc / scrim / `✕` / `Msg.CloseCard` close it; the
  modal blocks sky look/click/wheel input like the picker.
- Click routing: clicking a constellation **name label** now opens its card
  (`sky.app.pick_hit` → `.Label` → `open_card`) instead of turning the view;
  stars/bodies still click-to-face (same priority table). Lazy: only the
  active card is decoded on open; closing/replacing queues its image key for
  release on the next runner/capture flush (`flush_card_uploads`).
- State/QA: `AppState.card/card_images/card_release/art_dir`,
  `Msg.OpenCard(str)`/`CloseCard`; runner + capture paths flush card uploads;
  QA verbs `msg card_open <name>` / `msg card_close` with expectations
  `card_open`, `card_name`, `card_slug`, `card_meaning`, `card_class`,
  `card_abbr`, `card_image_w/h`, `card_caption/note/source`;
  `SKY_CARD=<name>` opens a card for captures (also `tests/fixtures/phase6/qa_card.script`, 18/18).
- Evidence: committed `tests/fixtures/phase6/constellation_card.png`
  (1280×880, night JD 2461395.75, HUD panels `sky,layers`, Orion card open;
  sha256 `7d997477…`, 507,604 B, byte-reproducible) with command + hashes in
  `tests/fixtures/phase6/NOTES.md`. Selftest **73/73** (4 new card checks,
  `click label opens card` replaces `click face label`), tests **91**
  (`tests/p6b_cards_tests.blood`, 9 tests), QA 50/50 + 16/16 + 18/18, matrix
  6/6 byte-identical; all prior committed PNG hashes unchanged.
- Selftest isolation fix: every selftest sub-store now lives under a fresh
  `selftest-run-<clock ns>` directory, so repeated `SKY_QA=selftest` runs pass
  with or without `SKY_STORE_DIR` (previously a second run without it failed
  `picker saved places store`).

**Phase 6c is done** (local civil clock + `USE MY LOCATION` IP fix):

- **Local civil clock**: the time dock's primary `when` line and the Sky-state
  panel stamp now mirror web `localStamp` — with an IANA zone (`Observer.zone`,
  all presets carry zones) the wall clock at the instant plus the zone's short
  abbreviation (`2026-06-21 13:00 CDT`, `2026-06-22 03:00 JST`, GMT→UTC),
  formatted by pure `sky.hud.local_stamp*`/`lmt_stamp`/`normalize_abbr`; the
  effectful lookup is `sky.data.zone_clock` over Plasma `tz` v0.2.0
  (`ZoneMoment`/`moment`, single `/bin/date` spawn, cached per `(zone, epoch
  second)` in `AppState`). Without a zone (manual APPLY, map picker, failed
  lookup) the stamp is LMT from longitude (`ms + round(lon·4) min`, label
  `LMT`). The `JD … UTC` line stays as the secondary line.
- **Intl parity fixture**: `tests/fixtures/phase6/local_stamp_cases.json`
  (generated by `scripts/gen_time_fixtures.mjs`, Node 24.19.0 `Intl`, same
  formulas as reference `src/time.ts`/`url.ts`) = 8 zones × 21 instants
  (incl. US/EU/AU/NZ DST boundaries) + 50 LMT cases. Offsets and wall clocks
  match Intl 168/168; abbreviations use the real macOS tz database (`%Z`) where
  en-US Intl short names diverge (50 match: Chicago CST/CDT, Reykjavik GMT→UTC,
  London winter UTC; 118 diverge: London summer BST vs UTC+1, Sydney
  AEST/AEDT, Tokyo JST, Auckland/South_Pole NZST/NZDT, Kolkata IST) — recorded
  in `tests/fixtures/phase6/NOTES.md` and pinned in `p6c_clock_locate_tests`.
- **`USE MY LOCATION`** (`Msg.UseMyLocation`, Observer panel button above
  `PICK ON MAP`): blocking keyless IP lookup via Plasma `geocode` v0.2.0
  (`ip_locate` → ipwho.is; recorded body in
  `plasma/geocode/tests/fixtures/ip_locate_sample.json`, injectable
  `ip_locate_fetch`, parser `parse_ip_locate` tolerant of `{success:false}`).
  Success sets observer name (`City, Region`), lat/lon, zone = provider
  `timezone.id` (fallback device zone; matched preset within 0.02° keeps its
  name/zone/coords), drafts, and status copy `Network location · city-level`
  (honest: city-level IP fix, not GPS); failure/offline copy adapted from web
  `GEO_REASONS` (`network location: offline — pick a city, or use PICK ON MAP`,
  transport/HTTP/provider-message variants). Offline/QA never networks by
  default; `SKY_IPLOC_FIXTURE=<file>` parses a recorded body with no network.
  Never runs at boot. Documented scope decision: CoreLocation/GPS needs a
  packaged `.app` with usage description + user consent, out of scope here.
- Evidence: selftest **78/78** (5 new checks), tests **101** (`p6c_clock_locate_tests.blood`,
  10 tests), QA `qa_day_night` 50/50, `qa_picker` 16/16, `qa_card` 18/18, new
  `tests/fixtures/phase6/qa_locate.script` 18/18, matrix 6/6 PASS
  byte-identical. New committed capture `tests/fixtures/phase6/located.png`
  (1280×880, fixture locate applied: Fulshear-Simonton, Texas · `2026-06-21
  13:00 CDT` · status) with command/hashes in `tests/fixtures/phase6/NOTES.md`.
  All HUD/matrix captures regenerated and hashes updated (`phase4` NOTES,
  `phase4/matrix` NOTES, `phase5` NOTES, `phase6` NOTES); phase-2/3 sky-only
  captures stayed byte-identical (`1b5486d4…`, `901518e8…`, `67072f32…`).

**Phase 6d is done** (smooth sky dome via per-vertex gradient inks; Plasma `micro3d`/`ui3d` v0.3.0):

- **v0.3.0 adaptation**: submodules bumped to `micro3d` v0.3.0 (`Corners`,
  `Face.with_gradient`, `ScreenTri.ink_a/ink_b/ink_c`, `Ink.lerp`,
  `near_clip_corners`) and `ui3d` v0.3.0 (corner inks → `TriInst`
  `ink_a`/`ink_b`/`ink_c`); commit `8972499`. App code needed no `ScreenTri.ink`
  reads; flat layers (ground, ridge, OSM, horizon) still use `Face.with_ink`
  and stay flat.
- **Continuous dome palette (`sky.scene/dome.blood`)**: `sun_relative_az`
  (wrapped `dir − sun` in `[-180, 180)`), `dusk_glow_rel`, `dome_rgb`
  (composes `dome_color_at` + `dusk_glow` in one place used by both paths) and
  `dome_vertex_ink(alt_deg, az_rel_sun_deg, render_sun_alt_deg)` (height
  fraction `h = clamp(sin(alt), 0, 1)`). Phase-1 entry points and fixture
  parity values unchanged.
- **Gradient dome mesh (`sky.app/render.blood`)**: the 48 az × 32 alt dome
  (3,072 faces, 49×33 = 1,617 vertices) samples the continuous palette once per
  vertex (`ink_from_rgb` sRGB→linear; azimuth relative to the Sun) and builds
  `Face.with_gradient(a, b, c, ink_a, ink_b, ink_c)`; pkg/ui Gouraud-interpolates
  the corner inks per fragment → smooth altitude gradient + smooth dusk glow,
  flat banding fixed. 48×32 is kept (7.5° az segments are adequate for the
  0.85 rad dusk-glow lobe); counts unchanged: **3,037 day / 11,729 dusk /
  10,870 night** `TriInst`s, 2,303 dome tris in view.
- **Smoothness evidence** (dusk matrix capture, x = 640, rows 470..540 clear
  sky): old flat capture had 6 band steps up to 15 bytes and 7 non-zero
  adjacent-row deltas; new capture max adjacent channel delta **1** (62/70
  transitions non-zero, 20 distinct colours); day rows 500..640 max delta 1.
  Details in `tests/fixtures/phase2/NOTES.md` "What changed in Phase 6d".
- **All captures regenerated** (every sky pixel changed): phase2
  `chicago_day.png` `d61d6262…` (545,174 B), `chicago_night.png` `4297fb05…`,
  phase3 `chicago_osm_horizon.png` `3a58b070…`, phase4 `hud_day.png`
  `8cff8c0c…`, `hud_night.png` `13dde633…`, all six matrix baselines refilled
  from an empty dir (`report.json` unchanged `fa9081d8…`) then 6/6 PASS
  byte-identical, `qa_script_capture.png` `66b4b235…`, phase5 `picker_open.png`
  `dc7b4bd1…`, phase6 `constellation_card.png` `b0343773…`,
  `located.png` `b0f80248…`. Every NOTES sha256 table and hash-asserting test
  updated; PNG byte sizes grew (e.g. day 76 KB → 545 KB) because smooth
  per-pixel gradient quantization compresses worse in zlib — frames remain
  byte-deterministic. QA `50/50`, `16/16`, `18/18`, `18/18`.
- **Tests/selftest/bench**: new `tests/p6d_dome_gradient_tests.blood` (6
  tests: palette continuity + sun-relative asymmetry, `Face.with_gradient`
  emission via micro3d/ui3d, dome vertex corner inks vs palette, counts,
  dusk/day scanline smoothness, regenerated NOTES hashes) → tests **107**;
  selftest **82/82** (4 new checks: dome gradient faces/flat layers, palette
  corners + seam, emission through ui3d, determinism); `BENCH.md` re-measured
  day 0.665 / dusk 2.112 / night 2.063 ms median (all PASS vs 16 ms; geometry
  stage pays the 1,617 vertex palette samples). Fresh-copy sweep: `blood
  check` ok, 107/107 tests, selftest 82/82 twice without `SKY_STORE_DIR`, QA
  scripts green, matrix 6/6 byte-identical, captures byte-reproducible.
- **Accepted limits refreshed**: dome banding is fixed; what remains is
  faceted dome silhouette (48×32), untextured flat ridge curtains/ground, and
  the seeded Milky Way approximation (see phase2 NOTES accepted stylization).

**Wave 5 data assets prepared (2026-12-25)** (GPU 3D `gpu3d` wave — data/assets
prep only; no UI/render code changes yet):

- `scripts/gen_gpu_assets.py` (Python stdlib, offline, safe literal parser —
  no JS execution) emits `data/gpu/`: `textures/` = 17 Solar System Scope maps
  + `manifest.json` copied verbatim from `public/lib/textures` (18 files,
  8,747,786 bytes; all 17 maps are consumed by W5b Solar System, none by W5a);
  `galaxies.json` = 10 Galaxy Atlas records preserved field-for-field from
  `galaxies-data.js` (measured/adopted rows, sources, notes, models; m31
  207,900 sampled points, m104 233,420); `milkyway_model.json` = COUNTS
  (10 components, sum 320,900), P/ARMS/rotation, LOOK, VIEWS, 8 labels, 12
  HUD param rows, 7 sources, line ranges; `solar_system_model.json` = Sun +
  8 planets + Pluto + 6 moons + 2 belts + constants + boot prebake inventory
  (17 procedural surfaces: seeds, sizes, fbm octave calls, crater counts);
  `NOTES.md` = provenance sha256 tables, galaxy-engine / Milky Way sampling
  inventories and W5b/W5c port notes. `NOTICE.md` already carried all
  required credits (verified; no edit needed).
- `scripts/gen_art_assets.py` extended: parses `src/constellation-art.ts`
  (`CONSTELLATION_ART` 89 records + `ART_STAR_COLOURS`) into `data/art/art.json`
  and copies 89 `<slug>.sky.webp` plates (9,537,064 bytes) into `data/art/sky/`;
  `data/art/NOTES.md` gains the geometry/layer notes + per-file sha256 table
  (card assets unchanged, byte-identical).
- Tests: `tests/w5_assets_tests.blood` (10 tests; total **117**) cover texture
  manifest/sha parity, NOTES sha tables, galaxy record/known values, Milky Way
  counts/params/views/labels/HUD rows, Solar System bodies/belts/constants,
  prebake inventory, art records/Orion geometry, 89 sky plates with hashes,
  notes/inventories and docs/generator guards. All offline, committed files
  only; generators re-run byte-identical in scratch copies.

**Wave 5a is done** (Galaxy Atlas + Milky Way live GPU view cards, 2026-12-25;
**5a.1 polish** same day — gpu3d v0.2 round soft sprites retuned, dust wedge
fix, honest copy, readable panel, anchored labels):

- `packages/sky.gpu` (v0.1.0) ports `galaxies-engine.js` and
  `milky-way.html`: deterministic point sampling (ten galaxies 184,100–280,350
  points with full record counts; Milky Way 296,900 stars + 24,000 dust =
  320,900 + 286 guide extras; m51 companion 5,200 in stars), CPU port of the
  web `bakeFrag`/`bakeGlow` into 512² RGBA8 emission + veil textures, PA-roll
  pose/presets (`observed/face/edge/close`, `oblique/face/edge/sun`), orbit
  and wheel math with clamps, camera, label projection/declutter/scale bar.
  5a.1 tuning: `STAR_GAIN 0.25`, `STAR_SIZE_SCALE 0.55`, `STAR_MAX_PX 5.2`,
  `DUST_GAIN 0.16`, `DUST_MAX_ALPHA 0.22`, `DUST_SIZE_SCALE 0.62`,
  `EMIT_GAIN 0.93`, bulge/core/bar/arm bake gains, `VEIL_GAIN 0.62` (cap
  0.55); continuous log-spiral dust lanes (`arm_ridge_open` /
  `galaxy_dust_theta` / `mw_dust_theta` + near-core fade) instead of radial
  wedges; Milky Way Central bar label anchor 0.90× on the same 27° axis.
- `packages/sky.views` (v0.1.0) hosts the live card: 1098×828 `gpu3d` target
  presented through `gpu3d.present_to_window` + `ui.ExternalSlot` raw 1 inside
  a 1100×830 modal panel (scrim, title block, 10-galaxy switcher with unique
  ids e.g. NGC 1300 / ESO 547-31, measured/adopted rows + method + sources
  docked in a 356 px panel with no duplicate "(adopted)", close ✕/Esc, label
  pills 11.2 px with anchor dots/leaders and a Sun ring, readout + NICE scale
  bar, preset segmented control, `LABELS` chip). Labels cull against chrome
  pill boxes (flip left near the panel). Orbit drag + wheel zoom; lazy
  build/cache per open or galaxy switch; scene released on close. One modal
  at a time; sky input gated while open.
- `sky.hud` top-right cluster gains `GALAXIES` and `MILKY WAY` beside `SKY` /
  `LAYERS`; the stale `map picker arrives in Phase 5` caption is removed
  (5a.1 leaves the HUD untouched — HUD captures byte-identical).
- QA/env: `msg galaxy_open <id>`, `galaxy_next`, `galaxy_close`,
  `galaxy_observed|face|edge|closeup`, `galaxy_preset N`, `galaxy_orbit dy dp`,
  `galaxy_wheel dy`, `galaxy_labels on|off`, `msg milky_open`,
  `milky_oblique|face|edge|sun`, `milky_close`; expectations `view_open`,
  `view_kind`, `view_galaxy`, `view_preset`, `view_yaw/pitch/dist`,
  `view_points`, `view_labels`, `view_label_count`. `SKY_GPU_DIR` overrides
  `data/gpu`; `SKY_VIEW_BENCH=1` prints per-view build/wall/GPU ms + fps.
- Evidence: `tests/fixtures/phase7/NOTES.md` — six 1280×880 captures
  (`galaxy_m31_observed.png` `1366b635…`, `galaxy_m31_face.png` `2fb2ef2d…`,
  `galaxy_ngc4565_edge.png` `c78a9f88…`, `milkyway_oblique.png` `85ecc221…`,
  `milkyway_face.png` `d02c4fb8…`, `milkyway_sun.png` `3e42b1cf…`), before/
  after pixel probes (white-clip fraction ≤0.028%, core saturation ≤0.17%,
  star max bbox 5→3 px, dust angular jump 140→70%, pill 48×14→54×19 px),
  commands, QA `qa_views.script` 60/60, bench `BENCH-VIEWS.md` (all views
  2.2–4.1 ms wall / 242–454 fps at 207,900–320,900 points). HUD-on captures
  remain byte-identical from Wave 5a (`phase4/hud_day.png` `8cff8c0c…`,
  `hud_night.png` `13dde633…`, `qa_script_capture.png` `66b4b235…`, matrix
  6/6 byte-identical `report.json` `fa9081d8…`, `picker_open.png`
  `dc7b4bd1…`, `constellation_card.png` `b0343773…`, `located.png`
  `b0f80248…`); phase2/3 sky-only captures unchanged.
- Counts: `blood check` ok; tests **129** (`p7_views_tests.blood` 12 tests
  incl. GPU readback/determinism/timing, pump contract and polish helpers);
  selftest **87/87** (5 new view checks, repeat-safe without `SKY_STORE_DIR`);
  QA 50/50, 16/16, 18/18, 18/18, 60/60; golden matrix 6/6 PASS byte-identical
  after baseline regeneration; fresh-copy verification green.
- Limits: gpu3d v0.2 round soft additive points (no custom HDR/bloom/mipmaps),
  CPU-baked 512² LDR glow, dark normal-over dust approximation (≤0.22 alpha,
  soft veil ≤0.55), T=0 snapshot at Wave 5a (Views Stage B added live clocks
  and spin animation). Documented in
  `packages/sky.gpu/README.md` / `packages/sky.views/README.md`.


**Wave 5b is done** (Solar System live GPU view card + 5a.2 polish, 2026-12-25):

- `packages/sky.gpu` (v0.2.0, adds `imaging` decode): `solar_types`/
  `solar_parse`/`solar_math` (JPL Kepler positions at the app JD, moon local
  frames, comet heliocentric propagation + osculating paths capped 260 au,
  `Trng` belt/star sampling = 14,000 asteroid + 7,000 Kuiper + 9,000 stars =
  30,000 points, `solar_*` poses/camera/orbit/wheel, label worlds),
  `solar_bake` (port of web `makeSurface`/`makeClouds`/`makeSunTexture` +
  glow/corona/atmo halo textures; Pluto + 5 moon surfaces baked at open; Sun
  1024×512 kept — 64.7 ms), `solar_scene` (decode 17 committed maps via
  `imaging`, UV sphere 64×44, Saturn ring annulus 1.28–2.32, orbit + comet
  dashed ribbons at 4 distance LODs, lit textured `draw_mesh` bodies with
  tuned LDR sun/ambient, Earth night lights/cloud shadow/clouds/high deck +
  day-gated rim halo, sky dome `stars_milky_way` ×16, additive stars/belts,
  comet markers/halos, Sun emissive photosphere ×1.36 + Screen glow/corona).
- `packages/sky.views`: `solar_draw` card (`The Solar System`, bodies panel
  with clickable rows + SELECTED fact rows/JPL sources + moon rows + comet
  list/facts, PLANETS/COMETS tabs, readout with honest scale formulas +
  credits, labels with anchor halo/keyline, focused-body label suppressed,
  close/Esc, blocks input); `ViewState` gains `tab/body/comet_des/solar_jd/
  solar/solar_comets/target-grounded pose`; `pump` takes `gpu_dir` and lazily
  decodes/bakes/uploads on first open, caches `solar_scene` for the session,
  releases on close.
- `sky.hud`: `SOLAR SYSTEM` button after `MILKY WAY` (every HUD-on capture +
  matrix regenerated; report.json and phase2/3 unchanged). Wave 5a.2 polish:
  readout label unified to `POINTS (SAMPLED)` for all cards, anchor dark
  halo/keyline rings + 6-step leaders, pill offset 14/38 px (Nucleus/Galactic
  Centre clear of the core), `DUST_GAIN 0.20` / `DUST_MAX_ALPHA 0.25`
  (angular probe 43.3→44.1% max bin jump, 0 hard jumps), panel fine print
  10.4–11.4 px with non-breaking unit labels.
- QA/env: `msg solar_open`, `solar_close`, `solar_tab planets|comets`,
  `solar_body <name>` (empty = overview), `solar_comet <des>` (empty = clear),
  `solar_orbit dy dp`, `solar_wheel dy`, `solar_labels on|off` (+ generic
  `view_*` aliases); expects `solar_tab`, `solar_body`, `solar_comet`,
  `view_kind solar`, `view_points 30000`. `SKY_ASSETS_DIR` fallback for
  `data/assets`; `SKY_VIEW_BENCH=1` now also times the Solar overview / Earth
  / comets views + bake breakdown.
- Evidence: `tests/fixtures/phase8/NOTES.md` — five 1280×880 captures
  (`solar_overview.png` `f3133086…`, `solar_earth.png` `a62ea46a…`,
  `solar_saturn.png` `fbe3410e…`, `solar_comets.png` `faeec87c…`,
  `solar_comet_1p.png` `4aa2c3e6…`), `qa_solar.script` 54/54, bench
  `BENCH-VIEWS.md` (bake sun 64.7 ms / surfaces 85.4 ms / halos 9.1 ms;
  total lazy build 267 ms; frames 0.6–0.9 ms wall / 0.3–0.4 ms GPU,
  1,092–1,540 fps). Regenerated: six phase7 captures (new hashes in
  `tests/fixtures/phase7/NOTES.md`), `phase4/hud_day.png` `adee995d…`,
  `hud_night.png` `59dd8349…`, `qa_script_capture.png` `d35a20e7…`, six
  matrix PNGs (`report.json` `fa9081d8…` unchanged), `phase5/picker_open.png`
  `c6160d10…`, `phase6/constellation_card.png` `0195792a…`,
  `phase6/located.png` `a0e2218b…`; phase2/3 sky-only unchanged.
- Counts: `blood check` ok; tests **139** (`solar_tests.blood` 10 + `p7`
  golden hashes updated); selftest **90/90** (+3 solar/polish checks, twice
  without `SKY_STORE_DIR`); QA 50/50, 16/16, 18/18, 18/18, 60/60, 54/54
  (phase8); matrix 6/6 byte-identical.
- Limits: no custom shaders/ACES/bloom/mipmaps/normal maps/line primitives in
  gpu3d v0.2 — Sun uses emissive ×1.36 (no SUN_FRAG gain), Earth night lights
  are not terminator-gated (×1.3), night side is dimmer than the web view;
  camera eye/target lens-shifted 215 px and overview dist ×1.15 to clear the
  356 px panel; orbit/comet lines are 4-LOD ribbons approximating 1–2 px
  (web 1 px lines); Earth normal/rough/bump maps uploaded but unused.

**Wave 5b.1 — Solar System polish DONE (2026-12-25):** six vision-review
defects fixed (details + probes in `tests/fixtures/phase8/NOTES.md`):
background sky dome CPU-prefiltered (8× box + 3×3 blur → 256×128, gain 7.0
instead of raw 2048×1024 ×16 which amplified JPEG macroblocks into ~27 px
mosaic patches) and star sprites capped at 0.62× (max 2.48 px) / fade 0.78;
Saturn ring now drawn after the opaque globe with depth test + alpha blend +
cull none (near half over the globe, far half occluded), ring strip filtered
8× radially, warm ivory pre-tint 0.60 / opacity 0.80; Earth albedo/cloud maps
prefiltered 4×, cloud shadow from prefiltered alpha, night map gated into a
256×128 city-lights mask, Earth ambient/sun retuned, narrower bluer day-gated
atmosphere rim; Kuiper belt 1.2× size / 1.6× colour / 1.4× alpha, 10-candidate
solar label declutter (10/10 labels, 0 overlaps), selected body/comet list row
highlighted above its details, Pluto (dwarf planet) copy, 10 px two-line
credits, readout `u` legend; COMETS tab labels all ten comets, per-comet
marker/halo clouds with selected comet enlarged/highlighted, selected comet
label pill/anchor, open conics sparser dashes; `pump` solar scene cache fixed
(no per-frame decode+bake+upload). Five phase8 captures regenerated
(`solar_overview.png` `c9c282dd…` 487,609 B, `solar_earth.png` `c263241b…`
628,673 B, `solar_saturn.png` `e127a699…` 429,297 B, `solar_comets.png`
`c869f6ad…` 411,123 B, `solar_comet_1p.png` `3ec3757f…` 433,384 B), QA 54/54
(label counts 10/0/1/10/10), bench overview/earth/comets 0.9/0.5/0.6 ms wall
(1,072/1,827/1,586 fps), lazy build 280.7 ms; non-solar captures byte-identical.
Counts: tests **140**, selftest **90**, QA 50/50+16/16+18/18+18/18+60/60+54/54,
matrix 6/6.

**Wave 5c — on-sky constellation ART layer DONE (2026-12-25):** the last
WebGL-era surface is restored so the card note "toggle ART to see it on the
sky" is true. Pure geometry in `sky.scene/art.blood` ports the web
`constellation-art.ts`/`-art-layer.ts` rules: gnomonic plate `view` corners →
precessed alt/az → camera pixels, bounding-cap cull (`alt + radius < -0.021`),
horizon/behind-camera cull (`alt < -0.02`, `z <= 0.001`), labelFade alpha
(`0.90 × clamp(clamp((-labelAlt − 0.01)/0.14 + coverage×1.5, 0.05, 1), 0.04, 1)`;
daylight on: night 0.90, day 0.045), whole-plate fast path (4 outer corners,
3 px affine error, 80 px margin) and 8×8 cell grid (visible-star gate, 40 px
cell margin). `sky.gpu/art_gpu.blood` lazily parses `data/art/art.json` and
decodes/uploads only visible plates (`imaging.decode_any`) into an LRU cache
(cap 24; never all 89 at boot), draws each cell as a **gpu3d v0.3.0 free-corner
textured quad** (`UvRect` sub-rect + `draw_textured_quad_corners`) with
`QuadBlend.Screen` at layer alpha into a transparent-cleared RGBA8 sRGB target,
and presents it on `ui.ExternalSlot` raw 2 with `premultiplied = true`. Main
sky is split `sky_upper` (dome→milky→stars→lines→bodies) → ART overlay image →
`sky_lower` (ground/ridge/horizon/OSM) → labels/HUD so art sits above the sky
and below ground/ridge/HUD. `Layers.art` (`ART`) defaults **off** (web
`src/viewer.ts:136-139` `art: false`); the layers drawer is now 10 toggles in
5 rows (`DAYLIGHT | ART`) and the HUD declutter height grows 23 px; card copy
stays verbatim, the "web-only ART toggle" deviation is removed.
**gpu3d v0.3.0** (submodule pin, tag `v0.3.0`, commit `1765d01`) adds
`UvRect`/`QuadOpts.uv`, `draw_textured_quad_corners` (exact 4-corner quads —
removes the web canvas affine cell-seam gaps; documented visual improvement)
and fixes premultiplied `QuadBlend.Screen` (alpha-keyed textures screen like
canvas; also corrects the solar card's planet/Sun halo quads), 27/27 tests.
- Evidence: `tests/fixtures/phase9/NOTES.md` — `art_night.png` (b9d5e294…,
  1,183,388 B; 15 plates / 590 quads, alpha 0.90), `art_off.png` (ffd3e007…),
  `art_orion.png` (3a3ebcb9…; Orion view 19 plates / 727 quads),
  `art_day.png` (a9b0f2ec…, alpha 0.045) + `art_day_off.png` (7371adab…),
  `qa_art.script` 34/34; probes: night sky-only mean 21.32 / 25.08% changed /
  max 249, below-horizon band 0 changed px (ground occludes art), day sky-only
  mean 0.679 / max 40; bench `BENCH-VIEWS.md` (first frame 88.9–114.5 ms incl.
  54.9–65.9 ms decode + 3.2–3.6 ms upload; cached frame 1.8 ms wall / 0.5 ms
  GPU, 552 fps; 8-azimuth sweep max 20 plates / 623 quads, cache ≤ 24, 53
  decoded / 29 evicted).
- Regenerated captures (honest, documented): phase4 `hud_day.png` `779856b3…`,
  `hud_night.png` `4c9d79c4…`, `qa_script_capture.png` `2b3fc47f…`, six matrix
  baselines + `report.json` unchanged `fa9081d8…` (6/6 byte-identical);
  phase5 `picker_open.png` `7a415639…`; phase6 `located.png` `fb5a4b69…`
  (`constellation_card.png` unchanged); phase7 six views (HUD strip only);
  phase8 five solar captures (HUD strip + gpu3d v0.3.0 halo Screen fix).
  Phase2/3 sky-only captures re-captured byte-identical (`d61d6262…`,
  `4297fb05…`, `3a58b070…`).
- Counts: tests **147** (140 + 7 in `art_tests.blood`), selftest
  **92/92** (twice, without `SKY_STORE_DIR`), QA 50/50 + 16/16 + 18/18 + 18/18
  + 60/60 + 54/54 + **34/34** (phase9), matrix 6/6 byte-identical, gpu3d 27/27.
- Limits: overlay image not hit-tested (not in `tris`/`tri_checksum`); screen
  blend in linear light vs the web's sRGB canvas (small brightness delta);
  web never hard-hides ART in daylight (fades to 0.045; DAYLIGHT off → 0.90);
  first-use 15-plate decode 55–66 ms once; translucent HUD panels let the art
  show through behind them (as stars/Milky Way do), HUD content never covered.

**Wave 5 final state (2026-12-25):** with Wave 5c the planned gpu3d wave is
complete — **gpu3d v0.3.0** (sRGB offscreen targets, points/sprites, lit/
textured meshes, UV sub-rect + free-corner textured quads, premultiplied
Screen), **Galaxy Atlas** + **Milky Way** + **Solar System** live modal view
cards, and the **on-sky constellation ART** overlay all run on the Metal
library in the native Blood app, with the Phase 2→9 captures, golden matrix,
selftest (92/92), QA scripts (all 7) and benches green. **Decision recorded:**
the main sky dome, Milky Way band, constellation lines, bodies, ground/ridge
and HUD stay the existing stylized micro3d/ui3d renderer; textured bodies,
HDR haze/bloom in the main sky were *not* replaced (gpu3d owns the offscreen
view cards + ART overlay instead).

**Wave 6a — chrome-safe HUD title gutter DONE (2026-12-26):** the top-left
title block no longer sits under the native macOS window controls. pkg/ui
live windows are `NSWindow` `NSWindowStyleMaskFullSizeContentView` with a
transparent unified titlebar (`plasma/ui mac/shell_mac.m`), so the traffic
lights (close/minimize/zoom, ~`x 8–68, y 8–24`) draw over the content
top-left. `sky.hud.CHROME_SAFE_LEFT = 88.0` and `HUD_LEFT_PAD = 16.0` are named
constants; `draw_hud` wraps the title in a `title_gutter` column offset by
`CHROME_SAFE_LEFT - HUD_LEFT_PAD` (same `y = 14`; title ink `x 88..281`,
`y 15..62`), leaving the Facing/Observer panels and bottom dock at `x = 16`
with unchanged y. `hud_obstacles` title rect moves to `(88, 14, 360, 74)`.
Chrome sweep: the only authored top-left HUD element in `x < 76, y < 28` was
the title (top-right cluster / bottom corners / centered modals are outside;
`sky.views` card titles are inside the centered 1100×830 card; modal scrims
intentionally span the viewport behind native controls). New regression test
`p4 chrome-safe title gutter` asserts the authored x, the obstacle rect and
the pixel-exact safe box `0..76 × 0..28` against sky-only night pixels (gold
dot at `(90, 19)` = c_gold); `tests/p4_hud_tests.blood` also updated its old
title pixel probe. Regenerated (honest, documented commands): phase4
`hud_day.png` `9c0dbaae…` (738,286 B), `hud_night.png` `b11cf49f…` (483,460
B), `qa/qa_script_capture.png` `d2cca69e…` (588,915 B; documented command has
no `SKY_HUD_PANELS` — default layers-only HUD state), all six matrix baselines
(`day_1280` `9c0dbaae…`, `dusk_1280` `064885e5…`, `night_1280` `b11cf49f…`,
`day_1024` `e9326eae…`, `dusk_1024` `2927a52f…`, `night_1024` `2f4286e7…`;
refilled from an empty matrix dir, second `SKY_QA_MATRIX=1` 6/6 byte-identical,
`report.json` unchanged `fa9081d8…`), phase5 `picker_open.png` `da28208c…`,
phase6 `located.png` `97542adf…`, `constellation_card.png` `c1c9bd77…` (also
catches up the Wave 5c `DAYLIGHT | ART` drawer row in the strip behind the
card), phase7 six captures (`42d402c1…`, `3683787e…`, `7a926b39…`,
`f1d4a097…`, `060e02fc…`, `27e4f02c…`), phase8 five solar captures
(`c22d01e0…`, `5e3e2054…`, `219051dc…`, `7ee3afb1…`, `5387cce7…`), phase9
five art captures (`a302c3a4…`, `323ac6cc…`, `57eab85d…`, `85884eb2…`,
`617820da…`); phase2/3 sky-only captures stay byte-identical (`d61d6262…`,
`4297fb05…`, `3a58b070…`). NOTES hash tables and hash-asserting tests updated,
selftest stays **92/92** (obstacle check now also asserts the chrome-safe title
x), tests **148** (one new test), QA 50/50 + 16/16 + 18/18 + 18/18 + 60/60 +
54/54 + 34/34, matrix 6/6 byte-identical; fresh rsync copy `blood check` ok +
all green.

**Wave 6b — enhanced main-sky ground pass DONE (2026-12-26):** the micro3d
flat ground/ridge/horizon/OSM triangles are replaced by a **gpu3d ground
pass** (library-first: **gpu3d v0.4.0**, submodule pin tag `v0.4.0`, adds
per-mesh linear `tint`, `Fog { colour, near, far }` smoothstep aerial fog by
eye distance and repeat-addressed `texture_wrapped`; uniform block 68 → 96
floats, 28/28 tests). The pass renders into a transparent-cleared 1280×880
RGBA8 sRGB target with depth and is presented on external slot raw 3 between
ART (raw 2) and the HUD — compositing is now `sky_upper → ART → gpu3d ground
pass → labels/HUD` (`build_sky_frame` submits no micro3d `ground_tris`; legacy
fallback `SKY_GROUND=legacy` keeps the old path). Contents: lit textured
ground disc (web `groundTexture`, palette tint, 96 tris), gradient ridge rings
(240 samples each, 960 tris), 26 cone trees + 6 blocks (web `buildStructures`
LCG, 436 tris), OSM buildings with `ExtrudeGeometry` facade UVs + window-light
emissive map driven by sun altitude + 35..520 m aerial fade (fixture: 6
buildings, 48 wall + 12 roof tris, 2 roads = 8 tris), DEM horizon curtain with
elevation gradient (fixture 1440 tris) = **3000 tris**. Day-phase lighting,
fog colour and tints derive from the existing `sky.scene.GroundSpec` palette
(no invented colours); look deviations (no shadows/MSAA/mipmaps, neutral
ground fill, gentle structure haze, LDR sRGB8, roofs on plain wall texel) are
documented in `packages/sky.gpu/README.md` and
`tests/fixtures/phase10/NOTES.md`. QA adds `ground_ready`, `ground_tris`,
`ground_buildings`, `ground_road_tris`, `ground_wall_tris`, `ground_roof_tris`,
`ground_horizon_tris`, `ground_trees`, `ground_blocks` expectations and
`tests/fixtures/phase10/qa_ground.script` **24/24**; captures
`tests/fixtures/phase10/enhanced_{day,night,day_osm,night_osm,dusk_osm}.png`
+ 3 QA captures; every affected HUD/matrix/phase capture was regenerated
honestly (new hash tables in each NOTES; matrix 6/6 byte-identical after
baseline refill, `report.json` unchanged `fa9081d8…`). Bench
`SKY_GROUND_BENCH=1` (1280×880 fixture OSM): first frame 27–28 ms once,
steady ground wall 0.7 ms day / 0.4–0.6 ms night, GPU 0.1–0.2 ms, upper sky
0.6 ms → **1.0–1.4 ms combined (~700–1000 fps)**, far under 16 ms.
Counts: tests **158/158**, selftest **92/92** (twice, no store), QA 50/50 +
16/16 + 18/18 + 18/18 + 60/60 + 54/54 + 34/34 + **24/24** (phase10), matrix
6/6; fresh rsync copy `blood check` ok + all green; gpu3d v0.4.0 fresh copy
28/28 + release bench PASS.

**Wave 6b.1 — lighting / fog / road / ridge polish DONE (2026-12-26):**
vision review of the Wave 6b captures (pale gray-cyan sliver at the left
horizon, roads not visible, flat/washed facade lighting, weak ridge gradient,
crude tree/block shading, olive-green dusk ground) fixed without new
invented colours:

- **gpu3d v0.5.0** (library-first, submodule pin tag `v0.5.0`): adds
  `Hemi { sky, ground }` + `MeshOpts.hemi` (hemisphere ambient
  `mix(ground, sky, n.y*0.5+0.5)` added to the light sum) and
  `Fog.pre_light` / `Fog.new_pre_light` (albedo fade toward the fog colour
  before tint/lighting, emissive × (1 − factor) — the Three.js
  `applyAerialFade` order); uniform block 96 → 104 floats; 29/29 tests
  (fresh copy + release bench gate PASS).
- **Fog is OSM-only** (web parity): ground disc, ridge rings and trees/blocks
  draw with `fog = None`; buildings/roads carry the pre-light 35..520 m fade.
- **Three-light rig** from `src/viewer.ts`: sun `#fff4e0` × 1.83·(1−cov·0.94)·
  clamp(day_amt·1.6,0,1), ambient `#223044` × (0.10+0.38·(1−day_amt)),
  hemisphere `#8fa9c8`/`#3a3a30` × 1.83·day_amt·dim (calibrated 2.4·2.4/π for
  the LDR sRGB8 pass): Tower A face ratio 1.06 → **1.46**, hazed Tower C front
  window-grid sd 4.5 → 11.3, 0 clipped wall pixels.
- **Ground** renders the `GroundSpec.ground_rgb` palette directly (tint =
  palette linear ÷ measured `ground_texture()` linear mean × 0.86, drawn
  unlit): day (200,214,182) vs (219,235,199), dusk (55,59,50) vs (61,66,56)
  (was olive (35,40,29)), night (19,21,18) vs (22,23,20) (was (9,11,7)).
- **Roads** render the legacy road display ribbon (`0.105k, 0.110k, 0.118k`
  linear ÷ horizontal light): day (27,28,30), dusk (8,8,9), night (3,3,3) on
  the ground band; the synthetic fixture's Cross Street now sits ~36 m north
  (7 px ribbon) and North Road runs through the observer's block so both
  ribbons are visible in the default north view (`scripts/gen_phase3_fixtures.py`,
  `overpass_chicago.json` `a566745a…`; counts unchanged 6 buildings / 2 roads /
  8 road tris). Fixture `Garage D` is a realistic 11.7×8.9 m garage 100 m
  north-west (was a 27×25 m slab at 305 m at 58% haze = the pale horizon slab).
- **Ridge gradient** verified (top 0.34/0.38/0.46 → base 0.14/0.17/0.22 of the
  horizon palette; lum 67.1 → 32.3, no flip, base meets ground at row 711→712).
- **Trees/blocks** lit by sun+ambient+hemisphere → two-tone facets; no shadows
  yet (next wave, documented).
- All 38 committed PNGs regenerated honestly with the documented commands
  (new sizes/sha256 in every NOTES; matrix 6/6 byte-identical after an empty-dir
  refill, `report.json` unchanged `fa9081d8…`). Probes before → after in
  `tests/fixtures/phase10/NOTES.md`.
- Counts: tests **159/159** (one new pure test), selftest **92/92** (twice, no
  store), QA 50/50 + 16/16 + 18/18 + 18/18 + 60/60 + 54/54 + 34/34 + 24/24,
  matrix 6/6; fresh rsync copy `blood check` ok + all green; gpu3d v0.5.0
  fresh copy 29/29 + release bench PASS. Bench `SKY_GROUND_BENCH=1` re-measured
  (3 runs): combined frame 1.0–1.5 ms (~670–1000 fps), first frame 24–34 ms
  once; view/ART benches re-measured in `BENCH-VIEWS.md`.

**Wave 6b.2 — directional shadows + ground polish DONE (2026-12-26):**

- **gpu3d v0.6.0** (library-first, submodule pin tag `v0.6.0`): directional
  shadow mapping — `ShadowConfig { light_view_proj, map_size, bias,
  normal_bias, slope_bias }`, `GpuContext.shadow_map`, `ShadowMap.begin /
  draw_mesh / end / gpu_ms_last / release`, `RenderTarget.set_shadow`,
  `MeshOpts.cast_shadow / receive_shadow`, `ortho_projection`; depth-only
  pass through an orthographic light view-projection, 3×3 manual PCF
  (10 levels), bias + world normal offset + slope-scaled bias, sun term only,
  outside frustum lit; 32/32 tests (new slope-bias grazing-plane acne probe),
  release bench gate PASS, defaults leave v0.1–v0.5 output byte-identical.
- **Ground-pass sun shadows**: web shadow camera (ortho ±280 m around the
  observer, eye 1000 m toward the Sun, near 1, far 1600, 4096², bias −0.0004,
  normal 0.06, `slope_bias 0.00035`); active only when DAYLIGHT is on and the
  rendered Sun altitude > 0.5° (dusk/night no pass, no bound map); casters =
  trees/blocks + OSM walls/roofs, receivers = ground/roads/buildings/trees/
  blocks; re-rendered only when the Sun moves > 0.02° or casters change
  (cached, 0.2 ms GPU). `slope_bias` removes grazing-wall self-shadow stripes
  (vision crop: walls clean flat grey, no diagonal banding); shadow attached
  at the near building's base. New evidence capture
  `tests/fixtures/phase10/enhanced_shadows_osm.png` (09:00 CDT): near OSM
  building shadow mean (114,141,136) vs sunlit (208,223,188) → **0.63×**
  luminance, B/R 1.19 vs 0.91; 13:00 near-zenith keeps shadows behind the
  buildings; night/dusk renders unchanged.
- **Ground polish**: day ground `GROUND_TINT_GAIN 0.83` + `ground_texture_soft()`
  (linear contrast ×0.62) + subtle pre-light horizon blend 140..800 m →
  channel-≥235 pixels in near-horizon rows 12,009 → 728 (−94 %), foreground
  mean palette ×0.90; `ROAD_NIGHT_FACTOR 0.17` → night road (3,3,3) →
  (4,4.7,4.9); blocks `#3d444d → #4c5560` (visible block face (53,62,74) →
  (67,78,92), +25 % luminance). Fixture gains near street building G (7
  buildings / 56 walls / 14 roofs / 78 OSM tris; frame 3010 tris;
  `overpass_chicago.json` `91375f19…`, generator `a22682f8…`).
- All 40 committed PNGs + matrix baselines + QA captures regenerated honestly
  (new hashes/sizes in every NOTES; `report.json` unchanged `fa9081d8…`);
  tests **162/162**, selftest 92/92, QA 50/16/18/18/60/54/34/24, matrix 6/6;
  bench `SKY_GROUND_BENCH=1` 3 runs: shadow pass 0.2 ms GPU (first frame),
  day steady 0.7–1.0 ms wall / 0.3 GPU → 1.3–1.8 ms (555–775 fps), night
  0.8–1.6 ms (619–1203 fps); fresh copy green; gpu3d v0.6.0 32/32 + bench PASS.

**Wave 6b.3 — literal web physical lighting rig DONE (2026-12-26):**
`sky.gpu` v0.6.0 reproduces the web's three.js rig literally (gpu3d v0.6.0
unchanged — its shader is `albedo*tint*(ambient + sun·ndl + hemi_lerp)` with
no /π, so every light colour is pre-scaled by `LIGHT_INV_PI = 1/π` on the
CPU): sun `#fff4e0·2.4·(1−cov·0.94)·clamp(day_amt·1.6,0,1)/π`, ambient
`#223044·(0.10+0.38·(1−day_amt))/π`, hemisphere colours = the web's LINEAR
`hz = GroundSpec.horizon_rgb` (sky `hz·2.4·day_amt·dim/π`, ground
`hz·(0.55,0.55,0.50)·2.4·day_amt·dim/π`), fog `hz·0.95`. Ground = raw web dark
ground texture uploaded sRGB + repeat × linear `(0.86,0.92,0.78)·gk`
(`gk = 0.10+0.90·day_amt·dim`), lit at every phase (dropped the ×26/palette
mapping, `ground_texture_soft` contrast reduction, `GROUND_TINT_GAIN` and the
pre-light horizon blend); roads linear `(0.105,0.110,0.118)·k`
(`k = 0.12+0.88·day_amt·dim`, `ROAD_NIGHT_FACTOR` dropped); blocks `#3d444d`
(web value restored); buildings white material colour with per-building TINTS
mesh tints; hemi on ground/trees/blocks/roads/buildings. Expected day ground
(independent Python, mean texel at Sun 71.49°) **(44,48,37)** dark olive
(measured capture pixel (43,47,36), foreground mean (42.6,46.3,35.5)); 09:00
lit (39,43,33) measured (41.1,45.5,35.4), cast shadow (25,31,26) measured
(23.8,29.1,24.2) → **0.63×** display luminance (linear 0.56), B/R 1.015 vs
0.86; day road (99,102,105) measured (96.8,100.4,103.7); tower A south/north
sun-vs-shade (68,77,86)/(52,63,74); no ≥235 channel pixels in near-horizon
rows (was 728/12,009); dusk/night ground follow via gk/lights (dusk ~(1,1,1),
night (0,0,0) in this LDR pass; web ACES would also crush them). Shadow stays
0.63× because the web's full-daylight hemi (2.4·hz/π ≈ 0.46–0.66) dominates a
37° Sun (ndl 0.606 → sun 0.35–0.46) — reported, no invented gains. Ridge
palette unchanged; vision reads the day near ridge coherent/dark (not too
bright vs the dark ground). All 40 committed PNGs regenerated honestly
(new sizes/sha256 in every NOTES; `report.json` unchanged `fa9081d8…`);
tests **162/162** (new pure rig tests incl. 1/π, expected day/dusk/night
display sRGB, raw texture contrast, hemi tracks hz), selftest 92/92, QA
50/16/18/18/60/54/34/24, matrix 6/6; bench `SKY_GROUND_BENCH=1` 3 runs first
frame 25.6–32.3 ms, day 1.3–1.6 ms (623–783 fps), night 0.8–1.5 ms
(671–1210 fps); view/ART benches re-measured in `BENCH-VIEWS.md`.

**Wave 6b.4 — raw-linear ground texture (web colour-space parity) DONE (2026-12-26):**
`sky.gpu` v0.6.1 (gpu3d stays v0.6.0). The 6b.3 port uploaded the web
`groundTexture()` as sRGB, but in three r160 a `CanvasTexture` with no
`colorSpace` is `NoColorSpace` and sampled RAW: the web's ground bytes 32..62
are **linear** albedo byte/255 (mid albedo 0.118..0.243, mean
0.1717/0.1772/0.1498), not sRGB-decoded 0.0252/0.0266/0.0197. `ground_gpu`
now uploads the ground texture `srgb = false` (RGBA8Unorm raw; facade/window
sRGB uploads and our ridge/horizon sRGB gradient textures unchanged) with the
6b.3 light-rig formulas untouched. Expected (independent Python) vs measured:
day 13:00 mean texel **(116,123,105)** → pixel (115,122,103), foreground
(114.0,120.8,102.7); 09:00 sunlit **(103,111,96)** → (106.7,114.7,99.1), cast
shadow **(74,85,78)** → (71.7,82.9,76.3) = **0.715** display luminance / 0.498
linear (Δ ≈ 35 bytes/channel vs 6b.3's 9.6 on near-black); road 13:00/09:00
(96.8,100.4,103.7)/(86.5,91.7,95.9); Tower A (84.3,95.6,104.4) / side
(67.6,79.0,87.4) unchanged; dusk **(3,4,4)** measured (3,4,4); night (0,0,0);
near-horizon ≥235 px 0. Vision: day / day_osm read as coherent mid-tone
olive/khaki daylight terrain (not crushed, not cream-washed), no pale sliver
or acne; the 09:00 shadow band reads as a visible darker soft 8-row strip on
the mid-tone ground (relative contrast formula-faithful: full-daylight hemi
dominates a 37° Sun); dusk/night remain near-black/black (literal rig under
LDR sRGB8; no lift invented; night identical to 6b.3). All affected captures
regenerated honestly: **38 of 40** committed PNGs changed
(`phase6/constellation_card.png` `847126cd…` and `phase9/art_orion.png`
`d6d8c6b0…` stayed byte-identical), new sizes/sha256 in every NOTES; matrix
6/6 byte-identical (`report.json` unchanged `fa9081d8…`); tests **162/162**,
selftest 92/92, QA 50/16/18/18/60/54/34/24; bench `SKY_GROUND_BENCH=1` first
frame 24.7–28.1 ms, day 1.3–1.5 ms (677–794 fps), night 0.9–1.4 ms
(737–1122 fps).

## Wave 7 Phase 3 — whole-scene HDR main view (default) DONE (2026-12-26)

The honeycomb sky/ground main view now renders through gpu3d v0.8.0's HDR
pipeline by default: `sky.gpu.SkyGpu` draws the dome (`DOME_MSL` port of web
`DOME_FRAG` via `CustomShader`), additive HDR point clouds for stars / Milky
Way / planets / comets / Sun glow+disc+corona, a lit textured Moon sphere at
true angular size, and unlit constellation line ribbons into one `Rgba16f`
4× MSAA `depth_readable` target shared with the existing ground pass (shadow
density map as today); `PostChain.process(hdr, out,
PostSettings.web_defaults())` adds UnrealBloom + exposure + exact three-r160
ACES into `Srgba8`, presented on external slot raw 3. Composite root is
reordered to `[post image slot 3] → [ART overlay slot 2] → labels/HUD` (web
z-order). `SKY_SKY=legacy` restores the Wave 6b micro3d-sky + RGBA8 ground
path byte-for-byte (old day `fabce25f…` / night `08eb891e…` hashes preserved);
`SKY_GROUND=legacy` now only applies in legacy mode. `sky.gpu` bumped to
`0.7.0`.

- **Files:** `packages/sky.gpu/src/sky_gpu.blood` (pure builders/calibration),
  `packages/sky.gpu/src/sky_hdr.blood` (`SkyGpu` runtime), `ground_gpu.blood`
  (`ground_prepare`/`ground_draw_prepared`/`ground_forget`, `HDR_EMISSIVE_GAIN
  3.5` HDR-only window boost), `sky.app/src/{state,main,qa}.blood` (default HDR
  pump, `using_hdr`, HDR layer, `SKY_SKY` switch, `SKY_HDR_BENCH`, QA verbs
  `sky_hdr_ready`/`sky_points`/`sky_lines`/`sky_glare`/`post_bloom`/
  `sky_engine`, `SKY_CAPTURE_YAW`/`PITCH`, QA driver pumps after actions).
- **Fixtures/tests:** `tests/fixtures/phase11/` 7 captures (`hdr_day`,
  `hdr_dusk`, `hdr_night`, `hdr_day_osm`, `hdr_night_osm`, `hdr_sun_glare`,
  `hdr_eclipse`) + `qa_hdr.script` (19/19) + `reference.json` (independent
  Python: exact three-r160 ACES/OETF 36 cases, ground rig→ACES 9 cases,
  DOME_FRAG 8 cases × 9 pixels, uniforms, star formulas) + `gen_reference.py`
  + `NOTES.md`; `tests/ph7_sky_tests.blood` 9 tests (ACES/ground/dome ≤±2/255,
  builders, synthetic Sun bloom energy +43,882 ring units, 4× vs 1× MSAA
  coverage, HDR/legacy switch parity + determinism, phase11 capture hashes).
- **Regenerated evidence:** all 40 prior main-view PNGs via documented
  commands (phase2×2, phase3×1, phase4 HUD×2 + QA×1 + matrix×6, phase5 picker,
  phase6 card + located, phase7×6, phase8×5, phase9×5, phase10×9); 21 static
  terrain/tile PNGs unchanged; **68 PNGs total**; every phase NOTES
  sha256/size table + hash test updated; identities hold (`hdr_day` =
  `phase2/chicago_day` = `phase10/enhanced_day`, etc.). Matrix regenerated
  from an empty dir; second `SKY_QA_MATRIX=1` run 6/6 PASS byte-identical;
  `report.json` unchanged (`fa9081d8…`, 747 B). Legacy day/night hashes
  preserved (`SKY_SKY=legacy`).
- **QA/bench:** `qa_hdr.script` 19/19; phase4 50/50, phase5 16/16, phase6
  18/18 + 18/18, phase7 60/60, phase8 54/54, phase9 34/34, phase10 24/24.
  `SKY_HDR_BENCH=1`: first frame 52.5/25.2/38.4 ms (day/dusk/night, incl.
  Moon decode 15.2/9.8/11.8 ms); steady 2.6/4.8/5.1 ms wall = 378/208/196 fps
  at 1280×880 with OSM fixtures + horizon (GPU scene 0.4–0.6 ms + post
  0.6–0.8 ms steady); table in `BENCH-VIEWS.md`.
- **Counts:** tests **171/171**, selftest 92/92 (×2, no store).
- **Deviations/limits** (full list in `tests/fixtures/phase11/NOTES.md`): Sun
  glow/disc are additive HDR point layers from procedural radial stops (gpu3d
  textured quads are RGBA8 Normal/Screen only); HDR-only window emissive gain
  (2.4 after Phase 3.1; 3.5 in Phase 3) to cross bloom threshold 0.85; Moon
  flat-normal sphere; gpu3d round sprites replace web per-fragment star
  shaders; no AO in Phase 3 (Phase 4 adds it); night ground stays literal-web
  black.

## Wave 7 Phase 4 + 3.1 — SSAO on the HDR pass + look alignment DONE (2026-12-26)

**Phase 4:** gpu3d v0.8.0 SSAO is wired into the HDR whole-scene pass.
`ground_prepass` (`ground_gpu.blood`) depth-prepasses the ground-pass lit
meshes (ground disc, ridges, trees, blocks when terrain; roads + OSM walls/roofs
when OSM; horizon when enabled) via `rt.draw_mesh_depth`; `AoPass.compute(hdr,
cam, Ao::new())` (radius 2.0 m, strength 0.6, bias 0.03 m, 12 samples,
edge_guard) computes half-res AO + bilateral blur and binds it to the HDR
target; every forward ground draw uses `MeshOpts.ao = true` (ambient+hemisphere
only — sun/shadows/emissive untouched; sky/dome/points/Moon unaffected).
`SKY_AO=off` (`sky_gpu.ao_enabled = false`) skips pre-pass/compute/binding and
reproduces the Phase 3 `hdr_day.png`/`hdr_day_osm.png` byte-for-byte (PNG
`52de9fb4…`/`472219f8…`, raw RGBA day `55246680…`). Day OSM probe: 46,160
pixels changed (max channel delta 9/255, rows 472..877; sky rows 0..471
identical); wall base (909,752) (74,93,107)→(68,86,100) luma ratio 0.925 display
(~0.85 linear); ground adjacent (910,754) luma 129.1 vs 2 m away (870,754)
137.7 → 0.937. Night OSM: 43 ambient-carrying window pixels ≤1 byte; night and
eclipse captures unchanged AO on/off. Bench adds 0.2–0.7 ms steady AO GPU
(prepass 0.1–1.7 ms) on the 1280×880 M4.

**Phase 3.1 (vision-driven look):** (1) Milky Way on the HDR path uses the
web's 8,000 points (`MILKY_POINT_COUNT_HDR`; legacy micro3d keeps 3,600) with
two additive sprites per point (core `5.5×`, alpha `0.04`, HDR gain 1.5; wide
halo `12×`, alpha ×0.5) — night band mean luma 9.12→22.68, p90 10.7→61.8, p99
68.2→91.8, frac>80 0.68%→2.99%, reads as a soft smoky band (still discrete
additive discs at dense core; documented limit). QA counts update: dusk
`sky_points 2309→7116`, night `2046→6091`; day/eclipse unchanged (7/11).
(2) Sun outer/mid/inner glow gains 0.9/1.35/2.1→5.8/1.8/2.1 plus a new wide
glare ring gain 3.0 at 1.9× outer glow size (alpha ×0.16) — direct Sun reads
as glare, not a compact moon-like halo; peak (254,254,254), ring 10..40 px sum
2,894,871, no whiteout (52 px ≥250; corner sky (147,179,208)). Eclipse glow is
dimmed by `(1 − cov·0.9)` so the widened halo does not veil the Moon disc
(center luma 98 vs 164 without dim). (3) `HDR_EMISSIVE_GAIN` 3.5→2.4: warm
window pixels 16,711→8,119, max red 245<250 (old 2,356 px ≥250 clipped),
brightest warm core (241,199,131) luma 203.8, bloom halos kept. (4) Eclipse
geometry verified faithful: Sun alt 53.99213°/az 201.32584°, Moon
53.81145°/201.45326°, sep 0.1915°, radii 2.628/2.662 px, offset
(0.7135,1.7128) px, coverage 0.58434, solar `annular=false total=false` — no
positioning bug; the “full bright ring” is bloom/glow around a 2.6 px disc, and
bright day-blue sky is the app's web dim model (`dim = 1 − cov·0.95`, Sun 54°
up), documented. (5) Bottom-left `OSM: … / real horizon …` text is intentional
HUD status, not a defect. Structural limits recorded in phase11 NOTES (hard
ridge seam, cone trees/blocks/vector lines, pastel ACES day sky, literal black
night ground, hard 1–2 px stars).

Evidence: all **47** non-static committed PNGs regenerated (21 static terrain/
picker tiles unchanged; **68 total**), every NOTES sha256/size table + hash test
updated; matrix 6/6 byte-identical (`report.json` unchanged `fa9081d8…`, 747 B).
QA 50/50·16/16·18/18·18/18·60/60·54/54·34/34·24/24·**20/20 phase11**; tests
**174/174** (+3: AO escape-hatch parity, AO/window probes, Milky/Sun/eclipse
probes); selftest **92/92**; `blood check` ok; legacy `SKY_SKY=legacy` day/night
`fabce25f…`/`08eb891e…` preserved. Bench `SKY_HDR_BENCH=1`: first frame
48.4/32.6–39.9/27.0–29.2 ms (day/dusk/night), steady 2.7–5.5 / 8.1–9.9 /
5.9–9.3 ms wall (101–368 fps noisy shared machine), AO GPU 0.2–0.7 ms; table in
`BENCH-VIEWS.md`.

## Wave 7 Phase 5 — HDR look polish DONE (2026-12-26)

Vision-driven polish on the HDR path only (legacy `SKY_SKY=legacy` and
`SKY_AO=off` day parity unchanged):

- **Night window gain `HDR_EMISSIVE_GAIN` 2.4 → 3.0** (`ground_gpu.blood`):
  foreground window halos visibly present (warm mid-tone halo pixels 459 →
  3,651, energy 51k → 300k; distant tower windows get subtle glow) while cores
  stay warm and unclipped (max red 249 < 250, zero r≥250/near-white pixels,
  max warm luma 221.3). 2.9 sat below the bloom-threshold cliff (442 halo px).
- **Milky Way HDR band** (`sky_gpu.blood`): still 8,000 web points, now three
  additive sprites per point — core ×5.5 / alpha 0.011, wide halo ×12 / ×0.5,
  new broadest low-alpha halo **×48 / alpha ×0.20** (coefficient 0.0022) — plus
  contrast compression of alpha and sprite radius toward the visible-band mean
  (`k 0.75 / 0.375`). Night band mean 22.68 → 29.21, p50 10.0 → 17.8, p99
  91.8 → 83.1, frac>80 2.99% → 1.98%, granularity 1.57 → 1.11; vision reads a
  broad diffuse galactic band with feathered wings and soft mottling instead
  of a narrow smoke plume. (Deviation from the suggested ×22 / 0.012–0.02
  layer: that read narrow and pushed band mean to 41; documented in phase11
  NOTES.)
- **Brightest-star HDR glint:** catalog stars with `mag ≤ 2.5` (95 catalog,
  14 inside the north night view) multiply linear HDR colour × 3.5 only;
  fainter stars unchanged. Top-20 star ring (2..9 px) energy 108,651 → 156,436;
  vision: ~8–12 restrained soft halos, tasteful; constellation line alpha
  untouched.
- **Eclipse capture:** new capture-only env `SKY_CAPTURE_FOV=<deg>` writes
  `View.fov_y_deg` directly (bypasses the 20–110° model clamp; app zoom limits
  unchanged; `AppState.capture_fov` + `app_view`). `hdr_eclipse.png` shot at
  `SKY_CAPTURE_FOV=12` → Sun/Moon discs ~40 px (radii 20.25/20.51 px, offset
  5.50/13.19 px), so the faithful 0.1915° offset / coverage 0.58434 partial
  reads as an **asymmetric bright crescent upper-left of a dark Moon disc**,
  not a ring. Eclipse-only glow dimming squared `(1−cov·0.9)²`; eclipse-only
  sky suppression `(1−cov·0.9)²` on stars/Milky Way/planet/comet brightness
  and `line_alpha` (zero local-contrast specks outside 75 px; old speck gone);
  Moon ambient/hemisphere fill × `(1−cov·0.9)`. No stray specks on dimmed
  day-blue sky.
- **Optional far-ground/ridge aerial blend:** evaluated via seam pixel probe
  (sky (193,205,216) → ridge navy (6,15,32) → ground olive (126,134,112));
  **not applied** — would alter web-parity ridge palette or re-introduce the
  documented ground-fog pale sliver; stays a documented structural limit.
- **Evidence:** 19 PNGs regenerated (phase2 night, phase4 hud night + QA
  capture, matrix dusk/night ×1280/1024, phase6 card, phase9 art_night/off/
  orion, phase10 night/OSM/dusk/QA night, phase11 dusk/night/night_osm/eclipse;
  49 other PNGs unchanged, 68 total); every affected NOTES sha/size + hash
  test updated; QA `qa_hdr` 20/20 (sky_points 10222/8697), phase4 50/50,
  phase5 16/16, phase6 18/18+18/18, phase7 60/60, phase8 54/54, phase9 34/34,
  phase10 24/24; tests **175/175** (+1 eclipse suppression test), selftest
  92/92, matrix 6/6 byte-identical, `report.json` unchanged; legacy
  `SKY_SKY=legacy` (`fabce25f…`/`08eb891e…`) and `SKY_AO=off` (`52de9fb4…`)
  byte-identical; day/sun_glare captures unchanged. Bench: see `BENCH-VIEWS.md`.

## Views Stage A — button fixes + viewcard adoption (2026-12-26)

- **Dead buttons fixed** by moving `on_click` to the first statement inside the
  container block (pkg/ui attaches it to the last-declared node otherwise):
  Galaxy Atlas switcher cells (`sw_*`), Milky Way/galaxy presets & LABELS
  remain button nodes, Solar body/moon/comet rows (`brow_*`/`mrow_*`/`crow_*`)
  and the map picker search-result rows (`res_*` in `picker_draw.blood`).
- **Click-routing regression test** `tests/views_click_tests.blood` (4 tests,
  headless `ui.Scene` 1280×880, no GPU/window): every control rect centre and
  corner at Move/Down/Up emits exactly its `sky.hud.Msg` (never empty, never a
  `ViewDown|ViewUp` canvas passthrough), label/callout overlay does not swallow
  clicks (pill over preset / row, marker over LABELS chip), picker result rows
  emit `PickerResultPick(i)`, plus a static lint forbidding `on_click` after a
  closing block brace. Tests **179/179** fresh-copy (`BLOOD_NO_VERDICT_CACHE=1`).
- **Plasma `viewcard` pinned** as submodule `plasma/viewcard` (canonical tag
  **v0.1.1**, commit `47e127f`; v0.1.0 `037fbbe` had `draw_shell` missing the
  right/bottom Fill spacers so the panel aligned bottom-right — fixed upstream
  with a centring assertion + KI-11, then pinned). `sky.views` consumes
  `draw_shell`, `corner`, `close_button`, `panel`, `kv_row`/`section`,
  `segmented`, `chips_row`/`chip`, `click_row`/`click_cell`,
  `layout_callouts`/`draw_callouts`; app keeps canvas/input, switcher
  name/code, copy, info-row data, readout/scale bar and astronomy. Picker/card
  chrome stayed app-side (only the picker row click fix landed).
- **Switcher label fix:** `sw_m83` uses the explicit `short` label `M83` over
  `NGC 5236` so the 88×38 cell is single-line (`switcher_name`). Only the 3
  phase7 galaxy captures changed: `galaxy_m31_observed.png` 529,724 B
  `7374eb411e16…`, `galaxy_m31_face.png` 947,514 B `6f82b5113f07…`,
  `galaxy_ngc4565_edge.png` 391,177 B `96b807c87cc5…` (747 px diff at
  m83 tile 395..439 × 206..237); 3 Milky Way captures, all phase8 solar
  captures and all other committed PNGs stayed byte-identical
  (`diff -rq tests/fixtures` empty in fresh copy after rerunning every QA
  script; 68 PNGs total).
- **Verified fresh copy** (rsync excl. `.blood`/`.git`): `blood check` ok;
  tests **179/179** (4 new); selftest **92/92** ×2 no store; QA 50·16·18·18·
  60·54·34·24·20; matrix 6/6 byte-identical; `SKY_SKY=legacy`
  `fabce25f…`/`08eb891e…` and `SKY_AO=off` day `52de9fb4…` unchanged.

## Views Stage B — animation clocks + showcase migration (2026-12-26)

- **Pins:** `plasma/gpu3d` → **v0.9.0** (`f829397`, `PointOpts.model` +
  `PointOpts.cyl_spin`/`CylSpin`); new submodule `plasma/showcase` →
  **v0.1.0** (`70d2814`, `Pose`/orbit/camera, `Clock`/`SpinParams`/
  `omega_of`/`spin_theta_at`/`cyl_spin_for`/`plaque_model`/`spin_model_at`,
  `WorldLabel`/`ScreenLabel`/`project_labels`/`spin_labels`,
  `PlaqueScene`/`PlaqueCloud`/`PlaqueBaked`/`PlaqueDrawOpts.marker`).
  `sky.gpu`/`sky.views`/`sky.app`/`tests` depend on `showcase` (`allow_ffi`);
  manifests match the showcase gpu3d-symbol consumer rule (KI-10).
- **Migration:** `sky.gpu/pose.blood` now holds only the web `pose_for_galaxy`/
  `pose_for_milky` astronomy presets + scale-bar/format helpers; orbit/wheel/
  camera/projection/label types come from showcase. `sky.gpu/scene.blood`
  adapts `PointSet`+`BakedTextures` to `showcase.PlaqueScene` (`ViewScene`:
  scene + spin profile + Sun-marker cloud index/radius). Milky Way extras are
  split into static ring/spoke (281 pts) and a 5-point Sun marker drawn with
  `PlaqueDrawOpts.marker(idx, spin_model_at(clock, spin, R0))`; dust/stars/
  plaque co-rotate via `cyl_spin_for`/`plaque_model`, labels via
  `spin_labels`. Solar camera/target-offset stays app-side (showcase KI-2);
  orbit/wheel reuse `showcase.wrap_deg`/`WHEEL_FACTOR`.
- **Animation:** `ViewState` gains `spin_myr`, `playing`, `diff_on`,
  `diff_mix`, `solar_speed_ix`; pure `advance(dt)` (dt clamp 0..0.1; galaxy/
  Milky `spin_myr += dt*10` when playing; differential mix eases
  `1 - 0.0015^dt` even paused; solar `jd += dt*6*speed(ix)` with JD_2050→
  JD_1950 modulo wrap + clamp and focused-body camera follow), plus
  `set_playing`/`set_diff`/`set_solar_speed`/`solar_now`/`spin_theta`/
  `solar_advance`/`follow_solar_body`. `apply_tick` advances an open view
  after `Tick(clamped)`; the 33 ms runner tick re-pumps a changed rev.
  Controls: galaxy/milky `LABELS` + `PAUSE` (+ `DIFFERENTIAL` on Milky Way),
  solar `LABELS` + `PAUSE`/`PLAY` + `NOW` + speed segmented `¼×/1×/8×/60×`;
  live epoch readout (`N Myr`; solar `EPOCH JD`). Msgs `ViewSetPlaying`,
  `ViewSetDiff`, `ViewSetSolarSpeed`, `ViewSolarNow`.
- **Tests/QA:** `tests/anim_tests.blood` (7 tests: pattern/ω(R) tables,
  advance/dt/resets/rev discipline/diff smoothing 0.96127, solar 1.5/6/48/360
  d/s + wrap + NOW clamp + focus follow, spin labels, GPU rigid-rotation probe
  vs CPU projection, galaxy T=10 vs t0 + Milky differential vs rigid
  determinism, QA verbs/script, phase12 capture hashes); click tests extended
  for PAUSE/DIFFERENTIAL/PLAY/NOW/speeds; selftest **94/94** (+2 animation
  checks). New QA verbs `view_play`, `view_time`, `view_diff`, `view_speed`,
  `view_now`; expects `view_playing`, `view_diff`, `solar_speed`, `spin_myr`,
  `solar_jd`, `diff_mix`. New `tests/fixtures/phase12/` (`qa_anim.script`
  30/30 + `galaxy_m31_t10.png` `be83083e…`, `milky_diff_t10.png`
  `ff8890c8…`, `solar_1x.png` `35b95954…` + NOTES).
- **Captures:** Stage B regenerated the 6 phase7 + 5 phase8 cards for the new
  visible controls (phase7 new sha `62d033ea…`/`7c127491…`/`0c43189b…`/
  `00803da5…`/`0f559651…`/`b1600c51…`; phase8 `71f03c42…`/`9a0daf1e…`/
  `dc76d68e…`/`ab46fd73…`/`e7474986…`). Pixel diffs vs Stage A are 2,640–4,194
  px (phase7) and 6,145–6,159 px (phase8), from the new controls rows, live
  epoch readout and `showcase` label projection; t=0 scene points unchanged.
  All other committed PNGs (phase2–6, 9–11, matrix,
  HUD) byte-identical. Bench (`SKY_VIEW_BENCH=1`): galaxy 2.3–2.9 ms wall
  (347–434 fps), Milky Way 2.7–3.2 ms (314–365 fps), solar 0.6–1.0 ms
  (1029–1616 fps).
- **Footer copy polish (2026-12-26):** `GALAXY_UNITS`/`MILKY_UNITS` now
  `1 unit = 1 kpc · galactic plane XZ, +Y north · epoch T live (see readout)`
  (was `… epoch T = 0 (snapshot)`) so the info-panel footer no longer
  contradicts the live epoch readout. Regenerated 6 phase7 + 2 phase12
  captures (`solar_1x.png` unchanged); NOTES sha/size tables and
  `p7_views_tests`/`anim_tests` hashes updated; all other PNGs byte-identical.
  Prior hashes: phase7 `a1b93791…`/`2c851c48…`/`a3d45c58…`/`b1f2974c…`/
  `9c29c1b0…`/`3f679b25…`, phase12 `95484bd6…`/`f8dc1a80…`.
- **Deviation/limits:** Milky ring/spoke share the scene `cyl_spin` (showcase
  KI-9 allows one marker override per frame, used by the Sun marker), so the
  spoke shears slightly under DIFFERENTIAL instead of staying static as on
  the web; t=0 identical. 850 ms preset easing and Components toggles remain
  deferred (per the views plan).

## Wave 8 Phase 3a — facade v0.3.0 buildings + phase13 test city DONE (2026-12-26)

The ground pass's hand-rolled OSM wall/roof prisms, single 256² grey
window-grid texture (`facade_texture()`/`window_lights_texture()`) and 6-tint
palette are replaced with **Plasma `facade` v0.3.0** procedural buildings.
Trees stay as the 26 cones and 6 gray boxes until Phase 3b.

- **Pins:** `plasma/gpu3d` → **v0.10.0** (`15f60af`; `MeshOpts.alpha_test/
  alpha_cutoff/double_sided` for Phase 3b, defaults identical; all app mesh
  options use `.default()` so no literal breaks); new submodule
  `plasma/facade` → **v0.3.0** (`10e4c30`, 53 tests, pure deps geom+png);
  `showcase` v0.1.0 and `viewcard` v0.1.1 unchanged. `sky.gpu/package.blood`
  adds `Dep { name: "facade" }` (no FFI/symbol change).
- **Style policy (pure `sky.gpu.osm_building_style`):** tags win first
  (`civic/school/museum/church/cathedral/library/hall` → civic;
  `warehouse/industrial/garage/shed/depot` → warehouse;
  `house/residential/apartments/dwelling` → brick ≤8 m, brick/render tie
  8–20 m by seed parity, render >20 m; `commercial/office/retail/hotel` →
  glass ≥45 m else grid), then unknown/`yes` by height/footprint (glass ≥45 m,
  grid ≥18 m, warehouse ≤6 m & ≥400 m², render >8 m, else brick). Building
  records carry `seed = osm_building_seed(way id)`; per-style variant/wear use
  `facade.pick_variant_wear(style, seed(min way id in that style))` so every
  building of a style shares one uploaded `TexSet` (6-style budget) and the
  choice is deterministic/order-independent. Phase-3 fixture: glass 2, grid 1,
  warehouse 1 (pitched), render 1, civic 1, brick 1 (pitched) — all six styles
  = 36,175,872 B of facade textures (34.5 MiB); phase-13 fixture: brick 6,
  render 3, glass 3, grid 5, warehouse 4, civic 4 (25 buildings).
- **Ground rebuild:** `sky.gpu.ground` builds a `facade.CityMesh` per scene
  (`OsmGround { groups, styles, roads, building_count, wall_tris, roof_tris,
  pitched_tris, extra_tris, road_tris }`; `OsmFacadeGroup` kinds upper/front/
  roof/pitched/extra; `OsmStyleInfo` style/variant/wear/buildings/tris).
  `sky.data.OsmOutcome.Ready` gains `kinds` (Overpass `building` tag per way
  id via `parse_building_kinds`), threaded through `sky.app.state` into
  `ground_pump`/`sky_hdr_pump` as `osm_kinds: [OsmBuildingHint]`.
- **Rendering/upload:** `ground_gpu.ensure_osm` uploads lazily only the used
  style sets (wall 1024² sRGB, wall_lights 512², storefront 256×128 + lights,
  roof/pitched 256²; sRGB + repeat) and releases old groups/textures on
  rebuild; `draw_facade_groups` maps upper→wall+wall_lights, front→storefront
  +lights, roofs→roof × `roof_tone`, pitched→roof_pitched × `roof_tone`,
  extras→`facade.extra_tint(slot)` (no style lookup). Emissive uses the same
  day/dusk/night gating × `HDR_EMISSIVE_GAIN` 3.0; shadows cast+receive and AO
  (`MeshOpts.ao`) include every facade group; aerial pre-light fog unchanged.
- **Counts:** phase-3 fixture 7 buildings → 112 wall, 18 flat+pitched roof tris
  (10 flat + 8 pitched), 26,075 extras, 8 road tris, 1,440 horizon →
  `ground_tris 29,145` (was 3,010). Phase-13 25-building city → 400 wall,
  70 roof (30 flat + 40 pitched), 59,168 extras, 16 road tris →
  `ground_tris 61,146`.
- **Phase 13 fixture + captures:** new `tests/fixtures/phase13/` —
  `gen_city.py` (deterministic synthetic Overpass table), `osm_city.json`
  (25 buildings 8–40 m × 6–28 m footprints, 5–80 m heights, six styles, 4
  roads), `NOTES.md` (provenance, table, style mapping, hashes, commands) and
  four 1280×880 captures `city_day.png`, `city_dusk.png`, `city_night.png`,
  `city_closeup.png` (+ `qa_city.script` 23/23). `sky.data.seed_osm_fixture`
  falls back to `osm_city.json` when `overpass_chicago.json` is absent; phase-3
  fixture/captures are unchanged for older scenes.
- **Changed captures (all recaptured with documented commands):**
  `phase3/chicago_osm_horizon.png` = `phase10/enhanced_day_osm.png` =
  `phase11/hdr_day_osm.png` → `d689dba3…` (632,038 B); `enhanced_night_osm` =
  `hdr_night_osm` → `54bda31a…` (285,789 B); `enhanced_dusk_osm` →
  `7b40e313…` (539,565 B); `enhanced_shadows_osm` → `c769101d…` (622,766 B);
  `phase10/qa_ground_capture.png` → `dbbb6fd0…` (677,861 B). Two non-OSM
  captures drifted only from the gpu3d v0.10.0 shader recompile (proven by an
  A/B build of `bd7b643` + gpu3d v0.10.0): `phase11/hdr_eclipse.png` →
  `05201ae0…` (224 Sun-disc pixels ≤4/255) and `phase9/art_orion.png` →
  `8a8c239b…` (2 corner pixels Δ1). Everything else (phase2, phase4 HUD +
  matrix 6/6, phase5, phase6, phase7, phase8, phase9 others, phase11 others,
  phase12) stayed byte-identical. Reference hashes: `SKY_AO=off` day PNG
  unchanged `52de9fb4…`, day_osm `a33be8c4…`; legacy day/night unchanged
  `fabce25f…`/`08eb891e…`, legacy day_osm `9a40f55e…`.
- **QA/tests:** `qa_ground.script` updated (28/28: adds pitched/extras/styles/
  facade_bytes expects; `ground_tris 29145`), new phase13 `qa_city.script`
  23/23; `qa_hdr` verbs gained `ground_pitched_tris`, `ground_extra_tris`,
  `ground_styles`, `ground_facade_bytes`. Existing QA scripts unchanged and
  passing: phase4 50/50, phase5 16/16, phase6 card 18/18 + locate 18/18,
  phase7 60/60, phase8 54/54, phase9 34/34, phase10 28/28, phase11 20/20,
  phase12 30/30, phase13 23/23; matrix 6/6 byte-identical. `blood test .` →
  **188/188** (187 baseline + new phase13 test; ground/ph7/p3/p4/p6/p7/art
  capture-hash & pixel probes updated); selftest **94/94**; `blood check` ok.
- **Bench (1280×880, release):** ground bench first frame 540 ms (tex 6.0 +
  build 517; facade tile gen/build 511 ms one-time for 6 styles) vs 47.7 ms
  before; steady 30 frames phase-3 fixture day 1.0 ms wall / 0.5 ms GPU
  (night 1.0 / 0.5); phase-13 city day 1.5 / 0.9 ms. Whole-scene HDR bench
  steady day 3.5 ms wall / 1.0 GPU (before 5.2 / 1.8), dusk 9.4 / 3.9 (before
  9.4 / 4.5), night 8.1 / 2.6 (before 12.8 / 6.4); first frame ~570 ms
  (before 33–50 ms) — one-time facade generation/upload, all steady frames
  under 16 ms. `SKY_GROUND_BENCH` steady mode now forces the legacy-sky path
  so the first frame and steady `ground_pump` calls share one GPU context
  (the HDR shared context owns ground handles otherwise).
- **Limits/friction:** facade v0.3.0 known issues (texture-first, flat slots,
  66+ MiB for all variants; KI-7 roof tones) — only used style/variant/wear is
  uploaded; all 6 styles in a scene = 34.5 MiB / ~0.5 s one-time. gpu3d v0.10.0
  README claims "exact v0.9.0 hashes" for its tests, but the app's non-OSM
  eclipse/art captures shifted by tiny rounding (documented above). Trees and
  the 6 stand-in boxes are unchanged (Phase 3b).

## QA / env hooks (all in `sky.app.main`)

| Env | Purpose |
| --- | --- |
| `SKY_QA=selftest` | headless HUD render + 94 named state checks, prints `ok N name` / `FAIL N name: detail` + `selftest: P/P passed`, exit 0/1 (sub-stores isolated per run) |
| `SKY_QA_SCRIPT=<file>` | line-oriented message driver (`msg`/`expect`/`capture`, incl. `picker_*`, `card_*`, Wave-5a/5b `galaxy_*`/`milky_*`/`solar_*`/`view_*`, Stage B `view_play`/`view_time`/`view_diff`/`view_speed`/`view_now` and expects `view_playing`/`view_diff`/`solar_speed`/`spin_myr`/`solar_jd`/`diff_mix`, Wave 7 `sky_hdr_ready`/`sky_points`/`sky_lines`/`sky_glare`/`post_bloom`/`post_ao`/`sky_engine`, and Wave 8 ground verbs `ground_pitched_tris`/`ground_extra_tris`/`ground_styles`/`ground_facade_bytes`; the driver pumps the ground/HDR pass after each action); requires `SKY_STORE_DIR` or `SKY_DATA_FIXTURES` (guard exits 2 otherwise) |
| `SKY_QA_MATRIX=1` | capture/compare the 6-frame golden matrix (`golden` thresholds + `report.json`); optional `SKY_MATRIX_OUT=<dir>`, `SKY_MATRIX_DIR=<dir>` |
| `SKY_GROUND_BENCH=1` | Wave 6b ground-pass bench: first-frame build (incl. shadow depth pass `shadow_pass_ms`) + 30 steady day/night frames (wall/GPU ms, upper-sky CPU, combined fps, `shadow=on/off`) at 1280×880 (`BENCH-VIEWS.md`) |
| `SKY_HDR_BENCH=1` | Wave 7 whole-scene HDR bench: first-frame build (context, targets, dome MSL compile, Moon decode/upload, ground + shadow, AO pass) + 30 steady day/dusk/night frames (wall/GPU ms, scene GPU, prepass/AO GPU, post GPU) at 1280×880 (`BENCH-VIEWS.md`) |
| `SKY_SKY=legacy` | Wave 7 A/B switch: restore the Wave 6b micro3d-sky + RGBA8 ground path (no HDR/post); default HDR. `SKY_GROUND=legacy` only applies in legacy mode |
| `SKY_AO=off` | Wave 7 Phase 4 AO escape hatch: skip `ground_prepass`/`AoPass.compute`/AO binding; byte-identical to Phase 3 (before AO) for day/day_osm renders |
| `SKY_GROUND=legacy` | A/B switch (legacy sky path only): draw the old micro3d ground/ridge/horizon/OSM triangles instead of the gpu3d ground pass |
| `SKY_TERRAIN_TILES=off` | Wave 9 Phase 2b: skip committed `data/assets/terrain_tiles` PNGs and use the runtime `terrain.bake_chunk_material` fallback (byte-identical output) |
| `SKY_ENV=off` | Wave 9 Phase 2b probe: do not `set_env` the analytic dome sky (material v2 env reflections off; glass/terrain A/B) |
| `SKY_A2C=off` | Wave 9 Phase 2b probe: tree cards use binary alpha cutoff instead of hardware alpha-to-coverage |
| `SKY_TRANSLUCENCY=off` | Wave 9 Phase 2b probe: tree card `MeshOpts.translucency = 0` (foliage back-lit transmission A/B) |
| `SKY_NORMAL=off` | Wave 9 Phase 3b probe: skip `wall_normal` normal-map binding on facade groups (normal A/B) |
| `SKY_SHADOWS=off` | Wave 8 Phase 3a probe: force `GroundGpu.shadows_off` (no sun shadow map pass; `shadow=off` in bench) |
| `SKY_SPILL=off` | Wave 8 Phase 3a.2 probe: skip storefront ground light-spill quads (`GroundGpu.spills_off`) |
| `SKY_BLOOM=off` | Wave 6b/HDR probe: skip `PostChain` bloom (raw ACES frame; used for window bloom-pixel A/B) |
| `SKY_FACADE_TILES=off` | Wave 9 Phase 3b probe: skip `data/assets/facade_tiles` PNGs and run the runtime `facade` generators (byte-identical, slower) |
| `SKY_FLORA_TILES=off` | Wave 9 Phase 4b probe: skip `data/assets/flora_tiles` PNGs and run the runtime `flora` generators |
| `SKY_FLORA=legacy4` | Wave 9 Phase 4b A/B: frozen `flora.build_tree_v4` per-tree merged trees (pre-v0.5.1 look) |
| `SKY_FOLIAGE_SHADOW=off` | Wave 9 Phase 4b KI-16 probe: drop shadow reception on leaf cards (translucency A/B; no visible gain → shadows stay on) |
| `SKY_GROUND_COVER=grass\|tufts\|off` | Wave 10 Phase 6: **default `grass`** builds dense grass clumps via `flora.ground_cover_batch_clump` (≤ 400; 221/224 in phase13/phase3 fixtures) + boulders/shrubs/aprons; `tufts`: legacy 228-clump probe; `off`: disable all ground cover |
| `SKY_STREETSCAPE=off` | Wave 10 Phase 6 switch: skip streetscape v0.1.0 scatter/draws/glow (props, cars, crossings, lamp sprites/spills); kerbs + sidewalks stay |
| `SKY_WIND=off` | Wave 10 Phase 6 switch: disable flora `MeshOpts.wind` (flora v0.6.0) |
| `SKY_WIND_T=<s>` | Wave 10 Phase 6 wind clock freeze (captures/bench default 0; live ticks advance `app.wind_live_s`) |
| `SKY_SITE=chicago\|golden` | Wave 10 Phase 5/6 site: Chicago or Golden CO DEM (`tests/fixtures/dem/golden`, z14 16 tiles); `phase16` fixtures use `SKY_SITE=golden SKY_DATA_FIXTURES=tests/fixtures/phase16` |
| `SKY_CAPTURE_EYE_Y=<m>` | Wave 9 Phase 2b.1 capture-only camera eye height (e.g. `2.5`/`3.0`/`8.0`); `SKY_CAPTURE_PITCH` honoured on its own since Wave 8 Phase 3b |
| `SKY_ART_BENCH=1` | Wave 5c ART bench: first-frame lazy decode/upload, 30 cached frames, same-key no-op and 8-azimuth sweep (`BENCH-VIEWS.md`) |
| `SKY_VIEW_BENCH=1` | Wave 5a/5b per-view bench (galaxy m31/m51/ngc1300, Milky Way 4 presets, Solar overview/Earth/comets + bake breakdown): build, median wall/GPU ms and fps at 1098×828 (`BENCH-VIEWS.md`) |
| `SKY_GPU_DIR=<dir>` | root of `data/gpu` (default `data/gpu` or `../data/gpu`) |
| `SKY_HUD=1` | enable the HUD overlay on captures (interactive runs default on; captures default off) |
| `SKY_HUD_PANELS=sky,layers` | open right-column panels on captures (`sky`, `layers`, `all`, `none`) |
| `SKY_HUD_PICKER=1` | Phase-5 HUD look for captures: enabled `PICK ON MAP` button (the legacy caption is removed for all HUD captures in Wave 5a; default off keeps disabled look only) |
| `SKY_TILE_FIXTURES=<dir>` | seed synthetic picker tiles from `<dir>/tiles/<z>/<x>/<y>.png` into the store cache (forces offline) |
| `SKY_SEARCH_FIXTURE=<file>` | seed a recorded Nominatim jsonv2 search body under `geocode.cache_key("Chicago", 5)` (forces offline) |
| `SKY_ALLOW_NETWORK=1` | live-smoke opt-in for `SKY_QA_SCRIPT` only (ignored when `SKY_OFFLINE`/fixture env is set); never used by committed captures/tests |
| `SKY_CARD=<name>` | open a constellation card (e.g. `SKY_CARD=Orion`) before capture/render; lazy WebP decode via `imaging` (ImageIO) |
| `SKY_ART_DIR=<dir>` | constellation card art root override (default `data/art`, else `../data/art` when run from `tests/`) |
| `SKY_IPLOC_FIXTURE=<file>` | Phase-6c `USE MY LOCATION` fixture: parse the recorded ipwho.is JSON body instead of networking (no network; deterministic QA/tests) |
| `SKY_CAPTURE_PNG=<path>` | headless `golden.capture_png` capture; optional `SKY_CAPTURE_JD=<jd>`, `SKY_CAPTURE_SIZE=WxH`, Wave 7 look overrides `SKY_CAPTURE_YAW=<deg>` + `SKY_CAPTURE_PITCH=<deg>`, and Wave 7 Phase 5 capture-only `SKY_CAPTURE_FOV=<deg>` (`View.fov_y_deg`, bypasses model clamp; used for zoomed `hdr_eclipse`) |
| `SKY_BENCH=1` | CPU bench for day/dusk/night frames (`SKY_BENCH_ITERS=<n>`) |
| `SKY_LAYERS=osm,horizon,art,…` | initial layers ON at startup (loads on demand; `art` lazily parses sharp `data/art/art.json` + decodes visible plates) |
| `SKY_DATA_FIXTURES=<dir>` | seed fixture cache from committed Overpass/terrarium files (forces offline); phase-3 dir uses `overpass_chicago.json` + terrain tiles, `tests/fixtures/phase13` uses the synthetic `osm_city.json` (25-building facade test city, no terrain needed for OSM-only captures); fallback order now `overpass_chicago.json` → `osm_city.json` → `golden_osm.json` |
| `SKY_OFFLINE=1` | deny network transport (cache-only) |
| `SKY_STORE_DIR=<dir>` | store/cache/app-support override |
| `SKY_ASSETS_DIR=<dir>` / `SKY_JD=<jd>` | asset dir (default `data/assets`) / interactive start instant |

See `packages/sky.app/README.md` for the full QA section and
`~/.hermes/plans/2026-12-25_142512-wave4-skiesabove-app.md` for the plan and
execution record. `packages/sky.data/README.md` documents the data layer.

## Wave 9 Phase 2b — terrain chunks, draped roads, material v2 (gpu3d v0.12, terrain v0.1)

The flat ground disc, illustrative ridge rings and DEM horizon curtain are
retired. The ground pass now draws `plasma/terrain` v0.1.0's five polar ring
chunks (0.5–2500 m, 64,416 tris, skirts) from pre-baked albedo/normal PNGs in
`data/assets/terrain_tiles/` (10 PNGs, 23,592,960 B decoded; built by
`tools/terrain_bake`, byte-identical to runtime bake), with an app heightfield
(`seed 23`, radial settlement pad 0.05 for r ≤ 320 m ramp to 620 m; height at
origin 0, ±3 m across phase3 footprint samples, hills to ±170 m beyond
500 m). OSM roads are draped via `terrain.drape_road` (lift 0.20 m, 1.2 m
shoulders, 8 m UV tile) with a procedural asphalt/lane-marking texture; trees
and buildings seat on `terrain.height_at`/`terrain_base_y` with slope (≤0.18)
/ road / footprint rules. gpu3d v0.12 adoption: mipmapped `Aniso8` textures
(normal maps linear `srgb=false`), `alpha_to_coverage` on tree cards,
`GpuContext.set_env(EnvSky)` from the dome palette, material v2 roughness /
specular / env_reflect on terrain (0.88/0.04/0.03 + normal map), facade
masonry (0.75/0.06/0.05), glass (0.10/1.0/1.0, metallic 0.5), roads and foliage
translucency 0.28 (default; `SKY_ENV=off` / `SKY_A2C=off` /
`SKY_TRANSLUCENCY=off` are probe A/B switches; `SKY_TERRAIN_TILES=off` forces
the runtime tile bake). Phase 15 fixtures/QA (`qa_terrain.script` 30/30) and
`phase10`/`phase13` QA (41/41, 36/36) pin the terrain/road/tree counters;
all ground-showing captures were regenerated (new sha/size tables in each
phase `NOTES.md`). Bench: HDR steady day 4.1 ms wall / 1.4 GPU, dusk 13.8 /
5.6, night 11.5 / 4.2; first frame 367/338/347 ms (three.js quality targets
preserved < 16 ms). `SKY_TERRAIN=off` was not kept (use the terrain
layer toggle/QA); `SKY_SKY=legacy` still renders the terrain layer.


## Wave 9 Phase 3b — facade v0.4.1 in the app

- `plasma/facade` bumped to **v0.4.1** (`1d7882b`); `data/assets/facade_tiles/`
  re-baked by `tools/facade_bake` to **96 PNGs** (12 sets = 6 styles ×
  deterministic 2-variant pairs × 8 components incl. 512² linear
  `wall_normal`) — raw RGBA8 91,226,112 B (87.0 MiB), PNG 16,687,836 B.
- Per-building variants (`sky.gpu.facade_variant_pair` /
  `facade_building_variant`) within the 2-variant-per-style upload cap; phase3
  fixture 9 sets (72 PNGs, 68,419,584 B), phase13 12 sets, stand-ins 4 sets.
  QA `ground_facade_sets` added (qa_ground 42/42, qa_city 37/37, qa_terrain
  32/32; qa_hdr 20/20 with `ground_tris 177159`).
- Material v2 per group: masonry upper walls get normal-mapped brick relief
  (linear 512² map, mip/Aniso8, strength 1.0) + StyleMaterial masonry params;
  glass upper walls glass_* env reflection; storefront strips storefront_*;
  roofs roof_roughness; gables masonry; extras 0.75/0.05/0.03. Probes: normal
  A/B closeup 188,199 px changed (16.7 %, brick region 30,435 px / 27.2 %,
  max 103.5); env A/B glass tower 15,392 px (22.9 %, mean 8.64, max 95.8).
- Signage: unique tenants, glyph-shaped lit sign lightboxes, lettered hanging
  blade signs; new `tests/fixtures/phase13/city_signs.png` street-level dusk
  capture (1,321,277 B, `df8fffae…`). `HDR_FACADE_UPPER_MULT` 2.90 → 2.40
  (clipping ≤ 250, 70–77 px 0.007 % in phase3 dusk/night; 0 px in phase13).
- Moon day gate: `sky.gpu.moon_render_visible` skips sub-resolution daytime
  Moons (radius < 6 px, no eclipse) — fixes the stray dark speck in
  `phase15/terrain_horizon.png` (root cause: 50 %-lit Moon at alt 31.21° az
  128.45° rendered as a 6-px charcoal disc by the ground fill rig).
- Captures: all OSM/building-showing captures regenerated (phase3, phase10,
  phase11 OSM, phase13 incl. new city_signs, phase15); hashes/sizes in each
  phase NOTES. Bench: HDR steady day 4.5–5.3/1.6–2.0 ms (was 4.1/1.4), dusk
  13.7–13.9/5.9 (13.8/5.6), night 11.7–12.1/4.4 (11.5/4.2); first frame
  444–468 ms (was 367; +72 PNG decodes + uploads). Limits: KI-27 brick-scale
  closeup, scalar roughness only, interior mapping deferred.

## Wave 9 Phase 4b — flora v0.5.1 trees, instanced draws, ground cover, 3b residual fixes

**Pins:** `plasma/flora` **v0.5.1** (`e2a4e74`; was v0.4.0 `9c5d075`) — 47 library
tests. gpu3d v0.12.0, terrain v0.2.0, facade v0.4.1 unchanged.

**Assets:** `tools/flora_bake` re-bakes **22 PNGs** into `data/assets/flora_tiles/`
(9 leaf/ground atlases — broadleaf/maple/conifer/broadleaf_spring 1024² 4×4,
ovate/pine/shrub/maple_spring/ground 512² 2×2 — plus standalone 256²
`atlas_rock`, 6 bark albedo 512×1024 sRGB and 6 bark normal 512×1024 linear
`0.5n+0.5`; 14,549,110 PNG bytes on disk, 47,448,064 B / 45.3 MiB decoded; was
12 PNGs / 18,874,368 B). Upload: atlases sRGB clamped mip Aniso8, bark albedo
sRGB wrap mip, bark normals linear wrap mip.

**Trees → v5.1 growth-model meshes, instanced:** `flora_instance_records` wraps
`flora.export_instance_records` and patches each 20-float record's translation
y to `GROUND_Y + terrain height`; `flora.canonical_tree` bark and
`flora.card_mesh_band` card bands upload raw. Drawn with
`RenderTarget.draw_mesh_instanced` / `ShadowMap.draw_mesh_instanced` /
`RenderTarget.draw_mesh_depth_instanced`, one `InstanceBatch` per
`(species, lod)`: **21 batches / 76 draws** for the 138-tree phase3 scatter
(was ~137 per-tree merged draws / 32 groups / 12 textures), phase13 **19
batches / 73 draws**. Per-tree seed drives yaw/scale/tint/uv_flip through
`TreeInstances`. Material v2 per species from `flora.flora_material(species)`:
translucency 0.22/0.22/0.20/0.20/0.12/0.14/0 (broadleaf/maple/shrub/columnar/
conifer/pine/bare), roughness 0.90–0.94, specular 0.04–0.06, env_reflect
0.01–0.02; bark normals on bark meshes (library `normal_strength` 1.0); cards
use binary alpha cutoff 0.5 (`SKY_A2C=on` probe re-enables A2C — A/B showed
the 4× MSAA A2C turns dense mid/far crowns into a regular screen-door
halftone, so the default stays cutoff). Instanced cards use the library's
calibrated `flora.card_shade_tint` ramp (`card_shade_tint_v5`); the v0.4
`card_shade_tint_lifted` ramp stays for the legacy A/B. Tree tris 422,886
(phase3) / 430,742 (phase13), was 111,693 / 117,971; total drawn tris
556,213 / 617,984.

**A/B vs frozen v0.4 (`SKY_FLORA=legacy4` → `build_tree_v4` merged groups):**
`trees_day` legacy4 `4b51abc83e51951d…` (1,319,704 B) vs v5.1
`971cacd70457df8e…` (1,532,267 B; 269,856 px changed >2 luma, mean 72.3);
`city_day` legacy4 `5d2c9db1689deb8f…` (1,493,767 B) vs v5.1
`640d6cee434c9d59…` (1,650,301 B; 198,863 px, mean 53.9). Vision: v5.1 crowns
are coherent rounded masses with visible boles vs legacy4's stacked clump
lobes, detached crown tips and lollipop far trees (legacy ≈2/5 vs v5.1 ≈4/5;
`trees_day` 3/5 held back by the grass-tuft/card limits). **v5.1 is the
default.** KI-16 A/B (`SKY_FOLIAGE_SHADOW=off`): no visible gain from
unshadowing foliage at 0.22 translucency → keep shadows on.

**Ground cover (`packages/sky.gpu/src/cover.blood`):** instanced grass tufts
(`flora.grass_tuft_mesh`, 6 tris, `ATLAS_GROUND` cutout, cull-none WITHOUT the
double-sided normal flip so the up-biased normals stay up — `double_sided`
negated them on back faces and turned half of every tuft into a near-black
cone; hemi ×1.20, `receive_shadow=false`, cast shadows on; clumped via
`flora.ground_density_at` noise patches, 28 % dry-warm clumps, tint 0.48–0.62
olive, avoiding roads +1.2 m / buildings +1.55 m / trunks 0.95 m / steep
slopes / camera ring): **654 tufts** (phase3) / **658** (phase13). Boulders
(`flora.rock_mesh`, 110 tris, `ATLAS_ROCK`, 0.42–0.86 scale, 0.22 m/scale seat
burial): **11 / 12**. Cover 5,134 / 5,268 tris, 2 draw calls (+ depth/cast),
`cover_ms` 8.6 / 4.5. `SKY_GROUND_COVER=off` disables.

**Building aprons:** `cover.build_aprons` — 0.95 m concrete pavement ring per
OSM building footprint (8 tris each: 56 tris for 7 buildings / 200 for 25),
draped on terrain (+5 cm outer edge), 128² concrete-paver texture, roughness
0.90 / specular 0.04 / env 0.02, drawn after roads before facades (and in the
AO prepass).

**Phase 3b residual fixes (app-side):**
- *Per-face storefront bay offset*: `ground.shift_storefront_bays` shifts the
  ground-floor band `u` by `bays_per_face × face_idx` whole bays (face normals
  +z 0, +x 1, −z 2, −x 3) → closeup front BAKERY/GARAGE/FLORIST vs side
  GARAGE/FLORIST/TAILOR, bay grid preserved (no corner seams).
- *Dusk storefront glass/emissive*: `HDR_FACADE_FRONT_MULT` 0.80 → 0.42
  (effective storefront gain 2.4 → 1.26: dusk warm-bright rows 500..700
  11,637 → 10,516, night 10,577 → 9,014, max R ≤ 250, 0 px ≥ 250) so ground
  floors read as lit rooms/signs, not flat cream slabs; `env_sky_for` adds a
  twilight reflection band (smoothstep(−12..−2°)·(1−smoothstep(4..14°)) × dim:
  horizon +0.55/0.26/0.10, zenith +0.05/0.06/0.095) → shopfront glass reflects
  the twilight glow at dusk; 0 at day (day frames untouched).
- *Kerb / sidewalk strips*: `build_road_texture` 256² → 512² with three U
  bands — kerb 0.3 m (`0.70+`), concrete-paver sidewalk 1.7 m (0.56 m joints),
  carriageway (edge lines u 0.2697–0.2985 / 0.7015–0.7303, centre dash
  u 0.472–0.528 v<0.42); `build_road_mesh` remaps each ribbon's `u` so the
  2.0 m shoulder always occupies the outer quarter of the width.
- *Shadow readability*: `SUN_CLEAR_GAIN` 1.75 → 1.95 (hemi 0.45 / ambient
  0.40 unchanged); `city_day` moved to **16:00 CDT (JD 2461213.375, Sun alt
  47.1° az 259.6°)** — shadowed px 54,505 → **71,376** (6.3 %), shadow/sunlit
  ratio 0.539 (55.5 vs 103.0); 17:45 gave a 235k-px foreground blanket
  (ratio 0.40) — rejected; `trees_day` 09:00 keeps its canopy band
  (54,307 px, ratio 0.378). Lighting probes updated (13:00 lit ground
  134,137,111; 09:00 113,116,95; road 115,114,111; wall 70,75,80).
- *Brick/quoin noise*: `FACADE_NORMAL_STRENGTH` 1.0 → 0.72 (masonry normal
  map at 1.0 over-sharpened brick joints at closeup range).
- *Corbels / plaque*: no app-side change — corbel jitter and the garbled
  address-plaque glyphs are `facade` v0.4.1 library limits (recorded).

**QA / tests / bench:** `qa_ground.script` **48/48** (556,213 / 506,748;
+ tree draws/batches, tufts, rocks, cover tris, pavement tris), `qa_city.script`
**43/43** (617,984 / 514,738), `qa_terrain.script` **32/32** (556,213 / 506,748),
`qa_hdr.script` **20/20** (442,798). Tests **219/219** (`--release`), matrix
6/6. Bench (1280×880 release, OSM+horizon day): ground steady **2.5 ms wall /
1.7 GPU** (was 1.3 / 0.6), first frame 624.6 ms (build 584.8, flora 119.3,
osm 94.5, cover 8.6); phase13 steady 2.2 / 1.5, first 604.7; HDR bench day
steady 6.2 ms wall / 2.3 GPU (was 4.1), 160 fps; dusk 16.4 / 8.0, night
14.1 / 5.5; first frame day 567.7 ms (was 367: +20 flora PNG decodes, 422k
tree tris, cover). Flora GPU textures 42.2 MB (20 PNGs decoded: 12 bark
albedo+normal + 6 leaf atlases + ground + rock), pavement 128² (64 KB).

**Remaining limits:** grass tufts still read as card clumps (warm-olive vs
cooler mottled terrain, no contact decals, repeated cone silhouettes — KI-23);
crown-cutout silhouette aliasing; A2C halftone on dense crowns; mid-LOD tree
tris 3.8× v0.4 for real crown volume; no wind/sway; far LOD has no silhouette
hysteresis; corbels/plaque glyphs in facade v0.4.1; low-sun shadow blankets
too uniform.

## Wave 9 Phase 4b.1 — orchestrator vision fixes (2026-12-27)

Fixes for the 4b vision audit (tufts confetti, unreadable shadows, crushed dusk
walls, far-terrain white/dark cutouts, fused tree crowns, dusk frame over 16 ms):

- **Grass tufts default OFF** (`SKY_GROUND_COVER=tufts` opt-in probe): boulders,
  shrubs and 1.30 m building aprons stay. The probe builds 228 small (0.22–0.34 m)
  olive clumps in near patches (≤13 m, `COVER_TUFT_ACCEPT 0.15` so the cap does
  not fill the back-left quadrant before the view), `receive_shadow = true`.
  Vision still calls the clumps pasted leaflets → default stays off.
- **Dusk/night facade fill + night glass:** `facade_fill_for(day_amt)` adds linear
  `(0.026,0.030,0.042)`×w (+dusk warm) to facade ambient (zero at day → day bytes
  unaffected by the fill), lifting twilight brick/wall luma from near-black to
  legible. Storefront albedo mixes toward dark blue-grey night glass by `1−day_amt`
  (night tint 0.30/0.38/0.54); emissive comes only from `storefront_lights`; the
  glass style's upper emissive is ×0.70. Warm cores day/dusk/night/signs =
  10,088 / 6,627 / 5,636 / 17,878; 0 px ≥250 any channel.
- **city_day at 10:30 CDT** (JD 2461213.145833333): long shadows from the brick
  house and frame-right hero tree cross the foreground lawn — `SKY_SHADOWS=off`
  A/B 103,907 px changed, mean Δ58.2, rows 119–748. Ground albedo contrast
  compressed ×0.58 (`TERRAIN_ALBEDO_CONTRAST`) so the lawn is calm and shadow
  boundaries read. AO widened to 4.2 m / strength 1.0 (ambient+hemi only).
- **Far terrain:** app ring ladder (`app_terrain_ring_specs`) 2048×256 maps for
  rings 3–4 / 32 & 36 rows / 512 far segments → 93,088 tris, 27,262,976 B tiles;
  calm albedo + `TERRAIN_NORMAL_STRENGTH 0.65` / `detail_m 0.40`; ring2–4 cool
  blue-grey tints; haze colour `lum*(0.50,0.56,0.68)` at day rising to
  `(0.88,0.92,1.00)` at dusk/night; fog 90..1200 m (was 260..950 sky-white).
  Vision: no white cutout, no dark muddy silhouette; mild lower-slope smear and a
  moderately blue-grey ridge remain.
- **Trees:** `FLORA_CROWN_SPACING_K 1.02` × combined crown radii (max of per-seed
  and canonical×width_k crown, ×1.10 envelope margin) + crown-vs-building
  clearance + north-corridor exclusion on the near belt (cos > 0.90 shifted).
  112 trees (12/72/28) in phase3, 103 (12/72/19) in phase13; no fused double
  crowns, no giant central tree.
- **Perf:** tufts off (−~1.2 ms), AO only while sun is above horizon + AO prepass
  on near rings/near-LOD trees, shadow casters = near LOD + mid trees within
  `FLORA_SHADOW_TREE_RADIUS_M 150 m` (separate shadow-only instance batches).
  HDR steady 1280×880 day **5.4 ms** / dusk **13.0 ms** / night **11.1 ms**
  (was 7.1 / 16.7 / 14.1); ground pass steady day 2.0 ms / night 1.8 ms;
  first frame day ~840 ms (was 847), dusk 534 ms (was 582), night 542 ms (was 577).
- **Minor:** apron width 0.95 → 1.30 m, wider/stronger paver joints (0.065 / 0.66);
  `qa_terrain` 32/32, `qa_city` 43/43, `qa_ground` 48/48, `qa_hdr` 20/20; tests
  219/219; matrix 6/6; all committed captures regenerated (hashes in each phase
  NOTES.md).
- **Remaining limits:** storefront panes remain flatter than ideal because the
  facade v0.4.1 `storefront_lights` tiles fill panes with a uniform warm gradient
  (per-pane interior variation needs facade v0.5); the probe tufts still read as
  pasted cutouts under vision; far lower slopes still show mild texture stretch.

## Wave 9 Phase 4c — final polish round, app-side only (2026-12-27)

Plasma pins unchanged (gpu3d v0.12.0, terrain v0.2.0, facade v0.4.1, flora
v0.5.1). All fixes app-side in `packages/sky.gpu/src/ground_gpu.blood` and
`ground.blood`:

- **Storefront pane/room mask** (`storefront_pane_process` on each uploaded
  `storefront_lights` 256×128 RGBA strip): 4 sign-aligned bays × 2 cols × 2
  rows = 16 pane cells (`SF_PANE_TOP 28`, `SF_PANE_MID_Y 75`, bottom 122,
  bay 64 px, col 32 px) with deterministic style/variant-seeded factors —
  **9 dim 0.08–0.25 (56.25 %) / 5 medium 0.40–0.70 (31.25 %) / 2 bright
  0.85–1.00 (12.5 %)** — plus vertical interior falloff (0.55 ceiling → 1.0
  by 55 % down → −12 % sill). Sign band rows 0..28 untouched (lightbox
  glyphs preserved). `HDR_FACADE_FRONT_MULT 0.42 → 0.40`,
  `HDR_FACADE_UPPER_MULT 2.40 → 2.00`, glass-style upper emissive ×0.70 →
  ×0.42. A/B `brick_v0_storefront_lights` 16-cell means: pre 47.1 luma
  (std 24.2, CV 0.51) → post **16.0** (std 12.3, CV 0.77, ×1.50 relative
  spread), max cell 39.4 / min 0.3, no byte ≥250.
- **Dusk/night towers:** glass towers dimmer; `city_signs` max RGB
  (245,240,246), **0 px ≥250**, warm-bright 9,208; `city_dusk` 3,781 /
  `city_night` 3,550 (max R 245 / star 248), 0 px ≥250 in all three.
- **Shadow floor:** `HEMI_CLEAR_SCALE 0.45 → 0.58`, `AMBIENT_CLEAR_SCALE
  0.40 → 0.50` (sun 1.95). `city_day` shadow box mean 41.6 vs sunlit 128.3
  (ratio 0.32, p5 24.4 / p95 62.9); `SKY_SHADOWS=off` A/B 114,714 shadowed
  px mean 51.1 vs 120.6 (57.6 % drop, dark<25 4.6 % vs off 0.1 %); `trees_day`
  A/B 31,567 px 54.9 vs 111.1 (50.6 % drop).
- **Reframes:** `city_day` yaw −8° / pitch 12° / FOV 68° / eye 2.5 m at JD
  2461213.145833333 (both buildings + signs unobstructed; diagonal road,
  kerb 3-band and mid-grey sidewalk visible); `city_signs` yaw −30.6° /
  pitch 0° / FOV 36° / eye 3.0 m (fascia + panes + sidewalk/road); `trees_day`
  yaw 8° / pitch 10° / FOV 90° at JD 2461213.25 (hero tree fully in frame,
  shadow anchored at trunk, shop + towers visible). Road texture toned kerb
  0.50 / sidewalk 0.40–0.48 / asphalt 0.088 (measured sidewalk luma 146.6
  = 0.575, asphalt median 59, dashes p95 209).
- **Tests/QA/bench:** tests **220/220** (`--release`,
  `BLOOD_NO_VERDICT_CACHE=1`, fresh copy; + `p4c storefront pane mask` test);
  selftest 94/94 ×2; `qa_city` 43/43, `qa_ground` 48/48, `qa_terrain` 32/32,
  matrix 6/6. HDR bench 1280×880 release OSM+horizon: steady day **5.5 ms**
  wall / 2.2 GPU, dusk **12.8 / 6.5**, night **10.9 / 5.1** (gate day ≤5.5,
  dusk ≤14). All captures regenerated (`phase13/14/15` + dependent day/night
  captures across phases 2–12; hashes in each phase NOTES.md).
- **Remaining limits:** storefront pane variation is a per-cell gain mask
  (no new interior art — facade v0.5 content would add clutter/reflections);
  pane factor grid is 2×2 per bay rather than individual mullion panes;
  night stars still hit R 248 (single-pixel glints; not facade clipping);
  `city_day` right tree still grazes the ornate building roof edge.
