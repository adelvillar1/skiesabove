# structures_fetch — OSM structure-tag enrichment (Wave 16 Phase D.1)

Blood CLI tool: one Overpass query per site → filtered building tags asset for
Phase A (real heights, floor counts, roof shape/material, typology overrides,
and sign words). Pure logic in `src/structures_fetch.blood`; the only effectful
calls are Plasma `net.get` (curl transport) and `std.sys.Fs` writes.

## What it fetches

Per site, `osmgeo.query_buildings(bbox_of_radius(centre, radius))` builds the
Overpass QL (`way["building"](s,w,n,e); out tags geom;`), fetched through
`net`, validated + footprint-parsed with `osmgeo.parse_overpass`, and joined
with a `std.json.Cursor` pass that keeps the 18 structure tags:

```
height, building:levels, min_height, roof:height, roof:levels, roof:shape,
roof:material, building:material, building:colour, shop, name, brand, amenity,
tourism, office, craft, leisure, building
```

Sites (mirror `tests/fixtures/loc/<site>/site.json`):

| site | lat | lon | radius m |
| --- | --- | --- | ---: |
| chicago | 41.8781 | -87.6298 | 350 |
| chicago_res | 41.9680 | -87.6750 | 350 |
| chicago_ind | 41.83070 | -87.71857 | 350 |
| golden | 39.7555 | -105.2211 | 350 |
| chicago_loop | 41.878181 | -87.629317 | 800 |

`chicago_loop` is derived (no committed `site.json`): the phase18 `loop`
camera view is the chicago centre + view `(x=+40 m, z=-9 m)`
(`tests/fixtures/phase18/NOTES.md`); the radius is widened to 800 m so the
Loop tower cluster's Overture `building_part` rows share one bbox with the tag
asset.

## Output

`data/assets/osm_tags/<site>/osm_tags.json` + `osm_tags.sha256`:

- site metadata: centre, radius, bbox `[s,w,n,e]`, endpoint, `osm_base`
  (Overpass `osm3s.timestamp_osm_base`), generator, the QL query, `tag_keys`;
- `coverage`: per tag `{count, share}` plus a combined `shop|name` row;
- `buildings`: `{osm_id: "way/N", cx, cz, ring_n, area_m2, ring: [[x,z],...],
  tags: {…}}` sorted by way id. Frame is the app/osmgeo world frame: **x east,
  z south** (osmgeo `Pt2.y` is north, negated on output) — the same frame as
  `tests/fixtures/loc/<site>/buildings.json` rings, so Phase A can match by
  `osm_id` (the fixture bundles carry it) or by ring containment.

Compact by design: tags-only rows, coordinates at 0.1 m. The raw Overpass
geometry response is not committed (the fixture `buildings.json` already ships
the extracted footprints, and keeping both would duplicate megabytes); the
asset records the exact query + `osm_base` stamp for provenance instead.

## Run

The tool must be a `workspace.blood` member to check/run (Plasma `net` and
`osmgeo` resolve as workspace members). The Wave 16 data phase intentionally
does **not** edit the repo root manifest (data-phase scope). To run it, add
`"tools/structures_fetch"` to `workspace.blood` (or run from a scratch
workspace that lists `plasma/*` + this package), then:

```sh
blood check .
blood run --release structures_fetch.main -- --all
blood run --release structures_fetch.main -- --site chicago_loop
```

Flags: `--site <name>` (repeatable), `--all`, `--out <dir>` (default
`data/assets/osm_tags`), `--endpoint <url>` (default overpass-api.de).

Verified for Wave 16 in a scratch workspace (`plasma/* + tools/structures_fetch`,
`blood check` ok); five sites fetched sequentially with an 8 s Overpass pause.

## Data licence

© OpenStreetMap contributors, ODbL 1.0 — https://www.openstreetmap.org/copyright

Coverage results and the tag→policy proposal: `notes/osm_coverage.md`.
