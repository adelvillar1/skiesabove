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
- `scripts/gen_phase5_fixtures.py` — regenerates `tests/fixtures/phase5/tiles/*` (synthetic 256×256 OSM-pattern tile PNGs for the map picker, offline, deterministic)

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
- **Selftest** (`sky.app.run_selftest`, 57 named checks) covers presets,
  observer drafts/APPLY/clamps, all 8 layer toggles (state + render tri deltas,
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
- Selftest **67/67** named checks (10 picker checks added); tests **79 total**
  (14 new in `tests/p5_picker_tests.blood`). Offline evidence:
  `tests/fixtures/phase5/` — 12 synthetic tiles generated by
  `scripts/gen_phase5_fixtures.py`, `qa_picker.script`, `picker_open.png`
  (1280×880, sha256 `7272c043…`), `NOTES.md` (provenance, hand click→lat/lon
  reference, live-network smoke result). Existing Phase-2/3/4 PNGs stay
  byte-identical (`SKY_HUD_PICKER` gates the enabled Phase-5 button look).
  Live smoke with network permitted fetched 6/6 real OSM tiles and a
  Nominatim result into a scratch store (documented in `NOTES.md`, not
  committed).

## QA / env hooks (all in `sky.app.main`)

| Env | Purpose |
| --- | --- |
| `SKY_QA=selftest` | headless HUD render + 67 named state checks, prints `ok N name` / `FAIL N name: detail` + `selftest: P/P passed`, exit 0/1 |
| `SKY_QA_SCRIPT=<file>` | line-oriented message driver (`msg`/`expect`/`capture`, incl. `picker_*` verbs); requires `SKY_STORE_DIR` or `SKY_DATA_FIXTURES` (guard exits 2 otherwise) |
| `SKY_QA_MATRIX=1` | capture/compare the 6-frame golden matrix (`golden` thresholds + `report.json`); optional `SKY_MATRIX_OUT=<dir>`, `SKY_MATRIX_DIR=<dir>` |
| `SKY_HUD=1` | enable the HUD overlay on captures (interactive runs default on; captures default off) |
| `SKY_HUD_PANELS=sky,layers` | open right-column panels on captures (`sky`, `layers`, `all`, `none`) |
| `SKY_HUD_PICKER=1` | Phase-5 HUD look for captures: enabled `PICK ON MAP` button without the Phase-4 caption (default off keeps Phase-4 captures byte-identical) |
| `SKY_TILE_FIXTURES=<dir>` | seed synthetic picker tiles from `<dir>/tiles/<z>/<x>/<y>.png` into the store cache (forces offline) |
| `SKY_SEARCH_FIXTURE=<file>` | seed a recorded Nominatim jsonv2 search body under `geocode.cache_key("Chicago", 5)` (forces offline) |
| `SKY_ALLOW_NETWORK=1` | live-smoke opt-in for `SKY_QA_SCRIPT` only (ignored when `SKY_OFFLINE`/fixture env is set); never used by committed captures/tests |
| `SKY_CAPTURE_PNG=<path>` | headless `golden.capture_png` capture; optional `SKY_CAPTURE_JD=<jd>`, `SKY_CAPTURE_SIZE=WxH` |
| `SKY_BENCH=1` | CPU bench for day/night frames (`SKY_BENCH_ITERS=<n>`) |
| `SKY_LAYERS=osm,horizon,…` | initial layers ON at startup (loads on demand) |
| `SKY_DATA_FIXTURES=<dir>` | seed fixture cache from committed Overpass/terrarium files (forces offline) |
| `SKY_OFFLINE=1` | deny network transport (cache-only) |
| `SKY_STORE_DIR=<dir>` | store/cache/app-support override |
| `SKY_ASSETS_DIR=<dir>` / `SKY_JD=<jd>` | asset dir (default `data/assets`) / interactive start instant |

See `packages/sky.app/README.md` for the full QA section and
`~/.hermes/plans/2026-12-25_142512-wave4-skiesabove-app.md` for the plan and
execution record. `packages/sky.data/README.md` documents the data layer.
