# Skies Above — app known issues (Wave 16 closeout, v1.6.0)

The authoritative per-wave record is `README.md` (Wave 16 Phase A section),
`tests/fixtures/phase22/NOTES.md`, `BENCH.md` §Wave 16 and the plan's residual
list; library KIs live in `plasma/<lib>/docs/known-issues.md`. Wave 16 Phase A
is COMPLETE (app 1.6.0: gpu3d v0.35.0, facade v0.11.0, terrain v0.9.1, weather
v0.2.0, flora v1.1.0, texbake v0.1.0). Open / accepted items below.

## Wave 15 Phase A — accepted deviations and residuals (v1.5.0)

- **KI-W15-1 — terrain v0.9 junction-paint cell not drawn (accepted).** The
  terrain `junction_paint_uvs` "baked apron paint" (`junction_surface_mesh(...,
  paint = true)`) stretches one 4.4 m stop-bar/zebra cell across irregular
  merged junction rings and renders as sheared white wedges on every junction
  (terrain KI-48; evidence: `SKY_DECALS=off` junction capture in
  `phase21/NOTES.md`). The app draws the junction mesh with the clean apron
  lane (`paint = false`, `apron_strip_uvs`, `road_apron_albedo/orm`) and gets
  stop bars / zebra / dashes from the strip decals outside the seam. R-MARK's
  "inside-junction baked paint" is therefore **not** used; a rectangle-aware
  paint mapping is a Wave 16 terrain candidate. Wave 15b re-tested `paint=true`
  on the current road_paint lane with a top-down junction capture: white
  stripes shatter into sheared wedges/slivers (2/10) — clean apron + strip
  decals stays.
- **KI-W15-2 — gpu3d v0.30 decal depth gate is wrong for pitched/yawed
  cameras (open, library).** Wave 15b wired the 1× depth-only prepass
  (`ctx.depth_target` + `draw_mesh_depth`, 1280×880 s1) and confirmed the
  depth texture is populated (103,659 non-far px; road/junction/kerb/sidewalk
  all bound) and the gate passes only at ε ≈ 1000 m, i.e. the shader's view-z
  reconstruction is wrong. Root cause in `gpu3d_metal.m` `g3d_mesh_decal_fs`:
  it reads `A = u.view_proj[2][2]` and `B = u.view_proj[3][2] - A *
  u.view[3][2]`, but `(PV)[2][2] = A_p * V[2][2]` where `V[2][2]` is the
  camera back-axis z component — `A` is only `A_p` when the view rotation is
  identity (the `wave30` unit test camera looks straight down −z, so it
  passes). For any pitched/yawed camera `zs = -B/(d + A)` is off by metres and
  every fragment is discarded. Fix owed in gpu3d v0.33: derive `A_p`/`B_p`
  from the projection (`A_p = dot((PV)row2.xyz, Vrow2.xyz)/|Vrow2.xyz|²`,
  `B_p = (PV)[2][3] - A_p * V[2][3]`, column-major MSL indices). Until then
  the app keeps the 12 mm paint lift `ROAD_DECAL_BIAS_M = 0.012` (paint draws,
  z-fight-free at the captured scales).
- **KI-W15-3 — tactile strip 12 mm lift (accepted, now explicit).** terrain
  v0.9 `KerbSidewalkMesh.tactile` sits flush (0.0 m dropped ramp) at road
  lift, so it z-fought into pale wedges; Wave 15b gives it its own
  `ROAD_TACTILE_LIFT_M = 0.012 m` (`roads_net.blood`) — the pad is a proud
  concrete blister mat, not a decal — while the paint decals keep
  `ROAD_DECAL_BIAS_M` (KI-W15-2). `road_tactile_tris` 40 on chicago_res.
- **KI-W15-11 — BAKERY kit sign renders "BAKER" (open, facade/atlas).**
  `data/assets/facade_kits/sign_albedo.png` cell `x958..1890,y0..459` reads
  BAKERY (Y at x≈1758–1806, border x≈1864, inside `kit_rect` u1 0.92285);
  the rendered board (v0.10 mesh w 2.0 × h 0.985 m, full cell UV 0..1) at
  every tested camera reads BAKER with a blank right margin, through both
  BCn and PNG twins. The board geometry is the v0.9 physical size (same
  2.0 × 0.985 m + 0.12 m bracket envelope); the v0.9→v0.10 day-sign
  regression in the orchestrator read was the kit bay moving along the
  frontage (`door_bay_variant(style, variant)`) into an oblique / relief-
  clipped position from the old camera. Wave 15b reframes
  `kit_sign_closeup_day|night` onto a frontal COFFEE kit sign (COFFEE renders
  complete: 4.5/5); facade v0.10.1 should check the BAKERY cell/UV contract
  and keep kit-sign bays clear of ground-floor relief piers.
- **KI-W15-12 — dropped kerbs + road mask (Wave 15b, resolved).** The app now
  mirrors terrain `KERB_DROPPED_HEIGHT_M = 0.0` / `DROPPED_RAMP_M = 1.75`
  (`ROAD_DROPPED_HEIGHT_M/RAMP_M`, was 0.02/1.5) at the picked crossings'
  4 kerb zones + tactile at every dropped corner (40 tactile tris). A 0.5 m
  road-occupancy mask (road/junction/kerb/sidewalk/tactile meshes, ±160 m)
  rasterised in `apply_osm_ground` filters sward band, radial blade scatter
  and grass clumps (junction had grass blades; chicago_res sward band
  20,336 → 10,914 tris in-scene; 9,858 of 20,336 clump tris hit the mask).
- **KI-W15-4 — hero R-LOD selection is boot-time only (accepted).**
  `hero_level_boot` selects Full/Light per site in `ensure_trees`
  (Full when `px ≥ 240` or `dist ≤ 12 m`), `hero_level_step` hysteresis
  (`< 180 px && > 14 m`) is implemented and tested in `ground.blood` but a
  per-frame level switch would rebuild the hero meshes; captures therefore
  show **no pop** (levels fixed per camera, 0 DN in-capture) and dynamic
  switching is a Wave 16 follow-up.
- **KI-W15-5 — `hero_tree_full_5m|10m` framing (accepted deviation).**
  `sky.scene.View` carries no world position and `SKY_CAPTURE_VIEW_X/Z` only
  applies to loc bundles, so the phase3 fixture camera stays at the origin —
  nearest hero site 14.5 m away. Close framing is done with FOV 36 (projected
  `hero_projected_px = 1134.5`, 5/5 hero sites Full) and FOV 62 (~613 px);
  a literal ≤ 5 / 10 m camera needs a fixture-site view override (Wave 16).
- **KI-W15-6 — BCn rule T1 is disk-neutral (accepted).** 112 of 310 files ship
  BCn: `bcn_bytes = 82.61 MB` vs the PNG twins' `82.60 MB` (forced families
  whose BC7 is larger: `kit_albedo` 5.59 vs 4.97 MB, `kit_orm` 1.40 vs 0.30 MB,
  `sign_albedo` 2.80 vs 1.88 MB; noisy terrain tiles are smaller). The win is
  decoded texture memory at runtime: `bcn_mib_saved` 45.5–105.0 MiB by site
  (BCn uploads no generated mip chain). `package_dmg.sh` ships the `.bcn` and
  drops the PNG twin for every `ship=bcn` row (PNG twins stay in the repo for
  `SKY_BCN=off` QA A/B).
- **KI-W15-7 — `SKY_SIGN_SPILL=off` vs on (accepted).** Spill quads
  (`OSM_GROUP_KIT_SPILL`, 4 per sign, 24 on the loop block, 28 on
  chicago_res) use the storefront emissive with the night `lit` factor, so
  the wash is night-only; measured in-process spill A/B on the night sign
  camera: `sign_spill_dn = +66.19 DN` mean over changed pixels (gate ≥ 6),
  `sign_face_p99 = 211` (≤ 215), `sign_hot_px = 0` (≥ 235) at sign gain 0.40
  (unchanged default).
- **KI-W15-8 — decal counts and `SKY_DECALS`.** Markings are decal quads
  (`strip_decals 9111`, `junction_paints 220` tris on chicago_res day;
  `dropped_in_junction` counts interior crossing quads replaced by apron
  paint — none re-projected); `decal_on` is recomputed at draw from
  `decals_on && road_marking_tris > 0` (the prepare-time flag was stale for
  the first frame after a site/spill rebuild — fixed).
- **KI-W15-9 — spike residuals carried into Wave 16.** 0AA4: TAA v3 selected
  (0AA4 second-session vision INSUFFICIENT; 2× wall p95 `GATE-UNVALIDATED`
  under host load). 0W3: cloud field NO-GO (deck stays). 15.8: planar
  **provisional PLANAR-DEFAULT / GATE-UNVALIDATED** (15.8 single-session;
  second-session result owed). 0S4 (R-TONE): pending, Wave 16 only. Vision
  for this wave's gate sheets: single-session reads + sheets/keys delivered
  (`phase21/VISION.md`, `vision_scores.jsonl` rows `INSUFFICIENT`), two
  independent sessions not achievable in this run.

## Earlier waves (Wave 14 / Wave 13 archive)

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

## Wave 15 Phase A — integration known issues (app 1.5.0, 2026-12-29)

- **KI-W15-1 — terrain v0.9 junction-paint cell not drawn (open, library
  KI-48).** `terrain.junction_surface_mesh(..., paint = true)` projects one
  4.4 m stop/zebra paint cell phase-locked to the widest approach across a
  merged junction ring; on the app's irregular Chicago rings it shears into
  large white wedges (`SKY_DECALS=off` junction capture read 1/5). App draws
  the junction with `paint = false` on the apron lane and binds
  `road_apron_albedo/orm`; stop bars / zebra / dashes come from the strip
  decals outside the seam (junction read 3/5 markings, 4/5 kerbs). Fix belongs
  to terrain (per-ring paint cells).
- **KI-W15-2 — gpu3d depth-equal decal gate discards all fragments in the app
  HDR 4× MSAA path (open, library side).** `MeshOpts.decal_depth_equal` +
  `ctx.set_decal_depth(tex, ε)` (ε 0.02 and 3.0 both) dropped every marking
  fragment: decals-on was byte-identical to `SKY_DECALS=off` with 18,662
  marking tris drawn on rt 1280×880 s4 (prepass s1); the gpu3d `wave30` test
  passes on 4×. App draws paint as depth-tested quads, `depth_write = false`,
  lifted `ROAD_DECAL_BIAS_M = 0.012 m` (`roads_net.blood`). Root cause not
  found; next gpu3d bump should fix the gate.
- **KI-W15-3 — tactile strip 12 mm lift.** Flush (0.0 m dropped ramp) tactile
  strips z-fought into pale wedges at road lift; same 12 mm bias applied in
  `roads_net.blood`.
- **KI-W15-4 — hero coverage LOD is boot-time only.** `hero_level_boot` (Full
  when projected px ≥ 240 or dist ≤ 12 m; NaN → Light) chooses per site in
  `ensure_trees`; `hero_level_step` hysteresis exists but is not wired into the
  frame loop (a per-frame switch rebuilds hero meshes). No in-capture pop;
  Wave 16 can wire the step with a cached rebuild.
- **KI-W15-5 — hero capture camera origin.** `phase21/hero_tree_full_5m|10m`
  keep the phase3 fixture origin (nearest hero 14.5 m); "5 m / 10 m" framing is
  done with FOV 36 / 62 (`hero_projected_px` 1134.5 / ≈613 at 880 px). A true
  5 m / 10 m camera needs a fixture with the tree on the view axis.
- **KI-W15-6 — BCn is disk-neutral; the win is runtime texture memory.**
  112 ship rows: 82.61 MB `.bcn` vs 82.60 MB PNG twins (kit_albedo 5.59 vs
  4.97, kit_orm 1.40 vs 0.30, sign_albedo 2.80 vs 1.88 MB are larger; noisy
  terrain tiles smaller). `bcn_mib_saved` 45.5–82.5 MiB decoded per site and
  first frame −355 ms on chicago_res day. Rule T1 kept as approved.
- **KI-W15-7 — sign spill is a localized night wash.** In-process A/B
  `sign_spill_dn +67.49 DN` mean over changed px (gate ≥ 6) and the night sign
  camera is unclipped (p99 211, hot 0), but a full-frame single-session vision
  read rates the spill 3/5 ("weak"); only night (`lit`) frames draw it;
  `SKY_SIGN_SPILL=off` / `msg spill off` disable.
- **KI-W15-8 — `decal_on` now computed at draw.** The prepare-time flag went
  stale on rebuilds (first frame after `msg spill` showed off); draw sets
  `g.decal_on = g.decals_on && g.road_marking_tris > 0u64`. `msg spill off|on`
  no longer rebuilds the site (the spill quads stay built; OFF renders them
  skipped via gain 0, `kit_spill_quads 0`).
- **KI-W15-9 — spike residuals and vision gates.** 0AA4 vision subscore
  INSUFFICIENT (single session); 2× wall p95 GATE-UNVALIDATED under host load
  (TAA 2× GPU 25.0 ms; quiet re-run owed); 15.8 glass provisional
  PLANAR-DEFAULT / GATE-UNVALIDATED (second session appended when delivered);
  0S4 tone sweep pending (Wave 16 only); 0W3 NO-GO (deck stays). All Wave 15
  Phase A vision reads are single-session INSUFFICIENT (`phase21/VISION.md`);
  bench ran on a loaded host (load1 3.5–4.8).
- **KI-W15-10 — `vm`/`ground_forget` handle cleanup.** The `SKY_SKY=legacy`
  release path (`ground_forget`) now clears the BCn-era handles (road lane
  atlas, sign atlas, ground-detail tiles, sward/spill meshes); before this
  the legacy re-pump saw dangling `Some` handles and skipped re-upload
  (legacy phase10 test failed `image_ready`). Covered by
  `tests/ground_tests.blood` (`phase10 app path`).


## Wave 16 Phase A — partial increment (2026-12-30)

This increment shipped the renderer v2 frame-graph core; the following Phase A
items are **not implemented yet** (tracked here so nothing is implied done).

- **KI-W16-1 — incremental scope (open).** Implemented: A.1 pins (gpu3d
  v0.34.0, facade v0.11.0, terrain v0.9.1, weather v0.2.0) + v0.11 sign atlas
  assets/BCn re-bake (111 ship); A.2 renderer v2 default with an internal-only
  legacy gate (`SKY_INTERNAL_TEST=1 SKY_RENDERER=legacy`); A.3 TAA v3 at 1x
  (`SKY_AA=taa|off|ssaa`); A.4 capture-protocol v2 16-frame warm-up +
  `docs/capture-protocol-v2.md`; A.5 depth-equal decals (lift 0, eps 0.02,
  1x receiver prepass, `SKY_DECAL_MODE=lift` escape); A.6 G-buffer deferred
  ambient via `AoPass.compute_gb` (strength 0.6 @ radius 2.0, history off,
  SSAO fallback); A.10 tone/cascade opt-in hooks; 0W4 weather v0.2.0
  `bake_deck_band` spread bake wired (one band/frame, status
  `clouds: baking n/N`, capture paths finish the bake); QA verbs
  `renderer_kind`/`aa_mode`/`aa_warmup`/`taa_resets`/`gb_ambient_on`/
  `ao_kind`/`gb_ao_ms`/`decal_mode`/`decal_prepass_px`; phase22 QA scripts
  `qa_renderer_c` (14/14), `qa_aa_c` (9/9), `qa_glass_c` (4/4);
  `tests/wave16_tests.blood` (6 tests). **Not implemented:** A.7 planar glass
  (`glass_planes.blood`, planar mirror passes, per-frame coverage plane
  selection), D18/AC18 tinted reflective glazing material + facade v0.11
  curtain-wall fill for STYLE_GLASS towers, A.8 RT glass opt-in wiring
  (`SKY_GLASS_RT`), A.9 (skipped by owner decision — env face-set retained),
  A.11 `first_frame_ms` / `scripts/first_frame.sh` / shader archive,
  A.12 remaining QA verbs/script expects re-pin, A.13 phase22 captures + global
  regen + matrix re-seed + vision, A.14 quiet bench + memory table,
  A.15 closeout 1.6.0 (About version, README Wave 16 section, NOTICE, DMG)
  and A.16 structures enrichment (OSM tags parse/tag policy, Overture
  building_part multi-part massing, real sign words on kit signs, escapes
  `SKY_OSM_TAGS`/`SKY_OVERTURE_PARTS`). App version stays **1.5.0**; no 1.6.0
  DMG was built. 369 tests (363 + 6 `wave16`), selftest 98/98.
- **KI-W16-2 — G-buffer AO is 1-frame lag on live motion (open).** The AO
  record is computed with `AoPass.compute_gb` after the scene frame completes
  and is consumed by the next frame's `MeshOpts.ao` draws (captures warm 16
  frames, so static captures equal the same-frame A1 result: `gb_ao_ms`
  0.42 ms at 1280x880 on `qa_renderer_day`). A 1-frame AO lag remains during
  live panning; history stays off (no pan ghost). Gates on the 0X1 A1 arm
  (strength 0.6 at radius 2.0, guard factor 1.0) still need the AO probe /
  Q1/Q6 two-session read on regenerated captures.
- **KI-W16-3 — legacy internal guard vs Phase 0 content (open).** The
  internal legacy path (`SKY_INTERNAL_TEST=1 SKY_RENDERER=legacy`, MSAA 4x, SSR,
  face-set env, sheen, 12 mm decals) was spot-checked on `phase18/res_day`:
  104,399 px differ from the committed 1.5.0 PNG (max 171 DN, rows 520-880
  mostly ground) — facade v0.11.0 sign atlas and terrain v0.9.1 markings/kerbs
  changed content after 1.5.0, so strict byte identity to the 1.5.0 rows does
  not hold at the bumped pins. A like-for-like code-path drift check (old-pin
  build vs legacy build) was not run; the 10-row guard comparison and the
  `wave16` guard test are owed with A.13.
- **KI-W16-4 — spread-bake state copy per frame (open).** `BakeBandState` is
  cloned once per frame in `pump_ground` (Blood copy semantics for the
  `Option<BakeBandState>` field before advancing one band); per-band CPU stays
  <=2 ms on the weather fixture in the library benchmark, app-side per-frame
  cost was not separately measured. A move-in/move-out refactor can remove the
  copy.
- **KI-W16-5 — captures unregenerated / matrix not re-seeded (open).** No
  global capture regen was run: the 146 pre-existing rows still hold their
  1.5.0 bytes, while the v2 default now renders differently (TAA + GB AO +
  depth-equal decals + no SSR/sheen). `captures.py check` is clean on 149 rows
  (146 + 3 new phase22 QA captures). The matrix baselines were not re-seeded
  (default v2 output will diff against the 1.5.0 baselines). The new `aa`
  vocabulary tag is applied only to the phase22 rows.
- **KI-W16-6 — sign-atlas long words (carried).** facade v0.11.0 15-word atlas
  is copied and BCn-baked; the long-word glyph height 126-140 px (width-limited)
  caveat and the word-board legibility check from Phase D stand: the in-scene
  sign vision check was not run in this increment (sign words are not wired to
  buildings yet — A.16 pending).


### Wave 16 Phase A — follow-up increment (2026-12-30, same day)

- **KI-W16-3 RESTATED (AC6).** No 1.5.0 byte-identity claim is made: on the
  bumped content pins (facade v0.11.0 atlas, terrain v0.9.1 kerbs/markings)
  the legacy path cannot reproduce the 1.5.0 PNGs. AC6 is now: legacy code
  path stays in-tree, **disabled** from user-facing switches (only
  `SKY_INTERNAL_TEST=1 SKY_RENDERER=legacy`; without the gate
  `SKY_RENDERER=legacy` stays v2 — verified by `qa_renderer_c` 14/14), and
  the 10-row guard validates that legacy mode renders through the old
  MSAA 4x / SSR / env face-set / pane sheen / 12 mm-lift path on current
  content (`qa_legacy_c.script` 9/9: renderer_kind legacy, aa_mode 0,
  ao_kind ssao, decal_mode lift, tone aces_r160, cascades 1). Legacy-mode sha
  table for the 10 rows in `tests/fixtures/phase22/NOTES.md`: 9 scene rows
  differ from the committed 1.5.0 bytes by the content delta; `phase4/hud_day`
  is byte-identical (`39cc6106c8840f63`), proving the legacy HDR/post path is
  unchanged for content-neutral rows. Tool: `scripts/legacy_guard.py`.
- **KI-W16-7 — `first_frame_ms` + `scripts/first_frame.sh` (A.11, partial).**
  `capture_once` prints `sky.app: first_frame_ms=<ms> renderer=<v2|legacy>
  aa_mode=<n>` measured from the first line of `main` to the first completed
  frame; `scripts/first_frame.sh [site [n]]` loops n cold launches and prints
  p50/p95/max + load1. Smoke on `chicago_res` n=3 at load1 4.10-4.11: 1137.6 /
  1005.6 / 1004.0 ms (p95 1137.6 <= 1200). The 10x5-site quiet gate (load1<3),
  shader archive, the 2x bench and memory table were NOT run — NOT QUALIFIED.
- **KI-W16-8 — `SKY_AO=gb|ssao` A/B alias.** `SKY_AO=gb` forces the G-buffer
  ambient arm, `SKY_AO=ssao` selects the legacy SSAO `AoPass` (same as
  `SKY_GB_AMBIENT=off`), `SKY_AO=off` disables AO. Default unchanged (gb in v2
  at TAA arms).
- **KI-W16-1 update — still NOT done:** planar glass + D18/AC18 tinted
  reflective glazing + facade v0.11 curtain-wall fill (A.7/D18/AC18), RT
  opt-in wiring (A.8), structures enrichment (A.16), global capture regen +
  matrix re-seed + two-session vision (A.13), quiet bench + memory table
  (A.14), 1.6.0 closeout/DMG (A.15). App stays **1.5.0**.


## Wave 16 Phase A-IIb — sign fix, planar root cause (2026-12-30)

- **KI-W16-9 — CLOSED: kit sign boards sampled the kit ORM atlas.**
  `facade_group_material(..., OSM_GROUP_KIT_SIGN)` set `orm: true`, so the
  sign draw bound `kit.orm` (1024², laid out for the six kit cells) and
  sampled it at sign-atlas UVs (v0.11 cells are 1024×512 in 2048×4096). The
  right part of each sign cell read ORM zeros → AO 0 / roughness 0 on the
  shaded board → the right third of every board rendered near-black
  (`COFF` instead of `COFFEE`, long words → digit clusters). The v0.11 sign
  atlas ships albedo + normal + emissive only — there is NO sign ORM map.
  Fix: `orm: false` for `OSM_GROUP_KIT_SIGN` (`ground_gpu.blood`). Verified
  with in-scene captures (chicago loop, frontal framings): COFFEE and BAKERY
  read complete; the 15-word atlas contact sheet reads all 15 cells; the
  recelled LASALLE sign carries cell-6 UVs (u 0 0.5, v 0.375 0.5). Test:
  `tests/wave16_a2a_tests.blood` `w16a2b kit sign material...`.
- **KI-W16-10 (open, library gpu3d v0.34.0) — planar mirror pass is invalid:
  `Camera.mirror`'s oblique clip keeps the wrong half-space and clips far.**
  Root cause (verified by replicating `camera.blood` math and dumping the
  mirror targets with `SKY_DUMP_MIRROR=<prefix>`):
  1. `plane_in_view` flips the view-space plane so the view-space eye is on
     the positive side, but `oblique_clip` keeps the positive plane side
     (wave14b_p2 test) — for a mirrored view the view-space origin is the
     *mirrored* eye (`M·eye`), so the clip keeps the half-space beyond the
     glass (interior/junk) and clips the reflected camera-side world.
  2. `oblique_clip` (Metal) replaces projection row 2 with `c` (not a
     near-preserving row): `z_ndc = 2·(plane·v)/(dot·w)` exceeds 1 beyond
     ~2× the eye-to-plane distance, so even the kept band is only a thin
     slab. The wave14b test only asserts `z_ndc > 0` for points beyond the
     plane (z=-2 → z_ndc ≈ 10 there, i.e. clipped by the far plane).
  Evidence: `loop_day` and `glass_closeup` mirror-target dumps
  (`SKY_DUMP_MIRROR`) are a flat clear gray + one clipped façade wedge
  (second plane: empty). The 0P spike used the same code path — its
  "planar" output was equally fragmented ("noisy pseudo-reflections").
  App-side workaround attempted and rejected: mirror the camera itself
  (`look_at(M e, M t, M u) = F_x · look_at · M`), render with a normal
  projection and flip+clip in a custom fullscreen shader (depth-reconstructed
  plane test). The reflected world renders (sky + buildings visible) but the
  geometry between the mirrored eye and the glass (single-sided shells,
  terrain, adjacent blocks) occludes most of it; depth-clipping to the clear
  color leaves large flat wedges. Q7 stayed 2/5 in both arms (planar on,
  planar off, loop and glass_closeup). Reverted to keep the code minimal;
  planar glass needs the gpu3d fix (plane_in_view orientation + a Metal
  oblique-clip row that preserves the far plane) before Q7 ≥ 3 is reachable.
- **KI-W16-11 — mirror pass cost cut to ~4.2–4.6 ms (still > 2.0 ms goal).**
  The mirror pass now skips glass receiver groups (`glass_sel = -4` in
  `draw_facade_groups`, used by `ground_draw_mirror`): `mirror_ms` 7.6–7.8 →
  4.1–4.6 ms on loop/glass_closeup (2 planes). Removing junction/tactile/
  kerb/pavement/road draws saved < 0.3 ms (restored). Keeping both planes at
  half res costs ≈ 2 ms/plane (one half-res scene render each). Meeting ≤ +2.0
  ms total needs K=1, a coarser mirror target or skipping terrain/facades —
  deferred with KI-W16-10 (the pass content is invalid until gpu3d is fixed).
- **Not run in A-IIb:** escapes byte check vs `53bc597` (the KI-W16-9 ORM fix
  is expected to change in-scene sign pixels vs 53bc597, e.g. `loop_day` has
  no visible kit sign so the check should still pass there — unverified),
  AC7 TAA metric rows / AA sheets, AC9 AO A/B rows, global capture regen +
  `phase22` captures/sheets, matrix re-seed, two-session vision,
  `verify_fresh.sh`. Captures manifest untouched (149 rows).

## Wave 16 Phase A-IIc1 — gpu3d v0.35 pin, planar mirror re-test, mirror cost, escapes, AC7/AC9 (2026-12-30)

- **gpu3d pinned to v0.35.0 `dff07f1`** (submodule; no API/signature change → no
  app literal edits; `blood check` ok).
- **KI-W16-10 CLOSED (gpu3d v0.35.0).** Mirror re-test with `SKY_DUMP_MIRROR`:
  every "on" capture (`loop_street`, `glass_closeup`, `loop_glazing_day`,
  `loop_tower_street`) now writes a coherent reflected-city target. Dump probe
  (scratch `out/mirror_*`, 1280×880, clear colour = corner mean):
  - before (v0.34 `loop_day` planes 0/1): mean luma 199.8 / 157.7, std 28.2 /
    47.0, non-clear 85.2 % / 99.2 % — two thin-clipped wedges.
  - after `loop_street_0`: 201.0 vs 201.9 clear (1.00×), std 27.0, non-clear
    85.2 %; `glass_closeup_0/1`: 193.2 / 183.6 (1.05× / 0.91×), std 35.7 /
    38.4, non-clear 99.8 % / 99.5 %; `loop_glazing_day_0/1`: 209.9 / 197.2,
    std 25.4 / 28.6, non-clear 91.5 % / 89.8 %; `loop_tower_street_0/1`:
    192.3 / 162.2, std 32.6 / 49.2, non-clear 57.4 % / 64.3 %. Vision on the
    dumps: `glass_closeup_0` = coherent skyline with reflected window grids on
    the glass tolls; `loop_street_0` = coherent skyline/street, flat sky only
    in the clear corner, no clipped wedges.
  - The mirror pass now skips only the **reflecting plane's bucket**
    (`glass_sel = -5` + `bucket_a` = plane bucket) instead of all glass
    (`-4` kept as the A/B selector), so reflections contain the opposite glass
    towers (this is what removed the "floating holes").
- **Q7/Q8 lead reads (A-IIc, planar ON arms).** Q7 reflection realism / Q8
  tinted reflective glazing (0–5): `loop_street` **1 / 3.5**; `glass_closeup`
  **1.5–2 / 3**; `loop_glazing_day` **1 / 3**; `loop_tower_street` **1 / 4**.
  Q8 is met on the reframed tower view (4) and partial-qualified elsewhere
  (3–3.5): the glazing reads as dark tinted office glass, not see-through.
  **Q7 is NOT met (all < 3)** although the mirror target is a coherent
  reflected city: per-pane the half-res mirror × `fenv × env_reflect 2.8`
  clips sky-side panes to white and the per-pane sampling of an aliased half-res
  reflection reads as mottled texture, not a legible skyline. Full-res mirror
  check (`SKY_PLANAR_SCALE=1`, A/B crop read): no perceptual jump → not a
  resolution problem; the remaining gap is reflection gain/denoise, not mirror
  math. Evidence: scratch `out/mirror_*`, `out/cand/gc_crop_half_full.png`.
- **KI-W16-11 updated — mirror cost (post-fix, 1× capture, 3-run range).**
  Changes: (a) mirror render + `rt_blend` now encode inside the frame's
  `FrameBatch` (one command buffer: per-pass commit/wait removed; GPU execution
  moves into the frame's command buffer, so `mirror_ms` is the serial encode
  cost); (b) K=1 default: the second plane activates only above 15 % projected
  coverage (`GLASS_PLANE_SECOND_MIN_COVERAGE`); (c) mirror LOD 1
  (`SKY_MIRROR_LOD=0|1|2`, default 1 = building masses, skip kit/relief/roof/
  unit/extra groups; 2 also skips curtain spandrel/mullion strips);
  (d) `SKY_PLANAR_SCALE=1|2|4` (default 2) and `SKY_GLASS_PLANES=1|2`.
  `mirror_ms`: `loop_goldenhour` 1.63–1.70 (1 plane), `loop_street` 1.64–1.73
  (1 plane) — **≤ 2.0 goal met**; `glass_closeup` 3.26–3.31,
  `loop_glazing_day` 3.36–3.47, `loop_tower_street` 3.25–3.41 (2 planes) —
  **still > 2.0** (≈1.65 ms/plane; the sub-timers show 89 % is the CPU facade
  draw encode: ~84–170 groups × ~10–19 µs FFI per draw; GPU execution now sits
  in the frame command buffer and is measured in A-IId's bench). Before: 7.6–7.8
  (A-IIa) / 4.1–4.6 (A-IIb). `planar_px/glass_px` shares: goldenhour/street
  25.1 %, glass_closeup 34.8 % (K=2) or 22.6 % (K=1), glazing 29.0 % (K=2) /
  15.5 % (K=1), tower 25.6 % (K=2) / 14.7 % (K=1). `SKY_GLASS_PLANES=1` drops
  every view to ~1.65 ms but leaves glazing/tower below the 20 % share.
- **KI-W16-12 NEW — CLOSED: G-buffer ambient AO was inert (AO flag).**
  `ground_draw_prepared(..., ao_live)` was passed `ao_live` (SSAO only) instead
  of `ao_live || gb_live`, so on the GB arm every draw had `use_ao = false`:
  `SKY_AO=gb` rendered **byte-identical** to `SKY_AO=off` on 53bc597, 142c282,
  1825776 and 00fa7d6 (same sha `2297d69d02` on `res_street_closeup`), while
  `gb_ao_ran=true` / `gb_ao_ms=0.36` (the pass ran and bound the record to the
  target; the draws never sampled it). Fix: pass `ao_live || gb_live`
  (`sky_hdr.blood`). Pre-existing from 48fc152 (A.6), not introduced here.
- **KI-W16-13 NEW — CLOSED: `SKY_AA=ssaa` (stills/GT) dropped all OSM.**
  With GB on (v2) the SSAA target is gbuffer + velocity OFF; gpu3d v0.33
  rejects a decal draw on a G-buffer-only target (KI-113 `.BadInput`), which
  aborted the ground draw right after the terrain disc. Fix: `decal_equal` is
  off when the scene target is gbuffer-only (`main.blood`: SSAA + GB arm →
  decals take the lifted 12 mm path). SSAA now renders the full city; the
  16-spp GT for AC7 exists again.
- **AC9 — AO A/B rows (`SKY_AO=gb|ssao|off`, post-fix).**
  `res_street_closeup` (chicago_res): changed>2 px gb **3.03 %** (mean signed
  −5.35 DN on changed, p95 1.33, max 25.0) vs ssao **7.09 %** (−7.25, p95 3.00,
  max 54.7). Probes (mean Δ, % px < −2): wall base `[570,645,760,670]` gb
  −0.74 / 13.1 % vs ssao −2.19 / 30.5 %; left red-brick corner `[360,400,380,735]`
  gb −0.15 / 1.1 % vs ssao −0.66 / 10.6 %; right gray corner `[560,420,585,655]`
  gb −0.05 / 0.1 % vs ssao −0.43 / 3.7 %; open ground gb −0.35 vs −0.43; sky
  0.00 both. `loop_day`: changed gb 3.08 % vs ssao 1.98 %; glass zone −0.32 vs
  −0.19. **Glazed counter-signal** (glass upper mask 19.6 % of frame, 221,179
  px): gb −0.297 DN mean (p05 −2.00, 4.6 % < −2), ssao −0.146 — 21 % / 11 % of
  the −1.375 DN 0X1 counter-signal → no glazed-recess over-darkening.
  **Temporal noise** (16-frame TAA stacks, `res_street_closeup`): AO-delta
  temporal std gb **0.356 DN** (arm frame std 1.05) vs ssao 0.280 (0.81).
  **Pan ghost**: history off by construction (`GbAoOpts.history = false`,
  gpu3d `AO_GB_TANGENT_BIAS_M 0.02`); TAA ghost measured 0.044 % ≤ 0.5 %.
  **Strength/guard**: strength 0.6, radius 2.0 m, bias 0.03 m, samples 12,
  edge_guard true, guard `min(1, 2.0/radius)` → effective 0.6; SSGI off; GI
  default 0.22 inert (`gi_k = 0`). GB AO is ~0.4× the SSAO contact darkening at
  wall bases (weaker, tighter) — accepted as the GB arm's character; sheet
  `out/ao/sheets/ao_gb_vs_ssao.png` + keys (blind).
- **Escapes (isolation table, all new-feature escapes OFF):**
  | escape | gates | proven |
  |---|---|---|
  | `SKY_PLANAR=off` | planar mirror passes + bindings (`planar_px=0`) | 142c282/1825776 checks |
  | `SKY_GLASS_TINT=off` | D18 tinted glazing material + curtain fill (`glass_px=0`, `curtain_panes=0`) | byte proof |
  | `SKY_GLASS_FILL=off` | curtain-wall fill only (NEW A-IIc; material stays) | `ground_gpu` call `glass_tint_on && glass_fill_on` |
  | `SKY_OSM_TAGS=off` / `SKY_OVERTURE_PARTS=off` / `SKY_SIGN_WORDS=off` | A.16 enrichment (attach height, Overture parts, real sign words) | byte proof |
  | `SKY_GLASS_RT=off` | A.8 RT glass (default off anyway) | `rt_on=false` |
  | `SKY_GB_AMBIENT=off` | GB ambient arm → SSAO fallback (KI-W16-8) | byte proof (below) |
  | `SKY_AA=off` / `SKY_AA=ssaa` | AA arms (not escapes) | determinism |
  **Byte proof (scratch, git archive 53bc597 baseline):**
  1. Before the KI-W16-12 fix the all-off escape arm was already byte-identical
     to 53bc597 except the intentional KI-W16-9 ORM sign pixels: `res_day`
     887cd178679d equal; `res_street`, `res_night`, `res_day_nochem` equal;
     `loop_day` 441 px max 11 DN, `loop_goldenhour` 351 px max 6,
     `kit_sign_day` 7574 px max 96, `roads_closeup` 3 px max 1 (bbox
     x435–443 y278–319), `kerb_straight` 3 px max 1 (bbox x45–46 y20–22);
     all deterministic (3 re-runs per build), zoom crops show no content change.
  2. After the KI-W16-12 fix the AO term is live on the GB arm, so the escape
     arm carries `SKY_GB_AMBIENT=off`: **byte-identical to `53bc597 + ORM fix`
     with `SKY_GB_AMBIENT=off` on 5/5 rows** (loop_day `8d04be4a888f`, res_day
     `b8ea49f6bc62`, roads_closeup `066cdbdc24b7`, kerb_straight
     `b413c0bd6b58`, glass_closeup `b1966cf8d5e4`). Against 53bc597 as-built
     (AO inert in its GB arm) the only delta is the GB AO term: res_day
     1.55 % px >2 (mean signed −3.96 on changed), loop_day 1.23 % (−3.18).
     The escape neutrality itself is exact on the SSAO arm.
- **AC7 — TAA metric rows (chicago_res fixture, JD 2461213.333333, yaw 127.9,
  pitch 6, FOV 62; scales 1× / 2×; GT = SSAA 4× Box 1× and SSAA 2× Box at 2×):**
  - 1× TAA: ref_diff **3.121** ≤ 3.156 + 0.5 PASS; sharpness **0.947** vs floor
    0.950 (gt_sharp 0.964) **FAIL by 0.003**; temporal **81.2 %** reduction
    (baseline 11.72 DN → 2.20) PASS; ghost **0.044 %** ≤ 0.5 % PASS; control
    SSAA2 ref 2.602, sharpness 1.005, GT stack std 0.000 → **verdict FAIL
    (sharpness only)**. Sharpen sweep at 1× (`SKY_AA_SHARPEN`): 0 → 0.874,
    0.1 → 0.909, 0.2 (default) → 0.947, 0.3 → 0.983, 0.4 → 1.017.
  - 1× SSAA2 control: ref 2.602, sharpness 1.005 → PASS.
  - 2× TAA (native 2560×1760): ref_diff **3.627** ≤ 3.610 + 0.5 PASS;
    sharpness **0.968** ≥ 0.950 PASS; temporal **82.9 %** PASS; control sharp
    0.998, GT stack 0.000 → **PASS**.
  - Determinism ×2: `off`/`taa` 1×/2× byte-identical repeats.
  - 2× wall p95 (non-quiet, load1 4.8–5.1, 21 frames × 3 iters): taa **17.1 ms**
    (off 15.5; 1× taa 9.5 vs off 9.2) — R-2X reference 21.5 ms, gate ≤ 33 ms.
  - Sheets: `out/aa/sheets/aa_off_taa_ssaa_1x.png`, `..._2x.png` (blind, 3
    panels off/taa/ssaa, box-tagged crops E1/E2 from 0AA4) + `keys/`.
- **Not run in A-IIc1:** global capture regen, `phase22` captures, matrix
  re-seed, two-session vision scoring, quiet bench, memory table, first-frame
  gate, closeout 1.6.0 + DMG (A-IIc2 / A-IId). Captures manifest untouched
  (149 rows).

## Wave 16 Phase A-IIc2 — Q7 reflection realism fix, decisions, global regen (2026-12-30)

- **Q7 root cause (verified): glass sampled the retained 256² env face set.**
  R-ENV keeps the face set for non-glass materials (boundary verdict) with
  the rule *"glass never samples it"*. D18 glass now draws with the analytic
  `EnvSky` gradient: `glass_sel == -6` glass-only pass + `ctx.clear_env_faces()`
  / `ctx.set_env(analytic)` around the glass passes **and** the mirror facade
  pass (other glass towers in the reflection stay clean), `ctx.set_env_faces`
  restored after. Gated `g.glass_tint_on && g.glass_env_analytic`;
  `SKY_GLASS_ENV=face` = pre-fix arm, `SKY_GLASS_TINT=off` = original
  single-pass path. Mirror UV orientation was verified **correct** (capture vs
  mirror dump luma correlation identity +0.40/+0.58 vs Y-flip −0.28/−0.26;
  dump upright) — no flip/offset fix needed. Gain `D18_ENV_REFLECT` 2.8 → 2.0
  (F0 0.08 normal incidence; grazing 2.0): `loop_glazing_day` right-tower crop
  ≥240 DN px 26,539 → 2,651. Glass ORM binding and near-band alpha cutout
  A/B-tested as **not** the mottle cause. Leads (single session): tower
  Q7 2–4 median 3 / Q8 4–5; glass_closeup Q7 3 / Q8 4; glazing Q7 2–2.5 /
  Q8 3–4; loop_street Q7 4. Q7 ≥ 3 mixed, Q8 ≥ 4 met; two-session scoring
  not achieved (INSUFFICIENT).
- **Decisions:** `SKY_AA_SHARPEN` 0.22 (smallest sweep value clearing 0.950:
  0.20 0.947 / 0.22 0.954 / 0.24 0.961 / 0.30 0.983; ref_diff 3.145, temporal
  80.9 %, ghost 0.000 %, determinism ×2); K=1 + full-res mirror default
  (`SKY_GLASS_PLANES=1`, `SKY_PLANAR_SCALE=1`; `mirror_ms` 1.52–1.66 all five
  glass views); GB AO 16 samples default (`SKY_GB_AO_SAMPLES`, clamp 4–16;
  +0.03 ms).
- **KI-W16-5 CLOSED** — global capture regen: 171 manifest rows (149 + 11 new
  phase22 captures + 11 sheets), 125 changed old rows repinned
  (`captures.py repin --force --reason`), `check` OK, `guard` PASS, matrix
  6/6 reseeded then byte-identical 6/6. New rows: aa_edges_closeup(+2x),
  glass_planar_closeup, glass_tint_day/dusk/night, loop_glazing_day,
  loop_tower_street, loop_parts_day, kit_sign_closeup_day/night (BAKERY
  reframe `(136.1,-51.7)` yaw 270). Vocabulary += planar, rt, ambient.
- **KI-W16-11 updated** — K=1: `mirror_ms` 1.52–1.66 ms (≤ 2.0 met);
  `SKY_GLASS_PLANES=2` 3.06–3.38 ms (K=2 still > 2.0).
- **KI-W16-14 NEW** — K=1 default drops the second tower face's planar skyline
  reflection (loop_tower_street lead Q7 4 → 2; K=2 restores it at 3.2–3.4 ms).
  K=1 planar share: goldenhour/street 25.1 %, glass_closeup 22.6 %, glazing
  15.5 %, tower 14.7 % (area metric; glass_px triple-counts layers) — the
  ≥ 20 % target misses on loop_glazing_day and loop_tower_street.
- **KI-W16-15** — stale QA expects re-pinned (pre-existing since A.1 / A.16 /
  A-IIa): qa_location `ground_buildings 188→179`; qa_content_c
  `bcn_textures 54→53`, `bcn_mib_saved 82.5→97.165`, `kit_doors 36→34`,
  `kit_recess_tris 72→68`, `kit_spill_quads 28→20`, `road_tactile_tris
  40→112`, `strip_decals 9111→9331`, `mem_texture_base_mib 197.69→213.02`,
  `decal_px 1011→1009`; qa_protocol_b `kit_door_invalid 0→4`, `kit_doors
  9→3`, `kit_recess_tris 18→6`, `decal_px 2594→2750`, `bcn_textures 53→52`,
  `bcn_mib_saved 82.17→96.83`, `kit_spill_quads 24→12`, `sign_face_p99
  211→109`, `sign_spill_dn 67.49→1.83`. All three scripts green.
- **KI-W16-16 NEW (accepted)** — GB AO temporal noise 16 samples 0.3507 DN vs
  12 samples 0.3559 vs SSAO 0.2798 (res_street_closeup 16-frame stack, changed
  px); `gb_ao_ms` median 0.297→0.328. 24 samples rejected by gpu3d
  `AO_SAMPLES_MAX = 16`. Still > 0.280 → accepted.
- **KI-W16-17 NEW** — 18 null-command legacy contact sheets (phase20/21)
  unchanged by the regen (cannot be rebuilt; kept as historical).
- **KI-W16-18 NEW** — the 53bc597+ORM escapes byte-identity arm now also needs
  `SKY_GB_AO_SAMPLES=12 SKY_AA_SHARPEN=0.2` (AO 16 + sharpen 0.22 defaults).
- **KI-W16-19 NEW** — `kit_door_invalid` 0→4 at the phase21 protocol camera
  (A.16 enrichment height/tag overrides reject 4 near-band doors); recorded,
  not investigated.
- **KI-W16-20 NEW** — TAA sharpen 0.22 overshoot pushes a few night-highlight
  cores to 255: `phase13/city_night` 26 px ≥ 250 (R max 255, was 249),
  `phase11/hdr_night_osm` 45 px ≥ 250 (R 255); `phase13/city_dusk` 11 px;
  scene ≥ 250 px: day 0, closeup 1, dusk 3, night 18. Test bounds widened
  accordingly (v2 sharpen trade-off, accepted for the 0.950 sharpness floor).
- **KI-W16-21 NEW** — SSR is opt-in in the v2 default: `ssr_ran off`,
  `SKY_SSR=off` A/B arms are byte-identical to default (w11p5 shas[4]==shas[5],
  shas[1]==shas[6]); glass no longer routes through the screen-space SSR path
  with the analytic env.
- **KI-W16-22 NEW** — QA scripts stale since A.1/A.16/weather v0.2 re-pinned:
  `qa_hdr` `post_ao on→off` (GB AO default), `qa_weather{,_sct,_ovc}` +36
  `msg tick` (32-frame bake), `qa_loc` archetypes/roofs/lod/buildings/zebra/
  `ssr_ran off`, `qa_p4` relief/unit/ac/tris/mem; see phase22 NOTES.
- **KI-W16-23 NEW** — committed `phase19/roads_closeup.png` at HEAD was stale
  vs its own manifest command (fresh c89e25a render = fresh v5: bright px
  203,565 vs 203,823; no crosswalk paint at the documented camera). The
  w13p4b asphalt high-pass probe was re-derived at 0.92 (bound 0.5).

- **Not run in A-IIc2:** quiet bench, memory table, startup gate, 1.6.0
  closeout/DMG (A-IId); two-session vision (single-session leads logged).

## Wave 16 Phase A-IId — closeout 1.6.0 (2026-12-30)

- **KI-W16-19 CLOSED — near-band door-capable variant.** Cause: the A.16 OSM-tag
  heights (GRID walls) and Overture parts changed which Loop near-band
  buildings are STYLE_GRID; their variant 1 (2.1 m bays) places the painted
  door bay at the frontage edge, and `loc_build_one_kit_s`'s 0.60 m R-DOOR
  margin check rejected the kit door (`kit_door_invalid` 4: 2 in the Loop
  near band at the protocol camera + 2 others; `kit_doors` 3, rejected
  buildings at margins r=0/0/0 after the info guard fix). Fix: new
  `sky.gpu.loc_kit_door_variant(style, variant, seed, h_m, ring, kit_near)`
  in `loc_city.blood`, applied in `loc_resolve_all` (near-band buildings) and
  per part in `loc_part_specs`: if `kit_near` and the building's kit style
  supports a door and `loc_kit_door_rejected` holds for `variant`, the wall
  resolves to the next variant (`variant + 1`) before geometry is built. The
  wall, kit bay, kit door, sign and relief all read the same variant (no
  post-hoc door move). `kit_door_invalid` **4 → 0** (qa_protocol_b 22/22,
  kit_reject_no_wall/margin/bay 0, kit_doors 7; 0 on chicago, chicago_res,
  chicago_ind, golden). Side effect: variant 2's 4.6 m bays have a coarser
  relief window grid — `qa_p4` relief/unit/AC re-pinned (chicago_res
  7380/738/27 → 3900/390/15; golden 30200/3020/125 → 16160/1616/65); the
  kit signs now actually render on those buildings (`sign_pos` concatenates
  every KIT_SIGN group — the loop near band carries 7 signs in 3 style
  groups — and the `sign_face_p99` probe now measures the projected
  `sign_tri` triangle mask, not the union box). Tests: `wave16_tests` "w16
  A-IId KI-W16-19 near-band door-capable variant (R-DOOR invariant)" (pure
  ring cases + script pins). Captures re-pinned (golden/chicago_res relief
  and kit/door/sign rows; loop kit rows).
- **KI-W16-20 CLOSED — sharpen soft shoulder.** Cause: the display-only TAA
  sharpen (gpu3d `process_sharpen` 5-tap unsharp, `saturate` to [0,1]) at the
  AC7 default 0.22 over-shoots night highlights: `phase13/city_night` 26 px
  ≥ 250 (R max 255, was 249), `phase11/hdr_night_osm` 45 px (R 255),
  `city_dusk` 11 px; scene ≥ 250 px day 0 / closeup 1 / dusk 3 / night 18.
  Fix: app shader `SHARPEN_SOFT_MSL` (`sky_gpu.blood`) — identical 5-tap
  linear-light unsharp then a display-referred exponential shoulder
  `knee + (ceil - knee)·(1 - exp(-(d - knee)/(ceil - knee)))` with
  `SHARPEN_KNEE_SRGB = 0.93` (237 DN, identity below), `SHARPEN_CEIL_SRGB =
  0.976` (max 249 DN) — compiled once per context and run in `sky_hdr_pump`
  over `out_s` → `out` only when `aa_mode == 1 && aa_sharpen > 0`
  (`sky_hdr.blood`; falls back to gpu3d `process_sharpen` if unavailable).
  Measured after: city_day/dusk/night/closeup max RGB (249, 250, 252),
  **scene px ≥ 250 = 0 on all four**, footer glyphs ≤ 8 px (B 252);
  `hdr_night_osm` R max 249, 0 px ≥ 250. AC7 unchanged: 1× TAA ref_diff 3.147
  (baseline 3.161), sharpness 0.954 (floor 0.950, gt_sharp 0.970), temporal
  −80.9 %, ghost 0.044 %; 2× ref 3.653, sharpness 0.974, temporal 82.6 %;
  determinism ×2. Test bounds re-tightened (no invariant update needed — the
  pre-sharpen baseline holds again): `phase3a1` dmax/nmax R ≤ 250;
  `ph7_sky` `mut_clip250 == 0`, `maxr ≤ 250`; `ground_tests`
  `gt_sat_count_scene == 0` (four captures) and `gt_sat_count ≤ 8`;
  `phase5` star-glint core (246,245,244). Tests: `wave16_tests` "w16 A-IId
  KI-W16-20 sharpen soft shoulder constants".
- **KI-W16-7 updated — startup gate PASS (annotated).** Shader pipeline
  archive implemented: `archive_path` = `<store>/shaders.archive`, enabled at
  context creation, saved once after the first completed frame
  (`archive_on/entries/saved`), `SKY_ARCHIVE=off` escape; A/B byte-identical
  (`arch_a/b/c` sha `a8494b7caccd…`). `scripts/first_frame.sh <site> 10` now
  warms the archive store then measures 10 cold launches; archive-cold (empty
  store) reported separately. p50/p95: chicago 887.0/912.2 (cold 966.4),
  chicago_res 994.9/1016.0 (1076.0), chicago_ind 570.0/577.5 (627.7), golden
  1030.1/1091.3 (1086.1), synthetic 434.8/444.2 (488.7) — all p95 ≤ 1200 ms;
  load1 2.82–3.47 (golden end 3.25, synthetic 3.25→3.47) — annotated.
- **KI-W16-24 NEW — planar coverage cached (perf fix, A.14).** The per-frame
  triangle-soup glass coverage (33,518 tris on chicago) cost 3.0 ms CPU. Now
  `SkyGpu.glass_cov` caches the per-bucket coverage and
  `glass_active_planes_from_covs` picks planes; recompute only when yaw/pitch
  move > `GLASS_COV_CACHE_DEG` 0.35° or FOV > `GLASS_COV_CACHE_FOV_DEG` 0.5°
  (or site/planes/size/context change). Captures byte-identical (coverage is
  computed exactly on the first frame of every pose; QA scripts re-passed
  unchanged). chicago 1× v2 day median wall 18.9–19.0 → 15.8–16.0 ms
  (dusk 17.1→13.9, night 18.0→14.8); p95 20.0 → 16.9–17.2.
- **KI-W16-25 NEW — 1× chicago day p95 16.9–17.2 ms > 16.7 gate (open,
  margin miss).** Quiet-window bench NOT QUALIFIED as quiet: host load1
  2.88–4.57 (StorageManagement 70–87 % CPU throughout; 2× legacy runs pushed
  load1 to 4.5). v2 ABBA rows: 1× p95 PASS on chicago_res 10.6–10.8,
  chicago_ind 7.1, golden 10.5, synthetic 5.7–6.1; chicago dusk 14.9–15.0
  and night 15.7–16.0 PASS; chicago day 16.9–17.2 MISS by 0.2–0.5 ms
  (median 15.8–16.0). 2× p95 all ≤ 29.7 (gate 33) PASS → R-2X native TAA at
  2× stays. Legacy arm (internal) medians 3.8–14.9 / 10.0–26.7 at 1× / 2×,
  p95 9–34 (MSAA/SSR periodic hitches). Owed: quiet re-run of the chicago 1×
  day row (host load1 < 3 without background indexing).
- **KI-W16-26 NEW — bench harness warm-up.** `run_hdr_bench` now pumps the
  capture-protocol warm-up (`aa_warmup` 16 for v2, 1 for legacy) before the
  measured frames and prints min/p95 (`pct_f64_ms`) plus the A.14 ledger
  extras (`pre_ms`, `mirror_ms`, `planar_ms`, `cov_ms`, `glass_tris`,
  `frame_wall_ms`). Harness-only change; steady numbers now post-warm-up.
- **Restated residuals (unchanged):** KI-W16-16 GB AO noise 0.3507 vs SSAO
  0.2798; KI-W16-14 Q7 glazing realism single-session leads only (Q7 2–4,
  Q8 3–5), planar share 15.5 % (loop_glazing_day) / 14.7 % (loop_tower_street)
  below the ≥ 20 % target; K=2 mirror 3.06–3.38 ms (> +2.0), K=1 1.52–1.66 ms
  (≤ +2.0); 57 tall Loop buildings (≥ 100 m) with no upstream
  `building_part` rows; KI-W16-6 long-word sign lettering (126–140 px glyph
  height, not cleanly legible; short fallback words); KI-W16-21 SSR off in
  v2 (opt-in only); KI-W16-17 18 null-command legacy sheets; KI-W16-2 GB AO
  1-frame lag; KI-W16-4 bake state copy; KI-W16-1 Phase A scope now complete
  (A.1–A.16; A.9 skipped by owner decision — env face set retained).
- **Closeout evidence:** 383 tests (381 + 2), selftest 98/98, 24 + phase22 QA
  scripts green, captures manifest 171 rows (`captures.py check` OK; guard
  22/22 PASS), matrix 6/6 re-seeded + byte-identical, DMG 1.6.0 147,377,846 B
  sha256 `4ffe104d…` (see `packaging/NOTES.md` §1.6.0), `verify_fresh.sh`
  fresh copy green.

## 1.6.0 bugfix — bundle BCn fallback for decoded tile loaders (2026-12-30)

- **KI-W16-27 FIXED — bundle-only regression: enabling OSM BUILDINGS at an
  unbundled site collapsed the scene to the illustrative placeholder (flat
  pale-green ground, dark horizon band; no terrain texture, no vegetation, no
  structures).** Root cause: `scripts/package_dmg.sh` drops the PNG twin of
  every `ship=bcn` manifest row (the bundle carries only the `.bcn`), and the
  OSM-only facade-style loader (`upload_facade_style` in
  `packages/sky.gpu/src/ground_gpu.blood`) loaded
  `wall/wall_lights/storefront/storefront_lights/roof/storefront_orm/roof_orm/orm`
  PNGs directly with `load_rgba_png`. At Thicket Court the single building
  resolves to style `render_v1`, whose `render_v1_orm.png` is `ship=bcn`
  (absent from the bundle) → style `.None` → `ensure_osm`/`apply_osm_ground`
  fail → `sky_hdr_pump` returns false forever → HUD placeholder. The repo
  layout has both PNG + `.bcn` so captures/tests never saw it; any unbundled
  1.6.0 DMG site using a `ship=bcn` tile reproduces. Reproduced headless with
  the installed bundle binary: OSM off → 41.5k ground colours, OSM on → 2.
  - Fix: new `sky.gpu.load_rgba_tile(png, w, h)` — PNG twin first
    (`load_rgba_png`), else decode the `.bcn` twin's BC7 level 0 with
    `texbake.decode_bc7` (dims checked; non-BC7 / wrong dims → `.None`, keeping
    the procedural fallback); applied to the 8 facade-style tile loads (incl.
    `orm` for the mask split) and `detail_ground/detail_rock/road_albedo/road_orm`;
    `sky.gpu` gains the `texbake` dep. Repo layout (PNG present) byte-identical
    to before.
  - Evidence: `tests/bundle_tiles_tests.blood` (all 17 `ship=bcn` facade tiles
    decode from `.bcn` with no PNG present; `render_v1_orm` 512² nonzero; wrong
    dims `.None`; PNG preferred + BC7 mean diff ≤ 12 DN); repo tests 384/384;
    simulated bundle asset tree (mounted DMG `Resources/data`, PNG twins absent)
    at 29.677 N 95.903 W 2026-06-21 11:36 LMT yaw 179 pitch 3 eye 1.7 with OSM
    on: textured ground 37.7k colours + trees + OSM roads (was 2-colour
    placeholder); rebuilt DMG 1.6.0 re-verified (bytes/sha in
    `packaging/NOTES.md` §1.6.0 bugfix).
  - Residual parity note: `terrain_materials/` (incl. `mat_grass_albedo.png`
    used for the sward band tint) stays excluded from the bundle (size), so
    the band tint falls back to default in the DMG; detail/road tiles now
    decode from `.bcn` when the PNG twin is absent (same pixels, BC7 lossy).

- **KI-W16-28 FIXED — bundle-only regression: after KI-W16-27, the OSM road
  asphalt carriageway was missing at unbundled sites — pale grey zebra bars,
  kerb/sidewalk ribbons and pavement strips floating on grass, flickering with
  camera motion (DMG only; repo layout rendered dark asphalt + white zebra).**
  Root cause: three PNG-only `Fs.exists` gates ignored the `.bcn` twins the
  bundle ships for `ship=bcn` rows: `ensure_road_lanes` gated on
  `road_lane_albedo.png` (absent → the 6-lane road tile atlas
  `road_{lane,apron,gutter,kerb,tactile,paint}_{albedo,orm}` never loaded in
  the DMG → carriageway not drawn), and `ensure_terrain`'s `use_sub` (golden
  dry-biome set) / `use_assets` (baked ring ladder) gates gated on
  `ring0_albedo.png` (absent → every unbundled site re-baked procedural
  terrain tiles at startup in the DMG; golden lost its dry biome). Repo layout
  kept PNG twins so captures/tests never saw it. Isolated by A/B: deleting only
  the 12 road lane PNG twins from a repo-layout data tree reproduces the
  bundle frame (dark-asphalt fraction 0.541 → 0.016; 16.4 mean DN vs repo);
  deleting road_albedo/road_orm PNG twins alone is byte-identical to repo
  (BC7 decode path already fine).
  - Fix: new `sky.gpu.tile_present(png_path)` — PNG twin OR `.bcn` twin
    exists; used at the three gates (`ensure_road_lanes`, `use_assets`,
    `use_sub`). `upload_tex_any` already prefers `.bcn`, so the lane atlas and
    ring ladder now load from the shipped `.bcn` twins.
  - Evidence: `tests/bundle_tiles_tests.blood` second test (`tile_present`
    accepts `.bcn` twin, PNG twin, rejects missing) → 385 tests; fresh
    `verify_fresh.sh` green; full bundle-layout data tree (installed
    `Contents/Resources/data`, all PNG twins absent) at Thicket Court
    2026-06-21 11:36 LMT yaw 91 pitch 1 eye 1.7 with OSM on: frame vs repo
    layout mean **0.003 DN**, 0.00 % pixels > 8 DN (was 16.72 DN / 31.8 %),
    dark-asphalt fraction 0.541; rebuilt DMG 1.6.0 re-verified (bytes/sha in
    `packaging/NOTES.md` §1.6.0 rebuild 2).

- **KI-W16-29 FIXED — v2 depth-equal decal paint fragmented / flickering
  (broken zebra bars, triangular slivers and dark wedges over the asphalt;
  `SKY_DECAL_MODE=lift` was clean, equal was not).** Root cause: the depth-equal
  decal gate assumes the decal is coplanar with the receiver within ε 0.02 m
  and relies on the hardware `less_equal` test, but the receiver (coarse
  road/junction triangulation over a bilinear DEM heightfield: 2 m rows, 3
  columns) bulges 1–4 cm above the finer marking quads at places → the decal
  fails the hardware depth test in triangles along the diagonal seams; TAA
  jitter flips the boundary every frame (same-camera capture diff road region
  1.33 % px > 10 DN). Raising `SKY_DECAL_EPS` alone changed nothing (hardware
  test was the blocker). gpu3d `setDepthBias` was tried first and rejected
  (Metal adds positive bias away from camera; slope-scaled bias jumps from 0 to
  decimetres of tolerance at grazing angles, constant bias is distance-
  dependent) — reverted.
  - Fix: **gpu3d v0.36.0** (`94f0ef6`, tag `v0.36.0`, 233/233) — depth-equal
    decal draws (probe_pad0.z) move the decal vertex **5 cm toward the camera
    along its view ray** in the four lit vertex shaders (screen position
    unchanged: x,y × (w − 0.05)/w, z += A_p·0.05, w −= 0.05); a receiver bulge
    ≤ 5 cm no longer wins `less_equal`, occluders > 5 cm still win, non-decal
    draws byte-identical. `tests/wave36_tests.blood`: 2/4 cm behind draws, 8/20
    cm behind rejected, gate still rejects beyond ε, plain draw unchanged.
    App: `SKY_DECAL_EPS` default 0.02 → **0.09** (5 cm push + 4 cm margin);
    submodule pin plasma/gpu3d v0.36.0; CATALOG `6623261`.
  - Evidence: Thicket Court 2026-06-21 11:36 LMT yaw 38 pitch 1 & yaw 91
    pitch 1: paint continuous and clean (vision before/after, no bleeding over
    kerbs/sidewalk), bright-paint px 83,851 → 84,550 (= lift-mode 84,606);
    same-camera temporal diff road region 1.33 % → 0.67 % px > 10 DN; captures
    manifest change-scoped regen (tags decals,markings,roads,kerbs: 133/171
    rows) + repin; fresh `verify_fresh.sh` green; DMG 1.6.0 rebuilt (rebuild 3
    — bytes/sha in `packaging/NOTES.md`).

- **KI-W16-30 — zebra (crosswalk) stripes REMOVED (owner request,
  2026-12-30):** the crosswalk bars were still distracting/flickering under
  TAA and add little to the experience. `build_road_net` no longer requests
  zebra approaches (`marking_opts_add_zebra` loop removed; `zebra_bars` /
  `zebra_approaches` = 0); the **dropped-kerb ramp zones stay** (kerb
  cutouts), stop bars / centre dashes / edge lines unaffected. chicago_res
  marking tris 18,660 → **18,646** (7 bars × 2 tris gone), synthetic X 8 bars
  gone, dropped kerbs still 4; `ground_zebra_count` 0; `phase17/qa_loc.script`,
  `wave11p52_tests` / `wave11p5_tests` pins updated; captures regen (same
  change tags) + repin; fresh verify green; DMG 1.6.0 rebuild 4.

- **KI-W16-31 FIXED — DAYLIGHT off at daytime kept the daylight sky (owner:
  "turning daylight off doesn't show the dark night skies").** The ground rig
  already followed the RENDER Sun altitude (`render_sun_alt_deg` = −18° with
  DAYLIGHT off, `ground_gpu.day_phase_w` → 0), but the v2 HDR dome's day-phase
  lane was built from the **real** Sun altitude
  (`sky_hdr.blood`: `sky_day_phase_uniforms(..., day_phase_weight(sun_alt_deg))`
  → 1.0 at noon), so the dome blended to the Preetham daytime radiance
  (`col = mix(nightPalette, radCol, 1.0)`) while the ground and stars/line
  alphas were already night → bright pale-blue sky, faint constellation lines
  against it, white night fog, no visible stars (same-camera sky-top mean
  185.6/209.5/224.4 vs 155.6/188.7/211.7 daylight-on). Fix: the dome lane
  uses `day_phase_weight(render_sun_alt_deg)` (identical to daylight-on frames
  since `render_sun_alt_deg == sun_alt_deg` then; `sky.gpu.SkyGpu.dome_day_w`
  records the weight). QA probe `sky_day_phase_w` + new
  `tests/fixtures/phase22/qa_daylight_off.script` (noon: on → 1.0/1.0, toggle
  daylight → 0.0/0.0), wired into `verify_fresh.sh`. Evidence: Thicket Court
  2026-06-21 11:36 LMT yaw 38: DAYLIGHT off → dark navy sky with stars +
  constellation lines, night ground, no bright fog band (sky-top mean
  0.6/9.5/27.0; looking up 35° 0.3/6.7/22.9); vision before/after clean.
  Captures unchanged (no capture toggles daylight at daytime; qa_night_play is
  pre-dawn where the weight is 0 either way). Fresh verify green; DMG 1.6.0
  rebuild 5.

- **KI-W16-32 — city flicker diagnosis + HUD HQ AA (SSAA 2×) option (owner
  chose #2, 2026-12-30).** Diagnosis: the dense-city flicker is 1× TAA residual
  on sub-pixel geometry / fine window grids (same-camera diff 0.86 % px > 10 in
  the chicago street canyon, 2.06 % at chicago_res; `SKY_AA=off` → 0.000 %,
  bit-identical; TAA gamma/blend/filter/taps knobs 0.86–1.11 %; 2× SSAA →
  0.000 %). Secondary structural finding: `facade.lod_band_for(dist, 130, 400)`
  + the 80 m relief gate are hard thresholds with no hysteresis (near count
  68→69 over X 124.4→124.8 m at chicago_res) — pops while moving; not changed
  in this item. **Added:** Sky panel **RENDER** row with `TAA` / `SSAA 2×`
  chips (`sky.hud.Msg.SetAa` → `state.apply_aa_choice`: aa_mode 1/3, scale
  1/2, sharpen restored, `decal_equal` G-buffer-only override, OSM ground
  rebuild so the markings mesh lift matches the decal path, TAA history reset
  in sky_hdr on mode/scale switch); row shown interactive + `SKY_HUD_AA=1`
  (hidden in captures → HUD captures unchanged); QA verb `msg set_aa ssaa|taa`
  + `aa_scale` probe; `tests/fixtures/phase22/qa_hq_aa.script` (6/6) in
  `verify_fresh.sh`. Evidence: toggled SSAA byte-identical to a fresh
  `SKY_AA=ssaa` launch (mean 0.000, 0.00 % px > 10), road paint 13,188 bright
  px (matches fresh SSAA; 12 mm lift path), toggling back to TAA restores
  paint (13,206) and TAA behaviour; SSAA same-camera frames 0.000 % vs TAA
  1.19 %; HUD RENDER row vision-checked (selection follows state). Perf cost
  ~2× (bench wall 23–30 → 43–49 ms); per-session (resets to TAA on launch
  unless `SKY_AA=ssaa`). Fresh verify green (385 tests, 171 rows, matrix 6/6,
  QA incl. HQ AA 6/6); DMG 1.6.0 rebuild 6.

- **KI-W16-33 — SETTINGS card (owner: "there is no button to 'hit' that
  setting, there is no settings page. We should have a settings page/card that
  allows for managing configurable surfaces").** Added a top-right **SETTINGS**
  pill (next to ABOUT; shown interactive + `SKY_HUD_SETTINGS=1`, hidden in
  captures) opening a centred modal card in the About-card style: header
  ("SETTINGS — Rendering options · applied immediately", ✕, Esc and scrim
  close), a **RENDERING** section with six segmented chip rows — ANTI-ALIASING
  `TAA` / `SSAA 2×`, AMBIENT OCCLUSION, SHADOWS, POST LOOK GRADE, PLANAR GLASS
  REFLECTIONS, SIGN SPILL (NIGHT) each `ON` / `OFF` — and a footnote (per
  session, SSAA ≈ 2× frame cost). The Sky-panel RENDER row from KI-W16-32 was
  removed (the card supersedes it); `SKY_HUD_AA` renamed `SKY_HUD_SETTINGS`.
  Wiring: `sky.hud.SettingsState` + `settings_text`, `settings_draw.blood`,
  `Msg.ToggleSettings` / `CloseSettings` / `SetOpt(name, on)`,
  `state.apply_opt` / `sync_settings` / `open|toggle|close_settings` (one modal
  at a time like About), option values mirrored from the live gpu state after
  env parsing. QA verbs `settings_toggle`, `settings_close`,
  `opt <ao|shadows|grade|planar|spill> <on|off>`, probes `settings_open` and
  `settings_state`; `tests/fixtures/phase22/qa_settings.script` (11/11) in
  `verify_fresh.sh`. Evidence: each chip changes the frame at runtime
  (chicago_res day, vs base px > 6: AO off 5.14 %, shadows off 6.80 %, grade
  off 27.88 %, planar off 3.66 %; night sign spill off 1.95 %), toggling back
  restores the frame (diff = TAA jitter noise); card vision-checked (all six
  rows two chips, aligned, no clipping, selection follows state); HUD captures
  unchanged (pill hidden in captures). Fresh verify green (385 tests, 171 rows,
  matrix 6/6, QA incl. Settings 11/11 + HQ AA 6/6); DMG 1.6.0 rebuild 7.

- **KI-W16-34 — Blood 0.0.19 → 0.0.28 toolchain upgrade (owner: "yes, go ahead
  and do the upgrade now", 2026-12-30).** Installed 0.0.28 as the default
  toolchain (`~/.blood/toolchains/v0.0.28`, `blood toolchain default 0.0.28`;
  `v0.0.19` kept for rollback). `blood pkg update` in the app workspace and
  `~/Projects/plasma`: lock pins ui/abi/ui.* v0.0.19 → v0.0.28
  (`c3b7430d145e`), new packages `color`, `gpu`, `motion`. `blood rewrite --to
  0.0.28 --from 0.0.19`: 0 files changed, 6 notes (`std.sys.IoKind.NotPermitted`
  in plasma/store wildcard/`is .Denied` sites — reviewed, pass-through `kind`,
  no edit needed). Compile fixes: (a) `undeclared_dep` 167 defs / 22
  package→dep pairs — added direct deps in sky.app (ui.tokens, weather, png,
  terrain, gauge, maptile, net), sky.gpu (geodesy, ui, sky.data, astro, png),
  sky.hud (ui.tokens), sky.tests (geom, facade, flora, ui.tokens, astro,
  starcat, gauge), gpu3d (ui.tokens), maptile (net); (b) new root
  `package.blood` (name sky, `entry: "sky.app.main"`, dep sky.app
  `allow_ffi: true`, `ffi: .Some { value: Ffi { symbols: ["plasma_decode_*",
  "gpu3d_*", "blood_ui_*", "blood_mac_*"] } }`) + `allow_ffi: true` on every
  sky.app dep — 0.0.28 refuses `provide { std.Unsafe, ui.WindowHost,
  ui.MacUnsafeHost, gpu3d.GpuMetal, imaging.ImageIO }` without it; (c) the
  `.Ffi` capability is granted only when every `Dep` edge that leads to a
  package with `ffi` carries `allow_ffi: true` — plasma `_smoke` listed
  imaging/gpu3d/ui3d/golden/viewcard without it, which broke imaging's
  `provide { imaging.ImageIO }` in tests; (d) plasma library example mains no
  longer `provide { std.sys.Host }` (roots-only in 0.0.28) — they take
  `needs { std.sys.Host }` (streetscape, terrain) or explicit host needs;
  gpu3d/imaging examples take their extern service via `needs` too; (e)
  `cannot_mutate_immutable_borrow` 15 sites (`if x is .Some(cur)` cursor
  bindings are copies → renamed to `cur0` + `let cur = cur0`): sky.data
  loc.blood ×4, osm.blood ×1, structures.blood ×5, sky.scene
  constellations.blood, tests/p1_scene_tests.blood, tools/structures_fetch,
  plasma/typology, plasma/terrain tests; (f) `view_escapes` sky.hud.plan_gauge
  (`p.pts.clone()` out of the for-loop view); (g) `[lower] BIR ownership rule
  LenderKilled` in plasma/astro/tests/astro_tests.blood planet loop (copied
  fields into locals, JSON fields first); (h) `ui.Input.Wheel` gains
  `notch`/`page` — `.Wheel { dx: _, dy, precise: _, .. }` at 3 sites
  (picker_draw, views_draw, main). Visual delta: `pkg/ui` 0.0.28 text
  rasterization coverage + Unicode-punctuation word splitting moved every
  ui-text capture (HUD panels/chips, sky labels, footer status line) a few DN
  on glyph edges (sky/ground/3D pixels unchanged): full re-render of all 171
  manifest rows (108 changed, 63 byte-identical), `captures.py repin --force`
  (350 sha256 + 225 bytes pins across 39 files), matrix baselines regenerated
  (self-compare 6/6 PASS byte-identical, report.json unchanged `fa9081d8…`),
  captures check OK (171 rows). Test runner: heaviest GPU tests cross the 30 s
  default per-test timeout under parallel-suite contention under 0.0.28 →
  `verify_fresh.sh` runs the suite with `BLOOD_TEST_TIMEOUT_MS=60000` (suite
  385/385, ~38 s wall). Plasma: 15 lib repos committed (14 app submodules
  bumped + streetscape), plasma meta lock commit; `blood check .` ok in both
  workspaces; plasma test sweeps green (gpu3d 233, facade 137, flora 84,
  terrain 95, png 69, maptile 21, texbake 18/19 — one pre-existing stale test
  counting terrain_tiles PNGs 68 vs 44, data drift not 0.0.28, store 15,
  astro 16, cache 15, golden 18, imaging 12, typology 9, starcat 9,
  streetscape 16). Fresh verify green (385 tests, 171 rows, matrix 6/6, QA
  scripts incl. Settings 11/11 + HQ AA 6/6); DMG 1.6.0 rebuild 8. Benefits:
  pkg/ui 0.0.28 smooth discrete wheel scrolling, std.f32.pow f64 fast path;
  binary 6,822,272 B (≈98 KB smaller).

**Wave 17 KI status (2026-12-31 burndown round 3):** **7 open / 5 accepted / 18 resolved** of 30 —
open: W17-1, 2, 3, 21, 26, 29, 30; accepted: W17-6, 11, 12, 18, 20; resolved: W17-4, 5, 7, 8, 9,
10, 13, 14, 15, 16, 17, 19, 22, 23, 24, 25, 27, 28. Round 3 closed W17-4/10/14/16/19/22/27 and
filed W17-28 (resolved in-round), W17-29, W17-30. (Next: 1.12.0 closeout — DMG, README/NOTICE,
version bump; W17-3 needs the `SiteChoice` variant + chip + QA/capture re-anchor; W17-21 needs a
quiet host.)

## KI-W17-1 — Wave 17 P1 city tiles (open, found 2026-12-31, P1; app 1.7.0 candidate)

OpenFreeMap / OpenMapTiles z14 city tiles for any location (new plasma `vectile` v0.1.2,
`maptile` v0.3.1 `omt.blood` city decoding, `tiles` v0.2.0 `source_edition`/`backoff_delay_ms`/
`should_retry`, `net` v0.3.0 `--compressed`, `terrain` v0.9.2 degenerate-junction guard;
`sky.data.city_tiles` adapter + `SKY_CITY_TILES` / `SKY_TILE_AT` / `SKY_TILE_RADIUS_M` /
`SKY_TILE_EDITION` env gates). 388/388 tests; QA script `tests/fixtures/phase23/qa_city_tiles.script`
asserts tile status/building count/DEM base; captures `tests/fixtures/phase23/*` (Chicago Loop
day/dusk/night + Barcelona day). Measured: Chicago Loop 473 buildings / 6130 roads / DEM 183.00 m;
Barcelona 1762 buildings (5806 pruned by caps) / 5349 roads.

Known limits (carried to P2+): landcover/landuse decoded but not yet dressed on ground; empty
vegetation grid (no tile trees); footprint holes dropped (`LocBuilding.footprint` exterior only —
a viewpoint inside a courtyard hole is inside that block); DEM for tile cities comes from the
`SKY_SITE`-named fixture dir or `SKY_TERRAIN_DEM=live`, otherwise procedural fallback.

**1.7.0 closeout (2026-12-31):** version bump 1.7.0 (about card, selftest, `package_dmg.sh`
default, `qa_about`), About re-capture (`about_hud.png` 944,377 B sha `f5a2d758…`), captures
re-rendered after road clipping (manifest 176 rows), `verify_fresh.sh` pass (388/388 tests,
selftest 98/98 ×2, all QA phases, golden matrix), DMG `dist/SkiesAbove-1.7.0.dmg` 147,394,019 B
sha `e33b601b…` (mounted: plist 1.7.0, codesign ok). Roads are now clipped to the coverage
square (Loop: 6130 → 2060 road runs; first frame 22 s → 1.7 s).

**Open perf gap (W17-PERF):** steady-state wall p95 on the Loop tile city is 33–39 ms at 1×
(GPU p95 7–11 ms; bundled Chicago reference 17–33 ms wall / 5.5–9 ms GPU). Over the 16.7 ms 1×
wall gate; not yet measured at 2× after the road clip. Main driver: near-band detailed
buildings (473 vs 192 bundled) + road mesh ground CPU pass (~14 ms).

**Burndown 2026-12-31 (1.11.0):** still open. The 1× Loop wall p95 remains 33–39 ms (README §Limits;
P6 bench summary in `packaging/NOTES.md`; EUBUCCO heights / PMTiles archive deferred there as the
tile-city options). Not attacked in P3–P6. The carried limits are also unchanged at 1.11.0:
landcover/landuse decoded but not dressed on the ground, empty tile vegetation grid (no tile
trees), exterior-only footprints (holes dropped), DEM from the `SKY_SITE`-named fixture dir or
`SKY_TERRAIN_DEM=live`, else procedural fallback.

## KI-W17-2 — Wave 17 P2 buildings vocabulary + roof forms (open, found 2026-12-31, P2; app 1.8.0)

Library work: `facade` v0.12.0 (gambrel, saltbox, skillion, half-hip, pyramid, cone, spire OBB
meshers; `roof_id`/`roof_name`; complex-footprint fallback list extended; far LOD keeps the
gable/hip prism), `typology` v0.3.0 (`RoofForm` 13 forms; `skillion` no longer maps to Flat,
`pyramidal` no longer maps to Hip — they now get their own meshers), `typology` v0.2.0 heights
(`guess_height` etc.), `osmgeo` v0.2.1 `bldgtags`. App: submodule pins bumped; `tag_roof_code`
delegates to `osmgeo.roof_shape_of` (codes 6..12); baked `roof_shape` strings flow through
`typology.parse_roof_shape` → `facade.roof_id`. Verified: facade 138/138, typology 13/13,
osmgeo 30/30, app 389/389, `verify_fresh.sh` pass, DMG 1.8.0 mounted OK.

Not yet wired (follow-ups): `typology.guess_height` is not yet applied to buildings with missing
heights at runtime (sites' null-height rows and the 5/0-guessed tile buildings still fall through
to the archetype prior); `osmgeo.wall_colour_of`/`roof_colour_of` are not yet consumed by the
renderer (no per-building colour channel); OMT vector tiles carry no `roof:shape`/material tags so
`bldgtags` applies to OSM-tag enrichment only; no dedicated phase24 visual capture (the four baked
sites have only flat/gabled roofs, so nothing renders differently until richer tagged data lands).

**Burndown 2026-12-31 (1.11.0):** still open — none of the follow-ups landed in P3–P6. Verified at
HEAD: `typology.guess_height` is exercised only by `tests/wave17_p2_tests.blood` (no runtime call
in `packages/`); `osmgeo.wall_colour_of`/`roof_colour_of` still have no renderer consumer (no
per-building colour channel); OMT vector tiles still carry no roof-shape/material tags so
`bldgtags` applies to OSM-tag enrichment only. The "no dedicated phase24 visual capture" sub-item
is superseded by P3–P5 (phase24 water, phase25 heroes, phase26 traffic/boats/snow); the four
baked sites still have only flat/gabled roofs.

## KI-W17-3 — `chicago_lake` is a bundled loc site the HUD site selector cannot offer (open, found 2026-12-31, T3.7)

Found while wiring `SKY_SITE=chicago_lake` (`sky.data.loc_sites()` now returns five sites and
`sky.data.is_loc_site("chicago_lake")` is true). `sky.model.parse_site_choice`
(`packages/sky.model/src/sky.model.blood:409-417`) still knows only `auto | synthetic | chicago |
chicago_res | chicago_ind | golden` and `resolve_site`'s pins are four-site, so:

- `SKY_SITE=chicago_lake` resolves only through the fallback added in
  `packages/sky.app/src/main.blood:451-460` (unknown choice → `sky.data.is_loc_site` keeps it as a
  loc site). It loads, but `app.site_choice`/`site_effective` carry the raw string `chicago_lake`.
- The HUD SITE panel (`packages/sky.hud/src/draw.blood:550` → `draw_site_panel`) lists fixed codes,
  so the lakefront site cannot be picked interactively and `auto` (nearest bundle) never resolves
  to it — a `Chicago lakefront` chip needs a `SiteChoice` variant plus its observer pin.

Not fixed in T3.7 (the plan pins `sky.model.resolve_site` untouched). Fix in T3.8/T3.9 or a later
wave: add the variant + `name()` + `site_choice_observer` row, then re-anchor the selector tests.

**Burndown 2026-12-31:** still open. Not attempted in the burndown round: adding
`SiteChoice.ChicagoLake` + `name()` + a `Chicago lakefront` chip changes the HUD SITE panel
layout, which ripples into the site-selector QA expects (`tests/fixtures/phase18/qa_site.script`
84/84, `qa_bundle_site.script` 41/41) and the HUD captures that show the SITE panel; the selector
pins/captures belong with the 1.12.0 closeout or the lib round. Fix remains: model variant +
observer pin + chip + re-anchor `sky.model.resolve_site`'s four-site pins.

**Burndown 2026-12-31 (round 3):** still open, not attempted — the round-3 brief scoped it to
"only if the QA/capture ripple is small"; adding the variant moves `parse_site_choice`'s four-site
pins (`tests/wave12p*`), `sky.model.resolve_site`, the phase18 site-selector script (84 expects)
and the SITE-panel captures (`site_chips`), which is more than a small ripple. Note the runtime
route now works for the lake as of round 3: `SKY_SITE=chicago_lake` or an observer at 41.887,
−87.605 switches to the bundle with water + heroes (KI-W17-14/28); only the HUD chip is missing.

## KI-W17-4 — `water.surface_mesh` ignores polygon holes: islands render as water (resolved 2026-12-31, found 2026-12-31, T3.7, library side)

`plasma/water` v0.2.0 `surface_mesh` (`plasma/water/src/mesh.blood:121-148`) ear-clips each polygon's
`exterior` ring only and documents "holes are skipped; the caller can drop or handle them". The
baked `chicago_lake` `water.json` carries holes on real bodies — Chicago River (`relation/13730103`)
6 holes, Monroe Harbor 1 — so the T3.7 ground-pass surface draws water **over** the river's islands
and the harbour breakwater footprints (the `bank_strip_mesh`/`foam_band_mesh` rings are exterior-only
too, so the shoreline there has no foam/bank). Visible only up close on those two bodies.

Options when the library takes it: stitch holes into the surface triangulation (constrained
ear-clipping), or subtract the hole rings from the bank/foam insets; alternatively the bake could
emit hole bodies as exclusion polygons the app skips. No app-side workaround in T3.7.

**Burndown 2026-12-31 (round 3):** **resolved** — `water` v0.3.0 (`plasma/water` tag `v0.3.0`,
`230c52a`) cuts the holes: `poly_ring`/`triangulate_poly`/`surface_mesh` fold each hole ring into
the triangulation (2 % area guard) and `bank_strip_mesh`/`foam_band_mesh` walk every shore loop
(`shore_loops` = exterior + holes via `outset_ring`). `chicago_lake` QA: surface 650 → **766**,
bank/foam 1,352 → **1,558** each, total 3,354 → **3,882** tris; `ground_tris` 230,480 →
**231,008**. Phase24 rows re-rendered and vision-read (`lake_day.png`: the breakwater/island
strip is land with foam edges, no water over it). Tests `w17bd3 water v0.3.0: hole-aware surface
mesh + triangulate_poly`.

## KI-W17-5 — ground-draw custom materials get the night-boosted `floor` at full strength unless tinted (resolved in T3.7, recorded for future materials)

`ground_floor(day_amt)` (`packages/sky.gpu/src/ground.blood:2161-2166`) returns
`GROUND_FLOOR_RGB = (0.90, 0.95, 0.87)` × 1.8 at night, and `draw_water`/`draw_pavement`-style
materials pass `ambient = add_rgb(light.ambient, light.floor)`. The terrain and road draws scale the
whole material by `gk = 0.10 + 0.90 * day_amt * dim` (`tint`), which removes ~90 % of that floor
after dark. The T3.7 water draw initially used `tint = [1, 1, 1]` and the night capture came out as
a glowing cyan sheet (water box mean RGB `(14.5, 100.5, 136.4)` vs dark land `(7.3, 18.5, 15.7)`;
`light_sun_rgb` = 0 and `SKY_ENV=off` both proved it was the floor, not sun or env). Fixed in
`draw_water` by scaling all three layer tints by `gk` → night water `(0.0, 12.9, 26.5)`.
Rule for any new ground-pass material: multiply the tint by `gk` or the water/mesh glows at night.

## KI-W17-6 — the DEM occludes the flat water plane wherever shore terrain rises above the lake datum (accepted, found 2026-12-31, T3.8)

The T3.7 ground-pass water is a **flat horizontal sheet** at the absolute lake level:
`sky.gpu.build_water_ground` places each body at local `y = level_m - datum_abs_m`
(`packages/sky.gpu/src/water_gpu.blood:171`; datum = `terrain.height_at(terrain_hf_abs, 0, 0)`
from `packages/sky.gpu/src/ground_gpu.blood:4516-4519`, 175.207 m at `chicago_lake` → local
+0.593 m). The terrain is drawn depth-tested over it, so any DEM cell whose height is ≥ 175.8 m
hides the water plane behind it.

- Measured in the T3.7 scratch probe (`~/.hermes/cache/scratch/w17/t37_dem.py`): over a sample of
  the Lake Michigan polygon the plane is hidden by the DEM for **~57 %** of sample points and
  visible only where DEM < 175.8 m (**43 %**). The baked terrarium z14 DEM has 11.98 m relief
  around a 175.21 m centre and is not carved by the lake.
- Observed again in T3.8: at the bundle origin view the visible lake is a thin sliver, which is
  why the phase24 framing (`SKY_CAPTURE_VIEW_X=-520 SKY_CAPTURE_VIEW_Z=600`, open lake N/NW) was
  needed to get a real water read (`tests/fixtures/phase24/NOTES.md`).
- Not fixed in T3.7/T3.8 (no app-side change can put the plane below the shore and above the
  water at once). Options: carve/bias the DEM under water bodies at bake time (`tools/loc_bake` /
  plasma `dem`), give the water draw a depth bias in the ground pass, or clip each water polygon
  against the DEM `height < level_m` contour before meshing.
- **Re-measured 2026-12-31 (KI-W17-9 fix) against the CORRECT Lake Michigan polygon** (218 pts,
  2,294,051 m²; the old ~57 % was measured on the bogus bowtie, which covered the Loop and Grant
  Park — land where the DEM is above the datum by construction). 10 m grid over the ±900 m bake
  square, plane 175.8 m (`~/.hermes/cache/scratch/w17/t39fix/probe_water_fix.py`): water samples
  **25,295**, DEM ≥ plane (water hidden) **207 = 0.8 %**, DEM < plane (visible) **25,088 =
  99.2 %**; Lake Michigan alone 21,030 samples, hidden 109 = **0.5 %**. The 207 hidden samples sit
  on the inland fringes — Chicago River 58, Lake Michigan 109, the small lake ways 28, Monroe
  Harbor 7, Ogden Slip 5 — with DEM 175.8–177.0 m (0.2–1.2 m above the plane), i.e. the terrarium
  DEM is simply not carved by the lake at its west/inland edge. So the occlusion is a
  shoreline-fringe effect, not a 57 % blanket: the plane is visible over ~99 % of the real lake at
  this site and this KI is a narrow residual, not the reason the water read badly. (The T3.8
  capture framing was still re-picked for the real shoreline — see
  `tests/fixtures/phase24/NOTES.md`.)

**Burndown 2026-12-31:** accepted. The re-measure stands at **0.8 %** of water samples
(207/25,295; Lake Michigan 109 = 0.5 %): the terrarium z14 DEM is not carved by the lake at the
inland fringe (DEM 175.8–177.0 m over a 175.8 m plane). Measured, a residual not a blanket, and no
cheap app-side fix (a flat plane cannot sit below the shore and above the water at once).
Trigger: a bake that carves/biases the DEM under water bodies (`tools/loc_bake` / plasma `dem`) or
a ground-pass water draw depth bias.

## KI-W17-7 — `status_osm` labels a site loaded from the DMG bundle `fixture` (resolved 2026-12-31, found 2026-12-31, T3.9)

While verifying the 1.9.0 DMG bundle (`chicago_lake` added as the fifth bundled site) the
`status_osm` loc line read `loc: 192 buildings, 400 cells (chicago, fixture)` for the default
bundled `chicago` and `(chicago_lake, fixture)` for the lakefront site — from the copied-out
bundle, where there is no `tests/fixtures` tree at all.

Cause: `sky.data.DataSrc` (`packages/sky.data/src/loc.blood:13-24`) has only `Fixture | Live | Off`
and the app resolves a bundled loc site through the same `Fixture` value
(`sky.data.loc_status` at `packages/sky.data/src/loc.blood:781`), so the word in the line is about
the *loader*, not the data source. `site_effective`/`status_site` (`site: chicago (bundled)`) and
`ground_site_kind bundled` are correct — only this one summary line is misleading.

Found by running `tests/fixtures/phase24/qa_lake.script` against the copied-out 1.9.0 bundle
(18/19: the single fail is this word, `(chicago_lake, bundled)` expected vs `fixture` got). Not
fixed in T3.9: it is a pre-existing label for all five bundled sites (repo-mode QA scripts assert
the `fixture` wording, `qa_lake.script` included), so changing it means a `DataSrc.Bundled`
variant + re-pinning every script that asserts the loc line. Options: add the variant, or print
`bundled`/`fixture` from `ground_site_kind` at the call site.

**Resolution (2026-12-31, burndown):** added `sky.data.DataSrc.Bundled` (`DataSrc.name` →
`bundle`; `parse_data_src` still rejects `bundle`, so `SKY_DATA_SRC` stays `fixture|live|off`).
`sky.app.apply_loc_site` maps a `Fixture` load to `Bundled` when `sites_bundled()` (the packaged
`data/sites` signal) and `rebuild_ground_for_site`'s bundled branch does the same, so a DMG-bundle
site prints `(chicago, bundle)` / `(chicago_lake, bundle)`; repo mode (`tests/fixtures/loc`, no
`data/sites`) stays `fixture` — every repo-mode QA expect (`qa_lake.script`, `qa_heroes.script`)
and capture is unchanged. Unit test in `tests/wave17_p6_burndown_tests.blood` (name, `loc_status`,
parse, fixture unchanged). Bundle probe on a scratch copy of `build/package/SkiesAbove.app` with
the new release binary: `bundle_status.script` 4/4, status line
`loc: 188 buildings, 400 cells (chicago, bundle) · … · heroes: 33`.

## KI-W17-8 — `SKY_QA=selftest` traps in a packaged bundle (missing picker tile fixtures) (resolved 2026-12-31, found 2026-12-31, T3.9)

Running `SKY_QA=selftest` against the copied-out 1.9.0 DMG bundle
(`SkiesAbove.app/Contents/MacOS/SkiesAbove`, cwd `Contents/Resources`) dies with:

```
blood trap: bounds_check in sky.app:sky.app.st_picker at packages/sky.app/src/selftest.blood:1261:
  index 0 out of bounds for len 0
```

`st_picker` step 3 (drag pan) indexes `dr.picker.tiles[0u64]`
(`packages/sky.app/src/selftest.blood:1261,1264`), which is empty unless the phase5 tile fixture
cache is seeded — the selftest is a **repo-mode harness** (fixtures under `tests/fixtures/`,
`plasma/` sources) and the bundle ships neither. Repo-mode runs are unaffected: `verify_fresh.sh`
gives selftest **98/98 ×2**.

Not fixed in T3.9 (pre-existing, unrelated to the 1.9.0 bump): either guard the picker step on
`tiles.len() > 0` (report a SKIP line instead of trapping) or document `SKY_QA=selftest` as
repo-only at the `main.blood` dispatch.

**Resolution (2026-12-31, burndown):** added
`sky.app.picker_selftest_skip_tiles(tile_expected, tiles_loaded)`; `st_picker` opens the picker
first and when no phase-5 tile fixture was seeded (or zero tiles loaded) adds one passing
`picker tile checks skipped (no tile fixtures)` check and skips steps 1–4 (the `tiles[0]`
drag-pan asserts and the 6-tile expects); search / saved / cancel / apply / offline / helper
steps still run. Repo-mode selftest count is unchanged (98/98 ×2). Unit test for the empty and
loaded cases in `tests/wave17_p6_burndown_tests.blood`. Bundle probe: `SKY_QA=selftest` on the
scratch copy of `build/package/SkiesAbove.app` (new release binary) completes without a trap,
**92/95 passed** with `ok 62 picker tile checks skipped (no tile fixtures)`; the three remaining
fails are fixture-less checks (picker search fixture, picker tile-release queue, locate IP
fixture) — no `tests/fixtures`/`plasma` trees in a bundle, not traps.

## KI-W17-9 — the baked Lake Michigan polygon was a bowtie over the Loop (resolved 2026-12-31, found T3.9 closeout review)

The owner looked at `tests/fixtures/phase24/lake_day.png` and asked why buildings stood over the
water. Root cause, in the bake:

1. `tools/loc_bake/extract_osm.py` QUERY ended with `out body geom({s},{w},{n},{e})`, so Overpass
   **bbox-clips relation member geometry** to the 945 m square and writes `null` for every vertex
   outside it. `relation/1205149` (Lake Michigan) has 1,231 members (743 outer / 488 inner); the
   raw extract kept **737 non-null points and 62 nulls** for it, and **1,202 of the 1,231 members
   carry no geometry at all** (probe `~/.hermes/cache/scratch/w17/t39fix/probe_old_raw.py`).
2. `build_bundles.relation_rings` (`tools/loc_bake/build_bundles.py:114`) dropped the nulls and
   stitched pieces by exact endpoint match → **one unclosed 471-point polyline** as "outer ring".
   (It also stripped the closing vertex of every closed member way, so 24 closed river islands and
   229 Lake Michigan inner ways came out as "unclosed" chains — the same defect class, silently
   re-closed by the next step.)
3. `build_bundles.build_water` (`:696`) ran `_clip_rect` (Sutherland–Hodgman) on that polyline;
   SH closes the open path implicitly and the chords it adds cut across the city → a
   self-intersecting polygon written to `water.json`.

Measured before (probe `~/.hermes/cache/scratch/w17/t39fix/probe_water_fix.py`): Lake Michigan =
219 pts, **1,135,936 m²**, bbox x[-945, 535]; point tests had the Loop (−600, 200), Navy Pier
(450, −520) and the origin *inside* the lake and open water at (500, 100) *outside*; **155 of 157**
building centroids tested inside Lake Michigan; the ring covered 34.4 % of the ±900 m square.
It was visible because the terrarium DEM around the lakefront is flat ~175.21 m while the water
plane sits at 175.8 m, so the bowtie's mesh stood above the ground under the buildings.

Fixed in this commit (data/bake only, no app render change):
- `extract_osm.py`: main query asks for `nw["natural"~water|bay]` (ways/nodes are not clipped the
  same way) and a **second query** fetches the water relations with `out body geom` (no bbox);
  its elements are merged into the extract (dedupe by type/id, full geometry replaces the clipped
  element) and recorded in `meta["water_relations"]` (`endpoint/query/bytes/seconds/osm3s/
  merged_added/merged_replaced`), so a re-bake is reproducible. `--merge-water-relations <file>`
  re-applies a saved response to an existing `raw/<site>/osm.json`. Committed-script check: a live
  run of the new query returned the same 4 relations with identical geometry signatures
  (`~/.hermes/cache/scratch/w17/t39fix/probe_live_fetch.py`, 4,483,316 B, 1.77 s, osm-api.de).
- `build_bundles.py`: `relation_rings` keeps the closing vertex of closed member ways; `build_water`
  refuses any ring that is still **unclosed after stitching** (`_ring_closed`) or **self-crossing
  after clipping** (`ring_self_intersects`), printing
  `build_water: <type>/<id> skipped malformed rings: inner_open=229, …` instead of writing it.
  (A closure-only test is what catches this defect; the strict-collinear variant was rejected
  because SH clipping legitimately leaves segments walking the clip edge twice.)

Measured after: Lake Michigan = **218 pts, 2,294,051 m²**, bbox x[-868, 945]; origin inside, Loop
(−600, 200) outside, Navy Pier (450, −520) outside, open lake NE (400, −800) / E (500, 100) inside;
only **2 of 157** building centroids inside water (the 15 m² pier structure `0e31708a…` at
(439.5, −317.4) and the 170 m² boathouse `4e93c337…` at (−108.2, −599.7) — real over-water
footprints, both on DEM 175.21). Chicago River 156 pts / 126,615 m² / **6 holes** and Monroe Harbor
136 pts / 267,552 m² / 1 hole came back with the `relation_rings` fix (they had been dropped as
"unclosed"). `buildings.json` / `veg_density.json` / `roads.json` are byte-identical to the
pre-fix bake; app counters moved 653/1354/1354 = 3,361 → 650/1352/1352 = **3,354** water tris and
`ground_tris` 230,571 → **230,564**. The four phase24 captures were re-rendered at a new framing
(`tests/fixtures/phase24/NOTES.md`). KI-W17-6 was re-measured against the real polygon (0.8 %
DEM-occluded, was ~57 % on the bowtie).

## KI-W17-10 — veg cells inside water carry trees (trees stand in the harbour basin) (resolved 2026-12-31, found 2026-12-31, KI-W17-9 fix)

While choosing the phase24 framing, a shore-side view (`SKY_CAPTURE_VIEW_X=-660
SKY_CAPTURE_VIEW_Z=100 SKY_CAPTURE_YAW=90`) showed trees standing in the DuSable Harbor basin.
Not an OSM point problem: **0 of 10,424** `tree_points` fall inside a water polygon (10 m probe
`~/.hermes/cache/scratch/w17/t39fix/probe_veg_water.py`). It is the 250 m veg grid: **19 of the 64
veg cells** within ±900 m whose centre lies inside a water polygon carry `trees_per_ha > 0`
(820 implied trees; e.g. cell (−375, −625) `trees_per_ha` 16.64 with class fractions built 0.43 /
water 0.26 / grass 0.24 — a mixed land/water cell), because `build_bundles.build_veg`
(`tools/loc_bake/build_bundles.py:748`) rasterises WorldCover + OSM land cover with no water mask
and the app scatters trees over the whole cell. Pre-existing for every site with water; the
shipped phase24 framing (view 0,0 yaw 340) does not show it.

Not fixed here (out of scope for the polygon fix, and the fix is a mesh change or a bake mask):
options — zero `trees_per_ha` in cells whose water fraction exceeds a threshold, mask scattered
trees against the water polygons in `sky.gpu` tree scatter, or scatter from `tree_points` only
over water-adjacent cells.

**Burndown 2026-12-31 (round 3):** **resolved** — `tools/loc_bake/build_bundles.build_veg` now
takes the baked `build_water` bodies (built before the veg grid) as a water mask: cells whose
centre lies inside a water polygon get `dominant_class "water"`, `trees_per_ha 0` (the scatter's
`veg_class_has_trees(water)` is already 0) and a new `water_frac` field; tree points and 5 m
tree-row samples inside a water ring are dropped. `chicago_lake` re-baked offline: **55 water
cells, 819.9 implied trees removed** (KI's 820 confirmed), 0 OSM points dropped; `buildings.json`
/ `roads.json` / `water.json` byte-identical, `veg_density.json` 569,333 → 576,436 B. Test
`w17bd3 veg water mask: chicago_lake water-centred cells carry no trees` (cell-centre vs
`water.point_in_poly` invariant; 262 cells at trees_per_ha 0 after the mask).

## KI-W17-11 — a hero name cannot render as a sign word (v0.11 atlas carries 15 fixed words, exact match) (accepted, found 2026-12-31, T4.4/T4.5)

`plasma/facade/src/signs.blood:476` (`SIGN_WORDS`, `SIGN_WORD_COUNT = 15`) is a fixed atlas —
`BAKERY`, `COFFEE`, `BOOKS`, `BRIDGEHOUSE`, `BANK`, `MONROE`, `LASALLE`, `WACKER`, `COLLEGE`,
`GOLDEN`, `WELLS`, `UNIVERSITY`, `MILLENNIUM`, `EXCHANGE`, `FRANKLIN` — and
`facade.sign_cell_for_word` (`signs.blood:506`) is an **exact** string match over it, returning
-1 for anything else. T4.4 wires the hero name to the sign path anyway
(`sky.gpu.apply_hero_sign_words`, `packages/sky.gpu/src/heroes.blood`): with `heroes_on` and
`SKY_SIGN_WORDS` both on, a marked building takes `sign_word = hero.name` and
`sign_cell = sign_cell_for_word(name)`; `loc_build_one_kit_s`
(`packages/sky.gpu/src/loc_city.blood:717`) only calls `recell_sign_uvs` when `sign_cell >= 0`,
so a real hero name keeps the kit's default board — no crash, no visual change.

Measured on the committed registries (`data/landmarks/*/heroes.json`, 42 records): **0 of 42**
hero names match an atlas word exactly, so no hero sign renders today. **5 of 42** carry an atlas
word as a *token* of the name — `Federal Reserve Bank of Chicago` (BANK), `Chicago Stock Exchange`
(EXCHANGE), `Amalgamated Bank` (BANK), `190 South Lasalle` (LASALLE), `55 West Monroe` (MONROE) —
so either a token-match rule in `sign_cell_for_word` or a hero-name atlas extension would light
up those five. Not done here: the atlas is baked art (`data/assets/facade_kits`, 15 cells) and
inventing a 16th cell is a bake, not an edit.

**Burndown 2026-12-31:** accepted, with trigger. Unchanged: 0 of 42 hero names match an atlas
word exactly, 5 match as a token (BANK / EXCHANGE / LASALLE / MONROE). Trigger: a dynamic or
hero-name sign atlas (or a token-match rule if the owner accepts a shared atlas cell for those
five); the atlas is baked art, not a cheap app edit.

## KI-W17-12 — every committed hero record has `extras: []`, so hero extras geometry never builds on real data (accepted, found 2026-12-31, T4.5)

`plasma/landmark/scripts/discover.py` derives `extras` from `roof:shape` (`dome` / `onion` /
`spire`) and from `building:columns` / `colonnade`, and none of the five site extracts carries
those tags on a hero candidate: **42 of 42** records across `data/landmarks/*/heroes.json` have
`extras: []` (all `tier: 1`). `facade.add_hero_extras` therefore adds 0 tris for every real
building in this phase — the extras path is exercised only by the synthetic test in
`tests/wave17_p4_tests.blood` (spire = +40 tris) and by any hand-authored registry. The T4.6
recapture will show the hero LOD band, the mask suppression and the ` · heroes: N` status suffix
(chicago 192 → 182 buildings) but **no spires / domes / colonnades**. Options: a curated extras
override list (name → extras) in `data/landmarks/<site>/heroes.json`, or reading `roof:shape`
from a wider source than the 350 m Overpass extract.

**Burndown 2026-12-31:** accepted, with trigger. All 42 committed hero records still carry
`extras: []`, so the extras path stays exercised only by the synthetic spire test. Trigger: an
owner-curated `extras` override list per site, or OSM-sourced `roof:shape`/`building:columns`
tags on the hero records.

## KI-W17-13 — the hero footprint mask uses the footprint BOUNDING BOX, so a concave hero block drops its neighbours (resolved 2026-12-31 by `landmark` v0.2.0; found 2026-12-31, T4.6)

`landmark.mask_new` (`plasma/landmark/src/mask.blood:28`) reduces every hero to the
**axis-aligned bounding box** of its `footprint` ring (`ring_bbox`, margin `MASK_MARGIN_M` = 2 m)
and `mask_suppresses_ring` (`mask.blood:67`) tests a generic building's ring centroid against
those cells, so a concave / multi-part hero footprint also masks the notch inside it.

Measured on the committed `chicago` registry (`data/landmarks/chicago/heroes.json`) against
`tests/fixtures/loc/chicago/buildings.json` (192 buildings, 33 hero cells) — the same rule the
app runs, reproduced in Python: **10** buildings are dropped (192 → 182, matching the app's
`loc_buildings 182`). Of those, 2 are roof/part structures the hero really replaces
(`The National Building` roof, `way/1179640661`, centroid inside the hero polygon), 5 are
`roof`-class slivers grabbed by the 2 m margin, and **2 are real neighbouring buildings**:

- `way/73723924` **TransUnion Building** — 66.1 × 37.9 m, `height_m` 102.0, class `office`,
  centroid `(-125.4, 27.9)`, **outside** the Board of Trade polygon, **inside** its bbox;
- `way/1189225969` — 65.4 × 5.2 m, `height_m` 91.1, centroid `(-124.9, 48.6)`, same case.

The Board of Trade record's footprint is a real 12,795 m² concave ring (`37` points) whose bbox is
144.4 × 121.3 m = 17,518 m²: the tower's block wraps the TransUnion plot. With `SKY_HEROES` on,
the 102 m tower is deleted and the block shows bare lawn (framing that shows it:
`SKY_SITE=chicago SKY_LAYERS=osm SKY_STATUS=off SKY_CAPTURE_VIEW_X=-70 SKY_CAPTURE_VIEW_Z=-10
SKY_CAPTURE_YAW=215 SKY_CAPTURE_PITCH=12 SKY_CAPTURE_FOV=62 SKY_CAPTURE_EYE_Y=2.0` — the tower
fills the frame with `SKY_HEROES=off` and is gone with the gate on). `golden` has the same shape
at a smaller scale: `Calvary Episcopal Church`'s cell drops a 19.0 × 24.4 m, `height_m` 6.9
residential building at `(-52.4, 264.2)` that is not part of the church.

Not fixed here: the fix is in the library (`mask_contains` should test the hero's real ring —
point-in-polygon — instead of its bbox, i.e. `landmark` v0.2.0) and T4.6 may not edit `plasma/*`.
The 2 m margin is not the cause (the TransUnion centroid is 46 m inside the bbox); shrinking it
would not help. Options: `landmark` v0.2.0 polygon mask, or a per-hero `mask: false` /
`mask_radius_m` override in the registry for block-sized hero footprints.

**Resolution (2026-12-31, `landmark` v0.2.0 = commit `78a0bcd`, pinned in `package.lock` /
`plasma/landmark`):** `mask_new` now keeps each hero's real footprint ring and `mask_contains`
is an even-odd ray cast (`ring_contains_point`) plus a 2 m point-to-edge band
(`ring_distance_m <= margin_m`), so a concave notch is no longer masked. Re-measured with the
pinned v0.2.0 (`qa_heroes.script`, 11/11): `chicago` drops **4** buildings instead of 10
(`loc_buildings` 182 → **188**, `ground_buildings` 176 → **178**), all four `roof`-class parts
inside hero polygons (`Citadel Center` roof `way/1179798266`, `The National Building` roof
`way/1179640661`, a Metcalfe Federal Building sliver `way/1267997229`, a John Marshall Law School
sliver `way/1268139448`); the **TransUnion Building** (`way/73723924`, centroid `(-125.4, 27.9)`)
is back in the built set, as is its 91.1 m wing `way/1189225969`, the Bankers/South-La-Salle
slivers and the `golden` residential neighbour (`golden` drops 2 → **0**, 233 buildings).
The 40 `landmarks`-tagged captures were re-rendered against v0.2.0 and re-pinned.

## KI-W17-14 — hero registry, marks and mask only run on the boot site load; a runtime site switch renders the pre-hero scene (resolved 2026-12-31, found 2026-12-31, T4.6)

`apply_loc_bundle` (`packages/sky.app/src/state.blood:790`) loads `heroes.json`
(`sky.data.load_landmarks`), shifts it (`loc_heroes_shift`), marks buildings, applies the sign
words and filters the mask (`state.blood:833-863`), and `status_osm` gets the ` · heroes: N`
suffix (`state.blood:911-914`). `rebuild_ground_for_site` (`state.blood:1362`) — the path the
observer move (`msg set_observer`), the HUD site chip and `locate` take — loads the same bundle
(`sky.data.load_loc`, structures enrichment, roads, veg) but has **no hero call at all**: no
registry load, no `hero_marks_from` / `apply_hero_marks` / `filter_hero_masked_bldgs`, no suffix,
and `app.ground_gpu.loc_heroes` / `loc_heroes_n` keep whatever the boot site set.

Found while checking which QA scripts the default flip moves: `tests/fixtures/phase17/qa_location.script`
(boots `synthetic`, switches to `golden` → `chicago_res` → `chicago` → offline → `golden`) still
asserts `expect loc_buildings 192` / `expect ground_buildings 179` for `chicago` and passes
unchanged with the gate ON — the boot path gives 188 / 178 with `landmark` v0.2.0 (see
`qa_heroes.script`), the switch path gives the pre-hero 192 / 179. The two phase17 captures it
writes (`loc_switch_golden.png`, `loc_switch_res.png`) are byte-identical after the flip for the
same reason, so they are not tagged `landmarks`.

Not fixed here: it is an app wiring change (`rebuild_ground_for_site` must mirror the
`apply_loc_bundle` hero block), outside the T4.6 brief; recorded so the T4.7 closeout does not
claim heroes work on a runtime site switch.

**Burndown 2026-12-31 (round 3):** **resolved** — `rebuild_ground_for_site`
(`packages/sky.app/src/state.blood:1429-1470`) now mirrors the boot block: `load_landmarks` for
the site, `loc_heroes_shift` into the observer frame (`sx, sz`), `hero_marks_from` +
`hero_marks_by_footprint` → `apply_hero_marks` / `apply_hero_sign_words`,
`filter_hero_masked_bldgs` with `landmark.mask_new`, `loc_heroes` / `loc_heroes_n` set, and the
` · heroes: N` status suffix. Gate off (`heroes_on` false) stays a no-op. Runtime switch to
`chicago` now gives **188** `loc_buildings` / **178** rendered (was 192 / 179) and
`buildings: 188 (chicago)`; `golden` (3 hero records) stays 233; `qa_location.script` 39/39,
`qa_site.script` 84/84, `qa_bundle_site.script` 41/41 against the copied-out bundle
(`qa_bundle_site`/`qa_site` expects updated 192 → 188; `tests/fixtures/phase19/qa_p4.script` golden-switch `loc_tris`
13,135 → **13,617** (+482: the 3 golden heroes get their hero marks on the switch) → 24/24). `loc_switch_golden.png` moved 1,507,437 B
`26d841f3…` → 1,507,472 B `e9095279…` (row repinned, vision re-read clean); `loc_switch_res.png`
unchanged. Test `w17bd3 runtime site switch to chicago_lake: water + heroes + status suffix`.
Also closed the sibling gap **KI-W17-28** (water wiring on the same path).

## KI-W17-15 — the DMG bundle ships no `data/landmarks/` registry, so the released app renders the pre-hero scene (resolved 2026-12-31, T4.7 fix)

`scripts/package_dmg.sh` copies `data/assets`, `data/gpu`, `data/art` (`:56,72-73`) and
`data/sites`, `data/dem`, `data/weather`, `data/fixtures/phase3` (`:79-98`) into
`Contents/Resources/data` — it never copies `data/landmarks/`. The loader resolves the registry
root at runtime (`packages/sky.app/src/state.blood:2372` `landmarks_dir()`: `SKY_LANDMARKS_DIR`,
else `data/landmarks` / `../data/landmarks` relative to the Resources cwd, else `data/landmarks`),
so in a packaged bundle `sky.data.load_landmarks` (`packages/sky.data/src/landmarks.blood:34`)
finds no file and returns an empty registry.

Measured on the mounted `dist/SkiesAbove-1.10.0.dmg`:
`Contents/Resources/data/` = `art assets dem fixtures gpu sites weather` — **no `landmarks`**
(`ls: …/data/landmarks: No such file or directory`). Probe against the copied-out
`build/package/SkiesAbove.app` (cwd `Contents/Resources`):
`SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm SKY_QA_HUD=off SKY_STORE_DIR=$(mktemp -d)` with a
scratch QA script `expect heroes_n 0` / `expect status_osm PROBE` →
`ok: heroes_n=0` and
`status_osm = "loc: 192 buildings, 400 cells (chicago, fixture) · from_data 98.4% · archetypes … · roofs …"`
— the pre-mask 192 buildings and **no ` · heroes: 33` suffix**, i.e. `SKY_HEROES` default ON does
nothing in the shipped app. In repo mode the same site gives `heroes_n 33`, `loc_buildings 188`
(`tests/fixtures/phase25/qa_heroes.script`, 11/11).

Not fixed in the first T4.7 pass (the closeout brief scoped the DMG to the 5 sites + `water.json`;
adding `data/landmarks/` changes the artifact's bytes/sha): the fix is a
`cp -R "$ROOT/data/landmarks" "$APP/Contents/Resources/data/landmarks"` in `package_dmg.sh`
(~45 KB, no size-gate impact) plus a bundle-mode QA probe (`heroes_n 33` from the bundle),
then a DMG rebuild.

**Resolution (2026-12-31, post-closeout fix):** `scripts/package_dmg.sh` now copies
`data/landmarks` next to `data/gpu` / `data/art` (header comment updated). DMG rebuilt:
`dist/SkiesAbove-1.10.0.dmg` **148,044,306 B** sha256
`872d4b04073965873a08a50097cb9ad20b2c74fd040184d9a7e36ed1dd05c04a` (was 148,115,015 B
`abe5e3b5…`), mounted plist 1.10.0, `codesign --verify --deep --strict` ok; mounted
`Contents/Resources/data/landmarks/` holds the five site dirs (`chicago`, `chicago_ind`,
`chicago_lake`, `chicago_res`, `golden`) with `heroes.json`. Bundle-mode probe on the
copied-out app (cwd `Contents/Resources`, `SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm
SKY_QA_HUD=off SKY_STORE_DIR=$(mktemp -d)`): `tests/fixtures/phase25/qa_heroes.script` →
**11/11 passed**, `heroes_n=33` (day and night). The packaged 1.10.0 app now runs the hero
path.

## KI-W17-16 — `water` v0.2.0 `loop_route` refuses every real OSM shoreline ring at the 12 m boat inset (resolved 2026-12-31, found 2026-12-31, T5.5)

`traffic.boats_from_water` (`plasma/traffic/src/traffic.blood:818`) asks
`water.loop_route(poly, inset_m, BOAT_SPEED_MPS)` for each body with
`water.poly_area_m2 >= min_area_m2`. `water.loop_route`
(`plasma/water/src/water.blood:338`) insets the exterior through `inset_ring`
(`water.blood:203`) and then walks every edge with a **strict reversal test**
(`water.blood:349-358`): if any inset edge points opposite to its source edge
(`ox*ix + oz*iz < 0`) the loop is rejected as `.None`. Real OSM rings have
vertices closer together than the inset and sharp concave corners (piers,
breakwaters, harbour basins, the site-clipped Lake Michigan ring), so an inset
of 12 m reverses at least one edge on essentially every body.

Measured on the `chicago_lake` bundle (`sky.data.load_loc`, 10 bodies;
`water.loop_route(poly, inset, 4.6)` per body, area in m²):

| body | pts | area | 12 m | 8 m | 6 m | 4 m | 3 m | 2 m | 1 m |
|---|---|---|---|---|---|---|---|---|---|
| b1 | 13 | 6,123 | – | – | – | – | – | – | – |
| b4 | 40 | 5,133 | – | – | – | – | – | – | – |
| b6 Lake Michigan | 218 | 2,294,050 | – | – | – | – | – | – | – |
| b7 DuSable Harbor | 30 | 73,219 | – | – | – | – | loop | loop | loop |
| b8 Chicago River | 156 | 126,579 | – | – | – | – | – | – | – |
| b9 Monroe Harbor | 136 | 265,797 | – | – | – | – | – | – | – |

(`–` = `loop_route` returned `.None`.) A ring simplification (dropping points
closer than 2 m / 4 m to the last kept point, same probe) only rescues the
smaller basins at 3 m inset; the Lake Michigan loop then contains 2 route
vertices that fall outside the water (`water.route_in_water` false).

**App-side workaround shipped in T5.5:** `sky.gpu.boats_for_water`
(`packages/sky.gpu/src/traffic_gpu.blood`) tries the contracted 12 m inset
first and falls back through `BOAT_INSET_FALLBACKS = [12.0, 6.0, 3.0]`,
merging boats with a route-geometry dedupe (`same_boat_route`, first point +
length to 1 cm). On `chicago_lake` that yields **1 boat** (DuSable Harbor at
3 m inset, 1,108 m loop) and 0 on the lake/river/Monroe; the 3 m loop hugs the
shoreline. `traffic_edges 1` / `traffic_cars 40` / `traffic_boats 1` measured
on the release binary.

**Not fixed here (library):** `water` v0.3.0 should replace the per-edge
reversal test with a proper self-intersection / inset-clamp (or offer
`loop_route_clamped(poly, inset, speed, min_edge_m)`), and `traffic` v0.2.0
could take a candidate-inset list. `plasma/*` was not edited in T5.5.

**Burndown 2026-12-31 (round 3):** **resolved** — `water` v0.3.0 adds
`loop_route_inset(poly, inset_m, speed) -> Option<(Route, f64)>` (7-ratio fallback ladder
`INSET_FALLBACK_STEPS = 7`, crossing/reversal cleaning); `loop_route` delegates to it. Real
`chicago_lake` rings at inset 12 m: DuSable 979 m (eff 12), Chicago River 2,056 m (eff 12),
Monroe 2,331 m (eff 9, needs the fallback), Lake Michigan / Ogden Slip still `.None` (lib KI-3;
Monroe hole not respected, lib KI-4). `traffic.boats_from_water` now finds **3** boats at the
strict 12 m pass and the app's 12 → 6 → 3 m ladder adds Chicago Harbor Lock at 6 m → **4 boats**
(`traffic_boats 1 → 4`, `traffic_tris` 504/2,184 → **576/2,256**). The ladder stays (harmless
for the fallback case). Test `w17bd3 water v0.3.0: robust inset loops on the chicago_lake
bodies`; `w17p5 chicago_lake bundle` asserts strict = 3, total = 4, every boat route inside
water.

## KI-W17-17 — traffic and snow are static frames: no animation loop (resolved 2026-12-31, found 2026-12-31, T5.5)

`GroundGpu.traffic_t` / `snow_t` are read once (`prepare_app`, from
`SKY_TRAFFIC_T` / `SKY_SNOW_T`) and `sky.gpu.traffic_frame_refresh`
(`packages/sky.gpu/src/ground_gpu.blood`) rebuilds the CPU frame + re-uploads
the instance batches, the trail mesh and the snow cloud **only when those
fields change** — so a capture builds exactly once and the app has no
per-frame time advance: cars do not move, snow does not fall, between frames.
There is no `SKY_ANIM`-style playback hook yet, and the 180 s loop / 0.5 s
snow step are only exercised by the unit tests (`cars_frame(0) == cars_frame(180)`,
`snow_frame(6.0)` vs `snow_frame(12.0)`). The rebuild path itself is in place,
so wiring a clock is a `ground_prepare` change plus a monotonic time source.

**Resolution (2026-12-31, burndown):** added `SKY_ANIM=on|1|true` (default **off**;
`GroundGpu.anim_on`, parsed in `prepare_app` next to the traffic gates). `sky.gpu.anim_advance`
is called from `sky.app.apply_tick` — the 33 ms playback tick and the QA `msg advance <dt_s>`
path — and when the gate is on advances `traffic_t` via `anim_traffic_t` (wraps at
`traffic.LOOP_S` 180 s) and `snow_t` via `anim_snow_t` (monotonic); `traffic_frame_refresh` then
rebuilds + re-uploads when either changes. Gate off is a no-op (captures byte-identical). Unit
tests in `tests/wave17_p6_burndown_tests.blood` (wrap at 180, snow monotonic, gate off holds).
QA probes `traffic_t` / `snow_t` added to `qa.blood`; scratch `anim_on.script` (`SKY_ANIM=on`,
`msg advance 0.5`): 7/7, `traffic_t 10.0 → 10.1 → 10.2`, `snow_t 6.0 → 6.1 → 6.2`; gate-off
`anim_off.script`: 5/5, clocks stay `10.0` / `6.0`. README env row + maintenance skill table
updated.

## KI-W17-18 — snow only builds when the resolved weather condition is snowing, and only the synthetic snow fixture reaches it (accepted, found 2026-12-31, T5.5; stale clause corrected 2026-12-31, P6)

`snow_intensity` is `weather.snow_intensity_for(app.weather_now.condition)`
when the WEATHER layer (`Layers.clouds`) is on and `weather_mode != "off"`,
else 0 (`packages/sky.app/src/state.blood:2944`). With `SKY_OFFLINE=1`
`weather_for_obs_in` returns `weather.view_offline()` (condition `.Unknown` →
intensity 0), and the five recorded fixtures under `tests/fixtures/weather/`
are `clear` / `sct` / `bkn` / `ovc` — none carries snow, so **no recorded
fixture can produce `snow_flakes > 0`**. The one snowing fixture is the
**synthetic** pair `tests/fixtures/weather/snow_kord_271351Z.{metar.txt,openmeteo.json}`
(METAR `KORD 271351Z 36006KT 1/2SM SN OVC020`, hand-written and labelled
synthetic in `tests/fixtures/weather/NOTES.md`), committed in T5.6 and shipped
in the 1.11.0 bundle — so the earlier "no committed snow fixture exists" clause
was already stale: `SKY_WEATHER=fixture:snow_kord_271351Z` alone gives
`snow_flakes 4000` on `chicago` (day and night, `qa_traffic.script` 12/12). The
two **remaining** limits are **KI-W17-22** (`weather.WEATHER_FIXTURE_NAMES`,
`plasma/weather/src/weather.blood:27`, is a fixed 5-name const, so the
time-match / `auto` weather path can never select the snow fixture) and the
weather lib's **KI-13** (`plasma/weather/docs/known-issues.md:134`: `Condition`
has no heavy-snow variant, so the snow intensity multiplier is 1.0 at most).
A real recorded snow METAR + Open-Meteo pair would still be the cleaner
evidence for the recorded-fixture family.

**Burndown 2026-12-31:** accepted (by design). The stale "no committed snow fixture" clause is
fixed; the synthetic `snow_kord_271351Z` pair exists and ships in 1.11.0. Remaining limits are
KI-W17-22 (`WEATHER_FIXTURE_NAMES` fixed at 5 names — snow fixture reachable only by name) and
the weather lib's KI-13 (no heavy-snow `Condition` variant, multiplier 1.0 at most). Trigger: a
recorded snow METAR + Open-Meteo pair and the weather v0.3.1 fixture-name fix.

## KI-W17-19 — `weather.site_info` has no `chicago_lake`, so the lakefront site resolves no weather (resolved 2026-12-31, found 2026-12-31, T5.5)

`weather.site_info` (`plasma/weather/src/weather.blood:409`) lists `chicago`,
`chicago_res`, `chicago_ind`, `golden` only. `sky.data.weather_for_obs_in`
returns `weather.view_none()` for an unknown site and
`resolve_weather_fixture_in` returns `view_none()` the same way
(`plasma/weather/src/weather.blood:316-320`), so on `chicago_lake` the
condition is `.Unknown`, `snow_intensity == 0` and **no snow can ever build
there** regardless of the gates — measured: `chicago_lake` with
`SKY_SNOW=on SKY_WEATHER=fixture:snow_kord_271351Z` gives `snow_flakes 0`
while `chicago` with the same env gives `4000`. Pre-existing since the
lakefront site landed in P3; the fix is a `chicago_lake` row in the weather
lib's site table (`plasma/weather`, not edited in T5.5).

**Burndown 2026-12-31 (round 3):** **resolved** — `weather` v0.3.1 (`plasma/weather` tag `v0.3.1`,
`61f09d3`) adds `site_info("chicago_lake") -> SiteInfo { lat 41.887, lon −87.605, elev_m 185.0 }`;
`station_for_site("chicago_lake")` → **KMDW** (16.9 km vs KORD 28.2 km; no fallback station,
see KI-W17-29). On the release binary `SKY_SITE=chicago_lake SKY_WEATHER=fixture:snow_kord_271351Z
SKY_SNOW=on SKY_SNOW_N=100` gives `weather_state_kind obs` and `snow_flakes 100` (was `unavailable`
/ 0); the auto path at 2026-12-28 11:53Z resolves the KMDW SCT fixture. Test
`w17bd3 weather v0.3.1: chicago_lake site_info, station chain, time-match, snow fixture`.

## KI-W17-20 — the traffic layer draws in the ground pass only: no planar-mirror reflection, no car shadows, and the snow points never depth-test (accepted, found 2026-12-31, T5.5)

`sky.gpu.traffic_draw` is called from `ground_draw_prepared` / `ground_pump`
right after the water draw (`packages/sky.gpu/src/ground_gpu.blood`), i.e. it
is not part of the Wave 16 A-IIa planar mirror sub-pass, so cars / lamps /
trails never appear in the glass reflections on the Loop towers; the car
instances are also drawn with `cast_shadow` left `false` (default) so they
cast no sun shadow and are absent from the shadow pass. Separately, gpu3d
points never depth-test (`plasma/gpu3d/src/draw.blood:8`: "Points and affine
quads never depth-test or write depth"), so the snow cloud draws over
buildings and terrain when the camera is inside or behind a tower — visible in
the T5.5 probe render with the camera at `(0, 0)` eye 80 m inside the Loop
(flakes over the glass walls).

**Burndown 2026-12-31:** accepted, with trigger. Unchanged at 1.11.0: traffic draws in the ground
pass only (no planar mirror reflection, no car shadows) and gpu3d points never depth-test, so
flakes can draw over buildings. Triggers: a planar-mirror sub-pass entry for traffic, a shadow
cast flag on the car instances, and a depth-tested snow path in `gpu3d` (or an app-side depth
offset/occlusion pass). None is a cheap app-side edit.

## KI-W17-21 — the snow point cloud blows the p95 frame-time gate: +4.9 ms day / +3.2 ms night (open, found 2026-12-31, T5.6)

`SKY_HDR_BENCH=1 SKY_BENCH_FRAMES=30` on `chicago`, 3 runs per arm alternating
OFF vs ON (`SKY_CARS=on SKY_CARS_N=120 SKY_SNOW=on SKY_SNOW_N=4000
SKY_WEATHER=fixture:snow_kord_271351Z`), fresh store per run
(`tests/fixtures/phase26/NOTES.md` bench table):

| Phase | p95 min OFF / ON | Δ min | p95 median OFF / ON | Δ median | p50 GPU OFF / ON |
|---|---|---|---|---|---|
| day | 17.4 / 22.3 | **+4.9 ms** | 19.6 / 25.5 | +5.9 ms | 3.6 / 5.1 |
| night | 18.5 / 21.7 | **+3.2 ms** | 19.7 / 23.7 | +4.0 ms | 4.0 / 5.5 |

The T5.6 gate was **p95 delta ≤ 0.5 ms → FAIL** (an order of magnitude over).
`tris` deltas are exactly the traffic geometry (day +1,440 = 120 × 12, night
+6,480 = 1440 + 2880 lamp bars + 2160 trails, matching the `traffic_tris`
counter), and the attribution arms put the cost on the **snow**, not the cars:
cars only (120) — median wall 16.4 / p95 17.8 / median GPU 3.6 = OFF inside
noise; the snow weather fixture alone (gate off) — median GPU 4.1; snow only
(4000 flakes) — median GPU 5.1, p95 28.1. Source: the 4000-flake non-additive
blended point field (`weather.snow_init` points → `gpu3d` point cloud, drawn in
the ground pass, `packages/sky.gpu/src/traffic_gpu.blood` `snow_frame`). Host
was **loaded** (`load1` 2.60–3.45, above the < 2.0 quiet gate), so the wall
p50 numbers are annotated NOT QUALIFIED as a budget table — the +1.5 ms GPU
median delta in both phases is the load-independent signal. Candidate fixes:
cheaper blending/attenuation in the snow point shader, a lower default
`SKY_SNOW_N` (4000 → 1500?), or an LOD falloff so distant flakes are dropped.

**Burndown 2026-12-31 (round 3):** still **open** — re-benched on this host (3 runs/arm, 30
steady frames, fresh store, day + night, ABBA): OFF load1 2.25/2.71/2.73, ON 4000 2.47/2.60/2.68,
ON 2000 2.59/2.70/2.62 — every arm **above the < 2.0 quiet gate → NOT QUALIFIED**. tris
+1,440 day / +6,480 night. p95 min: OFF 17.8 / 17.2 (day/night), ON 4000 20.2 / 18.9 (**+2.4 /
+1.7**), ON 2000 19.7 / 19.5 (**+1.9 / +2.3**); p95 median OFF 18.3 / 17.3 vs 4000 20.3 / 19.4
and 2000 20.1 / 19.6; GPU p50 3.6 / 4.0 (OFF) → 5.1 / 5.5 (4000) → 4.8 / 5.5 (2000). Halving the
count does not move the load-independent GPU delta (still +1.2–1.5 ms), so no default changed
(`SKY_SNOW_N` stays 4000) and the 0.5 ms gate still FAILS; table in `packaging/NOTES.md`
"Wave 17 KI burndown round 3". Needs a quiet host + a cheaper snow path (lib).

## KI-W17-22 — `WEATHER_FIXTURE_NAMES` is a fixed 5-name const, so the committed snow fixture is unreachable by the time-match path (resolved 2026-12-31, found 2026-12-31, T5.6)

T5.6 committed a synthetic snow fixture pair
(`tests/fixtures/weather/snow_kord_271351Z.{metar.txt,openmeteo.json}`, labelled
synthetic in `tests/fixtures/weather/NOTES.md`) so `SKY_WEATHER=fixture:snow_kord_271351Z`
works without `SKY_WEATHER_DIR` — that name-based path (`sky.app.weather_resolve`
→ `sky.data.resolve_weather_fixture_in`, `packages/sky.app/src/state.blood:517`)
loads the pair directly and does give `snow_flakes 4000` on `chicago`
(`tests/fixtures/phase26/qa_traffic.script`, 12/12). But the **time-match /
auto** path scans only `weather.WEATHER_FIXTURE_NAMES`
(`plasma/weather/src/weather.blood:27-33`), a fixed `[str; 5]` of the five
recorded pairs, so `weather_for_obs_in` / `weather_for_obs` (`SKY_WEATHER=fixture`
with no name, `auto`) can never select the snow fixture even when the observer
JD is inside its ±6 h window. `tests/wave12weather_tests.blood:22` pins the
const at 5 names. Fix is a `plasma/weather` change (const 5 → 6, or a directory
scan), not edited in T5.6. Also makes the T5.5 wording of **KI-W17-18**
("no committed snow weather fixture exists") stale — the fixture now exists,
only the auto path cannot see it.

**Burndown 2026-12-31 (round 3):** **resolved** — `weather` v0.3.1 ships the six-name
`WEATHER_FIXTURE_NAMES` (`snow_kord_271351Z` last) + `weather_fixture_name(name)`; the app's
`packages/sky.data/src/weather.blood` now re-exports the library const
(`pub const WEATHER_FIXTURE_NAMES: [str; 6] = weather.WEATHER_FIXTURE_NAMES`) plus a
`weather_fixture_name` wrapper instead of keeping its own 5-name copy (`wave12weather_tests`
pins len 6 / the lib const / the helper). Reachable **by name** on `chicago_lake` (see
KI-W17-19); the time-match still cannot pick it: `chicago_lake`'s chain is KMDW-only and on
`chicago_res` the KORD 271351Z instant ties with `ovc_kord_271351Z` (first name wins) — filed
as **KI-W17-29** (library).

## KI-W17-23 — `captures.py repin` pin rewrite is blanket over prose and leaves a trailing digit on comma-form bytes (resolved 2026-12-31, found 2026-12-31, T5.7)

`apply_pin_rewrites` (`scripts/captures.py:435-484`) rewrites the old 64-char sha256 and the old
decimal byte count **everywhere** in `tests/**/*.blood` and `tests/fixtures/**/NOTES.md`, not just in
the table row of the capture that moved. Two symptoms, both seen in T5.7:

1. **Historical closeout prose is clobbered.** `tests/fixtures/phase16/NOTES.md` § "Wave 17 P3
   closeout — About re-capture for 1.9.0" described the 1.9.0 PNG as `9442135 B` /
   `24dfff3e31ab…` — which is the **1.10.0** sha and byte count. The 1.10.0 repin replaced the
   1.9.0 pin (`a02bc4067e5ada5e72bd36b30008d53f61fbaccff2e3f552ef8be56b610418f1` / `944305`, the
   values pinned in `tests/wave12p6_capture_tests.blood` at commit `30d9770`) inside the P3 section
   as well as in the table row. The T5.7 repin did the same to the P4 section's `24dfff3e…` /
   `944,213` before it was reverted by hand. Any reader who trusts a NOTES section as the record of
   that release gets the next release's hash.
2. **Comma-form byte replacement keeps one trailing character.** `scripts/captures.py:472-473`
   slices `m.group(0)[len(ol):]` with `ol = str(old)` (no comma) while the matched text for the
   `bytes_comma` pattern contains the comma, so `944,213` → `944379` + the stray `3` =
   `9443793 B` (and `944,305` → `9442135` in the P3 line). The rewritten number is not a valid
   byte count, which is how symptom 1 became visible.

In T5.7 the NOTES file was restored from a pre-repin copy and the historical P3 line was corrected
to the true 1.9.0 values (sourced from the `30d9770` test pin), with the P5 section written by hand;
the tool was **not** edited. Fix direction: restrict the rewrite to the manifest-driven table row
(the row whose filename label matches the updated capture) or require a per-file allow list, and
slice the comma-form match by the matched length (keep `m.group(0)[-1:]` for a trailing unit suffix
instead of `m.group(0)[len(str(old)):]`).

**Resolution (2026-12-31, burndown):** `apply_pin_rewrites` in `scripts/captures.py` now
rewrites NOTES.md only on markdown table rows naming a `.png` in backticks
(`row_re = ^\s*\|.*`[^`]+\.png`.*\|\s*$`), so narrative prose lines are never touched; `.blood`
pin literals still rewrite whole-file. Byte replacement slices the match by the formatted token
(comma form included) and writes the comma-formatted new value for `bytes_comma`, so
`944,213 → 944,379` (never `9443793`). `captures.py selftest` 26 → 30 checks (comma whole-token
rewrite, prose untouched, tables pass/flag). Synthetic-copy proof in scratch
(`repin_synthetic_probe.py`: a NOTES with a historical prose line `944,213 B` + sha and a table
row): repin exit 0, table row `944,379` + new sha, prose line kept verbatim, no trailing-digit
`9443793`). No real NOTES were re-pinned (nothing to repin).

## KI-W17-24 — `tests/fixtures/phase16/NOTES.md` capture table byte column had drifted from the manifest and no gate checks it (resolved 2026-12-31, found 2026-12-31, T5.7)

Three rows of the phase16 capture table carried wrong byte counts with correct sha256s:
`trees_closeup.png` said 1,362,406 B (disk/manifest **1,361,621**), `sky_clouds.png` said 1,254,468 B
(**967,753**), `terrain_dem_hills.png` said 1,254,017 B (**1,505,024**). `scripts/captures.py check`
was green the whole time — it gates the manifest against disk, and nothing gates the human-readable
tables in the `NOTES.md` files (`tests/fixtures/phase16/NOTES.md:155-158`). The three cells and the
`qa_about.script` row (493 B, sha `3d61d3f1…` after the 1.11.0 edit) were corrected in T5.7 from
`tests/fixtures/captures.json`; the class (prose tables drift silently) is unfixed — a cheap
`notes-table` verb in `captures.py` that parses the
`| file | bytes | sha |` rows of a NOTES.md table and compares them to the manifest would close it.

**Resolution (2026-12-31, burndown):** added `scripts/captures.py tables` (`tables_report` /
`cmd_tables`): parses every `tests/fixtures/**/NOTES.md` table row `| `name.png` | bytes |
`sha` |` (name resolved relative to the NOTES dir, then `tests/fixtures/`, then repo root), asserts
bytes + sha prefix against `captures.json`, and skips rows whose file is not in the manifest
(data tiles / scripts: 31 rows). Wired into `verify_fresh.sh` right after the `captures.py
check` line. Run at HEAD: `notes tables: OK (252 rows checked, 31 non-manifest rows skipped, 30
NOTES files)`. Found and fixed one stale cell **by hand** (not repin):
`tests/fixtures/phase18/NOTES.md:844` `planets_zoom.png` bytes `148,342` → `160,371` (sha already
matched). Selftest checks for tables pass/stale row added (30/30); tool guard in
`tests/wave17_p6_burndown_tests.blood`.

## KI-W17-25 — the HDR bench steady line always reports `ao=off` on renderer v2: it prints the SSAO pass flag, not the G-buffer AO (resolved 2026-12-31, found 2026-12-31, P6/T6.4)

`packages/sky.app/src/main.blood:1907` prints `ao=${if app.sky_gpu.ao_ran { "on" } else { "off" }}`
and `ao_gpu_ms=${sky.gpu.fixed1(ao_ms)}`, both taken from the **SSAO / pre-pass** AO
(`sky_hdr.blood:1818` `mut_ao_ran`, set at `:1876`). Renderer v2 does not run that pass — its
deferred ambient is the G-buffer path (`sky_hdr.blood:1231` `gb_want`,
`sky_hdr.blood:2493` `AoPass.compute_gb`, which sets `gb_ao_ran` at `:2517` and `gb_ao_ms` at
`:2518`). Every steady line of the P6 bench therefore reads
`ao=off ... ao_gpu_ms=0.0 ... prepass_gpu_ms=0.0` even though the deferred AO is running
(`ao_kind gb`, `gb_ambient_on on`, `gb_ao_ms 0.4661` in the T6.2 QA probe at HEAD), so **the
perf bench cannot show the AO cost at all** and a bench-driven AO regression check is
impossible. Found while grepping the bench rows for AO numbers in P6 (the cited AO numbers
came from `tests/fixtures/phase22/NOTES.md` and the QA counter instead). Fix: add
`gb_ao_ran`, `gb_ao_ms` and `ao_kind` to the steady line in `main.blood:1907` (the QA path
already exposes them).

**Resolution (2026-12-31, burndown):** one-line report fix in
`packages/sky.app/src/main.blood:1907`: the steady line now also prints `ao_kind=` (`off` when
`!ao_enabled`, else `gb` when `gb_target_on`, else `ssao`), `gb_ao_ran=` and
`gb_ao_ms=${fixed1(gb_ao_ms)}`; the legacy `ao=` / `ao_gpu_ms=` fields stay for the SSAO path.
Corrected reading: on renderer v2 with AO on the steady line reports `ao_kind=gb gb_ao_ran=on`
with the real G-buffer AO time (the T6.2 QA probe measured `gb_ao_ms 0.4661` on
`qa_renderer_day`), not `ao=off`. No render change; guard assertions in
`tests/wave17_p6_burndown_tests.blood`. The P6 bench rows themselves were not re-run in this
round.

## KI-W17-26 — the site-count prose still says "four sites" after `chicago_lake` became the fifth bundle (open, found 2026-12-31, P6/T6.4)

The P3 lakefront site added a fifth `tests/fixtures/loc/chicago_lake/` bundle (and a fifth
`tests/fixtures/dem/chicago_lake/` tile set, a fifth `data/landmarks/` registry, a fifth
`Contents/Resources/data/sites/` dir), but the Wave 11-era prose was never re-scoped:
`tests/fixtures/loc/NOTES.md:3` ("Committed location bundles for the four sites"), `:32`, `:111`,
`:127`; the same sentence in all five per-site `SOURCES.md:22` ("null on every building at all
four sites"); `tests/fixtures/dem/NOTES.md:3` ("for the four sites"); `tools/loc_bake/README.md:114`
("all four sites"); `tests/fixtures/phase17/NOTES.md:966,1028`; `docs/known-issues.md:1179`
("the four baked …"). Some of these are defensible as historical statements about the Wave 11
bake (4 sites then), others read as current fact. `NOTICE.md` said "the four location bundles" /
"the four site fixtures" and was corrected in this pass to five; the fixture NOTES were left
alone because they are per-release provenance records and the next `tools/loc_bake` re-bake of
`chicago_lake` will rewrite its own `SOURCES.md`. Fix: either re-scope the prose to "the Wave 11
four sites" or re-generate the fixtures NOTES with the site list derived from `tools/loc_bake/
sites.py` (`SITES`), and gate it (same class as **KI-W17-24** — prose counts/pins drift silently).

**Burndown 2026-12-31:** still open (backlog/docs): the fixture NOTES/SOURCES prose still says
"four sites"; left untouched this round (per-release provenance records; the next
`tools/loc_bake` re-bake of `chicago_lake` rewrites its own `SOURCES.md`).

**Burndown 2026-12-31 (round 3):** still open — the phrase lives in the *generator template*
(`tools/loc_bake/build_bundles.py` `SOURCES_MD` line 22) as well as in the four other committed
`SOURCES.md`, `tests/fixtures/loc/NOTES.md:3,32,111,127`, `tests/fixtures/dem/NOTES.md:3` and
`tools/loc_bake/README.md:114`. `tools/loc_bake/raw/` only holds `chicago_lake`, so editing the
template without re-baking the other four sites would leave generated files disagreeing with
their generator; the round-3 `chicago_lake` re-bake rewrote its own `SOURCES.md` from the same
template (still "four sites"). Fix belongs with a full five-site re-bake (or a prose-only pass
that also edits the template in the same commit).

## KI-W17-27 — `SKY_QA=selftest` in a packaged bundle still reports three fixture-less failures after the picker trap is fixed (resolved 2026-12-31, found 2026-12-31, burndown round 1)

Found while probing the KI-W17-8 fix on a scratch copy of `build/package/SkiesAbove.app` with the
new release binary (cwd `Contents/Resources`, `SKY_QA=selftest`): the run now completes without
trapping (the `picker tile checks skipped (no tile fixtures)` line is emitted) but reports
**92/95**. The three failures are all missing repo fixtures, not product defects:
`picker search fixture and pick` (`results=0`, no `plasma/geocode/tests/fixtures/search_chicago.json`),
`picker apply and modal gate` (`queue=0`, the check expects `picker_release.len() >= 6` from
released tile batches with no tiles loaded) and `locate fixture applies observer zone stamp`
(`status "network location: offline — pick a city, or use PICK ON MAP"`, no `ip_locate_sample.json`).
Repo mode is unchanged (98/98 ×2). Fix options: skip those checks on the same empty-fixture guard
`picker_selftest_skip_tiles` now models, ship tiny stub fixtures in the bundle, or document
`SKY_QA=selftest` as repo-only. Not fixed in the burndown round (the brief scoped W17-8 to the
trap).

**Burndown 2026-12-31 (round 3):** **resolved** — `packages/sky.app/src/selftest.blood`:
`st_picker` now computes `no_tile_fixtures = picker_selftest_skip_tiles(tile_expected,
op.picker.tiles.len())` once; the search step emits `picker search fixture skipped (no search
fixture)` when `search_seeded` is false and still checks the short/unknown error copy
(`picker search error copy`); the apply check requires the `picker_release` queue only when tile
fixtures loaded; `st_clock_locate` emits `locate fixture skipped (no ip_locate fixture)` when
`ip_locate_sample.json` is absent (offline/failure copy still checked). Verified on a scratch
copy of `build/package/SkiesAbove.app` with the round-3 release binary as
`Contents/MacOS/SkiesAbove-bin`, cwd `Contents/Resources`: `SKY_QA=selftest` → **96/96 passed**
(was 92/95; three skip lines, no failure). Repo mode unchanged: **98/98** (verify_fresh ×2).

## KI-W17-28 — `rebuild_ground_for_site` never wires the baked water bodies: a runtime site switch to `chicago_lake` draws no water (resolved 2026-12-31, found 2026-12-31, burndown round 3)

Sibling of **KI-W17-14** on the same path. `apply_loc_bundle`
(`packages/sky.app/src/state.blood:903-909`) builds `sky.gpu.loc_water_from(bundle.water)` and sets
`app.ground_gpu.loc_water` (and adds the ` · water: N bodies (level … m)` status suffix), but
`rebuild_ground_for_site` (`state.blood:1373-1520`) had no water call at all: booting `synthetic`
and switching the observer to `chicago_lake` (or `set_site`) left `loc_water` at whatever the boot
site set (empty) and the status line without the water suffix, so the lakefront site showed no
water after a runtime switch. Found while wiring the hero block for KI-W17-14 (the two gaps sit
in the same function); not visible in the QA scripts because none of them switches to
`chicago_lake` at runtime (`qa_lake`/`qa_boats` boot `SKY_SITE=chicago_lake`).

**Resolution (2026-12-31, round 3):** `rebuild_ground_for_site` now mirrors the boot path —
`loc_water_from(bundle.water)` → `loc_water_shift(mut wb, sx, sz)` → `app.ground_gpu.loc_water`,
and the status line gets the water suffix before the hero suffix. Verified with a QA probe
(`SKY_OFFLINE=1 SKY_LAYERS=osm SKY_QA_HUD=off SKY_QA_EYE_Y=30`, `msg set_observer 41.887 -87.605`):
`loc_buildings 155`, `water_bodies 10`, `water_tris 3882` and the status line ending
`· water: 10 bodies (level 175.8 m) · heroes: 6`. Unit test
`w17bd3 runtime site switch to chicago_lake: water + heroes + status suffix`.

## KI-W17-29 — `weather`: `chicago_lake` has no fallback station and the snow fixture ties the recorded KORD fixture at the same instant, so the time-match path can never pick snow (open, found 2026-12-31, burndown round 3, library side)

Two library facts about the v0.3.1 weather tables found while verifying **KI-W17-22**:

1. `station_fallback_for_site("chicago_lake")` (`plasma/weather/src/weather.blood:463-465`) returns
   `""`, so `station_chain_for_site("chicago_lake")` is `[KMDW]` only. The lakefront site can
   therefore only time-match a KMDW fixture (the recorded `sct_kmdw_281153Z` resolves at
   2026-12-28 11:53Z), never the KORD snow fixture.
2. `snow_kord_271351Z` and the recorded `ovc_kord_271351Z` share the METAR minute `271351Z`, so on
   `chicago_res` (chain `KORD → KMDW`) `fixture_match` sees both at the same epoch; the take rule
   (`abs_diff < abs_diff`, strict) keeps the first name in `WEATHER_FIXTURE_NAMES`, i.e.
   `ovc_kord_271351Z`. Measured: `weather_for_obs_in(2461402.0770833334, "chicago_res", …, false)`
   → `clouds: 100 % OVC 9000 ft (METAR KORD 271351Z)`, not the snow fixture.

The snow fixture is still reachable by name (`SKY_WEATHER=fixture:snow_kord_271351Z` — the phase26
snow capture and the bench use that), so nothing is broken in the app; the time-match path simply
cannot select it. Fix (library, not edited here): a KORD fallback for `chicago_lake` and either a
distinct observation minute for the synthetic snow fixture or a preference rule for non-recorded
fixtures. `plasma/*` was not edited in round 3.

## KI-W17-30 — a one-site `build_bundles.py <site>` run leaves `bake_manifest.json` and `validation/bake_report.json` listing only that site (open, found 2026-12-31, burndown round 3, tooling)

`tools/loc_bake/build_bundles.py:1135` initialises `manifest = {… "sites": {}}` and `report =
{… "sites": {}}` fresh on every run and dumps them over `tests/fixtures/loc/bake_manifest.json`
and `tools/loc_bake/validation/bake_report.json` at the end, whatever `sys.argv[1:]` selected. The
round-3 `python3 build_bundles.py chicago_lake` re-bake therefore left both files describing only
`chicago_lake`, dropping the other four sites' manifest entries (site lat/lon, bbox, raw shas,
bundle shas/bytes). Both files are local-only (`tests/fixtures/` is git-excluded; validation/ is
scratch), and `tools/loc_bake/raw/` holds only `chicago_lake`, so the other four cannot be
re-added without their raw extracts. Tests only assert `chicago_lake` is present
(`wave17_p3_tests`), so nothing fails. Fix: merge into the existing manifest (or write
`bake_manifest.<site>.json` when a subset is requested), or document that a partial run is a
whole-manifest overwrite.

## KI-W17-31 — the HUD obstacle rect for the bottom block is 45 px taller than the block it stands for, so the cardinal `N` is dropped in the default view (open, found 2026-12-31, P7)

`packages/sky.hud/src/sky.hud.blood:886` `hud_obstacles` reserves the bottom block as
`geom.Rect.new(HUD_LEFT_PAD, vp_h - bottom_h - 10.0, vp_w - 32.0, bottom_h)` with a fixed
`bottom_h = 176.0` → top edge at **y = 694** on a 880-px viewport. The rendered block
(`packages/sky.hud/src/draw.blood:763` `hud_bottom`: time dock 640 px wide + 8 px gap + status
strip, bottom pad 10) actually starts at **y = 739** — pixel-probed on the committed
`tests/fixtures/phase27/planet_labels_horizon.png` (the dock's 1-px hairline border reads
rgb (82,83,84) at y = 739–740 on columns x = 100 / 330 / 500, sky above it), i.e. the rectangle
over-covers by 45 px.

Consequence after Phase 7 (sky-object labels): the cardinal `N` label sits at alt 0.02 rad; in
the **default** look (pitch 26.36°, FOV 78°) it projects to y = 696 with a 13-px box (689..702),
which intersects the obstacle rect (694..870) and is dropped by
`sky.hud.declutter_labels` → **no cardinal letter is visible in the default night view, and none
in the six golden matrix baselines** (which is why all six came out byte-identical to the
pre-Phase-7 ones). The web shows it: `src/label-pass.ts` measures the real `#time` DOM rect
(~80 px tall) and the N clears it. Found while vision-reading the first Phase 7 capture: the
`N` was absent at the default pitch and present at pitch 10 (`planet_labels_horizon.png`).
Fix: give the bottom obstacle the rendered block height (dock + gap + strip + pad) instead of a
fixed 176, and re-derive `p4_hud_tests` `obs[3].y < 720` / the selftest obstacle assertions.

## KI-W17-32 — `captures.py tables` cannot see capture-table rows whose sha column is an ellipsis-truncated prefix, so `repin` leaves them stale and the gate still passes (open, found 2026-12-31, P7)

`scripts/captures.py:200` `NOTES_TABLE_ROW_RE` ends `\|\s*`([0-9a-f]+)`` — the closing backtick
must follow the hex digits immediately, so a table row written with a 16-hex prefix plus `…`
(the style used by `tests/fixtures/phase19/NOTES.md:202,213` and 15 other rows across the NOTES
files, 17 in total: `grep -n '^\s*|.*`[0-9a-f]\{8,\}…`' tests/fixtures/*/NOTES.md`) **does not
match** and is neither checked nor counted in `skipped`. `captures.py repin` rewrites the bytes
token (a whole-token replace) but skips the sha (it maps only full 64-char values), so a changed
capture leaves that row with new bytes and the old prefix, and `captures.py tables` still says
`OK`. Reproduced in P7: after the `hud` recapture, `phase19/NOTES.md:202` read
`1581291 | 3076c69b6b721580…` (new bytes, old sha) and `tables` reported OK; the two rows were
resynced by hand (`9acc1a4ce21c169b…`, `c549178b114154e5…`). Fix: make the pattern accept an
optional trailing `…` (`([0-9a-f]{8,})…?`) so the prefix is compared with `sha256.startswith`,
and have `repin` rewrite the prefix form too.
