# sky.data — effectful data layer (Phase 3)

`sky.data` is the only package besides `sky.app` that performs I/O. It turns
the app's observer + radius into cached OpenStreetMap geometry, real-horizon
terrain meshes, saved-places JSON, Nominatim place results, the local civil
clock (zone offset/abbreviation via Plasma `tz`) and the committed
star/constellation/comet assets. Everything below is offline-testable: the OSM
transport is an injected closure, terrain transport is gated by a boolean, and
the QA path seeds the byte cache from committed fixtures.

Namespace: `sky.data` (files `src/{sky.data,osm,terrain,settings,places,clock,assets,fixtures}.blood`).
Manifest deps: `geom`, `geodesy`, `cache`, `net`, `png`, `tiles`, `osmgeo`,
`dem`, `maptile`, `tz`, `astro`, `starcat`, `geocode` + workspace `sky.model`,
`sky.scene` (the moved `Assets` loader types).

## Contract

### OSM client (`src/osm.blood`)

```blood
pub struct OsmOptions { radius_m: f64 = 350.0, endpoint: str = "https://overpass-api.de/api/interpreter",
                        timeout_s: u64 = 45, max_bytes: u64 = 4_194_304, user_agent: str }
pub fn OsmOptions.default() -> OsmOptions
pub enum OsmFailure { Offline, Transport, Busy, Denied, HttpStatus { status: u32 }, BadPayload, CacheUnavailable }
pub fn OsmFailure.message(f: OsmFailure) -> str
pub struct OsmBuildingKind { id: i64, kind: str }
pub enum OsmOutcome {
    Ready { geometry: osmgeo.Geometry, buildings: u64, roads: u64, from_cache: bool,
            kinds: Vec<OsmBuildingKind> }
    Unavailable { failure: OsmFailure }
}
pub fn parse_building_kinds(json_text: str) -> Vec<OsmBuildingKind> fails { std.json.Bad }
pub fn bbox_for(center: geodesy.LatLon, radius_m: f64) -> geodesy.BBox
pub fn overpass_query(bbox: geodesy.BBox) -> str
pub fn cache_key(bbox: geodesy.BBox, radius_m: f64) -> str
pub fn request_url(endpoint: str, query: str) -> str
pub fn build_request(url: str, opts: OsmOptions) -> net.Request
pub fn load_osm(center, cache_root: str, opts: OsmOptions, allow_network: bool,
                fetch: net.Request -> net.Response) -> OsmOutcome needs { std.sys.Fs, std.sys.Clock }
```

Pipeline: `bbox_for` (`geodesy.bbox_of_radius`) → `overpass_query`
(`osmgeo.query_buildings` + `osmgeo.query_roads` way clauses wrapped in one
`( … ); out tags geom;` union, mirroring the reference server's single request)
→ `request_url` (`GET <endpoint>?data=<percent-encoded>`) → cache lookup on
`cache_key` → on miss, `allow_network == false` returns `.Offline` without
calling `fetch`; otherwise `fetch(request)` (production passes
`{ req => net.get(req) }`) → `.Ok` non-empty body parsed via
`osmgeo.parse_overpass` → `osmgeo.build_geometry` → `.Ready`.
Cache key: `sky-osm/v1:overpass:<radius_m>:<min_lat>,<min_lon>,<max_lat>,<max_lon>`
(version + radius + bbox). Only bodies that parse successfully are cached
(corrupt/HTML Overpass responses never poison the cache); cache write failures
are non-fatal. Typed failure mapping: `.Network` → `.Transport`,
`.Overloaded` → `.Busy`, `.Forbidden` → `.Denied`, `.NotFound`/`.Other` →
`.HttpStatus { status }`, invalid UTF-8/JSON/parse errors/empty body →
`.BadPayload`, cache open failure → `.CacheUnavailable`.

Wave 8 Phase 3a: `.Ready.kinds` carries the raw `building=*` tag per way id
(`OsmBuildingKind { id, kind }`, parsed once from the same Overpass body by
`parse_building_kinds`; empty list if the JSON has no tagged building ways).
`sky.app` converts these to `sky.gpu.OsmBuildingHint` and passes them to the
ground pass so facade style selection can use tags as well as height/area.

### Terrain client (`src/terrain.blood`)

```blood
pub const TERRARIUM_TEMPLATE: str = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
pub struct TerrainOptions { radius_m: f64 = 35000.0, zoom: u32 = 10, azimuth_count: u64 = 720,
                            eye_height_m: f64 = 1.7, mesh_radius_m: f64 = 1250.0, max_tiles: u64 = 64 }
pub fn TerrainOptions.default() -> TerrainOptions
pub fn terrarium_source() -> tiles.TileSource
pub fn tile_coords(center: geodesy.LatLon, opts: TerrainOptions) -> Vec<geodesy.TileCoord>
pub fn tile_cache_key(source: tiles.TileSource, coord: geodesy.TileCoord) -> str
pub enum TerrainFailure { Offline, TileUnavailable { z, x, y, class: net.ResponseClass },
                          TooManyTiles { count: u64 }, Empty, Decode, Horizon, Mesh, CacheUnavailable }
pub fn TerrainFailure.message(f: TerrainFailure) -> str
pub enum TerrainOutcome {
    Ready { mesh: dem.Mesh, profile: dem.HorizonProfile, max_angle_deg: f64, max_azimuth_deg: f64,
            observer_elev_m: f64, tiles_used: u64, tiles_from_cache: u64, from_cache: bool }
    Unavailable { failure: TerrainFailure }
}
pub fn load_terrain(center, cache_root: str, source: tiles.TileSource, opts: TerrainOptions,
                    allow_network: bool) -> TerrainOutcome needs { std.sys.Fs, std.sys.Clock, std.sys.Process }
```

Pipeline: `tile_coords` (`tiles.tiles_for_radius` over `opts.radius_m/zoom`;
Chicago 35 km at z10 = 3×3 tiles `x 261..263`, `y 379..381`) → per tile
`tiles.fetch(mut cache, source, coord, allow_network)` (cache key is `tiles`'s
`tiles/v1:<template-len>:<template>|z/x/y`; a cache hit never calls `net.get`)
→ `dem.decode_terrarium_png` → `dem.ElevationSet` → `dem.horizon_profile` →
`dem.horizon_mesh(profile, opts.mesh_radius_m)`. `max_angle_deg` /
`max_azimuth_deg` are read from the profile; `observer_elev_m` is
`ElevationSet.sample(center, zoom)` (0 fallback). **Every** covering tile is
required: a miss with `allow_network == false` → `.Offline`, a transport miss →
`.TileUnavailable { z, x, y, class }`, bad PNG/terrarium → `.Decode`, too many
tiles (> `max_tiles`, checked before I/O) → `.TooManyTiles`, dem errors →
`.Horizon`/`.Mesh`. Missing or corrupt tiles never panic.

### Settings store (`src/settings.blood`)

```blood
pub enum StoreError { Io, BadJson }               // message(e) -> str
pub fn app_support_dir() -> Option<str> needs { std.sys.Env }
pub fn saved_places_path(dir: str) -> str          // <dir>/saved_places.json
pub fn cache_dir(dir: str) -> str                  // <dir>/cache
pub fn open_store_cache(store_dir: str) -> Option<cache.Cache> needs { std.sys.Fs, std.sys.Clock }
pub fn load_saved_places(dir: str) -> Vec<sky.model.SavedPlace> needs { std.sys.Fs } fails { StoreError }
pub fn save_saved_places(dir: str, places: Vec<sky.model.SavedPlace>) -> () needs { std.sys.Fs } fails { StoreError }
pub fn load_saved_places_or_empty(dir: str) -> Vec<sky.model.SavedPlace> needs { std.sys.Fs }
```

Store dir: `SKY_STORE_DIR` when non-empty (tests/QA override), else
`<HOME>/Library/Application Support/SkiesAbove`; `.None` if neither env var is
set. No secrets are stored. `save_saved_places` creates `dir` and writes via
`std.sys.Fs.write_atomic` (sibling temp file + rename; a failed pre-rename
write leaves the old file intact; no fsync/power-loss claim). Missing
dir/file loads as an empty `Vec`. Corrupt or non-UTF-8 JSON fails the typed
`StoreError.BadJson`; `load_saved_places_or_empty` catches both errors and
returns `[]`. The shared cache is `<store_dir>/cache` with a 64 MiB budget and
`ttl_ms = 0` (no expiry, so seeded fixtures and cached responses stay warm;
LRU eviction still applies at budget).

### Places wrapper (`src/places.blood`)

```blood
pub fn normalize_query(query: str) -> str
pub fn search_places_fetch(query, limit, fetch: net.Request -> net.Response) -> Vec<geocode.Place> fails { geocode.Error }
pub fn search_places(mut c: cache.Cache, query, limit) -> Vec<geocode.Place>
    needs { std.sys.Process, std.sys.Fs, std.sys.Clock } fails { geocode.Error }
pub fn reverse_place(lat_deg, lon_deg) -> Option<geocode.Place> needs { std.sys.Process } fails { geocode.Error }
pub fn reverse_place_fetch(lat_deg, lon_deg, fetch: net.Request -> net.Response) -> Option<geocode.Place> fails { geocode.Error }
```

Thin wrapper over plasma `geocode` (trims the query; delegates to
`geocode.search_fetch` / `geocode.search_cached` / `geocode.reverse*`).
Nominatim etiquette (identifying UA, <= 1 request/second) is owned by
`geocode`; callers should prefer `search_places` (cache-first) and pacing.

### Local clock (`src/clock.blood`, Phase 6c)

```blood
pub fn zone_clock(jd: f64, zone: str) -> Option<(i64, str)> needs { std.sys.Fs, std.sys.Process }
pub fn device_zone() -> Option<str> needs { std.sys.Process }
```

`zone_clock` converts `jd` to the nearest whole epoch second (matching the
reference `jdToMs` rounding) and calls Plasma `tz` v0.2.0 `moment(epoch_s,
zone)` once, returning `(offset_minutes_east, abbr)` (`-300, "CDT"` for
America/Chicago at the 2026-06-21 solstice; `.None` for empty/unknown/unsafe
zones or lookup failure). It performs one `/bin/date` spawn per call; callers
cache by `(zone, epoch second)` (`sky.app.refresh_clock` in `AppState` does,
so redraws and ticks within a second never spawn again). `device_zone` returns
the machine's IANA zone from `/etc/localtime` (`tz.device_zone`) and is the
fallback when an IP-location provider omits `timezone.id`. Pure stamp
formatting lives in `sky.hud` (`local_stamp*`, `lmt_stamp`, `normalize_abbr`),
not here.

### Assets loader (`src/assets.blood`)

```blood
pub struct Assets { catalog: starcat.Catalog, constellations: Vec<sky.scene.Constellation>, cards: Vec<sky.scene.CardInfo>, comets: Vec<astro.CometElements> }
pub fn load_assets(dir: str) -> Assets needs { std.sys.Fs } fails { std.sys.IoError, std.Malformed, std.json.Bad, starcat.Error }
```

Moved from `sky.app` in Phase 3 so all effectful I/O lives here: reads
`<dir>/{stars.i16, constellations.json, comets.json}` and decodes with
`starcat` / `sky.scene` pure parsers. `cards` carries the Phase-6b
constellation card catalogue (`name, meaning, cls, abbr, art`) parsed from the
same `constellations.json`; the card WebP images under `data/art/cards/` are
read/decoded lazily by `sky.app.open_card` (not at boot).

### Landmark registry loader (`src/landmarks.blood`, Wave 17 P4 T4.4)

```blood
pub struct LandmarkLoad { ok: bool, heroes: Vec<landmark.HeroRecord>, count: u64 }
pub fn parse_landmarks_text(text: str) -> Vec<landmark.HeroRecord>
pub fn load_landmarks(landmarks_dir: str, site: str) -> LandmarkLoad needs { std.sys.Fs }
```

Reads the committed `data/landmarks/<site>/heroes.json` hero-building
registries (`plasma/landmark`, written by `plasma/landmark/scripts/discover.py`
from the site's raw OSM extract; frame = the bundle's local metres, x east /
z south). `load_landmarks` returns `ok = true` with the parsed records in file
order (score desc, id asc) when the file exists, is readable and parses —
including an empty registry (`count = 0`, the `chicago_res` / `chicago_ind`
extracts have no hero candidates) — and `ok = false, count = 0` when the file
is missing, unreadable or the JSON is malformed. `parse_landmarks_text` is the
pure tolerant parse (`landmark.parse_heroes_json`): bad JSON → empty `Vec`.

### Fixture cache seeding (`src/fixtures.blood`)

```blood
pub struct FixtureSeed { osm_seeded: bool, tiles_seeded: u64, tiles_expected: u64 }
pub fn seed_fixture_cache(cache_root, fixtures_dir: str, center, osm_radius_m: f64,
                          terrain: TerrainOptions) -> FixtureSeed needs { std.sys.Fs, std.sys.Clock }
```

QA/test harness: copies `<fixtures_dir>/overpass_chicago.json` into the cache
under `osm.cache_key(bbox_for(center, osm_radius_m), osm_radius_m)` (else
`<fixtures_dir>/osm_city.json`, the phase-13 synthetic test city) and each
`<fixtures_dir>/terrain/<z>_<x>_<y>.png` under
`tiles.cache_key(terrarium_source(), coord)` for the covering tile set. Missing
files are skipped (never fails/panics). With the cache seeded, clients run with
`allow_network = false` and still return `.Ready` (`from_cache = true`).

### Weather client (`src/weather.blood`, Wave 12 Phase 2)

Pin: Plasma `weather` **v0.1.0** (`plasma/weather` submodule; `Dep { name:
"weather" }` in `sky.data` + `tests`). Pure parsing/resolution/deck-bake lives
in the library; this module owns only the filesystem touches (fixture load,
weather cache, fixture match) and declares `needs { std.sys.Fs }` — no clock,
no env, no network, no process (tests assert the source contains none of
`std.sys.Clock`/`Env`/`Process`/`time`/`net.get(`). The real `net.get` fetch +
cache TTL is Phase 5 work (`SKY_WEATHER=live|fixture|off`); Phase 2 ships the
fixture/cache/offline paths and the exact status line.

```blood
pub const WEATHER_FIXTURES_DIR: str          // "../tests/fixtures/weather" (tests cwd)
pub const WEATHER_FIXTURES_DIR_ROOT: str     // "tests/fixtures/weather" (repo root)
pub const WEATHER_FIXTURE_NAMES: [str; 5]    // sct_kmdw_281153Z, ovc_kord_271351Z,
                                             // clear_kord_280251Z, golden_clear_kbjc_281215Z,
                                             // golden_bkn_kbjc_252150Z
pub struct WeatherFixture { name: str, metar_raw: str, open_meteo_raw: str,
                            has_metar: bool, has_forecast: bool }
pub fn weather_fixtures_dir() -> str needs { std.sys.Fs }
pub fn load_weather_fixture(name: str) -> WeatherFixture needs { std.sys.Fs }
pub fn load_weather_fixture_from(dir: str, name: str) -> WeatherFixture needs { std.sys.Fs }
pub fn store_weather_fixture(cache_dir: str, fixtures_dir: str, name: str) -> u64 needs { std.sys.Fs }
pub fn clouds_status_line(now: weather.WeatherNow) -> str
pub fn weather_for_obs(obs_jd: f64, site: str, cache_dir: str, offline: bool)
    -> weather.WeatherNow needs { std.sys.Fs }
```

`load_weather_fixture` reads `tests/fixtures/weather/<name>.metar.txt` +
`<name>.openmeteo.json` (missing files → empty bodies, `has_* = false`, never
panics). `store_weather_fixture` copies one fixture pair into the cache under
its station key and returns bytes written.

Cache layout: `<cache_dir>/weather/` = `<station>.metar.txt` (one raw
METAR/SPECI line), `<station>.metar.json` (raw AWC JSON array, optional
alternative), `<station>.openmeteo.json` (raw Open-Meteo body). Paths come from
`weather.metar_text_cache_path` / `metar_cache_path` / `forecast_cache_path`.

`weather_for_obs(obs_jd, site, cache_dir, offline)` order:
1. `offline == true` → `clouds: unavailable (offline)` (`.Offline`);
2. unknown site → `clouds: none (no weather data)`;
3. **cache-first**: for each station in `weather.station_chain_for_site(site)`
   (primary then fallback; `chicago_res` → `KORD` then `KMDW`), read the cached
   observation + Open-Meteo body; the first station with any parsed cached body
   resolves with `weather.resolve(now_s = jd_to_epoch_s(obs_jd), jd_now =
   obs_jd)` (fresh METAR ≤ 90 min wins; stale → forecast within ±6 h; else
   none);
4. **fixture match** by station + observation-time window: candidates are the
   recorded fixtures whose METAR station matches the chain entry and whose
   observation time is within ±6 h of `obs_jd`; each is resolved at `obs_jd`
   (fresh observation preferred, nearest in time; else its forecast within the
   horizon); the primary station wins over the fallback;
5. otherwise `clouds: none (no weather data)`.

`clouds_status_line(now)` returns `now.status` (the exact D13d strings:
`clouds: 50 % SCT 25000 ft, FEW 1800 ft (METAR KMDW 281153Z)`, `clouds: 55 %
low (Open-Meteo 2026-12-28 12:15Z forecast)`, `clouds: unavailable (offline)`,
`clouds: none (no weather data)`, `clouds: off`). No HUD/cloud-rendering wiring
in Phase 2 (Phase 5). Fixtures: `tests/fixtures/weather/` (5 pairs + `raw/` +
`SOURCES.md`, provenance hashes in `NOTES.md`).

## Offline / injection semantics

- OSM: `load_osm(..., allow_network, fetch)` never touches `net` inside
  `sky.data`; the closure is the only transport. Tests supply canned
  `net.Response`s (fixture body, `.Network`, `.Overloaded`, 404, bad body) and
  prove cache-first by calling a second time with a closure that would fail.
- Terrain: `load_terrain(..., allow_network)` calls `tiles.fetch`, which only
  invokes `net.get` on a cache miss with `allow_network == true`. Tests call
  with `allow_network = false` against seeded/empty/corrupt caches, so no
  process is spawned.
- App wiring: `SKY_OFFLINE=1` sets `allow_network = false`; `SKY_DATA_FIXTURES`
  seeds fixtures and forces offline; default layers are off so boot does no
  data I/O.
- Local clock: `zone_clock` spawns `/bin/date` via `tz.moment` when queried;
  no network. `sky.app` caches the result per `(zone, epoch second)` and reads
  it only from the update path (`refresh_clock`), never from render. Unknown
  zones return `.None` and the HUD falls back to LMT.
- IP location (`USE MY LOCATION`) is not duplicated here: `sky.app` calls
  Plasma `geocode` v0.2.0 (`ip_locate`/`parse_ip_locate`) directly (added as a
  `sky.app` dep) and reads the recorded fixture under `SKY_IPLOC_FIXTURE`.
- Weather (Wave 12 Phase 2): `weather_for_obs(..., offline = true)` returns
  `clouds: unavailable (offline)` without reading the cache or fixtures;
  fixture/cache resolution takes time from `obs_jd` only (no clock, no env);
  the `net.get` fetch + 60 min TTL is Phase 5 (`SKY_WEATHER`).

## Files / fixtures provenance

- `tests/fixtures/phase13/` — Wave 8 synthetic facade test city
  (`osm_city.json`, generated deterministically by
  `tests/fixtures/phase13/gen_city.py`; 25 buildings + 4 roads, no terrain
  tiles), four `city_{day,dusk,night,closeup}.png` captures and
  `qa_city.script`; see `tests/fixtures/phase13/NOTES.md`. A directory with
  only `osm_city.json` exercises the `seed_osm_fixture` fallback.
- `tests/fixtures/phase3/` — synthetic Overpass body + 9 synthetic terrarium
  PNG tiles + committed fixture-driven capture; generated by
  `scripts/gen_phase3_fixtures.py` (Python stdlib only, deterministic, no
  network). Exact provenance, hashes and reproduction commands are in
  `tests/fixtures/phase3/NOTES.md`. The fixtures are synthetic, not live
  captures.
- `tests/fixtures/weather/` — Wave 12 Phase 2 recorded weather fixture pairs
  (`*.metar.txt` verbatim AWC `rawOb` lines + `*.openmeteo.json` byte-identical
  archived Open-Meteo bodies), archived `raw/` responses, `SOURCES.md` (exact
  request URLs, fetch times, sha256, licences: NOAA/NWS AWC public domain;
  Open-Meteo data CC BY 4.0, free tier non-commercial) and `NOTES.md`
  (provenance hashes). Five fixtures: `sct_kmdw_281153Z` (KMDW FEW018 SCT250
  vs Open-Meteo 55 % low disagreement), `ovc_kord_271351Z`,
  `clear_kord_280251Z`, `golden_clear_kbjc_281215Z`, `golden_bkn_kbjc_252150Z`.

### Location bundles (`src/loc.blood`, Wave 11 Phase 2)

```blood
pub enum DataSrc { Fixture, Live, Off }              // SKY_DATA_SRC=fixture|live|off
pub fn DataSrc.name(mode: DataSrc) -> str
pub fn default_data_src() -> DataSrc                 // Fixture
pub fn parse_data_src(raw: str) -> Option<DataSrc>
pub fn loc_sites() -> [str; 5]                       // chicago | chicago_res | chicago_ind | golden | chicago_lake
pub fn is_loc_site(raw: str) -> bool
pub fn parse_sky_site(raw: str) -> Option<str>
pub struct LocPoint { x: f64, z: f64 }               // local metres, x east, z south
pub struct LocOsmTags { building, levels, height, roof_shape, material }
pub struct LocPart { kind: str, height_m, min_height_m, num_floors }
pub struct LocBuilding { id, footprint: Vec<LocPoint>, class, subtype, levels, floors,
                         height_m, min_height_m, roof_shape, has_parts, parts: Vec<LocPart>,
                         landuse, osm: Option<LocOsmTags>, source, osm_id }
pub struct VegClassFracs { tree, shrub, grass, water, built, bare: f64 }
pub struct VegCell { cell, ix, iz, trees_per_ha, veg_fraction, dominant_class,
                     mean_crown_m, class_fracs: VegClassFracs, source }
pub struct VegGrid { cell_m, origin_x, origin_z, nx, nz, cells: Vec<VegCell> }
pub struct LocSite { name, lat, lon, radius_m, dem_zoom, frame, buildings, building_parts,
                     veg_cells, tree_points, dem_tiles, bake_tool, overture_release, ran_at }
pub struct LocBundle { site: LocSite, buildings: Vec<LocBuilding>, veg: VegGrid,
                       roads: Vec<LocRoad>, water: LocWater }
pub enum LocError { MissingDir { path }, MissingFile { path }, BadJson { path } }
pub fn LocError.message(e: LocError) -> str
pub enum LocLoad { Loaded { bundle: LocBundle }, Failed { error: LocError } }
pub fn parse_loc_site_json(text: str) -> LocSite fails { std.json.Bad }
pub fn parse_loc_buildings_json(text: str) -> Vec<LocBuilding> fails { std.json.Bad }
pub fn parse_loc_veg_json(text: str) -> VegGrid fails { std.json.Bad }
pub struct LocWaterPoly { exterior: Vec<LocPoint>, holes: Vec<Vec<LocPoint>> }
pub struct LocWaterBody { id, class, name: Option<str>, level_m: f64, polys: Vec<LocWaterPoly> }
pub struct LocWater { level_m: f64, bodies: Vec<LocWaterBody> }
pub fn loc_water_empty() -> LocWater
pub fn parse_loc_water_json(text: str) -> LocWater fails { std.json.Bad }
pub fn load_loc_dir(dir: str) -> LocLoad needs { std.sys.Fs }
pub fn load_loc(fixtures_dir: str, site: str) -> LocLoad needs { std.sys.Fs }
pub struct LocSeed { sites: u64, files: u64, bytes: u64 }
pub fn seed_loc_fixtures(store_dir: str, fixtures_dir: str) -> LocSeed needs { std.sys.Fs, std.sys.Clock }
pub fn loc_status(n_buildings: u64, n_cells: u64, site: str, mode: DataSrc) -> str
pub fn loc_status_fallback() -> str
pub fn load_status(load: LocLoad, mode: DataSrc) -> str
```

Reads the committed Wave 11 bundles `tests/fixtures/loc/<site>/{site,buildings,veg_density}.json`
(baked by `tools/loc_bake`; provenance `tests/fixtures/loc/NOTES.md`). Only
pure JSON parsing over `std.json.Cursor`; nothing touches the network.
`LocBuilding.footprint` is the outer ring of the first polygon (`holes` and
extra rings are not loaded); `levels` is the JSON `levels` field (Overture
`num_floors`) and `floors` carries the same value; `parts` keeps the scalar
fields (kind/height/min_height/num_floors) without part rings; `VegGrid` loads
`cells[]` only (`tree_points`/`tree_rows`/`hedges` are skipped). Errors are
typed (`LocError`): missing directory, missing `site.json`/`buildings.json`/
`veg_density.json`, malformed JSON — never a panic. `seed_loc_fixtures` copies
`<fixtures_dir>/<site>/{site.json,buildings.json,veg_density.json,SOURCES.md}`
into `<store_dir>/loc/<site>/` and returns the sites/files/bytes written.
Status strings: `loc: <n> buildings, <m> cells (<site>, fixture)` (mode label
`fixture|live`) and `no location data (seeded fallback)`; `load_status` returns
the fallback for `DataSrc.Off` or a `Failed` load. `SKY_DATA_SRC` / `SKY_SITE`
env reading + app wiring land in Phase 5.

## Limits / notes

- **Blocking transport (plan R2).** `load_osm`/`load_terrain`/`net.get` block
  on `/usr/bin/curl`; `load_terrain` also decodes tiles. The app calls them
  synchronously in Phase 3 on the layer-toggle/QA path with the web loading
  copy stored in state; Phase 4's scheduler must move them off the UI thread
  with a visible busy/loading state.
- OSM is one union query (not the reference's two-endpoint failover/retry
  loop); no retry, backoff, rate limiting, or proxy control.
- Terrain requires every covering tile (no partial-horizon fallback like the
  reference's `catch(() => null)`); flat-earth march with no curvature or
  refraction (owned by `dem`).
- Shared cache has `ttl_ms = 0` (no expiry) in this app; LRU byte budget only.
- `write_atomic` gives rename atomicity without fsync; single-process store.
- `zone_clock` results are not cached inside `sky.data` (the app-level
  `AppState` cache keys on `(zone, epoch second)`); `tz`'s system database is
  this macOS host's tzdata, so abbreviations track OS updates. IP-location is
  city-level and follows the egress IP, documented in `plasma/geocode`.
- `app_support_dir` is an app-level helper in `sky.*`; a generic settings store
  / app-support dir helper / cache seeding harness are worth extracting to a
  Plasma library (reported for extraction rather than generalising `sky.data`).
