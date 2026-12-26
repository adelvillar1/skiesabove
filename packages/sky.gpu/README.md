# sky.gpu — Galaxy Atlas and Milky Way GPU scenes

Use when a Blood app wants the Wave 5a `gpu3d` scene builders and pure
sampling/camera/pose math for the Galaxy Atlas (ten galaxies) and Milky Way
view cards.

Status: **v0.1.0** (Wave 5a), Blood 0.0.19, macOS arm64. Depends on Plasma
`geom` v0.2.0 and `gpu3d` v0.1.0 (`allow_ffi: true`, `ffi.symbols:
["gpu3d_*"]`; headless usage also provides `gpu3d.GpuMetal`). No window, no
app state, no `pkg/ui` drawing.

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
- `src/bake.blood`: CPU port of the web `bakeFrag`/`bakeGlow` density-wave
  diffuse emission + dust transmittance:
  - `bake_galaxy(rec, size) -> BakedTextures`
  - `bake_milky(model, size) -> BakedTextures`
  - `BakedTextures { size, emission: Vec<u8>, veil: Vec<u8> }` (RGBA8 sRGB
    row-major; emission includes the dark background; veil is straight alpha)
  - `bg_linear()`, `aces_tonemap(x)` helpers.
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
    (behind-camera/far/margin cull, priority declutter 62×26 px)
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

- gpu3d v0.1 has no custom/HDR shaders, bloom, mipmaps or point sprites:
  stars/dust are flat screen-facing additive quads composited via
  `colors.a` (the `alphas` argument is length-validated only; this package
  writes each alpha into both `colors[3]` and `alphas`), the glow is CPU-baked
  LDR RGBA8, and dust is dark normal-over rather than multiplicative
  min-blend. `STAR_GAIN = 0.30` / `DUST_GAIN = 0.12` are calibrated against
  captures to approximate web brightness (documented deviation, not pixel
  parity).
- Bake uses `BAKE_SIZE = 512` (web 2048 HalfFloat) because CPU bake + no
  mipmaps; full record point counts are used.
- Epoch is a T=0 snapshot; rotation curve/pattern-speed math is ported and
  tested but there is no shader rotation animation.
- Dev/build: `packages/sky.gpu/README.md` is the package contract; tests are
  `tests/p7_views_tests.blood`; bench in `BENCH-VIEWS.md`; evidence in
  `tests/fixtures/phase7/NOTES.md`.
