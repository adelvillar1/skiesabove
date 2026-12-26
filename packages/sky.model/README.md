# sky.model

Use when you need the pure observer / look / time / layer state of the Skies
Above app — location presets, camera look clamps and heading snaps, playback
math, pure UTC labels, the `State`/`Action` reducer, and the saved-places JSON
record — with no I/O, services, renderer, or UI.

Status: Phase 1 (v0.1.0), Blood 0.0.19. Pure package: no `needs { ... }`, no
`fails { ... }`, no filesystem/process/UI. Dependencies: `geom`, `geodesy`,
`astro` (the JD/Unix timebase only).

## Contract

All items live in `namespace sky.model`.

### Types and functions

| Item | Signature | Meaning |
| --- | --- | --- |
| `Observer` | `{ pub name: str, pub lat_deg: f64, pub lon_deg: f64, pub zone: str }` | Display name, WGS84 lat/lon degrees, IANA zone kept as data for local display (unused in astronomy). |
| `Observer.lat_lon` | `o: Observer -> geodesy.LatLon` | Geographic point for `sky.scene` / `astro`. |
| `presets` | `() -> Vec<Observer>` | The ten locations verbatim from the reference `index.html` `#lPreset` options: Chicago (41.8781, -87.6298, America/Chicago), London (51.5074, -0.1278, Europe/London), New York (40.7128, -74.006, America/New_York), Tokyo (35.6762, 139.6503, Asia/Tokyo), Sydney (-33.8688, 151.2093, Australia/Sydney), São Paulo (-23.5505, -46.6333, America/Sao_Paulo), Reykjavík (64.1466, -21.9426, Atlantic/Reykjavik), Nairobi (-1.2921, 36.8219, Africa/Nairobi), Tromsø (69.6492, 18.9553, Europe/Oslo), South Pole (-89.9816, -0.0, Antarctica/South_Pole). |
| `preset` | `i: u64 -> Option<Observer>` | `presets()[i]` or `.None`. |
| `Layer` | `enum { Lines, Names, Milky, Planets, Comets, Art, Daylight, Terrain, Osm, Horizon }` | The ten draw-layer switches in scope (`Copy, Eq`). |
| `Layers` | `{ pub lines, names, milky, planets, comets, art, daylight, terrain, osm, horizon: bool }` | Draw switches; `Copy, Eq`. |
| `Layers.default` | `() -> Layers` | Reference defaults: all true except `osm`, `horizon` and `art` (false; web `flags.art = false`, Wave 5c). Includes `milky` (Milky Way band, Phase 6a). |
| `Layers.is_on` / `Layers.with` / `Layers.toggled` | `(l, layer)` / `(l, layer, on: bool)` / `(l, layer)` | Read, set, flip one switch. |
| `Look` | `{ pub yaw_deg: f64, pub pitch_deg: f64 }` | Facing azimuth (0 = north, clockwise) and altitude look angle, degrees; `Copy, Eq`. |
| `Look.default` | `() -> Look` | Reference opening view: yaw 0°, pitch 0.46 rad = 26.35605857601787°. |
| `Look.new` / `normalize_look` | `(yaw_deg, pitch_deg)` / `(l: Look)` | Wrap yaw into `[0, 360)`, clamp pitch to `[PITCH_MIN_DEG, PITCH_MAX_DEG]`. |
| `PITCH_MIN_DEG`, `PITCH_MAX_DEG` | `-17.188733853924695`, `88.99753431767077` | Reference viewer clamps `-0.30`/`1.5533` rad. |
| `pan_look` | `(look, dyaw_deg, dpitch_deg) -> Look` | Drag delta, normalised/clamped. |
| `snap_heading` | `(look, heading_deg) -> Look` | Turn to a heading keeping pitch (N/E/S/W = `CARDINALS` `0/90/180/270`). |
| `SkyTime` | `{ pub jd: f64, pub playing: bool, pub speed: f64 }` | Time state; `Copy, Eq`. |
| `SPEED_1X`, `SPEED_60X`, `SPEED_600X` | `1.0`, `60.0`, `600.0` | Time-bar speeds. |
| `SkyTime.default` | `(jd: f64) -> SkyTime` | Playing at 1×. |
| `advance` | `(t, dt_real_s) -> SkyTime` | While playing: `jd + dt * speed / 86400`; paused: unchanged. |
| `set_jd`, `set_speed` | `(t, jd)` / `(t, speed)` | Set instant; set speed only for 1/60/600 (other values unchanged). |
| `jd_from_unix_ms`, `unix_ms_from_jd`, `now_jd` | `(f64) -> f64` | Delegates to `astro` (`ms / 86400000 + 2440587.5`). |
| `when_utc` | `(jd: f64) -> str` | `"YYYY-MM-DD HH:MM UTC"` (pure UTC part of the reference `localStamp`). |
| `utc_hhmm` | `(jd) -> str` | `"HH:MM"`. |
| `jd_label` | `(jd) -> str` | `"JD 2461120.0000 · 12:00 UTC"` (reference `tJd` shape). |
| `State` | `{ pub observer: Observer, pub look: Look, pub time: SkyTime, pub layers: Layers }` | Application state (not `Copy`; structurally `Clone`). |
| `State.default` | `(jd: f64) -> State` | Chicago, default look, playing 1×, default layers. |
| `State.new` | `(move observer, look, time, layers) -> State` | Build explicitly (consumes the observer). |
| `Action` | `enum { SetObserver(Observer), SetLook(f64, f64), PanLook(f64, f64), SnapHeading(f64), SetJd(f64), ToggleLayer(Layer), TogglePlaying, SetSpeed(f64), SetNow(f64), Tick(f64) }` | All transitions as data (`SetLook` is an extra direct setter). |
| `reduce` | `(move state: State, move action: Action) -> State` | Pure reducer; consumes both and returns the next state. |
| `SavedPlace` | `{ pub name: str, pub lat_deg: f64, pub lon_deg: f64, pub zone: str }` (`@derive(Eq, std.Json)`) | Saved-places store schema. |
| `SavedPlace.new`, `.from_observer`, `.to_observer` | — | Construct / convert to and from `Observer`. |

### Invariant

Draw-layer flags never change any astronomy output. `Layers`/`Layer` actions
only touch `state.layers`; `sky.scene` functions take no `Layers`, so toggling
every layer leaves bodies, stars and counts bit-identical (tested in
`tests/p1_model_tests.blood` and `tests/p1_scene_tests.blood`).

### Formatting limit

Local wall-clock time with IANA rules is not pure model data: `when_utc` and
`jd_label` format UTC only. The app formats local time from `Observer.zone`
(for example with the `tz` library), matching the reference `localStamp`.

### Provenance

Presets, look defaults/clamps, speeds, layer defaults and label shapes come
from `~/Projects/skiesabove` at commit `3250819` (`index.html`, `src/viewer.ts`
— including `flags: { …, art: false }` at lines 136-139 for Wave 5c —,
`native/src/viewer.ts`, `src/url.ts`). Tests: `tests/p1_model_tests.blood`
(run `cd tests && blood test .` from the app repo root).
