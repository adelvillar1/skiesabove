# sky.views — modal GPU view-card host (Galaxy Atlas, Milky Way, Solar System)

Use when a Blood app needs the Wave 5a live `gpu3d` modal cards: Galaxy Atlas
(ten galaxies, orbit camera, presets, switcher, measured/adopted HUD panel)
and Milky Way (320,900-star model, labels, presets, HUD panel), presented as
an image inside the card UI.

Status: **v0.4.0** (Views Stage B animation + showcase migration; Stage A
button fixes + viewcard adoption), Blood 0.0.19, macOS arm64. Depends on
`sky.gpu` (v0.9.0), `sky.hud` (Msg), `sky.model`/`sky.data` (via app), Plasma
`geom`, `gpu3d` v0.9.0 (`allow_ffi`, `ffi.symbols: ["gpu3d_*"]`), **`showcase`
v0.1.0** (`allow_ffi`: `Pose`, `Clock`, `spin_labels`, `project_labels`,
`PlaqueScene` via sky.gpu), `imaging` (`allow_ffi`), `ui` (`allow_ffi`), and
Plasma **`viewcard` v0.1.1** (pinned submodule `plasma/viewcard`; modal shell,
corners, panel/kv rows, segmented, chips, click rows/cells and callout
overlay). The app root provides `std.sys.Host`, `ui.WindowHost`,
`ui.MacUnsafeHost`, `gpu3d.GpuMetal`, `imaging.ImageIO`; `sky.app` and `tests`
declare `Dep { name: "viewcard" }` + `Dep { name: "showcase", allow_ffi: true }`
too (selftest geometry / click-routing / animation tests).

## Files

- `src/views.blood` — pure state + transitions:
  - constants `VIEW_W = 1098`, `VIEW_H = 828`, `BAKE_SIZE = 512`,
    `VIEW_SLOT_RAW = 1`, `VIEW_PANEL_W = 1100`, `VIEW_PANEL_H = 830`,
    `VIEW_SCRIM_A = 0.66`, `INFO_PANEL_W = 356`, `INFO_PANEL_RIGHT = 14`,
    `INFO_PANEL_TOP = 46`, `INFO_PANEL_LEFT = 728`, `TITLE_CHROME_W = 486`,
    `TITLE_CHROME_H_GALAXY = 252`, `TITLE_CHROME_H_MILKY = 168`,
    `LABEL_DX = 14`, `LABEL_UP = 38` (5a.2), `LABEL_H = 26`, `LABEL_CHAR_W = 6.8`,
    `VIEW_KIND_GALAXY = 0`, `VIEW_KIND_MILKY = 1`, kicker/title/copy strings
    (`GALAXY_KICKER`, `MILKY_KICKER`, `MILKY_TITLE`, `MILKY_EYEBROW`,
    `MILKY_SUB`, `MILKY_METHOD` incl. adopted pattern-speed line,
    `GALAXY_UNITS`/`MILKY_UNITS`).
  - label/copy helpers: `label_chrome(kind)` (title/close/info panel/readout/
    controls/tabs chrome rects for `viewcard`), `label_rule(kind)`
    (pill-side for galaxy/Milky Way, ten candidate slots for solar),
    `label_chrome_blocked` (delegates to `viewcard.callout_chrome_blocked`),
    `strip_tag_suffix` (removes duplicated " (adopted)"/" (NED)"),
    `switcher_name` (explicit `short` label first: m83 → M83; else name/title),
    `switcher_code` (name-differs catalog id; NGC 1300 → ESO 547-31; m83 M83 →
    NGC 5236).
  - `ViewState` fields: `open`, `kind`, `galaxy_id`, `preset`, `yaw_deg`,
    `pitch_deg`, `dist`, `roll_rad`, `labels_on`, `dragging`, `rev`, caches
    (`cat`, `milky`, `active_gal`, `active_milky`), `world_labels`, projected
    `labels`, `total`, `error`.
  - `ViewState.closed()`, `is_galaxy`, `is_milky`, `pose`, `open_galaxy_loaded
    (mut vs, cat, id)` (unknown id falls back to first; preset 0; labels on),
    `open_milky_loaded(mut vs, model)`, `select_galaxy`, `next_galaxy` (wraps),
    `select_preset(0..3)` (resets orbit), `orbit`, `wheel`, `set_labels`,
    `drag_begin/drag_move/drag_end` (0.25°/px), `close` (drops caches,
    labels, total), `presets_for(kind)`, `readout_total_label`,
    `readout_epoch_label`.
- `src/view_gpu.blood` — `ViewGpu` and the frame pump:
  - `ViewGpu.new()`, `ViewGpu.slot() -> ui.ExternalSlot{raw:1}` (slot constant
    shared with `gpu3d.image_id` in the card draw; Wave 5c's on-sky ART
    overlay uses its own `sky.gpu.art_slot()` raw 2 so both can be bound).
  - `pump(mut gpu, mut vs, mut window) -> bool` (`needs { gpu3d.GpuMetal,
    ui.WindowHost, ui.MacUnsafeHost }`):
    - closed: unbinds window texture, frees scene/target/context, clears
      image_ready; safe no-op after release (returns false once clean);
    - open: lazily creates `GpuContext` + 1098×828 target; if
      `vs.rev != gpu.rendered_rev`, ensures the scene for
      `vs.scene_key()` (`"g:<id>"` or `"m"`) via sample + 512² bake + upload
      (records `build_ms`, `built_points`), renders `sky.gpu.draw_scene`, then
      `gpu3d.present_to_window(ctx, rt, window, ViewGpu.slot(), false)` and
      sets `image_ready`; projects labels with `sky.gpu.project_labels` and
      runs `layout_labels` → `viewcard.layout_callouts` with the app's chrome
      rects and `SlotRule` (anchor not under chrome; pill up-right or up-left
      near the right panel, or ten solar candidate slots; rejects pills
      colliding with chrome, other pills or anchors; sets
      `ScreenLabel.left`).
    - returns true when texture binding, image or labels changed; callers
      call `scene.invalidate()` and present a frame. Interactive runner flush
      and QA/capture paths call it every turn/step.
  - `ViewGpu` fields: `ctx`, `target`, `scene`, `bound`, `built_key`,
    `rendered_rev`, `image_ready`, `failed`, `build_ms`, `wall_ms`, `gpu_ms`,
    `built_points`.
- `src/views_draw.blood` — `draw_card(mut v, vs, gpu_ready)`: Plasma
  `viewcard.draw_shell` (full-viewport scrim 0.66 + centred 1100×830 panel with
  Escape + scrim close) with `viewcard.corner` wrappers (`view_title_at`,
  `view_info_at`, `view_close_at`, `view_readout_at`, `view_controls_at`),
  `close_button`, `panel`, `kv_row`/`section`, `segmented` (`vp_0..3`),
  `chips_row`/`chip` (`view_labels`), `click_cell` for the switcher grid (the
  `on_click` is attached to the cell container first) and `draw_callouts` for
  the label overlay (keys `view_lbl_<i>…`). Content:
  - 1098×828 image of `gpu3d.image_id(slot)` when `gpu_ready`, else a
    "building galaxy scene…/Milky Way…" placeholder; pointer drag orbits
    (`Msg.ViewDown/Move/Up`), wheel zooms (`Msg.ViewWheel`).
  - title block: kicker 10.2 px, h1 title 30 px, designation 11 px, eyebrow
    10.4 px, sub 11.8 px, galaxy switcher grid 5×2 (`Msg.ViewGalaxy`, 88×38
    tiles via `viewcard.click_cell`, names + unique codes: short label M83 →
    NGC 5236, NGC 1300 → ESO 547-31, etc.); close ✕ button and
    `viewcard.draw_shell` Escape binding; scrim click closes.
  - parameters & sources panel (356 px wide, right 14, top 46, pad 11):
    galaxy `MEASURED` rows + `MODEL — ADOPTED` rows (values with the
    duplicated " (tag)" stripped; tag gold when `adopted`/`NED`) + method
    note 11.4 px + sources 10.2 px; Milky Way 12 HUD rows (adopted tag warm)
    + METHOD + 7 sources; units/epoch line docked once at panel bottom (no
    footer strip elsewhere); fonts key 10.8 / value 10.0 / source 9.0.
  - labels: `viewcard.draw_callouts` — anchor marker at the projected 3D
    point (dark halo + light keyline + dark gap + 4.2 px ink dot; Sun = 9.6 px
    warm ring with dark centre + amber pill; selected comet = 14 px accent
    halo + accent pill), 6-step 1.5 px leader, dark pill (bg 0.92, 1 px
    border, radius 5, pad 6×4) with 11.2 px text; layout via
    `viewcard.layout_callouts` (pill-side for galaxy/Milky Way, 10 candidate
    slots for solar; `label_chrome` obstacles).
  - readout (`CAMERA RADIUS <d> kpc`, `MODEL EPOCH`/`EPOCH 0 Myr`, `POINTS
    (SAMPLED)`/`STARS` with commas, NICE scale bar + kpc/ly labels); preset
    segmented control (`Msg.ViewPreset`), `LABELS` chip
    (`Msg.ViewSetLabels`), hint.

## App wiring (`sky.app`)

`AppState.views: ViewState`, `view_gpu: ViewGpu`, `gpu_dir: str` (set in
`prepare_app`). `on_msg` arms: `OpenGalaxyAtlas` (m31), `OpenMilkyWay`,
`ViewGalaxy`, `ViewNextGalaxy`, `ViewPreset`, `ViewOrbit`, `ViewWheel`,
`ViewSetLabels`, `ViewDown/Move/Up`, `CloseView`; open helpers close picker
and card first (one modal at a time); sky pan/look/wheel/click/picker are
gated while `views.open`. `sky.app.main` draws `draw_card` in both HUD and
plain paths, calls `pump_view` in the interactive runner flush and before
QA/capture steps, calls `scene.invalidate()` before stepping GPU frames, and
provides `ui.MacUnsafeHost` + `gpu3d.GpuMetal` in the interactive, capture,
QA script and matrix roots. `SKY_QA_SCRIPT` verbs/expects live in
`sky.app/src/qa.blood` (see `tests/fixtures/phase7/NOTES.md`).

## Limits

- The card is presented as a flat image at target size (no mipmaps/blur
  backdrop); UI chrome is drawn by `pkg/ui` on top.
- One view open at a time; opening a card/picker closes it and releases GPU
  resources on the next pump.
- Labels are DOM-less text boxes positioned in a full-size layer; layout
  uses conservative pill-box estimates (title/close/info panel/readout/
  controls).
- Panel content is complete without scrolling at 1280×880; label counts per
  preset 2/2/2 (galaxy) and 6/6/3 (Milky Way) unchanged by the 5a.1 layout.
- Animation loop (Views Stage B): the 33 ms runner tick advances an open card
  clock (`apply_tick`) and re-pumps on revision change; frames otherwise render
  only on state revision changes (orbit, zoom, preset, galaxy switch, labels);
  closed views cost nothing.
- Tests: `tests/p7_views_tests.blood`; evidence + reproducibility:
  `tests/fixtures/phase7/NOTES.md`; bench `BENCH-VIEWS.md`.

## Wave 5b — Solar System card (v0.2.0) + Wave 5a.2 polish

- `src/solar_draw.blood`: `draw_solar_card` on the shared `viewcard` shell
  and corners; title (`The Solar System`), right `BODIES` panel
  (`viewcard.panel` + `kv_row` rows) with clickable Sun/planets/Pluto rows +
  `SELECTED` body panel (kind, orbital elements, heliocentric distance,
  radius/rotation/period/tilt, moon rows with `% R⊕`, JPL source column,
  SOURCE notes), comet list/facts panel, `PLANETS`/`COMETS` tabs
  (`viewcard.segmented` cells `solar_tabs_0/1`), bottom-left readout (FOCUS,
  CAMERA DIST u + `u = scaled scene units (au log-compressed)` legend, EPOCH
  JD, `POINTS (SAMPLED)`, `SCALE — NOT TO SCALE` + 5 scale lines), hints +
  `LABELS` chip, two-line credits
  (`Solar System Scope (CC BY 4.0) · KyleGough solar-system` / `JPL SBDB ·
  JPL SSD planetary data`). Body/moon/comet rows use `viewcard.click_row`
  (container-first `on_click`, with an inner `line` row preserving the
  horizontal layout) and the selected row highlight. Wave 5b.1: selected
  body/comet keeps the list visible above its detail panel; `sd_row` key
  column 104 px, credit 10 px high-contrast, readout unit legend. Uses the
  shared label overlay; labels for a focused body are suppressed.
- `views.blood`: `VIEW_KIND_SOLAR = 2`, `solar_*` copy/scale constants (Wave
  5b.1 subtitle names Pluto (dwarf planet) and both belts; `SOLAR_CREDIT` +
  `SOLAR_CREDIT_2`), `ViewState` solar fields (`tab`, `body`, `comet_des`,
  `solar_jd`, target `tx/ty/tz`, cached `solar`/`solar_comets`), `is_solar`,
  `solar_pose`, `open_solar_loaded`, `set_solar_tab`, `select_body`,
  `select_comet`, solar branches in `reset_pose`/`orbit`/`wheel`, `close`
  clears solar state, `readout_total_label` = `POINTS (SAMPLED)` for every
  kind (5a.2), `label_chrome_blocked` solar chrome boxes.
- `view_gpu.blood`: `ViewGpu.solar_scene`, `pump(..., gpu_dir: str)` (needs
  `std.sys.Fs`, `imaging.ImageIO`): decodes + bakes + uploads Solar lazily on
  first open (`solar_scene_key = "s"`) and caches it by `built_key` (Wave 5b.1
  fix: the old check required `gpu.scene`, so solar rebuilt decode+bake+upload
  on every revision), renders via `sky.gpu.draw_solar`, frees the other scene
  kind on switch/close, recomputes solar labels from the active tab every
  frame, promotes and highlights (`hi`) the selected comet's label, and
  suppresses a focused body's own label. `layout_labels` → `viewcard.layout_callouts`
  (Stage A): solar labels use `SlotRule.candidate_slots()` (10 candidate pill
  offsets alternating left/right and up/down, avoiding all anchors) and always
  place a highlighted selected-comet pill; non-solar views use
  `SlotRule.pill_side()` (two-position layout byte-for-byte).
- `views_draw.blood` (5a.2/5b.1): anchor markers dark halo 10.8 px + light
  keyline ring 8.4 px + dark gap 6.4 px + light dot 4.2 px (Sun: dark halo +
  warm ring + dark centre; selected comet: extra 14 px accent halo); 6-step
  leaders to the nearest pill edge; solar pills use the `layout_labels`
  `px/py` positions; info panel typography 10.6–10.8/9.8/9.6 key/value/source,
  notes 11.4, credit 10.0 px `sd_text_dim`.
- Tests/evidence: `tests/solar_tests.blood`,
  `tests/fixtures/phase8/NOTES.md`, `BENCH-VIEWS.md`.

## Views Stage A (2026-12-26) — button fixes + viewcard adoption

- **Buttons:** `on_click` moved to the first statement inside the switcher
  cell (`viewcard.click_cell`), solar body/moon/comet rows
  (`viewcard.click_row`) and the picker search result rows (`picker_draw.blood`);
  the container now receives the click (previously only the tiny `sw_code` /
  `›` chevron / result `disp` leaf did; other clicks fell through to the
  canvas `ViewDown/ViewUp`). `tests/views_click_tests.blood` drives every
  control's rect centre and corner through a real headless `ui.Scene` and
  asserts the exact `sky.hud.Msg` (never an empty sequence or canvas
  passthrough), plus an overlay-does-not-swallow check, picker result rows,
  and a static `on_click`-after-`}` lint.
- **viewcard v0.1.1** (Plasma submodule `plasma/viewcard`): shell/scrim/
  Escape, corners, info/readout panels, `kv_row`/`section`, segmented presets
  and tabs, chips/chips_row, click rows/cells and callout layout/draw.
  App-side keeps canvas/image input, switcher `switcher_name`/`switcher_code`,
  copy constants, info row data, readout/scale bar, `strip_tag_suffix` and
  astronomy content. v0.1.1 fixed `draw_shell` centring (the v0.1.0 shell
  omitted right/bottom Fill spacers; see its known-issues KI-11).
- **Switcher label:** `sw_m83` uses the explicit `short` label `M83` over
  `NGC 5236` (single-line in the 88×38 cell); phase7 galaxy captures
  `galaxy_m31_observed` `7374eb411e16…`, `galaxy_m31_face` `6f82b5113f07…`,
  `galaxy_ngc4565_edge` `96b807c87cc5…` regenerated; Milky Way + solar + all
  other captures byte-identical.
- Tests add `tests/views_click_tests.blood` (4); `sky.app`/`tests` declare
  `Dep { name: "viewcard" }`.

## Views Stage B (2026-12-26) — animation clocks + showcase migration

- **Animation state:** `ViewState` adds `spin_myr`, `playing`, `diff_on`,
  `diff_mix`, `solar_speed_ix`; pure `advance(dt) -> bool` (dt clamp 0..0.1;
  galaxy/Milky `spin_myr += dt*10` while playing; `diff_mix` eases toward
  `diff_on` by `1 − 0.0015^dt` even paused; solar `jd += dt*6*speed(ix)` with
  JD_2050→JD_1950 modulo wrap, `[JD_1950, JD_2050]` clamp and focused-body
  camera follow), `set_playing`, `set_diff`, `set_solar_speed`, `solar_now`,
  `spin_theta`, `spin_params`, `clock`, `solar_advance`,
  `follow_solar_body`. Resets on open/select/close; preset/orbit/wheel leave
  clocks untouched. Constants `VIEW_MYR_PER_SEC 10`, `SOLAR_DAYS_PER_SEC 6`,
  `SOLAR_SPEEDS [0.25, 1, 8, 60]`, `JD_1950 2433282.5`, `JD_2050 2469807.5`.
- **Render:** `view_gpu.blood` builds `sky.gpu.ViewScene` from `showcase`
  (`upload_scene` per kind with `spin_for_galaxy`/`spin_for_milky`), passes
  `vs.clock()` to `sky.gpu.draw_scene`, uses
  `showcase.camera_for_pose`/`project_labels`/`ProjectOptions.decluttered()`
  and `showcase.spin_labels(..., LABEL_R_FLOOR)` for galaxy/Milky labels when
  `spin_myr != 0` (t=0 stays untouched), `showcase.ScreenLabel`/`WorldLabel`.
- **Controls:** galaxy/Milky chips row adds `PAUSE` (`view_play`,
  `ViewSetPlaying(!playing)`) and for Milky Way `DIFFERENTIAL` (`view_diff`,
  `ViewSetDiff(!diff_on)`); solar controls add `PAUSE`/`PLAY` (`view_play`),
  `NOW` (`view_now`, `ViewSolarNow`) and speed segmented `solar_speed_0..3`
  `¼×/1×/8×/60×` (`ViewSetSolarSpeed(ix)`). Epoch readout shows live
  `${round(spin_myr)} Myr` on galaxy/Milky; solar `EPOCH JD` is live from
  `solar_jd`. Click-routing tests cover every new control (centre+corner).
- **Tests/evidence:** `tests/anim_tests.blood` (7 tests; pure clock math,
  ViewState advance/resets/rev discipline/solar rates/wrap/NOW/follow, spin
  labels, GPU render-at-T probes, QA phase12 script + captures);
  `tests/fixtures/phase12/` NOTES + `qa_anim.script` (30/30, 3 captures).
  Stage B regenerated phase7 (6) and phase8 (5) cards for the new visible
  controls (diffs confined to control strips + ≤1 px showcase label projection
  rounding); all other captures byte-identical.
