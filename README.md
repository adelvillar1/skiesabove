# The Skies Above

![The Skies Above — hero](docs/media/hero.jpg)

**A topocentric sky viewer for macOS, written in [Blood](https://blood-lang.dev) on the [Plasma](https://github.com/adelvillar1/plasma) libraries.**

The Skies Above shows the real sky from where you stand: stars to magnitude 5.5, the Sun, Moon, planets and comets from JPL Keplerian elements, the Milky Way, and constellation lines and names — with a collection of 89 Renaissance-style constellation art cards that can also be projected onto the sky as a luminous **ART** layer. Beyond the sky it carries a **Galaxy Atlas** (Andromeda, Triangulum, Whirlpool, NGC 4565, face-on / oblique / edge-on views), a **Milky Way** model, a **Solar System** view (heliocentric orrery, planets, moons, belts, ten comets, JPL data), and illustrative terrain and vegetation laid on real coordinates — day, dusk and night, offline-first with cached map tiles.

- **Sky** — topocentric ephemeris (Sun, Moon with illuminated fraction, planets, comets, eclipse search), 2,851 stars, constellation lines, labels with daylight fade and declutter, Milky Way band, weather decks when online.
- **Constellations** — 89 art cards (`data/art/cards/*.card.webp`) posed to measured star geometry, plus the ART sky projection.
- **Deep sky** — Galaxy Atlas and Milky Way view cards, baked and animated on the GPU.
- **Solar System** — heliocentric overview with real positions at the current epoch and stated scale compromises.
- **Ground** — procedural terrain, facade kits, road network, flora and water (lakefront `chicago_lake` site: 10 water bodies at 175.8 m — surface, bank and shore foam, `SKY_WATER=on|off`, default on) on OSM/DEM tiles at named sites (Chicago, Golden, synthetic loop, and any picked location).
- **HUD** — facing dial and altitude strip, observer picker with map, time dock, layer drawer, sky-state panel, settings card (anti-aliasing TAA / SSAA 2×, AO, shadows, grade, planar reflections, sign spill).
- **Renderer** — Metal via `gpu3d`: renderer v2 (single-sample HDR + TAA v3, optional SSAA 2× / MSAA 4×), deferred ambient, depth-equal road decals, BCn texture pipeline.

## Watch

[![Skies Above montage — play video](docs/media/video-poster.jpg)](docs/media/skies-above-montage.mp4)

*[75-second tour](docs/media/skies-above-montage.mp4) — constellations and art cards, galaxies, the Solar System, terrain and vegetation, with an ambient track.*

## Screenshots

| | |
|---|---|
| ![Orion art card](docs/media/screenshots/01-orion-art-card.jpg) **Orion — constellation art card** | ![Summer Milky Way](docs/media/screenshots/02-night-sky-milky-way.jpg) **Summer Milky Way with labels** |
| ![ART layer](docs/media/screenshots/03-art-layer-cassiopeia.jpg) **ART layer — luminous figures on the sky** | ![Ursa Major art card](docs/media/screenshots/04-ursa-major-art-card.jpg) **Ursa Major — constellation art card** |
| ![Galaxy Atlas — Andromeda](docs/media/screenshots/05-galaxy-atlas-andromeda.jpg) **Galaxy Atlas — Andromeda (M31)** | ![Galaxy Atlas — Whirlpool](docs/media/screenshots/06-galaxy-atlas-whirlpool.jpg) **Galaxy Atlas — Whirlpool (M51)** |
| ![Milky Way model](docs/media/screenshots/07-milky-way-model.jpg) **Milky Way — face-on model** | ![Solar System — Earth](docs/media/screenshots/08-solar-system-earth.jpg) **Solar System — Earth & Moon** |
| ![Solar System — Saturn](docs/media/screenshots/09-solar-system-saturn.jpg) **Solar System — Saturn** | ![Terrain and vegetation](docs/media/screenshots/10-terrain-vegetation.jpg) **Terrain & vegetation — Golden** |

## Architecture

![Skies Above architecture](docs/architecture.svg)

The app is seven Blood packages in this repository, composed over 30 Plasma library repositories pulled in as git submodules:

| Package | Role |
|---|---|
| `sky.app` | Entry, window wiring, `AppState` message loop, QA capture/bench modes, view assembly |
| `sky.hud` | Pure HUD model, formatting, gauge specs, label cull rules, pkg/ui drawing for HUD, constellation cards, settings, picker |
| `sky.views` | Galaxy Atlas / Milky Way / Solar System view-card state, GPU glue and drawing |
| `sky.gpu` | Metal GPU runtime: HDR scene (`sky_hdr`), TAA/SSAA, ground pass, facade/flora/terrain uploads, art layer, view bakes |
| `sky.scene` | Pure scene math: dome, stars, constellation lines, bodies, art cull/fade, ground/ridge data, mesh adapters |
| `sky.model` | Pure observer, view, time and draw-layer state |
| `sky.data` | All effectful I/O: committed assets, OSM/DEM tiles, geocode, weather, caches, local store |

- **Rendering** — `sky.gpu` builds the frame and drives `gpu3d` (Metal FFI): an `Rgba16f` MSAA scene target, the shared post chain and renderer v2 (single-sample + TAA v3, optional SSAA 2× / MSAA 4×); GPU targets are handed to `pkg/ui` as images drawn by the view tree. The legacy 1.5.0 frame graph stays in-tree behind `SKY_INTERNAL_TEST`.
- **Plasma libraries** — submodules under `plasma/`: geometry and astronomy (`geom`, `geodesy`, `astro`, `starcat`, `micro3d`, `osmgeo`, `dem`), world building (`terrain`, `facade`, `flora`, `typology`, `texbake`, `weather`, `streetscape`), UI (`ui3d`, `showcase`, `viewcard`, `gauge`, `overlay`, `maptile`), I/O (`net`, `cache`, `tiles`, `geocode`, `png`, `imaging`, `store`, `tz`) and GPU (`gpu3d`, `golden`).
- **Data & tooling** — `data/assets` holds baked runtime assets (star catalog, constellations, comets, terrain tiles, facade kits, flora atlases) generated by `tools/` bakers and `scripts/gen_assets.py`; the 89 art cards live in `data/art/cards`.
- **Build & verify** — Blood 0.0.28 toolchain: `blood build sky.app.main --release` from the repo root, `scripts/package_dmg.sh` builds `SkiesAbove.app` + DMG. Verification: 408 Blood tests, QA capture scripts and a golden matrix (`scripts/captures.py`). The diagram shows the runtime architecture; the offline bake tools and test harness are omitted.


## Roof forms

Facade v0.12.0 meshes thirteen roof forms from `roof:shape` tags (`osmgeo.bldgtags`): flat, gable,
hip, saw-tooth, mansard, distance-field hip (irregular footprints), plus **gambrel, saltbox,
skillion, half-hip, pyramid, cone and spire**; `roof:direction` (compass or degrees) is parsed and
saturation/lightness of tagged colours is clamped by an HSL sanitiser. `typology` v0.2.0 adds
neighbourhood height inference (`guess_height`: median prior or area/density prior, isolated cap,
shed/party-wall/under-stack signals, EUBUCCO merge policy).

## Cities anywhere

Beyond the four baked 350 m sites, Skies Above can build a city on demand from
[OpenFreeMap](https://openfreemap.org) / [OpenMapTiles](https://openmaptiles.org) z14 vector tiles
(`SKY_CITY_TILES=on`, or automatically in a packaged build when `auto` finds no bundled site within
50 km). Tiles are decoded by the pure `vectile` library, mapped to neutral city records by
`maptile` v0.3 (`omt.blood` city decoding), cached per edition (`20261227_080001_pt` default) and fed into the
existing location pipeline (`sky.data.city_tiles` → typology → facade → ground). `SKY_TILE_AT=lat,lon`
sets the location, `SKY_TILE_RADIUS_M` the radius (600 default, 250–1600), `SKY_TILE_EDITION` the
tile edition. Buildings use OpenMapTiles `render_height`/`render_min_height` (guessed 5/0 heights are
resolved by `typology`), roads map `motorway/trunk/primary/secondary/tertiary/minor/service/path`
to the app's carriageway classes, and footprints are clipped to each tile's rect (no duplicates
across buffers; 2 m² cutoff). See `docs/known-issues.md` KI-W17-1 for current limits (no landcover
ground dressing yet, empty vegetation grid, footprint holes dropped).

## Hero buildings (landmark registry)

`data/landmarks/<site>/heroes.json` is the per-site hero-building registry, written by
`plasma/landmark` v0.1.0 (`scripts/discover.py`: OSM buildings carrying Wikidata / Wikipedia /
heritage / architect / height evidence, scored 0..1 by `hero_score` and deduped). `sky.data.load_landmarks`
reads it, `sky.gpu` marks the matching buildings (`hero_marks_from` by OSM ref, `hero_marks_by_footprint`
as the fallback), drops the generic buildings a hero replaces (`filter_hero_masked_bldgs` over
`landmark.mask_new`) and builds marked buildings at hero LOD (`facade.LOD_NEAR`) plus `facade` v0.13
hero extras; the status line gains ` · heroes: N`. Everything sits behind the `SKY_HEROES` gate,
**ON by default since T4.6** — `SKY_HEROES=off` (or `0`/`false`) disables it and reproduces the
pre-hero scene (`phase25/heroes_off.png` is that A/B of `heroes_day.png`). The mask is the
`landmark` v0.2.0 polygon mask (hero footprint ring + 2 m margin band). Registry counts:
chicago 33 (4 roof parts masked, 192 → 188 built / 178 rendered), chicago_lake 6 (157 → 155 /
144), golden 3 (233 → 233), chicago_res 0, chicago_ind 0.
Limits: `docs/known-issues.md` KI-W17-11 (hero names have no sign-atlas cell), KI-W17-12 (no
committed record carries `extras`, so no spire/dome/colonnade geometry builds on real data yet) and
KI-W17-14 (the hero registry, marks and mask only run on the boot site load — a runtime site
switch through `rebuild_ground_for_site` renders the pre-hero scene). KI-W17-13 (the v0.1.0 bbox
mask dropping the TransUnion Building beside the Board of Trade) is resolved by `landmark` v0.2.0,
and KI-W17-15 (the DMG not bundling `data/landmarks/`) is resolved — the 1.10.0 bundle ships the
five site registries and passes `qa_heroes.script` 11/11 (`heroes_n=33`).
QA: `tests/fixtures/phase25/qa_heroes.script` (11/11, `chicago`) plus the three phase25 captures
above; `qa_lake.script` (21/21) carries the two `heroes_n 6` expects for `chicago_lake`.
