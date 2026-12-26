# sky.gpu — Galaxy Atlas, Milky Way and Solar System GPU scenes

Use when a Blood app wants the Wave 5a `gpu3d` scene builders and pure
sampling/camera/pose math for the Galaxy Atlas (ten galaxies) and Milky Way
view cards.

Status: **v0.2.0** (Wave 5b), Blood 0.0.19, macOS arm64. Depends on Plasma
`geom` v0.2.0, `gpu3d` v0.2.0 (`allow_ffi: true`), `imaging` (`allow_ffi: true`,
ImageIO decode; `ffi.symbols: ["gpu3d_*", "plasma_decode_*"]`; headless usage
also provides `gpu3d.GpuMetal` + `imaging.ImageIO`). No window, no app state,
no `pkg/ui` drawing.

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
- Epoch is a T=0 snapshot; rotation curve/pattern-speed math is ported and
  tested but there is no shader rotation animation.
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
  lines; T=0 snapshot.
- Tests: `tests/solar_tests.blood`; evidence: `tests/fixtures/phase8/NOTES.md`.
