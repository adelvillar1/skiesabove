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
- **Glass sheen:** painted window panes are matte; no Fresnel / sky reflection.

## KI-37 — golden-ridge pale-blue seam (open)

- **Status:** open; **not fixed** by terrain v0.7.0 or Phase 4b.
- **Retry:** guarded seam probe on the Phase 4b recaptured
  `tests/fixtures/phase17/golden_day.png`: **134 px** (Phase 4: 150 px;
  ab2a255 baseline 178 px; guard ≤ 186). Target **0** not reached.
- **Diagnosis:** Phase 3 sun-altitude sweep showed the seam tracks the sun
  (absent at JD 2461213.30/.31), and terrain v0.7.0 ray probes drop 0/144 rays
  across ring boundaries → grazing sun specular on the far ridge, not geometry
  or the library bake. Fix belongs in the terrain/gpu3d shading path (clamp
  grazing sun specular / roughness floor at distance), not an app-side mask.
- **Guard:** `tests/wave13p3_tests.blood` seam probe stays ≤ 186; do not
  “fix” it by cropping the capture.

## Facade relief / tone notes (Phase 4 / 4b)

- Relief is intentionally limited to buildings whose centre is **≤ 80 m**;
  the 130 m near diorama radius is not extended. Measured relief tris: res
  8,900 / loop 75,200 / golden 31,500 / ind 0.
- Near walls use `alpha_test` 0.5 with **`alpha_from_orm`** (the opening mask
  lives in the wall ORM alpha, not the albedo alpha — a Phase 4b deviation
  from the facade v0.8.0 `pane_openings_alpha` contract so the straight-alpha
  HDR present composites walls/emissive); the shadow-pass caster binds the
  ORM tile as its albedo to keep sunlight passing through windows. Mid/far
  walls draw opaque; painted window panes (no parallax/rooms).
- Scanned substrate/roof tiles composite wear masks (`wear_for`) into wall
  RGB/ORM; legacy `facade_texture_set_wear` parity tests are retired and the
  manifest sha256 pins are the source of truth.
- AC condenser extras are deterministic per building seed / edge / window
  index; no shadow casting from relief/unit meshes (contract).
