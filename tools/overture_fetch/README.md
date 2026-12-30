# overture_fetch — Overture building + building_part extract & attach (Wave 16 Phase D.2)

Two stdlib-only Python stages (duckdb only for the parquet scan):

1. `overture_fetch.py` — resolves the current Overture release from the STAC
   catalog (`latest` = **2026-12-16.0** at bake time), scans the public
   `buildings/type=building` and `buildings/type=building_part` GeoParquet over
   S3 httpfs with a bbox filter, and writes **compact GeoJSON** (WGS84,
   6-decimal coordinates) plus `meta.json` and `.sha256` files under
   `data/assets/overture/<site>/`.
2. `overture_attach.py` — joins parts to buildings (`building_id`, then
   footprint containment), classifies parts (podium / tower / wing / part),
   resolves null part heights (tag → floors ratio → parent share → fallback),
   joins OSM tags (`data/assets/osm_tags/<site>/`) and writes `attach.json` +
   `.sha256`: per-building part tables, height-source counts, coverage and a
   `parked` list.

## Run

```sh
# extract (network; duckdb fetched by uv)
uv run --with duckdb python tools/overture_fetch/overture_fetch.py --all
uv run --with duckdb python tools/overture_fetch/overture_fetch.py --site chicago_loop

# attach (offline; stdlib only)
python3 tools/overture_fetch/overture_attach.py --all
python3 tools/overture_fetch/overture_attach.py --selftest   # 11/11
```

`--release <id>` pins a release; default follows the STAC `latest` link.
Sites/radii are in `sites.json` (same table as `structures_fetch`; the Loop
entry is the phase18 loop-view centre with an 800 m radius).

## Output contract

- `buildings.geojson` — feature props: `id, name, class, subtype, height,
  num_floors, min_height, roof_shape, roof_material, facade_material,
  roof_height, has_parts, level, min_floor`; Polygon/MultiPolygon geometry.
- `parts.geojson` — feature props: `id, building_id, height, min_height,
  num_floors, roof_shape, level`.
- `meta.json` — release, centre/radius/bbox, partition item ids + parquet URIs
  + row counts, per-file bytes/sha256, seconds, `fetched_at`.
- `attach.json` — `counts`, `height_source`, `coverage` (app-disc numbers),
  `buildings[{id, name, class, subtype, height_m, levels, roof_shape,
  roof_material, typology, sign_word, osm_id, osm_match_m, parts[...]}]`,
  `parked` rows.

Part height/class rules (deterministic, mirrored in `--selftest`):

- parent `H = max(Overture height, OSM height, OSM levels × 3.1, max part
  height, Overture floors × 3.1)`;
- part top = height tag (absolute) → `part_tag`; else `floors / max(part
  floors) × H` → `floors_ratio`; else largest part `H`, others `0.6 H` →
  `parent_share`/`fallback`;
- part base = `min_height` tag → `min_tag`; else a taller part whose footprint
  contains/overlaps (≥ 0.6) a lower part sits on that part's top →
  `podium_base`; else 0;
- class: `podium` (top ≤ 0.5 H or low floors + ≥ 20 % area), `tower`
  (top ≥ 0.85 H **and** ≥ 8 % area — tiny stair/parapet fragments stay
  `part`), `wing` (bbox aspect ≥ 2.2, 50–85 % H), `part` otherwise.

OSM join: `structures_fetch` carries footprints, so the attach matches by OSM
ring containment of the Overture centroid (closest footprint area wins) and
falls back to a centroid distance ≤ 6 m — 267/270 chicago, 869/897 Loop
buildings matched (mean offset ≈ 1–3 m; `osm_match_m` per row).

## Loop-first iteration (Wave 16 Phase D.4)

| attempt | bbox | part rows | buildings with ≥1 part | multi-part buildings | within the app 350 m disc |
| --- | --- | ---: | ---: | ---: | --- |
| 0 fixture reference (`loc_bake`, 350 m) | 350 m | 84 | 14 | 12 | 44 rows / 8 bldg |
| 1 extract 350 m (`--site chicago`) | 350 m | 84 | 14 | 12 | 59 rows / 10 bldg / 9 multi |
| 2 widen to 800 m (`chicago_loop`) | 800 m | 291 | 63 | 51 | 69 rows / 9 bldg / 8 multi |
| 3 probe 1.2 km | 1.2 km | 471 | — | — | not shipped (no tall gain) |

Attempt 3 is a scan-only probe: 57 of the 59 tall (≥ 100 m) Loop buildings
without parts have **no `building_part` rows upstream at all** in release
2026-12-16.0 (explicit `building_id IN (…)` scan → only Chicago Union Station
4 rows and Fifth Third Center 1 row exist, both just outside the 800 m bbox);
widening to 1.2 km adds ~180 rows of low-rise parts but no tall towers. The
800 m bbox is shipped (compact), and the 57 tall single-mass fallbacks plus the
two flagged-but-rowless buildings are parked in `attach.json.parked`.

## Measured coverage (release 2026-12-16.0)

| site | buildings | height % | floors % | roof_shape % | roof_material % | part rows | part height % | part floors % | parts attached | multi-part | height sources (tag/floors/fallback) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| chicago | 270 | 57.8 | 54.8 | 0.0 | 0.0 | 84 | 14.3 | 100 | 84 | 12 | 12 / 66 / 6 |
| chicago_res | 696 | 88.5 | 50.3 | 2.2 | 0.0 | 0 | — | — | 0 | 0 | — |
| chicago_ind | 133 | 93.2 | 34.6 | 0.0 | 0.0 | 0 | — | — | 0 | 0 | — |
| golden | 317 | 67.2 | 23.0 | 0.0 | 0.0 | 5 | 0 | 0 | 5 | 1 | 0 / 0 / 5 |
| chicago_loop (800 m) | 897 | 55.6 | 47.5 | 1.3 | 0.7 | 291 | 38.5 | 76.3 | 291 | 51 | 112 / 157 / 22 |

Sizes: `data/assets/overture` 2.4 MB total (Loop buildings 583 KB, parts 163 KB,
attach 308 KB; res buildings 380 KB).

## Data licence

Contains data from Overture Maps Foundation, Buildings theme, release
2026-12-16.0 (**ODbL-1.0**, measured from the STAC collection + every
`sources[]` in 2025 — not the CDLA-Permissive assumption some Overture themes
use). © Overture Maps Foundation, 2025.

Full tables, part-class counts and parked items: `notes/overture_coverage.md`.
