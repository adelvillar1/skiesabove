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

## KI-38 — junction-surface near-black trapezoid on `junction_res` (CLOSED in Wave 14B A2.4)

- **Status:** **fixed** (Wave 14B A2.4). Junction polygons now take the
  terrain v0.8.0 per-apron planar UVs: `terrain.apron_uv_mode(
  terrain.ROAD_UV_ROLE_APRON)` (planar-apron, u squeezed 0.15–0.85) +
  `terrain.apron_strip_uvs(junctions[j], positions)` in
  `packages/sky.gpu/src/roads_net.blood` step 2; the old world-UV `p.uvs`
  path stays as the fallback branch. `RoadNetStats.apron_uv_planar` = 112.
- **Measured** (`phase17/junction_res.png` region 544..640 × 640..736, 96×96
  px, before = HEAD):
  - mean luma **40.65 → 46.62** (adjacent strip control 48.01);
  - px < 30 DN **17.80 % → 4.55 %** (control 2.01 %); px < 25 DN
    **13.77 % → 1.32 %** (control 0.35 %); px < 35 DN 24.97 % → 13.91 %;
  - dark-pixel map: HEAD had a contiguous near-black block, A2.4 has **no
    contiguous dark cell** — the remaining tail is aggregate speckle of the
    baked `road_albedo` (p10 36.5 DN in the sampled u band).
- **Gate note:** the plan's `junction_smear_px` (px < 30 DN inside the polygon
  vs a clean top-down control) is **GATE-UNVALIDATED** — no committed clean
  top-down exists; the region probe + adjacent-strip control are recorded in
  `phase20/NOTES.md` §A2.4 and the sheet `phase20/sheets/junction_before_after.png`.
- **History:** isolated in Wave 14B R.4b (strips `road_strip_uvs` vs junction
  world UVs `(x/8, z/8)`); fixed by terrain v0.8.0's apron UV role consumed in
  A2.4. Terrain KIs KI-41..45 (library) accompany the pin.

## KI-43 — hero v10 `Light` crowns read airier than v9; `Full` band unreachable at boot (accepted, Wave 14B A2.4)

- **Status:** accepted / recorded. `build_tree_v10_hero(..., .Light)` (the
  12–25 m level) carries noticeably more sky through the crown than the v9
  two-scale hero (phase11 `hdr_day_osm` near-crown box mean luma 48 → 137.9
  when the box still looked into the crown; `hero_v9_v10.png` sheet). The
  app's hero scatter sits **14–17 m** from the origin, so `hero_level_boot`
  (Full ≤ 12 m) picks **Light for every hero site** at boot; the `Full` mesh
  is covered by tests only. Hysteresis 14 m out / 11 m in is wired
  (`hero_level_step`) for a future scatter/observer move. Knob: change the
  hero ring radius (< 12 m) in `build_flora_layout` if Full should show.
- Probe re-anchors caused: `phase3b_tests` near-foliage box moved to
  (140..220, 640..720), `wave13p3b_tests` `res_goldenhour` horizon-band
  saturation ≥ 0.24 → ≥ 0.22.

## KI-44 — facade kit units: shared 10 MiB atlas, no opening cut, sign emissive capped (accepted, Wave 14B A2.4)

- **Status:** accepted. One shared kit atlas (`data/assets/facade_kits/`,
  albedo 1024² + normal 1024² + ORM 512² + sign emissive 512²) costs
  **+10,485,760 B** (`KIT_TEX_BYTES`) regardless of style count; kit units are
  surface meshes with a 0.30 m reveal and **no opening cut** (facade KI-53);
  `kit_sign` is the only group with the emissive map bound and its gain is
  capped at **0.40** so the night lightbox stays under the 235 DN clip line
  (`0 px ≥ 235`, max luma 227 on `kit_sign_closeup_night.png`); awning uses
  alpha_test 0.5 cutout; all five kit groups are `cast_shadow = false` and
  skipped by the shadow pass. Kit tris: res 1,228 / loop 594 / golden 3,226 /
  ind 158 (≤ 8k gate). `SKY_KIT=off` → procedural fallback.

## KI-45 — kerb clip count is placement-dependent (161,925 app vs 161,726 fixture) (accepted, Wave 14B A2.4)

- **Status:** accepted / documented. `terrain.clip_ribbon_long_edges` (v0.8.0)
  is height-dependent, so the app's `−(ox+vx)` shifted bundle placement yields
  **161,925** kerb tris (`qa_loc` `ground_kerb_tris`) while the unshifted
  `load_loc` fixture in tests builds **161,726** (`wave11p52_tests` pins the
  fixture value, QA pins the app value; sidewalk 79,810 both). Not a defect —
  recorded so a future pin edit does not chase the difference.

## KI-46 — single-shot captures never bake the probe atlas (recorded, Wave 14B A2.4)

- **Status:** recorded (not fixed). `capture_once` calls `pump_ground` once and
  the deferred probe bake (`PROBE_STEP_PER_FRAME 256`) is not started on that
  frame (`probe_steps 0`, `probes 0`, `probes_on == probes_off` byte-identical
  in `SKY_CAPTURE_PNG` mode on chicago_res). QA-script runs pump until
  `probe_atlas_bound` and do bake (A2.3 `qa_light` 921/1024 valid). The A2.4
  `probes_off_on_veg.png` sheet therefore uses a scratch QA script
  (`expect probe_atlas_bound on` + `capture`) rather than a capture command.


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
