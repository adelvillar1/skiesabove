# sky.hud — pure HUD model + pkg/ui views

`sky.hud` holds the Phase-4 HUD (title, facing dial/altitude strip, observer
panel, time dock, sky-state panel, layers drawer, constellation labels,
status/credits strip) and the Phase-5 map picker modal. The package is pure
relative to I/O: no `needs` rows, no window/network/disk access. All I/O
(tile loads, geocode search/reverse, saved-places persistence, image uploads)
lives in `sky.app`.

## Modules

- `src/sky.hud.blood` — formatting helpers (`fixed`, `coord_component_text`,
  `observer_coord_text`, `preset_index`, `facing_text`, …), HUD readout and
  eclipse search, gauge planning, label fade/declutter, the `HudUi`/`Msg`
  message enum (HUD messages + Phase-5 picker messages + Phase-6c
  `Msg.UseMyLocation`), local civil clock (`LocalClock`, `normalize_abbr`,
  `local_stamp_from_offset`, `lmt_stamp`, `local_stamp`; `readout` takes
  `Option<LocalClock>` and returns the local `when_text` with `JD … UTC` kept
  as `jd_text`).
- `src/draw.blood` — `HudData { ui, model, readout, status_osm, status_horizon,
  horizon_real, drag_target, picker, picker_ready }` and `draw_hud` (zstack +
  `Box.pad` absolute placement). When `picker.open`, draws the picker modal at
  the end of the HUD zstack.
- `src/picker.blood` — Phase-5 picker state and pure helpers: `PickerState`,
  `PickerPoint`, `PickerResult`, `PickerTile`, constants (`PICKER_MAP_W = 468`,
  `PICKER_MAP_H = 384`, `PICKER_PANEL_W = 760`, `PICKER_SIDE_W = 254`,
  `PICKER_ZOOM_INITIAL = 13`, `PICKER_MIN_ZOOM = 3`, `PICKER_MAX_ZOOM = 18`,
  `PICKER_MAX_TILES = 24`, `PICKER_RESULT_LIMIT = 5`, wheel step 1 level,
  copy constants), `picker_zoom_policy`, `PickerState.closed/open_for`,
  `picker_pan`, `picker_shift_tiles`, `picker_zoom`, `picker_click_at`,
  `picker_center_on`, `picker_pick_result`, `picker_pick_saved`,
  `picker_saved_index/add`, `picker_pending_coords_text`, `coord_pair_text`,
  `picker_pending_name`, `picker_result_name`, `picker_tile_status`,
  `truncate_chars`.
- `src/card.blood` — Phase-6b constellation card state and pure helpers:
  `CardState { open, name, slug, meaning, cls, abbr, key, image, img_w,
  img_h, rgba, image_error, caption, note, source }`, `CardState.closed /
  open_for`, constants (`CARD_PANEL_W = 820`, `CARD_PANEL_H = 640`,
  `CARD_FIGURE_W/H = 440`, kicker/fact labels + reference caption/note/source
  copy + image-error copy), `capitalize_first`, `card_fit` (contain fit +
  centre, returns `CardFit { x, y, w, h }`).
- `src/card_draw.blood` — Phase-6b modal drawing: `draw_card` (full-viewport
  scrim + centered 820×640 panel), `draw_card_header`, `draw_card_figure`,
  `draw_card_image`, `draw_card_facts`.
- `src/picker_draw.blood` — Phase-5 modal drawing: `draw_picker` (full-viewport
  scrim + centered 760 px panel), `draw_picker_map` (468×384 clipped map
  container with absolutely placed tile images + canvas crosshair + pointer/
  wheel input), `draw_picker_header/search/side/footer`. Search result rows
  (`res_<i>`) attach `Msg.PickerResultPick(i)` as the first statement inside
  the row container so clicking anywhere on the row (not only the tiny
  `disp` leaf) picks the result (`tests/views_click_tests.blood`).

## Picker contract (Phase 5)

- **Open/close**: HUD `Msg.PickOnMap` (Observer panel `PICK ON MAP` button)
  opens via `sky.app.open_picker`; `Msg.PickerClose` (Esc key, CANCEL, scrim
  click) discards pending and releases tile images. While open the modal
  overlay declares `overlay: true, blocks_input: true` and the app gates sky
  drag/click/wheel/PanKey handlers so no look or click-to-face leaks. Esc is
  bound with `View.key(.Escape, ui.Mods {}, Msg.PickerClose)` inside the modal
  panel.
- **Map**: `maptile.Viewport` (468×384, centre = current observer / pending
  spot, initial zoom 13). Tiles load through `sky.app.reload_picker_tiles` →
  `sky.data.load_map_view` → `maptile.load_viewport_capped` over the shared
  store cache (`sky.data.open_store_cache`, cache-first, capped at 24 tiles)
  with the OSM raster source `https://tile.openstreetmap.org/{z}/{x}/{y}.png`
  and identifying User-Agent `sky.data.OSM_TILE_USER_AGENT`. Missing/bad tiles
  never fail: the status line reports `tiles: N loaded · M missing · zoom Z`
  (+ `— map unavailable offline` when nothing loaded).
- **Placement technique**: each decoded tile RGBA is uploaded once through
  `imaging.ImageStore` → `ui.ImageId` and drawn with `View.image(key, ui.Size
  { w, h }, id)`. Because `View.image` is flow-laid, `picker_abs_image` wraps
  it in a transparent fill column (`justify` + `Box.pad`) for vertical offset
  and a fill row for horizontal offset. Positive offsets use leading padding
  with `Justify.Start`; negative offsets (tiles starting off the map edge) use
  trailing padding `span - (offset + size)` with `Justify.End` (negative
  `Insets` are clamped by layout). The fixed map container has
  `clip_children: true`, so tiles poking past any edge are clipped by pkg/ui.
- **Interactions**:
  - Drag: `PickerMapDown/Move/Up` with local pointer capture `down_x/y`,
    `last_x/y`, `down_ns`; moves call `picker_pan` (viewport + tile rects
    shift by the pointer delta); release reloads tiles. A press/release with
    `overlay.is_click(travel_x, travel_y, ms)` (`≤ 6 px`, `≤ 400 ms`) is a
    click; otherwise it is a pan (reload only).
  - Click: `picker_click_at` → `maptile.screen_to_lonlat` → pending point named
    `picked location` (sky.app may replace the name with a reverse-geocoded
    one when online).
  - Wheel: one integer zoom level per event, `maptile.zoom_by_policy` anchored
    at the pointer, clamped to `3..=18`; reload on change only.
- **Search**: text field (`View.field` keyed `picker_search`, Enter →
  `Msg.PickerSearch`) + SEARCH button; `Msg.PickerQueryInput(str)` updates the
  draft. `sky.app.picker_search` normalises the query, rejects < 2 chars with
  `type at least two characters`, otherwise calls
  `sky.data.search_hits`/`search_hits_cache_only` (top 5 results). Result rows
  (`PickerResultPick(i)`) set pending coords/name and re-centre the viewport.
  Failures set `search unavailable — check network` (never panic).
- **Saved places**: loaded from `sky.data.load_saved_places_or_empty` on open
  (sidebar rows, click → pending + centre). `SAVE THIS PLACE` writes the
  pending place via `sky.data.save_saved_places` (`picked location` fallback
  name), deduping by coordinates within `1e-5°`; feedback copy is `saved`,
  `already saved`, or `could not save place`. Saved places are intentionally
  modal-only (the Observer preset dropdown stays the 10 built-ins).
- **Apply/Cancel**: `USE THIS LOCATION` closes and applies pending as the
  observer (name from pending or `picked location`, timezone empty → LMT
  readout) via `sky.app.apply_observer`, seeding the observer drafts and
  reloading ON data layers. CANCEL/Esc discard pending and keep the observer.
  With the Phase-6c local clock the empty zone shows LMT (`YYYY-MM-DD HH:MM
  LMT`); preset/`USE MY LOCATION` observers keep their zone and show the zone
  abbreviation.

## Modal drawing details

- Full-viewport scrim `srgb(0,0,0,0.62)` (`overlay`/`blocks_input`), backdrop
  click → `Msg.PickerClose`, centered 760 px panel (bg `srgb(10,14,22,0.98)`,
  12 px radius, gold hairline, 14 px pad).
- Header: gold eyebrow `PICK A LOCATION` + shortcut hint
  `ESC closes · drag pans · wheel zooms · click picks`.
- Search row: 30 px-tall text field (mono 11) + SEARCH button.
- Body: map (468×384) | side column (254 px): `SAVED PLACES` list (max 4 rows
  + `+N more saved`), `SEARCH RESULTS` list (top 5 rows, name/truncated
  display name) or search status/hint.
- Footer: `PICKED <coords> · <name>` (magnitude + hemisphere via
  `coord_pair_text`), tile status line, `SAVE THIS PLACE`, `CANCEL`,
  `USE THIS LOCATION` (primary gold when a pending location exists).
- Crosshair: gold cross + diamond with dark underlay strokes painted on a
  map-sized `ui.canvas` at the pending point's map-local screen position.
- `HudData.picker_ready` controls whether the Observer panel renders the
  enabled `PICK ON MAP` button without the legacy caption; it is `true` in
  interactive runs and with `SKY_HUD_PICKER=1` (Phase-5 capture), and `false`
  by default so committed Phase-4 HUD captures stay byte-identical.

## Constellation card contract (Phase 6b)

- **Open/close**: `Msg.OpenCard(str)` (display name, e.g. `Orion` / `Boötes`)
  and `Msg.CloseCard` (Esc key, scrim click, close `✕` button). `sky.app`
  resolves the catalogue entry, lazily reads/decodes
  `<art_dir>/cards/<slug>.card.webp` through Plasma `imaging` (ImageIO WebP) and
  stores the decoded RGBA + dimensions in the `CardState`; the image upload is
  flushed into `imaging.ImageStore` (`flush_card_uploads`) and the key queued
  for release when the card closes or is replaced. `HudData.card` carries the
  state into `draw_hud`; when `card.open` is false `draw_card` declares nothing
  (so earlier captures stay byte-identical).
- **Layout**: full-viewport scrim `srgb(0,0,0,0.62)` (`overlay`/`blocks_input`)
  with a centred **820×640** panel (`srgb(10,14,22,0.98)`, radius 12, gold
  hairline, 18 px pad). Header: gold mono kicker `Renaissance-style study`,
  22 pt name title, 30×30 `✕` close button. Body row: left figure column
  (440 px) with a 440×440 clipped figure frame holding the fitted illustration
  (`card_fit`, contain + centre) and the caption underneath; right column with
  the facts block (`Name means` → `meaning`, `Figure` → capitalised `cls`,
  `IAU abbreviation` → `abbr`), the note paragraph and the provenance
  paragraph (`View.text_box` wrapping).
- **Copy**: kicker/fact labels and caption/note/source strings are verbatim
  from the reference `src/constellation-card.ts` (typographic apostrophes/em
  dash/middle dot preserved); the copy states the studies are original
  AI-generated Renaissance-style work, not Leonardo manuscripts or historical
  reproductions. A missing/failed decode shows the reference figure-error
  copy (`CARD_IMAGE_ERROR_NOTE`) instead of the image. The note's last
  sentence ("toggle ART to see it on the sky") is truthful since Wave 5c
  ships the ART layer; no deviation remains.
- **Modal gate**: `sky.app.on_msg` ignores `SkyDown/Move/Up/Cancel`, `Wheel`
  and `PanKey` while `card.open` (same gate as the picker), and the overlay
  declares `blocks_input`.

## Local civil clock + `USE MY LOCATION` (Phase 6c)

- **Pure clock formatting (`src/sky.hud.blood`).** `LocalClock { offset_min:
  i64, abbr: str }` is the looked-up zone offset + abbreviation; the package
  stays pure (no `needs`). `local_stamp_from_offset(jd, offset_min, abbr)`
  computes wall-clock parts from `jd` (seconds rounded like web `jdToMs`,
  minute floor, expiry at year boundaries via `civil_from_days`) and renders
  `YYYY-MM-DD HH:MM <abbr>`; `lmt_stamp(jd, lon_deg)` renders
  `ms + Math.round(lon*4) min` as `YYYY-MM-DD HH:MM LMT` (JS `Math.round`
  semantics = `floor(x + 0.5)`); `local_stamp(jd, zone, lon, clock)` picks the
  zone stamp only when `zone` is non-empty and `clock` is `.Some`, otherwise
  LMT. `normalize_abbr` mirrors the web `tzAbbr` normalization (`GMT`→`UTC`,
  `GMT+1`→`UTC+1`, numeric `+1245`→`UTC+12:45`, `+0900`→`UTC+9`, `-0330`→
  `UTC-3:30`, empty→`local`; letter abbreviations unchanged). `SkyReadout`
  `readout(state, constellation_count, clock)` now sets `when_text` from
  `local_stamp` (dock primary line + Sky-state stamp); `jd_text` remains
  `JD … UTC`.
- **Observer panel.** `HudUi.loc_status` / `loc_status_ok` carry the status
  line (empty until a click; ok gold style for success, warn `c_warn` for
  failures). The actions row is `APPLY` + `USE MY LOCATION`
  (`Msg.UseMyLocation`), with `PICK ON MAP` on the following row (web order;
  when `picker_ready == false` the button is rendered disabled and the stale
  legacy `map picker arrives in Phase 5` caption is gone — Wave 5a removes it
  so HUD captures show no placeholder copy). The status line renders as a
  wrapped text box under the buttons only when non-empty.
- **Locale truth / fixture.** `tests/fixtures/phase6/local_stamp_cases.json`
  (Node `Intl`, `scripts/gen_time_fixtures.mjs`) supplies 168 zone cases + 50
  LMT cases. Offsets and wall clocks match Intl 168/168; when JS Intl's en-US
  short name differs from the macOS system `%Z` abbreviation (e.g. `GMT+1` vs
  `BST`, `GMT+9` vs `JST`) the tests keep the real tz abbreviation at the
  same offset and record the divergences in
  `tests/fixtures/phase6/NOTES.md` / `tests/p6c_clock_locate_tests.blood`.
- **Evidence:** `tests/fixtures/phase6/qa_locate.script` (18/18 with
  `SKY_IPLOC_FIXTURE`) and `located.png`; all HUD/matrix captures were
  regenerated and their NOTES hashes updated.

## Wave 5a — right-column view entries

The top-right cluster shows `SKY`, `LAYERS`, `GALAXIES` (`Msg.OpenGalaxyAtlas`),
`MILKY WAY` (`Msg.OpenMilkyWay`) and, since Wave 5b, `SOLAR SYSTEM`
(`Msg.OpenSolarSystem`) in web order beside the existing panel toggles; each
opens the live GPU view card hosted by `sky.views`. The buttons are always
available (not part of the `SKY_HUD_PICKER` gate). Wave 5a.1 did not touch
`sky.hud` (HUD captures stayed byte-identical then); Wave 5b adds the new
button and regenerated every HUD-on capture and the 6/6 matrix baselines
(`report.json` and phase2/3 sky-only captures unchanged). New `Msg` arms:
`OpenSolarSystem`, `ViewSolarTab(u8)`, `ViewSolarBody(str)`,
`ViewSolarComet(str)`.

## Related tests / evidence

- `tests/p6c_clock_locate_tests.blood` — Intl fixture parity (offsets, wall
  clock, 50 match / 118 abbreviation divergences), LMT math, abbreviation
  normalization, DST boundary zone lookups, locate parser/observer selection,
  state glue (fixture/offline/matched preset), QA verbs and source wiring,
  committed `located.png`/NOTES hashes.
- `tests/p6b_cards_tests.blood` — card catalogue/copy (Orion/Andromeda/Boötes
  incl. unicode), asset/NOTES provenance, imaging WebP decode dims, fit math,
  open/close state + modal gate, label-click routing, QA card verbs, source
  wiring (Esc/CloseCard, blocks_input), committed capture hash.

- `tests/p5_picker_tests.blood` — picker state machine, tile placement
  geometry/clipping, loader offline/corrupt/eviction, click→lat/lon vs hand
  reference, pan/zoom anchor invariants, search fixture + cache-only path,
  saved places TempDir round-trip, modal gate, offline copy, QA verbs, capture
  + NOTES hash.
- `sky.app.selftest.blood` — picker + card + clock/locate checks embedded in
  the 78-check selftest (`SKY_QA=selftest`).
- `tests/fixtures/phase5/` — synthetic tiles, `qa_picker.script`,
  `picker_open.png`, `NOTES.md`.
- `tests/fixtures/phase6/` — `qa_card.script`, `constellation_card.png`,
  `qa_locate.script`, `located.png`, `local_stamp_cases.json`, `NOTES.md`.

## Wave 5c — layers drawer `ART` row

- `Layer.Art` (from `sky.model`) is the 10th toggle and the 5th drawer row:
  `DAYLIGHT | ART` (nodes `layer_daylight`, `layer_art`; label `ART` via
  `layer_label(.Art)`). Five rows of two buttons; the drawer height grows, and
  the HUD obstacle/declutter height `right_h` for an open layers drawer is
  `331.0` (was `308.0`, +23 px). The drawer background is translucent, so the
  brighter sky/ART shows through behind it by design, while buttons/text paint
  above.
- ART off is the default and leaves all previous HUD captures byte-identical;
  the row change shifts rows/capture hashes (Phase 4/5/6/7/8/9 NOTES).

## Wave 6a — chrome-safe title gutter

- **Window chrome rule**: pkg/ui live windows are `NSWindow` with
  `NSWindowStyleMaskFullSizeContentView` + transparent unified titlebar
  (`plasma/ui mac/shell_mac.m`), so native traffic lights (close/minimize/zoom,
  ~`x 8–68, y 8–24`) draw over the content top-left. **Never draw HUD content
  in the top-left safe box `x < 76, y < 28`** (except intentional
  full-viewport modal scrims, which sit behind native controls).
- **Constants** (`sky.hud.blood`): `CHROME_SAFE_LEFT = 88.0` (title gutter x)
  and `HUD_LEFT_PAD = 16.0` (panel/dock inset); the comment cites the
  fullSizeContentView/traffic-light geometry.
- **Layout** (`draw.blood` `draw_hud`): the left column stays at
  `HUD_LEFT_PAD = 16` and `y = 14`; the title block is wrapped in a
  `title_gutter` column with `pad.left = CHROME_SAFE_LEFT - HUD_LEFT_PAD`
  (same flow height, so Facing/Observer stay at their existing y). Title ink
  is now `x 88..281, y 15..62` (gold eyebrow dot at `(90, 19) = c_gold`);
  `hud_obstacles` title rect is `(88, 14, 360, 74)` so constellation label
  declutter avoids it. `hud_obstacles` still returns 5 rects; the facing
  panel starts below the title rect at `y = 98` and the right column starts at
  `x = vp_w - 16 - 264` (744 at 1024×768), far from the title's right edge.
- **Evidence**: `tests/p4_hud_tests.blood` `p4 chrome-safe title gutter` test
  (authored source x/constant, obstacle rects at 1280 and 1024, safe-box
  pixel probe vs `phase2/chicago_night.png`, gold dot pixel) and all HUD
  captures regenerated (hashes in each phase `NOTES.md`); phase2/3 sky-only
  captures stay byte-identical; matrix `report.json` unchanged.


## Wave 6b — ground-pass compositing note

The HUD is unchanged; the new gpu3d ground pass is drawn as an image node
(`ground_img`, external slot raw 3) between the ART overlay and the labels/
HUD, so the HUD, gauges, panels, cards and drawers still paint on top of the
enhanced terrain/structures/buildings. HUD captures were recaptured because
the foreground behind the HUD changed (see `tests/fixtures/phase4/NOTES.md`).
