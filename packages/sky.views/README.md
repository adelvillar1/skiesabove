# sky.views — modal GPU view-card host (Galaxy Atlas + Milky Way)

Use when a Blood app needs the Wave 5a live `gpu3d` modal cards: Galaxy Atlas
(ten galaxies, orbit camera, presets, switcher, measured/adopted HUD panel)
and Milky Way (320,900-star model, labels, presets, HUD panel), presented as
an image inside the card UI.

Status: **v0.1.0** (Wave 5a), Blood 0.0.19, macOS arm64. Depends on
`sky.gpu`, `sky.hud` (Msg), `sky.model`/`sky.data` (via app), Plasma `geom`,
`gpu3d` v0.1.0 (`allow_ffi`, `ffi.symbols: ["gpu3d_*"]`), `imaging`
(`allow_ffi`) and `ui` (`allow_ffi`). The app root provides
`std.sys.Host`, `ui.WindowHost`, `ui.MacUnsafeHost`, `gpu3d.GpuMetal`,
`imaging.ImageIO`.

## Files

- `src/views.blood` — pure state + transitions:
  - constants `VIEW_W = 1098`, `VIEW_H = 828`, `BAKE_SIZE = 512`,
    `VIEW_SLOT_RAW = 1`, `VIEW_PANEL_W = 1100`, `VIEW_PANEL_H = 830`,
    `VIEW_SCRIM_A = 0.66`, `VIEW_KIND_GALAXY = 0`, `VIEW_KIND_MILKY = 1`,
    kicker/title/copy strings (`Galaxy Atlas — ten galaxies on measured
    structure`, `The Milky Way`, etc.).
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
    shared with `gpu3d.image_id` in the card draw).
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
      filters those under UI chrome (`label_blocked_by_chrome`).
    - returns true when texture binding, image or labels changed; callers
      call `scene.invalidate()` and present a frame. Interactive runner flush
      and QA/capture paths call it every turn/step.
  - `ViewGpu` fields: `ctx`, `target`, `scene`, `bound`, `built_key`,
    `rendered_rev`, `image_ready`, `failed`, `build_ms`, `wall_ms`, `gpu_ms`,
    `built_points`.
- `src/views_draw.blood` — `draw_card(mut v, vs, gpu_ready)`: full-viewport
  scrim (0.66, `blocks_input: true`) + centred 1100×830 panel (`clip_children`)
  with:
  - 1098×828 image of `gpu3d.image_id(slot)` when `gpu_ready`, else a
    "building galaxy scene…/Milky Way…" placeholder; pointer drag orbits
    (`Msg.ViewDown/Move/Up`), wheel zooms (`Msg.ViewWheel`).
  - title block: kicker, h1 title, designation/eyebrow, sub copy, galaxy
    switcher grid 5×2 (`Msg.ViewGalaxy`) with names + codes; close ✕ button
    and `v.key(.Escape, …, Msg.CloseView)`; scrim click closes.
  - parameters & sources panel: galaxy `MEASURED` rows + `MODEL — ADOPTED`
    rows (tag gold when `adopted`) + method note + sources; Milky Way 12 HUD
    rows + METHOD + 7 sources; panel scrolls/clips inside the card height.
  - labels pills (warm for Sun/Centre/`t`, ink otherwise) at projected
    `ScreenLabel` positions; readout (`CAMERA RADIUS <d> kpc`, `MODEL
    EPOCH`/`EPOCH 0 Myr`, `POINTS (SAMPLED)`/`STARS` with commas, NICE scale
    bar + kpc/ly labels); preset segmented control (`Msg.ViewPreset`),
    `LABELS` chip (`Msg.ViewSetLabels`), hint; footer credits.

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
- Labels are DOM-less text boxes positioned in a full-size layer; chrome
  rectangles are culled conservatively (title/info/readout/controls/footer).
- No animation loop: frames render only on state revision changes (orbit,
  zoom, preset, galaxy switch, labels); closed views cost nothing.
- Tests: `tests/p7_views_tests.blood`; evidence + reproducibility:
  `tests/fixtures/phase7/NOTES.md`; bench `BENCH-VIEWS.md`.
