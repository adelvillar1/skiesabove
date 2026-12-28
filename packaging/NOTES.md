# Skies Above app icon

- **Model:** `qwen-image-3.0-pro` (Alibaba Cloud Token Plan) via DashScope native
  multimodal generation endpoint
  `https://token-plan.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
  (the token-plan OpenAI-compatible endpoint has no `/images/generations` — 404).
  Alternative that also works with the same key: `POST .../compatible-mode/v1/chat/completions`
  with `model: qwen-image-3.0-pro`, content parts `[{"type":"text","text":...}]` and
  optional `modalities: ["image","text"]` (returns a 2048² image URL). Hermes's
  `image_gen` openai plugin only calls `/images/generations`, which this host 404s.
- **Prompt:** saved in `scripts/finalize_icon.py` header context (four-point
  star + Milky Way + twilight horizon + observer and tripod telescope).
- **Raw output:** `qwen_icon_raw.png` (1024x1024 RGB, generated 2026-12-27) —
  the generator baked opaque white outside a rounded tile.
- **Finalize:** `scripts/finalize_icon.py` — deterministic corner inpaint
  (diffusion from neighbouring art; 34,836 px), 1.06x overscan into the macOS
  grid (824 px squircle body in a 1024 canvas, superellipse p=5, transparent
  outside), writes `AppIcon-1024.png`, `AppIcon.icns`, `icon_preview.png`
  (light/dark), `icon_sizes.png` (16/32/64/128/256).
- **Fallback:** `scripts/make_icon.py` is a procedural PIL generator (night sky,
  ridges, telescope silhouette) used for the first draft; not shipped.
- **Vision review:** final icon PASS (composition, squircle/alpha, 64 px legibility;
  32 px readable, 16 px colour identity only).
- **Packaging:** `scripts/package_dmg.sh [version]` builds
  `build/package/SkiesAbove.app` (launcher cds into `Contents/Resources` so the
  app's relative `data/assets`, `data/gpu`, `data/art` paths resolve), ad-hoc
  codesigns it, and writes `dist/SkiesAbove-<version>.dmg` (volume
  "Skies Above <version>" with an Applications symlink).

## Release artifact — 1.1.0 (Wave 10 closeout, 2026-12-27)

- **Build command:** `scripts/package_dmg.sh 1.1.0` (default VERSION is now
  1.1.0; `sky.hud.APP_VERSION = "1.1.0"` mirrors it and feeds the About card).
- **Artifact:** `dist/SkiesAbove-1.1.0.dmg` — **85,864,644 bytes** (82M),
  sha256 `70fbfd207c6da776f4d050a42fee0dbed075b1d71748c2aacdf1e25bce1ce162`
  (rebuilt from the closeout commit so the bundle carries the updated
  `NOTICE.md` location-data section; binary/icon/captures unchanged from the
  first build).
  `dist/` is gitignored (untracked); rebuild from the recorded commit.
- **Bundle:** `SkiesAbove.app` 84M (data 78M), binary
  `Contents/MacOS/SkiesAbove-bin` 5,118,416 bytes, sha256
  `8003246df92bd423b929846fb1a19d36b4d2b81cafdadfad9b2dda871161ba28`
  (arm64 Mach-O release, Blood 0.0.19).
- **DMG verify:** `hdiutil verify` → checksum VALID; `hdiutil attach
  -nobrowse -readonly` → `/Volumes/Skies Above 1.1.0`; `hdiutil detach` clean
  (no leftover 1.1.0 volume).
- **Mounted bundle verification** (from the mounted image, then copied out):
  - `plutil -lint Contents/Info.plist` → OK;
    `CFBundleIdentifier = com.alejandrodelvillar.skiesabove`,
    `CFBundleShortVersionString = 1.1.0`, `CFBundleVersion = 1.1.0`,
    `CFBundleName = Skies Above`, `CFBundleExecutable = SkiesAbove`,
    `CFBundleIconFile = AppIcon`.
  - `Contents/Resources/AppIcon.icns` sha256
    `75a6610013619d85b6b3871fd0fb0eadb8c1469ed824bea68f6a0b727e6df683`
    — byte-identical to `packaging/AppIcon.icns`.
  - `codesign -dv --verbose=2` → `Identifier=com.alejandrodelvillar.skiesabove`,
    `Format=app bundle with generic`, `Signature=adhoc`, `TeamIdentifier=not
    set`; `codesign --verify --deep --strict` passed at build.
  - Copied-out binary byte size matches the build tree (5,118,416 B, same
    sha256).
  - Headless capture from the copied-out app: night frame 1280×880 PNG
    (`SKY_CAPTURE_JD=2461395.75 SKY_CAPTURE_PNG=…`, scratch store) —
    sha256 `36060d06174ad066dbf20e592dae92112e87bb0ef198701c53ec1e3c94e16e0d`;
    About-on capture (`SKY_HUD=1 SKY_HUD_ABOUT=1 SKY_ABOUT=1`) also renders the
    About card with the bundled `data/assets/about_icon.png`
    (sha256 `b2530c3c…`, 1280×880) — vision read confirmed icon + `Version
    1.1.0` + three attribution lines.
- **Known packaging notes:** committed DEM fixtures (`tests/fixtures/dem/`)
  are not bundled, so the packaged app's default `SKY_TERRAIN_DEM=fixture`
  mode shows the visible `procedural terrain (no DEM)` status line unless
  `SKY_TERRAIN_DEM=live` caches tiles; `SKY_QA=selftest` needs the repo
  fixtures (dev harness, not a shipping path).

## Release artifact — 1.2.0 (Wave 11 closeout, 2026-12-28)

- **Build command:** `scripts/package_dmg.sh 1.2.0` (default VERSION is now
  1.2.0; `sky.hud.APP_VERSION = "1.2.0"` mirrors it and feeds the About card).
- **Artifact:** `dist/SkiesAbove-1.2.0.dmg` — **118,039,017 bytes** (113M),
  sha256 `e5a3e1fb31022cb4c488b57d3374c619ca8f71ed34675d49e3a04df9b629ee42`.
  `dist/` is gitignored (untracked); rebuild from the closeout commit.
- **Bundle:** `SkiesAbove.app` 114M (data 107M — Wave 11 assets: facade 148.75
  MiB upload / flora 55.25 MiB / terrain 44.0 MiB), binary
  `Contents/MacOS/SkiesAbove-bin` **5,679,136 bytes**, sha256
  `842cb48aca9c1549eb6216b7bdd24074d06e6863ceea126c2b9a4bdf54ffbded`
  (arm64 Mach-O release, Blood 0.0.19).
- **DMG verify:** `hdiutil verify` → checksum VALID (CRC32 `0A7E0D52`);
  `hdiutil attach -nobrowse -readonly` → mounted at a scratch mountpoint
  (volume `Skies Above 1.2.0`, `Applications` symlink + `SkiesAbove.app`);
  `hdiutil detach` clean (`"disk5" ejected`, 0 leftover 1.2.0 volumes).
- **Mounted bundle verification** (from the mounted image, then copied out):
  - `plutil -lint Contents/Info.plist` → OK;
    `CFBundleIdentifier = com.alejandrodelvillar.skiesabove`,
    `CFBundleShortVersionString = 1.2.0`, `CFBundleVersion = 1.2.0`,
    `CFBundleName = Skies Above`, `CFBundleExecutable = SkiesAbove`,
    `CFBundleIconFile = AppIcon`.
  - `Contents/Resources/AppIcon.icns` sha256
    `75a6610013619d85b6b3871fd0fb0eadb8c1469ed824bea68f6a0b727e6df683`
    — byte-identical to `packaging/AppIcon.icns`.
  - `codesign -dv --verbose=2` → `Identifier=com.alejandrodelvillar.skiesabove`,
    `Format=app bundle with generic`, `Signature=adhoc`, `TeamIdentifier=not
    set`; `codesign --verify --deep --strict` passed at build.
  - Copied-out binary byte size matches the build tree (5,679,136 B, same
    sha256).
  - Headless capture from the copied-out bundle: night frame 1280×880 PNG
    (`SKY_CAPTURE_JD=2461395.75 SKY_CAPTURE_PNG=…`, scratch store) —
    **829,635 bytes**, sha256
    `3798f067a47d0cc84b1697b61d4d58df12fcbf2c1871d6d343140aad20e59558`;
    About-on capture (`SKY_HUD=1 SKY_HUD_ABOUT=1 SKY_ABOUT=1`, day JD
    `2461213.25`) — **856,009 bytes**, sha256
    `3ef9c603c7101b5b1617fc0fca29f718eee1bc4f718dedc60ef8a3eeaf1e6479`;
    vision read confirmed the icon, **`Version 1.2.0`** and all five
    attribution lines (OSM, Overture, Mapzen, Poly Haven, Plasma) unclipped.
- **Known packaging notes:** committed DEM fixtures (`tests/fixtures/dem/`)
  are not bundled, so the packaged app's default `SKY_TERRAIN_DEM=fixture`
  mode prints/ships `status_terrain=procedural terrain (no DEM)` (visible in
  the capture run: `sky.app: status_terrain=procedural terrain (no DEM)`)
  unless `SKY_TERRAIN_DEM=live` caches tiles; the loc bundles
  (`tests/fixtures/loc/`) are also dev fixtures, not bundled — the packaged
  app runs the synthetic path (`SKY_SITE` unset). `SKY_QA=selftest` needs the
  repo fixtures (dev harness, not a shipping path).
