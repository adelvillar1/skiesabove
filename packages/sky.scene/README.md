# sky.scene

Use when you need the pure sky-scene math of the Skies Above app on `micro3d`
— horizon-frame transforms, star sprites, constellation lines and labels, Sun
/ Moon / planet / comet bodies, dome gradient stops, ground/ridge data, and
mesh adapters from `osmgeo` and `dem` — with no renderer, GPU, I/O or UI.

Status: Phase 1 (v0.1.0), Blood 0.0.19. Pure package: no `needs { ... }`, no
I/O, no panics/traps; fallible helpers return typed `std.json.Bad` /
`dem.Error` where documented. Dependencies: `geom`, `geodesy`, `astro`,
`starcat`, `micro3d`, `osmgeo`, `dem`.

## Coordinate contract

- **Horizon frame (API):** azimuth 0 = north, increasing clockwise (90 = east),
  altitude up; both in **degrees** at this API (`HorizonPos`, `alt_deg`,
  `az_deg`). Internally radians match `astro.alt_az_from_vec`.
- **micro3d world:** right-handed, f32, origin at the observer's eye; `+X`
  right, `+Y` up, `+Z` toward the viewer at yaw 0. Mapping is
  **+X = east, +Y = zenith, −Z = north** (+Z = south) — exactly
  `astro.sky_vec`. So `dir_from_alt_az(alt, az)` is the unit world direction.
- **Camera:** `camera_for(yaw_deg, pitch_deg, fov_y_deg, near)` builds
  `micro3d.Camera.new(yaw, pitch, fov, near)`; its forward is
  `(sin yaw cos pitch, sin pitch, −cos yaw cos pitch)`, i.e. it looks at
  horizon direction `(yaw, pitch)`. A point at `alt = pitch_deg, az = yaw_deg`
  on any radius projects to the viewport centre (tested).
- **Sky sphere:** stars at radius `SKY_RADIUS = 1300`; constellation
  lines/labels at `LINE_SPHERE_RADIUS = 1297.4` (`0.998 R`); planets/comets at
  `0.99 R`; Sun at `0.97 R`; Moon at `0.96 R` — the reference viewer factors.
- **View:** `View { yaw_deg, pitch_deg, fov_y_deg, width, height }` (plain f64
  values; `View.new`, `View.default(width, height)` = opening look, 78° FOV,
  `DEFAULT_NEAR = 0.5`). Screen coordinates are viewport-local pixels (`+x`
  right, `+y` down) and are **not** clipped to the viewport; projection returns
  `.None` behind the near plane.

## Contract

All items live in `namespace sky.scene`, split across `src/` files:
`scene.blood` (contract/types), `stars.blood`, `milky.blood`,
`constellations.blood`, `bodies.blood`, `dome.blood`, `ridge.blood`,
`fades.blood`, `adapters.blood`.

### Core transforms (`scene.blood`)

| Signature | Meaning |
| --- | --- |
| `dir_from_alt_az(alt_deg, az_deg) -> micro3d.V3` | Unit world direction. |
| `camera_for(yaw_deg, pitch_deg, fov_y_deg, near: f32) -> micro3d.Camera` | Camera facing the horizon direction. |
| `View.new(yaw_deg, pitch_deg, fov_y_deg, width, height) -> View` / `View.default(w, h)` / `View.camera(v)` | View helpers. |
| `project_world(cam, world: micro3d.V3, width, height) -> Option<ScreenPoint>` | `x, y, depth` in f64 pixels / world units. |
| `project_sky_dir(cam, alt_deg, az_deg, radius, width, height) -> Option<ScreenPoint>` | Direction → world point at radius → pixels. |
| `radec_to_vec3(ra_deg, dec_deg) -> geom.Vec3` | J2000 unit vector. |
| `jd_to_t(jd) -> f64`, `lst_deg(lon_deg, jd) -> f64` | Julian centuries; local sidereal time `[0, 360)`. |
| `j2000_alt_az(observer, jd, ra_deg, dec_deg) -> HorizonPos { alt_deg, az_deg }` | IAU 1976 precession J2000 → date then horizon transform (`astro.make_precessor` + `alt_az_from_vec`). |
| `cull_alt_deg() -> f64` | `CULL_ALT_RAD = -0.02` rad in degrees. |
| `Rgb { r, g, b }` (`Rgb.new`, `Rgb.from_astro`, `Rgb.ink(alpha)`) | Linear RGB f64 / micro3d ink conversion. |

Constants: `TAU`, `DEG`, `SKY_RADIUS = 1300`, `DEFAULT_FOV_Y_DEG = 78`,
`DEFAULT_NEAR = 0.5`, `DEFAULT_PITCH_DEG = 26.35605857601787`,
`CULL_ALT_RAD = -0.02`, `BODY_VIS_ALT_RAD = -0.03`, `EYE_HEIGHT_M = 1.6`.

### Stars (`stars.blood`)

| Signature | Meaning |
| --- | --- |
| `star_size_px(mag) -> f64` | Point **diameter** in px, port of `buildStars` (`t = clamp((mag + 1.5)/7, 0, 1); clamp(5.4 - 4.4t, 1.0, 5.4)`). |
| `star_brightness(mag) -> f64` | `clamp(1.35 - (mag + 1.5)·0.118, 0.24, 1.3)`. |
| `star_sprites(observer: geodesy.LatLon, jd, view: View, catalog: starcat.Catalog) -> Vec<StarSpec>` | Every catalog star above `CULL_ALT_RAD` (alt ≥ -0.02 rad ≈ -1.146°) that projects in front of the camera. Framing: J2000 RA/Dec → precession to date → topocentric alt/az → `project_sky_dir`. Unfaded (fade 1.0): Phase-1 parity entry point. |
| `star_sprites_faded(observer, jd, view, catalog, day_fade: f64) -> Vec<StarSpec>` | `star_sprites` with `bright = star_brightness(mag) * day_fade`; returns an empty list when `day_fade < STAR_FADE_SKIP` (`0.01`) so the renderer skips the whole star field in daylight. |
| `star_count_visible(observer, jd, catalog) -> u64` | Count of catalog stars above the horizon cut (camera-independent). |

`StarSpec { index, x, y, depth, radius_px: f32, bright: f32, rgb, mag, bv, alt_deg, az_deg }`.
`radius_px` is **radius** = `star_size_px / 2` (the reference `gl_PointSize` is
a diameter), stored f32; `bright` is the reference `aBright`; `rgb` is
`astro.bv_color(star.bv)` (f64). Output order is catalog order.

### Milky Way (`milky.blood`, Phase 6a)

Port of the reference `buildMilkyWay` (`src/scene/sky.ts`) and `galToEq`
(`src/astro.ts`), with a fixed-seed deterministic PRNG instead of
`Math.random()`:

| Signature | Meaning |
| --- | --- |
| `GAL_POLE_RA = 192.85948`, `GAL_POLE_DEC = 27.12825`, `GAL_L_NCP = 122.93192` | J2000 galactic pole / ascending node constants (verbatim). |
| `gal_to_eq(l_deg, b_deg) -> EqCoord { ra_deg, dec_deg }` | Exact `galToEq` formula. `(0, 0)` → `(266.4049948°, −28.9361740°)`; `(0, 90)` → `(192.85948°, 27.12825°)`. |
| `milky_way(observer, jd, view, day_fade) -> Vec<MilkySpec>` | Generated points above `CULL_ALT_RAD` in front of the camera: uniform galactic longitude `0..360`, latitude `(u1+u2+u3−1.5)·3.4`, bulge `1+1.6·exp(−(((l+180)%360−180)/40)²)`, brightness `clamp(bulge·(0.25+0.6u), 0, 1)`, colour `(0.78, 0.80, 0.86)`, radius `(1.6+u·1.6)/2` px, alpha `bright·0.30·day_fade·0.9` (web `mwMat.uFade = dayFade * 0.9`); skipped below `MILKY_FADE_SKIP = 0.01` (dayFade 0 hides the band). Same J2000→precession→topocentric→camera path as stars at `0.995·STAR_SPHERE_RADIUS`. |
| `MILKY_POINT_COUNT = 3600`, `MILKY_POINT_COUNT_HDR = 8000`, `MILKY_SEED = 0x5C1E5A8B0E5F7201`, `MILKY_RADIUS_FACTOR = 0.995`, `MILKY_MAX_ALPHA = 0.30`, `MILKY_FADE_SCALE = 0.9`, `MILKY_FADE_SKIP = 0.01`, `milky_rgb()` | Tuning constants (`MILKY_POINT_COUNT_HDR` = web `N = 8000` for the Wave 7 HDR path via `milky_way_n(..., n)`; legacy micro3d keeps 3600). |

`MilkySpec { index, x, y, depth, radius_px: f32, bright: f32, rgb, alt_deg, az_deg }`.
The band is generated from a documented splitmix64 stream (5 uniforms per
point for l/b/brightness in the web's first-loop order, then one size uniform
per point in the web's second-loop order) so frames are byte-deterministic.
It is **statistically equivalent** to the web band, not point-identical.

### Constellations (`constellations.blood`)

| Item | Meaning |
| --- | --- |
| `SkyPoint { ra_deg, dec_deg }`, `Polyline { points: Vec<SkyPoint> }`, `Constellation { name, center_ra_deg, center_dec_deg, lines: Vec<Polyline> }` | Neutral data (J2000 degrees). |
| `parse_constellations_json(text) -> Vec<Constellation> fails { std.json.Bad }` | Decodes `data/assets/constellations.json` (`constellations[].{name, center:[ra,dec], lines:[[[ra,dec],...]]}`; `info`/counts ignored). |
| `CardInfo { name, meaning, cls, abbr, art }`, `parse_card_infos_json(text) -> Vec<CardInfo> fails { std.json.Bad }` | Phase-6b card catalogue from the same file's `constellations[].info` blocks, in catalogue order. |
| `constellation_lines(observer, jd, view, constellations: [Constellation]) -> Vec<LineSeg>` | Every polyline segment whose **both** endpoints are above `CULL_ALT_RAD` and project in front of the camera. `LineSeg { ax, ay, bx, by, a_depth, b_depth, constellation_index }`. |
| `constellation_labels(observer, jd, view, constellations) -> Vec<LabelSpec>` | Centre RA/Dec → alt/az (cull below `CULL_ALT_RAD`) → pixels. `LabelSpec { name, x, y, depth, priority, alt_deg, az_deg }`; `priority` = input order (lower higher priority) for declutter. |

**Horizon clipping:** conservative — a segment with either endpoint below the
cull altitude (or behind the camera) is dropped rather than split/clipped (the
reference moves below-horizon vertices to a hidden point under the ground).
Lines/labels cover **every point** of each polyline (not only deduplicated
edges); the reference flattens polyline edges the same way.

### Bodies (`bodies.blood`)

| Item | Meaning |
| --- | --- |
| `BodyKind { Sun, Moon, Planet(str), Comet(str) }` | `Planet` carries the planet name, `Comet` the designation (`des`). |
| `BodySpec { kind, name, alt_deg, az_deg, x, y, depth, visible, radius_px: f32, bright: f32, rgb, mag: Option<f64> }` | One body. `name` is the display name ("Sun", "Moon", planet, comet full name). |
| `BodyField { bodies: Vec<BodySpec>, solar_coverage: f64 }` | Body records plus the visible solar-eclipse coverage (`astro.SkyState.solar.coverage` when the record exists and `visible`, clamped to `[0, 1]`, else `0.0`), from one `astro.sky_state_with_comets` call. |
| `bodies(observer, jd, comets: [astro.CometElements], view) -> Vec<BodySpec>` | Fixed order: Sun, Moon, Mercury → Neptune (7), then propagated comets in input order. Alt/az from `astro.sky_state_with_comets` (topocentric Sun/Moon). Unfaded: Phase-1 parity entry point. |
| `body_field(observer, jd, comets, view) -> BodyField` | Same bodies built once together with `solar_coverage` (used by the app's fades/ground dim). |
| `BodyField.with_planet_fade(move field, planet_fade: f64) -> BodyField` / `bodies_faded(observer, jd, comets, view, planet_fade) -> BodyField` | Web planet fade: multiplies planet `bright` by `planet_fade` (Sun, Moon and comets unchanged — the web sets `planetMat.uniforms.uFade` only, the comet material keeps `uFade = 1`). Fade 1.0 is bit-identical to unfaded. |
| `parse_comets_json(text) -> Vec<astro.CometElements> fails { std.json.Bad }` | Decodes `data/assets/comets.json` (`des, fullname, e, q, i, om, w, tp, M1, k1`; nullable `M1`/`k1`). |

Sizing/colour rules (ported constants):

- **Sun:** disc diameter `SUN_DISC_DIAMETER_WORLD = 12.2` world units at
  `0.97 R` → `radius_px = focal_px · 6.1 / 1261`; colour `(255,252,240)/255`;
  visible when `alt > -0.03` rad and in front of the camera; `mag = .None`.
- **Moon:** `radius_px = focal_px · tan(asin(clamp(R_MOON / dist_km, ±1)))`
  (matches the reference `moonR = moonDist · tan(R_MOON/distKm)` sphere);
  colour `(201,195,182)/255`; visible when `alt > -0.03` rad; `mag = .None`.
- **Planets:** colour Mars `(1, .62, .45)`, Venus `(1, .96, .84)`, Jupiter
  `(1, .90, .74)`, Saturn `(0.96, .90, .74)`, others `(0.86, .88, .94)`;
  diameter `clamp(6.2 - (mag_ref + 4.5)·0.55, 1.6, 6.2)` px; brightness
  `clamp(1.0 - (mag_ref + 4.5)·0.09, 0.22, 1.0)`; `mag` reported is the
  reference `PLANET_MAG` value carried by `SkyPlanet.mag`; visible when
  `alt ≥ -0.02` rad.
- **Comets:** colour `(0.78, 0.95, 0.86)`; missing magnitude → 18; diameter
  `clamp(5.4 - (mag + 2)·0.30, 0.9, 5.4)` px; brightness
  `clamp(1.0 - (mag + 2)·0.045, 0.05, 1.0)`; visible when `alt ≥ -0.02` rad.
- `visible` = above the body's cut **and** projected in front of the camera;
  bodies below the cut are still returned (with `visible == false`, `x=y=depth=0`)
  so the HUD can list them.

### Dome, ground and ridge

| Signature | Meaning |
| --- | --- |
| `dome_color_at(sun_alt_deg, h) -> Rgb` | `day = smoothstep(-0.10, 0.20, sunAltRad)` (in radians in the shader), mix night/day zenith and horizon pairs, `mix(hor, zen, h^0.55)`. |
| `dome_stops(sun_alt_deg) -> Vec<GradientStop { t, rgb }>` | Five stops at `t = 0, 0.25, 0.5, 0.75, 1`. |
| `sun_relative_az(sun_az_deg, dir_az_deg) -> f64` | Smallest signed `dir − sun` difference in degrees, wrapped to `[-180, 180)` (Phase 6d). |
| `dusk_glow_rel(sun_alt_deg, dir_az_rel_deg, h) -> Rgb` | Dusk glow over a direction already given relative to the Sun's azimuth (the shared formula). |
| `dusk_glow(sun_alt_deg, sun_az_deg, dir_az_deg, h) -> Rgb` | Additive azimuth-dependent sunset term: `(0.62, 0.26, 0.07)·dusk·facing·exp(-7h)·1.9` via `dusk_glow_rel(sun_alt, sun_relative_az(sun_az, dir_az), h)`. |
| `dome_rgb(sun_alt_deg, sun_az_deg, dir_az_deg, h) -> Rgb` | Single composition `dome_color_at(sun_alt, h) + dusk_glow(sun_alt, sun_az, dir_az, h)` (Phase 6d; used by flat and vertex paths). |
| `dome_vertex_ink(alt_deg, az_rel_sun_deg, render_sun_alt_deg) -> Rgb` | Continuous dome vertex palette: `h = clamp(sin(alt), 0, 1)` and `dome_rgb(render_sun_alt, 0, az_rel_sun, h)`; the app's dome mesh samples this per vertex (Phase 6d). |
| `ground_spec(sun_alt_deg, coverage) -> GroundSpec` | `day_amt = clamp((sunAltDeg+8)/20, 0, 1)`, `dim = 1 - 0.9·coverage`; horizon RGB, ground RGB, far ridge `ridge_low/high`, near ridge `near_low/high`, real-horizon `horizon_low/high`, `ground_y = -1.6`, `eye_height_m = 1.6`. |
| `ridge_at(a, scale, seed) -> f64` | Reference `ridgeAt`: 3-octave value noise (weights 0.58/0.26/0.16 at 1×/2.3×/5.1×), deterministic. |
| `illustrative_ridge(az_count, seed) -> Vec<RidgePoint { az_deg, elev_deg }>` | Far ring: `R=1180`, `h = 22 + 62·ridge_at(a, 1.9, seed)`, `a = az − π/2`, `elev = atan2(h, R)` in degrees. Pass `ILLUSTRATIVE_SEED = 3.1` for reference parity; `az_count == 0` → empty. |
| `illustrative_ridge_near(az_count, seed)` | Near ring: `R=540`, `h = 6 + 34·ridge_at(a, 1.9, seed)`, reference seed `NEAR_SEED = 7.7`. |

### Web daylight fades (`fades.blood`)

Ported from `src/viewer.ts` (`updateSky`, lines ~372-378), where
`renderSunAlt` is in radians (`state.sun.alt` or `-18°` when DAYLIGHT is off).
These functions take degrees and convert with `DEG`:

| Signature | Meaning |
| --- | --- |
| `day_fade(render_sun_alt_deg, coverage) -> f64` | `clamp((-renderSunAlt - 0.02)/0.20 + coverage*1.6, 0, 1)` — star brightness/alpha multiplier; `0` in daylight, `1` at night, eclipse coverage adds `cov*1.6` (stars return under totality). A returned fade below `STAR_FADE_SKIP = 0.01` skips building stars. |
| `planet_fade(render_sun_alt_deg) -> f64` | `clamp((-renderSunAlt + 0.12)/0.25, 0.05, 1)` — planet brightness multiplier (not applied to comets; web comet material stays `uFade = 1`). |
| `line_alpha(render_sun_alt_deg) -> f64` | `0.42 * clamp((-renderSunAlt + 0.05)/0.2, 0.05, 1)` — constellation line ink alpha (minimum `0.021`). |

### Mesh adapters (`adapters.blood`)

| Signature | Meaning |
| --- | --- |
| `osm_to_mesh(g: osmgeo.Geometry, palette: [micro3d.Ink]) -> micro3d.Mesh` | f64 → f32 world vertices (same frame: x east, y up, z south), one `Face` per `Tri` in order; ink = `palette[tint % len]` (opaque white when the palette is empty). |
| `horizon_to_mesh(m: dem.Mesh) -> micro3d.Mesh` | Verts converted; `tris` triples → faces with no ink (`.None`, frame default ink). Trailing non-triples and out-of-range triples are skipped, never trapped. |
| `horizon_to_mesh_with_ink(m: dem.Mesh, ink: micro3d.Ink) -> micro3d.Mesh` | Same with one explicit ink per face. |

## Limits and documented deviations

- **No viewport clipping / horizon splitting:** stats/lines return all
  projected points in front of the near plane; screen coords may be outside the
  viewport. Constellation segments crossing the horizon are dropped, not split.
- **`star_sprites` uses f32 vertex precision** via `micro3d` projection, like
  the reference `Float32Array` pipeline; fixture star alt/az values were built
  from the reference f32 vertex array (tolerance 2e-6 rad ≈ 1.1e-4°).
- **Comet propagation:** the sky uses `astro`'s safeguarded Kepler solver;
  the reference's bare Newton diverges for 1P/Halley near `M ≈ -π`
  (2026-12-21T06:00Z in the fixture grid). That single comet/instant cell is
  excluded from parity (inherited, documented `astro` divergence), and the
  fixture provenance notes it.
- **Ridge elevation** is the ring-top elevation from the eye origin at
  `radius_m` (the curtain height the reference `buildRange` subtends); the
  reference ring parameterisation maps to azimuth by `az = a + π/2`.
- **Dome stops** exclude the azimuth-dependent dusk glow (separate
  `dusk_glow`), and the reference eclipse dim `uDim = 1 − 0.95·coverage` is a
  renderer multiplier (not baked into `dome_stops`; `ground_spec` does take
  `coverage`).
- **Milky Way approximation (documented deviations):** web `N = 8000` GL
  points with `Math.random()` → 3,600 seeded points (fixed seed; deterministic)
  and the minimum 3-segment sprite fan in the app pipeline. N was cut because
  the triangle renderer pays 3 `TriInst`s per point and the 1280×880 full
  dusk frame (worst case, 1,405 visible band points) must stay under
  `sky.app.TRI_BUDGET = 12_000` (measured 11,729; night 10,870; day 3,037).
  Point positions are statistically equivalent (same distributions/weights),
  not point-identical; the web's additive Gaussian point shader becomes flat
  alpha-blended triangular dots.
- **Bodies are sprites:** the Sun/Moon/planets/comets are neutral `BodySpec`
  records; no textures, shadows, lighting, haze or geometry meshes for the
  dome/ground (Phase 2 renderer turns these neutral specs into `micro3d`
  sprites/meshes).

## Wave 5c — on-sky constellation ART geometry (`src/art.blood`)

Pure port of the reference `src/constellation-art.ts` + `src/constellation-art-layer.ts`
(main-sky overlay; see `tests/fixtures/phase9/NOTES.md`):

- `ArtView { ra, dec, x0, y0, bw, bh, w, h }`, `ArtPlate { name, slug, sky_file,
  view, grid (9×9 unit vectors), stars, center, radius_rad }`,
  `ArtCatalog { plates, star_colours }`, `ArtQuad` (four exact screen corner
  pixels TL/TR/BL/BR + UV sub-rect), `ArtPlateDraw { name, slug, sky_file,
  fast, quads }`, `ArtLayerDraw { alpha, plates, plate_count, quad_count,
  fast_count, grid_count, cell_count }`.
- `parse_art_json(text)` — `data/art/art.json` (`constellations`,
  `star_colours`, `sky_files` slug→file) into 89 plates; fails `std.json.Bad`.
- `art_unit(ra_deg, dec_deg)`, `art_tangent_to_radec(ra0, dec0, x, y)` (web
  `tangentToRaDec`), `art_build_grid(view)` (row 0 north/top, col 0 left),
  `art_plate_center(view)`, `art_plate_radius(center, grid)` (cap radius).
- `art_frame(view, lat_deg, lon_deg, jd)` (precession + LST + camera basis +
  focal), `art_project(f, v)` (cull `alt < -0.02` and forward depth ≤ 0.001;
  returns screen px), `art_alpha(sun_alt_deg, coverage, daylight)` = web
  `0.90 × clamp(labelFade, 0.04, 1)` with `labelFade = clamp((-labelAlt -
  0.01)/0.14 + cov×1.5, 0.05, 1)` (night 0.90, day 0.045, DAYLIGHT off 0.90).
- `art_layer(view, lat, lon, jd, sun_alt, coverage, daylight, plates)`: per
  plate bounding-cap cull (`alt + radius < -0.021`, camera-cap), fast path
  (`ART_GRID=8`, `ART_AFFINE_ERR_PX=3`, `ART_FAST_MARGIN_PX=80`) → one
  whole-texture quad; else visible-star gate + 8×8 cells whose four corners
  project and whose bbox is inside `ART_CELL_MARGIN_PX=40`; emits free-corner
  quads with UV cell rects (`cell/8`, sharing exact corner pixels).
- Tests: `tests/art_tests.blood` (geometry fixtures derived from an
  independent Python port: default night 15 plates / 590 cells, Cassiopeia /
  Ursa Major / Draco / Orion reference pixels, fast path at smaller viewports,
  cull, fade, cell continuity, plate decode dims).

## Provenance and tests

Parity numbers come from executed `~/Projects/skiesabove` TypeScript at commit
`3250819` via `scripts/gen_phase1_fixtures.mjs` →
`tests/fixtures/phase1_parity.json` (details and tolerances in
`tests/fixtures/NOTES.md`). Run from the app repo root:

```sh
cd tests && blood test .
```

`tests/p1_scene_tests.blood` covers the camera contract, star sizing/culling
and 4×200-star parity, 16 observer×instant body rows, constellation lines and
labels, dome/ground/ridge parity, body rules, mesh adapters and the
layer-flag-independence invariant. `tests/p6_scene_tests.blood` adds
`gal_to_eq` values, Milky Way counts/determinism/cull/projection/fade, layer
gating, and dome 48×32 facet counts. `tests/p6d_dome_gradient_tests.blood`
(Phase 6d) covers the continuous vertex palette (`dome_vertex_ink`/`dome_rgb`/
`sun_relative_az`/`dusk_glow_rel` semantics, altitude continuity and
sun-relative dusk asymmetry) and the app dome's `Face.with_gradient` corner
inks → `ui3d` `TriInst.ink_a/b/c` mapping.


## Wave 6b — enhanced ground pass and the legacy fallback

The palette (`ground_spec`, ridge profiles `illustrative_ridge` /
`illustrative_ridge_near`, horizon mesh adapter) and `sky.model` remain the
single source of colours/geometry for the main sky. The Wave 6b gpu3d ground
pass (`sky.gpu` `ground.blood`) consumes the same `GroundSpec` palette and
ridge profiles (240 azimuth samples); the micro3d ground/ridge/horizon/OSM
triangles in `sky.app`'s `frame_data`/`build_frame_data` are kept only for
the `SKY_GROUND=legacy` fallback and the pure frame tests.
