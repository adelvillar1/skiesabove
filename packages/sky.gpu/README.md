# sky.gpu — Galaxy Atlas, Milky Way, Solar System, on-sky ART and ground pass scenes

Use when a Blood app wants the Wave 5 `gpu3d` scene builders, runtime pump
and pure sampling/camera/pose math for the Galaxy Atlas (ten galaxies), Milky
Way and Solar System view cards, the Wave 5c on-sky constellation ART
overlay, or the Wave 6b enhanced ground pass.

Status: **v0.12.0** (Wave 11 Phase 5.2: **road network on terrain v0.5.0** —
see "Wave 11 Phase 5.2" below; Wave 10 Phase 6.1: **streetscape removed** — no
`streetscape` dep, `street.blood` deleted, streetscape draw/glow/spill/car/
crossing code + `SKY_STREETSCAPE` gone; grass clumps opt-in
(`SKY_GROUND_COVER=grass`, darker/smaller 0.70–1.15, seat 0.04 m, tint
0.34–0.44); clouds opt-in (`Layers.clouds: false`, `SKY_CLOUDS=on` showcase);
storefront band on the +Z front face only (`fold_side_storefronts` — side
walls are solid brick/wall with a ground-floor window row); HDR Sun/Moon
disc radii re-derived from the real view focal (they were ~0.02 px under the
full-sky scene cache — the Sun was invisible in clear daylight); kerb +
sidewalk ribbons in `src/ribbon.blood`; `sky_hdr` dirty key includes ground
cover rebuild state. Wave 10 Phase 6: flora v0.6.0 v6 trees + wind +
`backlight_floor`, terrain v0.3.0 kerb/sidewalk ribbons, Golden CO DEM site
fixture, cloud tuning + glass env boost `FACADE_ENV_BOOST_GLASS 4.0`; record
in `tests/fixtures/phase16/NOTES.md` and root README; Wave 9 realism leap
complete: Wave 9 Phase 5 closeout
star/line altitude gate + upper-window texel clamp; Phase 4b flora v0.5.1
instanced growth-model trees, ground cover, aprons; Phase 3b `facade` v0.4.1
per-building variant pairs within a 2-variant-per-style cap, material v2 per
group with linear wall normal maps + glass env, 96 baked tiles,
`ground_facade_sets`, Moon sub-resolution daytime gate; Phase 2b `terrain`
v0.2.0 five-ring heightfield chunks, draped roads, material v2 adoption on
gpu3d v0.12.0 (mipmaps/Aniso8, A2C, normal/roughness/specular/env/
translucency, instancing); v0.9.0 Views Stage B animation + showcase
migration; v0.8.0 Wave 7 Phase 5 HDR look polish + Phase 4 SSAO wiring +
Phase 3.1 look alignment: window emissive gain 3.0, 8,000-point 3-sprite
Milky Way with broadest ×48 halo + contrast compression, brightest-star HDR
glint (`mag ≤ 2.5`, ×3.5), squared eclipse glow dim + Moon dim + eclipse sky
suppression; `ground_prepass` depth pre-pass → `AoPass.compute` →
`MeshOpts.ao` on the HDR ground pass with `SKY_AO=off` Phase 3 byte parity;
v0.7.0 Wave 7 Phase 3 whole-scene HDR: dome `CustomShader`, additive HDR
sky/Sun point clouds, Moon sphere, line ribbons, shared `Rgba16f` 4× MSAA
`depth_readable` target + `PostChain` web defaults, slot-3 present; v0.6.1
Wave 6b.4 raw-linear ground texture; v0.6.0 Wave 6b.3 literal web physical
lighting rig), Blood 0.0.19, macOS arm64. Depends on Plasma `geom` v0.2.0,
`gpu3d` **v0.12.0** (`allow_ffi: true`; `PointOpts.model`/`CylSpin`,
`TargetOpts`, `PostChain`, `CustomShader`, `PointCloud`, SSAO
`Ao`/`AoPass`/`draw_mesh_depth`/`set_ao`, mipmaps/Aniso/A2C
(`TextureOpts.mip`/`texture_mip`, `MeshOpts.alpha_to_coverage`), material v2
(`normal_texture`/`normal_strength`/`roughness`/`specular`/`metallic`/
`env_reflect`/`translucency`, `EnvSky`/`set_env`), instancing
(`InstanceBatch`, `draw_mesh_instanced`)), **`terrain` v0.2.0**
(`Heightfield`/`height_at`/`slope_at`/`normal_at`, five-ring polar chunks,
`drape_road`, `PlacementRules`), **`facade` v0.4.1** (pure dep on geom + png:
`styles`, `TexSet` incl. `wall_normal`, `facade_texture_set_wear`,
`style_material` (`StyleMaterial`), `pick_variant_for_building`/
`style_spec_variant`/`wall_fit_style_variant`, `storefront_sign_panel`/
`sign_bay_probe`/`sign_light_mask_probe`, `hanging_sign`/`hanging_sign_code`,
`extra_tint`, `CityMesh`/`city_mesh_new`/`add_building`, `building_spec`),
**`flora` v0.5.1** (growth-model trees, `TreeInstances`/record exports,
9 atlases + 6 bark albedo/normal sets, `grass_tuft_mesh`/`rock_mesh`),
**`showcase` v0.1.0** (`allow_ffi: true`; `PlaqueScene`, `Pose`, `Clock`,
`SpinParams`, `project_labels`/`spin_labels`), `osmgeo`, `dem`, `imaging`
(`allow_ffi: true`, ImageIO decode) and `sky.scene` (path dep `../sky.scene`,
ART/ground geometry) (`ffi.symbols: ["gpu3d_*", "plasma_decode_*"]`; headless
usage also provides `gpu3d.GpuMetal` + `imaging.ImageIO`, `std.sys.Fs`, and
`ui.WindowHost`/`ui.MacUnsafeHost` for `art_pump`/`ground_pump`/`sky_hdr_pump`
presentation). No window creation, no app state, no `pkg/ui` drawing.

## Wave 11 Phase 5.2 — road network on terrain v0.5.0 (`v0.12.0`)

`src/roads_net.blood` (new) replaces the per-way draped road ribbons
(`src/ground.blood` `build_road_mesh` is now a thin wrapper over it;
`src/ribbon.blood` keeps the kerb constants/texture and `build_kerb_mesh` /
`build_sidewalk_mesh` wrappers). Pins: terrain **v0.5.0** (`f14611c`),
gpu3d v0.14.0, facade v0.6.0, typology v0.1.0, flora v0.6.0.

- Constants: `ROAD_LIFT_M` 0.08, `ROAD_UV_TILE_M` 8.0, `ROAD_KERB_WIDTH_M`
  0.18, `ROAD_KERB_HEIGHT_M` 0.12, `ROAD_SIDEWALK_WIDTH_M` 2.0,
  `ROAD_SIDEWALK_CROWN_M` 0.02, `ROAD_DROPPED_HEIGHT_M` 0.02,
  `ROAD_DROPPED_RAMP_M` 1.0, `ROAD_KERB_ZONE_HALF_LEN_M` 2.2,
  `ROAD_ZEBRA_OFFSET_M` 2.0, `ROAD_ZEBRA_ZONE_ALONG_M` 3.9,
  `ROAD_MARKING_CLIP_M` 6.0, `ROAD_PAINT_TINT` 0.45, `ROAD_PAINT_ROUGHNESS`
  0.82, `ROAD_PAINT_SPECULAR` 0.03, `ROAD_PAINT_ENV_REFLECT` 0.02,
  `ROAD_PAINT_LINEAR_MAX` 0.29, `SIDEWALK_TILE_M` 2.4, `KERB_TILE_M` 8.0.
- `lane_class_for_highway` (OSM `highway` → `terrain.LANE_CLASS_*`; footway
  and path classes → `LANE_CLASS_FOOTWAY`), `road_ways_from_paths`
  (footways skipped, `width_m` hint, `oneway`), `chain_road_ways` (end-to-end
  OSM way splits stitched: two ends ≤ 0.5 m, no third end at the joint, same
  class / effective width ±0.01 m / oneway, open polylines; deterministic),
  `way_eff_width`, `RoadNetMeshes {surface, kerb, sidewalk, markings, stats}`,
  `RoadNetStats` (28 fields: nodes, junctions, dead_ends, pass_through,
  half_ways, path_half_ways, junction_count, strips, strip_tris,
  junction_tris, surface_tris, kerb_tris, sidewalk_tris, marking_tris,
  center_dashes, edge_lines, stop_bars, zebra_bars, zebra_approaches,
  kerb_paths, closed_loops, kerb_arcs, dropped_kerbs, junction_area_m2,
  overlap_area_m2, junction_overlap_m2, overlap_sj_pairs, overlap_jj_pairs).
- `build_road_net(hf, paths)`: network → `junction_polygons` → 
  `trimmed_road_strips` + `drape_polygon_mesh` per ring appended into **one
  asphalt MeshBuf** (lift 0.08, UV 8 m, flat normals up) → one
  `trimmed_kerb_sidewalk` call with a `DroppedKerb` zone at each zebra
  approach on both kerb loops (`kerb_opts_add_zone`, `junction_arcs = true`)
  → one `road_markings_trimmed` call with `marking_opts_add_zebra` on the 2
  widest approaches of the junction nearest the origin and `clip_m` 6.0 →
  `road_surface_overlap_area` (16 m grid buckets; strip tris × junction rings
  and junction ring pairs via `terrain.tri_overlap_area_xz`).
- `road_surface_overlap_area(junctions, jtris, strips) -> RoadOverlap {sj_m2,
  jj_m2, sj_pairs, jj_pairs}` (private; surfaced as `overlap_area_m2`,
  `junction_overlap_m2`, `overlap_sj_pairs`, `overlap_jj_pairs`).
- `road_avoid_geometry(paths) -> osmgeo.Geometry`: two `Surface.Road` tris per
  network segment (corridor quads) for `build_flora_layout_terrain`'s
  `build_avoid`; `loc_city.loc_avoid_geometry(bldgs, roads)` merges them with
  the building `Roof` quads.
- Textures: `build_road_texture()` carriageway-only tileable asphalt (512²,
  bytes 29..59, mean 36.8, wrap step 1.40/255) and `build_paint_texture()`
  (64², bytes 190..207, mean 198.75).
- `ground_gpu.blood`: `GroundGpu.road_markings_mesh / paint_tex /
  road_marking_tris` + network counters (`road_nodes`, `road_half_ways`,
  `road_junctions`, `road_junction_count`, `road_strips`, `road_strip_tris`,
  `road_junction_tris`, `road_center_dashes`, `road_edge_lines`,
  `road_stop_bars`, `road_zebra_bars`, `road_zebra_approaches`, `kerb_paths`,
  `kerb_loops`, `kerb_arc_count`, `dropped_kerbs`, `road_junction_area`,
  `road_overlap_area`, `road_junction_overlap`, `road_overlap_sj_pairs`,
  `road_overlap_jj_pairs`); `upload_road_parts` / `release_ribbons`;
  `draw_road_markings` (same lighting contract as `draw_kerb_sidewalk`,
  drawn after it in both the legacy and the HDR ground paths); `tris_last`
  includes the paint mesh.
- `loc_city.build_loc_ground` fills `OsmGround.roads` (asphalt), `road_kerb`,
  `road_sidewalk`, `road_markings`, `road_kerb_tris`, `road_sidewalk_tris`,
  `road_marking_tris`, `road_stats`.
- Measured (chicago_res): 121 nodes / 78 junctions ≥3 / 155 half-ways /
  121 junction polygons; asphalt 38,548 tris (strips 35,826 + junctions
  2,722), kerb 123,114, sidewalk 82,076, paint 18,746; strip∩junction
  overlap 0.0; junction∩junction 594.36 m² (9 pairs, terrain KI-27).
- Limits: terrain v0.5.0 contract — no turn lanes/islands/medians/bridges/
  parking bays; adjacent junction polygons not merged (KI-27) and narrow-angle
  fork trims to 18–28 m (KI-28); loop service ways produce a 59.7 m trim
  junction; footways not drawn. Recorded in tests/fixtures/phase17/NOTES.md.

## Views Stage B — showcase scene adapters + animation (v0.9.0)

- `pose.blood` keeps only the astronomy content: `pose_for_galaxy(rec, preset)`
  / `pose_for_milky(model, preset)` returning `showcase.Pose` (web `poseFor` /
  `VIEWS` presets with measured incl/PA/views) plus `GAL/MW_MIN/MAX_DIST`,
  `scale_bar`, `group_digits`, `fixed1`. Orbit/wheel/camera/wrap/projection/
  label types/fns come from Plasma `showcase` (v0.1.0).
- `scene.blood`: `ViewScene { sc: showcase.PlaqueScene, spin: SpinParams,
  sun_marker_index: Option<u64>, sun_marker_r, total }`; `spin_for_galaxy`
  (`SpinParams.rigid(omega_p)`), `spin_for_milky` (25/229/1.5/0.08),
  `upload_scene(ctx, PointSet, BakedTextures, plane_half, dust_scale, spin,
  sun_marker_r)` builds `PlaqueCloud`s (stars additive, static extras
  additive, Sun marker additive, dust) + `PlaqueBaked`, keeps app `scene_bg`;
  `draw_scene(rt, view_scene, showcase.Pose, showcase.Clock)` calls
  `showcase.draw_with` with `PlaqueDrawOpts.marker(index,
  spin_model_at(clock, spin, R0))` for the Milky Way Sun marker;
  `free_scene` delegates to `showcase.PlaqueScene.free`. `PointSet` gains
  `sun_marker` (5 pts: core + 4 glow; checksum chain unchanged) while
  `extras` holds static ring/spoke (281 pts); `PointSet.labels` are
  `showcase.WorldLabel`.
- Solar pose committee (`solar_math.blood`) stays app-side for the target
  offset / 45° fov / near 0.015 / far 3000 / max polar pitch clamp (showcase
  KI-2), reusing `showcase.wrap_deg`/`WHEEL_FACTOR`; `solar_label_worlds`
  returns `showcase.WorldLabel`.
- Tests: `tests/anim_tests.blood` (render-at-T rotation probe against
  `gpu3d.Camera.project`, galaxy T=10 vs t0, Milky differential vs rigid,
  determinism); phase12 captures/NOTES.

## Wave 7 Phase 5 — HDR look polish (`v0.8.0`)

- `ground_gpu.blood`: `HDR_EMISSIVE_GAIN` **3.0** (was 2.4) — warm mid-tone
  window halo pixels 459 → 3,651 while max red 249 < 250 and no r≥250 / all-
  channel ≥250 pixels.
- `sky_gpu.blood`: `MILKY_HDR_ALPHA_SCALE 0.011`, `MILKY_HDR_HALO2_SCALE 48.0`,
  `MILKY_HDR_HALO2_ALPHA 0.20`, `MILKY_HDR_CONTRAST_BLEND 0.75`,
  `STAR_HDR_GLINT_MAG 2.5`, `STAR_HDR_GLINT_GAIN 3.5`; `push_milky_points`
  emits core + halo + broadest halo per point with alpha/radius contrast
  compression (`milky_hdr_bright`/`milky_hdr_radius`) toward the visible-band
  means; `push_star_points` multiplies linear colour ×3.5 only for stars with
  `mag ≤ 2.5`; eclipse glow gains use `(1 − cov·0.9)²`.
- `sky_hdr.blood`: Moon sphere ambient + hemisphere fill × `(1 − cov·0.9)` during
  eclipse so the offset new-Moon side stays dark.
- Deviations/limits + probes: `tests/fixtures/phase11/NOTES.md`.

## Wave 7 Phase 4 + 3.1 — AO wiring + look alignment (`v0.8.0`)

- `ground_gpu.blood`: new `ground_prepass(g, rt, view, terrain, osm_on,
  horizon_on) -> bool` opens a depth-only frame (`begin_frame([0,0,0,0],1.0)`)
  and draws the ground-pass lit meshes with `rt.draw_mesh_depth` (ground disc;
  ridge far/near, trees, blocks when `terrain`; roads + all OSM wall/roof parts
  when `osm_on`; horizon when `horizon_on`), closing the frame; forward
  `ground_draw_prepared(..., ao: bool)` sets `MeshOpts.ao = ao` on every
  ground-pass draw so AO scales ambient + hemisphere only. `HDR_EMISSIVE_GAIN`
  tuned **3.5 → 2.4**.
- `sky_hdr.blood`: `SkyGpu.ao_pass`, `ao_enabled` (default true;
  `main.blood` reads `SKY_AO=off` → false), `ao_ran`, `ao_prepass_gpu_ms`,
  `ao_gpu_ms`. When enabled, `sky_hdr_pump` lazily creates `ctx.ao_pass()`,
  runs `ground_prepass` + `AoPass.compute(hdr, cam, gpu3d.Ao.new())` before
  the scene frame (skips pre-pass/compute and clears AO binding when off, also
  released in `sky_hdr_release` / target rebuild). `SKY_AO=off` day/day_osm
  renders are byte-identical to v0.7.0 (`52de9fb4…`/`472219f8…`).
- `sky_gpu.blood`: Milky Way HDR path now uses `MILKY_POINT_COUNT_HDR` 8,000
  points (scene `milky_way_n(..., n)`; legacy 3,600 unchanged) and
  `push_milky_points` emits two additive sprites per point: core
  `MILKY_HDR_SIZE_SCALE 5.5`, `MILKY_HDR_ALPHA_SCALE 0.04`,
  `MILKY_HDR_GAIN 1.5` (>1 linear HDR); wide halo `MILKY_HDR_HALO_SCALE 12.0`,
  `MILKY_HDR_HALO_ALPHA 0.5`. Sun glow gains `SUN_GLOW_HDR_OUT 5.8 / MID 1.8 /
  IN 2.1`, new wide ring `SUN_GLOW_HDR_WIDE 3.0` (`SUN_GLOW_WIDE_SCALE 1.9`,
  `SUN_GLOW_WIDE_ALPHA 0.16`); all four glow gains × `(1 − cov·0.9)` during
  eclipse; disc/corona unchanged. `build_scene_hdr` builds the whole-scene
  HDR inputs with 8,000 Milky Way points.
- Limits/deviations: `tests/fixtures/phase11/NOTES.md` (Sun gains/wide ring
  calibration, 2-sprite Milky approximation, eclipse ring geometry faithful,
  AO unobservable on literal-black night ground).

## Wave 7 Phase 3 — whole-scene HDR runtime (`v0.7.0`)

- `src/sky_gpu.blood` (pure builders + calibration):
  - `DOME_MSL` — fullscreen MSL port of the web `DOME_FRAG`
    (`src/scene/sky.ts:29-57`): pixel world direction from the three YXZ
    camera basis columns + NDC, night/day palettes, `pow(h,0.55)`,
    azimuth-relative dusk glow (`atan2` + floor mod, `x*x` instead of negative
    `pow`), `dim = 1 − cov·0.95`, ACES applied later by `PostChain`.
    `dome_uniforms(...)` packs 6 × float4 = 24 floats (`U[0] = sunDir.xyz +
    renderSunAlt`, `U[1] = w,h,tanHalfFov,aspect`, `U[2..4] = camera basis
    columns 0/1/2`, `U[5] = dim`); `SKY_HDR_SLOT_RAW = 3`,
    `SKY_HDR_SAMPLES = 4`.
  - Sky point builder: `SkyCloud` (`positions` 3n, `colors` 4n linear rgb +
    alpha, `sizes` n px diameters, `alphas` n) + `star_points` (radius
    `STAR_SPHERE_RADIUS` 1300, size `2·radius_px`, colour raw web rgb, alpha
    `bright`), `milky_points` (radius 1300·0.995, `(0.78,0.80,0.86)`, alpha
    `bright`), `build_body_points` (planets `SKY_RADIUS·PLANET_SPHERE_FACTOR`,
    comets `·COMET_SPHERE_FACTOR`, layer flags gate each; returns `SunInfo` /
    `MoonInfo` snapshots), `merge_sky_cloud`.
  - Sun glow/disc/corona: procedural radial stops (`sun_glow_stops`: t 0
    rgba(255,255,250,1), .14 rgba(255,236,190,.85), .36 rgba(255,190,110,.22),
    1 transparent; `sun_disc_stops`: 0 rgba(255,252,240,1), .82
    rgba(255,240,205,1), .96 rgba(255,214,150,.65), 1 rgba(255,200,120,0)) and
    `build_sun_points`: additive HDR point layers at `SKY_RADIUS·0.97` — 3 glow
    rings (`SUN_GLOW_HDR_OUT 0.9 / MID 1.35 / IN 2.1`, sizes 1 / 0.5 / 0.28 of
    the web 78-unit glow diameter, alpha `0.9·(1−cov·0.985)·stop_a`), disc
    (`SUN_DISC_HDR 4.0`, web `12.2` diameter × `2·radius_px`), and a totality
    corona (`CORONA_HDR 1.4`, `CORONA_SCALE 14 × moon_radius_px`, only when
    `eclipse_total`). `glare_peak` = 4.0 when the Sun is visible else 0.
  - Moon: `moon_world_radius(dist_km) = 1300·0.96·tan(asin(1737.4/dist))`
    (true angular size), `moon_model_matrix(moon, dist)`, `build_moon_sphere`
    (40 lon × 28 lat, 1,189 shared verts / 2,240 tris, unit normals = position,
    UV u = lon/40, v = lat/28 with v=0 at north pole for gpu3d top-left UV).
  - Lines: `build_line_ribbons(constellations, observer, jd, view)` — thin
    world-space quads on `LINE_SPHERE_RADIUS` 1297.4, width 1 px at view
    centre (`LINE_WIDTH_PX 1`), culled at `CULL_ALT_RAD` like
    `sky.scene.constellation_lines`, linear `#5d7fa6` via
    `line_colour_linear`; `line_ribbon_segments` = tris/2.
  - Calibration helpers: `aces_filmic` (exact three-r160 matrices + RRT/ODT),
    `srgb_oetf_three`, `aces_display_bytes`, `expected_ground_aces_display`
    (ground rig `ground_lighting` → exposure-1 ACES), `Line...`, plus
    `srgb_to_linear`/`byte_from_unit` reused from `ground.blood`.
  - Constants also used by app/tests: `SUN_DIST_FACTOR 0.97`,
    `SUN_DISC_SCALE 12.2`, `SUN_GLOW_SCALE 78`, `MOON_DIST_FACTOR 0.96`,
    `MOON_RADIUS_KM 1737.4`, `CORONA_SCALE 14`.
- `src/sky_hdr.blood`: `SkyGpu` struct + `sky_gpu_new`, `sky_hdr_slot()`,
  `sky_hdr_release(g, ground, window)`, `sky_hdr_pump(...) -> bool`:
  - lazily creates one `GpuContext`; sizes/recreates `Rgba16f` 4× MSAA
    `depth_readable` HDR target + `Srgba8` out + `PostChain` on viewport
    change; compiles dome `CustomShader` once; decodes/uploads `moon.jpg`
    (sRGB) + Moon mesh once; records `tex_ms`;
  - dirty key covers viewport, camera, observer/jd, sun alt/az, render Sun
    alt, coverage/total, daylight, terrain, OSM/horizon layer + revision,
    milky/lines/planets/comets layer bits, Moon distance (same key = cheap
    false);
  - order per frame: `ground_prepare` (uploads + shadow pass bound to hdr) →
    `begin_frame([0,0,0,1],1.0)` → dome → additive sky points → line mesh →
    Sun points → Moon mesh → `ground_draw_prepared` → `end_frame` →
    `PostChain.process(hdr, out, PostSettings.web_defaults())` (bloom 0.55 /
    0.8 / 0.85, exposure 1.0, `SceneAlpha`, ACES → Srgba8) → present `out` on
    slot raw 3 once;
  - records `last_points/stars/milky/bodies/sun/lines/line_tris/glare`,
    `bloom = true`, `moon_visible`, `frame_wall_ms`, `sky_gpu_ms`,
    `post_gpu_ms`, `ground_wall_ms`, `failed`, `image_ready` and the r_* key
    fields.
- `src/ground_gpu.blood`: `ground_forget(g)` (drops handles after a shared
  context is released), `ground_prepare(g, ctx, rt, ctx_gen, view, sun alt/az,
  render alt, coverage, daylight, terrain, osm_on, osm_rev, osm, horizon_on,
  horizon_rev, horizon)` and `ground_draw_prepared(g, ctx, rt, view, sun
  alt/az, render alt, coverage, daylight, terrain, osm_on, horizon_on)`
  (draws the existing ground layer stack into an already-open frame, no
  `begin_frame`/`end_frame`). `HDR_EMISSIVE_GAIN = 3.5` multiplies the window
  light emissive strength **only** in the HDR draw (push over the 0.85 bloom
  threshold); legacy `ground_pump` unchanged. New `GroundGpu.hdr_ctx_gen`
  triggers `ground_forget` on context generation change.
- Limits/deviations are recorded in `tests/fixtures/phase11/NOTES.md`
  (additive Sun realized as HDR point layers from radial stops; HDR window
  gain 3.5; flat-normal Moon sphere; no AO; gpu3d round sprites instead of
  per-fragment web point shaders; stars/Milky Way share the existing count
  budgets).

Tests: `tests/ph7_sky_tests.blood` (12 tests) with independent reference
fixtures `tests/fixtures/phase11/reference.json` (generated by
`gen_reference.py`): ACES/OETF 36 cases ≤1/255, ground rig through ACES 9
cases ≤1/255, dome `CustomShader` 8 cases × 9 samples within ±2/255, builder
formulas, synthetic Sun bloom energy +43,882 ring units, 4× vs 1× MSAA
coverage (>40 intermediate vs 0), app HDR/legacy switch parity + determinism,
phase11 capture hash/probe test. Captures/QA/bench: `tests/fixtures/phase11/`
7 captures + `qa_hdr.script` 20/20, `SKY_HDR_BENCH=1` numbers in `BENCH-VIEWS.md`).


## Source map / API

- `src/types.blood`: constants (`TAU`, `DEG`, `K_ROT = 0.0010227`) and all
  model structs: `GalaxyCatalog`, `GalaxyRecord`, `GalaxyModel`, `Counts`,
  `MilkyModel`, `MilkyParams`, `MilkyLook`, `MilkyView`, `LabelDef`,
  `ParamRow`, `MeasuredRow`, `AdoptedRow`.
- `src/parse.blood`: `parse_galaxies_json(text) -> GalaxyCatalog`,
  `parse_milkyway_json(text) -> MilkyModel`; `GalaxyCatalog.find(id)`,
  `index_of(id)`. HTML entities in display text are decoded; `opt_field`
  defaults handle null `short`/bar/companion.
- `src/sample.blood`: deterministic sampling port of `galaxies-engine.js`
  (`buildBulge…buildCompanion`) and `milky-way.html` (`COUNTS/P/ARMS…`):
  - `build_galaxy_points(rec) -> PointSet`
  - `build_milky_points(model) -> PointSet`
  - `PointSet { stars, dust, extras, total, checksum, labels: Vec<LabelWorld> }`
  - `CloudData { positions (3n), colors (4n), sizes (n), alphas (n), count }`
  - Same seed → identical buffers/checksum; galaxy totals match each
    record's `counts` (184,100–280,350; m51 includes 5,200 companion points
    in `stars`); Milky Way = 296,900 stars + 24,000 dust (total 320,900) +
    286 guide extras (Sun orbit ring 257, spoke 24, Sun core 1, 4 glow
    points; not counted in `total`).
  - Wave 5a.1 tuning (gpu3d v0.2 round soft sprites): `STAR_GAIN = 0.25`,
    `STAR_SIZE_SCALE = 0.55`, `STAR_MAX_PX = 5.2`, `DUST_GAIN = 0.16`,
    `DUST_MAX_ALPHA = 0.22`, `DUST_SIZE_SCALE = 0.62`; dust lanes use a
    continuous log-spiral phase (`galaxy_dust_theta`/`mw_dust_theta`) with
    near-core fade (`dust_core_weight`) so no radial wedge forms below the
    arm anchor radius; Milky Way bar stars get ×1.35 brightness and the
    Central bar label anchor is 0.90× on the same 27° axis (r=2.79 kpc,
    mid-spine of the 5 kpc half-length bar).
- `src/bake.blood`: CPU port of the web `bakeFrag`/`bakeGlow` density-wave
  diffuse emission + dust transmittance:
  - `bake_galaxy(rec, size) -> BakedTextures`
  - `bake_milky(model, size) -> BakedTextures`
  - `BakedTextures { size, emission: Vec<u8>, veil: Vec<u8> }` (RGBA8 sRGB
    row-major; emission includes the dark background; veil is straight alpha)
  - `bg_linear()`, `aces_tonemap(x)`, `arm_ridge_open` helpers.
  - Tuned gains: `EMIT_GAIN = 0.93`, `BULGE_EMIT_GAIN = 0.85`,
    `CORE_EMIT_GAIN = 0.65`, `BAR_EMIT_GAIN = 1.45`, `ARM_EMIT_GAIN = 1.12`,
    `VEIL_GAIN = 0.62`, `VEIL_MAX_ALPHA = 0.55`; dust-lane ridges use
    `arm_ridge_open` and fade below the arm anchor radius.
- `src/pose.blood`: pure camera/orbit/projection/HUD math:
  - `Pose { yaw_deg, pitch_deg, dist, roll_rad, fov_deg }` (`fov = 42°`,
    near 0.05, far 2400)
  - `pose_for_galaxy(rec, preset)` (0 observed = 90°−inclination with PA roll,
    1 face = inc 0.01°, 2 edge = inc 88.5°, 3 close = dist × close_factor)
  - `pose_for_milky(model, preset)` (0 oblique, 1 face, 2 edge, 3 sun from
    `views`)
  - `pose_from_eye`, `orbit_apply` (pitch clamp [-87.3°, 90°]), `wheel_apply`
    (exp(dy·0.0012), clamp [-2400, 2400] input; dist clamp 0.8–220 galaxies /
    1.6–135 Milky Way), `camera_for_pose(pose, aspect)`
  - `project_labels(labels, cam, w, h, declutter) -> Vec<ScreenLabel>`
    (behind-camera/far/margin cull, priority declutter 62×26 px; `ScreenLabel`
    carries `left` for pill placement)
  - `scale_bar(dist, height_px) -> ScaleBar {best_kpc, width_px, ly}`
    (NICE ladder 0.2…40, target 150 px, cap 190 px, ly = kpc × 3261.56),
    `group_digits(n)`, `fixed1(x)`.
- `src/scene.blood`: thin `gpu3d` upload/draw using `GpuMetal`:
  - `upload_scene(ctx, pts, baked, plane_half, dust_scale) -> SceneHandles`
    (star/dust/extra point clouds, coplanar plane mesh, emission + veil
    textures; all RGBA8 sRGB)
  - `draw_scene(rt, sc, pose)` — `begin_frame(scene_bg())` → opaque baked
    emission plane → additive stars → normal-alpha veil quad → additive dust
    points → `end_frame`; `free_scene(ctx, sc)` releases every handle.
  - `scene_bg()` returns the linear background.

## Consumer contract (see `sky.views`)

`sky.gpu` never presents to a window. The host owns `GpuContext` +
`RenderTarget(1098, 828)`, calls `upload_scene`/`draw_scene`, and presents
the target through `gpu3d.present_to_window(ctx, rt, window,
ui.ExternalSlot{raw:1}, false)` before invalidating/stepping the scene. Root
`provide` must include `gpu3d.GpuMetal` (plus `ui.WindowHost` and
`ui.MacUnsafeHost` when presenting), and the package needs `allow_ffi: true`
with `ffi.symbols: ["gpu3d_*"]`.

## Limits / known gpu3d notes

- gpu3d v0.2 has round soft additive point sprites (`1 - smoothstep(0.55,1.0,r)`)
  but no custom/HDR shaders, bloom, mipmaps or per-point softness: this
  package scales web star sizes by `STAR_SIZE_SCALE = 0.55` (cap 5.2 px) and
  gains star/dust alpha via `STAR_GAIN = 0.25` / `DUST_GAIN = 0.16`
  (max dust alpha 0.22); the glow is CPU-baked LDR RGBA8 at 512², and dust
  is dark normal-over rather than multiplicative min-blend. Measured probes
  (tests/fixtures/phase7/NOTES.md): white-clip fraction ≤0.028% across all
  six captures, 48×48 core saturation ≤0.17%, isolated outer-star max bbox
  3×3 px, M31 face sparse `w>=4px` stars 32.1% → 0%.
- Sampling port audit (Wave 5a.1): RNG/expR/haloR/gauss/armWeight/pickArm/
  counts/rotation/pose are faithful to `galaxies-engine.js` and
  `milky-way.html` (web's dead bar-dust loop mirrored as absent). Deliberate
  deltas: continuous log-spiral dust lanes (web clamps arm phase at r0 →
  radial wedges), gpu3d-specific size/alpha/bake gains, Central bar label
  presentation anchor 0.90×. M31 face "rings" is the web model's own 11°
  pitch (arms wrap ≈333° over 5–15.5 kpc); Milky Way 4 arms (amps 1/0.32/1/
  0.32) and the 27° bar are visible.
- Bake uses `BAKE_SIZE = 512` (web 2048 HalfFloat) because CPU bake + no
  mipmaps; full record point counts are used.
- Epoch started as a T=0 snapshot in Wave 5a; Views Stage B animates it live
  (`spin_myr`/`playing`/`diff_on`, `showcase` spin models) and the footer copy
  reads `epoch T live (see readout)`. Rotation curve/pattern-speed math is
  ported and tested.
- Dev/build: `packages/sky.gpu/README.md` is the package contract; tests are
  `tests/p7_views_tests.blood`; bench in `BENCH-VIEWS.md`; evidence in
  `tests/fixtures/phase7/NOTES.md`.

## Wave 5b — Solar System card (v0.2.0)

- `src/solar_types.blood`: `SolarModel` (constants, `SolarView`, Sun/planets/
  Pluto `SolarBody` element pairs, `SolarMoon`, `SolarBelt`, bake specs,
  `SolarStarCfg`, `SolarBeltCfg`), `CometRecord`/`SolarComets`, `OrbitPos`,
  `BodyState`, `SolarPose`, `SolarPoints`, `CloudData`, `LabelWorld`.
- `src/solar_parse.blood`: `parse_solar_json`, `parse_solar_comets_json`
  (`std.json.Cursor`), `comet_short_name`.
- `src/solar_math.blood`: `orbit_position`/`solve_kepler` (JPL Standish,
  rates from J2000), `orbit_world`/`ecl_to_world` (radial log compression),
  `body_radius`, `moon_orbit_radius`/`moon_radius_of`, `solar_body_state`,
  `solar_moon_state`, `solar_state_for`, `solar_system_states`,
  `solar_find_body`/`solar_find_moon`; `comet_rotate`/`comet_helio`
  (elliptic/parabolic/hyperbolic), `comet_period`, `comet_orbit_path`
  (480 pts, open arcs ≤260 au), `comet_path_world`; `build_solar_points`
  (9,000 stars + 14,000 asteroid + 7,000 Kuiper = 30,000), `build_comet_markers`;
  `solar_overview_pose` (web eye dir, dist ×1.15), `solar_outer_pose`,
  `solar_focus_pose`, `solar_orbit_apply`/`solar_wheel_apply`, `solar_camera`
  (45° fov, lens-shift 215 px right so the scene clears the 356 px panel),
  `solar_label_worlds` (10 bodies / 10 comet short names on the comets
  tab), `hex_rgb`/`srgb_linear`/`hex_linear`, `radial_u`, `Trng`; Kuiper
  belt points 1.2× size / 1.6× colour / 1.4× alpha (`SOLAR_KUIPER_*`).
- `src/solar_bake.blood`: `GridCache`/`grid_build`/`noise2`/`fbm` (mulberry32
  grid), `SurfaceRng`, `make_surface` (rock/pluto/mars/venus/gas/sun kinds +
  craters/bump), `make_clouds` (640×320), `make_sun_texture` (1024×512),
  `sun_glow_texture` (256²), `sun_corona_texture` (512²),
  `earth_atmo_texture` (256²), `bake_solar_in_use` (Pluto + 5 moon rocks;
  Luna photo), `baked_find`. All deterministic; halo textures pre-fade RGB
  by `alpha^(1/2.2)` for gpu3d Screen quads.
- `src/solar_scene.blood`: `sphere_mesh(sw,sh)` (three.js topology),
  `ring_mesh(inner,outer,seg)`, `ribbon_append` (4-sided dashed ribbons),
  `prefilter_box`, `prefilter_ring_x`, `prefilter_blur3`, `build_sky_backdrop`,
  `build_earth_night_lights`, `build_cloud_shadow`, `build_ring_tinted`,
  `load_solar_images(gpu_dir, model)` (decode 17 committed maps + bake in-use
  surfaces), `upload_solar(ctx, model, comets, images, jd) -> SolarHandles`
  (sphere, ring, dome, 4 orbit LOD meshes, 4×10 comet LOD meshes, 27 textures,
  stars/belts + 10 per-comet marker/halo point clouds), `draw_solar(rt, sc,
  model, pose, jd, tab, selected_des)` (prefiltered sky dome gain 7 →
  orbits → comet paths (open e≥1 gap ×1.7) → additive points (stars size
  scale 0.62/fade 0.78) → comet halos/markers (+ selected comet enlarged) →
  Sun Screen halos → Sun emissive sphere → lit planets (Saturn globe then
  its alpha ring, drawn after the globe so the near half passes in front and
  the far half is occluded) / Earth clouds/shadow/high/atmo → moons; Earth
  night lights use the gated 256×128 city mask; day-gated rim halo; halos
  skipped when a focused body occludes the Sun), `free_solar`.
- Wave 5b.1 polish constants/behaviour: sky dome is `build_sky_backdrop`
  (raw 2048×1024 JPEG box-averaged 8× + 3×3 blur → 256×128; removes the
  ~27 px JPEG-macroblock mosaic), `SOLAR_SKY_GAIN 7.0`, `SOLAR_STAR_SIZE_SCALE
  0.62`, `SOLAR_STAR_FADE 0.78`, `SOLAR_RING_TINT_SCALE 0.60`,
  `SOLAR_RING_OPACITY 0.80`, `SOLAR_NIGHT_STRENGTH 1.15`,
  `SOLAR_CLOUDS_OPACITY_SCALE 1.06`, `SOLAR_OPEN_COMET_GAP_SCALE 1.7`,
  `solar_earth_ambient() = [0.032,0.040,0.055]`, `solar_earth_sun_color() =
  [1.50,1.36,1.10]`; albedo/cloud maps prefiltered 4× at upload (512×256),
  ring strip 8× radially, night map gated to city lights; Earth atmo ring
  narrower and bluer (`earth_atmo_texture` w 0.036, peak 0.30).
- Limits: gpu3d v0.2 has no custom shaders/bloom/ACES/mipmaps/normal maps/
  lines and points have no depth test; gpu3d ties depth write to depth test
  so the Saturn ring writes depth after the globe; ring/planet shadows and
  terminator-gated night lights are not possible without custom shaders;
  Earth data maps (`earth_normal`, `earth_rough`, `earth_clouds_bump`) are
  uploaded but unused; orbits use 4 distance-LOD ribbons instead of 1 px
  lines; Wave 5b had a T=0 snapshot (Views Stage B made the solar epoch live).
- Tests: `tests/solar_tests.blood`; evidence: `tests/fixtures/phase8/NOTES.md`.

## Wave 5c — on-sky constellation ART runtime (`v0.3.0`, `src/art_gpu.blood`)

- `ART_SLOT_RAW = 2` (`art_slot() -> ui.ExternalSlot { raw: 2 }`; the view
  cards use raw 1), `ART_CACHE_MAX = 24` decoded/uploaded plate textures.
- `ArtGpu` (created empty by `art_gpu_new()`; `catalog: Vec<ArtPlate>`,
  `catalog_loaded`/`catalog_error`, `ctx`/`target`/`bound`, `textures` LRU,
  `image_ready`, counts `plate_count`/`quad_count`/`fast_count`/`grid_count`/
  `cell_count`, timing `decode_ms`/`upload_ms`/`geo_ms`/`wall_ms`/`gpu_ms`,
  `decoded_total`/`evicted_total`/`last_decoded`/`last_evicted`/`cache_hits`,
  and the last-frame dirty key `r_*`). `cache_len(g)` exposes cache size.
- `art_load_catalog(g, text)` parses `art.json` via `sky.scene.parse_art_json`
  (once, lazily; failure sets `catalog_error` without crashing).
- `art_pump(g, art_dir, on, view, lat_deg, lon_deg, jd, sun_alt_deg, coverage,
  daylight, window) -> bool`:
  - `on == false` → `art_release` (unbind slot, free every texture, release
    target, drop context; returns true only if anything was live; no GPU, no
    decode, no art.json read — default off never allocates).
  - `on == true` → dirty-key check (view/look/JD/sun/coverage/daylight/size/
    catalog length + ready/bound); unchanged → cheap false no-op. Otherwise
    `sky.scene.art_layer` → decode (`imaging.decode_any`) + upload each
    visible plate not cached (cache hit bumps LRU stamp) → LRU trim toward
    `ART_CACHE_MAX` (never evicting textures in use by the current frame) →
    clear the RGBA8 sRGB target transparent, draw each `ArtQuad` with
    `RenderTarget.draw_textured_quad_corners(tex, corners, opts)` where
    `opts.blend = .Screen`, `opts.alpha = layer alpha`, `opts.uv = cell UV
    rect` → present once via `gpu3d.present_to_window(ctx, window, rt,
    art_slot(), true)` (premultiplied = true) → record counts/timings → true.
- The target preserves RGBA (gpu3d RGBA8Unorm_sRGB target); Screen in gpu3d
  v0.3.0 premultiplies source RGB by texture alpha × opacity and accumulates
  alpha `a + dst.a*(1-a)`, so transparent-cleared accumulation composites over
  the sky exactly like the web canvas overlay when pkg/ui blits the external
  slot with `premultiplied = true`.
- Tests: `tests/art_tests.blood` (pump night/Orion/day, lazy decode counts,
  LRU cap + eviction, no-op, release-on-off, plus pure geometry/capture
  tests); bench `SKY_ART_BENCH=1` (`BENCH-VIEWS.md`, phase9 NOTES); evidence
  `tests/fixtures/phase9/NOTES.md`.
- Wave 5c uses gpu3d v0.3.0: `QuadBlend.Screen` premultiplied fix also
  improves this package's solar halo quads (`draw_halo_quad` in
  `solar_scene.blood`); Phase-8 captures were regenerated accordingly.


## Wave 6b — enhanced ground pass (`v0.5.0`, `src/ground.blood` + `src/ground_gpu.blood`)

Pure ports (`ground.blood`, deterministic, no services):

- Textures: `ground_texture()` (256², web periodic 3-octave noise cells
  6/18/54, `v=32+n*30`, RGB 0.94/0.97/0.82; uploaded RAW-LINEAR
  `srgb = false` — the web `CanvasTexture` has no `colorSpace` (three r160
  `NoColorSpace`), so bytes/255 are the linear albedo: byte mean
  43.79/45.19/38.20, raw-linear mean 0.171726/0.177197/0.149802, not the
  sRGB-decoded 0.025150/0.026633/0.019693), `gradient_texture(low, high)`
  (1×256). Wave 8 Phase 3a removed the hand-rolled `facade_texture()` /
  `window_lights_texture()` pair and `osm_tints_linear()`; building surfaces
  now come from the `facade` library (below).
- `ground_lighting(render_sun_alt_deg, coverage) -> GroundLight` (v0.6.0: the
  web physical three-light rig reproduced literally; Three.js
  `MeshStandardMaterial` divides diffuse by π, so every light colour is
  pre-scaled by `LIGHT_INV_PI = 1/π` on the CPU for gpu3d's no-/π shader):
  - sun `hex_linear(#fff4e0) × 2.4 × (1-cov·0.94) × clamp(day_amt·1.6,0,1) / π`
  - ambient `hex_linear(#223044) × (0.10 + 0.38·(1-day_amt)) / π`
  - hemisphere colours are the web's LINEAR `hz = GroundSpec.horizon_rgb`
    (`hzR = (0.012 + 0.588·day_amt)·dim`, etc.): sky `hz × 2.4·day_amt·dim / π`,
    ground `hz·(0.55,0.55,0.50) × 2.4·day_amt·dim / π`
  - `fog_colour = hz × 0.95` (web `uHaze`, linear, OSM-only aerial fade)
  - `ground_tint = (0.86, 0.92, 0.78) × gk` LINEAR, `gk = 0.10 + 0.90·day_amt·dim`
  - `road_tint = (0.105, 0.110, 0.118) × k` LINEAR, `k = 0.12 + 0.88·day_amt·dim`
  - `emissive_strength = clamp((1-day_amt)·1.5,0,1)·0.55`
  - palette tint accessors `osm_tints_linear` (6 web TINTS), `foliage_linear`
    (`#4d6140`), `block_linear` (`#3d444d`, web value restored in 6b.3)
  - `lit_display_rgb(light, tint, albedo_linear, ndl, ny, sun_visible)` — pure
    reference mirror of the gpu3d fragment shader + sRGB encode (no ACES) used
    by tests with the raw-linear ground mean: day 13:00 ground mean texel
    (116,123,105), shadowed (74,85,78); day 09:00 lit (103,111,96), shadow
    (74,85,78); road (99,102,105) / (88,92,97); wall fill (68,77,86) vs shade
    (52,63,74); dusk (3,4,4); night (0,0,0).
  - shadow config helpers `shadow_active(sun_alt_deg, daylight)` (daylight and
    alt > `SHADOW_MIN_SUN_ALT_DEG` 0.5°) and `shadow_config(sun_dir) ->
    gpu3d.ShadowConfig` (shadow camera: ortho ±280 m, eye 1000 m toward the
    Sun, near 1, far 1600, 4096², `bias -0.0004`, `normal_bias 0.06`,
    `slope_bias 0.00035`; re-render threshold `SHADOW_SUN_MOVE_DEG` 0.02°).
  - Removed in 6b.3: `SUN_GAIN`/`HEMI_GAIN`/`AMBIENT_GAIN` exposure calibration,
    `GROUND_TINT_GAIN`/`GROUND_TEX_MEAN_LINEAR`/`GROUND_TEX_CONTRAST`,
    `ground_texture_soft()`, `GroundLight.ground_tint_lit`/`ground_fog_colour`,
    `GROUND_FOG_*`/`GROUND_HORIZON_DARKEN`, `ROAD_NIGHT_FACTOR`.
- Geometry builders returning `MeshBuf` (`positions/normals/uvs/indices`):
  `build_ground_disc` (96 tris, radius 1400 m, y −1.6, UV 90 repeats across
  diameter), `build_ridge_ring` (240-sample ring → 480 tris with v 0/1),
  `structures_layout` (web LCG seed 20260101: 26 trees + 6 blocks),
  `build_tree_mesh` (364 tris), `build_block_mesh` (72 tris),
  `build_osm_ground(geo, kinds: [OsmBuildingHint]) -> OsmGround` (Wave 8
  facade v0.3.0 buildings grouped as `upper`/`front`/`roofs`/`pitched`/
  `extras` meshes with `facade.add_building`; `OsmStyleInfo` records style,
  variant, wear, building count and per-style tris; roads normal-up; see the
  Wave 8 section at the end), `build_horizon_mesh` (DEM curtain, v elevation
  fraction). `camera_for_view`, `sun_dir_world` give the gpu3d camera/sun.

Runtime (`ground_gpu.blood`):

- `GROUND_SLOT_RAW = 3`, `ground_slot() -> ui.ExternalSlot`.
- `GroundGpu` (created empty by `ground_gpu_new()`; `ctx/target/bound`,
  `image_ready`, `failed`, base textures/meshes, gradient textures keyed by
  `(render_sun_alt, coverage)`, facade style GPU sets/`facade_groups` cache
  keyed by `osm_rev` (+ kinds), horizon mesh cache keyed by `horizon_rev`,
  counts `ground_tris/ridge_tris/tree_tris/block_tris/building_count/
  wall_tris/roof_tris/pitched_tris/extra_tris/road_tris/horizon_tris/
  tree_count/block_count/styles_used/facade_tex_bytes/tris_last`, timings
  `tex_ms/build_ms/osm_build_ms/wall_ms/gpu_ms`, shadow state `shadow_map/
  shadow_valid/shadow_enabled/shadow_sun_alt/shadow_sun_az/shadow_terrain/
  shadow_osm/shadow_osm_rev/shadow_gpu_ms`, last dirty key `r_*`).
- `ground_pump(g, window, view, sun_alt_deg, sun_az_deg, render_sun_alt_deg,
  coverage, daylight, terrain, osm_on, osm_rev, osm: Option<osmgeo.Geometry>,
  osm_kinds: [OsmBuildingHint], horizon_on, horizon_rev,
  horizon: Option<dem.Mesh>) -> bool`: same key →
  cheap false no-op; rebuilds base/OSM/horizon only when data revisions change
  (release old meshes first); target cleared transparent each frame; draws
  shadow pass (`ensure_shadow`, only while `shadow_active`: casters = trees +
  blocks when terrain and the OSM building meshes when osm_on; map recreated
  when the Sun moved > 0.02°, depth pass re-run when casters changed, else
  cached and re-bound) → main frame: ground (raw web ground texture uploaded
  RAW-LINEAR `srgb = false` + repeat, linear `(0.86,0.92,0.78)*gk` tint, lit
  at EVERY phase by sun + ambient + hemisphere, `receive_shadow = shadows_on`,
  no fog) → ridges
  (unlit gradients, no fog) → trees/blocks (sun + ambient + `gpu3d.Hemi`, no
  fog) → roads (linear `(0.105,0.110,0.118)*k` tint, sun + ambient + hemi,
  pre-light fog) → OSM facade groups (lazily uploaded per-style wall albedo +
  wall_lights emissive, storefront albedo + lights, roof/pitched tiles ×
  `roof_tone`, slot-tinted extras; sun + ambient + hemi, pre-light fog 35..520
  m toward `hz*0.95`, AO + shadows included) → horizon (gradient +
  gentle haze) with depth; presents once via `present_to_window(..., true)`.
  `ground_release(g, window) -> bool` unbinds/frees everything (including the
  shadow map).
- Tests: `tests/ground_tests.blood` (15 tests: pure texture/lighting/
  structures/geometry/OSM + literal-rig 1/π formulas + expected day/dusk/night
  display sRGB from the raw-linear ground mean (day (116,123,105), shadow
  (74,85,78), dusk (3,4,4), night (0,0,0)) + raw texture contrast + shadow
  helpers (gating + light-NDC mapping) + GPU probes for layers, depth
  ordering, roads, night window lights, release, synthetic box cast shadow +
  sun-off/dusk gating, app pump/legacy, build_sky_frame, phase10 captures
  incl. the shadow capture probe). Look decisions/deviations: see
  `tests/fixtures/phase10/NOTES.md` (literal web rig with 1/π; raw-linear
  ground texture upload `srgb = false` matching the web `NoColorSpace`
  `CanvasTexture`; ground/shadows/roads/buildings all from web formulas — no
  invented gains; OSM-only pre-light fog 35..520 m; ground/ridges/structures
  no fog; roofs sample the plain wall texel; LDR sRGB8 without ACES; single
  directional shadow map (no soft-area lights/cascades/AO), fixed 3×3 PCF,
  slope-scaled bias; no MSAA/mips; 1× target).

## Wave 8 Phase 3a.1 — vision-review fixes + baked facade tiles (`v0.10.0`, facade v0.3.1)

- **Baked facade tiles (startup hitch fixed):** `facade.main -- --tiles-dir
  data/assets/facade_tiles` bakes the 42 default tiles (6 styles × wall
  1024², wall_lights 512², storefront + storefront_lights 256×128, roof and
  roof_pitched 256², gable 512×256) with `manifest.tsv` + `NOTES.md`; the app
  decodes those PNGs through `sky.gpu.load_rgba_png` (std `imaging` decode)
  in `ground_prepare` (`facade_tiles_dir`, counters `facade_tiles_png = 42`)
  instead of generating 34.5 MiB at runtime. Ground bench first frame
  541.9 → **105–110 ms** (decode+upload 6.0–6.3 ms, osm_build 74–76 ms);
  steady unchanged (day 1.6–2.5 ms wall, night 1.1–1.7 ms). Production
  default: main sets `facade_tiles_dir` to `${assets_dir}/facade_tiles`;
  missing dir falls back to runtime generation (tests/other variants).
- **facade v0.3.1 pin:** gable-end masonry tile + `OSM_GROUP_GABLE` groups
  (`CityMesh.gables`, 512×256 wall-base crop, metre UVs, `gable_tris`);
  `SLOT_PLINTH = 16` concrete `#6b6a66` pavement plinth (`EXTRA_SLOTS = 17`);
  `default_variant_wear(style)` pins the shipped baked variant/wear. Texture
  bytes per style 6,553,600 (7 tiles); six styles = 39,321,600 B (37.5 MiB).
  Counts: phase-3 112 wall + 18 roof + 4 gable + 26,071 extras (was 26,075,
  gable tris moved out of extras); phase-13 400 wall + 70 roof + 20 gable +
  59,148 extras (`ground_tris` unchanged 29145 / 61146).
- **Cast shadows:** `SKY_SHADOWS=off` hook (`ground_gpu.shadows_off`) for A/B;
  OSM day captures moved to 16:00 CDT (JD 2461213.375, Sun alt 47.1° az
  259.6°) so cast shadows read on the ground; `city_day.png` also uses
  `SKY_CAPTURE_PITCH=16 SKY_CAPTURE_FOV=62`. Measured shadow delta on
  `city_day`: 53,253 px darker, max Δ 56.4 luma, ground band rows 845..857
  mean 98.2 vs 112.7 shadows-off (÷0.871); probe in `tests/phase3a1_tests.blood`.
- **Twilight ground ambient floor:** `ground_floor(day_amt)` returns
  `GROUND_FLOOR_RGB` (linear 0.90/0.95/0.87) at day_amt 0 and 0 at day_amt 1;
  `GroundLight.floor` is added to `o.ambient` in the ground + both road draw
  paths. Night ground ~(12,15,8) luma 14, dusk ~(39,44,32) luma 42 (was
  ACES-toe black); day unchanged (floor 0 by day).
- **Constellation lines:** `line_colour_hdr_linear(alpha)` pre-compensates
  the web 0x5d7fa6 linear colour by `LINE_HDR_COMP_R/G/B = 0.886/0.675/0.513`
  when opacity ≥ 0.05 so the linear blend + ACES matches the web's
  tone-map-then-sRGB-alpha result (night line-only (42,58,75), was (47,79,115));
  day opacity 0.021 is ungated → day byte-identical. Night sky line energy
  (rows 100..480) 184,158 → 76,825 (−58%).
- **Facade HDR emissive gains:** `HDR_EMISSIVE_GAIN 3.0` with
  `HDR_FACADE_UPPER_MULT = 1.95` (effective 5.85: wall_lights peak 0.52 at
  3.0 crossed the 0.85 bloom threshold only when boosted) and
  `HDR_FACADE_FRONT_MULT = 0.80` (effective 2.4: storefront 0.86 pulled back
  under the threshold). Facade bloom pixels 0 → 178,709 dusk / 163,462 night,
  bloom energy 0 → 1.05M / 0.93M, halo ring 9,102 → 26,362 px at night; cores
  max R 248, 0 px ≥ 250; median warm core (231,209,172).
- **Tests/QA:** `tests/phase3a1_tests.blood` (6 tests: 42 baked PNGs equal
  generators byte-for-byte, shadow band probe, twilight floor + `ground_floor`
  gating, line compensation/energy, emissive gains/clipping/halo ring, gable +
  plinth capture probes); `ground_tests`/`ph7_sky_tests` updated for v0.3.1
  counts, 16:00 day OSM JD, emissive/halo bands and night ground floor;
  `qa_city.script` 25/25 (`ground_gable_tris 20`, `ground_tiles_png 42`),
  `qa_ground.script` 30/30; full suite **194/194**.
- **Regenerated captures:** phase2 `chicago_night.png`; phase3
  `chicago_osm_horizon.png`; phase4 `hud_night.png` + matrix dusk/night;
  phase6 `constellation_card.png`; phase9 `art_night/art_off/art_orion.png`;
  phase10 `enhanced_day_osm/enhanced_dusk_osm/enhanced_night/
  enhanced_night_osm/enhanced_shadows_osm/qa_ground_capture/
  qa_ground_night_plain.png`; phase11 `hdr_day_osm/hdr_dusk/hdr_night/
  hdr_night_osm.png`; phase12 `solar_1x.png`; phase13
  `city_{day,dusk,night,closeup}.png`. New hashes in the per-phase NOTES
  tables; day captures without OSM (`enhanced_day`, `hdr_day`,
  `chicago_day`, matrix day) are unchanged.

## Wave 8 Phase 3a — facade v0.3.0 procedural buildings (`v0.10.0`)

Wave 8 Phase 3a replaces the hand-rolled OSM wall/roof prisms, the single
256² grey window-grid `facade_texture()` / `window_lights_texture()` pair and
the 6-tint palette with **Plasma `facade` v0.3.0** generated buildings. Trees
(moved to Phase 3b) and the 6 stand-in boxes are intentionally unchanged.

- **Style policy** (`osm_building_style(kind_raw, h, footprint_area, seed)` in
  `ground.blood`, pure + tested): documented OSM `building` tag first, then
  height/footprint bands — `civic|school|museum|church|cathedral|library|hall`
  → `facade.STYLE_CIVIC`; `warehouse|industrial|garage|shed|depot` →
  `STYLE_WAREHOUSE`; `house|residential|apartments|dwelling` → brick ≤ 8 m,
  `pick` brick/render 8–20 m (seed parity), render > 20 m;
  `commercial|office|retail|hotel` → glass ≥ `OSM_TALL_GLASS_H_M` (45 m) else
  grid; unknown/`yes` → glass ≥ 45 m, grid ≥ `OSM_MID_GRID_H_M` (18 m),
  warehouse for ≤ 6 m & ≥ `OSM_LARGE_FOOTPRINT_M2` (400 m²), render above
  `OSM_LOW_RENDER_H_M` (8 m), else brick. Tags are matched lowercase
  (`ascii_lower`); subsystem string tokens are ignored.
- **Records + seed**: `OsmBuildingRec { id, x, z, w, d, h, seed }` from
  `osm_building_records(verts, tris)` (axis-aligned footprint bounds + height);
  `seed = osm_building_seed(id)` mixes `osmgeo.hash32(id)` (deterministic per
  way id, independent of iteration order).
- **Groups**: `facade.city_mesh_new()` + `facade.add_building(mut cm, spec)`
  per building (spec from `facade.building_spec(x, z, w, d, h, style, variant,
  seed)`); one `OsmFacadeGroup` per non-empty batch — `OSM_GROUP_UPPER` /
  `_FRONT` / `_ROOF` / `_PITCHED` per used style and `_EXTRA` per used
  `facade.extra_tint(slot)` slot (16 slots, flat tint, drawn without a style
  lookup). Per-style variant/wear come from
  `facade.pick_variant_wear(style, osm_building_seed(min way id of that
  style))`, so the choice is deterministic, scene-stable when higher ids are
  added, and all buildings of a style share one uploaded `TexSet` (the 6-style
  texture budget). Style seeds are documented per fixture in the phase-3/13
  NOTES.
- **Uploads**: `upload_facade_style` lazily uploads the six
  `facade.facade_texture_set_wear(style, variant, wear)` tiles per used style —
  wall 1024² sRGB, wall_lights 512², storefront 256×128 + lights, roof 256²,
  roof_pitched 256² — all `srgb = true`, repeat-wrapped. Exact bytes: a style
  set is 6,029,312 B; phase-3 and phase-13 fixtures use all six = 36,175,872 B
  (34.5 MiB, `ground_facade_bytes`); a scene using one style uploads only
  6,029,312 B. Ground disc texture stays raw-linear. `ensure_osm` releases the
  previous style textures + groups before rebuilding; `ground_release` /
  `ground_forget` free them too.
- **Rendering**: group → material mapping in `draw_facade_groups` — upper walls
  albedo `wall` + emissive `wall_lights`; storefronts albedo `storefront` +
  emissive `storefront_lights`; flat roofs `roof`; pitched roofs
  `roof_pitched`; both roofs tinted by `facade.style_spec(style).roof_tone`
  (roof PNGs are luminance maps × tone); extras tinted by
  `facade.extra_tint(slot)`. `cull_back = false`, `ao = ao`,
  `emissive_strength = light.emissive_strength * HDR_EMISSIVE_GAIN` (gain 3.0
  on the HDR path; 1.0 on the legacy RGBA8 path), same daylight gating
  (`clamp((1−day_amt)·1.5,0,1)·0.55`); shadows receive + cast (every group
  draws into the shadow map with `cast_shadow = true`, depth-tested; shadow
  map invalidates on `osm_rev`/`osm_kinds` change). Aerial fog stays
  `Fog.new_pre_light` 35..520 m toward `hz*0.95`.
- **Counts (phase-3 fixture, 7 buildings)**: 112 wall tris (7 × 4 faces × 2),
  18 flat+pitched roof tris (10 flat + 8 pitched: house G + garage D), 26,075
  extras tris, 8 road tris, 1,440 horizon tris; `ground_tris 29,145` (was
  3,010). Phase-13 25-building fixture: 400 wall, 70 roof (30 flat + 40
  pitched), 59,168 extras, 16 road tris, `ground_tris 61,146`.
- **API changes**: `ground_pump` and `sky_hdr_pump` gain `osm_kinds:
  [OsmBuildingHint]` after `osm`; `sky.data.OsmOutcome.Ready` gains `kinds:
  Vec<OsmBuildingKind>` parsed by `parse_building_kinds` (`sky.data.osm`).
  `GroundGpu` gains `facade_styles`, `facade_groups`, `pitched_tris`,
  `extra_tris`, `styles_used`, `facade_tex_bytes`, `osm_build_ms` and drops
  `facade_tex`/`windows_tex`/`osm_meshes`.
- **Bench (phase-3 fixture + horizon, release, 1280×880)**: ground bench first
  frame 540 ms = tex 6.0 + build 517 (facade tex gen/mesh build 511 ms one-time
  for 6 styles; previously 47.7 ms with 10-tri prisms); steady day 30 frames
  median wall 1.0 ms / GPU 0.5 ms, night 1.0 / 0.5 (was ~0.7–1.0 / 0.3 with
  3,010 tris); shadow pass 0.2 ms cached. Whole-scene HDR bench steady: day
  3.5 ms wall / 1.0 GPU (before 5.2 / 1.8), dusk 9.4 / 3.9 (before 9.4 / 4.5),
  night 8.1 / 2.6 (before 12.8 / 6.4); first frame 569–579 ms (previously
  33–50 ms) — dominated by the 511 ms facade tile generation/upload on first
  OSM enable. All steady frames remain well under the 16 ms gate.
- **Tests**: `tests/ground_tests.blood` — style policy & seed determinism,
  records/build/group/count assertions, lazy upload bytes (36,175,872 B for 6
  styles), extras without style lookup, AO/shadow/emissive gating, phase13
  fixture load (25 buildings, heights 5–80 m, footprints 8–40 × 6–28 m, six
  styles, counts, deterministic, capture hashes/sizes, no clipped pixels) and
  the phase10/phase13 QA scripts; `tests/ph7_sky_tests.blood` AO contact A/B
  probe rebuilt around house G; `tests/fixtures/phase13/NOTES.md` documents
  the synthetic city fixture and captures.
- **Known libraries/limits**: facade v0.3.0's own `docs/known-issues.md`
  (texture-first, flat slots, 66+ MiB for all variants; KI-7 roof luminance ×
  `roof_tone`). This phase uploads only the used style/variant/wear per style.
  gpu3d v0.10.0 recompiled its mesh shader: two captures with no OSM content
  (`phase11/hdr_eclipse.png`, `phase9/art_orion.png`) shifted by ≤4/255 and
  ≤1/255 on 224 and 2 pixels respectively; see the phase-9/11 NOTES.

## Wave 8 Phase 3a.2 — lighting/atmosphere calibration (no library bump)

App-side realism pass on the HDR ground/sky runtime (gpu3d v0.10.0, facade
v0.3.1 unchanged), fixing the orchestrator vision review of Phase 3a.1.

1. **Clear-afternoon day balance (KI-3a2-1 — deliberate deviation from the
   literal web parity rig).** The literal three-light rig rendered an overcast
   day (Sun a small share of ground luma, ambient+hemisphere dominating). At
   `day_amt > 0.2` (dusk `day_amt` 0.2 and night 0 are untouched) the day
   light is rebalanced: sun × `SUN_CLEAR_GAIN` 1.75, hemisphere ×
   `HEMI_CLEAR_SCALE` 0.45, ambient × `AMBIENT_CLEAR_SCALE` 0.40
   (`day_balance_weight`); warm sun `#fff4e0` preserved. Probes: ground
   sunlit:shaded linear ratio 3.39× at 16:00 (2.98× 09:00, 4.09× 13:00; was
   1.94×), pure 13:00 mean-texel display shadow/sunlit 0.50 (was 0.63),
   city_day shadowed ground pixels 50.1 vs 114.1 luma (0.44), hdr_day ground
   mean 130.6 luma (band 105–135; was 129.4), wall faces lit (65,71,76) vs
   shade (38,46,55), warm tint R/G 0.968 (was 0.938).
2. **Aerial-perspective ridge/horizon gradients.** `aerial_gradients` blends
   the GPU ridge/horizon meshes toward the rendered sky horizon
   (`sky_horizon_linear` = dome horizon formula + azimuth-averaged dusk glow
   ×0.22): far ring top 0.86× sky desaturated 30 %, base fog-blended 70 %;
   near ring 0.64×; DEM horizon 0.74–0.90×; night lifted ×1.14. Targets are
   encoded to display bytes (`gradient_display` via `linear_to_srgb`) so
   sRGB decode → ACES reproduces them. Probes (hdr_day_osm / hdr_dusk /
   hdr_night, x640): far ridge minus horizon-sky luma +0.0 / −2.7 / +2.1;
   near ridge −15 / −21 / −3 (was −155 / −110 / −13); the dark navy stripe is
   gone.
3. **Night ground floor + storefront light-spill pools.** `ground_floor`
   adds `GROUND_FLOOR_NIGHT_BOOST` 0.80 at night only (dusk unchanged): night
   ground strip mean luma 27.9 (24–32 band; was 13.6), texture 23..32.
   `spill_texture()` 64×64 raw-linear RGBA warm gradient (`SPILL_COLOR_RGB`
   (1.0,0.50,0.20)) drawn per `OsmSpill` (depth 4.2 m, half-width +1.0 m) with
   premultiplied Screen blend, gated by `light.lit` (zero at day → no draw).
   Draw order: extras/plinth → spill → other facade groups. `SKY_SPILL=off`
   probe switch. A/B: dusk/night ≈4,000 changed px, mean lift +17 luma, peak
   +50 at contact, 77 % warm-hued.
4. **Constellation lines.** `LINE_HDR_DIM_GAIN` 0.54 scales the HDR line
   emissive at dusk/night; `line_twilight_factor` adds a fade over Sun
   altitude 0..−12° (`LINE_TWILIGHT_EXTRA` 0.40; 1.0 at ≥0° and ≤−12°). Day
   path unchanged (`line_hdr_dim(alt≥0) == 1.0`, alpha 0.021). Probes:
   city_night rows 100–480 energy 34,797 / 2,613 px (down 54.7 % from 76,825 /
   4,765), hdr_dusk upper energy 12,150 vs 53,594 (down 77 %).
5. **Milky Way widened/softened.** 8,000 web points × 4 sprites: core ×5.5,
   halo ×12, broad halo ×170 (sampled every 8th point at 8× alpha, 1 px
   alpha-0 placeholders on others to preserve the 4-sprite count while keeping
   fill cost in the frame gate), grain 2.4–4.4 px; `MILKY_HDR_ALPHA_SCALE`
   0.00076, contrast blend 0.80, `MILKY_HDR_HALO2_ALPHA` 0.052. Dust rifts:
   separate normal-blend point cloud (`push_milky_dust`, 3 wavy lanes from
   `milky_dust_weight`, new `MilkySpec.gal_l_deg`/`gal_b_deg`; alpha 0.20,
   11 px). Probes (hdr_night rows 40–360, 21-col box): peak/base 1.72 (was
   8.6; ≤1.5–1.8 target), FWHM 209 px (was 84–88), ±100 px shoulders >25 %
   excess, band mean 11.5 luma, p99 24, >80 luma 0.09 %; hdr_night_osm 1.69.
   Stars untouched in their own cloud.
6. **Upper-window bloom.** `HDR_FACADE_UPPER_MULT` 1.95 → 2.90 (effective gain
   8.7; storefront 0.80/2.4). Probes: city_night upper-floor halo ring
   30,717 px / 782,806 energy (≤12 px Chebyshev; total 51,402 / 1,212,221;
   old upper row-span metric ≈19.5k / 374k), max R 250, clipped (any channel
   ≥250) 61 px = 0.005 % < 1.5 %, zero near-white cores; phase3 night_osm
   max R 248, 0 clipped.

**API (additive):** `MilkySpec` → `gal_l_deg`, `gal_b_deg`; `GroundLight` →
ridge/horizon gradient fields; `OsmGround.spills`; `GroundGpu.spill_tex` /
`spills` / `spills_off` (`SKY_SPILL=off`); new pure helpers/constants above;
`push_milky_points` → 4 sprites/point; `milky_dust_points`, `milky_hash_unit`,
`line_hdr_dim`, `line_twilight_factor`. `qa_hdr.script` sky_points dusk
10,222→13,328, night 8,697→11,303 (grain sprite).

**Bench** (release 1280×880, before → after): HDR first frame day 182.0→123 ms,
dusk 184.2→115, night 173.0→160 (run variance); steady day 6.0 ms/166 fps →
5.0/201, dusk 9.9/101 → 9.3/107, night 8.8/113 → 8.7/114; ground bench first
98.4→99.0 ms, steady day 1.6→1.6 ms (461 fps), night 1.2→1.1 ms (623 fps).
The halo2 1/8 sampling keeps dusk/night fill cost flat despite the ×170 halo.

**Known issues / deviations**
- **KI-3a2-1 (deviation):** the literal web physical rig was overcast; day-only
  balance above implements the user realism bar. Revert with
  `SUN_CLEAR_GAIN = HEMI_CLEAR_SCALE = AMBIENT_CLEAR_SCALE = 1`.
- **KI-3a2-2:** spill pools are ground-hugging screen-space quads (no glass
  reflection or AO from spill; foreshortened to ~8 px at 30 m / 1.6 m eye).
- **KI-3a2-3:** Milky Way halo2 is 1/8-subsampled; the band is deliberately
  low-contrast (subtle full-frame, reads broad/diffuse in crops); dust rifts
  are subtle darker lanes.
- **KI-3a2-4:** `city_night` shows occasional 1-LSB GPU variance between cold
  and warm store runs (pinned hash is one run; documented since Phase 13).
- **KI-3a2-5:** upper-window gain clips 61 pane-centre pixels (max R 250,
  0.005 % < 1.5 % cap) on city_night; 0 clipped on phase3 night_osm.


## Wave 8 Phase 3c — daylight Milky Way gate, night band rebuild, twilight extinction, dusk ridge (v0.11.0)

App-only look pass (no library changes).

- **Milky Way gate:** `MILKY_VIS_ALT_ZERO_DEG = -2.0`,
  `MILKY_VIS_ALT_FULL_DEG = -8.0`, `milky_visibility(render_sun_alt_deg)`
  (0 at ≥ −2°, cubic smoothstep to 1 at ≤ −8°). `push_milky_points_gated`,
  `milky_points_gated`, `push_milky_dust_gated`, `milky_dust_points_gated`
  multiply the band cloud, grain and dust alphas by the gate; the HDR runtime
  skips the band/dust clouds entirely at gate 0, so daylight has no Milky Way
  sprites (fixes the faint dust streaks at day). `push_milky_points` /
  `milky_points` / `push_milky_dust` / `milky_dust_points` keep the ungated
  behaviour (gate 1.0).
- **Night band rebuild:** 7 sprites per band point: core ×5.5,
  `MILKY_HDR_HALO_SCALE 20` alpha 0.095, new core **ridge** halo
  `MILKY_HDR_RIDGE_SCALE 50` sampled 1/2 at 2× alpha 0.215, broad halo2
  ×155 alpha 0.235 (1/16), outer halo3 ×320 alpha 0.038 (1/64), two grain
  sprites alpha 0.058 weighted `(0.12+0.88·exp(−b²/6²))·(0.5+0.5·bulge)`;
  `MILKY_HDR_ALPHA_SCALE 0.00063`, `MILKY_HDR_CONTRAST_BLEND 0.50`. Dust:
  3 gentle lanes on separate longitude arcs (l 95–175°, 185–265°, 30–110°),
  26 px soft sprites at alpha 0.032, rows ±1.4° (`MILKY_DUST_*`).
- **Twilight extinction:** `TWILIGHT_LUMA_LO 0.014`, `TWILIGHT_LUMA_HI
  0.055`, `dome_sky_luma(render_sun_alt, sun_az, coverage, alt, az)`,
  `twilight_extinction(luma)`, `twilight_extinction_at(...)` (1.0 in daylight
  and at sun alt ≤ −12°). `push_star_points_twilight` scales each star alpha
  by local extinction; `build_line_ribbons_twilight` returns
  `Vec<LineGroup>` (`band`, `bucket`, `mesh`) bucketed by altitude band ×
  `LINE_EXTINCT_BUCKETS = 8` luminance buckets (`line_group_alpha_scale(b) =
  b/8`, bucket 0 dropped). `LINE_HDR_DIM_GAIN 0.33 → 0.39`. The HDR runtime
  always uses the bucketed builder (day/night collapse to bucket 8 = old
  per-band meshes).
- **Dusk ridge:** `AERIAL_DUSK_AVG_FACING = 0.0` (ring-average horizon colour
  is the non-glow sky), `AERIAL_DUSK_FAR_TOP_GAIN 1.0`,
  `AERIAL_DUSK_NEAR_TOP_GAIN 0.97`, desaturation scaled ×0.25 between
  day_amt 0.35→0.25 so dusk ridges blend into the dusk sky (day unchanged).
- **Flora ground pass:** `FLORA_LOD_MID_M 90 → 240`; `FLORA_FOG_NEAR_M 150`,
  `FLORA_FOG_FAR_M 480` toward a capped green-grey foliage haze (post-light haze on bark,
  cards and far silhouettes); `far_slot_tint(slot)` lifts/desaturates far
  foliage slots toward hazy green-grey; `card_shade_tint_lifted(band)` lifts
  the leaf-card shade bands (band 0 ×1.49 … band 3 ×1.05) with
  `FLORA_CARD_HEMI_LIFT 1.35`; bark unchanged.

## Wave 9 Phase 2b — terrain chunks + gpu3d v0.12 material v2

Dependency pins: `gpu3d` v0.12.0 (roughness/specular/metallic/env_reflect/
translucency/normal_texture/normal_strength/alpha_to_coverage, `TextureOpts`/
`MipMode.Aniso8`, `EnvSky` + `GpuContext.set_env`, `InstanceBatch`), new
`terrain` v0.1.0 submodule (HeightParams/heightfield, 5-ring `chunk_meshes`,
`bake_chunk_material` + PNG encoders, `drape_road`, placement/density).
New `src/terrain_cfg.blood` (app params, settlement pad, road opts, base y);
`src/ground.blood` adds `build_road_texture`, `build_road_mesh`,
`terrain_chunk_to_mesh`, `env_sky_for`, `terrain_surface_y`, terrain-aware
`build_osm_ground_terrain`/`build_standin_ground_terrain`/
`build_flora_layout_terrain` (`TreeSite.y`). `ground_gpu.blood` uploads all
asset textures with `upload_rgba_mip` (Aniso8; terrain normals `srgb=false`),
draws the 5 chunks with material v2, sets `EnvSky` per frame, draws draped
roads with the road texture, draws tree cards with `alpha_to_coverage` +
`translucency = FLORA_CARD_TRANSLUCENCY (0.28)`, casts shadows from rings
0–3, includes terrain in the AO prepass, and keeps `GroundGpu` probe toggles
(`env_on`/`a2c_on`/`translucency_on`, read by `sky.app` `SKY_ENV`/`SKY_A2C`/
`SKY_TRANSLUCENCY`). Retired: ground disc, ridge rings, DEM horizon curtain
(`horizon_tris` stays 0; `horizon_built` stays false). Terrain build ~250 ms
first frame (10 PNG decode + 85 ms heightfield; `terrain_hf_ms`/
`terrain_build_ms` counters). Full evidence: `tests/fixtures/phase15/NOTES.md`
and each phase `NOTES.md` Wave 9 Phase 2b sections.


## Wave 9 Phase 3b — facade v0.4.1 adoption (variants, material v2, wall normals, Moon day gate)

**Pin:** `plasma/facade` v0.3.1 (`87a5bea`) → **v0.4.1** (`1d7882b`).

**Baked tiles (`data/assets/facade_tiles/`, 98 files = 96 PNGs + manifest + NOTES):**
baked by the app-side checker `tools/facade_bake` (`blood run --release
facade_bake.main -- --tiles-dir data/assets/facade_tiles`; mirrors
`facade.main --tiles-dir`, which bakes the 48 default-variant PNGs with the
same bytes for each primary variant). The app's uploaded set is the 6 styles ×
their 2-variant pair × 8 components (wall, wall_lights, storefront,
storefront_lights, roof, roof_pitched, gable, **wall_normal**) = **96 PNGs**,
16,687,836 B on disk; `manifest.tsv` (file, style, variant, wear, component,
w, h, bytes, sha256) + `NOTES.md`. Names:
`<style>_v<variant>_<component>.png`. Wall-normal PNGs are **linear**
(`0.5·n + 0.5`, mean R/G/B ≈ 128/127/229) and upload with `srgb = false`.
Sizes: 1024² wall (sRGB), 512² wall lights, 256×128 storefront/lights, 256²
roof/pitched, 512×256 gable, 512² wall normal (linear). Raw RGBA8 per set
**7,602,176 B**; 12 sets **91,226,112 B = 87.0 MiB** (mip chains ~×1.33 ≈
121.6 MB GPU). Phase3 fixture uploads 9 sets (68,419,584 B; 72 PNG decodes);
stand-ins 4 sets; a fully loaded city 12 sets.

**Variant policy (`sky.gpu`):** `facade_variant_pair(style)` = shipped default
variant + next variant (brick 0/1, render 1/2, glass 0/1, grid 1/2,
warehouse 3/0, civic 3/0); `facade_style_wear(style)` = style default wear;
`facade_building_variant(style, seed, idx)` =
`pair[facade.pick_variant_for_building(style, seed, idx) % 2]` (idx = building
ordinal within its style). Every style therefore gets mixed structural
variant families per building while uploading at most **2 variants per style
(12 TexSets, ≤ 87.0 MiB)** instead of all 4 (24 sets, 174.5 MiB). `OsmFacadeGroup`,
`FacadeGroupGpu`, `OsmStyleInfo`, `FacadeStyleGpu` carry `variant` and are
keyed/uploaded lazily per used (style, variant). New counter `GroundGpu.facade_sets`
(QA `ground_facade_sets`, e.g. 9 for phase3, 12 for phase13); `facade_tiles_png`
now counts actual decoded PNGs (72 / 96 when `facade_tiles_dir` is set, 0 on
the runtime-generator path).

**Material v2 per group (`sky.gpu.facade_group_material(style, kind)`, all wired in
`draw_facade_groups` via gpu3d v0.12 `MeshOpts`):**

| Group kind | roughness | specular | env_reflect | metallic | normal map |
| --- | --- | --- | --- | --- | --- |
| `OSM_GROUP_UPPER` masonry (5 styles) | `masonry_roughness` 0.72–0.88 | `masonry_specular` 0.05–0.12 | `masonry_env` 0.03–0.12 | 0 | `wall_normal` (linear, mip/Aniso8, wrap), strength **1.0** |
| `OSM_GROUP_UPPER` glass | `glass_roughness` 0.10 | `glass_specular` 0.95 | `glass_env` 0.85 | `glass_metallic` 0.50 | none |
| `OSM_GROUP_FRONT` (storefront strip) | `storefront_roughness` 0.10–0.18 | `glass_specular` | `storefront_env` 0.78–0.90 | glass style: `glass_metallic`, else 0 | none |
| `OSM_GROUP_ROOF` / `OSM_GROUP_PITCHED` | `roof_roughness` 0.80–0.91 | 0 | 0 | 0 | none |
| `OSM_GROUP_GABLE` | `masonry_roughness` | `masonry_specular` | `masonry_env` | 0 | none (wall-base crop in metre UVs) |
| `OSM_GROUP_EXTRA` (tint slots) | 0.75 | 0.05 | 0.03 | 0 | none |

`FACADE_NORMAL_STRENGTH = 1.0`, `EXTRA_ROUGHNESS/SPECULAR/ENV = 0.75/0.05/0.03`.
`SKY_NORMAL=off` is the normal-map A/B probe switch (`GroundGpu.normal_on`).
`GpuContext.set_env` stays on per frame, so glass upper/storefront reflections
are analytic sky gradient + Fresnel.
Probes (1280×880, phase13): normal A/B on `city_closeup` — full frame 188,199 px
changed > 2 luma (16.7 %, mean 2.46, max 124.1), brick front region 170..520 ×
300..620 30,435 / 112,000 px (27.2 %, mean 3.70, max 103.5); env A/B — closeup
260,050 px (23.1 %, mean 5.61, max 95.7), `city_day` glass tower x 400..640,
y 320..600 15,392 px (22.9 %, mean 8.64, max 95.8). No over-darkening: full
frame luma deltas +1.7 (day env) and clipping unchanged (city day/closeup/dusk/
night 0 px ≥ 250; max R 240..249).

**Emissive gains (facade v0.4.1 lights):** `HDR_FACADE_UPPER_MULT` 2.90 →
**2.40** (effective 7.2, `HDR_FACADE_FRONT_MULT` stays 0.80) because the
v0.4.1 wall_lights tile peaks at 246 (was 238) and bloom pushed R to 251 at
dusk/night. Stand-in facade buildings now use the same per-group multipliers
(`HDR_EMISSIVE_GAIN * HDR_FACADE_UPPER_MULT/FRONT_MULT`). At 2.40: phase3
dusk/night 77/70 px at R 250 (0.007 % < 1.5 %, max R 250); phase13 city 0 px
≥ 250 (max 249); phase11 note.

**Signage:** storefront `storefront_lights` now carries glyph-shaped lit
sign masks (v0.4.1 `sign_light_mask_probe.ok`, precision/recall ≥ 0.99, max
channel ≤ 236) and unique tenants per bay; hanging blade signs are now
lettered 3-glyph code bars (extras `SLOT_SIGN_WARM` board + `SLOT_METAL` bars,
no texture path needed). Verified in dusk/night captures (phase13 `city_dusk`
9,102 / `city_night` 8,999 warm-bright storefront px rows 500..700) and the
new street-level `phase13/city_signs.png` capture.

**Moon sub-resolution daytime gate (`sky.gpu.moon_render_visible`):** the
Moon sphere is lit through the ground-pass fill rig; at wide FOVs (78°) its
true 0.5° disc is only ~2.7 px radius and a quarter-phase Moon rendered as a
6-px charcoal dot (stray dark speck in `phase15/terrain_horizon.png` at
483..489 × 156..162). `MOON_DAY_MIN_RADIUS_PX = 6.0`: skip the Moon when
`render_sun_alt_deg > 0 && coverage <= 0 && moon.radius_px < 6.0`; zoomed views,
eclipse (coverage > 0), and dusk/night always draw it (`sky_hdr.blood` uses
the gate for `moon_visible`).

**Bench (Apple M4, release, phase3 env, 1280×880; before = Phase 2b.1):**

| Case | First frame ms (before → after) | Steady wall / GPU ms (before → after) |
| --- | --- | --- |
| HDR day | 367.0 → 444.6–468.0 (ground_build 325.8 → 395.3–412.8) | 4.1 / 1.4 → 4.5–5.3 / 1.6–2.0 |
| HDR dusk | 337.5 → 434.6–462.6 | 13.8 / 5.6 → 13.7–13.9 / 5.9 |
| HDR night | 347.0 → 444.2–457.1 | 11.5 / 4.2 → 11.7–12.1 / 4.4 |
| Ground first | 319.2 → 421.6–481.5 (build 296.8 → 399.0–425.7; OSM 47.3 → 82.8–84.3) | — |
| Ground steady day | — | 1.3 / 0.6 → 1.4–1.7 / 0.8–1.0 |
| Ground steady night | — | 1.0 / 0.5 → 1.2–1.3 / 0.7 |

Memory: facade tiles raw 39,321,600 → 68,419,584 B at 9 sets (phase3) /
91,226,112 B at 12 sets (phase13) (+~33 % mip chains), plus 5,940 more stand-in
facade tris and 16,308 more OSM extras tris in phase3.

**Tests:** `tests/phase3b_facade_tests.blood` (variant policy, material
mapping, linear normal map + baked parity, signage/lightbox/hanging sign
probes, committed capture probes incl. moon gate/sky speck); updated
`ground_tests.blood`, `phase3a1_tests.blood`, `phase3a2_tests.blood`,
`terrain_tests.blood`, `ph7_sky_tests.blood`.

**Limits (from facade v0.4.1):** KI-27 brick-scale closeup — 1024² wall tile
texel density (~15×6 texels per brick) + gpu3d TBN epsilon (~5 m view width)
keep sub-10 cm brick mortar relief soft in extreme closeups; gpu3d v0.12
supports scalar `roughness` only (no roughness texture), so material v2 is per
group/vertex-free scalar; interior mapping deferred (opaque glazing).

## Wave 9 Phase 4b — flora v0.5.1 adoption: instanced growth-model trees, ground cover, aprons, 3b residual fixes

**Pin:** `plasma/flora` **v0.5.1** (`e2a4e74`; was v0.4.0 `9c5d075`). Assets:
22 baked PNGs in `data/assets/flora_tiles/` (9 atlases + rock + 6 bark albedo +
6 bark normal; 14,549,110 B on disk, 47,448,064 B decoded) via
`blood run --release flora_bake.main -- --tiles-dir data/assets/flora_tiles`.

**`ground.blood`:** `flora_atlas_name` now covers all 9 atlases (+ `rock`);
`flora_instance_records(layout, ti, species, lod)` wraps
`flora.export_instance_records` and patches each record's translation y
(float index 13) to `GROUND_Y + site.y`; `flora_mesh_raw` keeps canonical
meshes at local y = 0; `build_flora_batch_v4` freezes the v0.4 per-tree recipe
(`build_flora_batch` delegates to it for tests / `SKY_FLORA=legacy4`);
`card_shade_tint_v5(band)` = `flora.card_shade_tint(band)` (v0.4
`card_shade_tint_lifted` kept for legacy4); `shift_storefront_bays` (whole-bay
per-face ground-floor U shift); `build_road_texture` 512² three-band
kerb/sidewalk/carriageway + `build_road_mesh` shoulder remap; `env_sky_for`
twilight reflection lift; `build_aprons` pavement ring wired into the
`OsmGround` builders (`pavement`, `pavement_tris`); `SUN_CLEAR_GAIN` 1.95.

**`ground_gpu.blood`:** new `FloraInstGpu { kind, species, lod, band, tex,
batch, tris, mesh }` draw groups + `flora_batches: Vec<gpu3d.InstanceBatch>` /
`flora_batch_counts`; constants `FLORA_ATLAS_SLOTS 11`, `FLORA_BARK_SLOTS 6`,
`FLORA_TREE_SPECIES 7`, `FLORA_LODS 3`; `ensure_flora_bark_normal` (512×1024
linear wrap mip Aniso8); `ensure_trees` builds `TreeInstances` →
per-(species, lod) batch + canonical bark + up-to-4 card bands, then
`ensure_cover`; `draw_flora_bark_inst` (per-species `flora_material`,
`normal_texture`, roughness/spec/env, translucency 0), `draw_flora_cards_inst`
(translucency from `flora_material`, roughness/spec/env, `card_shade_tint_v5`,
`alpha_test`/cutoff 0.5/`double_sided`, `alpha_to_coverage = a2c_on`,
`receive_shadow = foliage_receive_shadow`), `draw_ground_cover` (grass tufts:
`cull_back = false`, `double_sided = false` — keeps the up-biased normals
unflipped; `GRASS_TRANSLUCENCY 0.10`, `GRASS_HEMI_LIFT 1.20`,
`receive_shadow = false`; boulders opaque `ATLAS_ROCK`), `draw_pavement`
(concrete paver 128², roughness 0.90/spec 0.04/env 0.02). Shadow pass +
AO depth prepass handle instanced trees and cover (`draw_mesh_instanced` /
`draw_mesh_depth_instanced`). New env switches in `main.blood`:
`SKY_FLORA=legacy4`, `SKY_FOLIAGE_SHADOW=off`, `SKY_GROUND_COVER=off`,
`SKY_A2C=on`. Counters: `flora_inst`, `flora_batches`, `cover_tufts`,
`cover_rocks`, `cover_tris`, `cover_build_ms`, `pavement_tris`,
`pavement_tex`; QA expects `ground_tree_draws`, `ground_tree_batches`,
`ground_grass_tufts`, `ground_rocks`, `ground_cover_tris`,
`ground_pavement_tris`.

**`cover.blood` (new):** deterministic cover scatter (`COVER_SEED`, cell
0.58 m, near/mid/far densities 0.32/0.20/0.09, `COVER_DENSITY` ×
`flora.ground_density_at` patches × hash mask; road/building/tree/slope
gates; tuft scale 0.62–1.08, tint ramp 0.48–0.62 olive + 28 % dry) and
`build_aprons` (0.95 m ring, 8 tris/building) + `build_pavement_texture`.

**Counts (phase3 / phase13):** trees 138 / 137, tree tris 422,886 / 430,742,
draws 76 / 73, batches 21 / 19, tufts 654 / 658, rocks 11 / 12, cover tris
5,134 / 5,268, pavement tris 56 / 200, flora PNGs decoded 20, flora texture
bytes 42,205,184. Ground steady day 2.5 ms wall / 1.7 GPU (1x RT) and HDR
steady day 6.2 / 2.3 ms; phase13 2.2 / 1.5 ground, first frame 604.7 ms.

**Tests:** `tests/ground_tests.blood` (mip/linear bark normals, ground/rock
atlases, instanced groups, cover tris, lighting probes with sun 1.95),
`phase3b_tests.blood` (22-file flora manifest 45.3 MiB, v5 ramp, re-anchored
far-haze region), `phase3b_facade_tests` (normal strength 0.72, signs size),
`terrain_tests` (512² three-band road texture, phase15 counts),
`phase3a1/3a2` (front mult 0.42, sun 1.95), `ph7_sky_tests` (AO probe scan,
tris 442,798), `phase11/gen_reference.py` (sun 1.95 → `reference.json`
25d5617b…, 28,733 B). QA scripts: 48/48, 43/43, 32/32, 20/20.

## Wave 9 Phase 4b.1 — cover/tree/AO/perf/terrain tuning (2026-12-27)

- `GroundGpu.cover_tufts_on` (default false; `SKY_GROUND_COVER=tufts` probe):
  `build_ground_cover_opts(..., tufts_on)` builds ≤250 near-patch clumps
  (`COVER_TUFT_RADIUS_M 13`, cell 0.30 m, patch gate 0.56..0.72, accept 0.15,
  scale 0.50..0.78, olive tint 0.40–0.52), `receive_shadow = true`. Tufts off
  skips the ground atlas (19 vs 20 flora PNGs) and saves ~1.2 ms wall.
- `FLORA_CROWN_SPACING_K 1.02`, `tree_crown_radius` (max of per-seed and
  canonical×width_k ×1.10), `FLORA_SHADOW_TREE_RADIUS_M 150`; `site_clear`
  rejects overlapping crowns and crown/building overlaps; near belt skips the
  north corridor; shadow-only mid batches (`flora_shadow_batches`) limit casters.
- `facade_fill_for` dusk/night ambient lift; storefront albedo night-glass tint
  driven by `1−day_amt`; glass upper emissive ×0.70; AO radius 4.2 m / strength
  1.0, gated by `AO_MIN_SUN_ALT_DEG 0`, prepass near rings + near-LOD trees;
  tree cards/bark skip SSAO sampling.
- `app_terrain_ring_specs` / `app_terrain_chunks` / `app_terrain_tone_albedo` /
  `app_terrain_bake`: ring2 1024×256, ring3 2048×256 (32 rows), ring4 2048×256
  (36 rows, 512 segs) → 93,088 tris, 27,262,976 B; albedo contrast ×0.58;
  `TERRAIN_NORMAL_STRENGTH 0.65`, `detail_m 0.40`; ring2–4 tints; haze
  `lum*(0.50,0.56,0.68)` day → `(0.88,0.92,1.00)` dusk/night; fog 90..1200 m.
- Aprons 1.30 m, paver joints 0.065 / ×0.66.

## Wave 9 Phase 4c — storefront pane mask, shadow floor, road tone (2026-12-27)

- `storefront_pane_process` (uploaded 256×128 `storefront_lights` strip): 4
  sign-aligned bays × 2 cols × 2 rows = 16 pane cells, deterministic 9 dim
  (0.08–0.25) / 5 medium (0.40–0.70) / 2 bright (0.85–1.00) + vertical
  interior falloff (0.55 ceiling → 1.0 by 55 % → −12 % sill); sign band rows
  0..28 untouched. `HDR_FACADE_FRONT_MULT` 0.40, glass upper ×0.42,
  `HDR_FACADE_UPPER_MULT` 2.00; `HEMI_CLEAR_SCALE` 0.58,
  `AMBIENT_CLEAR_SCALE` 0.50; `build_road_texture` 512² 3-band kerb/
  sidewalk/carriageway.
- Tests: `tests/phase4c_tests.blood`; QA 43/43, 48/48, 32/32; bench steady day
  5.5/2.2, dusk 12.8/6.5, night 10.9/5.1; first frame 606/561/568 ms.

## Wave 9 Phase 5 — star/line altitude gate + upper-window clamp (2026-12-27)

- `sky_gpu.blood`: `STAR_VIS_ALT_START_DEG 0.0`, `STAR_VIS_ALT_FULL_DEG
  -11.0`, `star_visibility(render_sun_alt)`: 1.0 at ≥ 0° and ≤ −11°, cubic
  smoothstep between (0.309 at −4°, 0.913 at −9°). Multiplied into
  `push_star_points_twilight` star alphas and `line_hdr_dim` (lines = 0.39 ×
  `line_twilight_factor` × gate = 0.08595 at −4°); `milky_visibility` (3c,
  −2°..−8°) unchanged. Day (alt ≥ 0) and astronomical night (alt ≤ −11°)
  bit-identical — night captures at −71.4° unchanged.
- `ground_gpu.blood`: `WINDOW_LIGHTS_MAX 185`, `window_lights_clamp(rgba, w,
  h, cap)` (hue-preserving proportional RGB scale by `cap / max(r,g,b)` when
  the widest channel exceeds the cap; alpha kept), applied to decoded/
  generated `wall_lights` RGBA before `upload_rgba_mip` in both the
  baked-PNG and runtime branches of `upload_facade_style`;
  `HDR_FACADE_UPPER_MULT` 2.00 → **1.80** (effective gain 5.4).
  `storefront_lights` (sign lightboxes + pane mask) and all baked PNGs are
  untouched.
- Probes: `hdr_dusk` sky luma > 80 px 138 → 20, > 140 21 → 2; `hdr_dusk`
  right-sky line energy 48 px / 641; `hdr_night` unchanged (251 / 205 px,
  glint (248,248,247)). Hot window max R: `city_signs` 242 (740..980 ×
  300..420), `city_dusk`/`city_night` 240 (350..450 × 550..630); 0
  near-white px (min RGB ≥ 230) in all three; `city_signs` warm-bright rows
  300..700 8,002; `city_night` warm cores 3,446, upper halo 7,667 px (was
  30,717); all captures 0 px ≥ 250 (night global 248 = star glint);
  `hdr_night_osm` max warm R 242, halo 37,161 px / 5,225,920.
- Tests: `tests/phase5_tests.blood` (2 tests) → **222/222** (`--release`,
  fresh copy); QA unchanged (48/48, 20/20, 43/43, 32/32; full sweep 50/16/18/
  18/60/54/34/48/20/30/43/32); matrix 6/6 byte-identical; bench steady day
  5.4–5.7/2.1, dusk 13.7–14.0/7.0–7.1, night 11.2–11.4/5.1, first frame
  559–603/546–564/557–587 ms.

## Wave 9 integration summary — memory, assets, known limits

**Terrain / cover / facade / flora wired into the ground pass:**
- `terrain_cfg.blood` + `terrain` v0.2.0: seed-23 heightfield (1024², ±2500 m,
  settlement pad r ≤ 240 m ramp 460 m), app ring ladder via
  `app_terrain_ring_specs` (five rings, 93,088 tris, 5 chunks) from
  `data/assets/terrain_tiles/` (10 PNGs, **27,262,976 B** decoded, built by
  `tools/terrain_bake`), draped `terrain.drape_road` ribbons (lift 0.20 m,
  1.2 m shoulders, 8 m UV tile, 512² 3-band texture), terrain-seated trees
  (`TreeSite.y = height_at`, slope ≤ 0.18) and buildings (`terrain_base_y`),
  height-following storefront spill quads, post-light haze 90..1200 m.
- `cover.blood`: deterministic ground cover — boulders (11/12 from
  `flora.rock_mesh`, 110 tris), shrubs, paver aprons (1.30 m ring, 8 tris per
  building); grass tufts default OFF (`SKY_GROUND_COVER=tufts` opt-in probe,
  228 clumps; terrain atlas then loaded → 20 vs 19 flora PNGs).
- `facade` v0.4.1: per-building variant pairs (`facade_variant_pair`,
  capped at 2 variants/style = 12 sets), 96 baked PNGs
  (`tools/facade_bake`), 12 `FacadeStyleGpu` uploads in phase13 / 9 in
  phase3; `facade_group_material` per group (masonry with `wall_normal`
  strength 1.0, glass env, storefront, roofs, gables, extras 0.75/0.05/0.03);
  `storefront_pane_process`; `window_lights_clamp`; `shift_storefront_bays`;
  `moon_render_visible` day gate.
- `flora` v0.5.1: `TreeInstances` → per-(species, LOD) `InstanceBatch`es
  (112 trees / 72 draws / 20 batches phase3; 103 / 68 / 18 phase13), 22
  baked PNGs (`tools/flora_bake`), bark normal maps, `flora_material`
  per species, `card_shade_tint` v5 ramp, binary alpha cutoff default (A2C
  probe only), `FLORA_CROWN_SPACING_K 1.02`, shadow casters near LOD + mid
  trees within 150 m, AO prepass near rings + near-LOD trees.

**Memory table (decoded RGBA / upload):**

| Asset set | Files | Disk | Decoded | Notes |
|---|---:|---:|---:|---|
| `data/assets/facade_tiles` (12 sets phase13) | 96 PNGs | 16,687,836 B | **91,226,112 B (87.0 MiB)** | 8 components/set incl. 512² linear `wall_normal`; +~33 % mips (~121.6 MB GPU); phase3 9 sets = 68,419,584 B (65.3 MiB) |
| `data/assets/flora_tiles` (v0.5.1) | 22 PNGs | 14,549,110 B | **47,448,064 B (45.3 MiB)** | 9 atlases + rock + 6 bark albedo + 6 bark normal; 20 decoded after tufts off (19 without ground atlas) |
| `data/assets/terrain_tiles` (app ring ladder) | 10 PNGs | — | **27,262,976 B (26.0 MiB)** | 93,088 tris / 5 chunks; terrain v0.2.0 inner builder 64,416 tris / 22.5 MiB upload |
| **Total decoded ground assets** | 128 PNGs | — | **≈ 158 MiB** | before mip chains; runtime texture generation 0 ms (baked tiles decoded via `imaging`) |

**Known limits:**
- Realism is REVIEW-level in strict photo terms: card foliage (crown forms
  read as rounded masses, no branch architecture), analytic-gradient sky env
  only (no local building/ground reflections), gpu3d scalar `roughness` (no
  roughness texture), facade v0.4.1 uniform `storefront_lights` tiles (pane
  mask is a per-cell gain mask, no interior art), interior mapping deferred
  (spike failed quality gate), brick-scale normal limit KI-27 (1024² wall
  tile + TBN epsilon below ~5 m view width), distant ridge simplification,
  no wind animation, no street furniture/vehicles.
- A2C halftone on dense crowns (binary cutoff default; `SKY_A2C=on` probe);
  grass tufts read as pasted cutouts → default OFF.
- Procedural terrain is smooth rounded landforms with flat ground detail at
  grazing angles (no true erosion drainage); texture stretch on far lower
  slopes.
- Capture HUD overlay (`SKY_HUD=1`) and the bottom-left `OSM: …` status text
  in captures are intentional, not debug leftovers.
- gpu3d v0.12.0 API/layout notes: mesh uniform block 124 → 152 floats, AO
  slot 82 kept; struct literals must name every field (pin bumps surface at
  `blood check`); translucent cards are shadow-gated (no self-light); no
  TAA/SSAA (A2C rides 4× MSAA).

## Wave 10 Phase 5 — gpu3d v0.13.1 / facade v0.5.0 / terrain v0.3.0 (2026-12-27)

- **Pins**: `plasma/gpu3d` v0.13.1 (`93c7f1c`), `plasma/facade` v0.5.0
  (`e11121f`), `plasma/terrain` v0.3.0 (`28cf827`); flora stays v0.5.1.
- **Facade v0.5.0**: 12 sets × 12 components = 144 baked PNGs (`tools/facade_bake`);
  linear ORM maps (`orm`, `storefront_orm`, `roof_orm` + per-style 512² 2.4 m
  `detail_normal` tile) uploaded Aniso8/sRGB-off: 12×9,043,968 + 6×1,048,576 =
  **114,819,072 B (109.5 MiB)** base. Upper masonry binds ORM + `detail_normal`
  (`detail_scale` 5.0 ≈ 12 m tile / 2.4 m, strength 0.75), glass ORM, storefront
  ORM, roof ORM; `FACADE_ENV_BOOST = 2.8` on env_reflect (brick 0.47×, glass
  ~1.30). Deeper facade v0.5.0 lights flow through (brick lights peak 246; QA
  clip ≤ 2 px).
- **Env face-set (Decision 2)**: `apply_env` mode 2 (default) captures a 6-face
  128² sharp+rough atlas via `gpu3d.capture_env_faces` per 5° sun-altitude
  bucket + coverage (`env_bucket`, `ENV_FACE_PX`), re-captures on change, falls
  back to analytic `EnvSky` on `SKY_ENV=analytic` or capture failure;
  `env_faces_captures/ms/bucket` counters.
- **Analytic clouds (Decision 6)**: `DOME_MSL` 24 → 32 floats
  (`dome_uniforms_clouds`): `U[5].y` cloudsOn, `U[6]` (time, coverage, density,
  scale); day gate `smoothstep(0.05, 0.30, sunAltRad)` → byte-identical at
  dusk/night. `Layers.clouds` default **OFF** (Phase 6.1; opt-in `SKY_CLOUDS=on`
  / drawer CLOUDS toggle; stylised analytic layer — KI), `SKY_CLOUD_T/COVER/DENSITY`.
- **Dusk trim (0e)**: sky cloud/line build + uploaded handles cached in `SkyGpu`
  keyed on everything except look direction (`c_*`, camera-only moves reuse);
  Milky Way ×155/×320 halo sprites skipped below gate 0.6.
- **Terrain v0.3.0**: ring ladder mid 320×32 / far 512×48 = **105,376 tris**;
  per-chunk ORM (12,582,912 B) + 512² 32 m detail overlay (world UV, strength
  0.25) + aerial perspective (`Aerial`, `TERRAIN_AERIAL_DENSITY` 0.00055,
  horizon linear, height scale 900 m); upload 38,797,312 B / 16 PNGs; ORM
  recipe roughness 1.0, spec 0.04, env 0.03.
- **DEM (Decision 16)**: `sky.data.load_dem_grid_from_dir/load_dem_grid` →
  `terrain.DemGrid` → `app_terrain_heightfield_from_dem` (shifted to origin 0);
  pad flattening / relief boost removed; `terrain_building_base` pad_fit plinth
  skirt (`SLOT_PLINTH`, fill > 0.35 m). Golden CO fixture 16 tiles / Chicago 12.
- **Shadows**: `ShadowConfig.pcf = .Wide`; `SHADOW_HALF_EXTENT_M = 180`.
  `Ao.full_res` contact shadows wired opt-in `SKY_CONTACT=on` (0.5 m / 10
  samples / 0.35, day only) — default cut per plan cut order.
- **Status**: `status_terrain` shows `procedural terrain (no DEM)` only on
  procedural fallback (`SKY_TERRAIN_DEM=off`).
- Tests: `tests/phase10p5_tests.blood` (DEM vs fixture grid, Golden pad_fit,
  ORM/detail/cloud/env config, env face-set + upload flags, clouds day gate
  byte-identical dusk/night); suite 226/226 release.
