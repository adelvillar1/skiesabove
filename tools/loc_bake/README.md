# tools/loc_bake — offline location-data bake (Wave 11)

Offline bake of the per-site location bundles the app reads for building
typology and vegetation density:

    Overture Maps Buildings + OSM Overpass + ESA WorldCover + Mapzen terrarium DEM
       ->  tests/fixtures/loc/<site>/{buildings.json, veg_density.json, site.json, SOURCES.md}
       ->  tests/fixtures/loc/bake_manifest.json
       ->  tests/fixtures/dem/<site>/<z>_<x>_<y>.png            (new sites: chicago_res, chicago_ind)

Only stdlib Python ships in the repo; two extract steps need dev-only packages
(`uv run --with duckdb …`, `uv run --with rasterio …`). Nothing at runtime
depends on them and no test reads Parquet or GeoTIFF — tests read the committed
JSON/PNG fixtures only. Raw extracts (`raw/`) and the NC validation reports
(`validation/`) are gitignored scratch.

## Sites (plan D14)

| Site | Centre (lat, lon) | Buildings | Veg cells | DEM tiles |
|---|---|---|---|---|
| `chicago` | 41.8781, −87.6298 (Loop) | 192 | 400 (20×20 @ 250 m, ±2.5 km) | 12 (4×3) |
| `chicago_res` | 41.9680, −87.6750 | 493 | 400 | 16 (4×4) |
| `chicago_ind` | **41.83070, −87.71857** (re-centred 2026-12-27 from 41.826,−87.718) | 70 | 400 | 12 (4×3) |
| `golden` | 39.7555, −105.2211 | 233 | 400 | 16 (4×4) |

`chicago_ind` moved 525 m north to the industrial cluster: the pinned point had
29 buildings / 4.6 % footprint; the re-centred disc has 70 buildings / 36.4 %
footprint coverage, 139,954 m² total, a 95,545 m² / 35 m warehouse and 14
`industrial` footprints.

## Dependencies

| Step | Runtime | Why |
|---|---|---|
| `extract_overture.py` | `uv run --with duckdb python extract_overture.py` | Parquet over S3 (httpfs + spatial); stdlib cannot read Parquet |
| `extract_osm.py` | `python3` (stdlib) | Overpass POST (1 query/site, 15 s pause between sites) |
| `extract_worldcover.py` | `uv run --with rasterio python extract_worldcover.py` | COG HTTP-range reads (rasterio 1.5.2 + numpy) |
| `dem_tiles.py` | `python3` (stdlib) | terrarium z14 census / download + stdlib PNG decode (base/relief check) |
| `build_bundles.py` | `python3` (stdlib) | project, merge, grid, write bundles + manifest + report |
| `gba_validate.py` | `python3` (stdlib) | **validation only** — stream GBA.LoD1 tile, keep our OSM ids |
| `gba_compare.py` | `python3` (stdlib) | **validation only** — `validation/gba_validation.{json,md}` |

Nothing shipped depends on duckdb/rasterio; tests never read Parquet.

## Order of operations (re-bake everything)

```sh
cd tools/loc_bake
uv run --with duckdb python extract_overture.py       # ~9 s for 4 sites
python3 extract_osm.py                                # 1 query/site, 15 s pause, ~8 s fetch
uv run --with rasterio python extract_worldcover.py   # ~6 s (COG range reads)
python3 dem_tiles.py                                  # z14 census -> raw/<site>/dem_tiles.json
python3 dem_tiles.py download chicago_res chicago_ind # (only needed for new sites) -> tests/fixtures/dem/<site>/
python3 build_bundles.py                              # -> tests/fixtures/loc/<site>/ + bake_manifest.json
```

Outputs: `tests/fixtures/loc/<site>/{buildings.json, veg_density.json, site.json, SOURCES.md}`,
`tests/fixtures/loc/bake_manifest.json`, and `validation/bake_report.json` (scratch).
`dem_tiles.py download` also writes `raw/<site>/dem_tiles.json` with the decoded
centre elevation / relief. The committed Chicago (12 tiles) and Golden (16)
DEM sets came from the same dataset and backfill the census figures.

`build_bundles.py` is deterministic: the same raw extracts give byte-identical
`buildings.json` / `veg_density.json` (verified by re-running; only the
`ran_at` / `generated_at` timestamps in `site.json` / `bake_manifest.json` change).

## Raw extracts (`raw/<site>/`, gitignored)

| File | What |
|---|---|
| `overture_buildings.json` | Overture `type=building` rows in the 350 m bbox: `id, name, class, subtype, height, num_floors, min_height, roof_shape, has_parts, level, min_floor, facade_material, roof_material, roof_height, sources_json, wkb` (hex) + STAC partition id, parquet URI, scan seconds, query |
| `overture_parts.json` | Overture `type=building_part` rows in the bbox: `id, building_id, height, min_height, num_floors, roof_shape, level, wkb` |
| `osm.json` | `{meta, data}` — untouched Overpass JSON (`out tags geom`) + endpoint, query, osm3s timestamp, bytes, seconds |
| `worldcover_cells.json` | per-cell WorldCover 10 m class pixel counts + fractions (raw), tile url, window |
| `dem_tiles.json` | z14 tile list (name/x/y/url/status/bytes) + decode check (or download decode stats) |
| `gba_<site>_heights.json` | **validation only** GBA.LoD1 per-OSM-way heights (CC BY-NC) |
| `_stac/` | cached STAC collection/item JSONs used to resolve the parquet partition |

## Overture partition resolution

`https://stac.overturemaps.org/2026-12-16.0/buildings/building/collection.json`
lists 512 spatially-partitioned `type=building` items (one ~500 MB parquet
each; 4.98 M rows / 256 row groups typical). `extent.spatial.bbox[1:]` is the
per-item bbox in item order, so the item covering a site is a pure lookup
(Chicago ×3 → item `00056`; Golden → item `00038`). The duckdb query filters
`bbox.xmin/xmax/ymin/ymax` (row-group pruning on the `bbox` struct) so each
site scans ~0.5–2.5 s. `building_part` is a single 653 MB file (4.77 M rows).

## Bundle schema (written to `tests/fixtures/loc/<site>/`)

Frame: `x = (lon - lon0) * 111320 * cos(lat0)` east, `z = (lat0 - lat) * 111320`
south — identical to Plasma `geodesy`/`osmgeo`; coordinates rounded to 1 cm.

`buildings.json` (array, sorted by `id`):

```
{id, rings: [[[x,z],…]], holes: [[[x,z],…]], class, subtype, levels, height_m,
 min_height_m, roof_shape, has_parts, parts: [{kind, rings, holes, height_m,
 min_height_m, num_floors}], landuse, osm: {building, levels, height, roof_shape,
 material, roof_material, name}|null, source: "overture"|"overture+osm"|"osm",
 osm_id: "way/N"|null}
```

- `levels` is Overture `num_floors` (the bake keeps the contract key name).
- Inclusion: building centroid within 350 m of the site centre (Overture and
  OSM alike). OSM buildings are linked to Overture records by the Overture
  `sources` OpenStreetMap `record_id` (`w<id>@<ver>`), with a ≤ 4 m centroid
  fallback for unclaimed OSM ways; unmatched OSM ways become `source: "osm"`.
- `parts[].kind`: `"tower"` if the part's height (or `num_floors × 3.1`) ≥ 0.8 ×
  building height, `"podium"` if ≤ 0.35 ×, else `"part"` (Overture parts carry
  no class; `kind` is a bake-time derivation from measured heights).
- `landuse`: `landuse` tag of the smallest containing OSM landuse polygon.
- `osm_id` is kept for traceability (also the GBA join key in validation).
- Measured data gaps (all four sites, spike 0c + this bake): Overture
  `roof_shape` and `min_height` are null on every building; `has_parts` is true
  on 8 Loop buildings only (44 part rows); OSM `roof:shape` is present on 12
  residential buildings only. Roof form is therefore a typology prior.

`veg_density.json`:

```
{cell_m: 250, origin_x: -2500, origin_z: -2500, nx: 20, nz: 20,
 index: "iz*nx+ix …", rules: {...}, cells: [ {trees_per_ha, veg_fraction,
 dominant_class, mean_crown_m, class_fracs: {tree, shrub, grass, water, built, bare},
 source, points_per_ha, cover_per_ha, wc_tree_frac, osm_veg_cover, osm_fracs,
 osm_points, osm_tree_row_m, osm_hedge_m, crown_source} ],
 tree_points: [[x, z, crown_m, height_m, species, leaf_type], …],
 tree_rows: [[[x,z],…], …], hedge_m, hedges: [[[x,z],…], …]}
```

Grid rules (plan A6 / `references/osm-vegetation-density.md`):

- OSM veg polygons (natural=wood|scrub|grassland|heath|wetland, landcover,
  landuse forest/meadow/grass/farmland/recreation_ground/village_green/orchard/
  vineyard/cemetery, leisure=park|garden|golf_course|nature_reserve|pitch) are
  rasterised on a 25 m subcell grid (10×10 per cell) with class priority
  wood > scrub > garden > park > grass > pitch — nested/overlapping polygons take
  the higher class, never summed.
- `trees_per_ha = max(points_per_ha, 100 × max(Σ_c frac_c × factor_c, wc_tree_frac))`
  with factors wood 1.0, scrub 0.6, garden 0.4, park 0.35, grass 0.2, pitch 0.05;
  base density 100 trees/ha = closed canopy at 10 m spacing (documented constant).
- `veg_fraction = max(osm_veg_cover, wc(tree+shrub+grass))`.
- `dominant_class`: largest of tree/shrub/grass when ≥ 0.15, else largest class.
- `mean_crown_m`: mean OSM `crown_diameter` (≥ 3 points) → 0.55 × mean OSM
  `height` (≥ 3) → prior of the dominant veg class if its frac ≥ 0.05
  (tree 6.5, shrub 2.0) → 0. (OSM `crown_diameter` is 0 % tagged at all 4 sites
  and `species` 0 %, so the 6.5 m / 2.0 m class priors carry almost every cell.)
- **`tree_points` optional 6th element.** Rows are
  `[x, z, crown_m, height_m, species, leaf_type]`: the first five are the
  contract tuple; `leaf_type` is appended as an **optional 6th element** (kept
  for the A7 species-mix resolver — OSM tags it on ~10 % of Chicago trees, 0–1 %
  elsewhere; `null` when untagged). Consumers that only know the 5-tuple read
  `row[0..5]` and ignore the rest.
- WorldCover class map (v100 3-degree tiles **N39W090** Chicago, **N39W108**
  Golden): 10 tree (+95) → tree; 20 → shrub; 30, 40, 90, 100 → grass; 50 → built;
  60, 70 → bare; 80 → water.

`site.json`: `{name, lat, lon, radius_m, dem_zoom, frame, bake: {tool,
overture_release, overpass_server, overpass_timestamp, esa_layer, ran_at}, counts}`.

`SOURCES.md`: table of dataset / layer / licence / NOTICE attribution line /
record count + the measured Overture licence note + the layers actually in the
fixture + the GBA NC exclusion note + the optional 6th `tree_points` element note.

`bake_manifest.json`: tool + Overture release + frame + notes + per-site lat/lon,
350 m bbox, veg-grid bbox, Overture partition item/parquet URIs, scan/fetch
seconds, Overpass query + timestamp, WorldCover tile/url, DEM tile count/bytes/
range, raw extract sha256/bytes, bundle sha256/bytes, timings, `generated_at`.

## Licence guard (GBA is CC BY-NC 4.0 — validation only)

GlobalBuildingAtlas heights (`GBA.Height`, `GBA.LoD1`, CC BY-NC 4.0) are
**never** written into a bundle. `build_bundles.py` never reads `raw/gba_*`;
`gba_validate.py` / `gba_compare.py` only write `raw/gba_*_heights.json` and
`validation/gba_validation.{json,md}` (both gitignored) and never touch
`tests/fixtures/`. Guard: `grep -c gba tests/fixtures/loc/*/buildings.json
tests/fixtures/loc/*/veg_density.json` → 0; `tests/wave11p2_tests.blood` asserts
no `gba` key exists in any bundle.

## Licences (measured, not assumed)

- **Overture Maps Buildings** — release `2026-12-16.0`, buildings theme:
  **ODbL-1.0** (STAC collection + every feature `sources[]`; other Overture
  themes publish CDLA-Permissive-2.0). Attribution line in each `SOURCES.md`.
- **OpenStreetMap** (Overpass) — ODbL 1.0, © OpenStreetMap contributors.
- **ESA WorldCover 10 m v100 (2020)** — CC BY 4.0.
- **Mapzen terrarium DEM** — Mapzen/OpenStreetMap attribution.
- **GlobalBuildingAtlas** — CC BY-NC 4.0, validation only, excluded.

## roads.json (Wave 11 Phase 5 / 5.2)

`extract_roads.py` writes `tests/fixtures/loc/<site>/roads.json` from the raw
Overpass extract (`way["highway"~(residential|tertiary|secondary|primary|
service|unclassified|footway|living_street)](around:350); out tags geom;`,
projected to local metres with `sites.project`; raw kept under
`raw/<site>/roads.json`, gitignored). Schema v2:

    {
      "site": "chicago_res",
      "radius_m": 350.0,
      "frame": "osmgeo local metres (x east, z south)",
      "class_order": ["primary","secondary","tertiary","residential",
                      "unclassified","living_street","service","footway"],
      "width_hint_m": { "primary": 14.0, "secondary": 11.0, "tertiary": 8.5,
                        "residential": 7.0, "unclassified": 6.5,
                        "living_street": 6.0, "service": 5.0, "footway": 0.0 },
      "lane_class": { "unclassified": 0, "service": 1, "residential": 2,
                      "living_street": 3, "tertiary": 4, "secondary": 5,
                      "primary": 6, "footway": 7 },
      "counts": { "roads": 303, "by_class": { ... }, "points": 1361,
                  "oneway": 24, "width_tag": 0 },
      "overpass": { "endpoint": "...", "timestamp_osm_base": "..." },
      "roads": [
        { "id": "way/4388625", "class": "residential", "lane_class": 2,
          "oneway": true, "name": "North Hermitage Avenue",
          "width_m": 7.0, "width_source": "class",
          "points_xz": [x0, z0, x1, z1, ...] },
        ...
      ]
    }

- `class` — raw OSM `highway` value; `lane_class` — terrain `LANE_CLASS_*`
  code (`road_is_path_class(7)` on footways/paths: the app draws no
  carriageway, junction or paint for them).
- `width_m` — parsed OSM `width` tag (feet-inches `26'0"`, metres `12`,
  `12.5 m`, `26 ft`; `width_source: "tag"`) clamped to the terrain class range
  by `road_way_width`, else the class default `road_width_for_class`
  (`width_source: "class"`). Class defaults: primary 14.0, secondary 11.0,
  tertiary 8.5, residential 7.0, unclassified 6.5, living_street 6.0,
  service 5.0, footway 0.0.
- `oneway` — OSM `oneway` (`yes`/`true`/`1`/`-1` → true; `reversible` stays
  false).
- Ways sorted by OSM id; points in the osmgeo local frame; content
  deterministic (no timestamps besides the Overpass base time). Re-bake all
  sites from the raw extracts without network:
  `python3 tools/loc_bake/extract_roads.py --from-raw` (per-site stats:
  chicago 777 ways / 139 oneway / 9 width tags; chicago_res 303 / 24 / 0;
  chicago_ind 51 / 2 / 0; golden 448 / 42 / 2).
- No node ids: Overpass `out geom` carries none; shared OSM junction vertices
  are coordinate-identical and the terrain network clusters vertices within
  0.5 m.

