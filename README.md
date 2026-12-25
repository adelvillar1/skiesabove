# Skies Above — Blood app (Wave 4)

Native macOS `pkg/ui` app: the sky above an observer at an instant, with OSM
buildings and the real horizon. Consumes the 17 pinned Plasma libraries as git
submodules under `plasma/` (`pkg/ui` v0.0.19 is locked in `package.lock`).

## Layout

- `packages/sky.model` — pure state, observer presets, time controls, saved places schema
- `packages/sky.scene` — pure micro3d scene builders (stars, lines, bodies, ground, horizon, OSM)
- `packages/sky.data` — OSM/terrain/geocode clients, cache, settings store, assets
- `packages/sky.hud` — pkg/ui views: dock, gauges, sky-state panel, toggles, map picker
- `packages/sky.app` — entry, runner loop, input, render pipeline, QA hooks
- `tests` — golden captures, fixtures, state/selftest tests
- `scripts/gen_assets.py` — regenerates `data/assets/*` from `~/Projects/skiesabove`
- `scripts/gen_phase1_fixtures.mjs` — regenerates `tests/fixtures/phase1_parity.json` from `~/Projects/skiesabove`
- `scripts/gen_phase3_fixtures.py` — regenerates `tests/fixtures/phase3/*` (synthetic Overpass body + terrarium tiles, offline, deterministic)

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
`BENCH.md`: 0.32 ms day / 0.64 ms night CPU build, PASS vs 16 ms budget) are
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
(`tests/fixtures/phase3/NOTES.md`). Tests: `tests/p3_data_tests.blood` (12 new,
42 total). Phase 4 (HUD/input/controls) remains. See plan
`~/.hermes/plans/2026-12-25_142512-wave4-skiesabove-app.md` and
`packages/sky.data/README.md` / `packages/sky.app/README.md`.
