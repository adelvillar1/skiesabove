# OSM structure tags — coverage and tag→policy proposal (Wave 16 Phase D.1)

Source: `tools/structures_fetch` (Blood, Plasma `net` + `osmgeo`), five Overpass
queries run 2026-12-29 (fetch stamps below), ODbL 1.0. Assets:
`data/assets/osm_tags/<site>/osm_tags.json` + `.sha256` (648 KB total).

| site | centre | radius | buildings | `osm_base` |
| --- | --- | ---: | ---: | --- |
| chicago | 41.8781, −87.6298 | 350 m | 266 | 2026-12-30T03:22:09Z |
| chicago_res | 41.968, −87.675 | 350 m | 690 | 2026-12-30T03:22:09Z |
| chicago_ind | 41.83070, −87.71857 | 350 m | 120 | 2026-12-30T03:22:09Z |
| golden | 39.7555, −105.2211 | 350 m | 310 | 2026-12-30T03:22:09Z |
| chicago_loop | 41.878181, −87.629317 | 800 m | 866 | 2026-12-30T03:23:20Z |

`chicago_loop` has no committed fixture `site.json`: it is the phase18 `loop`
camera view (chicago centre + view x=+40 m, z=−9 m) with an 800 m radius so the
Loop tower cluster's Overture `building_part` rows fall in the same bbox. All
other centres/radii are read from `tests/fixtures/loc/<site>/site.json`.
Query: `[out:json][timeout:120]; way["building"](s,w,n,e); out tags geom;`
endpoint `https://overpass-api.de/api/interpreter`.

## 1. Tag coverage (share of building ways with a non-empty value)

| tag | chicago | chicago_res | chicago_ind | golden | chicago_loop |
| --- | ---: | ---: | ---: | ---: | ---: |
| `height` | 23 (8.6 %) | 1 (0.1 %) | 0 | 3 (1.0 %) | 101 (11.7 %) |
| `building:levels` | 149 (56.0 %) | 349 (50.6 %) | 45 (37.5 %) | 73 (23.5 %) | 426 (49.2 %) |
| `min_height` | 0 | 0 | 0 | 0 | 0 |
| `roof:height` | 0 | 0 | 0 | 0 | 0 |
| `roof:levels` | 0 | 0 | 0 | 19 (6.1 %) | 1 (0.1 %) |
| `roof:shape` | 0 | 15 (2.2 %) | 0 | 0 | 12 (1.4 %) |
| `roof:material` | 0 | 0 | 0 | 0 | 6 (0.7 %) |
| `building:material` | 13 (4.9 %) | 4 (0.6 %) | 0 | 2 (0.6 %) | 34 (3.9 %) |
| `building:colour` | 7 (2.6 %) | 0 | 0 | 0 | 43 (5.0 %) |
| `shop` | 1 (0.4 %) | 0 | 0 | 6 (1.9 %) | 11 (1.3 %) |
| `name` | 129 (48.5 %) | 15 (2.2 %) | 2 (1.7 %) | 62 (20.0 %) | 414 (47.8 %) |
| `brand` | 10 (3.8 %) | 2 (0.3 %) | 0 | 5 (1.6 %) | 29 (3.3 %) |
| `amenity` | 39 (14.7 %) | 17 (2.5 %) | 0 | 33 (10.6 %) | 120 (13.9 %) |
| `tourism` | 8 (3.0 %) | 0 | 0 | 6 (1.9 %) | 27 (3.1 %) |
| `office` | 15 (5.6 %) | 0 | 0 | 4 (1.3 %) | 24 (2.8 %) |
| `craft` | 0 | 0 | 0 | 2 (0.6 %) | 0 |
| `leisure` | 0 | 0 | 0 | 0 | 0 |
| `building` | 100 % | 100 % | 100 % | 100 % | 100 % |

Read:

- **Height/levels are the usable signals.** Levels cover 23–56 % of buildings
  (residential edges are mostly `levels=2` → 6.2 m, which is real); explicit
  `height` is concentrated downtown (8.6 % chicago, 11.7 % Loop) and almost
  absent in res/ind.
- **Roof data is effectively absent** (`roof:shape` 0–2.2 %, `roof:material`
  0–0.7 %, `roof:height` 0). Roof form stays a typology prior; the OSM tags can
  only *override* on the handful of rows that carry them.
- **`shop` is sparse on building ways** (0–1.9 %) because shops are mostly
  standalone POI nodes, not building tags. But `name` is dense downtown
  (48.5 % chicago, 47.8 % Loop) and `amenity`/`tourism` carry commerce classes.
- **`min_height` is null everywhere** — a Loop tower's podium base must come
  from Overture part geometry, not OSM.

## 2. Tag→policy mapping proposal (Phase A, pure + unit-tested)

All rules default OFF behind `SKY_OSM_TAGS=on`; with the switch off the
1.5.0 output is reproduced (no tag read, no roof/typology override).

### 2.1 Height

```
if height parses (> 0)                 -> h = height
else if building:levels parses (> 0)   -> h = levels * 3.1 + (roof:levels ?? 0) * 3.1
else                                   -> h = typology prior (osmgeo HeightPolicy)
```

Measured effect: height tag wins on 8.6 % (chicago) / 11.7 % (Loop) of
buildings, levels extend coverage to 56 % / 49 %; the remainder keep the
existing Overture height or the typology prior. `roof:height` is 0 % — do not
reserve a UI/geometry path for it; treat a future value as additive to `h`.
Where the Overture *building* height is implausibly below its part heights
(Citadel Center: Overture 30.7 m vs parts 177–180 m) the part-derived height
wins in `attach.json` (`H = max(…)`).

### 2.2 Roof shape override (rare, opt-in per row)

| OSM `roof:shape` | facade roof form |
| --- | --- |
| `flat` | flat parapet (default for office/commercial) |
| `gabled` | gable |
| `hipped` | hip |
| `pyramidal` | pyramid |
| `mansard` | mansard |
| `gambrel` | gambrel |
| `skillion` | shed |
| `round`, `dome`, `cone` | dome / cone |

Rule: apply only when the tag exists **and** the building is not a multi-part
tower (parts carry their own roof height); otherwise keep the typology prior.
Coverage: res 15 rows (11 flat, 4 gabled), Loop 12 rows (9 flat, gabled/hipped/
round 1 each) — a correctness win on those rows, not a city-wide look change.

`roof:material` (Loop 6 rows: concrete 3, asphalt 2, grass 1) → roof tint
override only; `building:material` (4–5 % downtown: glass, brick, limestone,
steel, metal, stone, concrete, marble) and `building:colour` (brown 12, tan 11,
grey 5, + 2 hex values in the Loop) → facade tint/style hint, not a re-bake.

### 2.3 Typology override (`building` + POI tags)

Priority: `shop` › `amenity` › `tourism` › `office` › `leisure` › `craft` ›
`building`. Mapping used by `overture_attach.sign_word` / `typology`:

| signal | typology / massing |
| --- | --- |
| `building=roof` (180 Loop, 51 chicago) | canopy/awning — **no massing, no sign** |
| `building=shelter` (53 Loop) | transit shelter — no massing, no sign |
| `building=garage`/`parking` or `amenity=parking` | parking deck, plain facade |
| `building=office` + `height ≥ 60 m` | curtain-wall/glass tower (Loop 186 office rows) |
| `building=commercial`/`retail` or `shop=*` | commercial podium: kit bays + storefront + sign |
| `building=apartments`/`residential`/`house`/`detached` | residential facade, gable/hip roof allowed |
| `building=industrial`/`warehouse`/`service` (ind 15 industrial, 1 warehouse) | industrial flat facade |
| `tourism=hotel`/`hostel` (21 + 1 Loop) | hotel facade + entrance canopy + sign |
| `amenity=theatre`/`library`/`place_of_worship`/`courthouse` | civic facade, no glass curtain |
| `building=university`/`college`/`school` | campus masonry |

### 2.4 Sign words (facade v0.11.0 atlas, conditional on this coverage)

Rule: keep the three baked fallback words (BAKERY / COFFEE / BOOKS); add a
per-site word list from `name` → distinctive token (3–11 letters, generic
tower/place tokens removed), else a commerce word from `shop`/`amenity`/
`tourism`, else the class word; suppress signs on `building=roof|shelter|
garage|parking`. Coverage: 167/270 chicago, 101/696 res, 16/133 ind,
117/317 golden, 532/897 Loop buildings get a candidate word.

**Top-15 name-token candidates per site (building count):**

- **chicago** — FEDERAL (8), BANK (6), MONROE (4), GUARD (4), SELF (3),
  WELLS (3), PARKING (3), WABASH (3), AUDITORIUM (3), UNIVERSITY (3),
  LIBRARY (2), LASALLE (2), EXCHANGE (2), FINANCIAL (2), OLD (2)
- **chicago_res** — CHURCH (2), RAVEN (2), DAMEN (1), BROWN (1), STATION (1),
  EPISCOPAL (1), SAINTS (1), BYRONS (1), DOGS (1), DUNKIN (1), PANCAKE (1),
  NUGGET (1), WINCHESTER (1), ACCURATE (1), SANDBURG (1)
- **chicago_ind** — SIGNS (1), CDOT (1), MARKINGS (1), BUREAU (1),
  TARGET (1), FLOW (1)
- **golden** — GOLDEN (9), HALL (4), GOLD (3), BREWING (2), COORS (2),
  HILL (2), CHURCH (2), WOODYS (2), PIZZA (2), MOUNTAIN (2), UNITED (2),
  ENGINEERING (2), CITY (2), TAP (2), BREWERY (2)
- **chicago_loop** — BRIDGEHOUSE (16), WACKER (12), SELF (11), LASALLE (10),
  LOOP (9), MONROE (9), COLLEGE (9), FEDERAL (8), BANK (8), WASHINGTON (7),
  DEARBORN (7), COLUMBIA (7), MILLENNIUM (7), FRANKLIN (6), PARKING (6)

**Recommended cross-site 12-word set** (top cross-site counts that read as
signs, plus the 3 fallbacks):

`BRIDGEHOUSE, BANK, MONROE, LASALLE, WACKER, COLLEGE, GOLDEN, WELLS,
UNIVERSITY, MILLENNIUM, EXCHANGE, FRANKLIN` + `BAKERY, COFFEE, BOOKS`.

## 3. Real shop / commercial names found per site

- **chicago** — BP Shop (convenience); named commercial buildings: Harold
  Washington Library Center, Sonder Plymouth, The Standard Club, Union League
  Club, Pancho's Rooftop Cantina, THE MIDLAND HOTEL (Tribute Portfolio),
  Symphony Center, Italian Village, Hyatt Centric The Loop, The Kimpton Gray
  Hotel, The Palmer House Hilton, HERO Coffee Bar, Auditorium Theatre.
- **chicago_res** — no `shop` rows; food/commerce names: Byron's Hot Dogs,
  Dunkin', Golden Nugget Pancake House, Chase, LFC Cafeteria and Handcut Foods.
- **chicago_ind** — no `shop`/`amenity` rows; named sites: CDOT Bureau of Signs
  and Markings, Target Flow Center.
- **golden** — Bent Gate Mountaineering (ski), CAG Food Pantry & Thrift Store
  (charity), Icelantic (ski), Golden Game Guild (games), Spirits in the Wind
  Gallery (art), Toad & Co (clothes); plus Higher Grounds, The Golden Hotel,
  Wells Fargo, BMO, Woody's Wood Fired Pizza, Thai Gold Restaurant, Table
  Mountain Inn, Mountain Toad Brewing, Golden City Brewery, Pangea Coffee
  Roasters, Buffalo Rose, El Callejon Latin Food, D'Deli, Goozell Yogurt &
  Coffee, King of Wings Tap House, Pansy's Parlor B&B, Dove Inn B&B.
- **chicago_loop** — Macy's (department_store), Block 37 Shops (mall),
  U-Stor-It (storage_rental), BP Shop (convenience), Jewelers Building
  (jewelry), Primark (clothes), Bye Bye Chicago (clothes), Millennium
  Station/Pedway (mall), McDonald's Cycle Center (bicycle), Saks Off 5th
  (department_store), Food Trucks (street_vendor); hotels/theatres incl.
  Travelodge Chicago, Hilton Garden Inn, Staypineapple, La Quinta, Residence
  Inn, Hyatt Place, Silversmith Hotel, Le Méridien Essex, Arlo Chicago, The
  Blackstone, Chicago Athletic Association Hotel, The Allegro Royal Sonesta,
  Chicago Theatre, Cadillac Palace Theatre, Goodman Theatre, Merle Reskin
  Theatre, Civic Opera House, Jay Pritzker Pavilion, Symphony Center, Union
  League Club, University Club, Italian Village, Sushi Nova, Fifth Third Bank.

## 4. Limits / parked

- `shop` on building ways is nearly empty; shop *words* must come from `name`
  (dense) and commerce class tags — do not expect per-storefront retail POIs
  from this asset.
- Roof shape/material remain a typology prior; overrides apply to 15 res rows
  and 12 Loop rows only.
- `min_height`/`roof:height` provide nothing; podium bases come from Overture
  part geometry (`notes/overture_coverage.md`).
- `building=roof` (51 chicago / 180 Loop) are canopies, not buildings — Phase A
  must skip them in massing and sign placement.
- The asset stores tags + footprint rings/area (x east, z south) rather than
  the raw Overpass geometry response (the `loc` fixture `buildings.json`
  already ships extracted footprints); the exact query and `osm_base` stamp
  are recorded for provenance.
