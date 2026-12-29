# Skies Above — app known issues (Wave 13 closeout, v1.4.0)

The authoritative per-wave record is `README.md` (Wave 13 Phase 5 / 4b / 4
sections), `tests/fixtures/phase19/NOTES.md` and the plan's
§Residual limits handed to Wave 14; library KIs live in
`plasma/<lib>/docs/known-issues.md`. Wave 13 is COMPLETE (plan rev 4); the
open items below are Wave 14 seeds.

## Resolved in Phase 4b (were open after Phase 4)

- **Night near windows (black voids):** fixed. Root cause: facade v0.8.0 wall
  albedo carries the window-assembly opening mask in alpha and the HDR scene
  is presented straight-alpha (`present_to_window(..., false)`), so masked
  fragments composited transparent — blacking the painted wall, the glass and
  the emissive on the same fragment. `sky.gpu.wall_alpha_split` now moves the
  opening mask into the wall ORM alpha and near walls cut via
  `alpha_from_orm`; wall albedo alpha is 255 (opaque). `res_night` near crop
  warm-bright px 3 → 978 (ab2a255 baseline 960).
- **Dry biome ground cool-green:** fixed. The golden site loaded the lush root
  terrain tiles (lush set, R−G −11); `ensure_terrain` now selects
  `<tiles>/golden/` when `loc_site == "golden"` and `golden/ring0_albedo.png`
  exists. `golden_day` ground R−G −5.0 → +11.8 DN, `golden_scrub` −15.8 →
  +20.2 DN (target ≥ +8).
- **Window panes #000 cutouts:** resolved at the root (same alpha cause): the
  recessed painted unit now composites and reads dark blue-grey glazing with
  painted mullions/frames (closeup glass crop mean 25–27 DN, sd ~21, 0 px
  ≥ 250). Remaining limit: no glass sheen/env reflection on the painted unit
  (a unit roughness/spec/env boost had no visible effect — reverted); full
  frame Q6 2.5/5, so the ≥ 3 gate is **not met**.
- **Road wear invisible on lanes:** strip UVs were world-anchored (u = x/8,
  v = z/8) so the baked wear masks landed on a world grid instead of the
  lanes. `sky.gpu.road_strip_uvs` re-UVs the draped carriageway strips
  (u = 0.5 + lateral/width, v = arc/32 m) and the app-side bake strengthens
  the wear masks (wheel +28 %, kerb/gutter −30 %, 0.6 m kerb-edge ramp −34 %,
  roughness delta ×1.15). Tile probes pass; in `roads_closeup` the vision
  pass still sees no legible wheel tracks/gutter line (Q5 2.2/5) — the
  tile-level contrast is below a visible threshold at that exposure.

## Open after Phase 4b

- **No doors / entrances:** ground-floor window units only; simple door panels
  are allowed by typology rules but not implemented (noted, not done).
- **Hero tree is a 5 m skeleton:** the ≤ 25 m band hero tree reads sparse
  (Q4 2.5/5); needs denser foliage cards.
- **Sward horizon band:** the 12–26 m sward feather still reads as a card band
  against the horizon in loop/golden views.
- **Road wear subtle / junction apron:** wheel-band contrast is +7.7 DN albedo
  and −0.086 roughness in the tile; at 10 m in daylight it reads only with
  close inspection. Junction and side-street aprons keep world-anchored UVs
  (wear there is periodic, not lane aligned). Kerb has no raised profile /
  gutter geometry (library side).
- **Glass sheen:** resolved in Wave 14B A2.3 — `MeshOpts.pane_sheen`
  (strength 0.8 / power 5.0) adds a Fresnel env-face reflection on the pane
  mask (`orm` alpha; the opening mask moved to `orm_open` for the cut/caster).
  Q7 content legibility is unchanged (sheen is a response, not reflected
  content — RT/planar is 1.6.0 scope).

## KI-37 — golden-ridge pale-blue seam (CLOSED in Wave 14B A2.3)

- **Status: closed.** Root cause (Wave 14 0K): the daytime **constellation-line
  ribbon** tested **and wrote** depth at `LINE_SPHERE_RADIUS` (~1297 m), ahead
  of the 1.6–2.1 km ridge, so the ground pass failed there and the sky dome
  showed through as a pale-blue seam (depth readback 1293.7 m vs 1673 m
  terrain). Fixed by `o.depth_write = false` on the line ribbons
  (`packages/sky.gpu/src/sky_hdr.blood`, gpu3d v0.17.0 `MeshOpts.depth_write`).
- **Proof:** `wave13p3` seam probe on the recaptured
  `tests/fixtures/phase17/golden_day.png` = **0 px** (was 134; guard was
  ≤ 186); the probe now asserts `count == 0`. The 0K spike's
  `SKY_LINES=off` control gave 0 px in the same band (spike-only env hook).
- **Regression guard:** `tests/wave13p3_tests.blood` seam probe + the
  `wave14b_a23` source pin (exactly one `o.depth_write = false`, depth_test
  still on).

## KI-38 — junction-surface near-black trapezoid on `junction_res` (open; layer named in Wave 14B R.4)

- **Status:** isolated, **not fixed** (Wave 14B R.4b). App KI; fix owner is the
  terrain road-network UV path (`plasma/terrain/src/roads_network.blood`,
  v0.8.0 WIP apron UV modes) consumed by the app road-surface assembly.
- **Symptom:** near-black trapezoid on the `junction_res` right/foreground
  approach (96×96 px probe region x 544..640, y 640..736: mean 40.6 DN, p10
  19.8, 25 % of px < 35 DN while the 10 m top-down asphalt reads 47–79 DN).
- **Root cause (toggle table in `tests/fixtures/phase20/NOTES.md` §R.4b):**
  junction polygons sample the road albedo in a **different UV space** than the
  carriageway strips. Strips: `sky.gpu.road_strip_uvs` (`u` across 0..1,
  `v = along/32`). Junction polygons: `terrain.drape_polygon_mesh` →
  `rn_emit_vert` **world UVs `(x/8, z/8)`** (also noted under KI-37's "junction
  aprons keep world-anchored UVs"). Both are appended into one asphalt mesh in
  `packages/sky.gpu/src/roads_net.blood` `build_road_net`, so the junction
  polygon's world-UV phase lands on the albedo's dark range and ends in a hard
  polygon edge. `SKY_JUNCTION=off` removes it (mean 156.7), `SKY_ROADFLAT`
  untextured removes it (223.8), strips-off / wear-off / shadows+AO off /
  normal off / SSR+env off leave it unchanged (≤ 1 DN), and the depth readback
  at the smear is monotonic (no z-fight, no hole).
- **Fix path:** align the junction-surface albedo UV with the strip
  parameterisation (or an apron UV mode) in terrain v0.8.0, then re-bake in
  A2.4; `junction_smear_px` ≤ 10 % of HEAD is the A2.4 gate.

## KI-39 — boot weather stamp (fixed in Wave 14B R.4a)

- **Status:** fixed. `packages/sky.app/src/main.blood` boot passed
  `std.sys.Clock.now() / 1e9` (monotonic nanoseconds from an arbitrary point)
  to `weather_resolve`, so a live boot rejected the fresh obs/forecast and
  resolved `clouds: none (no weather data)`. Now
  `boot_weather_now_s(now_unix_ms())` (epoch seconds), the live-cache rule lives
  in `sky.data.obs_cache_fresh`, the selftest gains `weather_now_epoch_ok`
  (98 checks) and `tests/wave14b_r_tests.blood` pins epoch-vs-monotonic + TTL.
  The live network one-shot was not run (Wave 14B no-network rule).

## KI-40 — `tod_strip` 20:15 mixed radiance/keyed path (open, accepted limit)

- **Status:** open; documented in Wave 14B R.4c. At JD 2461213.552083 (Sun
  +1.4°) the dome runs the Preetham radiance model while the ground terms stay
  keyed v12 (`light_rig_kind=v12`, sun ≈ 0 at +1.4°), so the frame reads
  crushed foreground / flat dusty-pink sky. No one-line fix: it needs the
  global low-sun ground rig (Phase S spike 0S3 evaluates its rig at the same
  JD); if the rig lands the strip is re-made, else it stays an accepted limit.
  Mosaic recipe recorded in `phase20/NOTES.md` (manifest command is `null`).

## KI-41 — glass sheen raises golden-hour hot pixels inside the existing band (accepted, Wave 14B A2.3)

- **Status:** accepted limit (recorded, not fixed). `pane_sheen` (0.8 / 5) adds
  Fresnel env reflection on pane pixels; at golden hour the glass tower already
  carries a hot band, so the sheen adds more px inside it: golden
  `glass_closeup` (JD 2461213.516227) right-band px ≥ 235 **3,750 → 6,767**
  (+3,017, ≈ +3.0k) with peak channel **245 unchanged**; day `glass_closeup`
  hot px **10 → 10**, max **226** (≤ 232), 0 new clipped px. The day gate
  (`hot235 == 0` on the right tower, `max ≤ 232`) is pinned in
  `wave13p3b`; the golden growth is recorded here and in
  `phase20/NOTES.md` §A2.3.
- **Knobs if it ever matters:** `SKY_SHEEN=off`, or lower
  `PANE_SHEEN_STRENGTH` (0.6 halves the growth at −10 % grazing response).

## KI-42 — ORM pane/opening mask split costs +1 MiB per facade style set (accepted, Wave 14B A2.3)

- **Status:** accepted. `orm` now uploads the baked **pane** mask and a second
  512² linear `orm_open` tile carries the outer **opening** mask for the
  near-band `alpha_test` cut and the shadow caster (facade v0.9.0
  `wall_mask_split`/`orm_pane`/`orm_open` contract; app-side
  `wall_alpha_split` keeps the HEAD opening-mask bytes). Memory:
  `facade_tex_bytes` **106,561,536 → 115,998,720** B (9 sets; +1,048,576
  B/set, up to +12 MiB at 12 sets), inside the ≤ 500 MiB base ceiling.
  `png_tiles` is unchanged (11 baked PNG loads/set; the open mask is
  derived, not decoded).

## Facade relief / tone notes (Phase 4 / 4b)

- Relief is intentionally limited to buildings whose centre is **≤ 80 m**;
  the 130 m near diorama radius is not extended. Measured relief tris: res
  8,900 / loop 75,200 / golden 31,500 / ind 0.
- Near walls use `alpha_test` 0.5 with **`alpha_from_orm`** (the opening mask
  lives in the `orm_open` tile alpha — Wave 14B A2.3 moved the baked ORM pane
  mask to `orm` for pane sheen and the outer opening mask to `orm_open` so the
  straight-alpha HDR present composites walls/emissive); the shadow-pass
  caster binds `orm_open` as its albedo to keep sunlight passing through
  windows. Mid/far walls draw opaque; painted window panes (no
  parallax/rooms).
- Scanned substrate/roof tiles composite wear masks (`wear_for`) into wall
  RGB/ORM; legacy `facade_texture_set_wear` parity tests are retired and the
  manifest sha256 pins are the source of truth.
- AC condenser extras are deterministic per building seed / edge / window
  index; no shadow casting from relief/unit meshes (contract).

## Resolved in the Wave 14 hotfix — night playback "flashes of light"

- **Owner report (2026-12-29):** "when moving around in night mode there are
  some weird flashes of light in the app" — a giant gpu3d point sprite (flat
  luma-245 plateau with the `g3d_points_fs` round fade rim). Fixed app-side,
  no plasma edit: the HDR sky-cloud cache key in `sky_hdr.blood` compared the
  exact JD + Sun alt/az, so every playback tick released and re-uploaded the
  star / Milky Way / dust / body point clouds + line meshes (~30×/s); replaced
  handles are now retired and freed only after the frame that replaced them has
  presented (`retire_clouds`/`retire_meshes`, drained after `batch_end` +
  present), the key is quantized (`CLOUD_JD_STEP_DAYS = 1/1440`,
  `CLOUD_SUN_BUCKET_DEG = 0.25`, `CLOUD_COVERAGE_BUCKET = 0.01`), an upload
  failure keeps the previous handles, and `sky_cloud_push` clamps point sizes to
  `SKY_POINT_SIZE_MAX_PX = 1024` with a NaN/Inf/≤0 → 0 guard. Evidence:
  `tests/fixtures/phase20/NOTES.md` §Hotfix, `tests/fixtures/phase20/
  qa_night_play.script` (20 ticks: `sky_cloud_rebuilds` 4 → 5, pre-fix 24;
  `sky_sizes_max` 950.1, `sky_sizes_clamped` 0), `tests/wave14flash_tests.blood`
  (6 tests). All 111 committed captures byte-identical.

## KI-71 — gpu3d point sprites: no size clamp; `PointCloud` release is immediate (open, library side — file at Phase 1)

- **Status:** open; app-side mitigation shipped in the Wave 14 hotfix. No plasma
  edit made (pins stay gpu3d v0.16.0 `a349bbd`). Recorded here so the next gpu3d
  bump carries it as the library's own KI (next free library id after KI-70).
- **Points shader (`g3d_points_vs` in `plasma/gpu3d/src/gpu3d_metal.m`):**
  `float size_px = size * up[0].z;` with no upper clamp and no finite check —
  a garbage per-point `size` attribute (`pts[iid*8 + 7]`) paints a screen-filling
  soft sprite (and a NaN makes the quad degenerate). Library fix: clamp
  `size_px` to a documented device/sane maximum and drop non-finite sizes
  (`size_px != size_px` → 0), independent of caller-side clamps. App guard
  meanwhile: `sky.gpu.SKY_POINT_SIZE_MAX_PX = 1024` +
  `sky_point_size_sanitize` in `sky_cloud_push`.
- **Handle lifetime (`PointCloud.release` → `gpu3d_points_free` in
  `plasma/gpu3d/src/gpu3d_metal.m`):** the `MTLBuffer` is dropped from the
  context's object map immediately — there is no deferred-release helper and no
  tracking of command buffers that reference it, so a consumer that frees a
  cloud between encode and completion reads recycled memory. Contract to add
  (or document explicitly): callers must not release a point cloud (or mesh /
  instance batch) until every command buffer referencing it has completed; a
  library-side retire list keyed on the last batch would remove the trap. App
  meanwhile: `SkyGpu.retire_clouds`/`retire_meshes` freed after `batch_end`
  + `present_to_window`; upload failure keeps the previous handle set.
- **Regression guard:** `tests/wave14flash_tests.blood` (size clamp + NaN table
  + source pins), `tests/fixtures/phase20/qa_night_play.script`
  (`sky_cloud_rebuilds`, `sky_sizes_max`, `sky_sizes_clamped`,
  `sky_retire_pending`, `sky_point_size_cap`).
