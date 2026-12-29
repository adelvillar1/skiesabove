# Skies Above — app known issues (Wave 13 Phase 4)

The authoritative per-wave record is `README.md` (Wave 13 Phase 4 section) and
`tests/fixtures/phase19/NOTES.md`; library KIs live in
`plasma/<lib>/docs/known-issues.md`. No app `docs/known-issues.md` existed
before this file — it records the open items touched by Phase 4 only.

## Dry biome / night windows (open, measured regressions)

- **Dry palette not visually warm:** QA probe passes the tile R−G bound, but
  `phase18/golden_day.png` reads cool green in vision (Q5 1/5) — the dry
  `GroundPalette` is not reaching the visible macro ground with enough weight
  (or lawn/tint overrides it). Not fixed in Phase 4; needs a palette/tint
  composition fix, not another asset copy.
- **Night near windows:** `phase18/res_night.png` shows near facades with black
  window voids (Q-NIGHT 1/5). The near wall `alpha_test` opening mask and the
  unit emissive path do not restore the Phase 3b lit-window read; only distant
  wall_lights remain. Treat as a regression to fix before the Phase 5 gate.
- **Road wear not visible:** road albedo/ORM carry the wear bake, but
  `roads_closeup`/`junction_res` still read clean (Q5 2/5); the wear amplitude
  is below visible contrast at capture exposure and the kerb has no raised
  profile/gutter. The bake is honest, the visual result is not.

## KI-37 — golden-ridge pale-blue seam (open)

- **Status:** open; **not fixed** by terrain v0.7.0.
- **Retry:** re-ran the guarded seam probe on the recaptured
  `tests/fixtures/phase17/golden_day.png` with the new scanned terrain tiles:
  **≤ 150 px** (previous baseline 178 px; guard ≤ 186). Target **0** not
  reached.
- **Diagnosis:** Phase 3 sun-altitude sweep showed the seam tracks the sun
  (absent at JD 2461213.30/.31), and terrain v0.7.0 ray probes drop 0/144 rays
  across ring boundaries → grazing sun specular on the far ridge, not geometry
  or the library bake. Fix belongs in the terrain/gpu3d shading path (clamp
  grazing sun specular / roughness floor at distance), not an app-side mask.
- **Guard:** `tests/wave13p3_tests.blood` seam probe stays ≤ 186; do not
  “fix” it by cropping the capture.

## Facade relief / tone notes (Phase 4)

- Relief is intentionally limited to buildings whose centre is **≤ 80 m**;
  the 130 m near diorama radius is not extended. This is why measured relief
  tris differ from the Phase 2 spike estimates (res 8,900 vs 26,980, loop
  75,200 vs 48,700, golden 31,500 vs 17,540, ind 0 vs 3,040). The spike
  numbers are not the shipped contract.
- Near walls use `alpha_test` 0.5 with the wall opening mask; mid/far walls
  remain opaque. Pane ORM-alpha (`alpha_from_orm`) room opt-in is default OFF,
  so window panes are opaque painted units (no parallax/rooms yet).
- Scanned substrate/roof tiles composite wear masks (`wear_for`) into wall
  RGB/ORM; the legacy `facade_texture_set_wear` generator parity tests are
  retired and the manifest sha256 pins are the source of truth.
- AC condenser extras are deterministic per building seed / edge / window
  index; no shadow casting from relief/unit meshes (contract).
