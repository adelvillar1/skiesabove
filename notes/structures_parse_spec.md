# Structures parse/consume modules — spec for Phase A (Wave 16)

Status: spec only (Wave 16 Phase D ships the data + tools). Phase A implements
these modules inside `packages/sky.data` (pure parse) and
`packages/sky.gpu` (massing/facade consumption), with tests. Everything here is
**pure** except the file reads; `SKY_OSM_TAGS=off` and `SKY_OVERTURE_PARTS=off`
must reproduce the 1.5.0 massing byte-for-byte (guarded in the legacy guard).

## 1. Assets and frames

- `data/assets/osm_tags/<site>/osm_tags.json` — building ways:
  `{osm_id: "way/N", cx, cz, ring_n, area_m2, ring: [[x,z],…], tags: {…}}`,
  sorted by numeric way id; plus `coverage`, `query`, `osm_base`.
  Frame: **x east, z south**, metres from the site `site.json` origin — the
  same frame as `tests/fixtures/loc/<site>/buildings.json` rings/holes.
- `data/assets/overture/<site>/attach.json` — `buildings[{id, name, class,
  subtype, height_m, levels, roof_shape, roof_material, typology, sign_word,
  osm_id, osm_match_m, parts[{id, class, top_m, base_m, height_m, area_m2,
  floors, containment, height_source, base_source}]}]`, plus `counts`,
  `height_source`, `coverage`, `parked`. Overture ids are UUIDs (not OSM ids);
  `osm_id` is the spatial-join match (null when unmatched).
- Both are bbox supersets of the 350 m fixture disc: Phase A filters by the
  bundle's building ids / 350 m centroid test, never by array order.

## 2. Parse module (`packages/sky.data/src/structures.blood`)

```text
pub struct OsmTagBuilding { osm_id: str, cx: f64, cz: f64, area_m2: f64,
                            ring: Vec<LocPoint>, tags: Vec<Tag> }
pub struct OsmTagsBundle  { site: str, osm_base: str, buildings: Vec<OsmTagBuilding> }
pub fn parse_osm_tags_json(text: str) -> OsmTagsBundle fails { std.json.Bad }

pub enum PartClass { Podium, Tower, Wing, Part }
pub struct BuildingPart { id: str, class: PartClass, top_m: f64, base_m: f64,
                          area_m2: f64, floors: Option<u32>, height_source: str }
pub struct AttachedBuilding { id: str, name: str, osm_id: Option<str>,
                              height_m: f64, typology: str, sign_word: str,
                              roof_shape: Option<str>, parts: Vec<BuildingPart> }
pub struct PartsBundle { site: str, release: str, buildings: Vec<AttachedBuilding> }
pub fn parse_attach_json(text: str) -> PartsBundle fails { std.json.Bad }
```

- Reuse `std.json.Cursor` directly (the `loc.blood` pattern); no new deps.
- Unknown fields are skipped; a missing optional field is `.None`/empty, never a
  parse failure (future asset additions stay compatible).
- Loader: `load_structures(site_dir, kind) -> StructuresLoad` with
  `.Loaded/.Missing/.Failed` status strings for the HUD (never silently keep an
  old site). Read once at site build, cache on `site_rev` (same lifecycle as
  `loc.blood`).
- Validation: `ring_n >= 3`, `area_m2 > 0`, part `base_m < top_m`,
  `class` in the enum, numeric ids sorted — a failed row is skipped with a
  counted warning, not a crash.

## 3. Tag→policy module (`packages/sky.data/src/tag_policy.blood`, pure)

```text
pub fn tag_height(tags: [Tag]) -> Option<f64>        // height, else levels*3.1 + roof:levels*3.1
pub fn tag_roof_shape(tags: [Tag]) -> Option<Shape>  // flat/gable/hip/pyramid/mansard/gambrel/shed/dome/cone
pub fn tag_typology(tags: [Tag]) -> Typology         // shop > amenity > tourism > office > leisure > craft > building
pub fn tag_sign_word(tags: [Tag]) -> Option<str>     // 3–11 letters, generic tokens removed, suppressed for roof/shelter/garage/parking
pub fn tag_material_tint(tags: [Tag]) -> Option<Tint> // building:material / building:colour / roof:material
```

Rules are the tables in `notes/osm_coverage.md` §2; the reference
implementation is `tools/overture_fetch/overture_attach.py` (`parent_height`,
`part_class`, `resolve_parts`, `sign_word`, `typology`) — port the same
constants: `FLOOR_M = 3.1`, tower area gate 8 %, podium floors gate 35 % +
area 20 %, wing aspect 2.2, sign token 3–11 letters. Unit tests pin each rule
with a small synthetic tag list.

Height precedence in the massing builder:
`tag height` > `tag levels` > `attach.height_m` (part-derived) >
Overture building height > typology prior. Never let a lower-precedence value
override a higher one; a 0/None stays 0/None.

## 4. Massing consumption (`packages/sky.gpu/src/ground.blood`)

For each fixture building with an `AttachedBuilding` (matched by `osm_id`, else
the nearest Overture id within the 350 m disc):

1. If `SKY_OVERTURE_PARTS=on` and the building has ≥ 1 part with
   `class != Part` and `area_m2 ≥ 3 %` of the footprint: extrude **one prism
   per part** (`base_m → top_m`, OSM/Overture ring), grouped by part class.
2. Else: the existing single-mass prism (1.5.0 path).
3. Per-part facade style: podium → commercial/kit, tower → glass/curtain,
   wing → building style. Per-part roof flat at `top_m` unless
   `roof_shape` overrides (only 15 res / 12 Loop rows).
4. Tri budget: parts add ~1 prism each; the Loop 350 m disc adds 69 part
   prisms (44 towers/podiums after the 3 % gate) on 192 buildings — measure
   against `TRI_BUDGET` and the frame counters before enabling by default.
5. Escapes: `SKY_OVERTURE_PARTS=off` → single mass; `SKY_OSM_TAGS=off` → no
   height/roof/typology/sign overrides. Both off = 1.5.0 bytes.

## 5. Sign words (facade v0.11.0, conditional)

`facade` grows its sign atlas cells from the per-site word list
(`notes/osm_coverage.md` §2.4 top-15 + cross-site 12 + the 3 fallbacks),
aspect-locked cells, one word per cell; the kit sign picker uses
`AttachedBuilding.sign_word` when present, else the current random word. Sign
suppression for `building=roof|shelter|garage|parking` is mandatory (51/180
canopy ways would otherwise get signs).

## 6. Tests (Phase A)

- Parse: both assets round-trip; field defaults; malformed row skipped + counted.
- Policy: height/levels precedence, roof shape table, typology priority, sign
  token filter/suppression, tint parse (hex + named).
- Attach: 350 m disc filter count (chicago 193 / Loop 192 buildings), part
  class table on 3 named buildings (BoT, Citadel, 190 S LaSalle), height
  sources on the same, fragment gate (`area_m2 < 3 %` → Part).
- Escapes: `SKY_OSM_TAGS=off` / `SKY_OVERTURE_PARTS=off` byte-identical to the
  1.5.0 guard rows (same 10-row guard as AC6).
- Sign: word list length/CRC pinned; BAKERY cell still renders complete.
