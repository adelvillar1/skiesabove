# Borrowing city-3d's approach for Skies Above's cities — deep analysis

Source studied: [danimarindev/city-3d](https://github.com/danimarindev/city-3d), clone at
`4e144b9` (MIT). The client city builder is ~7.4k lines of TypeScript in
`src/lib/city-maker/`; landmark tooling is ~2.3k lines in `tools/landmarks/`.

**Short answer.** Yes — but only a slice of it. city-3d is a *diorama generator*
(orbit camera on a lettered plinth, stylised studio palettes, no textures), while
Skies Above is a *first-person, topocentric viewer* judged at eye height (1.7 m) with
a "high-end CG" realism bar. Its art direction, flat-colour procedural facades and
canvas ground are **not** worth borrowing. What *is* worth borrowing is its **data
pipeline and urban heuristics**: live Mapbox Vector Tile ingestion for any city,
neighbourhood height inference, EUBUCCO registry heights, the OSM Simple-3D-Buildings
roof/material tag interpreter, the terrain-seated foundation logic, flat level water
with banks, the curated landmark tier + compact model format + bulk discovery, and a
few atmosphere systems (cars with light trails, boats, snowfall).

---

## 1. What city-3d actually does (verified from source)

### 1.1 Data & area
- **Live vector tiles** from OpenFreeMap (`SOURCE = https://tiles.openfreemap.org/planet`,
  MapLibre/OpenMapTiles schema, z14) decoded in a worker with `@mapbox/vector-tile`
  + `pbf` (`source.ts`, `model.worker.ts`). A square of 250 m–1.6 km is fetched;
  Mercator maths and local-metre framing in `area.ts`.
- **Layers consumed** (`tiles.ts`): `place` (town naming by class reach), `building`
  (`render_height`, `render_min_height`, skip `hide_3d`, skip area < 2 m²),
  `landcover`, `landuse`, `poi` (pitches), `water` (drops `ocean` polygons that
  swallow >90 % of homes: `drowned()`), `waterway`, `aeroway`, `transportation`
  (`oneway`, `layer`, `brunnel`). Neighbouring-tile overlap is sliced out
  (`slice()`), so features are not duplicated.
- Tiles cut buildings and features: clipped pieces are **rejoined across tile seams**
  with a union-find on shared border stretches (`join()`), so split buildings share one
  height, colour and roof datum (`foundation` pointer in `Block`).
- **EUBUCCO** heights: optional 30 GB PMTiles (z14), range-fetched per place with a 4 s
  patience (`heights.ts`); a footprint is looked up with ≥40 % sample coverage, median
  wins, floor-count-only countries (`height % 2.5 == 0`) are corrected ×1.2, and match
  failures simply fall back to guesses.
- Search: Photon geocode; share links encode place/area/style.

### 1.2 Buildings: heights, inference and massing
- Heights come mostly from OpenMapTiles `render_height`; OpenMapTiles writes `5` when
  OSM has neither height nor levels (`guessed = height === 5 && base === 0`).
- **Height inference** (`guessHeight`, `neighbourhood` in `tiles.ts`): 100 m cells
  aggregate built share → `town` (0..1) and the median height of *known* neighbours
  (`usual`, only if >11 known and >50 % known). Guess = `usual × (0.7..1.3)` clamped
  4.5–30 m; otherwise a function of footprint area and `town`. Isolated buildings are
  capped by `sqrt(area)` ("a kiosk among blocks is not a tower").
- **Context**: party walls record the neighbour's height (`meet()`, `beside[]`), so
  hidden walls behind a taller neighbour are skipped; `stack()` marks buildings that
  stand under a tower (roof clearances); large low sheds get a blind facade.
- Geometry is polygon extrusion + procedural roofs (`roofs.ts`): `ridged()` gable
  (4/6-sided rings, L-shapes split into two ridge wings), probabilistic hip, `skirted()`
  inset slopes for arbitrary rings (0.18–0.45 of wing width, ≤6 m), flat roofs with
  roof plant/stairs/skylights (`boxes()` aligned to the longest wall). Pitched-roof
  likelihood is a latitude/longitude "roof culture" function (`pitchedUpTo`) and
  steepness 0.85 north / 0.6 south.

### 1.3 Facades, ground, shade — the "no textures" studio look
- **Facade shader** (`facade.ts` + `mesh.ts`): one mesh, per-vertex `tag` (palette
  index + seed bits on roofs), UVs are *window counts* (u = windows along wall,
  v = storeys). MeshStandardMaterial `onBeforeCompile` injects: terrain height lookup,
  procedural window grid with per-building `windowStart(seed)` and non-integer u to
  share windows on round towers, per-look glass / lit fraction (day 0, sunset 0.05,
  snow 0.3, night 0.5), lamp light decaying with height (9 m), sky-openness AO from a
  precomputed shade map.
- **Walls de-duplication** (`walls.ts`): coplanar overlapping walls (party walls,
  overlaps, cut seams) are interval-subtracted so the taller one draws — no z-fighting.
  Ring corners are simplified except party-wall corners (`corners()`).
- **Shade map** (`shade.ts`): 384² height field (terrain + upward solid triangles +
  tree crowns) blurred into sky-openness and lamp-glow textures; plus a 224² table
  shadow map. Cheap, stable studio AO without shadow maps for diffuse fill.
- **Ground** (`ground.ts`): one top-down Canvas2D atlas (≤4096²) painted per look —
  land, land-use zones, green, pitches, water carved (`destination-out`), pavements
  (width+5 m), roads by class width table, runway, lane lines, junction discs, zebra
  crossings from the street graph (`markings.ts`), rails, night lamp pools
  (`source-atop`) — then draped on the terrain mesh in the shader (`grounded()`)
  with a DEM texture. Roads are texture, not geometry, so they always follow the
  same triangles as buildings and trees.
- **Terrain** (`elevation.ts`): Mapterhorn WebP (512², 2.5 s) → Mapzen Terrarium
  (256², 4.5 s) fallback; isolated DEM spikes rejected (Manhattan voids), 1 px
  Gaussian, bilinear sample to a 96/128-segment grid; flat fallback if no DEM.
  `elevationOf()` interpolates on the actual mesh triangle diagonal; `profile()`
  splits building wall edges at grid lines so foundations sample exactly the surface.
- **Look presets** (`looks.ts`, `daylight.ts`): five complete palettes (Snow, Day,
  Sunset, Night, Blueprint) + 24 h-in-10 s animation; Blueprint is a toon/trace ink
  look (`trace: true`).
- **Life** (`streets.ts`, `life.ts`, `trees.ts`, `boats.ts`): street graph built by
  snapping line ends <1.5 m (`joinStreets` + `addJunctions`); deterministic car trips
  every 0.25 s on a 180 s loop (≤300 box cars, headlights and light trails at night);
  trees scattered from a Canvas2D mask (density from landcover, buildings painted red,
  streets buffered, water carved) with species by latitude/coast (round/fir/palm,
  low-poly merged mesh, snow on upward normals); boats sailing on water polygons;
  GPU snowfall points shader.
- **Landmarks** (`landmarks.ts`, `tools/landmarks/`): two tiers —
  59 hand-written code models in a modelling DSL (`models/*.ts`, ~472 KB, built from
  primitives: boxes, domes, arcades, beams), and **48,717 map-derived models** built
  by `from-map.ts`/`osm.ts` from OSM `building` + `building:part` + `roof:shape` +
  colours: a full Simple-3D-Buildings interpreter (gabled, half-hipped, cross-gabled,
  gambrel, saltbox, butterfly, sawtooth, round, skillion/lean_to/shed with
  `roof:direction` compass, dome with oculus, onion, pyramid/cone/spire, hipped,
  mansard; material-name → colour map; HSL sanitiser; sacred-window panes;
  covered-wall occlusion; starred/convex ring tests for tip roofs), grouped under
  parent buildings, with masks that delete the map buildings underneath and trees
  planted on crowns. Bulk discovery is Python (osmium + shapely) over Geofabrik /
  BBBike extracts, selecting named Wikidata/Wikipedia/heritage places with ≥32
  triangles of detail and de-duplicating. The binary is tiny: 4-byte JSON header +
  int16 coordinates at 0.05 m unit + uint16 indices + uint8 paint per triangle
  (colour index; +128 = window rows; special `glass`), stored gzipped and served from
  SQLite with FTS5 + a cell index (`database.ts`, `catalogue.ts`, `nearUrl`).
- **Extras**: STL 3D-print exporter (80/120/160 mm, 2.4 mm base, 4 samples/mm
  rasterisation of terrain/water/buildings, roads engraved, spire preservation),
  GLB export, WebCodecs 24 h video, server-rendered share cards from the same
  geometry (`card.ts` + Sharp), CSP nonces.
- **Renderer** (`scene.ts`): Three.js WebGL, PCF 4096² shadows baked only on look/city
  change, Neutral tone mapping, fov 26 orbit camera, merge-by-material meshes,
  `compileAsync` warm-up. No LOD — the whole square is built and merged per load.

---

## 2. Where Skies Above is today (grounded comparison)

| Aspect | city-3d | Skies Above (v1.6.0) |
|---|---|---|
| View | orbit diorama on plinth, fov 26 | first-person topocentric, eye 1.7 m, fov 66, sky is the hero |
| Coverage | **any city on Earth** via live OpenFreeMap tiles + Photon | **4 baked 350 m sites**: chicago (192 buildings), chicago_res (493), chicago_ind (70), golden (233) |
| Data build | runtime tile download, no cache beyond browser | offline `tools/loc_bake`: Overture Buildings + Overpass + ESA WorldCover + Mapzen DEM; Overture `attach.json`/`parts.geojson` (2.3 MB), `osm_tags` (648 KB), roads 51–777 lines/site, tree points up to 14 211, 400 veg cells |
| Buildings | procedural flat-colour walls + shader windows; 7 styles by seed | `facade` v0.11: 7 textured styles × 4 variants, fitted window grids with recessed openings, doors, storefronts, cornices/parapets/balconies/quoins, sign kit atlas (15 words, 2048² BCn), curtain-wall pane fill for glass towers, OBB gable/hip, DF hip, saw-tooth, mansard, flat roofs; LOD ≤130 m / ≤400 m; relief ≤80 m; `typology` archetypes from Overture class + OSM tags; Overture parts enrichment (podium/tower/wing) |
| Ground | canvas atlas draped on DEM | `ground_gpu` (9k lines): baked chunk material v4 BCn terrain tiles, road ribbons/junction/kerb/sidewalk/tactile meshes (`roads_net`), decal strips, aprons; `terrain_building_base(hf, cx, cz, w, d)` seats buildings on DEM |
| Water | level plane + banks + boats | **none** (only a veg-density water fraction; Chicago Loop 350 m does not reach the lake) |
| Landmarks | 59 code models + 48 717 map-derived, catalogue/search | none; landmarks come only from generic building pipeline |
| Shading | studio palettes + precomputed shade/AO map, PCF shadows | renderer v2 HDR, TAA v3/SSAA, deferred ambient (G-buffer AO), planar glass, sign spill, real-time shadows; `gpu3d` Metal |
| QA | bun tests + smoke | 385 Blood tests, QA scripts, change-scoped capture manifest, golden matrix; perf gates p95 ≤16.7 ms, 500 MiB ceiling, DMG ≤175 MB |
| Offline | needs internet to explore new places | offline-safe, cached tiles, committed assets |

The last rows matter: our visual bar is **above** what a flat-colour procedural facade
and a 4096² canvas ground can deliver at 1.7 m eye height, and our renderer/QA/perf
envelope is already tighter. Borrowing city-3d's *art direction* would be a regression.
Borrowing its *data plumbing and urban inference* closes exactly the gaps we have:
arbitrary-city coverage, real heights, roof variety, terrain correctness, water, and
skyline identity (landmarks).

---

## 3. Technique-by-technique borrowing verdict

| Technique (city-3d) | Value for Skies Above | Effort | Verdict / how it lands |
|---|---|---|---|
| Live **MVT vector tiles** (OpenFreeMap, OpenMapTiles schema) + tile stitching | **Very high** — removes the 4-site limit; any city, bounded download | M (new Blood lib) | **Borrow.** New plasma lib (`vectile`/extend `maptile`): protobuf PBF + MVT geometry commands + ring classification, ~400–600 lines; uses existing `net`/`cache`/`tiles`. Feed decoded `building`/`building:part`/`transportation`/`landuse`/`water` into the existing `loc` bundle schema → `typology` → `facade`. Keep tiles content-addressed in the store cache; pin the OpenFreeMap edition in fixtures for deterministic QA. |
| Tile-cut **building seam joining** + duplicate street slicing | High | S | **Borrow** with tiles: union-find on border stretch + slice; without it a tile-cut building gets two roofs. |
| **OpenMapTiles tag tables**: `render_height`/`render_min_height` policy, `hide_3d`, `roof:shape` profile set, `roof:direction`, `building:colour`, material→colour map + HSL sanitiser, `height` in feet (`metres()`) | **High** — more real roofs/colours for real data | S | **Borrow** into `typology` + `facade` roof families (we already have gable/hip/DF hip/saw-tooth/mansard; add gambrel/saltbox/skillion/dome/onion/pyramid/spire profile tables + tag parsing). Don't take their flat-colour rendering; only the interpretation. |
| **Neighbourhood height inference** (`guessHeight`, `neighbourhood`, party-wall `beside`, `stack` under-detection, isolated cap) | Medium–High — plausible skylines where height is missing | S | **Borrow** as a pure helper in `typology` (or `osmgeo` height policy): 100 m cells, median of known neighbours when ≥50 % known, built-share density prior. Pure functions, easy deterministic tests. |
| **EUBUCCO** heights (PMTiles z14, sample median, ×1.2 storeys, 4 s patience) | Medium (Europe only; adds registry-grade heights) | M | **Optional enrichment** in `tools/loc_bake` or first-run fetch: PMTiles directory parsing is small; cache per site. Overture already carries heights widely, so this is a fallback for Europe. |
| **Terrain-seated foundations**: edge `profile()` split at grid lines/diagonals; datum = highest ground on footprint; foot = lowest − 0.75 m; basement below slope | High (ground-level correctness on Golden slopes / Chicago grade changes) | S–M | **Verify + extend.** We already call `terrain_building_base(hf, cx, cz, w, d)`; check whether it samples the footprint ring's max/min like `foundations()` or just the centre. If centre-only, port the ring-profile datum & skirt. |
| DEM **single-pixel spike rejection** before smoothing | Medium (Manhattan-style voids) | S | **Borrow** into the DEM decode path if not already handled (we use Mapzen terrarium z14). |
| **Level water + banks + shoreline + shallow/sheen** | **High** for waterfront cities (Chicago lakefront, rivers) | M | **Borrow the model:** flat plane at a local datum + bank strip 0.65 m; reuse our planar-reflection pass instead of their shader sheen; extend sites beyond 350 m to reach Lake Michigan. |
| **Landmark tier system**: curated code models + map-derived models, mask replacing map buildings, compact binary, SQLite FTS5 catalogue, bulk discovery (`osmium`+`shapely`) | Medium–High for skyline identity; Low as-rendered | M–L | **Borrow the system, not the solids.** At our fidelity, "landmarks" = bespoke/enriched hero buildings (curated footprints/parts, facade kits, real signs) + a registry built by a port of their discovery pipeline (Wikidata/Wikipedia/heritage + detail threshold). Compact int16/uint8 format is a good reference for a site bundle; rendering stays in `facade`/`gpu3d`. |
| Street graph → **cars with light trails**, boats, GPU snowfall | Medium (night ambience / winter weather) | M / M / S | **Borrow later:** deterministic trips on our road graph with emissive trails (night), boats on the water plane, snow tied to the existing weather/cloud deck. Keep out of determinism-critical captures behind an env switch. |
| **Precomputed shade map** (384² sky openness + lamp glow) | Low–Medium (we already run deferred ambient AO; MO needs no temporal noise) | S–M | **Evaluate only if AO cost/quality regresses**; our AO issues are glazing over-darkening, not missing occlusion. |
| **Look presets / day-cycle / Blueprint toon** | Low (art direction mismatch) | — | **Skip** art presets (we have real sky/ephemeris; a "day in 10 s" demo mode is a cheap extra). |
| **Canvas ground atlas** | Low (4096² over 1.6 km ≈ 0.4 m/px; we have BCn chunk tiles) | — | **Skip**; keep mesh roads/decals. Their **lane/junction/crossing marking rules** are a clean reference if we revisit markings. |
| **Procedural UV-window facades** | Low at 1.7 m (fine on a diorama) | — | **Skip**; our kit atlas + curtain wall is the right call. |
| Orbit camera, plinth, solid cutaway, STL 3D-print, GLB, share cards, 24 h video | Low / fun extras | — | **Skip** for now (STL print export is the only tempting toy; not core). |
| Soft **PCF shadows-only-on-change** trick | Low (we have TAA + real-time shadows) | — | Skip. |

---

## 4. What NOT to take (and why)

1. **The stylised studio look** (five palettes, flat colours, trace/blueprint mode):
   a diorama art direction. Skies Above's value is a physically-grounded topocentric
   sky and realistic ground; adopting pastel palettes would break the fidelity bar.
2. **Procedural flat facades with shader windows**: cheap and clever for a toy city,
   but at street level our textured kits, recessed openings, storefronts, signs,
   curtains and relief already exceed it. Porting their UV-count trick would replace
   better pixels with worse ones.
3. **One-canvas ground texture**: resolution collapses at 1.6 km; also loses normal/ORM,
   parallax and BCn streaming that our terrain uses.
4. **Build-the-whole-square-per-load**: city-3d has no LOD and merges the entire city;
   with our 500 MiB ceiling and 16.7 ms frame budget we must stream tile rings
   (near/mid/far) and batch by material — i.e. keep our LOD architecture.
5. **Mandatory online fetch**: city-3d needs the internet to explore. Our app must stay
   offline-safe: cache tiles content-addressed, pin editions for QA, fall back to a
   baked bundle.
6. **Their landmark meshes as-is**: untextured solids with palette colours would clash
   with the app's PBR buildings; reuse the pipeline/format ideas, not the look.

---

## 5. Recommended adoption plan (library-first)

**Phase 1 — Vector-tile cities (highest value).**
New plasma lib (`vectile`) or extension of `maptile`: PBF reader, MVT decode (layers,
features, commands, ring classification), OpenFreeMap template discovery, z14 fetch via
existing `tiles` + `cache`. Decode into `sky.data` types (`OsmBuilding`, parts, roads,
landuse, water, places) and reuse `loc_bake`-equivalent transforms. Port `join()` seam
merging and `slice()` overlap trimming from `tiles.ts`; skip `hide_3d`; sanity filters
(`drowned()`). Success test: open the app on a city with no baked bundle (e.g.
Barcelona or Buenos Aires) and get buildings/roads/landuse from tiles within the
memory/frame envelope.

**Phase 2 — Better buildings from real tags (small, immediate).**
Port the Simple-3D-Buildings interpretation into `typology`/`facade`: height parsing
(feet, levels), `roof:shape` profile tables (gambrel/saltbox/skillion/dome/onion/
pyramid/cone/spire + direction), material→colour map + HSL sanitiser, `building:part`
grouping, and the neighbourhood height inference (`guessHeight`/`neighbourhood`) with
party-wall/under-stack signals. Unit tests are pure and cheap.

**Phase 3 — Ground truth: terrain datum + water.**
Audit `terrain_building_base`: adopt ring-profile datum (max along footprint, foot to
min − 0.75 m) so no corner floats or buries on slopes. Add a level-water plane with
banks for waterfront sites and reuse the planar reflection pass; extend a
`chicago_lake` site to prove it.

**Phase 4 — Skyline identity: landmark registry.**
Adapt `tools/landmarks/{fetch.py,expand.ts}` discovery (Wikidata/Wikipedia/heritage +
detail threshold, dedupe) to produce a per-site "hero buildings" list; represent them
with richer `facade` specs (Overture parts already in `data/assets/overture`) and
optionally code-authored hero models later. Keep masks so map buildings under a hero
are replaced. Do not adopt their flat-colour rendering.

**Phase 5 — Atmosphere (optional).**
Cars with night light trails on the road graph, boats on water, snowfall tied to the
weather deck; keep behind env switches so deterministic captures stay stable.

**Phase 6 — Polish (evaluate).**
EUBUCCO heights for European sites; shade-map AO only if AO cost/quality needs it.

**Attribution.** city-3d is MIT: if any code or tables are adapted verbatim, add a
`NOTICE.md` entry (the repo already has the pattern for the Solar System card),
and keep OSM ODbL / OpenFreeMap / Overture attribution in the footer.

---

## 6. Risks / constraints

- **Blood 0.0.28, no npm**: the decoder and all heuristics must be written in Blood
  (plasma libraries) — the algorithms above are small and deterministic.
- **Memory & frame budget**: thousands of buildings per km² vs today's hundreds;
  tile-ring streaming, LOD bands and per-material batching are mandatory.
- **Determinism**: tile editions drift (OpenFreeMap updates); pin editions in fixtures
  and keep live fetch out of capture tests.
- **Offline-first**: always cache; never make tile/height network calls on the render
  path.
- **Fidelity**: every borrow is about *data and inference*; rendering stays in our
  PBR/BCn/TAA pipeline.
