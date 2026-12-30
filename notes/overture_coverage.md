# Overture parts + attach — coverage, Loop-first iteration, parked items (Wave 16 Phase D.2)

Tool: `tools/overture_fetch` (`overture_fetch.py` extract, `overture_attach.py`
attach; `--selftest` 11/11). Release resolved from the Overture STAC catalog:
**2026-12-16.0** (`latest` at run time; the same release the `loc` fixture was
baked from). Layers: `theme=buildings/type=building` (partition `00056` for the
Chicago sites, `00038` for Golden) and `theme=buildings/type=building_part`
(global partition `00000`). Assets: `data/assets/overture/<site>/`
(`buildings.geojson`, `parts.geojson`, `attach.json`, `meta.json` + `.sha256`,
2.4 MB total). ODbL-1.0.

## 1. Per-site coverage

| site | bbox radius | Overture buildings | height % | floors % | roof_shape % | part rows | part height % | part floors % | parts attached | buildings w/ parts | multi-part | height source: tag / floors / fallback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| chicago | 350 m | 270 | 57.8 | 54.8 | 0.0 | 84 | 14.3 | 100 | 84 | 14 | 12 | 12 / 66 / 6 |
| chicago_res | 350 m | 696 | 88.5 | 50.3 | 2.2 | 0 | — | — | 0 | 0 | 0 | — |
| chicago_ind | 350 m | 133 | 93.2 | 34.6 | 0.0 | 0 | — | — | 0 | 0 | 0 | — |
| golden | 350 m | 317 | 67.2 | 23.0 | 0.0 | 5 | 0 | 0 | 5 | 1 | 1 | 0 / 0 / 5 |
| chicago_loop | 800 m | 897 | 55.6 | 47.5 | 1.3 | 291 | 38.5 | 76.3 | 291 | 63 | 51 | 112 / 157 / 22 |

Within the app's 350 m building disc (centroid test, the buildings Phase A
draws): chicago 193 buildings / 59 part rows / 10 with parts / 9 multi;
chicago_loop 192 / 69 / 9 / 8; golden 233 / 0 (the one part building sits
outside the disc); res 493 / 0; ind 70 / 0.

Part classes (all rows): chicago tower 15, podium 24, wing 1, part 44;
chicago_loop tower 75, podium 69, wing 8, part 139; golden 5× part/tower-class
(one terrace, all fallback). Base sources: `min_tag` covers 70/84 (chicago) and
215/291 (Loop); `podium_base` covers 14 and 76 — i.e. most towers get a real
podium base from geometry, the rest start at ground.

## 2. Loop-first iteration log (D.4)

| attempt | change | part rows | buildings ≥1 part | multi-part | within 350 m | outcome |
| --- | --- | ---: | ---: | ---: | --- | --- |
| 0 | `loc_bake` fixture reference (`tests/fixtures/loc/chicago`) | 84 | 14 | 12 | 44 rows / 8 bldg | baseline reproduced |
| 1 | fresh extract at 350 m (`--site chicago`) | 84 | 14 | 12 | 59 rows / 10 bldg / 9 multi | +2 buildings vs fixture: inclusive bbox (fixture filters by centroid) |
| 2 | widen bbox to 800 m (`--site chicago_loop`) | 291 | 63 | 51 | 69 rows / 9 bldg / 8 multi | shipped; tall towers at 150–300 m enter |
| 3 | probe 1.2 km (scan only) | 471 | — | — | — | not shipped: +180 low-rise rows, no tall gain |

Attempt 3 evidence: an explicit `building_id IN (…)` scan of the part
partition for the 59 tall (≥ 100 m) Loop buildings that attached no parts found
rows for only 2 — Chicago Union Station (4 rows) and Fifth Third Center (1 row),
both just outside the 800 m bbox. The other 57 have **no `building_part` rows
in release 2026-12-16.0 at all**, so widening cannot recover them; they are
parked as single-mass fallbacks (below).

Height distribution (attempt 2 tuning): part height tag wins where present
(112/291 Loop, 12/84 chicago); `floors / max(part floors) × H` fills the rest
(157 Loop, 66 chicago); `fallback` only where neither exists (22 / 6).
Podium bases come from `min_height` tags (none in this data) or from the top of
an enclosing lower part (76 Loop, 14 chicago). A first pass that classified
by height alone promoted 60–64 m² stair/parapet fragments to towers; the
area-share gate (tower needs ≥ 8 % of the building footprint) fixed it — e.g.
190 South Lasalle now resolves to one 1,841 m² tower + four fragments + one
151 m² podium instead of six towers.

Spot checks (attach.json):

| building | H m | parts | resolution |
| --- | ---: | ---: | --- |
| Chicago Board of Trade | 184 | 6 | main block podium 85.9 m (21 floors), tower part 94 m on it, 4 m pinnacle `part_tag` |
| Citadel Center | 180 | 6 | two towers (180 / 177 `part_tag`), podiums 46.2 / 13.9 m from floors |
| 190 South Lasalle | 175 | 6 | 1,841 m² tower 175 m + 4 fragments `part` + 151 m² podium |
| Palmer House Hilton | 59.1 | 12 | towers 55–57 m on podium 13.6–15.9 m |
| Willis Tower (Loop) | 527 | 27 | 4,909 m² tower 527 m, podium stack 10/20/200/260 m, antenna parts 442–527 m |
| Aon Center (Loop) | 346 | 1 | single part `part_tag` 346 m |

OSM join (used for typology/sign words/height priors): ring-containment match
then centroid ≤ 6 m — 267/270 chicago, 869/897 Loop, 127/317 golden,
137/696 res, 16/133 ind buildings matched (mean centroid offset 1–3 m;
`osm_match_m` recorded per row). Matching by ring (not nearest centroid) was
required: nearest-centroid gave Board of Trade → The Rookery (11.3 m away).

## 3. Parked items (with numbers)

- **57 tall Loop buildings (≥ 100 m) with no upstream parts** — single-mass
  fallback; named majors: Two Prudential Plaza (303 m), 150 N Riverside (229),
  UBS Tower (198), Richard J. Daley Center (197.5), 155 North Wacker (194),
  Essex on the Park (189), Madison Plaza (182), One South Dearborn (174),
  30 North LaSalle (167), Kluczynski Federal Building (166),
  One North LaSalle (161), 425 South Financial Place (157), 191 North Wacker
  (157), Jessie White State of Illinois Building (155), 10 South LaSalle
  (153), 120 North LaSalle (153), PNC Centre (150), Bankers Building (145),
  73 East Lake (143), Chicago Union Station (137), Fifth Third Center (137).
- **2 buildings flagged `has_parts` but rowless inside the bbox** — Chicago
  Union Station, Fifth Third Center (rows exist upstream but outside 800 m;
  `attach.json.parked` carries them).
- **chicago/res/ind at 350 m** — res and ind have zero `building_part` rows in
  release 2026-12-16.0 inside their bboxes → every building is single-mass;
  golden has one part building (a 5-part terrace, 6.8 m, `fallback` heights,
  outside the 350 m disc). These are the expected single-mass fallbacks, not
  attach failures (0 unattached parts at every site).
- **Fragment parts** (`class = part`, 44 chicago / 139 Loop) are kept in the
  asset for completeness but must be skipped by the massing builder when
  `area_m2 < 3 %` of the building footprint (stair cores, parapets, canopies).

## 4. Phase A consumption guidance

1. Filter `attach.json.buildings` by the site's 350 m disc (or the bundle's
   `buildings.json` ids) — the asset is a bbox superset.
2. Build massing from parts with `class in {podium, tower, wing}` and
   `area_m2 ≥ 3 %` of the footprint; extruded `base_m → top_m`. Skip `part`.
3. Per-part facade style: podium → commercial/kit bays, tower → curtain wall
   /glass, wing → the building's dominant style; per-part roof = flat at
   `top_m` (cornice) unless OSM `roof:shape` overrides.
4. Single-mass fallback for `parts == []` (1.5.0 path) — 57 tall Loop
   buildings, all res/ind, golden.
5. `SKY_OVERTURE_PARTS=off` must reproduce the 1.5.0 massing byte-for-byte;
   `SKY_OSM_TAGS=off` disables the tag overrides (`notes/osm_coverage.md`).

## 5. Files and sha256

| site | buildings.geojson (bytes / sha256) | parts.geojson | attach.json |
| --- | --- | --- | --- |
| chicago | 173,226 / `749b79d59aef` | 43,625 / `2b2971cbaf08` | 92,365 / `e33d9cc53867` |
| chicago_res | 380,493 / `070279279268` | 42 / `ed778c73ea51` | 177,873 / `190f6334a2bd` |
| chicago_ind | 70,325 / `9b4edd3e10be` | 42 / `ed778c73ea51` | 33,929 / `589f1f62c674` |
| golden | 174,165 / `13b0fc8fc509` | 1,935 / `4d8928639ed8` | 84,977 / `ffcaab3dd4cd` |
| chicago_loop | 583,413 / `f445fb8b82ab` | 162,992 / `5c762b793675` | 307,829 / `8f3d79ed7a7c` |

Exact 64-char hashes live in the per-file `.sha256` companions and
`meta.json.sha256`; OSM tags hashes in `data/assets/osm_tags/<site>/`.

## 6. Limits

- Overture building `height` is unreliable on part buildings (Citadel Center
  30.7 m vs 177–180 m parts); `attach.json` uses `H = max(…)` and per-part
  tops, and Phase A should take the massing height from `attach.json`, not the
  `buildings.geojson` height alone.
- `min_height` is present on 16 Loop part rows only; podium bases are mostly
  derived (containment/overlap of the lower part).
- No `roof_height` per part upstream; flat roofs at `top_m`.
- No parts → no decomposition; a `building_part` gap in the release is not
  recoverable by widening (measured above).
