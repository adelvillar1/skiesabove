# Skies Above — Blood app (Wave 16 Phase A — version **1.6.0**, DMG `dist/SkiesAbove-1.6.0.dmg` **147,377,846 B** sha256 `4ffe104d5473008806ef5e94a3a81bead36b35a734d8b75f4fb15c404ba5bf51`; engine pins: gpu3d **v0.35.0** `dff07f1`, terrain **v0.9.1**, facade **v0.11.0**, flora **v1.1.0**, texbake **v0.1.0**, weather **v0.2.0**; **383 tests**, selftest 98, 24 QA scripts + phase22, matrix 6/6 byte-identical, **171 manifest rows** (captures + sheets); bench rows recorded on a load1 2.88–4.57 host — NOT a quiet window, annotated)


## Wave 16 Phase A — renderer v2 switch and 1.6.0 (2026-12-30)

**App 1.6.0.** Pins: gpu3d v0.35.0, facade v0.11.0, terrain v0.9.1, weather
v0.2.0, flora v1.1.0, texbake v0.1.0. 383 tests (381 + 2 A-IId), selftest
98/98, QA scripts 24 + phase22 (all green), manifest **171 rows** (`captures.py
check` OK; guard PASS), matrix 6/6 re-seeded then byte-identical.

- **Renderer v2 default** — single-sample TAA v3 at 1× (`SKY_AA=taa`,
  `SKY_AA_SHARPEN=0.22`, 16-frame capture protocol warm-up; `SKY_AA=off` =
  MSAA 4× inside v2, `SKY_AA=ssaa` stills/GT); SSR and pane sheen off in v2;
  legacy 1.5.0 frame graph kept in-tree but internal-only
  (`SKY_INTERNAL_TEST=1 SKY_RENDERER=legacy`; `qa_legacy_c` 9/9, 10-row legacy
  sha table in `phase22/NOTES.md`, `scripts/legacy_guard.py`).
- **KI-W16-20 fixed — sharpen soft shoulder.** The display-only TAA sharpen
  (5-tap unsharp in linear light, same taps as gpu3d `process_sharpen`) now
  runs the app shader `SHARPEN_SOFT_MSL` with an exponential shoulder above
  the sRGB knee 0.93 (237 DN) toward ceiling 0.976 (249 DN): identity below
  the knee, no pixel reaches 250 DN. Night bright-pixel overshoot gone:
  `city_night`/`city_dusk`/`city_day`/`city_closeup` max RGB (249, 250, 252)
  with **0 scene px ≥ 250** (was scene px day 0 / closeup 1 / dusk 3 / night 18;
  `city_night` 26 px ≥ 250 any channel, `hdr_night_osm` 45 px, R max 255) and
  `hdr_night_osm` R max 249, 0 px ≥ 250. AC7 unchanged:
  1× TAA ref_diff 3.147 (baseline 3.161), sharpness 0.954 (floor 0.950),
  temporal −80.9 %, ghost 0.044 %; 2× TAA sharpness 0.974, temporal 82.6 %.
  Tests re-tightened: `phase3a1` R ≤ 250, `ph7` `mut_clip250 == 0` /
  `maxr ≤ 250`, `ground` `gt_sat_count_scene == 0` all four + ≤ 8 UI px,
  `phase5` glint core (246,245,244).
- **KI-W16-19 fixed — near-band door-capable variant.** New
  `sky.gpu.loc_kit_door_variant(style, variant, seed, h_m, ring, kit_near)`:
  a near-band (≤ 80 m) STYLE_GRID building whose variant 1 (2.1 m bays) fails
  the library R-DOOR 0.6 m kit-door margin resolves to the door-capable
  variant 2 (4.6 m bays) before walls/kit/relief are built. `kit_door_invalid`
  **4 → 0** at the phase21 protocol camera (qa_protocol_b 22/22:
  kit_door_invalid 0, kit_reject_no_wall/margin/bay 0, kit_doors 7); also 0
  on all sites. Side effects re-pinned: `qa_p4` relief/unit/AC
  chicago_res 7380/738/27 → 3900/390/15, golden 30200/3020/125 →
  16160/1616/65 (variant 2 has fewer relief windows); in-scene kit signs on
  the Loop near band render with real word cells (`sign_pos` now concatenates
  every KIT_SIGN group, `sign_tri` projected-triangle mask ROI).
- **Planar glass + D18/AC18 tinted reflective glazing + facade v0.11
  curtain-wall fill.** `glass_planes.blood` per-frame projected-coverage
  plane selection (K=1 default; K=2 when the second plane clears 15 %),
  half-res mirror pass (`mirror_ms` 1.52–1.66 ms K=1, 3.06–3.38 ms K=2) +
  rt_blend, analytic `EnvSky` env for glass (`SKY_GLASS_ENV=face` pre-fix),
  `curtain_panes`/`curtain_tris` curtain fill (`SKY_GLASS_FILL=off`,
  `SKY_GLASS_TINT=off` escapes), `SKY_PLANAR=off` escape.
- **G-buffer deferred ambient** — `AoPass.compute_gb` (tangent-plane rule,
  strength 0.6 @ 2.0 m, 16 samples, history off; `SKY_GB_AMBIENT=off`/`SKY_AO`
  escape). `gb_ao_ms` ≈ 0.3 ms.
- **Depth-equal decals live** — 1× depth-only road-receiver prepass, lift 0,
  eps 0.02 (`SKY_DECAL_MODE=lift` escape).
- **RT glass opt-in (`SKY_GLASS_RT=on`, default off)** — `rt_scene_build`
  (hi_res 512² slices ≤ 64), half-res trace + rt_blend upsample; chicago loop:
  18.95 MiB AS + 60.00 MiB slices + 10.73 MiB hit buffers = **89.68 MiB**,
  909,346 rays / 837,641 hits, `rt_ms` 2.69, `rt_build_ms` 25.4.
- **Structures enrichment (Phase D)** — OSM tags (`data/assets/osm_tags/`),
  Overture `building_part` (`data/assets/overture/`), real sign words from the
  15-word atlas on kit signs; escapes `SKY_OSM_TAGS=off`,
  `SKY_OVERTURE_PARTS=off`, `SKY_SIGN_WORDS=off`. Loop fixture:
  `multipart_bldgs` 7, `tag_heights_used` 106, `curtain_panes` 100,701.
- **Weather v0.2.0 spread bake** — `bake_deck_band` one band per frame, status
  `clouds: baking n/N`, 32 bands; QA scripts pump 36 `msg tick`.
- **Startup gate (A.11/AC13).** `first_frame_ms` printed; shader pipeline
  archive `<store>/shaders.archive` (`archive_enable` + `archive_save` after
  the first completed frame, `SKY_ARCHIVE=off` escape; A/B byte-identical).
  `scripts/first_frame.sh <site> 10` (steady-state with archive; archive-cold
  separate): p95 chicago 912.2, chicago_res 1016.0, chicago_ind 577.5, golden
  1091.3, synthetic 444.2 ms — all ≤ 1200 ms (load1 2.82–3.47 annotated);
  archive-cold 966.4/1076.0/627.7/1086.1/488.7 ms.
- **Bench (`BENCH.md §Wave 16`).** ABBA v2 vs legacy at 1×/2× on 5 sites,
  min/median/p95 wall+GPU, load1 annotated (host 2.88–4.57, StorageManagement
  70–87 % — NOT a quiet window). v2 1× p95: chicago_res 10.6–10.8, ind 7.1,
  golden 10.5, synthetic 5.7–6.1 PASS; **chicago day 16.9–17.2 MISS (gate
  16.7 by 0.2–0.5 ms)** (dusk 14.9–15.0, night 15.7–16.0 pass). v2 2× p95
  all ≤ 29.7 (gate 33) PASS → R-2X native TAA stays. A-IId planar coverage
  cache (KI-W16-24): coverage recomputed only when the camera moves > 0.35° /
  FOV > 0.5° (before: chicago 1× median 18.9–19.0, p95 20.0; after 15.8–16.0,
  16.9–17.2). All 171 captures byte-identical.
- **Memory.** `mem_texture_base_mib` 149.90–217.02 MiB across the five
  site/views (≤ 500 ceiling, ≤ 230 target) incl. the v0.11 sign atlas
  (+30 MiB decoded contract); `mem_render_targets_mib` 71.78 (1×) / 278.03
  (2×) with GB + velocity; RT opt-in structures 89.68 MiB ≤ 100.
- **Global capture regen + matrix.** 171 manifest rows: 140 changed rows
  re-pinned (`captures.py repin --change-tags aa,look,glass,facade,about
  --force --reason …`), 22 unaffected rows byte-identical guards; matrix 6/6
  re-seeded from an empty dir, second run byte-identical; 11 new phase22
  captures + 11 sheets (KI-W16-17: 18 null-command legacy sheets kept).
- **Docs.** `docs/capture-protocol-v2.md`, `docs/known-issues.md`
  (KI-W16-1..25),  `BENCH.md §Wave 16`, `NOTICE.md` (sign atlas, OSM/Overture
  enrichment), `packaging/NOTES.md` §1.6.0, skill
  `references/wave16-{l,s,a}.md`.
- **DMG 1.6.0.** `dist/SkiesAbove-1.6.0.dmg` **147,377,846 B** sha256
  `4ffe104d…` (≤ 175 MB); `hdiutil verify` VALID; mounted `-nobrowse
  -readonly`: plist 1.6.0 both keys, adhoc codesign ok, AppIcon.icns
  1,481,130 B, binary 6,903,488 B `79f60731…`, 94 `.bcn` in the bundle (111
  manifest ship=bcn rows minus 17 build-time terrain_materials), 0 PNG twins
  of bcn rows (kit 5 bcn / sign 2 bcn + sign_normal.png), NOTICE bundled;
  copied-out bundle runs: `qa_bundle_site` 41/41, `qa_bundle_weather` 9/9,
  `qa_about` 6/6 (bundle capture 994,103 B `f7e5079a…`), auto day capture
  1,054,800 B `607fd7f6…`.

### Remaining limits (measured, Wave 16 / 1.6.0)

- **Q7 reflection realism — KI-W16-14 (not gated).** Glass samples the
  analytic `EnvSky` (env face set retained for other materials) + half-res
  mirror; single-session leads only: `loop_tower_street` Q7 2–4 (median 3),
  `glass_closeup` 3, `loop_glazing_day` 2–2.5, `loop_street` 4; Q8 3–5.
  Two independent vision sessions were not achieved (single-session
  INSUFFICIENT). K=1 default drops the second tower face's reflection
  (`loop_tower_street` 4 → 2; K=2 restores it at 3.06–3.38 ms).
- **Planar share miss (AC10).** K=1 default area share: `loop_glazing_day`
  **15.5 %**, `loop_tower_street` **14.7 %** vs the ≥ 20 % target;
  `glass_closeup` 22.6 %, goldenhour/street 25.1 %. Mirror cost K=1
  1.52–1.66 ms (≤ +2.0 met), K=2 (2-plane mirror) 3.06–3.38 ms (> +2.0).
- **GB AO temporal noise — KI-W16-16.** 16 samples 0.3507 DN vs SSAO 0.2798
  (res_street_closeup 16-frame stack, changed px); 12 samples 0.3559;
  24 rejected (gpu3d `AO_SAMPLES_MAX` 16).
- **57 tall Loop buildings (≥ 100 m) have no upstream `building_part` rows**
  — 94 tall Loop buildings: 35 with parts, 32 multi-part, 57 single-mass
  fallback (Overture attach coverage: golden 5 rows, res/ind 0).
- **Sign atlas long words — KI-W16-6.** 15-word atlas glyph height
  126–140 px on long words (width-limited, fused strokes); short words read
  cleanly in-scene, long-word lettering was not cleanly legible in the
  library contact sheet; short real names are the fallback set (v0.11.1).
- **SSR opt-in only — KI-W16-21.** `ssr_ran off` in the v2 default; screen
  space reflections are not used with the analytic env; legacy keeps SSR.
- **18 legacy null-command sheets — KI-W16-17.** phase20/21 contact sheets
  kept as historical (cannot be rebuilt from the manifest); 11 new phase22
  sheets are live.
- **1× chicago day p95 16.9–17.2 ms** (gate 16.7) on a non-quiet host
  (load1 2.88–4.57); 2× all ≤ 33 ms; startup p95 all ≤ 1.2 s with load1
  2.82–3.47. Quiet-window re-run owed for the chicago 1× day row.
- **RT glass default off (`SKY_GLASS_RT=on` opt-in)**; RT structures 89.68
  MiB; 0G3 vision inconclusive (sheets UNSTABLE), env glass retained.

## Wave 16 Phase A — partial increment (2026-12-30; app stays **1.5.0**)

Renderer v2 frame-graph core landed on app `48fc152`+ (pins: gpu3d **v0.34.0**,
facade **v0.11.0**, terrain **v0.9.1**, weather **v0.2.0**, flora v1.1.0,
texbake v0.1.0):

- **Renderer v2 default** — single-sample TAA v3 at 1x (`SKY_AA=taa`, 0.2
  display-only sharpen, 16-frame capture protocol warm-up; `SKY_AA=off` = MSAA
  4x inside v2, `SKY_AA=ssaa` stills); SSR and pane sheen off in v2; legacy
  1.5.0 frame graph kept in-tree but internal-only
  (`SKY_INTERNAL_TEST=1 SKY_RENDERER=legacy`).
- **Depth-equal decals live** — 1x depth-only road-receiver prepass, markings
  at lift 0, `decal_depth_equal` gate eps 0.02 (`SKY_DECAL_MODE=lift` escape).
- **G-buffer deferred ambient** — `AoPass.compute_gb` (tangent-plane rule,
  strength 0.6 @ 2.0 m guard, history off; `SKY_GB_AMBIENT=off` → SSAO).
- **Weather spread bake** — weather v0.2.0 `bake_deck_band` one band/frame,
  status `clouds: baking n/N`, deck hash-identical to `bake_deck`.
- **Opt-in hooks** — `SKY_TONE=agx`, `SKY_TONE_LOOK`, `SKY_SHADOW_CASCADES=2`,
  `SKY_CASCADE_SPLIT_M` (defaults byte-identical).
- `docs/capture-protocol-v2.md`, `tests/wave16_tests.blood` (6 tests),
  `tests/fixtures/phase22/qa_{renderer_c,aa_c,glass_c}.script` + 3 QA
  captures; manifest 149 rows. Tests **369/369**, selftest 98/98.
- **Not in this increment** (see `docs/known-issues.md` KI-W16-1..6): planar
  glass + D18 tinted reflective glazing + facade v0.11 curtain-wall fill, RT
  opt-in wiring, first-frame gate, global capture regen / matrix re-seed /
  vision, quiet bench + memory table, 1.6.0 closeout + DMG, structures
  enrichment (OSM tags / Overture parts / real sign words).

## Wave 15b fix pass — orchestrator vision defects (2026-12-29)

App-only (`ground_gpu.blood`, `roads_net.blood`, captures/manifest/docs); **no
Plasma edits, no pin changes** (gpu3d v0.32.0, terrain v0.9.0, facade v0.10.0,
flora v1.1.0, texbake v0.1.0). `CHANGE SET: {facade, doors, signage, terrain,
roads, kerbs, markings, decals, materials, tone, flora, sward, sites, qa,
captures}`.

- **Sign day regression.** Our single-session lead first read the two panels;
  the v0.10 board is the same physical size as v0.9 (2.0 × 0.985 m + 0.12 m
  bracket, `sign_h_lock 0.985` on kitchen style), but facade v0.10
  `door_bay_variant` moved the BAKERY bay along the frontage so the old
  `kit_sign_closeup` camera saw it obliquely behind a relief pier, and the
  BAKERY atlas cell renders "BAKER" (Y at x≈1758–1806 inside cell x958..1890
  is missing in the render, both BCn and PNG) — filed **KI-W15-11** (facade
  v0.10.1). `kit_sign_closeup_day|night` reframed to the frontal COFFEE kit
  sign (`chicago`, X 97 / Z −26.1, yaw 270, pitch 0, FOV 42, eye 1.8): full
  word legible and natural, lead read day 4.5–5/5, night 5/5 (`sign_face_p99`
  215 at that camera, hot 0). `sign_day_v09_v10` / `sign_night_v09_v10`
  sheets rebuilt; QA `protocol_b` spill A/B stays on the old camera (19/19,
  +67.49 DN).
- **Dropped kerbs + tactile.** `ROAD_DROPPED_HEIGHT_M 0.0` /
  `ROAD_DROPPED_RAMP_M 1.75` now mirror terrain v0.9 (was 0.02 / 1.5);
  probe on chicago_res: all 4 picked crossing kerb zones drop to the ramp
  with 8–9 stations each, no raised station > 0.12 m at the approaches;
  tactile `road_tactile_tris 40` on every dropped corner, lifted by its own
  `ROAD_TACTILE_LIFT_M = 0.012` (KI-W15-3 restated: proud blister mat, not
  decal bias). `kerb_dropped` reframed to a 3.6 m oblique of the corner
  (124.16, 112.22, yaw 132, pitch −18, FOV 50, eye 1.6): tactile band + fan
  ramp + crossing bars, lead 4/5 (was 1.5/5).
- **Kerb face.** `kerb_straight` reframed 4 m off the kerb (115.36, 113.02,
  yaw 88, pitch −26, FOV 45, eye 1.55): gutter band/lip and wheel streaks in
  the adjacent lane read, lead 3/5 (was 2/5); kerbstone joints remain subtle
  (joint contrast lives in the terrain road_kerb lane texture).
- **Grass off asphalt.** 0.5 m road-occupancy mask rasterised from the
  road/junction/kerb/sidewalk/tactile meshes in `apply_osm_ground`;
  `ensure_osm` runs before `ensure_trees`; sward band (masked mesh builder,
  index fix), radial blade scatter and grass clumps are filtered
  (`road_mask_filter_layout`). chicago_res: 9,858 of 20,336 sward-band clump
  tris hit the mask; `ground_sward_horizon_tris` 20,336 → 10,914; junction
  captures clean.
- **Decals (KI-W15-2 root cause).** Wired the 1× depth-only prepass
  (`ctx.depth_target` + `draw_mesh_depth` + `set_decal_depth`) and verified
  the depth target populates (103,659 non-far px) but gpu3d v0.30's decal
  shader reconstructs view-z from `u.view_proj[2][2]`, which equals
  `A_p·V[2][2]` — only correct when the camera has no pitch/yaw (the
  library unit test camera). Gate passes only at ε ≥ ~1000 m; reverted to
  the 12 mm paint lift. KI-W15-2 restated with the exact library fix
  (gpu3d v0.33). Paint visible (`decal_on on`, `decal_px 1011`).
- **KI-W15-1 junction paint.** `junction_surface_mesh(..., paint=true)` +
  road_paint lane re-tested top-down: stripes shear into wedges (2/10) —
  clean apron + seam-side strip decals retained.
- **Stale phase20 sunface fixtures.** `res_golden_sunface.png` and
  `golden_golden_sunface.png` recaptured from the current tree by the global
  regen (sun probe 244.5–250) and repinned.
- **Regen/verify:** 122 manifest commands re-run; **55 capture rows changed
  sha** (139 affected / 7 unaffected; unaffected guard 7/7 PASS; captures
  check OK, 146 rows); 11 phase21 sheets rebuilt (old refs from `2ca35ae`);
  matrix 6/6; fresh verify `verify_fresh.sh` **all green** (blood check, 363
  tests, selftest 98×2, all QA scripts, matrix). DMG rebuilt at this commit:
  `dist/SkiesAbove-1.5.0.dmg` `dist/SkiesAbove-1.5.0.dmg` **145,773,235 B** sha256
  `98e34c2aa7846f8a8c55f6a3da755048dff9d6f61603bde9c2f32520f16e6305`
  (≤ 175 MB; previous 1.5.0 Wave 15 A build 145,769,956 B). `hdiutil verify`
  checksum VALID; mounted `-nobrowse -readonly`: `CFBundleIdentifier
  com.alejandrodelvillar.skiesabove`, `CFBundleShortVersionString` /
  `CFBundleVersion` 1.5.0, adhoc codesign ok, icon `75a66100…`, binary
  6,455,088 B `d4a5b451…`, **95 `.bcn` shipped** (kit 4 bcn, sign 3 bcn /
  0 PNG twins), NOTICE present, detach clean; copied-out bundle runs:
  `qa_bundle_site` 41/41, `qa_bundle_weather` 9/9, `qa_about` 6/6 (bundle
  capture 976,348 B `03f959f1…`), default auto day capture 1,019,118 B
  `45efe09c…`..

## Wave 15 Phase A — renderer v2 foundation: app **1.5.0** (2026-12-29)

`CHANGE SET: {facade, doors, signage, kit, terrain, roads, kerbs, markings,
decals, materials, bcn, flora, trees, sward, shrubs, sites, probes, light-rig,
dome-key, look, exposure, sky-radiance, frame-graph, tone, shadows}`. Engine
pins: **gpu3d v0.32.0** `30760df` (combined G-buffer+velocity, BCn upload,
decal depth gate, shadow cascades, tone curves), **facade v0.10.0** `d0182bf`
(2048² kit atlas + 2048×1024 sign atlas, recessed doors + R-DOOR, spill
quads), **terrain v0.9.0** `6fff134` (arc-length kerb UVs, gutter band,
dropped kerbs + tactile, six road lanes, decal markings, wear normal,
`DemPatch`), **flora v1.1.0** `4421a67` (hero v11 Full/Light, sward 12–30 m
band, ground detail tiles), **texbake v0.1.0** `575f0b6` (new submodule);
weather v0.1.1 unchanged.

- **A.1 BCn pipeline.** New `tools/bcn_bake` (Blood; deps `texbake`, `png`)
  bakes `data/assets/**` per rule T1 → `data/assets/bcn_manifest.tsv` (**310
  rows, 112 ship=bcn**, 45 gate failures, 158.6 MB PNG → 82.6 MB shipped
  `.bcn`, 57 s release). Forced families: kit/sign atlases, terrain
  ring/road/detail, material maps; CPU-transformed facade families (`*_wall*`,
  `*_storefront_lights`) never ship BCn. Loader choke point
  `upload_tex_any` (`.bcn` preferred via `gpu3d.bcn_parse` +
  `texture_from_bcn`; PNG fallback), `SKY_BCN=off` forces PNG twins;
  `bcn_textures` 54 / `bcn_mib_saved` 82.5 MiB (chicago_res day), 53 / 82.2
  (chicago night), 45 / 45.5 (phase3) — BCn trims the first frame by ~355 ms
  on chicago_res day (858 vs 1214 ms). BCn on/off renders mean |Δ| 0.127 DN
  (`res_day`) / 0.069 (`res_street_closeup`). Disk is **neutral** (KI-W15-6);
  `package_dmg.sh` ships the `.bcn` and drops the PNG twin for every
  `ship=bcn` row (PNG twins stay in the repo for the A/B).
- **A.2 Kit/sign wiring.** kit 2048² albedo/normal + 1024² ORM/emissive, sign
  2048×1024 albedo/emissive + 1024×512 normal (`KIT_TEX_BYTES` 41,943,040);
  recessed doors (`OSM_GROUP_KIT_RECESS`, reveal 0.20 m, interior 0.40 m, cast
  shadow), spill pools (`OSM_GROUP_KIT_SPILL`), R-DOOR: `kit_doors 36`,
  `kit_door_invalid 0`, recess 72 tris, spill 28 on chicago_res day (9 / 0 /
  18 / 24 on the night sign camera). Sign gain 0.40 → night `sign_face_p99
  211` (≤ 215), `sign_hot_px 0` (≥ 235), in-process spill A/B `sign_spill_dn
  +67.49 DN` (≥ 6, `SKY_SIGN_SPILL=off` escape).
- **A.3 Terrain wiring.** Six road lanes + `.bcn` (asphalt / apron / gutter /
  kerb / tactile / paint), arc-length kerb UVs (`kerb_face_uv_mode
  arc_length`), tactile strips (`road_tactile_tris 40`), decal markings
  (`strip_decals 9111`, `junction_paints 220`). Two integration defects found
  and resolved in the regen: (i) terrain v0.9 `junction_surface_mesh(..., paint
  = true)` junction-paint cell shears into white wedges over merged rings
  (terrain KI-48) → the junction now draws with the clean apron lane (`paint =
  false`, `road_apron_albedo/orm`) and strip decals carry the paint
  (KI-W15-1); (ii) the gpu3d v0.30 depth-equal decal gate discarded every
  marking fragment in the 4× MSAA HDR path (byte-identical to
  `SKY_DECALS=off` with 18,662 tris drawn) → paint quads are drawn
  depth-tested, `depth_write = false`, lifted `ROAD_DECAL_BIAS_M = 0.012 m`
  (KI-W15-2, open; Wave 16 to fix the gate); the tactile strip (flush 0.0 m at
  road lift) got the same 12 mm lift (KI-W15-3).
- **A.4 Hero coverage LOD + flora v1.1.** `hero_projected_px`, `hero_level_boot`
  (Full when px ≥ 240 or dist ≤ 12 m, NaN → Light) and `hero_level_step`
  hysteresis (< 180 px && > 14 m) in `ground.blood`; boot-time selection in
  `ensure_trees` (KI-W15-4). phase3 FOV 36: 5/5 hero sites Full,
  `hero_projected_px 1134.5`, hero v11 tris 188,038; sward band 20,336 tris
  (harbor blend ring retired, `ground_sward_blend 0`), ground detail tiles
  baked + copied (33 flora files).
- **A.5 Probes in captures (KI-46).** The static-view dirty-key skip stalled
  the deferred probe bake; `sky_hdr`'s key now stays dirty while
  `probe_bake_pending`, and both the env capture and QA capture paths pump to
  completion (`probe_steps_capture 4`, `valid 921` on chicago_res; max steps
  `SKY_CAPTURE_PROBE_PUMP`). `qa_light` asserts the count after the capture.
- **A.6 Single day-phase (KI-40).** `sky.gpu.day_phase_weight(sun_alt_deg)`:
  0 ≤ −0.5°, 1 ≥ +2.0°, smoothstep between; dome MSL mixes the radiance dome
  by the weight (`sky_day_phase_uniforms`), ground rig consumes the same `w`
  (`day_phase_w`); `light_rig_kind` = **v13**; `SKY_DAYPHASE=v12` restores
  the legacy mixed path; day/night rigs identical to legacy (tests).
  `scripts/make_tod_strip.py` + manifest command re-make `phase18/tod_strip`
  (20:15 CD: crushed px 54,006 → 11,588).
- **A.7 QA + tests.** New QA verbs (bc n/kit/sign/decal/hero/day-phase/memory)
  + `msg spill|sign_gain|spill_gain`; **`tests/fixtures/phase21/qa_content_c`
  23/23, `qa_protocol_b` 19/19, `qa_hero_lod` 15/15**; existing QA updated
  (qa_ground 48/48, qa_terrain 32/32, qa_light 27/27); new
  `tests/wave15_tests.blood` (9 tests). Tests **363/363** (`--release`, no verdict cache; `tests/wave15_tests.blood` 9 new), fresh-copy verify passed: check ok, selftest 98/98 ×2, 24 QA invocations (the 21 prior + phase21 23/19/15), matrix 6/6, captures check OK 146 rows.
- **A.8 Captures.** 146 manifest rows (was 127): +4 captures
  (`phase21/kerb_straight`, `kerb_dropped`, `hero_tree_full_5m|10m`), +4 QA
  captures, +11 sheets under `phase21/sheets/`; vocabulary +`bcn`, `decals`
  (50 tags); one global regen (two passes — the first exposed the junction/
  tactile defects); 119 of the 127 old rows changed, 8 byte-identical
  (`phase18/saturn_zoom` + 7 historical phase20 sheets); `captures.py check`
  OK 146 rows, `affected` 146/146, `guard` PASS; matrix re-seeded 6/6
  byte-identical (`report.json` `fa9081d8…`). Vision: single-session reads
  logged INSUFFICIENT (`phase21/VISION.md`, `vision_scores.jsonl`) — doors
  2/5, sign day 2.5/5, sign night 3/5, kerbs 2/5 `roads_closeup` / 3/5
  `kerb_dropped`, hero 3.5–4/5, junction 3/5 markings + 4/5 kerbs.
- **A.9 Bench/memory.** Loaded host (load1 3.5–4.8, NOT QUALIFIED): 1× steady
  median wall 9.1–14.6 ms, 2× 19.9–29.0 ms; first frame 0.41–0.90 s; memory
  `mem_texture_base_mib 197.69` (res day) / 178.44 (fixture), render targets
  71.78 — ≤ 230 target PASS. Full table `BENCH.md` §Wave 15.
- **A.10 Closeout.** About 1.5.0; NOTICE kit-raw courtesy line + texbake;
  `docs/known-issues.md` KI-W15-1..9; skill `references/wave15-{l,c,s,a}.md`.
  **DMG:** `dist/SkiesAbove-1.5.0.dmg` **145,769,956 B** sha256 `bccd94bf230ae88d45428e470c831f4954be6a8b251e4904df8469446e3f188c` (≤ 175 MB); `hdiutil verify` VALID ("dmg verify ok"); mounted `-nobrowse -readonly` → plist id `com.alejandrodelvillar.skiesabove` + 1.5.0 in both version keys, adhoc codesign ok, icon `75a66100…`, binary 6,455,088 B `0bfc7556…`, 95 `.bcn` shipped (kit 4 bcn / 0 PNG twins, sign 3 bcn / 0 PNG, terrain lane twins 0 / 12 bcn, 45 wall PNGs kept), NOTICE present, detach clean; copied-out bundle `qa_bundle_site` 41/41, `qa_bundle_weather` 9/9, `qa_about` 6/6 (bundle capture 976,348 B `03f959f1…`), auto day capture 1,019,118 B `45efe09c…`. Details `packaging/NOTES.md` §Wave 15.
- **Spike verdicts (AC10).** R-AA = **TAA v3** (0AA4; capture protocol v2
  recorded; 2× wall p95 GATE-UNVALIDATED under load); R-CLOUD = **deck stays**
  (0W3 NO-GO); R-GLASS = **provisional PLANAR-DEFAULT / GATE-UNVALIDATED**
  (15.8 single-session; second-session result appended when delivered);
  R-TONE = pending (0S4, Wave 16 only).
- **Remaining limits (Wave 15 closeout):** terrain junction-paint cell unused
  (KI-W15-1); gpu3d decal depth-equal gate open (KI-W15-2, 12 mm paint bias);
  hero R-LOD boot-time only (KI-W15-4) and hero capture camera fixed 14.5 m
  from the fixture (KI-W15-5); BCn disk-neutral (KI-W15-6); sign spill is a
  localized night wash (+67 DN over changed px) that reads weak in a full
  frame (KI-W15-7: 3/5 vision); kerb-face joints/gutter band weak at 1.4–1.6 m
  eye vision read (2/5 on `roads_closeup`; 4/5 on `kerb_dropped`); doors
  recess stays shallow under texture smear (2/5); two-scorer vision gates and
  the 1.2 s first-frame / p95 perf gates stay open (single-session reads only,
  loaded-host bench).


## Wave 14B A2.4 — app content integration (2026-12-29, app `111d84f`+)

`CHANGE SET: {facade, doors, signage, terrain, roads, kerbs, markings,
materials, tone, flora, trees, sward, shrubs, sites, kit}`. No DMG (closeout C1
next).

- **Pins:** terrain **v0.7.0 → v0.8.0** (`f20a361`, one bump) + road tile
  re-bake (`road_albedo.png` 1,763,393 B `7499103e…`, `road_orm.png` 1,837,341 B
  `ff269a51…`; the other 20 tile PNGs byte-identical); gpu3d stays **v0.18.0**
  (v0.19.0 is the 1.6.0 line), facade v0.9.0, flora v1.0.0.
- **Kerbs / gutter / clips / wheel gain.** `terrain.kerb_profile_for` →
  8-column profile (0.24×0.15 m kerbstone + 0.30 m gutter pan 5 mm above the
  asphalt, dropped kerbs at the 4 zebra zones), `ROAD_KERB_HEIGHT_M` 0.15,
  `ROAD_KERB_GUTTER_W_M` 0.30, `ROAD_KERB_PROFILE_COLUMNS` 8, ribbon
  `KERB_WIDTH_M` 0.24 / `KERB_HEIGHT_M` / `SIDEWALK_LIFT_M` 0.15;
  `face_road_fix` + `clip_over_carriageway` ON. Wheel gain **0.45** / band
  half-width **0.30 m** (re-baked). chicago_res: kerb **161,925** tris
  (122,154), sidewalk **79,810** (81,436), clips 2,573 tris, planar aprons 112.
- **KI-38 closed (junction smear).** Junction polygons now take planar apron
  UVs (`terrain.apron_uv_mode(ROAD_UV_ROLE_APRON)` + `apron_strip_uvs`, u
  0.15–0.85) instead of world UVs `(x/8, z/8)`; world-UV path kept as the
  fallback branch. `junction_res` region (544..640, 640..736): mean luma
  **40.65 → 46.62** (strip control 48.01), px < 30 DN **17.80 % → 4.55 %**
  (control 2.01 %), px < 25 DN **13.77 % → 1.32 %** (control 0.35 %), no
  contiguous dark cell (aggregate speckle only). Absolute gate note: no clean
  top-down control in repo → probe + strip control reported (gate
  UNVALIDATED), region probe pinned in NOTES.
- **Facade v0.9.0 kit units.** 4 atlas PNGs + `kit_atlas.json` + `SOURCES.md`
  copied byte-identically to `data/assets/facade_kits/` (10 MiB decoded
  atlas). `add_building_polygon_kit` on the near band (≤ 80 m):
  chicago_res **1,228 tris** / 12 doors 8 signs 8 cornices 3 shutters 8
  awnings; loop 594; golden 3,226; ind 158 (gate ≤ 8k). Emissive map bound on
  `kit_sign` only (`KIT_SIGN_EMISSIVE_GAIN 0.40`; night capture **0 px ≥ 235**
  DN, max luma 227), awning alpha_test, all kit draws `cast_shadow = false` +
  skipped by the shadow pass. `SKY_KIT=off` → procedural fallback (A/B
  22,803 px, max 223).
- **Flora v1.0.0 hero v10 + sward horizon.** Hero band (≤ 25 m) uses
  `build_tree_v10_hero(..., .Full|.Light)` with `hero_level_boot` /
  `hero_level_step` hysteresis **14 m out / 11 m in**; **all hero sites sit
  14–17 m out → Light at boot (Full never built by a capture, test-covered)**.
  Tri delta: chicago_res +6,360 (29,048 vs 22,688), phase3 fixture +36,320,
  phase13 +42,680 (≤ +150k). Sward horizon feather band 22–40 m: 1,051 clumps
  / **16,816 tris** per loc site (chicago_res/chicago/golden/ind), tint
  `sward_band_colour(mat_grass_albedo.png)` = (0.939, 0.593, 1.350), 1/r
  height, `cast_shadow = false`; dry tufts unchanged. v9 stays only for
  `LOD_MID`.
- **Captures.** 7 new phase20 captures (`doors_closeup`, `kit_sign_closeup_day`
  / `_night`, `kerb_closeup`, `glass_sheen_closeup`, `hero_tree_5m` / `_10m`)
  + 7 contact sheets (`phase20/sheets/`: probes/sheen/shadows/kit pairs, kerbs /
  hero / junction before-after) → manifest **127 rows** / **48 tags**
  (`+kit +doors +signage +sheets`); `phase20/VISION.md` frame guide. Tag
  widening: the sky view-card rows and about_hud/site_chips render the
  landscape behind the card → declare `terrain,flora,trees,sward,shrubs`.
  Affected 120/127, unaffected 7 (list in NOTES); 76 commands, 104 changed
  rows; repin 98 + `--force --reason` record; matrix re-seed **6/6
  byte-identical** (`report.json` `fa9081d8…`); check OK, guard 7/7 PASS;
  stale-pin scan 0.
- **Probe re-anchors:** `phase3b` near-foliage box → (140..220, 640..720)
  (hero v10 Light thins the old crown: 137.9 luma), `wave13p3b` res_goldenhour
  horizon-band sat ≥ 0.24 → ≥ 0.22 (0.2303).
- **Perf / memory (loaded host, NOT QUALIFIED).** chicago_res 1× HDR bench
  5 runs (`load1` 5.01–5.31): day steady wall min/median/p95 **5.6 / 6.3 /
  6.8 ms** (max 6.9), GPU 2.8, Σ passes 3.8–4.0, first frame 1,010–2,681 ms
  (ground build 954–2,565; cold bundle read dominates). `tris_last` 898,604
  (+62,549). `mem_texture_base_mib` **222.19** (day) / **227.19** (night) +
  10 MiB kit atlas; facade bytes unchanged; headless day capture peak RSS
  **412.2 MiB** (≤ 500 MiB).
- **Verification.** `blood check` ok; **352/352 tests**; selftest 98/98 ×2;
  21 QA invocations all pass; matrix 6/6; `captures.py check` OK (127 rows),
  selftest 26/26; fresh `verify_fresh.sh` **PASS** (log
  `~/.hermes/cache/scratch/wave14b-a24/notes/verify_fresh.log`).

## Wave 14B A2.3 — app integration, engine baseline (2026-12-29, app `07a3cc1`+)

`CHANGE SET: {probes, light-rig, tone, sky-lines, sky-points, stars, glass,
env-face, ssr, sheen, facade, shadows, frame-graph, weather}`. No DMG.

- **Pins (one app repo, three submodules):** gpu3d **v0.16.0 → v0.18.0**
  (`267946a`; v0.17 `depth_write`/`pane_sheen`/`shadow_half_extent_for` + v0.18
  P1 plumbing, defaults byte-identical to v0.17), facade **v0.8.0 → v0.9.0**
  (`231c3e2`; `wall_mask_split`/`orm_pane`/`orm_open` contract), flora
  **v0.9.0 → v1.0.0** (`461474a`, pin only — hero usage is A2.4); terrain stays
  **v0.7.0** `e837403`. `TargetOpts { depth_only }` literals fixed in
  `sky_hdr.blood` + `ph7_sky_tests` at `blood check`.
- **KI-37 closed (line-ribbon depth write).** `o.depth_write = false` on the
  constellation-line ribbons (`sky_hdr.blood`): a blended ribbon at
  `LINE_SPHERE_RADIUS` (~1297 m) tested **and wrote** depth ahead of the
  1.6–2.1 km ridge, punching a sky-coloured seam. `wave13p3` seam probe
  **186 → 0 px** on the recaptured `phase17/golden_day.png` (0 across the
  wave-14 JD sweep; the 0K spike's `SKY_LINES=off` control gave 0 px in the
  same band); ridge luma/terrain path unchanged.
- **Pane sheen + ORM mask split.** `orm` now uploads the baked **pane** mask
  (sheen input); a second 512² `orm_open` tile carries the **opening** mask for
  the near-band `alpha_test 0.5`/`alpha_from_orm` cut and the shadow caster
  (facade v0.9.0 contract, mirrored app-side by `wall_alpha_split` so the
  opening-mask bytes equal HEAD). `MeshOpts.pane_sheen` (strength **0.8** /
  power **5.0**) on glass-style `UPPER` (mid band) + `UPPER_NEAR`/`UNIT`
  (near band); `SKY_SHEEN=off` skips every flag. `glass_closeup` day: 117,933
  px changed, mean **4.66 DN**/max 138 (right glass-tower band mean 5.35,
  p90 17; 0G's grazing-slab region +16.4 DN), hot ≥235 **10 → 10**, max
  channel **226** (≤ 232 gate kept); `res_day` sheen-on = sheen-off
  byte-identical (no glass-style groups in that view). Golden `glass_closeup` (JD
  2461213.516227): right-band hot **3,750 → 6,767** (+3,017, ~+3.0k) inside
  the existing band, peak **245 unchanged** — recorded as an accepted
  golden-hour limit. Memory **+1 MiB per style set** (9–12 sets:
  `facade_tex_bytes` 106,561,536 → **115,998,720**; 512² ORM-open tile).
- **Probes default ON (D8).** `SKY_PROBES` now defaults ON; `SKY_PROBES=off`
  restores the pre-flip path (`res_day` `cc74c499…` byte-exact; `enhanced_day`
  11 px × 1 DN residual from the gpu3d v0.16→v0.18 bump, recorded).
  Vegetation opt-out unchanged (`FLORA_PROBES=false`, `TERRAIN_PROBES=true`,
  9 foliage sites). chicago_res probe bake: 1024 probes, **921 valid**,
  62–167 ms loaded (script expect band 120 ± 100 ms).
- **Shadow extent wired (0S2 / S1).** `shadow_half_extent_for` → 280 m at
  sun ≥ 15°, linear to 560 m at ≤ 8° (`shadow_config_extent_v12`), pinned by
  `SKY_SHADOW_EXTENT=280`; extent change invalidates the cached map. Day and
  night captures **byte-identical** under the change (`res_day`
  `cc74c499…`, `res_night` `c065b8f6…`); golden-hour changes (glass-golden
  sheen-off `315dd8a2…` vs extent-280 `b5a25712…`).
- **Change-scoped recapture.** `captures.py affected` **111/113**; 85 unique
  commands rendered 104 rows (**91 changed**, 13 unaffected-in-set rows
  byte-identical: 5 galaxy + 5 solar + 2 planet zooms); matrix re-seeded from
  an empty dir and confirmed **6/6 byte-identical** (`report.json` unchanged
  `fa9081d8…`); `repin` 91 rows, `guard` **2/2 PASS**, `check` **OK (113
  rows)**. Vocabulary + `probes`/`sheen`/`shadows` (**44 tags**).
- **Verification.** `blood check` ok; **347/347 tests** (`--release`,
  `BLOOD_NO_VERDICT_CACHE=1`, +`wave14b_a23_tests` 7); selftest **98/98 ×2**;
  **21 QA invocations** all pass (qa_ground 48/48, qa_terrain 32/32, qa_light
  29/29 re-pinned for probes ON); `captures.py` check/selftest 26/26.

## Wave 14 Phase A — bench attempt (NOT QUALIFIED, waived), probes vegetation row, cheap wins (2026-12-29)

App-only, on `bfe3e7e`; no Plasma edits, no pin changes, no DMG. `CHANGE SET:
{bench, probes, light-rig, tone, hud, panels, weather, env-face}`. Full numbers:
`tests/fixtures/phase20/NOTES.md`, `BENCH.md` §Wave 14 Phase A.0.

- **A.0 qualified bench — NOT QUALIFIED, waived per plan D2.** Three windows
  attempted (06:28:45 / 06:33:34 / 06:57:08 CST): w1 aborted at run 5 and w2
  at run 4 on `load1 = 2.05` (WindowServer 27–38 %, `Storage.appex` 15 %, a
  live `/Applications/SkiesAbove.app` window launched via Siri 06:30:11 at
  16.5–38 % CPU, `screencapture` 6.5 %); w3 timed out waiting for `load1 < 2.0`
  (StorageManagementService 71 %, `ApplicationsStorageExtension` 99 %,
  WindowServer 43.7 %, Firefox + GPU helper 15–16 %). A full annotated pass
  ran 06:35:40–06:38:18 at loads **2.81–3.96**:
  1× day wall 3.4–6.3 ms, dusk 4.3–6.7, night 5.2–6.4 (GPU 1.6–5.0); 2× day
  10.6–14.1; first frames 456–839 ms; bubble median 0.4–0.6 ms (≤ 0.6
  boundary, loaded); ABBA batch off→on day wall 7.3→5.5 (−1.80 ms), GPU
  3.6→2.8; probes off→on GPU +0.20 / +0.10 / +0.00 (day/dusk/night, loaded;
  sum-passes +0.10 / +0.10 / +0.00); cloud off→SCT GPU +1.10 / +1.90 / +1.20.
  `H` not qualified: `H_annotated = 8.0 − 6.3 = 1.7 ms`, waived headroom with
  the 0.5 ms margin **1.2 ms**. **`SKY_PROBES` default stays OFF.**
- **A.1 probes vegetation row.** `sky.gpu.FLORA_PROBES = false`,
  `TERRAIN_PROBES = true`; all 9 foliage / ground-cover draws set
  `o.probes = FLORA_PROBES` (terrain rings opt in, facade groups keep
  `probes = true`). `SKY_PROBES=off` captures equal HEAD bytes
  (`res_day` `cc74c499…`, `res_goldenhour` `74344bcf…`). Bottom-band luma
  delta probes-off→on: `res_day` **−0.83 DN** (bottom third; −0.38 bottom
  20 %), `res_goldenhour` **−3.25 DN** (bottom third) / **−3.58 DN** (bottom
  20 %) / −0.06 (bottom 10 %) — target ≤ 4 DN met (0B was −11.01). Q6 typed
  read (same reviewer; unchanged control `loop_day` scored 2): `res_day`
  2→3 (+1), `res_goldenhour` 2→2 (no regression; long shadows still absent).
- **A.2a HUD footer glyph +2 px.** `sky.hud.HUD_FOOTER_FONT_PX` 9.5 → **11.5**
  (both status-strip text styles), QA expect `hud_footer_font_px`;
  `phase18/hud_footer.png` 1,627,443 B `9c57139d…`, 3 rows in the pill,
  legibility crop **4/5**. Re-pinned the **40 `hud`-tagged rows** (34
  non-matrix captures + 6 matrix baselines; matrix re-seeded from empty dir
  and confirmed **6/6 byte-identical**, `report.json` unchanged `fa9081d8…`,
  HUD-band-only change 2.9 %/4.0 %); all 71 non-HUD captures guarded
  byte-identical.
- **A.2b live weather fetch (one-shot, scratch only, not committed).**
  `SKY_ALLOW_NETWORK=1 SKY_WEATHER=live SKY_SITE=chicago_res`: AWC METAR KORD
  http 200 / 559 B / 1.16 s and Open-Meteo http 200 / 552 B / 0.25 s; cached
  `KORD.metar.json` + `KORD.openmeteo.json` under `<store>/cache/weather/`;
  cached read-out `clouds: 100 % mid (Open-Meteo 2026-12-29 12:45Z forecast)`
  (cover 100 %, 2 layers). **Finding (not fixed):** boot passes
  `std.sys.Clock.now()/1e9` ("arbitrary fixed point", not epoch) as `now_s`
  to `weather_resolve`, so a live capture resolves `clouds: none (no weather
  data)` at boot; after a JD change near now it resolves correctly
  (`weather_refresh_for_jd` uses the JD-derived epoch). Fix candidate
  `now_unix_ms()/1000` for app integration A.
- **A.2c `tod_strip` 20:15 probe (Sun +1.4°, JD 2461213.552083).** Mixed
  path confirmed: the dome is on the physical Preetham radiance path
  (`sunAlt > −0.005`) while the ground lighting terms stay **keyed v12**
  (`rig_light` → `ground_lighting_rad` = `ground_lighting_occ` + radiance
  haze/ridge palette only): `light_sun_rgb=(0.3602, 0.1382, 0.0972)`,
  `light_exposure=1.12`, `light_softness=1.40`, `sky_rad_expo=1.12`,
  `sky_rad_bloom=1.7027`. Pixels (radiance vs `SKY_SKY_RAD=off`): top-30 %
  luma 113.0 / R−B −27.5 vs 175.2 / +30.6; bottom-30 % 95.0 / dark(<25)
  26.0 % vs 89.7 / 28.7 %. Not fixed (needs the global low-sun ground rig
  re-calibration) — recorded as a Wave 14 0S2 follow-up.
- **A.2d env 512² A/B (`SKY_ENV_PX=512`).** Hook + `ENV_FACE_PX_512`,
  `env_atlas_pair_mib` (pair 3.0 → **12.0 MiB**; 128² 0.75). Steady
  (chicago/loop, loaded, median of 3): day wall 4.7 → 4.8, GPU 2.0 → 2.1,
  capture-frame `env_ms` 12.6 → 15.9, dusk 6.0/4.1 → 6.0/4.2, night 5.7/3.8 →
  6.1/4.0. Pixel diff 256²→512²: `glass_closeup` mean |Δ| 1.84, 6.77 % px
  > 8 DN; `loop_day` 0.89, 2.74 %. Q7 read (this reviewer): `glass_closeup`
  2→2, `loop_day` 2→3. Not adopted; numbers handed to spike 0G.
- **Tests/docs:** `tests/wave14pa_tests.blood` (4 tests: probes opt-out,
  footer size, env 512 + pair memory, QA verb); `BENCH.md` §Wave 14;
  `tests/fixtures/phase20/NOTES.md`; `phase4/matrix/NOTES.md`,
  `phase4/NOTES.md`, `phase19/NOTES.md` hash tables; pinned hashes in
  `p5_picker_tests`, `p6c_clock_locate_tests`, `p6d_dome_gradient_tests`.

## Wave 14 hotfix — night playback "flashes of light" (2026-12-29)

App-only, on `a6e8f4f`; no Plasma edits, no pin changes, no DMG. Owner:
*"when moving around in night mode there are some weird flashes of light in the
app"*. Root cause (code-confirmed): the HDR sky-cloud cache key in
`packages/sky.gpu/src/sky_hdr.blood` compared the **exact** JD + Sun alt/az, so
while the clock played every tick released the star / Milky Way / dust / body
point clouds and line meshes, rebuilt and re-uploaded them (~30×/s); the gpu3d
point vertex shader has no size clamp, so a frame that read a released /
recycled / half-written point buffer painted a giant soft sprite (the flat
luma-245 plateau + round rim in the screenshot). Fix: **quantized cloud key**
(`CLOUD_JD_STEP_DAYS = 1/1440`, `CLOUD_SUN_BUCKET_DEG = 0.25`,
`CLOUD_COVERAGE_BUCKET = 0.01` — build values stay exact, captures unchanged),
**deferred release** (replaced handles go to `retire_clouds`/`retire_meshes`
and are freed only after `batch_end` + present; upload failure keeps the old
handles; `sky_hdr_release` drains; ground-pass failure no longer returns with
the frame batch open) and a **size clamp + NaN guard** in `sky_cloud_push`
(`SKY_POINT_SIZE_MAX_PX = 1024`, NaN/±Inf/≤0 → 0).

- **Regression test:** `tests/fixtures/phase20/qa_night_play.script` — Thicket
  Court (29.68 N, 95.90 W), JD 2461404.0230, DAYLIGHT off, 20 × `advance 0.5`
  (10 s simulated at 1×) with 4 look changes: **15/15**; `sky_cloud_rebuilds`
  4 (setup) → **5** (one quantization rebuild ≈ 6.5 s in), pre-fix 24; new QA
  expects `sky_cloud_rebuilds`, `sky_sizes_max`, `sky_sizes_clamped`,
  `sky_retire_pending`, `sky_point_size_cap`. `sky_sizes_max` 950.1 px (Milky
  Way outer-glow halo — legit, under the cap), `sky_sizes_clamped` 0,
  `sky_retire_pending` 0.
- **Evidence:** 5 sweep frames + the 10-frame w14-flash repro re-run
  (`~/.hermes/cache/scratch/w14-flashfix/out/`): center-sky largest luma ≥ 150
  blob = **18 px** (a star), no blob in any frame. Captures: `captures.py
  check` OK (111 rows), `guard --change-tags sky-points,night-sky` PASS; the 38
  `SKY_CAPTURE_PNG` sky-risk rows re-rendered with the hotfix binary →
  **38/38 byte-identical**.
- **Tests / verify:** `tests/wave14flash_tests.blood` (6 tests); fresh
  `verify_fresh.sh`: check ok, **335/335** tests, selftest 97 ×2, 21 QA
  invocations unchanged, matrix 6/6 (`report.json` unchanged),
  `captures.py selftest` 26/26. KI-71 (gpu3d `g3d_points_vs` size clamp +
  deferred-release contract) recorded in `docs/known-issues.md` for the next
  library bump. Details: `tests/fixtures/phase20/NOTES.md` §Hotfix.

## Wave 14B Phase R — gate feasibility, sun-facing golden captures, boot stamp fix, junction smear isolated (2026-12-29)

App-only, on `f21df0c`; **no Plasma edits, no pin bumps** (gpu3d stays
v0.16.0), no DMG. `CHANGE SET: {hud, weather, light-rig, look, qa, sunface}`;
only two captures were added — all 111 existing captures are a byte-identical
guard (`captures.py guard --change-tags sunface` → 111/111). Full record:
`tests/fixtures/phase20/NOTES.md` §Wave 14B Phase R.

- **R.1 gate-feasibility rule (skill).** A gate may fail a candidate only after
  a known-good control passes it in the same run (baseline-with-oracle,
  injected improvement, analytic bound); otherwise the run is
  `GATE-UNVALIDATED` (exit 3), never a candidate FAIL. Full rule + the five
  Wave 13/14 false negatives, metric definitions and the two-scorer vision
  protocol live in the maintenance skill (`references/gate-feasibility.md`,
  `metric-definitions.md`, `vision-judge-protocol.md`,
  `scripts/qa_metrics.py`, `scripts/vision_sheet.py`); `SKILL.md` carries the
  pointer. Selftests: `qa_metrics` **18/18**, `vision_sheet` **9/9**.
- **R.2 sun-facing golden captures (new, 111 → 113 rows).**
  `phase20/res_golden_sunface.png` (1,026,416 B `254dd6d1…`) and
  `phase20/golden_golden_sunface.png` (1,263,773 B `9acc12b2…`): phase18
  golden-hour views with `SKY_CAPTURE_YAW=292 SKY_CAPTURE_PITCH=10` (Sun az
  292.6°, alt 10.07°). res uses **eye 30 m** — the phase18 street eye (2.4 m)
  buries the 10° Sun behind the street wall (scratch probe: frame centre is a
  building, luma 25×25 min 9.9); at 30 m the centre block is 244.5–245.0
  (max 245.0 at row 432 / col 646). Golden centre block 244.4–245.0 (max at
  434/641). Saturated ≥ 240 DN: res 47,379 px, golden 14,385 px — the aureole
  cap is measurable on both. Both re-rendered byte-identically; new vocabulary
  tags `golden`, `sunface` (41 tags).
- **R.4a boot weather stamp fixed.** `main.blood` passed
  `std.sys.Clock.now()/1e9` (monotonic) to `weather_resolve`, rejecting every
  fresh obs at boot (`clouds: none (no weather data)`). Now
  `boot_weather_now_s(now_unix_ms())`; the cache freshness rule is one home
  (`sky.data.obs_cache_fresh`), selftest gains `weather_now_epoch_ok`
  (**98** checks), `tests/wave14b_r_tests.blood` covers epoch vs monotonic and
  the 60-min TTL. The live network one-shot was **not** run (wave no-network
  rule); the stamp path is covered by the unit + selftest checks.
- **R.4b junction smear isolated (named layer, no fix).** Scratch-only hooks
  (`SKY_JUNCTION=off`, `SKY_ROADSTRIPS=off`, `SKY_WEAR=off`, `SKY_ROADFLAT=1`,
  `SKY_DEPTH_PROBE`) on a copy; the base render is byte-identical to
  `phase17/junction_res.png` (`bd316d54…`). Smear region 96×96 px (x 544..640,
  y 640..736): base mean 40.6 / p10 19.8 / 25 % px < 35 DN; `SKY_JUNCTION=off`
  → 156.7 and zero dark px; `SKY_ROADFLAT` → 223.8 and zero; strips-off,
  wear-off, shadows/AO off, normal off, SSR/env off → unchanged (≤ 1 DN).
  Depth readback at the smear: 0.94478 → 0.94476 monotonic, no alternation
  (no z-fight/hole). **Named layer: junction-polygon UV parameterisation** —
  strips get `road_strip_uvs` (u across 0..1, v = along/32) while junction
  polygons come from `terrain.drape_polygon_mesh` → `rn_emit_vert` **world
  UVs `(x/8, z/8)`**, appended into one asphalt mesh in
  `sky.gpu/roads_net.blood`; the world-UV phase lands on the albedo's dark
  range with a hard polygon edge. Owning layer: terrain `roads_network` UVs
  (v0.8.0 WIP) consumed by the app; fix lands in A2.1/A2.4. App KI-38.
- **R.4c `tod_strip` 20:15 documented.** Mixed radiance path (Preetham dome,
  keyed v12 ground, sun ≈ 0 at +1.4°) — accepted limit until 0S3 (KI-40); the
  six-frame mosaic recipe (640×440 panels, 3×2 grid, label boxes) recovered
  from `~/.hermes/cache/scratch/p4/make_tod_strip.py` and recorded because the
  manifest command is `null`.
- **Docs/tests:** `tests/wave14b_r_tests.blood` (5 tests), `wave12p8_tests`
  (41-tag vocabulary, 113 rows), `p4b_qa_tests` (98 selftest checks),
  `docs/known-issues.md` (KI-38/39/40), `phase20/NOTES.md`, this README.
- **Fresh verify:** `verify_fresh.sh` PASS — check ok, **340/340** tests
  (`--release`, no verdict cache), selftest **98/98** ×2, 21 QA invocations
  unchanged, matrix **6/6**, `captures.py check` **OK (113 rows)**,
  `captures.py selftest` 26/26, `qa_metrics.py selftest` **18/18**,
  `vision_sheet.py selftest` **9/9**.

## Wave 13 Phase 5 — closeout: version 1.4.0, DMG 1.4.0 verified, About attribution lines, plan COMPLETE, bench NOT QUALIFIED (2026-12-29)

Wave 13 "real light" is **COMPLETE**. Final pins: **gpu3d v0.16.0**
`a349bbd`, **terrain v0.7.0** `e837403`, **facade v0.8.0** `4ce22cc`,
**flora v0.9.0** `1a9e95d`, **weather v0.1.1** `077ac14`, **typology v0.1.0**
`974d9d3`; plasma root `274bbea`; app version **1.4.0**.

### Wave 13 delivered (what the wave shipped)

- **Engine (gpu3d v0.16.0):** `FrameBatch` + `PassTimings` — a frame is one
  command buffer (AO pre-pass/AO, scene, SSR, post) with one commit+wait;
  default ON (`SKY_BATCH=off` byte-identical A/B); ledger reads `wait_ms`,
  per-pass spans and `bubble_ms = wait − total` (batched) / wall − ΣGPU − CPU
  (unbatched). `ProbeAtlas` (16×4×16 L1 SH, 32,768 B, slot 10, uniform block
  168→192) wired behind **`SKY_PROBES` default OFF**; `Aerial.sky_sample`
  (flag 8192); `RtScene` (multi-geometry BLAS, refit, stats, separate MSL
  library, compile ~456 ms, identity-only) and `MeshOpts.alpha_from_orm`
  (bit 4096, main pass only) shipped in the library; RT reflections/AO were
  NO-GO in spike 0R and are not wired.
- **Physically-based sky radiance (default ON, `SKY_SKY_RAD=off` escape):**
  Preetham-style dome in the DOME `CustomShader` (`U[10]` lanes, turbidity
  2.0, scale 0.50, cap 4.0, sun disc 6.0) + **low-sun chroma grade** (zero at
  sun ≥ 30°, so day/night bytes untouched): warm horizon band, warm scatter,
  cool high sky, saturation 1.13; identical f64 CPU mirror for env faces,
  analytic sky, horizon/haze, exposure key and derived bloom
  (`clamp(1.05·maxLuma, 0.60, 2.40) + 0.08 loc`; QA `sky_rad_bloom` 1.3221
  day / 2.4000 golden; exposure key 0.90–1.12; day `light_exposure` 0.7955).
  Glass radiance path `GLASS_ENV_SCALE_RAD` 0.74 (keyed/night 0.78, night
  byte-identical); `SKY_GLASS_SCALE` A/B. Phase A highlight fix first brought
  `glass_closeup` right-tower px ≥ 235 from 12,215 → 0 (max 229).
- **Materials / terrain (terrain v0.7.0):** scanned **CC0** sets sha-pinned in
  `plasma/terrain/scripts/material_sources.json`: Poly Haven `asphalt_05`
  (1024², 1.28 px/cm), `concrete_pavers_02`, `rocky_trail_02` +
  `brown_mud_dry` (dry mix), refreshed `rock_face_03`; ambientCG `Grass004`
  **lawn tone v7** (capture G−R **+14.34**, sat 0.1585); `biome_ground_for` /
  `GroundPalette.dry_biome` (golden dry tile R−G +20.41; selected via
  `<tiles>/golden/` in Phase 4b): `golden_day` ground R−G −5.0 → **+11.8**,
  `golden_scrub` −15.8 → **+20.2** (≥ +8 ✓); `road_wear_for` masks (wheel
  polish roughness −0.128, kerb grime, gutter streak) + app `road_strip_uvs`
  (u across the carriageway, v = arc/32 m) + Phase 4b bake gains (wheel +28 %,
  kerb/gutter −30 %, edge ramp −34 %, rough ×1.15): `roads_closeup` asphalt
  high-pass 5×5 **13.1 DN** (≥ 8 ✓), road_orm wheel band −0.086. Measured:
  `mem_texture_base_mib` **201.19** (res) / 203.19 (chicago) / 160.06 (ind) /
  206.19 (golden) ≤ 500.
- **Facade (facade v0.8.0):** scanned **CC0** substrate + roof tiles (Poly
  Haven `red_brick_03`, `white_sandstone_blocks_02`, `roof_slates_03`,
  `bitumen`; ambientCG `Plaster001`, 15 PNGs in
  `data/assets/facade_substrate/`, baked 171 facade PNGs); `WindowRelief` +
  recessed painted units on buildings ≤ **80 m** only (res 8,900 relief tris,
  loop 75,200, golden 31,500, ind 0; AC extras res 29 / loop 241 / golden
  123), `cast_shadow=false`; wall opening mask moved by app
  `wall_alpha_split` from albedo alpha to **ORM alpha** (`alpha_test` 0.5 +
  `alpha_from_orm` on near walls, shadow caster binds the ORM tile) — fixes
  the straight-alpha HDR night/glass regression (Phase 4b); textured roofs;
  roofline checker 995/995; wear masks (`wear_for`: sill/cornice/plinth) in
  the tiles. No rooms (spike 0F: parallax 5.7–7.2 % vs 30 % gate).
- **Vegetation (flora v0.9.0):** hero trees on the **≤ 25 m** band (two-scale
  skeleton + ambientCG **LeafSet004/005** CC0 1024² hero leaf atlas + ORM,
  slots 14/15, 22,688 tris for the res tree); crown C mid LOD tri-neutral;
  sward blend ring 12–22 m @ 3.0/m² + 22–26 m feather @ 0.9/m² (res 21,248
  tris, ind 22,528, golden 5,632, loop 5,136); golden dry tufts 301 + rocks 4;
  seasonal tint summer identity only (autumn NO-GO).
- **Presentation quick wins (Phase A):** glass highlight clamp; HUD status
  footer as one dark pill ≤ 3 rows (glyph-core contrast **12.80:1**, capture
  `phase18/hud_footer.png`); hero/planet-zoom reframes (`hero_loop_dusk`,
  `hero_res_goldenhour`, `saturn_zoom` fov 0.016, `planets_zoom` fov 0.012).
- **Version / About / packaging:** `APP_VERSION` **1.4.0**; About card gains
  two Wave 13 **scanned CC0 material** lines (9 lines total): Poly Haven
  asphalt_05, concrete_pavers_02, rocky_trail_02, brown_mud_dry, rock_face_03,
  red_brick_03, white_sandstone_blocks_02, roof_slates_03, bitumen and
  ambientCG Plaster001, LeafSet004, LeafSet005; capture
  `phase16/about_hud.png` re-captured (800,080 B `4d4d0a59…`, vision:
  `Version 1.4.0` + all 9 lines legible/unclipped); `NOTICE.md` documents the
  new CC0 sets (no Qwen line — licence gate **NO-GO**: DashScope Token Plan
  interactive-only, Model Studio trial eval/non-commercial); `qa_about.script`
  asserts `Version 1.4.0`.
- **NO-GO decisions recorded:** TAA and SSAA (spike 0AA: TAA instability
  −6.3 % vs −50 % gate, ref diff 2.18/9.82 DN vs 1.5; SSAA +6.6/+11.1 ms →
  `SKY_AA=off`, MSAA 4× stays); RT glass reflections (0R: 309k rays ≈ 2.3 ms,
  Sobel 0.97×, vision 2 vs SSR 3); RT AO (3.8–4.1 ms, 17.0 DN denoised noise
  vs 1.5); interior room boxes (no parallax); seasonal autumn atlases; Qwen
  assets (licence). `aa_edges_closeup.png` not shipped (AA out).
- **Probes / tone / wear / relief / dry-biome landed with numeric evidence:**
  probe atlas valid 921–949, bake 4 frames; Q6 probe improvement 3→4 in spike
  0B; relief tris budgets met; dry R−G ≥ +8; road hp 13.1 DN; lawn v7
  G−R +14.34; glass ≥ 235 px 0; `mem_texture_base_mib` ≤ 206.19.

### Pins (final, Phase 5)

| Library | Version | Canonical commit | Notes |
| --- | --- | --- | --- |
| gpu3d | v0.16.0 | `a349bbd` | FrameBatch/PassTimings, Probes, Aerial.sky_sample, RtScene (identity-only, separate MSL), alpha_from_orm; 140 tests |
| terrain | v0.7.0 | `e837403` | scanned CC0 sets, lawn_tone_v7, dry biome, road wear; 78 tests |
| facade | v0.8.0 | `4ce22cc` | scanned substrate/roofs, WindowRelief/unit, alpha masks, wear, AC extras; 109 tests |
| flora | v0.9.0 | `1a9e95d` | hero tree/atlas, crown C mid, sward blend, dry tufts, seasonal_tint; 73 tests |
| weather | v0.1.1 | `077ac14` | unchanged (METAR/Open-Meteo) |
| typology | v0.1.0 | `974d9d3` | unchanged |
| plasma root | — | `274bbea` | CATALOG / _smoke registered |

### Tests / QA / captures (final, Phase 5)

- **325/325 tests** (`tests/` dir, `--release`, `BLOOD_NO_VERDICT_CACHE=1`,
  fresh rsync copy; + `wave13p4b_tests` 6 on top of `wave13p3` 9,
  `wave13p3b` 5, `wave13p4` 4, `wave13pa` 2); selftest **97/97 ×2**
  (repeat-safe); `captures.py check` **OK (111 rows)**; golden matrix **6/6**
  (`report.json` `fa9081d8…` unchanged); QA **21 invocations** (counts in
  `verify_fresh.sh` header; `qa_loc` 61, `qa_light` 29, `qa_site` 84,
  `qa_p4` 24, bundle `qa_bundle_site` 41, `qa_bundle_weather` 9).
- Phase 5 visual change set: `{about}` only — `phase16/about_hud.png`
  re-captured and re-pinned (`captures.py repin --change-tags about`: 1 row,
  800,080 B `4d4d0a59…`); every other capture byte-identical (hash gate).
- DMG 1.4.0: `dist/SkiesAbove-1.4.0.dmg` **155,394,997 B** (148.2 MiB,
  ceiling ≤ 175 MB), sha256
  `77e3dd438c4a0573b6f8ca4086de3d276dcd8bc9be3c65d65fb0df08848bd6a4`;
  `hdiutil verify` **VALID** (CRC32 `$9258CA07`); mounted volume
  `Skies Above 1.4.0`; `plutil -lint` OK (`com.alejandrodelvillar.skiesabove`,
  1.4.0 both keys); `AppIcon.icns` == `packaging/AppIcon.icns`
  (`75a66100…`); adhoc codesign valid; binary **6,177,376 B** `210d8ed5…`
  (identical mounted/build); detach clean. Copied-out bundle runs:
  `qa_bundle_site` **41/41** (auto→chicago, `site: chicago (bundled)`, base
  181.2906), `qa_bundle_weather` **9/9** (`clouds: 50 % SCT 25000 ft, FEW
  1800 ft (METAR KMDW 281153Z)`), boot auto day capture (994,128 B
  `90f840bf…`), bundle day content capture with `SKY_LAYERS=osm` (1,841,947 B
  `bcb4abe9…`, vision: textured facade relief, windows, road/sidewalk, no
  voids), bundle golden day content capture (1,504,364 B `06e09253…`, vision:
  dry ochre ground + dry tufts + textured buildings), GOLDEN chip capture
  (1,098,630 B `c8cf61ed…`), About capture (934,684 B `fae8fae2…`, vision:
  `Version 1.4.0` + all 9 attribution lines). Note the bundle **excludes**
  build-time-only `data/assets/terrain_materials/` (25 MiB) and
  `data/assets/facade_substrate/` (6.6 MiB); the first 1.4.0 build with them
  was 188,079,109 B > ceiling — `package_dmg.sh` now removes them after
  copying `data/assets`. Full details: `packaging/NOTES.md` §1.4.0.

### Bench (quiet-window retry — **NOT QUALIFIED**, host load1 1.80→2.63)

Protocol: 5 sites × day/dusk/night × 3 runs at 1× and 2× (`SKY_BENCH_FRAMES=20`,
fresh store, `SKY_OFFLINE=1`, `SKY_SITE=<site> SKY_LAYERS=osm,horizon`, site
views), plus ABBA pairs on `chicago_res` 1×: cloud off vs SCT fixture, batch
off vs on, probes off vs on. `load1` started at **1.80** (first synthetic
runs) but macOS background maintenance (StorageManagementService,
corespotlightd, mediaanalysisd) pushed it to **2.14–2.63** for the remaining
blocks — the 2.0 gate is **not met in every block**, so the table is an
**annotated loaded upper bound / NOT QUALIFIED** and `H` is **not qualified**.
`H_annotated = 8.0 − 6.0 = 2.0 ms` (golden day wall median; min 5.7 → 2.3),
for reference only.

| Site | tris | day wall min/med | dusk wall min/med | night wall min/med | day GPU med | dusk GPU med | night GPU med | first day/dusk/night med |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: | --- |
| synthetic | 201,207 | 3.5 / 3.5 | 4.4 / 4.5 | 5.0 / 5.2 | 1.6 | 3.3 | 4.0 | 537 / 516 / 523 |
| chicago | 451,192 | 4.4 / 4.5 | 5.3 / 5.3 | 5.1 / 5.2 | 2.0 | 3.9 | 3.8 | 660 / 626 / 633 |
| chicago_res | 1,077,804 | 5.2 / 5.4 | 5.9 / 6.1 | 6.0 / 6.1 | 2.8 | 4.5 | 4.5 | 745 / 714 / 715 |
| chicago_ind | 359,190 | 4.4 / 4.5 | 5.3 / 5.4 | 5.2 / 5.3 | 2.6 | 4.0 | 4.0 | 461 / 437 / 434 |
| golden | 1,248,530 | 5.7 / 6.0 | 6.0 / 6.1 | 6.3 / 6.3 | 3.6 | 3.6 | 4.8 | 798 / 761 / 770 |

- **2× (2560×1760 live backing):** day wall 9.8 (synthetic) / 10.8 (chicago) /
  11.3 (res) / 11.3 (ind) / 12.0 (golden) medians; dusk 6.7–12.1; night
  7.7–9.6; first frame medians 452–830 ms. Informational, not a gate.
- **Bubble gate:** batched `bubble_ms` median **0.50–0.60 ms** across the 1×
  main table (synthetic day 0.50, rest 0.60; 2× 0.40–0.60) — at the ≤ 0.6 ms
  boundary, annotated loaded; ABBA batch confirms unbatched bubble 1.15 ms
  (day) → 0.60 ms.
- **ABBA — `SKY_BATCH=off` (A) vs on (B), chicago_res 1×:** day wall 7.05 →
  5.35 ms (**−1.70 ms**), GPU 3.50 → 2.75 (−0.75; sum-passes 4.60 → 3.90);
  dusk wall 7.15 → 6.15 (−1.00); night wall 6.90 → 6.15 (−0.75). FrameBatch
  recovers the synchronous-commit bubble; same-mode spread ≤ 0.3 ms.
- **ABBA — cloud off (A) vs SCT fixture (B), chicago_res 1×:** day GPU 2.80 →
  3.40 (**+0.60 ms**), dusk 4.60 → 5.70 (**+1.10**), night 4.50 → 6.00
  (**+1.50**); wall +0.65 / +1.10 / +1.50; repeats identical within 0.1 ms
  (loaded but consistent).
- **ABBA — `SKY_PROBES` off vs on, chicago_res 1×:** day wall 5.40 → 5.45
  (+0.05), GPU 2.80 → 2.80 (+0.00), sum-passes 3.90 → 4.00 (+0.10); dusk
  +0.15 wall / +0.00 GPU / +0.10 sum; night +0.05 / +0.10 / +0.10 → **within
  the ≤ +0.15 ms gate on this loaded host**; **default stays OFF** pending a
  qualified quiet-host sign-off and the low-sun vegetation exposure row
  (gpu3d KI-67/68) — no board flip in Phase 5.
- Hard 16 ms gate passes on every 1× and 2× block (max 2× golden day 12.0 /
  dusk 12.1 ms); first-frame gate (≤ 900 ms fixtures / ≤ 1100 ms loc) passes
  on every 1× median. Full raw log + parser:
  `~/.hermes/cache/scratch/w13-p5/out/bench_quiet.log`, `bench_summary.txt`
  (scripts `bench_quiet.py`, `parse_bench.py`; not committed).

### Env hooks (Wave 13 additions)

`SKY_BATCH=off` (unbatched A/B; default batch on) · `SKY_SKY_RAD=off` (keyed
dome escape, byte-identical to pre-radiance) · `SKY_SKY_RAD_TURB=2.0`,
`SKY_SKY_RAD_SCALE=0.50`, `SKY_SKY_RAD_DISC=1.0` · `SKY_PROBES=on|1|all`
(default OFF) · `SKY_GLASS_SCALE=<0..>` (0 = auto 0.74 radiance / 0.78 keyed;
1.0 restores Wave 12) · `SKY_BENCH_SCALE=2x` (2× live backing) ·
`SKY_BENCH_FRAMES=<n>` (default 30) · existing `SKY_HDR_BENCH=1`,
`SKY_FIRST_FRAME_GATE_MS`, `SKY_BENCH_GATE_LOAD`. No `SKY_AA`/`SKY_RT` hook
shipped (both NO-GO).

### QA verbs (Wave 13 additions)

`sky_rad_on`, `sky_rad_expo`, `sky_rad_bloom`, `batch_on`, `pass_wait_ms`,
`probe_bake_ms`, `probe_valid_count`, `probe_atlas_bound`,
`ground_relief_tris`, `ground_unit_tris`, `ground_ac_units`,
`ground_hero_trees`, `ground_hero_tris`, `ground_sward_blend`,
`ground_sward_blend_tris`, `ground_dry_tufts`, `ground_dry_rocks`,
`mem_texture_base_mib`.

### Owner-bar vision (honest — Phase 5 gate)

| Capture | Q | verdict |
| --- | ---: | --- |
| `phase18/res_day.png` | Q6 **4 / 5** | sky radiance + dry-tone day reads real outdoors (was 2) |
| `phase18/golden_goldenhour.png` | Q6 **3.5 / 5** | clean periwinkle→lilac→peach→gold (was 2–3); long shadows still weak |
| `phase18/loop_day.png` | Q6 **4 / 5** | canyon light + glass env recovery (was 2) |
| `phase19/res_street_closeup.png` | Q1/Q6 **3 / 5** | windows read glazed with frames/mullions (was 2); no sheen, shallow reveal |
| `phase18/golden_day.png` | Q5 **3 / 5** | warm dry ochre ground (was 1–2); patchy/low detail |
| `phase19/roads_closeup.png` | Q5 **4 / 5** | aggregate + wear tiles landed (was 2); wheel tracks subtle |
| `phase18/res_night.png` | Q-NIGHT **3 / 5** conditional | near windows 25–35 % warm-lit (was 1); sidewalks still over-bright |
| `phase19/res_tree_closeup.png` | Q4 **2.3–2.5 / 5** REVIEW | hero tree sparse 5 m skeleton, planar cards; sward residual |
| `phase18/glass_closeup.png` | Q7 **3–4 / 5** | highlight clip gone; reflections limited by 256² env faces |

Gate (AC12: Q1/Q6 ≥ 3.5 on `res_day`, `res_goldenhour`, `loop_day`; Q7 ≥ 4):
**partially met** — `res_day` Q6 4, `loop_day` Q6 4, `golden_goldenhour` 3.5,
`res_goldenhour` 3 / `glass_closeup` Q7 3–4 → closes **REVIEW** with the
residual list below (no photoreal claim).

### Honest limits (handed to Wave 14)

- **KI-37** far-ridge pale-blue seam (golden site): 134 px on
  `phase17/golden_day.png` (guard ≤ 186; target 0 unmet); tracks sun/sky (not
  ridge material; library ray 0/144 drops); candidate fix ring skirt / far-ring
  overlap.
- **RT reflections / AO / GI / soft shadows:** NO-GO in spike 0R (reflections
  309k rays ≈ 2.3 ms, Sobel 0.97×; AO 3.8–4.1 ms, 17 DN noise) — need a
  depth-prepass front-most gate + per-geometry hit data/intersection
  functions for reflections, and 250–400 spp or a denoiser/DDGI for AO.
- **TAA / MetalFX:** depth-only reprojection cannot pass the 0.5 px
  instability gate; needs motion vectors / G-buffer or MetalFX denoising.
- **Qualified quiet-host bench + bubble gate + `SKY_PROBES` default-on perf
  gate** (host loaded this session; probes default stays OFF).
- Window glass sheen/reflection (painted matte charcoal; env faces 256²
  limit); doors/entrances + ground-floor differentiation; hero tree 5 m
  skeleton + two-scale bimodality; sward horizon band cards; road wear
  legibility + junction apron world-UV + gutter/dropped-kerb geometry;
  golden-hour long-shadow strength + sun aureole; dry-biome ground detail;
  seasonal autumn atlases; cloud deck 1024×512 morphology; simple planet
  renders; live weather fetch untested; HUD footer tiny text; `tod_strip`
  20:15 dusk stylized; thin-edge aliasing.


## Wave 13 Phase 4b — content fixes: night windows, wall alpha/glazing, golden dry biome, road wear (2026-12-29)

Fixes the four regressions called out on the committed Phase 4 captures.
Change set: `{facade, terrain, flora, trees, sward, shrubs, roads, kerbs,
materials, tone, glass, env-face}`. Pins unchanged (gpu3d v0.16.0, facade
v0.8.0, terrain v0.7.0, flora v0.9.0); **no Plasma edits**; no DMG rebuild.

### A) Night window lights — root cause and fix

Bisect (ab2a255 source tree + the Phase 4 tile set reproduces the loss;
forcing the wall PNG alpha to 255 restores it px-exact): the facade v0.8.0
baked **wall albedo alpha is the window-assembly opening mask** (0 at
windows). The HDR scene is presented straight-alpha (`present_to_window(...,
false)` → the UI multiplies RGB by the scene alpha), so every wall/unit
fragment sampling the wall tile inside an opening had scene alpha 0 and
composited **transparent**: black panes by day and **no emissive at night**
(the `wall_lights` tiles are byte-identical to v0.7.0 / `ab2a255`).

App-side fix (no library change):

- `sky.gpu.wall_alpha_split(wall, orm, orm_w, orm_h)` in
  `upload_facade_style`: wall albedo alpha forced 255 (RGB kept); the opening
  mask is written into the **wall ORM alpha** (1024² wall → 512² ORM, nearest).
- `OSM_GROUP_UPPER_NEAR` draws `alpha_test` 0.5 with **`alpha_from_orm`**
  (cut reads the ORM alpha); the shadow-pass caster binds the ORM tile as its
  albedo so sun still passes through windows. Units and mid/far walls
  composite opaque again → emissive shows.

| probe (`phase18/res_night.png`) | ab2a255 | Phase 4 | Phase 4b |
| --- | ---: | ---: | ---: |
| near-left crop (10,380)-(240,660) warm-bright px (r>g+25, r>110) | 960 | 3 | **978** |
| whole-frame warm-bright px | 18,473 | 12,937 | **17,796** |
| sidewalk band rows 560–880 bright (≥100) mean luma | 205.1 | 206.8 | **205.4** (+0.1 %, target ±15 %) |
| road slab (500,760)-(760,860) p50 / mean luma | 1.9 / 21.9 | 5.4 / 23.7 | **5.4 / 23.7** |

Near window lit fraction: ~25–35 % warm-lit on the near facades in vision;
brick_v0 `wall_lights` tile opening lit share 17.6 %. `loop_night` top-band
luma 15.1 → 16.6, frame 17.9 → 23.1. Sidewalk night luma stays within ±15 %
of the baseline (it was also bright cream at ab2a255 — not a Phase 4 delta).

### B) Window glazing (no #000 voids)

Same root cause: once the wall composites, the recessed painted unit shows
the facade v0.8.0 painted window assembly — dark blue-grey/navy glass with
painted frames, sills, lintels and mullion bars, plus the relief reveal
geometry. Closeup glass crop (240,400)-(300,470): mean luma **25.3 DN**
(22–45 target), sd 20.8 (mullions/frames in crop), 0 px ≥ 250. `res_day` /
`loop_day` pure-black (max ≤ 3) share **0.0 %** (was black voids). Vision
full-frame Q6 **2.5/5** (gate ≥ 3 **not met**): panes stay matte — no
Fresnel/sky sheen; a unit roughness/spec/env sheen experiment changed
nothing and was reverted. Ground floor still has no doors (typology allows
simple door panels — noted, not done).

### C) Golden dry biome

Root cause: `ensure_terrain` always loaded the lush root tile set for every
site (`data/assets/terrain_tiles/ring*.png`, cool); the dry palette was
applied to the capture tone only, while the golden fixture passed
`biome_ground_for(CLASS_SCRUB)` for its palette but the tile loader ignored
the `golden/` subdir. Fix: `ensure_terrain` selects `<tiles>/golden/` when
`loc_site == "golden"` and `golden/ring0_albedo.png` exists (all site
captures on golden use the dry ring/detail/road tiles; chicago unchanged).

| probe (rows 440–880 mean R−G) | Phase 4 | Phase 4b | target |
| --- | ---: | ---: | ---: |
| `phase18/golden_day.png` | −5.0 | **+11.8** | ≥ +8 |
| `phase18/golden_scrub.png` | −15.8 | **+20.2** | ≥ +8 |
| `phase17/golden_day.png` / `golden_scrub.png` | — | **+11.8 / +20.2** | ≥ +8 |

Vision Q5 **2.2/5** (was 1/5): dry ochre/straw read achieved; ground still
patchy/low-detail with weak contact shadows. KI-37 ridge seam stays open
(134 px, guard ≤ 186).

### D) Roads — aggregate + wear

- **Strip UVs:** `terrain.trimmed_road_strips` UVs are world-anchored (x/8,
  z/8), so the road tile's wear masks landed on a world grid, not the lanes.
  New `sky.gpu.road_strip_uvs` re-UVs the draped carriageway strips:
  `u = 0.5 + lateral/width` (0 left kerb → 1 right kerb), `v = arc / 32 m`
  (tile v span; asphalt repeats 4× → 8 m per repeat = 1024 px / 8 m =
  **1.28 px/cm**). Junction aprons keep world UVs (noted).
- **Road bake gains** (`sky.gpu.road_wear_albedo_mult`, tools/terrain_bake):
  wheel +28 % lighter band, kerb grime −30 %, gutter −30 %, 0.6 m kerb-edge
  grime ramp −34 %, roughness delta ×1.15 (`ROAD_WEAR_ROUGH_GAIN`). Road ORM
  a/b channels unchanged.
- Probes: `roads_closeup` asphalt 5×5 high-pass (400,640)-(560,700) **13.1
  DN** (≥ 8 ✓); `road_orm` wheel band (u 0.18–0.32) mean G 0.799 vs lane
  centre (0.42–0.58) 0.885 → **−0.086** (≥ 0.08 ✓); `road_albedo` wheel
  56.4 vs centre 48.7 DN (+7.7), kerb edge (u ≤ 0.02) 25.2 (−23.5 DN).
  Vision `roads_closeup` Q5 **2.2/5**, Q1 **2.5/5**: aggregate reads in the
  near band, but the vision pass still sees **no** convincing wheel tracks and
  no dark gutter line at the frame's exposure — the wheel-band contrast
  (+7.7 DN) is below a legible threshold in this capture; junction arm
  topology and the flush kerb (no raised profile/gutter) remain.

### Captures / repin / guard / matrix

- `affected --change-tags …`: **90 / 111 rows**; **87 changed** (82 re-rendered
  + 6 matrix − 3 already-identical: `phase6/constellation_card`,
  `phase6/located`, `phase9/art_orion`). Recapture: 68 direct manifest
  commands + 8 QA-script runs + 6-frame `tod_strip` mosaic.
- `captures.py repin --change-tags …` updated the 87 rows + test pins/NOTES;
  `gen_captures_manifest.py` refreshed; `captures.py check` **OK (111 rows)**;
  `captures.py guard --change-tags …` **PASS** (21/21 unaffected hash match,
  sky-only rows byte-identical). `phase10/qa_ground_night_plain.png` (unaffected
  night-sky row) flickered in its footer status text across the QA run — the
  known footer nondeterminism; restored to HEAD bytes (`git checkout`).
- Matrix re-pinned once (6 rows); second run **6/6 byte-identical**
  (`bytes_identical=true`, `report.json` sha256 `fa9081d8…`).
- New tests `tests/wave13p4b_tests.blood` (6): wall_alpha_split unit, baked
  brick opening mask → ORM alpha, night window lights + sidewalk band + road
  dark, closeup glass luma/sd/no-clip + res_day/loop_day black share, golden
  R−G day+scrub, roads high-pass + wheel/kerb wear probes. Existing pins
  refreshed; `wave13p3b` loop_day frame-luma ceiling 92 → 97 (glazing now
  composites).
- Docs: `docs/known-issues.md` (Phase 4b status, KI-37 open, limits: no
  doors, hero 5 m skeleton, sward horizon band, wear subtle, matte glass),
  `tests/fixtures/phase19/NOTES.md §Phase 4b`.

### Bench (host load1 1.95 → 2.04 start/end, 15-min 3.57 — borderline, no budget claim)

`bench_quiet.sh` 2 runs `chicago_res` 1280×880, osm: steady day/dusk/night
wall **5.0 / 3.7 / 5.2 ms**, GPU **2.6 / 2.3 / 3.7 ms**, scene 2.4/2.0/3.5,
tris 836,055; first frame 716 / 693 / 689 ms (gate 1100 PASS); 16 ms PASS.
load1 started **1.95** (< 2.0 gate) and drifted to **2.04** at end while the
15-min average stayed 3.57 → annotated **borderline**; no quiet/budget claim.

### Vision (honest, final committed captures)

| capture | criterion | Q | verdict |
| --- | --- | --- | --- |
| `phase18/res_night.png` | Q-NIGHT | **2/5** (was 1) | near windows 25–35 % warm-lit, plausible; sidewalks still over-bright cream like ab2a255; shadows crushed; flat window panes |
| `phase19/res_street_closeup.png` | Q1 / Q6 | **3/5** / **2.5/5** (Q6 was 2) | windows read dark blue-grey glass with frames/mullions (no longer black cutouts); Q6 ≥ 3 **not met** — no sheen/reflection, shallow reveal |
| `phase18/golden_day.png` | Q5 | **2.2/5** (was 1) | warm dry ochre ground (R−G +11.8); patchy/low-detail, weak contact shadows; pale-blue ridge seam streaks (KI-37) |
| `phase19/roads_closeup.png` | Q5 / Q1 | **2.2/5** / **2.5/5** | aggregate reads + broad tonal bands; vision sees **no** convincing wheel tracks or dark gutter edge, malformed junction arms, no raised kerb |
| `phase18/res_day.png` | Q6 | **2.8/5** | near windows framed glazing (not voids); distant/shaded glass still near-black matte; warped paving, weak AO |
| `phase18/loop_day.png` | Q6 | **2.4/5** | no pure-black window holes; glass tower bands composite but misregistered; sterile materials |
| `phase18/golden_scrub.png` | Q5 | **2.5/5** | warm dry scrub ground; pure-black tuft/sapling alpha sprites; blobby bushes; ridge white seam lines |
| `phase19/res_tree_closeup.png` | Q4 | **2.3/5** | planar card foliage, sparse crown; flat sward with card tufts |

No photoreal claim. Remaining gaps are recorded in `docs/known-issues.md`.

## Wave 13 Phase 4 — app integration B (content): facade v0.8.0, terrain v0.7.0, flora v0.9.0 (2026-12-28)

Pins moved to **terrain v0.7.0 `e837403`**, **facade v0.8.0 `4ce22cc`**,
**flora v0.9.0 `1a9e95d`** (gpu3d v0.16.0 unchanged). No DMG rebuild.

### Re-bake (app tools)

| asset | tool | output | memory |
| --- | --- | --- | --- |
| terrain (chicago + `golden/` dry subdir) | `tools/terrain_bake` | 22 PNGs: 5 rings × albedo/normal/ORM + ring4 hires ×3 + 2 detail + **road_albedo/road_orm** 1024² | upload **64.0 MiB** (terrain 36 + hires 12 + detail 8 + road 8) |
| facade | `tools/facade_bake` | 171 PNGs (14 sets × 12 + glass audit 3), 15 scanned CC0 substrate PNGs in `data/assets/facade_substrate/` | **148.75 MiB** unchanged |
| flora | `tools/flora_bake` | 29 PNGs incl. **hero atlas 795,816 B + hero ORM 369,819 B** | decoded **67,371,008 B = 64.25 MiB** (+8 MiB) |

Terrain material sets are 10 kinds (`asphalt` 1024², `concrete`, `dry_ground`
mix, refreshed rock + lawn_tone_v7); road albedo/ORM bake the v0.7.0
`road_wear_for(8 m, 32 m)` wheel-polish roughness (−0.128), kerb grime and
gutter streaks into texture space. Manifests/`NOTES.md` pin every tile hash.

### Wiring (app)

- **Terrain v0.7.0:** `terrain_material_kinds()` loads 10 sets; site palette is
  `biome_ground_for(CLASS_SCRUB)` for Golden (dry, R−G ≥ +8 DN) and
  `GroundPalette.lush()` elsewhere (lawn_v7 capture G−R +14.34 DN); the legacy
  R×0.88/G×1.02/B×0.94 capture tone is applied only to the lush palette (a dry
  tile with R>G would lose its warm balance). Road material binds
  `road_albedo.png` + `road_orm.png` (ORM G drives roughness) with the existing
  UVs; procedural 512² fallback only when tiles are absent.
- **Facade v0.8.0:** `add_building_polygon_relief` on `LOD_NEAR` buildings
  whose centre is **≤ 80 m** (the 130 m near diorama radius is not extended):
  res 8,900 relief tris / 890 units / 29 AC; loop 75,200 / 7,520 / 241;
  golden 31,500 / 3,150 / 123; ind 0 (no building centre ≤ 80 m). Near walls
  are split into `OSM_GROUP_UPPER_NEAR` and drawn `alpha_test` 0.5 in colour
  **and** shadow passes; relief/unit groups never cast shadows; panes stay
  opaque painted units (`alpha_from_orm` room opt-in default OFF). Roofline
  checker 995/995 (unchanged).
- **Flora v0.9.0:** hero trees use the two-scale build on the **≤ 25 m** band
  (res 1 hero tree / 22,688 tris; other sites 0), hero atlas slot 14 + linear
  hero ORM slot 15 with ORM-alpha transmission; crown C mid count_k 1.0
  (tri-neutral); sward blend 12–22 m @ 3.0/m² + 22–26 m feather @ 0.9/m²
  (res 1,328 clumps / 21,248 tris; loop 321 / 5,136; ind 1,408 / 22,528;
  golden 352 / 5,632 — road/building/tree rejects remove the rest); dry tufts
  301 + rocks 4 on Golden; seasonal tint summer identity only.

### Measured tris / memory / budget

| site | ground_tris | relief tris | hero trees | sward blend clumps | mem_texture_base_mib |
| --- | ---: | ---: | ---: | ---: | ---: |
| chicago_res | 836,055 | 8,900 | 1 | 1,328 | 201.19 |
| chicago | 423,965 | 75,200 | 0 | 321 | 203.19 |
| chicago_ind | 282,387 | 0 | 0 | 1,408 | 160.06 |
| golden | 962,760 | 31,500 | 0 | 352 | 206.19 |

Textured base upload stays well under the **500 MiB** ceiling (the formula sums
terrain/facade/flora/leaf-ORM/hero-ORM/road/pavement; env faces, probes,
shadow map and HDR targets excluded). Per-site relief tris differ from the
Phase 2 spike estimates (res 26,980 / loop 48,700 / golden 17,540 / ind 3,040)
because the shipped gate is the explicit **80 m** band, not the 130 m near
band; measured values above are authoritative.

### KI-37 (golden ridge pale seam) — open

Retry with terrain v0.7.0 tiles did not reach 0: the guarded `golden_day`
seam metric is **≤ 150 px** (baseline 178 px; guard ≤ 186), so KI-37 remains
open with the specular-grazing diagnosis from Phase 3 (library-side 0/144 ray
drops). Target 0 not reached; guard stays.

### Captures / QA

Global content regen pass 2: **90 / 111 rows affected** (every row that renders
ground/buildings/vegetation, including night), **87 changed** (84 tracked + 3
new phase19); pure-sky rows guard byte-identical. New `phase19/*_closeup` rows
(3) tagged `facade/terrain/flora/trees/roads/kerbs/materials/tone`;
`aa_edges_closeup` skipped because AA is out of the shipped change set. Matrix
re-pinned once (empty baseline → refill; second run 6/6 byte-identical, all
rows `bytes_identical=true`). New QA verbs
`ground_relief_tris`, `ground_unit_tris`, `ground_ac_units`,
`ground_hero_trees`, `ground_hero_tris`, `ground_sward_blend`,
`ground_sward_blend_tris`, `ground_dry_tufts`, `ground_dry_rocks`,
`mem_texture_base_mib`; `tests/fixtures/phase19/qa_p4.script` asserts the table.

### Bench / budget (loaded host — NOT QUALIFIED)

`bench_quiet.sh` 2 runs, `chicago_res`, 1280×880, `load1` **2.74–2.80** (gate
2.0; annotated **LOADED**, not a budget run): steady day/dusk/night wall
**4.8/3.7/5.2 ms**, GPU **2.6/2.3/3.7 ms**, scene 2.4/2.0/3.5, AO 0.3/0/0,
post 0.2, tris 836,055; first frame 703–730 ms (gate 900 PASS); hard 16 ms PASS.
The loaded host and changed per-pass frame timing make a clean GPU delta vs
Phase 3b impossible to isolate; the Phase 3 0F spike estimate (+1.5 ms) is not
confirmed or refuted. `H` not re-derived (host never < 2.0); **NOT QUALIFIED**.

### Vision (honest)

| capture | criterion | Q | defects |
|---|---|---|---|
| `phase19/res_street_closeup` | Q1/Q6 | **2/5** | relief/sills read, panes black voids, repetitive low-res textures, weak contact AO |
| `phase19/res_tree_closeup` | Q4 | **2.5/5** | sparse card crown, flat sward + one tuft patch, billboard tufts |
| `phase19/roads_closeup` | Q5/Q1 | **2/5** | wear invisible, flat kerb/no gutter, fanned corner UVs, decal markings |
| `phase18/golden_day` | Q5/Q6 dry | **1/5** | ground cool green (dry palette not visually warm), cyan ridge seam streaks |
| `phase18/golden_scrub` | Q5 | **2/5** | blobby/unrooted scrub, black tuft alpha artifacts, sparse rocks |
| `phase18/golden_goldenhour` | Q6/Q-SKY | **4/5** | holds Phase 3b warm horizon + blue top; muddy lavender mid-band |
| `phase18/res_day` | Q6 | **2/5** | black windows, warped oversized slabs, asphalt wedges, weak AO |
| `phase18/loop_day` | Q6 | **2/5** | skeletal transparent/black glass tower, hollow mid-rise |
| `phase17/junction_res` | terrain/roads | **2/5** | no wear, flat kerb rim, pinched side arms, fanned paver UVs |
| `phase18/res_night` | Q-NIGHT | **1/5** | near windows black voids, only distant amber — **night regression** |

These do not meet the owner's high-end-CG bar; no photoreal claim.

## Wave 13 Phase 3b — golden-hour sky calibration + glass env recovery (2026-12-28)

Owner-bar fix for Phase 3: `golden_goldenhour` read as dark slate-teal upper sky,
muddy khaki mid band and a beige horizon ("worse than a plain warm gradient"),
and `glass_closeup` regressed (Phase A Q7 4 → 2–3: right-face near-clipped sheen
and cloud-like blotches). Day gains (`res_day` / `loop_day`) were real and kept.

- **Low-sun Preetham chroma grading (MSL + identical f64 CPU mirror).** Single-
  scattering Preetham at a 10° sun is a dark neutral grey (the Phase 3 result);
  three low-sun-gated terms (`low_sun = 1 − smoothstep(0.06, 0.50, sin sun)` is
  zero at sun ≥ 30° so day bytes are untouched and the night/dusk palette path
  never runs) shape it, followed by a 1.13 saturation lift:
  - **gold horizon band** — `hz = 1 − smoothstep(0.02, 0.34, d.y)`,
    `gw = low_sun·hz·1.45`, `col *= 1 + gw·(1.05, −0.02, −0.64)` (R raised, B
    cut, G slightly down → amber-gold, not lemon/beige);
  - **warm scatter** — `a = 1 − smoothstep(0.02, 1.05, d.y)`,
    `aw = low_sun·a·2.3`, `col += aw·(0.15, 0, 0)` (red lift through the mid
    band so the blue→gold transition goes lavender/peach, not neutral khaki);
  - **cool high sky** — `cool = low_sun·1.6·smoothstep(0.30, 0.68, d.y)`,
    `col *= 1 + cool·(−0.22, −0.04, 0.55)` (clean blue zenith above the glow).
  The CPU mirror was unified to the same order as MSL (grade gamma-space
  colour, then × scale, then cap) so env faces / horizon / haze / exposure key /
  bloom threshold agree with the dome.
- **Radiances (0S follow-ups applied where the probe data demanded):**
  `SKY_RAD_SCALE_DEFAULT` **0.32 → 0.50** (Phase 3 frames sat 17–19 DN below the
  pre-radiance baseline; 0.50 puts every golden frame inside the −6…+2 DN
  band), `SKY_RAD_CAP` **1.6 → 4.0** (0S aureole follow-up; sun-side horizon
  reaches 4.0 instead of clipping at 1.6), turbidity 2.0 and sun disc 6.0
  unchanged. **Exposure key kept at the 0S clamp 0.90–1.12** (day 1.0070,
  golden 1.12; QA `light_exposure` 0.7955/1.12 unchanged); unclamping below 10°
  was swept and rejected — at the `tod_strip` 20:15 frame (Sun +1.4°) the raw
  key ×1.5 lifted frame luma 87.4 → 127.4 (brighter than the day frame) and
  crushed-8 % 7.54 → 1.28, reading as midday pastel instead of dusk. **Bloom
  threshold keeps the derived formula** `clamp(1.05·maxLuma, 0.60, 2.40)` plus
  the 0.08 loc lift: at scale 0.50 the brighter dome derives QA `sky_rad_bloom`
  **1.3221** day (effective 1.402) and **2.4000** golden (effective 2.480,
  clamped) vs 0S's 0.96/1.66 — restoring 0.96/1.66 would put the bright graded
  horizon over the bright-pass and veil the sky; the +0.08 lift was kept (the
  glass fix is the env scale, not a threshold drop).
- **Glass env recovery (night-byte gated):** `GLASS_ENV_SCALE_RAD = 0.74`
  (`GLASS_ENV_SCALE` 0.78 kept for the keyed path) selected per frame by
  `glass_env_effective(g, render_sun_alt_deg) = if sky_rad_on && sun > 0 …
  else …`; `SKY_GLASS_SCALE` overrides both. The brighter/bluer radiance dome
  had pushed the right face into a sheen (glass-mask p50 luma 117.8 vs Phase A
  91.9); 0.74 restores the Phase A reflection-contrast metrics on the radiance
  dome: tower hit >8 DN **82.3 %** (Phase A 82.3 %), meanAbsDiff 82.32,
  refl/albedo 3.89× (Phase A 3.63×), p5a_tower Sobel **2.372×** (Phase A
  2.358×), grid-block Sobel 1.74× (Phase A 1.747×), glass-mask px ≥235 **0**
  (max 227), block px ≥235 **0** (max 228), right-tower block mean luma 110.9
  vs Phase A 100.0; swept 0.66/0.68/0.70/0.74 — 0.70 and below leave Sobel at
  2.257–2.317× (below Phase A). Near-clip px ≥225 = 215 of 275,775 glass px
  (0.08 %) vs Phase A 13 — the remaining sheen budget is the unchanged 256²
  env faces, not the scalar. Keyed/night frames keep 0.78 → night captures
  byte-identical.

### Calibration probe table (base = `SKY_SKY_RAD=off` pre-radiance `a5d7a65`; rad0 = Phase 3 `b2e4dac`; 3b = this phase)

Bands: top-30 % = rows 0..264; horizon band = rows 300..350 (golden), 300..345
(res), 380..430 (ind); loop's horizon is occluded by the canyon (the `loop`
band 150..240 is the upper sky wedge — top-30 % is likewise 40 % dark buildings,
so its sky-pixel-only top-30 % is recorded below too). Luma in DN, R−B in DN.

| capture | top-30 % R−B (base → rad0 → 3b) | top-30 % luma (base → rad0 → 3b) | horizon R−B (base → rad0 → 3b) | horizon sat 3b | frame luma (base → rad0 → 3b) | top-40 luma (rad0 → 3b) |
| --- | --- | --- | --- | ---: | --- | --- |
| `golden_goldenhour` | +51.3 → −10.1 → **−18.0** | 187.8 → 125.7 → **161.0** | +36.9 → +48.6 → **+130.9** | 0.587 | 122.4 → 103.1 → **117.4** (−5.0) | 109.9 → **145.8** |
| `res_goldenhour` | +44.8 → −23.0 → **−41.1** | 184.0 → 127.7 → **159.5** | +60.8 → +30.9 → **+33.8** | 0.274 | 121.8 → 104.1 → **117.1** (−4.7) | 119.2 → **154.3** |
| `loop_goldenhour` | +9.8 → −12.6 → **−26.0** | 109.7 → 76.7 → **89.5** | +6.7 → −8.4 → −15.5 (occluded) | 0.386 | 73.1 → 63.0 → **67.8** (−5.3) | 78.1 → **94.3** |
| `ind_goldenhour` | +34.8 → −22.3 → **−39.3** | 159.6 → 110.2 → **138.6** | +28.1 → +16.8 → **+58.3** | 0.388 | 108.8 → 91.3 → **104.0** (−4.8) | 119.4 → **151.8** |
| `res_day` | −43.5 → −62.4 → **−58.6** | 169.6 → 129.3 → **161.8** | — | — | 134.0 → 119.3 → **132.2** | 125.1 → 161.1 |
| `loop_day` | −29.4 → −29.6 → **−31.1** | 110.4 → 92.1 → **105.7** | — | — | 82.9 → 76.3 → **81.6** | 90.3 → 107.7 |
| `golden_day` | −45.2 → −59.4 → **−50.5** | 172.9 → 154.3 → **187.2** | — | — | 128.5 → 121.4 → **134.5** | 146.2 → 180.4 |
| `ind_day` | −44.5 → −58.9 → **−56.5** | 144.3 → 112.1 → **141.5** | — | — | 129.2 → 116.8 → **129.7** | 123.3 → 157.6 |

Targets: top R−B −10…−23, horizon R−B ≥ +17, golden frame luma within
−6…+2 DN of baseline, sky top luma clearly above the muddy value, day gains
kept (`res_day`/`loop_day` top R−B ≤ −12). **Result:** golden meets top-30 %
(−18.0), horizon (+130.9) and frame luma (−5.0); res/ind frames in band (−4.7 /
−4.8) and horizons warm (+33.8 / +58.3) but their top-30 % lands at −41.1 /
−39.3 — **a documented deviation**: at this display luma a blue sky with
R−B = −23 can carry at most saturation ≈ 0.13 (`(B−R)/B`), which is exactly the
desaturated slate the owner rejected; clean blue (sat 0.25–0.28) needs R−B
≈ −40. The loop canyon horizon is occluded (no sky at 0°); its sky-only
top-30 % pixels (luma > 70, 60 % of band) read R−B −45.0 at 3b vs −24 at base,
and the small street-end horizon strip stays warm. Day captures keep/improve
clean blue chroma at baseline frame luma; night rows byte-identical.

### Vision (Phase 3b, `vision_analyze`)

Two passes were run on the same calibrated bytes (the first on the pre-0.74 glass
build used the sky-focused prompt; the final pass is the neutral whole-frame
prompt on the committed captures):

| Capture | Q6 (final) | Q-SKY (final) | Q7 (final) | Notes |
| --- | ---: | ---: | ---: | --- |
| `golden_goldenhour.png` | 2 | **3** | — | clean periwinkle→lilac→peach→gold gradient; no khaki/slate band; earlier sky-focused pass on same sky: Q6 4 / Q-SKY 3 |
| `res_goldenhour.png` | 2 | 2.5 | — | periwinkle top, lavender→peach, butter/cream gold horizon |
| `ind_goldenhour.png` | 2 | 3 | — | periwinkle top, muted lilac→salmon→gold band |
| `loop_goldenhour.png` | 2 | 3 | — | canyon sky periwinkle→peach, lemon-gold horizon opening |
| `golden_day.png` | 2 | 2 | — | clean blue→milky horizon day sky, no clipping |
| `res_day.png` | 2 | 2 | — | clean blue→whitish horizon day sky |
| `loop_day.png` | 2 | 2 | — | clean blue wedge between towers |
| `ind_day.png` | 2 | 3 | — | clean cyan-blue day sky |
| `glass_closeup.png` | 3 | — | **2** | reflections generic; dark-bronze face blotchy; bright right face sheeny (same model scored the untouched Phase A capture 2 as well) |
| `loop_night.png` (control) | 2 | 2 | — | byte-identical to HEAD; model's whole-frame floor |

Gate: `golden_goldenhour` Q-SKY **3 ✓** and Q6 **2** — **Q6 not met on the final
whole-frame pass** (the earlier sky-focused pass on the same calibrated sky gave
Q6 4; the current evaluator scores every golden/day frame 2 and also scores the
Phase-A glass frame and night control 2). Other golden-hour Q6 all 2 (not below
an equivalent floor; Phase 3's orchestrator-assigned 3 was a different scorer);
sky-only improvement is clear in the gradient descriptions (no slate-teal top,
no khaki mid-band, horizon gold not beige). Day captures keep bright clean blue
(probe table); this pass's whole-frame Q6 floor scores day 2 as well (Phase 3's
values came from a different scorer). Glass Q7 **2** on the final
pass (hit 82.3 % / Sobel 2.372× vs Phase A 2.358× — numeric gate met; vision
gate Q7 ≥ 3 not met on this evaluator, which also scored the untouched Phase A
glass 2; remaining limits: 256² env faces, blotchy dark-bronze reflections).

### Change-scoped captures + verify (Phase 3b)

Change set `{sky-radiance, exposure, dome-key, env-face, aerial, glass}` →
`captures.py affected` **92/108** (61 lit + 31 legacy night/dusk tags),
re-rendered and re-pinned; **guard PASS 16/16** unaffected; all non-lit rows
byte-identical (`loop_night` `74b71d3b…`, `res_night` `b85cb5c8…`,
`golden_night` `b13c11da…`); `SKY_SKY_RAD=off` reproduces the pre-radiance
`a5d7a65` captures byte-identically; matrix re-pinned once (run 1 day rows
moved / dusk+night identical, run 2 **6/6** byte-identical); `tod_strip`
rebuilt from six res frames. `qa_light.script` pins `sky_rad_bloom 1.3221 /
2.4000`. Tests **314** (`309 + 5` new `wave13p3b_tests.blood`), selftest 97 ×2,
20 QA invocations, `captures.py check` OK. Fresh-copy verify counts in
`tests/fixtures/phase19/NOTES.md §Phase 3b`. No Plasma edits, no DMG rebuild.
KI: top-30 % R−B deviation on res/ind (clean-blue chroma vs the −23 window) and
loop's occluded horizon recorded above; KI-37 remains open; glass Q7 limited
by the 256² env faces (RT/legacy SSR content); probes still default OFF.

## Wave 13 Phase 3 — engine integration: gpu3d v0.16.0, physical sky, FrameBatch, probes (2026-12-28)

App-side integration A of Wave 13 "real light". Only pin change: `plasma/gpu3d`
→ **v0.16.0 `a349bbd`** (terrain v0.6.0 / facade v0.7.0 / flora v0.8.0 pins
untouched — content pins land in Phase 4). No DMG rebuild (1.3.0 stays).

- **FrameBatch default ON** (`SKY_BATCH=off` A/B): the AO pre-pass + AO compute,
  scene frame, SSR and post chain are encoded into one command buffer and closed
  with a single commit+wait after `Post` and before `present_to_window`. A/B
  proof: batched vs unbatched renders are byte-identical on `res_day` with
  radiance on and off. `shadow` depth and env-face captures stay outside the
  batch (readbacks are refused inside a batch, gpu3d KI-66). The bench ledger
  reads `PassTimings`: `wait_ms`, `pass_total_ms`, per-pass spans
  (`pass_shadow/prepass/ao/scene/ssr/post_ms`), `sum_passes_gpu_ms =
  PassTimings.sum_gpu_ms()`, `bubble_ms = wait_ms − total_ms` on the batched
  path; the unbatched path keeps the Phase A `wall − ΣGPU − CPU` formula.
- **Physical sky radiance dome, default ON** (`SKY_SKY_RAD=off` escape): a
  three.js `Sky.js` Preetham port (`sb_sky_radiance` MSL + f64 CPU mirror in
  `sky_gpu.blood`) replaces the keyed day palette while the rendered Sun is
  above −0.005°; the 56-float dome block carries `U[10] = (rad_on, turbidity
  2.0, radiance_scale 0.32, sun_disc_gain 1.0)` (`sky_rad_uniforms` also takes
  eclipse `coverage` and suppresses the dome sun disc when coverage > 0 so the
  glow-sprite crescent stays readable — the eclipse capture regression caught
  and fixed). The sky body is capped at 1.6, the disc at 6.0. **Off-path = the
  committed keyed captures byte-identical** (verified on `res_day` and the
  full 47-row non-lit set).
- **Exposure key + derived bloom threshold** (`sky_hdr` post): exposure is
  multiplied by the luminance-keyed factor (60 % partial compensation against
  the 60° sky, clamped 0.90–1.12; measured day 1.0070 → `light_exposure 0.7955`
  vs 0.79 before; golden hour clamps at 1.12); bloom threshold is replaced by
  `1.05 × max non-disc sky luminance` (day 0.8461 + 0.08 loc lift; golden hour
  1.5384 + 0.08) with the loc `SKY_BLOOM_THRESH` add preserved. 0S target
  bloom was 0.96 day / 1.66 golden incl. the loc lift; the actual derived
  values are 0.9261 and 1.6184 (day/golden effective), recorded.
- **Env faces + analytic env from the new dome** (`env_sky_for_rad`,
  `env_sky_pick`): face captures use the radiance dome with disc gain 0; the
  analytic `EnvSky` fallback and `ground_lighting_rad` (haze colour + ridge
  gradients from `sky_horizon_rad`, lighting terms unchanged) follow; terrain
  fog + `Aerial.new_sky` (gpu3d flag 8192) are on only with the Sun above 0°.
- **ProbeAtlas wired, default OFF** (`SKY_PROBES=on|1|all`): CPU bake in
  `sky.gpu.probes` — 16×4×16 probes (25 m XZ cells, levels 2/16/30/44 m),
  16 Fibonacci rays + sun ray against exact building prisms (AABB reject +
  ring-edge refine), L1 SH calibrated so an open probe evaluates to the rig
  fill (`PROBE_SH_C0 0.282095`, `PROBE_SH_C1 0.325736`), 64×64 RGBA16F atlas
  (32,768 B; texel x = band·16+ix, y = level·16+iz; band-0 alpha validity),
  `PROBE_STEP_PER_FRAME = 256` → the 1024-probe grid finishes in **4 frames**;
  `probe_pump` uploads via `texture_f16` and binds with `set_probes`.
  `MeshOpts.probes` set on terrain, facade walls and facade extras. QA verbs:
  `probe_bake_ms`, `probe_valid_count`, `probe_atlas_bound`. QA-script bake:
  `valid 921` (chicago_res, 4 steps), atlas 32,768 B, `bound=true`; loaded
  bake 66–178 ms. Default stays OFF (no quiet-host ≤ +0.15 ms proof; low-sun
  vegetation exposure row open — gpu3d KI-67/68).
- **KI-37 (golden-ridge pale-blue seam) — NOT FIXED, recorded.** Attempts in
  `draw_terrain` (matte far rings: `specular 0`, `roughness 1.0`, ORM map
  dropped, `env_reflect 0`; then fog/aerial dropped; stand-ins/vegetation off)
  left the seam unchanged; a ring-tint debug shows the seam pixels are not
  ring-4 terrain under the debug tint, yet the capture's seam metric is 178 px
  committed / ~116 px under the radiance dome at `SKY_CAPTURE_JD
  2461213.333333` and **0 px at 2461213.30/.31/.32** — the pale-blue elbow
  follows the sky/exposure while the ridge stays ring 4. Root cause remains
  unresolved app-side; the Phase A hypothesis (far-ring GGX grazing specular)
  is not supported by the material-toggle evidence. Guarded by the
  `w13p3 KI-37 seam probe` test (metric ≤ 186); target 0 not reached.
- **QA / tests:** `tests/wave13p3_tests.blood` (+9 tests: uniform 192/probe
  atlas/aerial flag, radiance dome day zenith blue vs golden horizon warm, cap
  and disc, exposure key and derived bloom, `U[10]` lanes + eclipse guard,
  radiance env/horizon/ground lighting, probe bake in 4 frames + atlas layout
  + SH fill + occluded probe, ring/ray primitives, app wiring, KI-37 metric) =
  **309 tests** (`300 + 9`). `wave13pa` ledger test updated for the batched
  bubble rule. `qa_light` 29/29 (+`sky_rad_on`, `sky_rad_expo`,
  `sky_rad_bloom`, `batch_on`, `pass_wait_ms`, default-off probe verbs);
  `qa_site` unchanged. Script pins updated for recaptured matrix/hud/day
  captures (p4/p4b/p5/p6c/p6d, phase3b sky-pixel probe thresholds, eclipse
  probe values unchanged after the eclipse-guard fix).
- **Global capture pass 1 + repin.** New capture tags `sky-radiance`,
  `aerial`, `frame-graph` (vocabulary 34 → 37) mark the 61 lit rows (day,
  golden-hour, plus `tod_strip` and `layers_weather_veg`; `qa_terrain_dusk`
  added with reason: the dusk QA capture holds the stale day env face set, so
  its reflections carry the radiance dome — max 29 DN). Change set
  `{sky-radiance, aerial, frame-graph, exposure, dome-key, env-face, glass}` →
  `captures.py affected` **92 rows** (61 lit + 31 night/dusk rows matched by
  legacy tags), **guard PASS 16/16** unaffected; all 47 non-lit rows are
  byte-identical to HEAD (incl. `loop_night`, night/dusk matrix rows).
  `captures.py repin` rewrote pins; leftovers fixed manually: shared
  `hud_day`/`matrix day_1280` + `day_1024` tables (phase4 + matrix NOTES),
  phase18/phase19 compact tables (repin had concatenated digits), phase5/6
  notes, p4/p4b/p5/p6c/p6d/hud tests, `wave12p8` vocab (37), `tod_strip`
  remade from six res frames. Three captures restored to HEAD bytes after
  re-render showed only pre-existing HUD weather-string nondeterminism
  (`art_night`, `art_off`, `qa_ground_night_plain`: "clouds: none" vs
  "unavailable (offline)") — radiance-off reproduces HEAD exactly for the art
  rows, so they are not part of this change set. Matrix re-pinned once via
  `SKY_QA_MATRIX=1` (first run 4/6: day rows changed, dusk/night byte-identical;
  second run **6/6** byte-identical).
- **Vision (structured 1–5 scores, `vision_analyze`):**

  | Capture | Q6 | Q-SKY | Q7 | Baseline Q6 (phase18 NOTES) |
  | --- | ---: | ---: | ---: | --- |
  | `golden_goldenhour.png` | 2 | 2 | 1 | 3 |
  | `golden_day.png` | 2 | 3 | 1 | 2 |
  | `loop_day.png` | 2 | 2 | 2 | 2 |
  | `res_day.png` | 2 | 3 | 1 | 2 |
  | `ind_day.png` | 2 | 2 | 1 | 2 |
  | `glass_closeup.png` | 3 | 3 | 2 | Q7 3 (Phase A) |
  | `loop_night.png` (control) | 3 | 4 | — | byte-identical to HEAD |

  Gates: **Q6 ≥ +0.5 on 3 of 4 golden-hour — NOT MET** (structured scoring
  keeps every day/golden Q6 at 2/5; `golden_goldenhour` reads 2 vs 3 baseline);
  **glass ≥ 235 px −80 % — MET** (`glass_closeup` right-tower block px ≥ 235
  = **0**, max DN 228, px ≥ 250 = 0 across all six radiance captures);
  **night kept — MET** (byte-identical, `Q-SKY 4`). The sky reads as a real
  physical gradient (warm horizon, blue zenith) but the scene still fails the
  high-end CG bar on lighting-material integration — Phase 4 content + Phase 5
  vision gate own the residual.
- **Bench (loaded, NOT QUALIFIED):** 5 sites × day/dusk/night × {1x, 2x}, 3
  runs/block, `SKY_BENCH_FRAMES=20`, `load1` 3.43–6.16 (never < 2.0; no quiet
  window). Ledger on the batched path: `wait_ms` 3.0–5.8 ms (1x), bubble
  0.4–0.8 ms (was 0.0–1.2 loaded Phase A); loaded 1x day walls synthetic 3.6 /
  chicago 4.1 / res 5.6 / ind 4.7 / golden 6.3 ms (Phase A 4.3/5.3/6.4/5.4/7.2);
  `H_provisional = 1.7 ms` (8.0 − 6.3 golden). Full table + per-group CPU in
  `BENCH.md §Wave 13 Phase 3`.
- **KIs:** KI-37 remains open (far-ridge pale-blue seam; app attempts above;
  target 0 unmet, baseline guarded); probe default-off rationale (gpu3d
  KI-67/68: +0.125 ms library measure vs quiet-host gate ≤ +0.15 ms, low-sun
  vegetation exposure row); eclipse dome-disc guard added; pre-existing HUD
  weather-string nondeterminism in 3 QA captures (restored);
  `tod_strip` still has `command: null` (mosaic helper not in repo).

## QA — change-scoped capture verification (Wave 12 Phase 8, 2026-12-28)

Owner complaint: *"we need to improve this qa loop, taking snapshots upon
snapshots of things that were not changed doesn't make any sense at all, we
should only be looking at things that changed and potential regressions."*
Policy: `~/.hermes/skills/skiesabove-blood-maintenance/references/qa-change-scoped-verification.md`
(implementation section appended there). **This commit is QA tooling + docs
only — no capture was re-rendered and no rendered output changed; DMG 1.3.0
stays at `a1b581d` (next release rebuild picks this up).**

- **Single source of truth:** `tests/fixtures/captures.json`, generated by
  `scripts/gen_captures_manifest.py` (re-runnable, deterministic). One row per
  committed capture PNG — 107 rows (path, bytes, sha256, phase, tags,
  command, notes), covering phase2–phase18 incl. the six matrix baselines.
  Runtime **data** PNGs are excluded (56 `dem/` tiles, 9 `phase3/terrain/`
  tiles, 12 `phase5/tiles/` tiles); 106/107 rows carry a documented command
  (`phase18/tod_strip.png` is null — its mosaic helper is not in the repo).
  Tags use the fixed 34-tag policy vocabulary; the curated family table lives
  in the generator and is documented in `tests/fixtures/captures_NOTES.md`
  (tag histogram there; `sky-lines,night-sky` → 33/107 rows,
  `env-face,glass` → 86/107, `light-rig` → 90/107).
- **Tool:** `scripts/captures.py` (python3 stdlib only):
  - `check [--json]` — hash pass: every manifest row vs disk bytes+sha256,
    plus untracked capture PNGs; exit 1 on mismatch/missing/untracked.
  - `affected --change-tags a,b [--json] [--commands]` or
    `affected --change-src <brief.md>` — rows whose tags intersect the change
    set, with per-tag counts.
  - `guard --change-tags a,b [--sample N] [--json]` — asserts every
    UNAFFECTED row still matches the manifest (changed unaffected =
    regression); reports affected changed rows as pending re-pin; `--sample`
    prints a deterministic sampling plan (never renders).
  - `repin --change-tags a,b [--dry-run] [--force --reason TEXT]` — updates
    manifest rows for changed affected captures, refuses changed rows outside
    the change set (exit 2) unless `--force --reason` (recorded in
    `tests/fixtures/captures_changes.jsonl` with old→new hashes), then
    rewrites old 64-char sha256 and decimal bytes (plain + comma-grouped
    tokens) in `tests/**/*.blood` and `tests/fixtures/**/NOTES.md` (per-file
    counts, ambiguous/unmapped warnings). Matrix rows are guard-only
    (`SKY_QA_MATRIX=1` + `report.json` remain an explicit manual step).
  - `notes [--change-tags …]` — prints the workflow/affected commands;
    `selftest` — 26 pure checks on a temp synthetic repo (exit 0).
- **Brief convention:** every phase brief opens with the change set, e.g.
  `CHANGE SET: {sky-lines, night-sky}`. Only captures whose tags intersect it
  are re-rendered/re-pinned/vision-reviewed; every other capture is a hash
  guard.
- **Workflow:**
  ```sh
  python3 scripts/captures.py affected --change-tags sky-lines,night-sky   # 33 / 107 rows
  # re-render ONLY those rows with their manifest commands ($APP = release binary)
  python3 scripts/captures.py repin --change-tags sky-lines,night-sky --dry-run
  python3 scripts/captures.py repin --change-tags sky-lines,night-sky
  python3 scripts/captures.py check                                      # all rows match disk
  python3 scripts/captures.py guard --change-tags sky-lines,night-sky    # unaffected unchanged
  ```
  `scripts/verify_fresh.sh` now runs `python3 scripts/captures.py check`
  after the release test run (and prints `affected` when `SKY_CHANGE_TAGS` is
  set). A full recapture (`diff -rq tests/fixtures` empty) remains only for
  closeout or a truly global change set (light rig / look / exposure).
- **Evidence:** `captures.py selftest` 26/26; `check` OK (107 rows, no
  untracked PNGs); `wave12p8_tests.blood` 2 tests (manifest parses, fields,
  vocabulary, ≥ 70 % commands, tag invariants, tooling/docs wiring); fresh
  copy check ok; **294/294 tests** (`--release`, no verdict cache), selftest
  97/97 ×2, QA `qa_light` 17/17, matrix 6/6; no capture bytes changed.

## Wave 12 Phase 7 — closeout: version 1.3.0, DMG rebuilt + verified, owner fixes A/B, full recapture, quiet-bench NOT QUALIFIED (2026-12-28)

Wave 12 is **COMPLETE**. Final pins: **gpu3d v0.15.0** `fd6e480`, **facade
v0.7.0** `0df7e32`, **terrain v0.6.0** `caa0ada`, **flora v0.8.0** `2df6827`,
**weather v0.1.1** `077ac14`, **typology v0.1.0** `974d9d3`; plasma root
`830e159`; app version **1.3.0**.

### Wave 12 delivered (what the wave shipped)

- **Lighting / look:** light rig v12 (sun colour by altitude, Kasten–Young,
  low fills, exposure by sun alt × site), `PostSettings.look = Look.wave12()`
  (`SKY_GRADE=off` restores `None`), `ShadowConfig.softness` (1.32 @10°,
  extent 280 m golden hour), dome keying (full ≤ 12°, zero ≥ 35°; golden-hour
  top-sky R−B +38/+21/+40/+44), SSR bilateral full-res upsample +
  `SsrMode.Add/ReplaceEnv` research (`Add` default, 54.3 % → 66.4 % hit after
  glass retune, Sobel 2.07×), env faces **256²** with the static-view capture
  fix. Owner fix A: env-face capture camera basis + X-mirror — upper glass
  reflects sky/ground correctly (no grass on upper glass).
- **Terrain v0.6:** clustered junctions (**junction∩junction 0.0, strip∩junction
  0.0, loop trim 0.0** on all four sites), **ambientCG Grass004** CC0 lawn tile
  (G−R +29.5 DN with tone; day ground pixel (174,200,94)), KI-33 altitude-rule
  fix + snow test, KI-34 mip-footprint bake fix, far ring 2048×512 opt-in
  (`SKY_FAR=hires`, default OFF), far-LOD pitched roof prisms.
- **Flora v0.8:** crown C (broadleaf gap 24.2 % / 10,042 tris, maple 26.1 %,
  conifer 17.4 %), 16-triangle clump sward (res 1,394 clumps / 22,304 tris;
  golden scrub view 4,902 / 78,432), dry-shrub atlas + scrub cells (308
  shrubs within 80 m at the scrub view), soft-gated trees (res 369 / golden
  418).
- **Facade v0.7:** ring-conformant extras (341 → 0 > 2.6 m), `roof_check.ok`
  995/995 (`loc_filter_extras` deleted), saw-tooth glazing bands, glass
  roughness 0.08 / boost 2.8, far-LOD roof prisms.
- **Weather v0.1.1 + clouds path A + sky:** METAR (AWC) + Open-Meteo fixtures
  (5 pairs) + `SKY_WEATHER=off|live|fixture|fixture:<name>`, cloud deck path A
  in the dome `CustomShader` (1024×512 equirect, 2.0 MiB, bake 38/31 ms),
  cloud occlusion of stars/Milky Way/line ribbons (D21b), cloud light coupling
  (`ground.sky_occ`), lit-disc planets (Venus/Jupiter/Mars/Saturn, Moon sphere
  path) + Saturn ring halves, `clouds:` status line in a dark pill. Owner fix
  B (night-only): `LINE_HDR_DIM_GAIN` 0.53 → **0.95** plus a ×2.0
  below-horizon ribbon alpha scale (`line_hdr_alpha_scale`, 1.0 for sun alt
  ≥ 0 — day path byte-identical); night line-core mean luma ×1.88–1.98 vs
  0.53 (hdr_night 27.54 → 54.57, city_night 26.78 → 50.24), line max
  212–213 < star cap 245, sky clip 0.
- **Pure-sky viewing (D22):** Layers panel **WEATHER** toggle (default ON;
  OFF = no deck, `clouds: off`, occlusion off) and **VEGETATION** toggle
  (default ON; OFF = no trees/sward/shrubs/shadows/env contribution, ground
  stays) — 12 toggles, click-routing + `layer_weather` / `layer_vegetation` /
  `ground_vegetation_on` QA verbs, drawer capture.
- **Packaging (D15/D23/D24):** bundle carries real sites/DEM/weather/phase3
  runtime data, discovery paths, `SKY_SITE=auto` (bundled chicago at boot),
  SITE selector chips (AUTO SYN LOOP / RES IND GOLDEN, click-routed to
  `Msg.SetSite`), About card **Version 1.3.0** with all 7 attribution lines.

### Owner fixes A/B — probes (Phase 7)

- **A (grass on glass):** env-face camera basis matched to
  `g3d_env_face_sample` (+ X-mirror); new QA verbs `env_face_rgb` /
  `env_face_luma` / `env_face_lr`; chicago_res day face luma 0..5 =
  173.94 / 161.49 / **154.84 (sky rgb 119,160,208)** / **77.14 (ground rgb
  78,77,75)** / 144.28 / 142.46. Side effect (sky bounce on terrain/lawn):
  `city_day` shadow 79.4 → 106.7 vs sunlit 165.2 (ratio 0.65); `trees_day`
  shadow 104.6 vs 173.9 (0.60). Vision: `glass_closeup` 3/5, no grass on
  upper glass; residual smear on the blue tower.
- **B (night lines):** table

  | capture | 0.53 (HEAD) | 0.95 gain only | 0.95 + α×2.0 |
  | --- | ---: | ---: | ---: |
  | `hdr_night.png` line-core mean luma | 27.54 | 38.07 (1.38×) | **54.57 (1.98×)** |
  | `city_night.png` line-core mean luma | 26.78 | 36.14 (1.35×) | **50.24 (1.88×)** |
  | city_night right-sky px / energy | 2,479 / 43,110 | — | **2,979 / 66,317** |

  Day path (`line_alpha` floor 0.05, above-horizon α scale 1.0) unchanged.

### Fixture consistency (Phase 7)

**105 tracked PNGs re-captured** (env faces + `clouds:` status strip +
night/dusk lines), all hashes/sizes/NOTES/tests refreshed mechanically (0
stale refs); `phase14/trees_day.png` re-captured with the Wave 10 Phase 6
reframe and the stale phase14 NOTES reproduction corrected; matrix
**re-pinned once** (6/6) and self-compare `bytes_identical=true`; new
`tests/wave12p7_tests.blood` (3 tests) → **292 tests** (`289 + 3`).

### Testing (Phase 7 fresh rsync copy, release, no verdict cache)

- `blood check` ok; **292/292 tests** (`--release`,
  `BLOOD_NO_VERDICT_CACHE=1`); selftest **97/97 ×2** (repeat-safe).
- 19 QA scripts green: 50/16/18/18/60/54/34/48/20/30/48/32/6/59/39/17/29/21/
  21/84 (`qa_bundle_site` 41/41 + `qa_bundle_weather` 9/9 on the copied-out
  DMG bundle); golden matrix **6/6**; capture reproducibility `diff -rq
  tests/fixtures` empty.

### Bench (quiet-host protocol — **NOT QUALIFIED**: host LOADED, load1 5.4–6.7)

3 runs/block, steady min/median wall ms / GPU ms; first = median first-frame ms
(loaded host; StorageManagementService + Hermes renderer kept load1 3.7–15.4,
never < 2.0 in the 15-min window).

| Site | tris | day wall | dusk wall | night wall | day GPU | dusk GPU | night GPU | first d/d/n ms |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| synthetic | 520,040 | 7.1/9.6 | 13.9/17.0 | 10.1/14.4 | 3.0/3.3 | 7.0/10.1 | 6.5/9.3 | 1363 / 1427 / 1646 |
| `chicago` | 356,166 | 14.4/15.4 | 6.6/6.9 | 11.7/13.1 | 4.6/5.5 | 4.0/4.1 | 7.1/7.5 | 1644 / 1367 / 1581 |
| `chicago_res` | 1,035,718 | 7.2/11.9 | 13.0/15.2 | 11.0/14.4 | 3.2/4.0 | 8.9/8.9 | 6.1/8.9 | 1365 / 1913 / 1596 |
| `chicago_ind` | 308,486 | 6.9/15.7 | 9.2/12.8 | 8.6/9.1 | 2.8/6.8 | 5.7/6.2 | 5.3/6.0 | 985 / 921 / 975 |
| `golden` | 1,202,414 | 9.2/9.6 | 8.0/12.9 | 9.5/12.0 | 4.2/4.2 | 3.8/5.0 | 5.5/8.4 | 1597 / 1393 / 1471 |
| bundle auto→chicago | 340,753 | 6.6/8.7 | 6.3/8.8 | 8.2/11.8 | 2.3/3.4 | 2.8/3.5 | 4.0/6.7 | 1318 / 1297 / 1522 |

Day ≤ 8.0 / dusk ≤ 15 / night ≤ 13 targets and first-frame gates (≤ 0.9 s
fixtures / ≤ 1.1 s loc) are **NOT QUALIFIED** on this loaded host; the hard
16 ms gate passes on every block except two loaded median outliers (synthetic
dusk 17.0, cloud-off night 16.5; block minima 13.9 / 12.2). Cloud on/off ABBA
(`chicago_res`, SCT fixture): GPU medians off 4.6/5.0, 7.4/5.3, 6.8/9.1 vs
SCT 4.1/4.0, 6.6/8.8, 9.0/7.4 (day/dusk/night) — same-mode spread 1.6–2.3 ms
≫ +0.3 ms target → delta **NOT QUALIFIED**.

### DMG 1.3.0 (rebuilt at final HEAD)

`scripts/package_dmg.sh 1.3.0` → `dist/SkiesAbove-1.3.0.dmg`
**133,364,311 B** (127.2 MiB), sha256
`2cb2697c5e46cf42b9889b2a4085ff683e109dab635f1e03f0df8d057f5f6118` (supersedes
the Phase 6 `368e0a8a…` at `87bd444`). `hdiutil verify` **VALID** (CRC32
`$EFA28431`); mounted volume `Skies Above 1.3.0`, `plutil -lint` OK
(`com.alejandrodelvillar.skiesabove`, 1.3.0 both keys), `AppIcon.icns` ==
`packaging/AppIcon.icns`, adhoc codesign valid, binary 6,009,424 B
`5fbd22d5…`, detach clean. Copied-out bundle: boot auto→chicago (192 b,
base 181.29, `site: chicago (bundled)`, no `procedural terrain (no DEM)`),
SCT weather fixture from the bundle (`clouds: 50 % SCT ... (METAR KMDW
281153Z)`), GOLDEN chip capture, About `Version 1.3.0` — all vision-checked.

### Known limits (honest — against the high-end CG bar)

- Bench sign-off **NOT QUALIFIED** (host never quiet): budgets, first-frame
  gates, cloud GPU delta unqualified.
- Realism is **REVIEW / passed-with-KI** against the high-end bar: day
  lighting Q6 3/5 / Q1 2/5; golden hour 2.5/5 (weak long shadows); glass Q7
  3/5 (smeared reflections, highlight rims); sward/trees 4/5 only at close
  framing; golden scrub 2/5; terrain far-ring KI-36 pale seam (far hires
  default OFF); SCT cloud probe 72.44 % (>5 DN) outside the 25–55 % band and
  SCT vision 3–4/5 (deck morphology/resolution at 1024×512); night sky ok;
  planets simple renders (no ring shadow/translucency); live weather fetch
  untested; bundled building clip radius ~350–450 m; HUD long debug footer
  legibility.
- Handed to Wave 13: light transport (RT hardware spike / GI / irradiance
  probes — 0L-B deferred), glass reflection legibility + highlight rims,
  golden-hour shadow strength, lawn saturation / terrain material at distance
  / KI-36 far-ring seam, crown/grass art depth at true close-up, cloud deck
  morphology at 1024×512, simple planet renders, live weather fetch,
  clip radius, HUD footer, quiet-host bench; Wave 11 residuals unchanged
  (interior parallax, weathered materials, scrub biome ground).

## Wave 12 Phase 5c — weather v0.1.1 pin + cloud re-captures + status pill, planet zoom framing, SCT shader iteration (2026-12-28)

Pins bumped: **weather v0.1.1** (`077ac14`, tag v0.1.1; submodule checked out
from `cd638b1`; no Plasma edits). Deck 1024×512 RGBA8 2,097,152 B,
straight-alpha RGB. Library sheet sun (66.704°, 222.669°): SCT covered
**0.49968** FNV `6124502898456823764` (bake 54.9 ms); OVC covered **1.0**
FNV `8957486863232383733` (35.1 ms, ~6 % brighter RGB); clear FNV
`8842432114623390501` unchanged. App-baked deck at QA JD 2461213.291667:
SCT cover 0.4997 FNV `3123953426293582032`, OVC cover 1.0 FNV
`13822025388065751251`. New QA verbs `cloud_deck_fnv` / `cloud_deck_cover`.

- **Cloud shader** (`sky.gpu/sky_gpu.blood` `sb_cloud_deck`, app-only):
  straight-alpha fix (`cs = tx.rgb`; the v0.1.0 `tx.rgb / a` un-premultiply
  over-brightened v0.1.1 edges/cirrus into a white halo — root cause of the
  5b grey-core/white-ring read), silhouette-normal dome shading for thick
  cloud from the deck-alpha gradient (sun-facing top bright, flat underside
  cool), wide ±3° alpha-minimum overcast detect (OVC keeps neutral grey;
  cumulus gets a ×1.38 sunlit lift), silver lining gated to thin veils, crisp
  thick alpha ramp, rotated ~35° fine strand field for thin fibrous erosion +
  brightness modulation.
- **Vision (honest)**: `clouds_sct` **3/5** (from 2.5; gate 3.5 NOT met after
  2 shader rounds — residual = v0.1.1 deck morphology: broad smooth cirrus
  bands, uniform rounded cumulus bubbles); `clouds_ovc` **5/5** (≥4 gate);
  `clouds_clear` 4/5 byte-identical (`d2dfed11…`); `clouds_night_ovc` stars
  hidden + `clouds:` line legible on a dark pill; `saturn_zoom` 3/5 (globe +
  tilted ring + gap clean, no shards); `planets_zoom` 3/5 (crescent fills 42 %
  width).
- **Status pill**: the plain status layer (`draw_app_plain`) wraps
  `status_clouds` in a `v.col("status_clouds_pill", …)` box with dark
  translucent bg rgba(0.03,0.04,0.06,0.78), radius 5, pad 8×5 (`Kind.Text`
  nodes do not paint `Style.bg`); other status lines unchanged.
- **Planet zoom framing**: `saturn_zoom.png` FOV 0.12° → **0.022°** (ring
  484 px = **37.8 %** of frame width, planet radius 103 px, clamp honest),
  `planets_zoom.png` FOV 0.12° → **0.018°** (Venus diameter ~544 px = 42 %).
  Saturn ring z-fighting fixed: `build_saturn_ring_half(…, far)` splits the
  annuli; `sky_hdr` caches `planet_ring_far`/`planet_ring_near` and draws the
  far half before the globe, near half after it (both `depth_test = false`,
  `blend_alpha = true`).
- **Probes**: day rows 0–500 vs base — clear 0.00 %, **SCT 72.44 %** >5 DN
  (plan 25–55 % → **outside, above**; >0 99.41 %), **OVC 90.94 %** (plan ≥90 ✓,
  >0 98.85 %); night OVC 100 % of 8,146 star-like px attenuated (31.7 % below
  half-threshold); night SCT 46.4 % affected (18.4 % hidden + 28.0 % dimmed).
- **Captures**: `phase18/clouds_clear.png` unchanged; `clouds_sct.png`
  1,733,534 B `c47aff8b…`; `clouds_ovc.png` 1,594,906 B `04a1f2bc…`;
  `clouds_night_ovc.png` 1,160,595 B `cd67a2e1…`; `planets_zoom.png` 88,507 B
  `af72fc2d…`; `saturn_zoom.png` 62,660 B `c1d8528b…`; pill re-captured
  `phase17/loc_switch_golden.png` (1,414,041 B `4540419a…`) and
  `loc_switch_res.png` (1,409,905 B `b1320598…`) — only the status text rows
  moved; no other committed PNG changed. Full table/commands in
  `tests/fixtures/phase18/NOTES.md` §Wave 12 Phase 5c.
- **Tests / QA / verify**: `wave12p5b_tests` pins the v0.1.1 deck FNV/cover;
  `qa_weather.script` 29/29, `qa_weather_sct.script` **21/21**,
  `qa_weather_ovc.script` **21/21**; fresh copy check ok, **289/289 tests**,
  selftest **97/97** ×2, all 19 QA scripts + `qa_weather*`, matrix 6/6.
- **Bench (LOADED host, load1 5.8–8.6 — annotated, not a budget run)**:
  steady medians day/dusk/night ms — synthetic wall 7.6/9.1/14.1 GPU
  3.0/4.7/8.9; chicago 6.5/8.1/8.7 · 2.3/3.6/4.4; chicago_res 7.5/5.5/12.9 ·
  2.8/2.5/7.5; chicago_ind 5.0/5.8/6.8 · 1.8/2.9/3.9; golden 8.4/9.9/6.6 ·
  3.4/4.6/3.2; first frames 794–1527 ms loaded; tris 259,859–921,998. Cloud
  on/off A/B chicago_res GPU medians off 3.5/2.5/7.4, SCT on 5.4/5.0/6.7,
  OVC on 8.7/6.5/7.7 — same-mode spread 2–4 ms → **≤ +0.3 ms cloud delta not
  qualified** (quiet host owed). Hard 16 ms gates PASS on this run.
- **Final pins:** gpu3d v0.15.0 `fd6e480`, facade v0.7.0 `0df7e32`, terrain
  v0.6.0 `caa0ada`, flora v0.8.0 `2df6827`, **weather v0.1.1 `077ac14`**,
  typology v0.1.0 `974d9d3`, showcase v0.1.0 `70d2814`, viewcard v0.1.1
  `47e127f`. DMG 1.3.0 (`dist/SkiesAbove-1.3.0.dmg`) stays the `87bd444`
  build; rebuilt in Phase 7.
- **Limits:** SCT 3/5 < 3.5 Q7 gate (deck morphology in `plasma/weather` —
  1024×512 band cirrus / bubble cumulus); planet zoom renders are simple (no
  surface bands/atmosphere, ring no shadow/translucency, Venus terminator
  soft); bench LOADED; `SKY_WEATHER=live` untested.

## Wave 12 Phase 6 — packaged real data, discovery paths, SITE selector, version 1.3.0 + DMG 1.3.0 (2026-12-28)

No Plasma edits, no pin changes (weather stays **v0.1.0** `cd638b1`; Phase 5c
pins v0.1.1 and re-captures the clouds, after which the bundled weather
fixtures are re-checked). Repo default behaviour is unchanged: with no
`data/sites` next to the binary the selector still defaults to **synthetic**
(so committed captures and the golden matrix stay byte-identical apart from
the HUD changes listed below).

- **Bundle layout (`Contents/Resources/data/`)** — `scripts/package_dmg.sh`
  now stages real data alongside `assets/`, `gpu/`, `art/`:

  | Group | Files | Bytes | Contents |
  | --- | ---: | ---: | --- |
  | `sites/{chicago,chicago_res,chicago_ind,golden}/` | 20 | 2,394,651 | `site.json`, `buildings.json`, `roads.json`, `veg_density.json`, `SOURCES.md` |
  | `dem/{chicago,chicago_res,chicago_ind,golden}/` | 56 | 3,495,135 | z14 terrarium PNG tiles (chicago 12, res 16, ind 12, golden 16) |
  | `weather/` | 21 | 655,065 | 5 fixture pairs (`*.metar.txt` + `*.openmeteo.json`), `SOURCES.md`, `raw/` provenance |
  | `fixtures/phase3/` | 10 | 15,683 | `overpass_chicago.json` + 9 `terrain/` PNG tiles (runtime only — NOT the 1.1 MB capture PNG / NOTES) |

  **Raw data added: 6,560,534 B (6.26 MiB), 107 files.** `NOTICE.md` is
  bundled at `Contents/Resources/NOTICE.md`; `README.md` is not bundled.
  App bundle `build/package/SkiesAbove.app` ≈ 135,604 KiB (data/ 128,128 KiB,
  binary 5,976,544 B, sha256 `b55d83aa…`).
- **Discovery paths (bundle vs repo, one binary):** `sky.app.sites_dir()`,
  `dem_dir()`, `weather_dir()` pick `SKY_SITES_DIR`/`SKY_DEM_DIR`/
  `SKY_WEATHER_DIR` if set, else `pick_data_dir("", "data/<kind>",
  "tests/fixtures/<fixture>")`: `data/<kind>` → `../data/<kind>` (packaged
  launcher cwds into `Contents/Resources`) → `tests/fixtures/…` →
  `../tests/fixtures/…` (repo root). DEM loads, site bundles and weather
  fixtures all go through these (`weather_fixtures_dir()` probes the same
  order; new `weather_for_obs_in` / `resolve_weather_fixture_in` keep
  `sky.data` pure-`Fs`). Tests cover both a fake `<tmp>/Contents/Resources/data`
  tree (493-building bundle, 16-tile DEM grid base 182.71 m, SCT weather
  fixture pair) and repo mode (`../tests/fixtures/...`).
- **`SKY_SITE` default = `auto` when bundled:** `sites_bundled()` →
  `data/sites` or `../data/sites` exists → boot site `auto`, else `synthetic`
  (repo). `SKY_SITE=<code>` always wins. `auto` = nearest bundled site within
  **50 km** of the observer (haversine; `resolve_site`), touching the
  `apply_observer`/`rebuild_ground_for_site` Phase 4.5 path; > 50 km →
  synthetic fallback (Phase 4.5). Resolution table (unit-tested):
  Chicago Loop 41.8781,−87.6298 → `chicago`; Chicago res 41.968,−87.675 →
  `chicago_res`; chicago_ind 41.8307,−87.71857 → `chicago_ind`; Boulder
  40.015,−105.2705 → `golden` (29.16 km); Denver-airport 39.8561,−104.6737 →
  `golden` (48.08 km); Naperville 41.7508,−88.1535 → `chicago_ind` (37.14 km);
  Joliet 41.525,−88.0817 → `chicago_ind` (45.44 km); Milwaukee / New York /
  London → `synthetic`; 49.9 km vs 50.02 km north of res crosses the boundary.
  Manual chips never auto-switch; moving the observer while a manual choice is
  active re-resolves the site and switches the selector back to `auto`
  (Phase 4.5 behaviour).
- **SITE selector chips** in the Sky-state panel (`draw.blood`
  `draw_site_panel`): two rows `AUTO · SYN · LOOP` / `RES · IND · GOLDEN`
  (ids `site_row0/site_row1` + `site_auto|site_syn|site_loop|site_res|
  site_ind|site_golden`), `Msg.SetSite(str)` → `apply_site_choice`, an
  `effective: <site>` (or `effective: <site> (auto)`) line (`site_eff`;
  `sky.hud.site_effective_text`), active chip highlighted (`Choice` style;
  AUTO shows the effective resolved site in the line). Panel grew +72 px,
  `hud_obstacles` right-column height now 44 + **424** (Sky) + 331 (LAYERS).
  Click-routing regression in `tests/wave12p6_site_click_tests.blood` (12
  chip clicks + highlighted chip + header no-op + obstacle coverage + source
  lint).
- **Version 1.3.0:** `sky.hud.APP_VERSION = "1.3.0"`, `package_dmg.sh`
  default VERSION 1.3.0. About card keeps the five existing lines and adds
  `Ground materials: ambientCG Grass004 (CC0)` and `Weather: NOAA/NWS AWC
  METAR (public domain), Open-Meteo (CC BY 4.0)` (7 lines, card fits; capture
  `tests/fixtures/phase16/about_hud.png` re-captured; `qa_about.script`
  asserts `about_version Version 1.3.0`).
- **DMG 1.3.0:** `scripts/package_dmg.sh 1.3.0` →
  `dist/SkiesAbove-1.3.0.dmg` **134,338,006 bytes** (128.1 MiB, ceiling ≤ 150
  MB), sha256
  `368e0a8a05e009821e2bb76d3e9c083d8a998d7eb8a985d40c30e4c839d1b3e0`
  (1.2.0 was 118,039,017 B; +16,298,989 B = +6.56 MB data + larger 1.3.0
  assets). `hdiutil verify` VALID; mounted `-nobrowse -readonly` (volume
  `Skies Above 1.3.0`, Applications symlink); `plutil -lint` OK,
  `CFBundleIdentifier` = `com.alejandrodelvillar.skiesabove`,
  `CFBundleShortVersionString` = `CFBundleVersion` = 1.3.0; `AppIcon.icns`
  sha256 == `packaging/AppIcon.icns` (`75a66100…`); codesign adhoc; binary
  sha256 `b55d83aa…`. Copied-out bundle runs: default boot (no `SKY_SITE`)
  → `auto` → `chicago` bundled, `loc: 192 buildings, 400 cells (chicago,
  fixture)`, base 181.29 m, no `procedural terrain (no DEM)`
  (`qa_bundle_site.script` 41/41; captures `bundle_auto_day.png`,
  `bundle_chip_golden.png` — GOLDEN chip, `site: golden (bundled)`, 233
  buildings, base 1729.54 m — and `bundle_about.png`, Version 1.3.0 + all 7
  lines unclipped); weather fixture from the bundle
  (`SKY_WEATHER=fixture:sct_kmdw_281153Z`, `SKY_SITE=chicago_res`):
  `qa_bundle_weather.script` 9/9, deck bound (`clouds_draw on`), status
  `clouds: 50 % SCT 25000 ft, FEW 1800 ft (METAR KMDW 281153Z)`, occ 0.3125.
  Full lines in `packaging/NOTES.md` §"Release artifact — 1.3.0".
- **Pure-sky mode:** WEATHER + VEGETATION off (add TERRAIN + OSM BUILDINGS
  off for an empty horizon) still gives the pure-sky view; bundled real data
  only changes what loads when those layers are on.
- **QA / tests / captures / docs:** `tests/fixtures/phase18/qa_site.script` (repo
  mode chips + auto: 84/84), `qa_bundle_site.script` (bundle mode: 41/41),
  `qa_bundle_weather.script` (bundle weather fixture: 9/9); new
  `tests/wave12p6_tests.blood` (3 tests: model/discovery/selector),
  `tests/wave12p6_site_click_tests.blood` (1), `tests/wave12p6_capture_tests.blood`
  (2) → **289 tests** (283 + 6);
  selftest **97/97** (x2; + `site choice` check). HUD captures re-captured
  for the +72 px Sky panel: matrix 6 frames, `phase4/hud_day.png`,
  `hud_night.png`, `phase5/picker_open.png`, `phase6/located.png`,
  `phase16/about_hud.png`; hash/size pins updated; new
  `phase18/site_chips.png`. Golden sky/ground captures elsewhere unchanged.
  The **golden matrix** was re-pinned once for the HUD-only change (second
  run 6/6 byte-identical, `report.json` unchanged `fa9081d8…`) — see
  `phase4/matrix/NOTES.md`.
- **Bench (bundled copied-out app, quiet-host protocol):** host **LOADED**
  (load1 5.35–5.48, gate < 2.0) → annotated, not a budget run. Bundled
  `auto`→`chicago` 1280×880 OSM+horizon, 3 runs: first frame day 982 / 1670 /
  1818 ms, dusk 1879 / 1748 / 1026, night 1917 / 1409 / 1160; steady medians
  wall day 7.3 / 18.0 / 10.8, dusk 17.7 / 5.6 / 5.9, night 15.8 / 16.7 /
  9.4 ms; GPU day 2.5 / 5.8 / 4.3, dusk 6.4 / 2.1 / 2.9, night 9.2 / 9.1 /
  5.1; tris 340,753. Bundle read cost is the fixture bytes (6.56 MB raw) on
  the same per-run load path (fresh store each run); no clean repo-vs-bundle
  A/B could be taken on this loaded host — a quiet-host A/B is owed.
- **Final Plasma pins (unchanged this phase):** gpu3d **v0.15.0** `fd6e480`,
  facade **v0.7.0** `0df7e32`, terrain **v0.6.0** `caa0ada`, flora
  **v0.8.0** `2df6827`, weather **v0.1.0** `cd638b1`, typology **v0.1.0**
  `974d9d3`, showcase v0.1.0 `70d2814`, viewcard v0.1.1 `47e127f`.
- **Limits:** weather pin v0.1.1 + cloud re-capture are Phase 5c; the SCT
  deck look is still 2.5/5; live weather fetch remains untested (no network
  in tests); bundle first-frame bench is loaded-host only; the packaged
  `Contents/Resources/data/fixtures/phase3` runtime subset excludes the
  1.1 MB phase3 capture PNG on purpose; README is not bundled (NOTICE.md is).

## Wave 12 Phase 5b — data-driven clouds (look path A), weather wiring, cloud occlusion + light coupling, lit-disc planets, WEATHER / VEGETATION toggles (2026-12-28)

No pin changes (weather **v0.1.0** was already pinned in Wave 12 Phase 0W; no
Plasma edits). The 1024×512 RGBA8 equirect deck (`weather.deck_bytes`, 2.0
MiB, +mips 2.67 MiB) is bound to the dome `CustomShader` through gpu3d v0.15
texture slots (`CUSTOM_SHADER_TEXTURE_SLOTS = 2`, `u_tex0`/`u_samp0`) and
sampled **by view direction** in the dome fragment shader; the per-pixel
shading (erosion, directional relief from the deck's own density gradient
toward the sun, silver lining, horizon compression, night dimming, near-opaque
overcast remap) runs at full screen resolution, so the 1024×512 deck is never
magnified as a flat bitmap (plan 0W NO-GO on path B, 3.2/5 → path A). The
shading lives in an `inline float4 sb_cloud_deck(...)` helper so the analytic
dome path is untouched.

- **Dome uniforms**: 56 floats (14 × float4) = 24 base + 8 analytic (legacy,
  `U[6..7]`) + 24 data (`U[8]` = on/alpha_gain/erosion_amount/erosion_scale,
  `U[9]` = shade_gain/silver_gain/0/0, `U[10..13]` reserved; max 128). Unbound
  texture slot reads 1×1 white. The env-face capture also binds the full
  56-float block (a 32-float block read `U[8]/U[9]` out of bounds — fixed:
  without it every golden capture drifted by ≤1 DN / reflections ≤22 DN).
- **Order / occlusion (D21b)**: dome CustomShader → additive sky points (stars,
  Milky Way, comets, non-disc planets, Sun glare) → **cloud deck composited
  inside the dome pass** (`col = mix(col, cl, aa)`, premultiplied sRGB deck
  colour un-premultiplied) → lines/sun glare/moon. `draw_custom_fullscreen`
  has blending off so the deck cannot be a separate blended pass; every later
  additive element is attenuated by the deck transmission
  `deck_transmission_at` / `deck_transmission_mesh` (1 − `deck_alpha_solid`,
  the same remap as the shader: 0.86→0.94 → 1) and the additive point cloud is
  attenuated in-place by `sky_cloud_occlude`; the Moon disc is drawn with
  `blend_alpha = true`, `alpha = trans` and skipped below 0.02.
- **Deck bake**: re-baked only when `cloud_deck_key(status, layers, sun bucket)`
  changes (FNV-1a over the resolved status string + layer count + sun alt 2° /
  az 4° buckets); bake 38/31 ms release (plan ≤ 150 ms), spread across frames
  by the pump. Status line: `clouds: …` verbatim D13d strings (`clouds: none
  (no weather data)`, `clouds: unavailable (offline)`, `clouds: off`,
  `clouds: 50 % SCT 25000 ft, FEW 1800 ft (METAR KMDW 281153Z)`,
  `clouds: 100 % OVC 9000 ft (METAR KORD 271351Z)`, `clouds: 0 % CLR (METAR …)`).
- **Weather wiring**: `weather_for_obs(obs_jd, site, cache_dir, offline)` in
  `sky.data` (cache + recorded-fixture time match; live AWC METAR + Open-Meteo
  behind `SKY_WEATHER=live` with offline/`allow_network` guard — never
  exercised by tests/captures). Default (no `SKY_WEATHER`, empty cache,
  `SKY_OFFLINE=1`) → `clouds: unavailable (offline)`; online default with no
  cache → `clouds: none (no weather data)`; **no clouds are drawn** and the
  golden captures stay byte-identical (`res_day`, `res_goldenhour`, `res_night`,
  `loop_day`, `golden_day` verified byte-identical).
- **Light coupling (D21b)**: `occ = clamp(0.55·low + 0.70·mid + 0.35·high)`
  (`weather.light_occ`) → `ground.sky_occ` → `ground_lighting_occ`
  (`ground.blood`): sun × (1 − 0.70·occ), shadow strength × (1 − 0.65·occ),
  ambient × (1 + 0.55·occ), hemi sky × (1 − 0.35·occ) with a cool tint,
  hemi ground × (1 − 0.20·occ), shadow softness + 0.60·occ; `occ ≤ 0` returns
  the v12 rig bit-identically. Probe (midday alt 66.8, Sun R 2.2301):
  occ 0 → 1.000; SCT 0.3125 → sun 0.78125 / shadow 0.7969; OVC 0.70 → sun
  0.510 / shadow 0.545; ambient 0.00031 → 0.08176 (OVC); hemi sky 0.19921 →
  0.14198.
- **Lit-disc planets (D21c)**: `planet_disc.blood` extends the Moon lit-sphere
  path (`moon_mesh` + `draw_mesh`) to **Venus, Jupiter, Mars, Saturn**;
  angular radius from the real equatorial radius and distance, clamped
  `[1.5 px, 28 px·tan30°/tan(fov/2)]`, `SKY_PLANETS_DISC=off` keeps the point
  path (4 planets removed from the point cloud when on → `sky_points` counts
  drop by the planets above the horizon; `qa_hdr.script` re-pinned 10→6,
  20689→20687, 29455→29452, 13→9). Phase shading for Venus/Mars from
  `sun_dir` (planet → Sun): Venus at JD 2461374.0 illum 0.265 (crescent),
  Jupiter 0.992, Mars 0.898, Saturn 0.998; Saturn ring drawn as a thin
  ring-quad band with a gap (bands 1.24/1.94/2.02/2.34 R, `SATURN_RING_ALPHA
  0.72`, `cull_back = false`). Negative-altitude planets are not drawn.
- **Owner add-on — WEATHER / VEGETATION toggles**: `Layers.clouds` is now the
  **WEATHER** layer (label `WEATHER`, default **ON**), new `Layers.vegetation`
  (`Layer.Vegetation`, label `VEGETATION`, default **ON**); drawer is 12
  toggles in 6 rows (`lg5` = WEATHER | VEGETATION), fits the 880 px frame.
  WEATHER OFF → no deck draw, `clouds: off`, occ 0 (rig = v12); WEATHER ON
  without data draws nothing. VEGETATION OFF → `ground_gpu.vegetation_on =
  false`: no flora depth in the shadow/AO prepass, no tree/shrub/sward/clump
  draws (counters 0), env face capture without vegetation; terrain/roads/
  buildings stay. QA verbs `layer_weather`, `layer_vegetation`,
  `ground_vegetation_on`; click routing test in `views_click_tests.blood`
  (centre + corner clicks on both buttons, plus rows `lg4`/`lg0` still route).
  **Pure-sky mode**: turn off WEATHER + VEGETATION (add TERRAIN/OSM for an
  empty horizon).
- **New env hooks**: `SKY_WEATHER=off|live|fixture|fixture:<name>` (fixtures:
  `sct_kmdw_281153Z`, `ovc_kord_271351Z`, `clear_kord_280251Z`,
  `golden_clear_kbjc_281215Z`, `golden_bkn_kbjc_252150Z`), `SKY_CLOUDS_DATA=off`
  (A/B deck off), `SKY_CLOUDS_ANALYTIC=1` (legacy Wave 10 analytic canopy,
  deprecated, no longer in the default path), `SKY_PLANETS_DISC=off`,
  `SKY_CLOUD_ALPHA=1.0`, `SKY_CLOUD_EROSION=0.70`, `SKY_CLOUD_ERO_SCALE=4.6`,
  `SKY_CLOUD_SHADE=3.4`, `SKY_CLOUD_SILVER=0.95`, `SKY_CLOUD_DENSITY=1.0`.
- **Sources / licences**: METAR observations — AWC (Aviation Weather Center)
  public domain; Open-Meteo forecast fields — CC BY 4.0 (fixtures in
  `tests/fixtures/weather/` + `SOURCES`).
- **Probes (res view JD 2461213.291667, sky rows 0–500 = 640,000 px)**: clear
  fixture **0.00 %** sky px changed vs no-data base (byte-identical);
  SCT **57.75 %** changed >5 DN (changed>0 74.5 %; plan probe 25–55 % — deck
  cover is 50 % of the sky dome, the visible band sits in the veiled low sky);
  OVC **92.47 %** (plan ≥ 90 %). Night (JD 2461199.667, star-like px = base
  luma > p50+12 in rows 0–350, 8,146 px): OVC **100 %** hidden (plan ≤ 2 %);
  SCT hidden 28.6 % + dimmed 6.1 % (34.7 % affected; plan 30–70 %).
- **Captures** (`tests/fixtures/phase18/`): `clouds_clear.png`,
  `clouds_sct.png`, `clouds_ovc.png` (res view, `SKY_STATUS=off`,
  `SKY_WEATHER=fixture:<name>`), `clouds_night_ovc.png` (res night JD, status
  line on, shows `clouds: 100 % OVC 9000 ft (METAR KORD 271351Z)`),
  `layers_weather_veg.png` (HUD layers drawer, WEATHER | VEGETATION row),
  `planets_zoom.png` (Venus crescent, FOV 0.12°, JD 2461374.0, yaw 130.089
  pitch 24.1623 eye 2.4 — the pitch subtracts the eye-height parallax of the
  1287 m planet shell: alt 24.2597 − eye·cos(alt)/1287 rad) and `saturn_zoom.png`
  (Saturn + ring, JD 2461278.875, yaw 192.6146 pitch 50.422).
- **QA / tests**: `tests/fixtures/phase18/qa_weather.script` (default/offline,
  29 checks), `qa_weather_sct.script` (19), `qa_weather_ovc.script` (19);
  `tests/wave12p5b_tests.blood` (8 tests) + `views_click_tests` (+1 layers click routing) → **283 tests** (274 + 8 + 1); selftest
  gains a WEATHER/VEGETATION toggle check. HUD/status captures re-captured
  because the drawer gained row 6 and the status strip gained the `clouds:`
  line (phase4 `qa/qa_script_capture`, phase5 `picker_open`, phase6 `located`,
  phase7, phase8, phase9, phase10, phase12, phase15, phase16 `about_hud`,
  phase17 `loc_switch_*`, phase18 `qa_light_env`) — hash/size tables + test
  pins updated; no sky/ground pixels changed outside the drawer/status boxes.
  The golden **matrix** (6 HUD frames) was re-pinned once for the same HUD
  change (sky/ground rows unchanged; `report.json` bytes unchanged
  `fa9081d8…`; 6/6 PASS after re-pin) — see `phase4/matrix/NOTES.md`.
- **Vision (honest)**: `clouds_clear` **4/5** (clean cloudless gradient),
  `clouds_ovc` **4/5** (solid grey-white ceiling, no blue holes, diffuse
  ground), `clouds_sct` **2.5/5** (below the 3.5 Q7 gate: the deck's High-layer
  wind-stretch reads as long bands that fan at low elevation, and the blobs
  read thicker than 25,000 ft cirrus; 3 shader iterations improved whiteness
  and softening but not the band geometry, which is baked in `plasma/weather`
  `deck.blood` — follow-up lib work), `clouds_night_ovc` stars/Milky Way fully
  hidden + status line visible, `planets_zoom` Venus crescent (terminator,
  dark side), `saturn_zoom` globe + ring with gap.
- **Bench (quiet-host protocol)**: see NOTES §Wave 12 Phase 5b — host LOADED
  (load1 > 2.0) → annotated, cloud on/off GPU delta recorded.
- **Limits**: SCT look below the 3.5 Q7 gate (above); SCT day change 57.75 %
  vs the 25–55 % probe band; live fetch untested (no network in tests).

## Wave 12 Phase 5a — terrain v0.6.0 + flora v0.8.0, clustered roads, sward/dry scrub, Phase 4 follow-ups (2026-12-28)

Pins bumped: **terrain v0.6.0** (`caa0ada`), **flora v0.8.0** (`2df6827`); no
Plasma edits. Assets re-baked: flora **27 PNGs / 58,982,400 B** (adds
`atlas_shrub_dry.png`, `ATLAS_SHRUB_DRY = 13`); terrain **20 PNGs /
58,720,256 B** (adds Grass004 material tile + `ring4_hires_{albedo,normal,orm}`
2048×512 via `ring_specs_far_hires`, +12.0 MiB; far hires **default OFF**,
`SKY_FAR=hires|std`; base upload ≈ 258 MiB); `terrain_materials/` gains
Grass004 + `detail_ground.png`; app tone kept R×0.88/G×1.02/B×0.94 (Grass004
G−R +29.5 DN after tone; probe asserts ≥28). Fog 150–4000 m, Aerial 0.00008 /
sun_hint 0.80, day haze 0.38/0.44/0.54, ring3 0.95/0.96/1.02, ring4
0.90/0.91/0.96; material bakes use the **absolute** heightfield (KI-33);
detail tile stays 32 m / 0.5 (KI-35); **KI-36** ring3/4 seam still visible at
the new haze (thin pale streaks on far ridges) → hires default OFF.
- Roads: `junction_polygons_clustered` + `Junction.node_ids`, kerb 0.24 m /
  dropped zone 3.4 m / ramp 1.5 m + `kerb_chamfers`; junction/loop/arc counts
  re-pinned (chicago_res 112 junctions in 9 clusters / 204 arcs / 33 loops /
  48 chamfers; 0.0 junction-pair overlap on all four sites — KI-27 resolved).
- Vegetation: soft tree gating (`soft_trees_per_ha_gated` + bundle landuse
  prior) + **veg-grid observer-frame fix** (−view shift; ≈24 m chicago_res):
  trees chicago_res 366 / golden 418 / chicago 51 / ind 105 (0V estimates
  372/410/53/93 before frame fix). `build_tree_v8` crown C near, conifer
  `crown_base_y`. Sward default (`SKY_GROUND_COVER=blades`): radial 16-tri
  8-blade clumps (12/7/1.5 per m² ≤5/5–12/12–22 m, 5,161 candidates ≈ 5,162
  / 82.6k tris helper; placed chicago_res 1,394 clumps / 22,304 tris after
  road 3.2 m + building/slope/camera/trunk clearance, scale 1.2–1.8, tint
  0.40–0.55, `blade_low_wind`). Dry scrub: `ATLAS_SHRUB_DRY` + dry tint,
  `shrub_scatter_for_cell` on OSM scrub cells (Golden 106 eligible), 750 m
  scatter radius: Golden default 900 shrubs (within80 0), reframed cell (12,9)
  (view 625,−125) 308 within 80 m (`phase18/golden_scrub.png` +
  `phase17/golden_scrub.png`). `SKY_SHRUBS=on|off`. Bundled buildings stop at
  the ~350–450 m fixture radius (recorded KI).
- Phase 4 follow-ups: **glass boost 4.5 → 2.8** (block ≥240 DN 5.17 % → 0.052 %,
  hit 66.4 %, tower Sobel 2.07×, refl/albedo 3.75×, max 242, clip 0); golden
  hour shadows: extent 180 → 280 m, softness cap 1.8 → 1.4, low-sun fills
  trimmed + `SUN_LOW_SUN_GAIN_V12 1.4` (shadow band darkening res 21→31 %,
  golden 16→24 %, loop 49→60 %; evening dome unchanged); **night captures** on
  summer JDs (loop 2461216.667, res 2461199.667, golden 2461220.708) with the
  Milky Way band in frame (frame-band probe Δp50 +17.6 / +13.8 / +6.9 DN, p10
  ≥9.0, same-frame star coverage ±0.002 pp; `SKY_MILKY=off` A/B switch);
  `SKY_CONTACT=on` cost re-check only (default OFF).
- QA/tests: new QA verbs (`ground_shrub_*`, `ground_sward_*`, `ground_trees_soft`
  / `_street` / `_kept_veg`, `ground_tree_rej_*`, `ground_junction_clusters`
  / `_members`, `ground_kerb_chamfers`, `ground_far_hires*`);
  `tests/wave12p5a_tests.blood` (6 tests) → **274 tests**; `qa_loc.script`
  59/59, `qa_location.script` 39/39, `qa_light.script` 17/17 re-pinned; 98
  fixture PNGs re-captured and hash/size tables re-pinned; matrix re-run 6/6
  (6 baselines re-written, `report.json` unchanged sha `fa9081d8…`).
- Bench (host **LOADED** load1 3.98–5.03, not a budget run): steady medians
  day 5.3–8.8 / dusk 3.6–8.0 / night 5.0–10.3 ms, first-frame 648–1162 ms
  (golden 1162 loaded; 2-run recheck 1047 pass); far-ring A/B adds +1.6–3.1 ms
  loaded → standard stays default. Details in `tests/fixtures/phase17/NOTES.md`
  + `phase18/NOTES.md` and the skill reference `references/wave12-p5a.md`.

## Wave 12 Phase 4 — light rig v12, Look, 256² env faces, SSR Add, facade v0.7 (2026-12-28)

Pins bumped: **gpu3d v0.15.0** (`fd6e480`), **facade v0.7.0** (`0df7e32`);
terrain v0.5.0 / flora v0.7.0 unchanged. No Plasma edits. Glass wall tiles
re-baked (`data/assets/facade_tiles`, 171 manifest rows): `glass_v0_wall.png`
and `glass_v1_wall.png` changed, `glass_v2_wall.png` / `glass_v3_wall.png` /
`glass_wall.png` (alias = v0) added, `materials.tsv` glass roughness **0.080**;
other 166 tiles byte-identical. `loc_filter_extras` deleted (v0.7.0 anchors
extras to the ring); `loc_roof_audit_one` uses `facade.roof_check.ok`
(`loc_roof_check_ok` = 1.0 at all four sites; `loc_tris` 28,972 → 29,808).

- **Light rig v12** (`ground.blood`, `SKY_LIGHT_RIG=v12|v11` default v12):
  sun colour `#ff9a3c`@0° → `#fff4e0`@≥50° (`w=(alt/50)^1.4`), Kasten–Young
  extinction τ (0.12, 0.18, 0.28)·(1−0.65·cover), `SUN_CLEAR_GAIN_V12` 2.95,
  `HEMI_CLEAR_SCALE_V12` 0.82, `AMBIENT_CLEAR_SCALE_V12` 0.60, gated on
  `day_amt` 0.35–0.50 (dusk/night keep the literal v11 rig); low-sun fill
  `HEMI_BOOST` 0.5 / `AMB_BOOST` 1.0 / floor 0.70·(1, 0.96, 0.90); zenith-weighted
  hemisphere sky and site-albedo ground bounce (lawn / dry golden).
- **Exposure & post**: table 1.00/0.94/0.87/0.79 (<15°/≥15°/≥25°/≥40°) × site
  scale (golden 0.85, chicago_ind 0.92); bloom ×0.85 <15° (threshold −0.04) and
  ×0.95 <30°; `ShadowConfig.softness = 1 + 0.8·clamp((30 − alt)/25)`; contact
  AO stays opt-in OFF (`SKY_CONTACT=on`). `PostSettings.look = Look.wave12()`
  (contrast 1.12, saturation 1.06, split-tone ±2 %, shoulder 0.96 = 245 DN);
  `SKY_GRADE=off` → `look = None` (v0.15 parity). Hooks:
  `SKY_LIGHT_RIG`, `SKY_GRADE`, `SKY_EXPOSURE_TABLE`, `SKY_ENV_PX`,
  `SKY_SSR_MODE`, `SKY_GLASS_MASK` (probe).
- **Dome keying**: `warmKey` warms `DOME_MSL` zenith/horizon toward dawn/dusk
  (full ≤12°, zero ≥35° and ≤0°): top-frame sky R−B −59.5 day → +37.8 golden
  hour (res); day captures unchanged.
- **Env faces**: 256² default (`SKY_ENV_PX=128|256`), one face/frame from
  frame ≥ 2, per-face blur, upload on 6th; static-view/QA captures now complete
  the deferred capture (dirty keys keep rendering while incomplete; fixes the
  0G analytic-only static capture bug); `SKY_ENV_SCENE=off` drives the v0.15
  `EnvCapture` (begin/step/upload). `FACADE_ENV_BOOST_GLASS` 4.5 vs 2.8.
- **SSR**: bilateral full-res upsample on; steps 12 / 30 m / thickness 0.8 /
  strength 0.5; **default `.Add`** chosen by A/B on loop day+dusk (day hit
  54.3 %, tower Sobel 2.68×, refl/albedo 3.01× vs ReplaceEnv 51.7 % / 1.59× /
  1.76×; no px ≥ 250), `SKY_SSR_MODE=add|replace` switch.
- **Night (D21a)**: rig gates off, gains kept (line bump 0.53 = +35.9 %);
  band p50 26.4 over sky 9.2 (Δ17.1 DN), band p10 21.2, star coverage 0.048 %
  (−0.4 % vs baseline), clip 0.
- **Tests/QA**: `tests/wave12p4_tests.blood` (6), `tests/fixtures/phase18/qa_light.script`
  (17/17), all 268 tests pass. Captures in `tests/fixtures/phase18/` and all
  moved earlier fixtures regenerated (75 captures + 6 matrix re-pinned; see
  `tests/fixtures/phase18/NOTES.md`). Bench: LOADED-host run (load1 2.7–3.4),
  steady medians 3.3–7.1 ms wall, first frames 445–734 ms; re-run quiet for
  the budget sign-off.

## Wave 12 Phase 4.5 — terrain follows the observer (owner bug fix) + constellation-line visibility (2026-12-28)

Owner report: "when setting a location the coordinates change, but the terrain
never switches to the new location." Before this phase terrain/DEM/ground/roads/
buildings/veg were built once at boot from `SKY_SITE`; `apply_observer` only
reduced the observer and reloaded OSM/horizon. Now **every observer change**
(APPLY, preset pick, USE MY LOCATION, map-picker APPLY, `qa set_observer`)
re-resolves the site and rebuilds the ground for the new place. No version /
pin / DMG change (v1.2.0 stays; DMG rebuild is Phase 6/7).

### Site resolution (`packages/sky.data/src/site.blood`)

`resolve_site(obs_lat, obs_lon, offline, loc_root, cache_root)`:

1. **`.Bundled { site, dist_m }`** — nearest committed bundle centre read from
   `tests/fixtures/loc/<site>/site.json` (chicago 41.8781,-87.6298;
   chicago_res 41.968,-87.675; chicago_ind 41.83070,-87.71857; golden
   39.7555,-105.2211) within **`SITE_MATCH_M` = 50 km** (flat-earth distance,
   same 111320 m/deg × cos(lat) frame as the bundles/geocode);
2. **`.Live { dem_zoom: 14 }`** — unbundled and online, or the terrarium z14
   tiles covering ±2.5 km are already in the shared store cache
   (`dem_tiles_cached` is read-only — no network probe);
3. **`.Fallback { reason }`** — unbundled, offline and no cached tiles.

Cache-only resolution means `SKY_OFFLINE=1` / `cfg.allow_network == false`
never fetches. Helpers: `site_centers`, `nearest_site`, `site_distance_m`,
`site_coord_label` (`39.7555,-105.2211`), `dem_tiles_cached`.

### Rebuild (`sky.app.rebuild_ground_for_site`)

`apply_observer` calls `rebuild_ground_for_site(app, cfg)` when the observer
moved or the boot site was `synthetic` (same coords + bundled boot = no-op, no
pause). It rewrites CPU scene state and bumps `ground_gpu.site_rev` (+
`osm_rev`/`horizon_rev`); the next ground pump/prepare sees
`site_applied_rev != site_rev` → `sky.gpu.ground_site_reset` releases the old
site's GPU handles (terrain chunks + ORM/detail bindings, stand-ins, facade
groups + OSM styles/spills, road/pavement/ribbon meshes, flora + cover, horizon
mesh, shadow map, env faces/captures) and the existing `ensure_*` paths rebuild
terrain chunks/materials, roads, buildings, trees, cover, blades, plinths,
spills and avoid geometry. Context-static assets (context/target/slot, base
textures, the 2×1024² terrain detail tiles, road texture, per-style facade
texture cache) are kept — `ensure_terrain` now builds the detail/road tiles
once. Local origin is re-centred on the new observer (flat-earth offset from
the bundle centre, `loc_shift_bldgs` + road/veg origin shift); birds-eye
geometry is deterministic for repeated switches.

- **(a) DEM** — bundled: `load_dem_grid_from_dir` on `tests/fixtures/dem/<site>`
  → `terrain.heightfield_from_dem_grid`; live: `load_dem_grid` (terrarium z14
  ±2.5 km, cache-first, 16-tile cap) → same heightfield; offline-unbundled:
  `.None` → procedural `heightfield_new` fallback + status.
- **(b) Terrain** — `ground_site_reset` frees the old chunks/ORM; `ensure_terrain`
  rebuilds chunks, ORM, detail tiles/bindings on the next pump.
- **(c) Horizon** — `load_horizon_data` reloads the real-horizon tiles for the
  new observer/DEM (ON layers only, as before).
- **(d) Roads** — bundled: `tests/fixtures/loc/<site>/roads.json` non-footway
  ways → `OsmRoadPath` → road network; unbundled: OSM layer ON + online →
  existing `load_osm_data` Overpass ways; offline/no layer → none + status.
- **(e) Buildings** — bundled: loc bundle → `loc_bldgs_from` →
  `typology.resolve` → facade polygons (existing `loc_city` path); unbundled +
  OSM layer ON + online → existing Overpass OSM-box/facade path at the new
  centre (same `ensure_osm` / typology style policy as synthetic); otherwise
  none + `buildings: none (no location data)`. No new live-building code path
  was needed — the existing OSM path is reused.
- **(f) Veg** — bundled: `veg_density.json` → `density_grid_from_veg` (origin
  shifted); unbundled: empty grid → the existing uniform seeded scatter
  fallback.
- **(g)** trees/cover/blades/plinths/spills/avoid geometry rebuild through the
  existing ensure paths after the reset; **(h)** sky/astronomy already follow
  the observer (`sky.model.Observer` → scene/astro inputs).

### Status lines (printed on every switch; QA `status_site` / `status_terrain_line` / `status_buildings`)

```
site: golden (bundled)                                buildings: 233 (golden)
site: chicago_res (bundled)                           buildings: 493 (chicago_res)
site: chicago (bundled)                               buildings: 192 (chicago)
site: 43.0700,-89.4000 (DEM live, 16 tiles)           buildings: none (no location data)   [online live smoke]
site: 43.0700,-89.4000 (no bundled site; offline)
terrain: procedural (offline, no DEM)
buildings: none (no location data)
```

HUD status overlay draws `status_site`, optional `status_terrain_line`, then the
existing `status_osm` / `status_horizon` / `status_terrain`, then
`status_buildings`. Existing `loc:` / `procedure terrain` status paths are
unchanged.

### QA verbs (`tests/fixtures/phase17/qa_location.script`)

- `msg set_observer <lat> <lon>` — runs the real `apply_observer` path.
- `ground_site_kind` (synthetic|bundled|live|fallback), `ground_dem_base_m`
  (± tol), `ground_rebuild_ms` (± tol), `ground_rebuild_count`,
  `status_site` / `status_terrain_line` / `status_buildings` text, plus existing
  `ground_buildings` (rendered) and `loc_buildings` (bundle count; chicago
  renders 188 of 192 — 4 zero-tri buildings skipped).
- `SKY_QA_HUD=off` runs script captures with the HUD off; `SKY_QA_EYE_Y=<m>` /
  `SKY_QA_FOV=<deg>` camera overrides for QA script captures; live smoke opts
  in with `SKY_ALLOW_NETWORK=1` + scratch `SKY_STORE_DIR`.

### Captures (HUD off, same elevated camera eye 30 m / yaw 100 / pitch −6, 15:00 CDT)

- `tests/fixtures/phase17/loc_switch_golden.png` 1,414,041 B sha256
  `4540419a6779620aa160e95d48a8cdd38ff2b1984b910419ba778fa7608837a1`
  — golden: bundled buildings, hazy east ridge rising behind them (DEM base
  1729.54 m); vision: hillside visible, status `site: golden (bundled)`.
  (Re-captured in Wave 12 Phase 5c: the `clouds:` status line now sits on a
  dark pill — text rows shifted, scene unchanged.)
- `tests/fixtures/phase17/loc_switch_res.png` 1,409,905 B sha256
  `b13205980d1e6833aa7ab64d256cc52f4b4589af401bec922381063bd293be88`
  — chicago_res: flat to the horizon, houses/trees/blades; vision honest
  verdict: flat city, no hills; status `site: chicago_res (bundled)`.

### Timings (synchronous rebuild, CPU; warm caches; host LOADED load1 2.9–6.8)

| Switch | ms |
| --- | ---: |
| synthetic boot → golden (bundled DEM + 233 bldgs) | 140–141 |
| → chicago_res (182.71 m, 493 bldgs) | 134 |
| → chicago (181.29 m, 192 bldgs) | 126–137 |
| → 43.07,−89.40 offline (procedural fallback) | 0.6 |
| → golden again | 142–144 |
| live DEM cached (16 tiles, base 262.46 m) | 144 |
| first cold golden switch (page cache cold) | ~376 |

`ground_rebuild_ms` is the synchronous CPU pause on APPLY (DEM decode +
heightfield + loc JSON parse); the GPU rebuild follows in the next ground
pump/prepare (first frame after a switch shows the rebuild, not a steady
frame). No first-frame regression for ordinary boots (Day/Dusk/Night bench
below).

### Default preserved / Phase 6 note

Boot with no `SKY_SITE` env is unchanged (synthetic fixture path, byte-identical
day captures, all existing tests/QA green); `SKY_SITE=chicago*|golden` starts as
`bundled` (re-applying the same coords is a no-op), anything else as
`synthetic` (first observer change resolves and rebuilds). **Phase 6 will flip
the boot default to `auto`** (resolve the initial observer at boot) — this
phase deliberately keeps the default for byte-parity.

### Limits (honest)

- Live DEM needs network **or** previously cached terrarium tiles; offline with
  no cache → procedural terrain + status (`terrain: procedural (offline, no
  DEM)`).
- Outside the four bundled sites, roads/buildings depend on the OSM layer being
  ON and Overpass being reachable; offline or layer OFF → none + status.
- Outside bundled sites vegetation uses the uniform seeded fallback (no ESA
  density grid); lit-window/facade style priors use the existing region prior.
- Rebuild is **synchronous** on the observer APPLY (~0.13–0.15 s warm, ~0.38 s
  cold on this host); a debounced/async path is left for a later phase.
- QA `loc_buildings` reports bundle count for bundled sites; the rendered
  counter (`ground_buildings`) is 188 for chicago (4 zero-tri buildings).
- Bundled site centre matching is flat-earth 50 km — a point 10 km from one
  bundle matches whichever bundle is nearest, not the locality name.

### Constellation-line visibility (owner add-on, same commit)

`LINE_HDR_DIM_GAIN` 0.39 → **0.53** (+35.9 % night/dusk linear emissive) in
`packages/sky.gpu/src/sky_gpu.blood`; day path (`line_hdr_dim ≥ 0`) stays
exactly 1.0 so all day captures are byte-identical; thinning, 42-prominent
filter, twilight extinction, the star-field altitude gate and the day gate are
unchanged; legacy `SKY_SKY=legacy` path untouched. Before/after probe
(brightness-only A/B — changed pixels are exactly the constellation-line
pixels): `phase13/city_night.png` 8,020 changed px (0.712 % frame), mean luma
26.02 → 30.55 (**+17.4 %**), max channel 247, line px ≥ 250 = 0;
`phase11/hdr_night.png` 8,722 px, 25.61 → 29.93 (+16.9 %); `hdr_night_osm` 8,343
px, 25.64 → 30.04; dusk `hdr_dusk` 4,904 px, 19.67 → 20.51 (+4.3 %, max 142).
Right-sky line probe (b ≥ 35, b ≥ max(r,g)+10): city_night 1,566 px / 19,037 →
2,176 px / 28,664 (energy +50 %, more faint lines cross the threshold; the
geometry mask is unchanged). 27 night/dusk captures regenerated + hashes/sizes
refreshed in NOTES/tests; 5,000+ lines still subordinate to bright stars.
`tests/phase3a1/3a2/3b/5` line constants/energy bounds updated with new
numbers; matrix re-pinned once (6/6 byte-identical, `report.json` unchanged
`fa9081d8…`).

## Wave 11 Phase 7 — closeout: version 1.2.0, DMG, fixture consistency (2026-12-28)

**Version 1.2.0.** `sky.hud.APP_VERSION = "1.2.0"`
(`packages/sky.hud/src/about.blood`); `scripts/package_dmg.sh` default
`VERSION` = 1.2.0 (comment line 5). The About card now carries **five**
attribution lines — existing `Map data © OpenStreetMap contributors (ODbL)`,
`Elevation: Mapzen terrarium (SRTM et al.)`, `Built with Plasma (gpu3d,
terrain, facade, flora)` plus new **`Building data: Overture Maps contributors
(ODbL)`** and **`Terrain materials: Poly Haven (CC0)`** — verified by capture
(`tests/fixtures/phase16/about_hud.png`, 692,546 B, `32cb67f9…`) and vision
read: `Version 1.2.0` + all five lines legible, card unclipped, no overlap
with icon/close button. `qa_about.script` 5/5 (no line-count assertion).

**DMG 1.2.0:** `scripts/package_dmg.sh 1.2.0` →
`dist/SkiesAbove-1.2.0.dmg` **118,039,017 bytes** (113M), sha256
`e5a3e1fb31022cb4c488b57d3374c619ca8f71ed34675d49e3a04df9b629ee42`
(`dist/` gitignored). Verification: `hdiutil verify` VALID (CRC32 `0A7E0D52`);
mounted `-nobrowse -readonly` (volume `Skies Above 1.2.0`, Applications
symlink + app), `plutil -lint` OK (`com.alejandrodelvillar.skiesabove`,
`CFBundleShortVersionString`/`CFBundleVersion` = 1.2.0), `AppIcon.icns`
sha256 `75a66100…` == `packaging/AppIcon.icns`, `codesign -dv` → adhoc
`Identifier=com.alejandrodelvillar.skiesabove`, binary 5,679,136 B sha256
`842cb48a…` matches the build tree; copied-out bundle headless capture
(`SKY_CAPTURE_JD=2461395.75`) 829,635 B `3798f067…` and About-on capture
(`SKY_HUD=1 SKY_HUD_ABOUT=1 SKY_ABOUT=1`) 856,009 B `3ef9c603…` (vision:
icon, `Version 1.2.0`, five attribution lines); detached clean, 0 leftover
volumes. Full lines in `packaging/NOTES.md` §"Release artifact — 1.2.0".
Known packaging default: bundled app has no DEM tiles/loc bundles → prints
`procedural terrain (no DEM)` and runs the synthetic path.

### Final Plasma pins (Wave 11 closeout)

| Library | Tag | Commit | Notes |
|---|---|---|---|
| gpu3d | **v0.14.0** | `f1d685e` | SSR 12-step, detail B slot 8 + parallax 8 taps, ORM-alpha leaf transmission, `Wind.flutter_amp/freq`, `ShadowConfig.cutout_lod_max`, uniform 168 floats |
| facade | **v0.6.0** | `445c2af` | polygon footprints, 9 archetypes, OBB gable/hip + distance-field hip (fill < 0.90), siding, saw-tooth/mansard, LOD bands, metric UV, day-interior layering, 14 sets × 12 comps + 7 detail tiles (168 + 7 PNGs, 148.75 MiB upload) |
| terrain | **v0.5.0** | `f14611c` | contains v0.4.0 (`b762894`) material v4 + DensityGrid + 1024² detail normal/height; v0.5.0 road-network helpers (junctions, trimmed strips, kerb arcs, markings) — do **not** downgrade to bare v0.4.0 (no `roads_network.blood`) |
| flora | **v0.7.0** | `60bf88b` | lacy near broadleaf/maple crowns, leaf ORM transmission (2 × 1024²), 16-blade clump mesh + grass blades, species mix, flutter wind (26 PNGs, 55.25 MiB) |
| typology | **v0.1.0** | `974d9d3` | rule resolver: archetypes, storeys/height, roof forms (DfHip), style/material, parts, from_data 97–100 % |
| showcase / viewcard | v0.1.0 / v0.1.1 | `70d2814` / `47e127f` | unchanged |
| plasma root | — | `c8126a7` | CATALOG + `_smoke` |

Base runtime texture upload ≈ **248 MiB** (facade 148.75 + flora 55.25 +
terrain 44.0) vs 500 MiB ceiling; `data/assets/terrain_materials/` (21 CC0
Poly Haven 512² tiles + SOURCES) is build-time only.

### Wave 11 delivered (what the wave shipped)

- **Real-data city path (4 sites):** `tools/loc_bake/` bakes Overture Maps
  Buildings (release 2026-12-16.0, **ODbL-1.0**) + OSM Overpass + ESA
  WorldCover 10 m class fractions + Mapzen terrarium DEM into committed
  bundles `tests/fixtures/loc/{chicago,chicago_res,chicago_ind,golden}/`
  (`site.json`, `buildings.json`, `veg_density.json`, `roads.json`,
  `SOURCES.md`, `bake_manifest.json`) — 192 / 493 / 70 / 233 buildings, 400
  veg cells each, 777 / 303 / 51 / 448 roads (schema v2 class/lane_class/
  oneway/width); DEM z14 tiles for the two new Chicago sites. Runtime:
  `sky.data.loc` → **typology v0.1.0** rule resolver → **facade v0.6.0**
  `add_building_polygon` (exact rings, OBB gable/hip, **DF hip** for complex
  footprints, saw-tooth/mansard, residential/industrial families, LOD bands
  130/400 m, metric detail UV) with 0 structural roof fails across all 4
  sites (roof audit `loc_roof_audit_site`).
- **Road network (terrain v0.5.0 + `sky.gpu/roads_net.blood`):** one asphalt
  mesh per site = trimmed carriageway strips + draped junction polygons; kerb/
  sidewalk loops stop at junction mouths with fillet arcs + dropped kerbs;
  lane markings as geometry (clipped 6 m before zebra); way chaining stitches
  OSM splits (chicago_res strip∩junction 0.0 m²); road-corridor avoid quads
  keep trees off carriageways; per-site junction close-up captures.
- **Engine (gpu3d v0.14.0):** SSR scene-post pass (12 steps default; loop
  dusk A/B 0.40–0.70 % px, GPU +0.1–0.2 ms), facade-wall detail parallax
  (0.06 / 8 taps; res 19.91 % px A/B), shadow cutout LOD clamp 1.0 (dapple
  1.16 % px A/B), ORM-alpha foliage transmission, wind normal shear + flutter,
  deferred **6-face scene env capture** (one face/frame from frame ≥ 2,
  buildings/terrain/trees in the faces; captures pump to completion).
- **Structures look:** facade v0.6.0 tiles (7 styles × 2 variants, 168 PNGs
  + 7 × 1024² detail normal+height), day-interior layering, per-building
  variants, loc street exposure clamp (bloom ×0.45 / threshold +0.08, haze
  60–1800 m ×0.90, SSR strength 0.6, emissive ×0.85), OBB-extras filter in
  app (`LOC_EXTRAS_MARGIN_M` 2.6 m workaround for the facade lib bug).
- **Terrain:** terrain v0.4.0 material v4 — 7 CC0 Poly Haven scanned tiles →
  5 rings × (albedo, normal, ORM) + 1024² detail normal+height (17 PNGs,
  44.0 MiB), bake-time splat/triplanar cliffs/cavity, app tone R×0.88/G×1.02/
  B×0.94, per-site params (golden snow 2120 m / rock_slope 0.08; chicago
  rock_slope 0.16), detail-normal world UV 32 m strength 0.25 (`SKY_DETAIL=off`).
- **Vegetation:** density grid from `veg_density.json` (`terrain.DensityGrid`
  → `flora.species_mix_for`/`trees_for_cell`, class-gated, 234 trees at
  chicago_res QA view vs 15 synthetic), **blade grass default in loc runs**
  (16-blade 112-tri clumps, 3 layers, 295 clumps / 33,040 tris at res),
  flora v0.7 lacy near crowns, 2 leaf ORM textures (8,388,608 B) +
  `leaf_transmission`, wind flutter per species.
- **Captures + QA:** 13 phase17 PNGs (loop/res/ind/golden day + dusk + SSR
  off pairs + 4 junction close-ups + trees_blades_closeup + golden_scrub);
  `qa_loc.script` 37/37; tests 254/254 (`tests/wave11p2/p5/p52/p6_tests`
  added); selftest 95/95; 16 QA scripts; matrix 6/6.

### Fixture consistency (Phase 7 step 1)

Re-ran every documented capture command on the Phase 6 renderer (`0b3f734`) in
a fresh rsync copy. **Result: the synthetic fixtures were STALE, not
reproduced** — the Phase 6 renderer differs on the default synthetic path
(terrain material v4 tile/tone turns the ground warm golden-tan, flora v0.7
lacy near crowns change tree silhouettes, the deferred 6-face scene env
capture completes between QA script captures, and phase16's `about_hud` new
version/attribution lines). Only `phase11/hdr_eclipse.png` reproduced
byte-identically (79bd65f6…); all 13 phase17 PNGs also reproduce
byte-identically (they were captured after Phase 6). **58 committed PNGs**
across phase2 (2), phase3 (1), phase4 qa (1), phase5 (1), phase6 (2), phase7
(6), phase8 (5), phase9 (5), phase10 (9), phase11 (6), phase12 (3), phase13
(5), phase14 (2), phase15 (6), phase16 (4) were regenerated with the
documented commands + `qa_about` and every sha256/size table in `NOTES.md`,
the hash assertions and pixel-probe bounds in `tests/*.blood` were refreshed
to the measured current bytes (ground colour probes updated from green-olive
to warm golden-tan; tree green-pixel counts 140,813/137,109; art ground
occlusion tolerance ≤ 8 DN sampled with a 14-px crown-gap horizon sliver
noted; env face-state drift ≤ 4–6 DN between art on/off captures). No stale
fixture remains; `diff -rq` against a fresh-copy re-run is empty. Capture
determinism re-checked (city_day/city_night ×3 cold stores byte-identical).
Details: phase NOTES header line on each affected NOTES + below.

### Known limits (honest — against the high-end CG bar)

**No high-end CG claim.** The Phase 7 vision gate against the owner bar reads
**REVIEW / 2–5 at best** on every real-site capture; structural + data
criteria pass with evidence, realism criteria are REVIEW:

- **Vision verdicts:** orchestrator Phase 6/7 gate reads `res_dev_day` **FAIL/high
  REVIEW** (lacy silhouette weakly suggested, crown opaque sculptural; no
  visible blade grass in lawns; lawns smooth yellow-green; flat lighting,
  coarse roofs), `golden_day` **FAIL** (cool flat haze, no shadow key, smooth
  pastel terrain, sparse distant tree card line), `ind_day` **FAIL** (93
  trees collapse to a distant thin line, huge flat blotchy field, repetitive
  slab facade, flat lighting), `golden_scrub` **FAIL** (no scrub/shrub layer,
  sparse bright green crossed-card tufts, flat terrain), `trees_blades_closeup`
  **REVIEW** (wide framing, blades 4–5 tiny sparse tufts, crown cropped;
  lacy/ORM transmission unproven); child phase17 scores 2/5 on those four.
  Junction close-ups pass structurally (continuous asphalt, arcs, clipped
  markings) with minor notes. No capture PASSes the high-end CG bar.
- **Lighting / exposure:** captures use flat lighting — low sun-angle contrast
  and no GI; day ground reads dry/warm golden-tan (the CC0 `leafy_grass` tile
  is dry leaf litter; the terrain material is ~3–4/5) and `detail_ground`
  normal is not readable at street distance; golden DEM relief looks gentle
  and washed by haze; no snow/rock at the fixture's 1730 m.
- **SSR not visually legible on glass:** loop dusk A/B 0.40–0.70 % px, res
  0.03 % — reflections remain weak/subtle; env faces are 128² low-frequency.
- **Tree crowns card-solid / blades sparse tufts:** lacy near broadleaf/maple
  only (≈9.6k tris, alpha-card noise at edges); blade grass 295 clumps within
  22 m (~2/3 rejected by road/house/tree filters) reads as tufts not a sward;
  trees hard-gated to tree/scrub-dominant cells (residential built-dominant
  blocks get none; scrub layer thin/absent in frames).
- **Terrain flat at distance / golden relief washed:** far ring low-poly, fog
  60–1800 m; junction adjacency limits terrain v0.5.0 **KI-27/28** (adjacent
  junction polygons not merged; narrow-angle fork trims 18–28 m →
  junction∩junction overlap chicago_res 594 m² / chicago 2,640 m² / golden
  2,244 m²; strip∩junction 6.6 / 0.0 / 99.7 / 49.3 m²; ind closed-loop
  service way 59.7 m trim) — measured by QA verbs, a terrain patch is owed.
- **Facade v0.6 lib bugs worked around app-side:** OBB-anchored warehouse
  extras (parapet/dock/canopy/plinth) on irregular footprints (`fill < 0.90`)
  sit 5–20 m outside the walls — app filters extras to ≤ 2.6 m from the ring
  (`loc_filter_extras`); `meshbuf_roof_check.ok` boundary term compares f32
  mesh positions to the f64 ring at 1e-5 m and fails on ~300 m buildings from
  rounding — the audit asserts structural fields instead (0 fails).
- **Synthetic fixtures gating:** v4 materials/lacy crowns/env capture apply
  to the synthetic path too (see Fixture consistency); leaves are now
  regenerated on the current renderer rather than byte-stable from HEAD.
- **Clouds:** analytic cloud layer is opt-in/deprecated (`SKY_CLOUDS=on`,
  default OFF, 2/5) — data-driven clouds deferred to Wave 12.
- **Packaged app:** default `SKY_TERRAIN_DEM=fixture` has no bundled DEM
  tiles (prints `procedural terrain (no DEM)`) and no loc bundles (runs the
  synthetic path); `SKY_QA=selftest` needs repo fixtures.
- Other unchanged limits: golden far-LOD cuboids over the hill line / ghosted
  right storefront (`junction_golden`), blunt kerb loop nose at narrow service
  mouth, saw-tooth roofs edge-on from ground eye, 2 px window glints B=250 at
  dusk/night, no interiors/rooms (0b NO-GO), 2048² leaf atlases not shipped
  (0d NO-GO), z16 terrain inset dead (404; terrain 44.0 MiB).

### Env hooks (Wave 11 additions)

| Env | Effect |
| --- | --- |
| `SKY_SITE=synthetic\|chicago\|chicago_res\|chicago_ind\|golden` | loc site bundle routing (unset/`synthetic` = synthetic path); sets observer/view/DEM dir |
| `SKY_DATA_SRC=fixture\|live\|off` | loc bundle source; `off` = seeded fallback + status line |
| `SKY_LOD_NEAR=<m>` / `SKY_LOD_MID=<m>` | building LOD radii (defaults 130 / 400) |
| `SKY_SSR=on\|off`, `SKY_SSR_STEPS=<n>`, `SKY_SSR_STRENGTH=<f>` | SSR pass escape hatch / steps (default 12) / loc strength (0.6 vs 0.8) |
| `SKY_PARALLAX=on\|off` | facade-wall detail parallax (0.06 UV / 8 taps; default on) |
| `SKY_DAPPLE=on\|off` | shadow cutout LOD clamp 1.0 (off → −1.0) |
| `SKY_VEG=grid\|off` | density-grid tree scatter (default grid in loc runs; off → synthetic scatter) |
| `SKY_GROUND_COVER=blades\|grass\|tufts\|clumps\|off` | **blades default in `SKY_SITE` runs** (16-blade clumps, 295 at res); synthetic default off; `grass` = legacy card clumps opt-in |
| `SKY_DETAIL=on\|off` | terrain 1024² detail-normal tile (world UV 32 m, strength 0.25) |
| `SKY_LEAF_ORM=on\|off` | leaf ORM textures + `leaf_transmission` on near broadleaf/maple |
| `SKY_ENV_SCENE=on\|off` | 6-face env capture with scene geometry (default on; off = dome-only) |
| `SKY_ENV=faces\|analytic\|off` | env reflection mode (captured faces default) |
| `SKY_CLOUDS=on\|off` | analytic cloud layer opt-in (default OFF; deprecated) |
| `SKY_TERRAIN_DEM=fixture\|live\|off` | DEM source (`fixture` default; packaged app has no bundled tiles) |
| `SKY_CONTACT=on\|off` | contact shadows opt-in (default OFF) |
| `SKY_WIND_T=<s>`, `SKY_WIND=off` | frozen wind clock / disable wind options |
| `SKY_BLOOM_SCALE=<f>`, `SKY_BLOOM_THRESH=<f>`, `SKY_EMISSIVE_SCALE=<f>` | loc street exposure clamp (0.45 / 0.08 / 0.85; synthetic 1.0 / 0.0 / 1.0) |
| `SKY_CAPTURE_VIEW_X/Z=<m>`, `SKY_STATUS=off`, `SKY_CAPTURE_EYE_Y=<m>`, `SKY_CAPTURE_FOV=<deg>` | capture-only view/eye/FOV overrides, status-line hide |
| `SKY_OFFLINE=1`, `SKY_STORE_DIR=<dir>` | offline QA + scratch store (all captures) |

### Testing (fresh rsync copy, release, no verdict cache)

- `blood check` ok; **254/254 tests** (`cd tests && BLOOD_NO_VERDICT_CACHE=1
  blood test . --release`; Wave 11 adds `wave11p2/p5/p52/p6` suites; Phase 7
  updated hash/size tables + pixel probes in existing suites); selftest
  **95/95** ×2 (no store) and once with a temp store.
- **16 QA scripts** all green with documented envs: qa_day_night 50, qa_picker
  16, qa_card 18, qa_locate 18, qa_views 60, qa_solar 54, qa_art 34, qa_anim
  30, qa_ground 48, qa_hdr 20, qa_city 48, qa_terrain 32, qa_about 5,
  **qa_loc 37** (`SKY_SITE=chicago_res`, real-data path).
- Matrix **6/6** byte-identical (`report.json` `fa9081d8…`); capture
  reproducibility `diff -rq` empty in the fresh copy.
- Bench (quiet host, `bench_quiet.sh` 3 runs, load1 **1.45–1.64 < 2.0**,
  1280×880 release, 2026-12-28): all gates PASS —

| Site (layers) | tris | day wall/GPU | dusk wall/GPU | night wall/GPU | first frame (day/dusk/night) | host |
| --- | ---: | --- | --- | --- | --- | --- |
| synthetic (osm,horizon) | 519,980 | 5.8/2.6 | 6.2/4.5 | 6.8/5.1 | 560 / 545 / 537 ms | QUIET 1.45 |
| `SKY_SITE=chicago` (osm) | 296,263 | 5.1/2.1 | 5.3/3.7 | 5.2/3.6 | 531 / 510 / 506 ms | QUIET 1.53 |
| `SKY_SITE=chicago_res` (osm) | 852,406 | 5.9/2.6 | 6.1/4.3 | 6.2/4.2 | 683 / 664 / 663 ms | QUIET 1.49 |
| `SKY_SITE=chicago_ind` (osm) | 319,388 | 4.4/1.9 | 5.2/3.6 | 5.1/3.5 | 449 / 433 / 427 ms | QUIET 1.58 |
| `SKY_SITE=golden` (osm) | 634,265 | 5.4/2.5 | 5.6/2.5 | 5.8/3.9 | 678 / 644 / 661 ms | QUIET 1.64 |

Targets: day ≤ 8.0, dusk ≤ 15.0, night ≤ 13.0 wall ms; 16 ms hard gate; first
frame ≤ 0.9 s synthetic / ≤ 1.1 s loc — all PASS on a quiet host. `env_capt 1`
steady, `env_ms` ~9–12 ms dusk/night (6 faces with scene) and ~175 ms day first
bucket, `env_capt=0` frame 1; `ssr_gpu_ms` 0.1–0.2 ms.
- Packaging: version **1.2.0** (`sky.hud.APP_VERSION`, `package_dmg.sh`
  default + Info.plist + About card + DMG filename in sync); DMG sha/bytes in
  `packaging/NOTES.md`.

## Wave 11 Phase 6 — vegetation + terrain material v4 (2026-12-28)

**Pins:** flora **v0.6.0 → v0.7.0** (`60bf88b`); terrain stays **v0.5.0**
(`f14611c`) — it contains the terrain **v0.4.0** (`b762894`) material v4 +
DensityGrid contract, and pinning the bare v0.4.0 tag would drop the v0.5.0
`roads_network.blood` helpers added in Phase 5.2 (v0.4.0 has no
`src/roads_network.blood`); gpu3d v0.14.0, facade v0.6.0, typology v0.1.0
unchanged.
Full record, probe tables, vision verdicts and limits:
`tests/fixtures/phase17/NOTES.md` §"Wave 11 Phase 6".

- **Assets** (build-time tiles + committed decodes, hashes in manifests):
  - `data/assets/flora_tiles/` **26 PNGs / 57,933,824 B (55.25 MiB)** —
    v0.7.0 re-bake adds `atlas_blade_geo.png` (512², ATLAS_BLADE_GEO) and
    `leaf_orm_broadleaf.png` / `leaf_orm_maple.png` (2 × 1024² linear RGBA:
    R inner AO, G rough, B 0, **A transmission mask**, +8 MiB).
  - `data/assets/terrain_tiles/` **17 PNGs / 46,137,344 B (44.0 MiB)** —
    material v4: 5 rings × (albedo, normal, ORM; ORM G is roughness, no
    separate rough PNG — v3 rough was identical to ORM G) + 2 × 1024²
    `detail_ground.png` / `detail_rock.png` (normal RGB + height A); the
    512² luma `detail_overlay.png` is retired. `terrain_tone_albedo` 0.58
    compression removed.
  - `data/assets/terrain_materials/` 21 CC0 Poly Haven 512² tiles + docs
    (21.0 MiB raw, build-time only, never uploaded; `SOURCES.md`).
  - Base runtime upload: terrain 44.0 + flora 55.25 + facade 148.75 =
    **≈ 248 MiB** (ceiling 500 MiB).
- **Terrain material wired:** `MaterialParamsV4` per site (`terrain_material_params_v4`:
  golden rock_slope 0.08 / cliff 0.08 / snow 2120 m ±14 m / dry_bias −0.07;
  chicago snow off / rock_slope 0.16 / dry_bias −0.09), `bake_chunk_material_v4`
  in the app bake (`app_terrain_bake_v4` + `terrain_v4_tone_albedo` R ×0.88 /
  G ×1.02 / B ×0.94 app tone calibration — the CC0 `leafy_grass` tile is dry
  leaf litter and read as pale tan dirt). Detail: `detail_ground.png` 1024²
  linear Aniso8 wrap, `MeshOpts.detail_normal = true` (gpu3d v0.14 slot 9
  bit 32) world-UV 32 m scale strength 0.25 (parallax off for world-UV, KI-25).
  `SKY_DETAIL=off` A/B; `SKY_TERRAIN_TILES=off` falls back to
  `terrain.mat_set_new(11, 128)`.
- **Density grid → trees:** `veg_density.json` → `terrain.DensityGrid`
  (`density_grid_from_veg`, 20×20 × 250 m, origin −2500, ref 100 trees/ha;
  `DensityParams.grid`); `build_flora_layout_density` replaces the synthetic
  scatter (`SKY_VEG=grid|off`, default grid in `SKY_SITE` runs):
  `flora.species_mix_for` + `flora.trees_for_cell`, class gating (tree/scrub
  cells only; built / water / grass 0 trees), 0.72× crown spacing, 3.5 m
  building / 4 m road buffers, cap 420, seats on `height_at`, deterministic.
  chicago_res **234 trees** (near 3 / mid 58 / far 173, lacy 3); bundle views:
  chicago 0, chicago_ind 93, golden 269.
- **Grass blades default (Decision 7):** `SKY_GROUND_COVER=blades` default in
  `SKY_SITE` runs (`off|tufts|clumps|grass` kept); `build_grass_blades`
  (3 merged `ground_cover_batch_blades` layers, ≤600 clumps, 112 tris each,
  44 m span / 22 m radius, class factors grass 1.0 / scrub 0.7 / tree 0.55 /
  built 0.35 / water 0, road 0.9 + 2.0 sidewalk + 0.3 kerb clearance, houses,
  trunks, camera 2.6 m, olive tint 0.40–0.55, scale 0.85–1.30, seat
  GROUND_Y+height−0.02). chicago_res **295 clumps = 33,040 tris**;
  `draw_grass_blades`: `blade_clump_mesh` 16 blades / 112 tris / 144 verts,
  `ATLAS_BLADE_GEO` cutout, `blade_wind()` sway + flutter (0.030/6.2),
  translucency + backlight floor 0.35, shadows. Rocks stay.
- **Foliage v0.7:** lacy near broadleaf/maple crowns (`build_tree_v7`,
  `lacy_crown_applies`, ≈9.6k tris near); `leaf_orm_*.png` uploaded **linear**
  (clamp, mips) on near broadleaf/maple card meshes slot 5 ORM +
  `MeshOpts.leaf_transmission = true` (ORM A transmission mask); backlight
  floors 0.35/0.30 and dapple clamp 1.0 kept; wind
  `flora_wind` + `flora_wind_flutter(species)` (broadleaf 0.030/6.2, maple
  0.032/6.6, conifer 0.012/5.0, pine 0.016/5.4, shrub 0.026/6.8, columnar
  0.022/6.0); detail2 unused on foliage (gpu3d KI-56 ORM A share);
  `SKY_LEAF_ORM=off` probe.
- **Env capture with buildings:** 6 faces at 128², **one face per frame**
  from frame ≥ 2 (analytic EnvSky meanwhile; captures pump to completion in
  7 frames), each face = dome MSL shader + 90° face camera drawing terrain,
  roads, kerb/sidewalk, stand-in + OSM facades, tree bark/cards; upload on
  face 6. `SKY_ENV=faces|analytic|off` kept, `SKY_ENV_SCENE=off` restores
  dome-only. Bench chicago_res: `env_capt 1` per bucket, `env_ms` ≈ 175 /
  12 / 11 ms (day/dusk/night) for all 6 faces, `env_capt=0` on frame 1.
- **QA / tests:** `qa_loc.script` **37/37** (+10: `ground_terrain_v4`,
  `ground_detail_normal`, `ground_density_cells 400`, `ground_veg_grid`,
  `ground_trees 234`, `ground_lacy 3`, `ground_leaf_orm 2`,
  `ground_leaf_orm_bytes 8388608`, `ground_blades 295`,
  `ground_blade_tris 33040`); `tests/wave11p6_tests.blood` (+4 tests: density
  grid → tree scatter/determinism/class gating, blade scatter ≤600/seat/
  determinism/clump mesh, lacy + leaf ORM + flutter + species mix, app
  constants + QA script pins); `qa_ground` 48/48, `qa_hdr` 20/20,
  `qa_city` 48/48, `qa_terrain` 32/32, `qa_about` 5/5 (tris counts updated for
  lacy crowns + terrain 17 PNGs / 46,137,344 B); matrix re-pinned.
- **Captures:** all Phase 17 PNGs re-captured with v0.7/v0.4 + 2 new:
  `trees_blades_closeup.png` (yaw 55°, eye 1.6 m: blade clumps on the cinema
  corner lawn + lacy crown), `golden_scrub.png`; phase13/14/15/16 captures
  re-captured; hashes/sizes in phase17 NOTES + tests.
- **Vision verdicts (honest):** res_dev_day 2/5 (olive flat/blurry lawn, 5–7
  trees visible, sparse left, lacy edges noisy, glass dark), golden_day 2/5
  (uniform grass, trees only in a belt, no snow visible at 1730 m), ind_day
  2/5 (blurry field, distant belt), trees_blades_closeup 2/5 (tufts on the
  corner lawn read as slim upright blades, not confetti, but sparse band;
  lacy crown bushy cutout mass). Iterations: tone calibration + dry_bias,
  blade span/radius/3 layers/built factor/road-sidewalk clearance, closeup
  reframe.
- **Limits:** ground material v4 remains 3–4/5 (dry-leaf CC0 grass tile,
  detail normal not readable at street distance); blades sparse (295 of 600
  cap after filters, tufts not a sward); trees hard-gated to tree/scrub cells
  so residential built-dominant blocks get none (class_fracs soft gate is a
  Phase 7 candidate); lacy crowns read as cutout clusters close up; env
  reflections low-frequency at 128²; golden snow rule never triggers at the
  fixture's ~1730 m.

## Wave 11 Phase 5.2 — app road network on terrain v0.5.0 (2026-12-28)

**Pins:** terrain **v0.4.0 → v0.5.0** (`f14611c`, commit `b01e88c`);
gpu3d v0.14.0, facade v0.6.0, typology v0.1.0, flora v0.6.0 unchanged.
`sky.gpu` v0.12.0. Full record, per-site probe tables, junction capture
verdicts and limits: `tests/fixtures/phase17/NOTES.md` §"Wave 11 Phase 5.2".

The per-way draped road ribbons (overlapping at junctions, lane paint and
kerbs running through cross roads, uniform widths, grazing-angle paint moiré)
are replaced by the terrain v0.5.0 road-network helpers:

- **New `packages/sky.gpu/src/roads_net.blood`:** `road_ways_from_paths`
  (OSM `highway` → `LANE_CLASS_*`, footways/paths skipped, `width_m` hint
  clamped to the class range, `oneway` carried), `chain_road_ways` (OSM way
  splits that meet end-to-end are stitched — two ends within 0.5 m, no third
  end at the joint, same class/width/oneway; chicago_res 148 → 121 nodes,
  73 → 0 m² strip∩junction overlap), `build_road_net` → `junction_polygons`
  → `trimmed_road_strips` + `drape_polygon_mesh` per ring = **one asphalt
  mesh** (lift `ROAD_LIFT_M` 0.08, UV 8 m) → one `trimmed_kerb_sidewalk` call
  (kerb 0.18×0.12 m, sidewalk 2.0 m + 2 cm crown, fillet arcs at corners,
  dropped-kerb zones 0.02 m over ±2.2 m at the zebra approaches, closed loops
  stop at junction mouths) → one `road_markings_trimmed` call (centre dashes
  3 m / 6 m gap / 0.12 m wide, edge lines 0.12 m inset, stop bars 0.4 m at
  1.0 m on every approach, zebra bars 0.5 m / 0.6 m gaps max 4 bars at 2.0 m
  on the 2 widest approaches of the junction nearest the observer, `clip_m`
  6.0 m so dashes never land on the zebra band) → `RoadNetStats` +
  `road_surface_overlap_area` (strip∩junction and junction∩junction via
  `terrain.tri_overlap_area_xz`). `road_avoid_geometry` returns
  `Surface.Road` corridor quads that `loc_avoid_geometry(bldgs, roads)` adds
  so the flora scatter keeps trees off the carriageway (golden/ind junction
  close-ups).
- **Textures/materials:** `build_road_texture` is carriageway-only and
  tileable (periodic `road_pnoise`, 512², bytes 29..59, mean 36.8, wrap step
  1.40/255 — no painted kerb band, no lines); `build_paint_texture` 64²
  (bytes 190..207, mean 198.75) for the marking mesh drawn by
  `draw_road_markings` (tint 0.45 → linear albedo ≈ 0.26 ≤
  `ROAD_PAINT_LINEAR_MAX` 0.29 ≤ terrain `ROAD_PAINT_ALBEDO_MAX` 0.34; lift
  `ROAD_PAINT_LIFT_M` 0.02; roughness 0.82; same day/night scalar, three-light
  rig, floor, fog, shadows, AO as asphalt; 8× aniso + mips). Grazing A/B:
  geometry dashes + tileable texture no longer beat into moiré stripes (they
  compress to isolated 1–2 px marks at the horizon).
- **Loc path (`sky.data.loc` / `state.blood`):** `LocRoad.lane_class`,
  `LocRoad.oneway`; width/oneway hints passed through; `build_loc_ground`
  returns the network meshes (`OsmGround.roads` / `road_kerb` /
  `road_sidewalk` / `road_markings` + tri counts + `road_stats`).
- **`roads.json` schema v2** (`tools/loc_bake/extract_roads.py`, re-baked all
  4 sites deterministically, `--from-raw` re-bake flag): per way `id, class
  (raw OSM highway tag), lane_class (terrain code 0..7), oneway, name, width_m,
  width_source ("tag" | "class"), points_xz`; top-level `lane_class` map,
  `width_hint_m` (== `road_width_for_class`), `counts{roads, by_class, points,
  oneway, width_tag}`. Width tags parsed from OSM `width` (feet-inches/metres/
  ft) else class default; `oneway` yes/true/1/-1. Junction matching needs no
  node ids (Overpass `out geom` has none; shared OSM nodes are
  coordinate-identical and terrain clusters vertices within 0.5 m).
- **QA verbs (11+):** `ground_junction_count`, `ground_road_overlap_area`
  (tol 1e-6), `ground_road_junction_overlap_area` (tol arg),
  `ground_road_overlap_pairs`, `ground_road_junction_overlap_pairs`,
  `ground_road_nodes`, `ground_road_half_ways`, `ground_road_junctions`,
  `ground_road_strip_tris`, `ground_road_junction_tris`,
  `ground_road_marking_tris`, `ground_kerb_arc_count`, `ground_kerb_loops`,
  `ground_zebra_count`, `ground_zebra_approaches`, `ground_dropped_kerbs`,
  `ground_road_stop_bars`, `ground_road_center_dashes`,
  `ground_road_edge_lines`, `ground_road_junction_area`. Existing
  `ground_road_tris` / `ground_kerb_tris` / `ground_sidewalk_tris` now count
  the network meshes (chicago_res 38,548 / 123,114 / 82,076 + 18,746 paint).
  `qa_loc.script` 27/27.
- **Measured (probe, procedural hf):** chicago_res — 121 nodes, 78 junctions
  ≥3, 155 half-ways, 121 junction polygons, 228 corner arcs, 26 closed kerb
  loops, 8 zebra bars on 2 approaches, 4 dropped kerbs; strip∩junction
  **0.0 m²**; junction∩junction 594.36 m² (9 pairs, terrain KI-27);
  chicago / chicago_ind / golden each list their own residual overlap
  (terrain KI-27 adjacent junctions not merged; KI-28 narrow-angle fork trims
  18–28 m; a closed-loop service way on chicago_ind → 59.7 m trim) — recorded
  in phase17 NOTES, not hidden.
- **Captures:** 4 new junction close-ups (`phase17/junction_loop|res|ind|
  golden.png`, eye 3.0 m, pitch −10, FOV 60); 33 Phase 3–17 captures that
  draw roads regenerated (commands verified byte-exactly against a `07b96f7`
  × terrain v0.4.0 worktree); hashes/sizes in NOTES + tests. Synthetic
  beauty captures without OSM (phase2, phase6–9, phase12, matrix baselines)
  untouched.
- **Tests/bench:** `tests/wave11p52_tests.blood` (+5 → 250/250);
  `qa_ground` 48/48, `qa_city` 48/48, `qa_terrain` 32/32, `qa_hdr` 20/20,
  `qa_about` 5/5, `qa_loc` 27/27. Bench (HDR, 1280×880, release, loaded host
  load1 2.3–2.9 annotated): chicago 383,956 tris (day 5.6/2.3 ms),
  chicago_res 515,573 (5.3/2.3), chicago_ind 346,759 (5.9/2.4), golden
  500,532 (5.1/2.2), synthetic 329,723 (4.8/2.1); first frames 393–654 ms.
- **Limits:** no turn lanes / islands / bridges / parking bays (terrain
  v0.5.0 contract), no footway bands, dropped kerbs only the library's 0.10 m
  flattening (no tactile paving); residuals above need a terrain patch
  (junction union, trim clamp by half-way length, loop-way junctions); locale
  trees stay clear of carriageways via road avoid quads (crowns may still
  overhang sidewalks).

## Wave 11 Phase 5 — real-data city path, facade v0.6 tiles, SSR, deferred env capture (2026-12-27)

**Pins:** gpu3d **v0.14.0** (`f1d685e`), facade **v0.6.0** (`445c2af`), terrain
**v0.4.0** (`b762894`), new **typology v0.1.0** (`974d9d3`, `plasma/typology`
submodule, `Dep { name: "typology" }` in `sky.gpu`); flora v0.6.0 unchanged
(v0.7.0 stays for Phase 6), showcase v0.1.0, viewcard v0.1.1. Full record +
probes: `tests/fixtures/phase17/NOTES.md`.

- **Real-data city path (`SKY_SITE=chicago|chicago_res|chicago_ind|golden`):**
  `sky.data.loc` bundles (`tests/fixtures/loc/<site>/` — site.json,
  buildings.json, veg_density.json, new **roads.json**; Overture Buildings
  2026-12-16.0 ODbL-1.0 + OpenStreetMap Overpass ODbL-1.0) →
  `sky.gpu.loc_city.blood` (`LocBldg`, `loc_bldgs_from`, `loc_resolve_all`,
  `build_loc_ground`, `loc_avoid_geometry`, QA histogram text) →
  `typology.resolve(TypologyInput) -> TypologySpec` → `facade.BuildingSpec` →
  `facade.add_building_polygon` on the exact footprint rings (metric UV,
  siding style, OBB gable/hip, DF hip, saw-tooth, mansard, house vs apartment
  facades, LOD bands near ≤ 130 m / mid ≤ 400 m / far, `SKY_LOD_NEAR` /
  `SKY_LOD_MID` override).
  Default `SKY_SITE` unset/`synthetic` keeps the existing phase13 path
  byte-identical; `SKY_DATA_SRC=off` falls back to the seeded scatter with
  the `no location data (seeded fallback)` status line. Status line:
  `loc: 493 buildings, 400 cells (chicago_res, fixture) · from_data 99.5% ·
  archetypes house 290, semi 3, apt 119, midrise 49, tower 1, shed 8, civic 10,
  outbldg 13, parking 0, unknown 0 · roofs flat 176, gable 153, hip 109,
  saw 0, mansard 7, df_hip 48` (`from_data` fraction + full histograms).
  Bundle viewpoints (`site.json` `view`): nearest drivable-road sample ≥ 6 m
  clear of every footprint ≤ 120 m from the centre (two of the four centres
  fall inside a building); the app subtracts the view offset so the observer
  stands on the road looking along it. chicago_res: 493 buildings, 17,522
  loc tris, LOD 12/323/158, roads 85,360 + kerb 120,126 + sidewalk 80,144;
  chicago_ind 70 buildings; chicago (Loop) 192; golden 233.
- **Roads (`tools/loc_bake/extract_roads.py`):** Overpass
  `way["highway"~(residential|tertiary|secondary|primary|service|unclassified|
  footway|living_street)](around:350)` `out tags geom`, projected to local
  metres per site (`sites.project`, same osmgeo frame), class + name + width
  hint → `roads.json` per site (counts chicago 777, chicago_res 303,
  chicago_ind 51, golden 448; ways sorted by OSM id for determinism).
  `build_bundles.py` re-bakes the bundles (buildings.json / veg_density.json
  unchanged byte-for-byte; site.json gains `view` + `roads` counts; manifest
  and SOURCES.md record roads.json sha256/bytes). The app drapes the drivable
  classes (`footway` kept in data, not drawn) with `terrain.drape_road`
  ribbons + lane marks + kerb/sidewalk ribbons. Known limit: `pick_view` /
  roads extract need the Overpass/GitHub network (already baked into the
  repo); the 4 bundles re-bake offline from `tools/loc_bake/raw/`.
- **Facade assets v0.6 (`tools/facade_bake`):** 7 styles × 2 variants = 14 sets
  × 12 components → **168 PNGs** + **7 detail tiles** (1024² RGBA normal RGB +
  height alpha) in `data/assets/facade_tiles`; upload set **155,975,680 B =
  148.75 MiB** (14 × 8.625 + 7 × 4.0 MiB; PNG payload 40,066,119 B). The
  existing 132 non-detail PNGs are byte-identical to v0.5.0. App upload:
  detail tile linear RGBA (slot 9 + height alpha), per-style
  `facade.detail_scale_for` / `detail_strength_for` on mesh UV
  (`detail_world_uv = false`), `detail_parallax = 0.06` 8 steps.
- **SSR (`MeshOpts.ssr`, gpu3d v0.14 `SsrPass`):** glass upper walls + every
  storefront strip, `Ssr{steps 12, max_distance_m 30, thickness_m 0.5,
  strength 0.8}`, `PostChain.process_ssr` on the depth-readable Rgba16f HDR
  target; `SKY_SSR=off` A/B, `SKY_SSR_STEPS=24|48` probe. Loop A/B 650,595 px
  changed (57.76 %), max 172, mean 12.62; res street frame byte-identical
  (no receiver in view); local glass block variance 1.10–1.12× (the spike's
  50.9× single-pane figure not reproduced at frame level); SSR GPU 0.1–0.2 ms
  steady / 0.5 ms first, day wall 5.6 vs 5.0 ms off. Glass not blown (day
  clip 0; `env_reflect` unchanged 2.8× / glass boost 4.0).
- **Parallax (`SKY_PARALLAX=off` A/B):** **224,218 px changed (19.91 %), max
  134, mean 5.50** on the chicago_res street frame at `detail_parallax = 0.06`
  8 taps. Root cause of the facade harness's pixel-identical result: it used
  `detail_world_uv = true`, which disables the parallax branch
  (`xflags & 4`); the app sets `detail_world_uv = false` (mesh-UV walls,
  required by the metric UV detail constants), after which parallax works.
- **Shadows (`SKY_DAPPLE=off`):** `ShadowConfig.cutout_lod_max = 1.0` default
  (v0.13.1 sampler = −1.0 via `SKY_DAPPLE=off`); trees framing A/B 13,059 px
  changed (1.16 %), max 89, mean 7.14. `Ao.full_res` stays opt-in
  `SKY_CONTACT=on`.
- **Env capture off the first frame:** `ENV_CAPTURE_MIN_FRAME = 2` —
  `frames_pumped` < 2 binds the analytic `EnvSky`; the 6-face capture runs on
  the first pump at frame ≥ 2 (bench: first frame `env_capt=0`, steady
  `env_capt=1`; `env_ms = 57.2–58.3 ms` once per 5° bucket, never on frame 1).
  **Not done (documented limit):** the 6-face capture still renders the
  analytic dome only — scene geometry in the reflection capture (6 × LOD'd
  scene at 128² per bucket) is deferred to Phase 6.
- **QA/tests/fixtures:** `tests/fixtures/phase17/` (`loop_day.png`,
  `res_dev_day.png`, `ind_day.png`, `golden_day.png`, `loop_dusk.png`,
  `loop_ssr_off.png`, `res_dev_ssr_off.png`, `qa_loc.script` 15/15,
  `NOTES.md`); `tests/wave11p5_tests.blood` (6 tests: routing/bundles/roads,
  typology→polygon counts/LOD/tris/determinism, three-site builds, engine
  defaults, deferred env capture, phase17 captures/SSR A/B/qa_loc);
  `sky.gpu` QA verbs `loc_loaded`, `loc_buildings`, `loc_from_data`,
  `loc_archetypes`, `loc_roofs`, `loc_lod_counts`, `loc_tris`, `loc_summary`,
  `ssr_ran`, `env_captures`, `env_ms`. Existing captures regenerated (61 PNGs
  phase2–phase16 + matrix re-pinned 6/6: day frames moved 0.21 % of pixels,
  dusk/night < 0.01 %; hashes/sizes updated in NOTES + tests).
- **Bench (1280×880 release, 3 runs, `bench_quiet.sh`; host annotated LOADED
  — load1 2.73–3.00 due to a running packaged `SkiesAbove-bin`, gate < 2.0):**
  synthetic day 4.8/2.1 ms, dusk 5.5/3.9, night 6.4/4.6 (wall/GPU), first frame
  399/410 ms; `SKY_SITE=chicago` 5.5/2.3, 3.8/2.1, 7.1/4.6, first 566/571 ms,
  384,502 tris; `SKY_SITE=chicago_res` 4.9/2.1, 3.6/1.9, 6.5/4.5, first
  602/609 ms, 471,622 tris. All within targets (day ≤ 8.0, dusk ≤ 15,
  night ≤ 13, first frame ≤ 0.9/1.1 s). Table in `tests/fixtures/phase17/NOTES.md`.
- **Known limits:** scene geometry is not in the env face capture yet; trees
  at real sites are still the synthetic scatter (15 trees at chicago_res,
  Phase 6 density grid); `chicago` (Loop) has a few small house archetypes
  among towers; parallax at frame level is subtle (5.5 DN mean over changed
  pixels); SSR step probe 24/48 differs 17–23 % px (12 steps is default).

## Wave 10 Phase 7 — closeout: About card, version 1.1.0, DMG (2026-12-27)

**Version 1.1.0.** `sky.hud.APP_VERSION = "1.1.0"` (`packages/sky.hud/src/about.blood`)
is the single app version constant; `scripts/package_dmg.sh` default VERSION is
1.1.0 (comment line 5) and the generated Info.plist writes
`CFBundleShortVersionString` / `CFBundleVersion` = VERSION.

- **HUD About card** (`sky.hud.about` / `about_draw.blood`, `sky.app.open_about` /
  `close_about` / `toggle_about` / `flush_about_uploads`): the right-column
  toggles gain an `ABOUT` pill (shown in interactive runs and with
  `SKY_HUD_ABOUT=1`; default hidden in captures so earlier HUD baselines stay
  byte-identical) that opens a centred modal overlay in the existing HUD/card
  language: 256² app icon (`data/assets/about_icon.png`, downscaled from
  `packaging/AppIcon-1024.png`; 58,627 B, `4bfc1d2b…`), "Skies Above",
  `Version 1.1.0`, tagline, and the three data attribution lines — `Map data
  © OpenStreetMap contributors (ODbL)`, `Elevation: Mapzen terrarium (SRTM
  et al.)`, `Built with Plasma (gpu3d, terrain, facade, flora)`. Esc, ✕ and the
  scrim close it (`Msg.CloseAbout`); one modal at a time (opening About closes
  picker/card/views and vice versa). Env: `SKY_ABOUT=1` opens it before
  capture, `SKY_HUD_ABOUT=1` shows the pill in captures. Evidence:
  `tests/fixtures/phase16/about_hud.png` (890,901 B, `43495476…`, 1280×880),
  `qa_about.script` **5/5**, selftest `about card toggles` (95/95), tests
  `wave10p7_tests.blood` 2. Vision: icon + version + all three attributions
  legible, no clipping; ABOUT pill highlighted.
- **DMG 1.1.0:** `scripts/package_dmg.sh 1.1.0` → `dist/SkiesAbove-1.1.0.dmg`
  (gitignored, untracked) — **85,864,644 B**, sha256
  `70fbfd207c6da776f4d050a42fee0dbed075b1d71748c2aacdf1e25bce1ce162`.
  Verified from the mounted image (`hdiutil attach -nobrowse -readonly`):
  Info.plist OK (`com.alejandrodelvillar.skiesabove`, version 1.1.0 both keys),
  `AppIcon.icns` byte-identical to `packaging/AppIcon.icns` (`75a66100…`),
  `codesign -dv` → `Signature=adhoc` / `Identifier=com.alejandrodelvillar.skiesabove`,
  copied-out binary 5,118,416 B same sha256, headless night capture from the
  copied-out app 1280×880 (`36060d06…`), About-on capture from the bundle
  renders the icon (`b2530c3c…`), detach clean. Full verification lines:
  `packaging/NOTES.md` §"Release artifact — 1.1.0".
- **Docs:** `NOTICE.md` gains the Location data section (OSM ODbL 1.0, Mapzen
  terrarium tiles, no ESA WorldCover data, **no GlobalBuildingAtlas data
  shipped** — GBA.Height/GBA.LoD1 are CC BY-NC research-only, Plasma libraries
  MIT/own, app icon provenance); `data/assets/NOTES.md` records the About
  icon; `packaging/NOTES.md` the 1.1.0 artifact; `tests/fixtures/phase16/NOTES.md`
  rewritten for the 6.1 scope (no streetscape references beyond the
  out-of-scope/library-only note); `BENCH-VIEWS.md` adds the Phase 7 bench.

### Wave 10 delivered (summary; full records in the phase NOTES + plan)

Pins: gpu3d **v0.13.1** (`93c7f1c`), facade **v0.5.0** (`e11121f`), terrain
**v0.3.0** (`28cf827`), flora **v0.6.0** (`4062d00`), showcase v0.1.0,
viewcard v0.1.1. Features: ORM maps (R AO / G roughness / B metal / A spare) on
facade/terrain/roads/trees; env reflection 2D face sets captured per 5° sun
bucket (`SKY_ENV=faces|analytic|off`); 512² brick detail-normal tile at slot 9
(`MeshOpts.detail_normal`, `detail_scale` 5.0); real Chicago/Golden z14 DEM
terrain (`sky.data.load_dem_grid*` → `terrain.heightfield_from_dem_grid`,
`SKY_TERRAIN_DEM=fixture|live|off`, visible `procedural terrain (no DEM)`
fallback) + horizon reconciliation (phase3 z10 fixture from the real DEM, max
0.1° at 45°); wind (`MeshOpts.wind` + `GpuContext.set_time`, `SKY_WIND_T`,
`SKY_WIND=off`) and `backlight_floor` 0.35/0.30; trees v6 (branch scaffolds,
raised crown base, 103 trees/300,888 tris phase13); kerb + sidewalk ribbons
(7,860/5,240 tris phase13; painted kerb band removed); Golden CO real-DEM site
fixture (`SKY_SITE=golden`, 8 buildings/2 roads, heightfield error < 0.01 m,
setback 0 violations); shopfront side-face fix (`fold_side_storefronts`);
HDR Sun/Moon radius fix; `Pcf.Wide` + ±180 m shadow corridor; opt-in contact
shadows (`SKY_CONTACT=on`, cut by default); dusk trim (sky/Milky build caches,
halo gate); glass `FACADE_ENV_BOOST_GLASS = 4.0`; clouds analytic opt-in
(`Layers.clouds` default OFF, `SKY_CLOUDS=on` showcase); grass clumps opt-in
(`SKY_GROUND_COVER=grass`, default OFF); **streetscape out of scope** (library
stays in Plasma CATALOG only). Interior mapping 0b NO-GO (per-pane mask +
deeper room-gradient lights fallback).

### Known limits (Wave 10 — honest list)

- **Clouds** are a stylised analytic layer (vision 2/5) — opt-in only,
  `SKY_CLOUDS=on` showcase; not realism-grade; data-driven clouds deferred.
- **Grass clumps** opt-in (`SKY_GROUND_COVER=grass`) read as low-poly clumped
  cards; no LOD beyond near/mid/far trees.
- **Structures**: glass reflections are sky/ground/horizon env only (no local
  building reflections — SSR needs a gpu3d post pass, Wave 11); storefront
  panes are a per-pane gain mask (no interior rooms, 0b NO-GO); brick detail
  is a 512² 2.4 m detail-normal tile (KI-27); corbels/plaque and shadow
  softness remain below the high-end CG bar.
- **Terrain**: DEM accuracy fine but material reads flat in grazing light,
  speckle in near detail; far ridge faint through haze in `terrain_dem_hills`.
- **Vegetation**: tree crowns still card-solid/loaf-like in closeup.
- **Fixtures**: legacy phase3/phase13 synthetic buildings violate the ≥ 3.4 m
  setback behind sidewalk ribbons (1 / 10 buildings; Golden compliant).
- **Pixels**: 2 pre-existing blue-white window glint pixels at B = 250 in
  dusk/night (0 ≥ 251).
- **Packaged app**: committed DEM fixtures are not bundled → default
  `SKY_TERRAIN_DEM=fixture` falls back to `procedural terrain (no DEM)` with
  the visible status line (use `live` or add tiles); `SKY_QA=selftest` needs
  repo fixtures.
- **Perf**: bench numbers were measured at host load avg 4.3–4.8 (Wave 11
  spikes); all targets pass on this run (day wall 5.2–7.2 ≤ 8.0, dusk 5.8–6.2
  ≤ 15.0, night 6.7–7.0 ≤ 13.0, first frame 556–675 ms ≤ 0.9 s) but a true
  quiet-host re-measure is still owed. Phase 6.1's 13.5–17.0 ms day wall was a
  load-32.9 outlier.
- **Realism bar (rev 6):** Wave 10 is the enabling engine/material step;
  terrain/vegetation/structures still read REVIEW against the high-end CG bar —
  residuals carried to Wave 11 (D4–D10).

### Testing (Wave 10 closeout, fresh rsync copy, release)

- `blood check` → ok; `cd tests && BLOOD_NO_VERDICT_CACHE=1 blood test . --release`
  → **233/233** (231 + 2 `wave10p7_tests`); selftest **95/95** ×2.
- QA scripts (14, documented envs in each fixture NOTES):
  `qa_day_night` 50/50, `qa_picker` 16/16, `qa_card` 18/18, `qa_locate` 18/18,
  `qa_views` 60/60, `qa_solar` 54/54, `qa_art` 34/34, `qa_anim` 30/30,
  `qa_ground` 48/48, `qa_hdr` **20/20** (default layers — the script pins the
  default-layer `ground_tris 329,723`; forcing `SKY_LAYERS=osm,horizon` yields
  19/20, not a defect), `qa_city` 48/48, `qa_terrain` 32/32, `qa_about` 5/5;
  `qa_streetscape` removed (streetscape out of scope). Golden matrix **6/6**
  (`report.json` `fa9081d8…` unchanged).
- Captures: `diff -rq tests/fixtures` after re-running the QA/capture commands
  is empty (byte-reproducible); phase16 `about_hud.png` added.
- Bench (host load avg 4.3–4.8 — quiet-host caveat): day steady 5.2–7.2 ms
  wall / 2.6–3.9 GPU; dusk 5.8–6.2 / 4.5–4.7; night 6.7–7.0 / 5.1–5.7; first
  frame 556–675 ms; tris 501,780 (`BENCH-VIEWS.md` §Phase 7).
- Env hooks added in Wave 10: `SKY_CLOUDS=on`, `SKY_GROUND_COVER=grass|tufts|off`,
  `SKY_TERRAIN_DEM=fixture|live|off`, `SKY_SITE=chicago|golden`, `SKY_WIND_T`,
  `SKY_WIND=off`, `SKY_CONTACT=on`, `SKY_ENV=faces|analytic|off`, `SKY_A2C=on`,
  `SKY_HUD_ABOUT=1`, `SKY_ABOUT=1` (see the env hook table below).

## Wave 10 Phase 6.1 — fix round (2026-12-27; scope change: streetscape OUT)

**Scope change (user, authoritative):** streetscapes / street furniture are
out of scope and were **removed from the app** this round (the library stays
in the Plasma CATALOG for a future city-simulation project). Pins unchanged
(gpu3d v0.13.1, facade v0.5.0, terrain v0.3.0, flora v0.6.0); full record
`tests/fixtures/phase16/NOTES.md` §"Wave 10 Phase 6.1".

- **Streetscape removed:** `plasma/streetscape` submodule deinitialised and
  deleted, `.gitmodules` entry dropped, `Dep { name: "streetscape" }` removed
  from `sky.gpu` (v0.11.0), `street.blood` deleted, all street draw/instancing/
  glow/spill/car/crossing code + `SKY_STREETSCAPE` switch + QA `GroundStreet*`
  verbs removed, `data/assets/streetscape_tiles/` deleted, fixtures
  `streetscape_day.png` / `streetscape_dusk.png` / `city_walk.png` /
  `qa_streetscape.script` deleted, streetscape assertions removed from
  `tests/phase10p6_tests.blood`. Kerb + sidewalk ribbons stay (roads) in
  `packages/sky.gpu/src/ribbon.blood` (same geometry; phase13 7,860 / 5,240
  tris).
- **Grass clumps default OFF** (`cover_grass_on: false`; `SKY_GROUND_COVER=
  grass` opt-in only; `tufts` legacy off; rocks/shrubs/pavers stay): the
  Phase 6 default-ON clumps read as bright lime rectangular cards in
  `trees_closeup`, `city_day` and the streetscape captures. Look fix kept
  behind the flag: scale 0.70–1.15 (was 0.85–1.50), seat 0.04 m (was 0.02),
  tint 0.34–0.44 olive (was 0.40–0.55). Default counts: clumps **0**, clump
  tris 0, cover tris = rocks only (phase13 1,320, phase3 1,210), flora PNGs
  19, `ground_tree_bytes` 41,156,608.
- **Clouds default OFF** (`Layers.clouds: false`; `SKY_CLOUDS=on` + drawer
  CLOUDS toggle kept): two tuning passes still read as smeared 2D FBM with
  weak sun shading → day default captures are clear sky again; `sky_clouds.png`
  (captured with `SKY_CLOUDS=on`) stays as the documented clouds-on showcase.
  **KI recorded:** the analytic cloud layer is an opt-in stylised layer, not
  realism-grade. Night/dusk unchanged by clouds.
- **Shopfront side-face fix** (city_signs / city_closeup / city_dusk): the
  facade library draws the storefront band on all four wall faces, so side
  walls repeated BAKERY/GARAGE/FLORIST and read as a ghosted/duplicated
  shopfront. `ground.blood` now keeps the storefront band on the +Z front
  face only and folds the side/back ground-floor quads into the upper wall
  mesh with v remapped to the first floor row of the wall tile → side walls
  read as solid brick/wall with a ground-floor window row; wall tris
  unchanged (400 phase13). Vision re-read: solid side wall, signs only on
  the front.
- **HDR Sun/Moon radius fix (defect found while validating the clear day
  sky):** the Phase 5 scene cache builds bodies with `hdr_full_sky_view()`
  (fov 179°, height 1000 → focal ≈ 4.4 px), so `sun.radius_px` /
  `moon.radius_px` were ~0.02 px and the HDR sun additive cloud drew
  sub-pixel points — **the Sun was invisible in clear daylight** (old
  `hdr_sun_glare` "glare" and eclipse "crescent" probes were white cloud
  pixels; clouds ON masked it). `sky_hdr.blood` re-derives both radii from
  the real view's focal length. `hdr_sun_glare.png` now shows the saturated
  Sun disc + soft glow at centre (626 px luma > 235, centre 254/254/254);
  `hdr_eclipse.png` shows the dark Moon disc (60,61,60) with the bright
  crescent upper-left (252,252,252 at 636,431).
- **terrain_dem_hills reframe:** yaw **15°**, pitch **−8°**, FOV **74°**, eye
  **30 m** (was yaw 100° / pitch −4° / FOV 80° / eye 80 m): all 8 buildings
  with `pad_fit` plinths visible, road shoulders readable, Golden DEM ridge
  across the horizon, road recedes to a small distant stub (no dominating
  squared-off stub). DEM height check unchanged (< 0.01 m).
- **QA / tests:** `qa_city` **48/48** (539,490 day / 421,980 OSM-off),
  `qa_ground` **48/48** (501,780 / 434,899), `qa_terrain` **32/32**
  (501,780), `qa_hdr` **20/20** (`ground_tris 329723`), plus unchanged 50/50,
  16/16, 18/18 ×2, 60/60, 54/54, 34/34, 30/30; tests **231/231** (`--release`,
  `BLOOD_NO_VERDICT_CACHE=1`); selftest 94/94 ×2; matrix **6/6** byte-identical
  (`report.json` `fa9081d8…` unchanged; baselines re-pinned for clouds/clumps
  off).
- **Bench (loaded host, load avg 32.9 — not comparable to Phase 6's quiet
  run):** steady day wall 13.5–17.0 ms (GPU 4.9–5.1), dusk 11.2–14.2 (GPU
  8.4–11.3), night 9.4–13.1 (GPU 7.5–8.3), first frame 1,238–2,082 ms (ground
  build CPU-starved); tris 501,780. The day ≤ 8.0 ms target could not be
  confirmed under this load — GPU day is unchanged from Phase 6 (4.8–6.0).
- **Changed hashes (prefix; full tables in each NOTES.md):**
  `phase13/city_day a0d7e9da`, `city_dusk 24052f97`, `city_night 0509682a`,
  `city_closeup 105e6c75`, `city_signs 9fdd6535`; `phase14/trees_day
  d266db33`, `trees_dusk 3e152cb5`; `phase15/terrain_day c7130fdb`,
  `terrain_dusk 932e69c7`, `terrain_horizon 1636e462`, `terrain_map c2b2ef9e`;
  `phase11/hdr_day 0a52d116`, `hdr_dusk c52fa38f`, `hdr_night f1454fe7`,
  `hdr_day_osm f72faada`, `hdr_night_osm 5f061c50`, `hdr_sun_glare 1cbf9619`,
  `hdr_eclipse af53d335`; `phase10/enhanced_day 0a52d116`, `enhanced_night
  f1454fe7`, `enhanced_day_osm f72faada`, `enhanced_night_osm 5f061c50`,
  `enhanced_dusk_osm 877cc9b5`, `enhanced_shadows_osm d3363411`;
  `phase16/trees_closeup 532ed416`, `sky_clouds 07d48535`, `terrain_dem_hills
  a1b81326`; `phase2/chicago_day 0a52d116`, `chicago_night f1454fe7`;
  `phase3/chicago_osm_horizon f72faada`; `phase4/hud_day d78aebd0`,
  `hud_night 082a6793`, `qa_script_capture 6bed2f57`; matrix `day_1280
  d78aebd0`, `dusk_1280 7aa41a2d`, `night_1280 082a6793`, `day_1024 7caa9e3e`,
  `dusk_1024 80507b99`, `night_1024 4b414059`; `phase5/picker_open d98ea108`;
  `phase6/constellation_card 48048d90`, `located 7fe9fa98`; `phase7` six
  (`e81725cc`, `832bd2a0`, `c1c13876`, `271dad6b`, `8d86bda3`, `eab28e22`);
  `phase8` five (`d09569b9`, `483d4a68`, `5d8e1d1f`, `b120477d`, `3b631d79`);
  `phase9` five (`71517148`, `501b3ab9`, `7ee6e059`, `eef8e452`, `1abcd057`);
  `phase12` three (`150ad100`, `063a63dc`, `d04c8991`).
- **Remaining limits:** analytic clouds are opt-in stylised (2/5 vision) —
  KI; grass clumps opt-in, low-poly clumped cards; day wall bench blocked by
  host load (GPU unchanged); legacy phase3/phase13 fixtures violate the 3.4 m
  setback (1/10 buildings — rects predate ribbons; Golden obeys); 2 blue-white
  window glint pixels at B = 250; terrain_dem_hills ridge faint through haze;
  street-level framings look across a vacant corner from the origin observer;
  `SKY_BENCH` CPU bench and phase7–12 fixtures unchanged.

## Wave 10 Phase 6 — flora v0.6.0 + streetscape v0.1.0 + Golden hills (historical; streetscape since removed)

Phase 6 shipped flora v0.6.0 (wind/backlight/branch scaffolds/clumps),
streetscape v0.1.0 (since removed — see Phase 6.1), kerb/sidewalk ribbons and
the Golden CO real-DEM site; the full Phase 6 record lives in
`tests/fixtures/phase16/NOTES.md` §"Wave 10 Phase 6 (historical record)".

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
| `SKY_QA=selftest` | headless HUD render + 95 named state checks (incl. `about card toggles`, Wave 10 Phase 7), prints `ok N name` / `FAIL N name: detail` + `selftest: P/P passed`, exit 0/1 (sub-stores isolated per run) |
| `SKY_QA_SCRIPT=<file>` | line-oriented message driver (`msg`/`expect`/`capture`, incl. `picker_*`, `card_*`, Wave 10 Phase 7 `about_toggle`/`about_close` + expects `about_open`/`about_image_w`/`about_image_h`, Wave-5a/5b `galaxy_*`/`milky_*`/`solar_*`/`view_*`, Stage B `view_play`/`view_time`/`view_diff`/`view_speed`/`view_now` and expects `view_playing`/`view_diff`/`solar_speed`/`spin_myr`/`solar_jd`/`diff_mix`, Wave 7 `sky_hdr_ready`/`sky_points`/`sky_lines`/`sky_glare`/`post_bloom`/`post_ao`/`sky_engine`, Wave 14 hotfix `sky_cloud_rebuilds`/`sky_sizes_max`/`sky_sizes_clamped`/`sky_retire_pending`/`sky_point_size_cap`, and Wave 8/10 ground verbs `ground_pitched_tris`/`ground_extra_tris`/`ground_styles`/`ground_facade_bytes`/`ground_grass_clumps`/`ground_clump_tris`/`ground_kerb_tris`/`ground_sidewalk_tris`/`ground_wind_on`/`ground_orms`/`ground_env_mode`/`ground_clouds`; the driver pumps the ground/HDR pass after each action); requires `SKY_STORE_DIR` or `SKY_DATA_FIXTURES` (guard exits 2 otherwise) |
| `SKY_QA_MATRIX=1` | capture/compare the 6-frame golden matrix (`golden` thresholds + `report.json`); optional `SKY_MATRIX_OUT=<dir>`, `SKY_MATRIX_DIR=<dir>` |
| `SKY_GROUND_BENCH=1` | Wave 6b ground-pass bench: first-frame build (incl. shadow depth pass `shadow_pass_ms`) + 30 steady day/night frames (wall/GPU ms, upper-sky CPU, combined fps, `shadow=on/off`) at 1280×880 (`BENCH-VIEWS.md`) |
| `SKY_HDR_BENCH=1` | Wave 7 whole-scene HDR bench: first-frame build + 30 steady day/dusk/night frames at 1280×880; Wave 13 adds a `ledger:` line per phase — `sum_passes_gpu_ms` (shadow/AO-prepass/AO/scene/SSR/post), `cpu_total_ms`, `bubble_ms` (wall − ΣGPU − CPU) and the per-group CPU encodes sky/terrain/flora/facade/roads/post (`BENCH.md` §Wave 13) |
| `SKY_BENCH_SCALE=2x` | bench at the Retina backing scale: the render size is read from `ui.Window.pixel_size` (2560×1760 here), not assumed |
| `SKY_BENCH_FRAMES=<n>` | steady frames per bench phase (default 30) |
| `SKY_GLASS_SCALE=<f32>` | Wave 13 D11a glass upper-wall env multiplier override — sets both keyed `sky.gpu.GLASS_ENV_SCALE` (0.78 default) and radiance-path `GLASS_ENV_SCALE_RAD` (0.74 default, Wave 13 Phase 3b; used while `SKY_SKY_RAD` is active with the sun above the horizon so night/dusk stay byte-identical); `1.0` restores the Wave 12 glass highlight term for A/B |
| `SKY_SKY_RAD=off` | Wave 13 Phase 3 radiance dome escape: `off` restores the keyed dome palette (byte-identical to the Wave 12 captures); default ON. Phase 3b calibration: scale 0.50, cap 4.0, turbidity 2.0, disc gain 1.0, low-sun chroma grading (`SKY_RAD_LOW_*` constants), exposure key clamp 0.90–1.12, derived bloom threshold. Tuning: `SKY_SKY_RAD_TURB` (2.0), `SKY_SKY_RAD_SCALE` (0.50), `SKY_SKY_RAD_DISC` (sun-disc gain 1.0) |
| `SKY_BATCH=off` | Wave 13 Phase 3 FrameBatch escape: `off` encodes each pass in its own command buffer (unbatched ledger formula); default ON (one commit+wait per frame) |
| `SKY_PROBES=off` | Wave 13 Phase 3 probe atlas; **Wave 14B A2.3 (D8) default ON**: bakes the 16×4×16 probe grid over 4 frames (`PROBE_STEP_PER_FRAME 256`), uploads the 64×64 RGBA16F atlas (32,768 B) and binds it (`set_probes`); `off` restores the hemisphere-fill path (`res_day` `cc74c499…` byte-exact); QA verbs `probe_bake_ms`, `probe_valid_count`, `probe_atlas_bound`. Wave 14 Phase A.1: only terrain rings + facade groups set `MeshOpts.probes = true`; every foliage / ground-cover draw sets `o.probes = FLORA_PROBES` (false) |
| `SKY_SHEEN=off` | Wave 14B A2.3 (0G) glass pane sheen escape: skips `MeshOpts.pane_sheen` on glass-style upper/near walls + units (strength 0.8 / power 5.0, `PANE_SHEEN_*`); `orm` alpha is the pane mask, `orm_open` the opening mask for the near-band cut/shadow caster; default ON |
| `SKY_SHADOW_EXTENT=280\|auto` | Wave 14B A2.3 (0S2 / S1) shadow orthographic half-extent: `auto` (default) = `shadow_half_extent_for` 280 m at sun ≥ 15° → 560 m at ≤ 8°; `280` pins the pre-flip extent for A/B (day/night captures byte-identical either way) |
| `SKY_KIT=off` | Wave 14B A2.4 facade v0.9.0 kit units escape: skips `add_building_polygon_kit` and the kit atlas upload → the pre-A2.4 procedural facade path (no kit doors/shutters/cornice/sign/awning); default on. QA verbs `ground_kit_tris`, `ground_kit_doors\|signs\|cornices\|shutters\|awnings`; sheet `phase20/sheets/kit_off_on_street.png` |
| `SKY_KIT_DIR=<dir>` | Wave 14B A2.4 kit atlas directory override (default `<assets>/facade_kits`: `kit_albedo.png` 1024², `kit_normal.png` 1024², `kit_orm.png` 512², `kit_emissive.png` 512² sign lightbox mask; +10,485,760 B `kit_tex_bytes`) |
| `SKY_ENV_PX=128\|256\|512` | Env face-set face size: 128 / 256 (default) / **512** (Wave 14 Phase A.2d A/B hook; pair memory 0.75 / 3.0 / 12.0 MiB, `sky.gpu.env_atlas_pair_mib`); QA expect `env_px` |
| `SKY_SKY=legacy` | Wave 7 A/B switch: restore the Wave 6b micro3d-sky + RGBA8 ground path (no HDR/post); default HDR. `SKY_GROUND=legacy` only applies in legacy mode |
| `SKY_AO=off` | Wave 7 Phase 4 AO escape hatch: skip `ground_prepass`/`AoPass.compute`/AO binding; byte-identical to Phase 3 (before AO) for day/day_osm renders |
| `SKY_GROUND=legacy` | A/B switch (legacy sky path only): draw the old micro3d ground/ridge/horizon/OSM triangles instead of the gpu3d ground pass |
| `SKY_TERRAIN_TILES=off` | Wave 9 Phase 2b: skip committed `data/assets/terrain_tiles` PNGs and use the runtime `terrain.bake_chunk_material` fallback (byte-identical output) |
| `SKY_ENV=faces\|analytic\|off` | Wave 10 Phase 5 env reflection mode (Decision 2): `faces` = captured 6-face env set per 5° sun bucket (default), `analytic` = analytic dome EnvSky (Wave 9 path), `off` = no env reflection (glass/terrain A/B) |
| `SKY_A2C=on` | Wave 9 Phase 2b/4b probe: tree cards use hardware alpha-to-coverage (default OFF — binary alpha cutoff; A2C read as screen-door halftone over dense crowns) |
| `SKY_TERRAIN_DEM=fixture\|live\|off` | Wave 10 Phase 5 real-DEM terrain (Decision 16): `fixture` = committed z14 terrarium tiles under `tests/fixtures/dem/<site>` (default), `live` = cache-first `sky.data.load_dem_grid` (network when allowed), `off` = procedural fallback + visible `procedural terrain (no DEM)` status line |
| `SKY_CONTACT=on` | Wave 10 Phase 5 opt-in `Ao.full_res` contact shadows (day only); default OFF (cut by plan cut order) |
| `SKY_HUD_ABOUT=1` | Wave 10 Phase 7: show the `ABOUT` pill in the right-column toggles on captures (interactive runs always show it; default false keeps earlier HUD baselines byte-identical) |
| `SKY_ABOUT=1` | Wave 10 Phase 7: open the About overlay before capture/render (`tests/fixtures/phase16/about_hud.png`; QA verbs `msg about_toggle`/`msg about_close`, expects `about_open`/`about_image_w`/`about_image_h`) |
| `SKY_TRANSLUCENCY=off` | Wave 9 Phase 2b probe: tree card `MeshOpts.translucency = 0` (foliage back-lit transmission A/B) |
| `SKY_NORMAL=off` | Wave 9 Phase 3b probe: skip `wall_normal` normal-map binding on facade groups (normal A/B) |
| `SKY_SHADOWS=off` | Wave 8 Phase 3a probe: force `GroundGpu.shadows_off` (no sun shadow map pass; `shadow=off` in bench) |
| `SKY_SPILL=off` | Wave 8 Phase 3a.2 probe: skip storefront ground light-spill quads (`GroundGpu.spills_off`) |
| `SKY_BLOOM=off` | Wave 6b/HDR probe: skip `PostChain` bloom (raw ACES frame; used for window bloom-pixel A/B) |
| `SKY_FACADE_TILES=off` | Wave 9 Phase 3b probe: skip `data/assets/facade_tiles` PNGs and run the runtime `facade` generators (byte-identical, slower) |
| `SKY_FLORA_TILES=off` | Wave 9 Phase 4b probe: skip `data/assets/flora_tiles` PNGs and run the runtime `flora` generators |
| `SKY_FLORA=legacy4` | Wave 9 Phase 4b A/B: frozen `flora.build_tree_v4` per-tree merged trees (pre-v0.5.1 look) |
| `SKY_FOLIAGE_SHADOW=off` | Wave 9 Phase 4b KI-16 probe: drop shadow reception on leaf cards (translucency A/B; no visible gain → shadows stay on) |
| `SKY_GROUND_COVER=blades\|grass\|tufts\|clumps\|off` | Wave 11 Phase 6: **blades default in `SKY_SITE` runs** (16-blade 112-tri clumps, 3 layers, 295 clumps / 33,040 tris at chicago_res; class-gated, road/house/tree clearance); synthetic default OFF (boulders/shrubs/aprons only). `grass`: opt-in dense card clumps via `flora.ground_cover_batch_clump` (≤ 400; `SKY_GROUND_COVER=grass` opt-in only); `tufts`: legacy probe; `off`: disable all ground cover |
| `SKY_VEG=grid\|off` | Wave 11 Phase 6: density-grid tree scatter (default grid in `SKY_SITE` runs; `off` restores the synthetic scatter) |
| `SKY_DETAIL=on\|off` | Wave 11 Phase 6: terrain 1024² detail-normal tile (world UV 32 m, strength 0.25; `off` drops the tile) |
| `SKY_LEAF_ORM=on\|off` | Wave 11 Phase 6: leaf ORM textures + `MeshOpts.leaf_transmission` on near broadleaf/maple (2 × 4 MiB linear; `off` restores no-ORM) |
| `SKY_ENV_SCENE=on\|off` | Wave 11 Phase 6: 6-face scene env capture with buildings/terrain/trees (default on; `off` = dome-only capture) |
| `SKY_CLOUDS=on` | Wave 10 Phase 6.1: analytic cloud layer opt-in (default OFF, `Layers.clouds: false`; drawer CLOUDS toggle kept; `sky_clouds.png` showcase captured with it on; deprecated — Wave 12 data-driven clouds) |
| `SKY_WIND=off` | Wave 10 Phase 6 switch: disable flora `MeshOpts.wind` (flora v0.6.0) |
| `SKY_WIND_T=<s>` | Wave 10 Phase 6 wind clock freeze (captures/bench default 0; live ticks advance `app.wind_live_s`) |
| `SKY_SITE=synthetic\|chicago\|chicago_res\|chicago_ind\|golden` | Wave 11 Phase 5 site routing: unset/`synthetic` = existing phase13 synthetic path (byte-identical); a loc site loads `tests/fixtures/loc/<site>/` (site.json, buildings.json, veg_density.json, roads.json) via `sky.data.loc` → `typology.resolve` → `facade.add_building_polygon`, sets the observer from site.json (+ its `view` road viewpoint, yaw) and the DEM dir; `golden` also selects the Golden CO DEM (`tests/fixtures/dem/golden`, z14 16 tiles). `phase16` fixtures use `SKY_SITE=golden SKY_DATA_FIXTURES=tests/fixtures/phase16` |
| `SKY_DATA_SRC=fixture\|live\|off` | Wave 11 Phase 5: loc-bundle source; `fixture` (default) reads the committed bundle, `off` disables the loc city and shows the `no location data (seeded fallback)` status line, `live` = same bundle from the app-support store |
| `SKY_SSR=off` | Wave 11 Phase 5 SSR escape hatch (default ON): skip the gpu3d v0.14 `SsrPass` + `PostChain.process_ssr` (glass/storefront reflections off; loop A/B 57.76 % px, res frame byte-identical) |
| `SKY_SSR_STEPS=24\|48` | Wave 11 Phase 5 SSR step probe (default 12); 24 vs 12 changes 17.4 % px, 48 vs 12 23.3 % px |
| `SKY_PARALLAX=off` | Wave 11 Phase 5 facade-wall detail parallax probe (default ON, 0.06 UV / 8 taps; chicago_res A/B 19.91 % px) |
| `SKY_DAPPLE=off` | Wave 11 Phase 5 shadow-pass cutout LOD clamp probe: `cutout_lod_max = -1.0` (v0.13.1 sampler) instead of the 1.0 default (tree-crown dapple A/B 1.16 % px) |
| `SKY_LOD_NEAR=<m>` / `SKY_LOD_MID=<m>` | Wave 11 Phase 5.1 loc-building LOD radii (defaults 130 / 400; were 80 / 300; QA chicago_res view near 46 / mid 447 / far 0, 28,972 tris) |
| `SKY_CAPTURE_VIEW_X=<m>` / `SKY_CAPTURE_VIEW_Z=<m>` | Wave 11 Phase 5.1 capture-only loc observer override (bundle-frame metres; replaces site.json `view` for the phase17 beauty captures; QA still uses the bundle view) |
| `SKY_STATUS=off` | Wave 11 Phase 5.1: hide the data-status lines (`loc: …`, terrain/DEM) in captures — the phase17 PNGs are HUD/status off; stdout still prints them |
| `SKY_BLOOM_SCALE=<f>` / `SKY_BLOOM_THRESH=<f>` | Wave 11 Phase 5.1 loc street clamp (default 0.45 / 0.08; synthetic keeps 1.0 / 0.0) — bloom strength scale + threshold add |
| `SKY_SSR_STRENGTH=<f>` | Wave 11 Phase 5.1 loc SSR delta strength (default 0.6; `SSR_STRENGTH` 0.8 stays the synthetic/global default) — Loop dusk A/B 0.70 % px, pane block-SD ratio 0.999 |
| `SKY_EMISSIVE_SCALE=<f>` | Wave 11 Phase 5.1 loc facade emissive multiplier (default 0.85; synthetic 1.0) — keeps lit-window glints ≤ 250 at dusk |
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
