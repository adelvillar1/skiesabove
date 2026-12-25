# Skies Above — Blood app (Wave 4)

Native macOS `pkg/ui` app: the sky above an observer at an instant, with OSM
buildings and the real horizon. Consumes the 17 pinned Plasma libraries
(`~/Projects/plasma`, `.Git` deps in `package.lock`).

## Layout

- `packages/sky.model` — pure state, observer presets, time controls, saved places schema
- `packages/sky.scene` — pure micro3d scene builders (stars, lines, bodies, ground, horizon, OSM)
- `packages/sky.data` — OSM/terrain/geocode clients, cache, settings store, assets
- `packages/sky.hud` — pkg/ui views: dock, gauges, sky-state panel, toggles, map picker
- `packages/sky.app` — entry, runner loop, input, render pipeline, QA hooks
- `tests` — golden captures, fixtures, state/selftest tests
- `scripts/gen_assets.py` — regenerates `data/assets/*` from `~/Projects/skiesabove`
- `scripts/gen_phase1_fixtures.mjs` — regenerates `tests/fixtures/phase1_parity.json` from `~/Projects/skiesabove`

## Build / test

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood check                 # whole workspace (from repo root)
cd tests && blood test .    # tests run from the tests dir (repo-relative fixtures)
```

## Status

Phase 0 (bootstrap + assets) and Phase 1 (pure `sky.model` + `sky.scene` math
parity, fixture `tests/fixtures/phase1_parity.json`) are done. See plan
`~/.hermes/plans/2026-12-25_142512-wave4-skiesabove-app.md`.
