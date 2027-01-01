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

## Release artifact — 1.3.0 (Wave 12 closeout, 2026-12-28; rebuilt at final HEAD)

- **Build command:** `scripts/package_dmg.sh 1.3.0` (VERSION default 1.3.0;
  `sky.hud.APP_VERSION = "1.3.0"` mirrors it and feeds the About card).
  **Rebuilt in Phase 7 at final HEAD** (fix A env-face basis + fix B night
  lines + 105 re-pinned fixture PNGs); final pins: gpu3d v0.15.0 `fd6e480`,
  facade v0.7.0 `0df7e32`, terrain v0.6.0 `caa0ada`, flora v0.8.0 `2df6827`,
  weather v0.1.1 `077ac14`, typology v0.1.0 `974d9d3`, plasma root `830e159`.
  Supersedes the Phase 6 build at `87bd444` (134,338,006 B sha
  `368e0a8a05e009821e2bb76d3e9c083d8a998d7eb8a985d40c30e4c839d1b3e0`).
- **Artifact:** `dist/SkiesAbove-1.3.0.dmg` — **133,364,311 bytes** (127.2 MiB;
  ceiling ≤ 150 MB), sha256
  `2cb2697c5e46cf42b9889b2a4085ff683e109dab635f1e03f0df8d057f5f6118`
  (1.2.0 was 118,039,017 B; delta +15,325,294 B; −973,695 B vs the Phase 6
  build). `dist/` is gitignored; rebuild from the closeout commit.
- **Bundle:** `SkiesAbove.app` 135,636 KiB (data/ 128,128 KiB; binary
  `Contents/MacOS/SkiesAbove-bin` **6,009,424 bytes**, sha256
  `5fbd22d54db7f65ebc948e616cbcc43240cc45bcd0bc9a9ab97a12d2f221610a`,
  arm64 Mach-O release, Blood 0.0.19). Data carries the real data:
  `data/sites/{chicago,chicago_res,chicago_ind,golden}/` 20 files;
  `data/dem/{same 4}/` 56 z14 tiles; `data/weather/` 21 files (5 fixture
  pairs + `SOURCES.md` + `raw/` provenance); `data/fixtures/phase3/` 10 files
  (`overpass_chicago.json` + 9 `terrain/` tiles — runtime only, the 1.1 MB
  capture PNG and NOTES are NOT bundled). `Contents/Resources/NOTICE.md`
  is bundled (with ambientCG Grass004 CC0, Open-Meteo CC BY 4.0, AWC METAR
  public domain + weather fixture provenance); README is not bundled.
- **DMG verify:** `hdiutil verify` → checksum **VALID** (CRC32 `$EFA28431`);
  `hdiutil attach -nobrowse -readonly` → mounted at a scratch mountpoint
  (volume `Skies Above 1.3.0`, `Applications` symlink + `SkiesAbove.app`);
  `hdiutil detach` clean (`disk4 ejected`, 0 leftover 1.3.0 volumes).
- **Mounted bundle verification** (from the mounted image, then copied out to
  a scratch dir):
  - `plutil -lint Contents/Info.plist` → OK; `CFBundleIdentifier =
    com.alejandrodelvillar.skiesabove`, `CFBundleShortVersionString = 1.3.0`,
    `CFBundleVersion = 1.3.0`, `CFBundleExecutable = SkiesAbove`,
    `CFBundleIconFile = AppIcon`.
  - `Contents/Resources/AppIcon.icns` sha256
    `75a6610013619d85b6b3871fd0fb0eadb8c1469ed824bea68f6a0b727e6df683` —
    byte-identical to `packaging/AppIcon.icns`.
  - `codesign -dv --verbose=2` → `Identifier=com.alejandrodelvillar.skiesabove`,
    `Format=app bundle with generic`, `Signature=adhoc`, `TeamIdentifier=not
    set`; `codesign --verify --deep --strict` passed at build.
  - Copied-out binary byte-identical to the build tree (6,009,424 B, same
    sha256 `5fbd22d5…`).
- **Copied-out bundle runs** (cwd `…/Copied/SkiesAbove.app/Contents/Resources`,
  `SKY_OFFLINE=1`, scratch store):
  - **Default boot, no `SKY_SITE`** → `auto` resolves bundled `chicago`:
    `qa_bundle_site.script` **41/41** (`site_choice=auto`,
    `site_effective=chicago`, `ground_site_kind=bundled`, `loc_buildings=192`,
    `ground_dem_base_m=181.2906`, `status_site=site: chicago (bundled)`,
    `status_buildings=buildings: 192 (chicago)`, `status_terrain` empty, no
    `procedural terrain (no DEM)`); chips from the bundle: `chicago_res` 493
    buildings / base 182.7127, `golden` 233 / 1729.54, `synthetic`, `auto`,
    Boulder → `golden`, New York → `synthetic` fallback with
    `site: 40.7128,-74.0060 (no bundled site; offline)`.
  - **Day capture** (`SKY_HUD=1 SKY_CAPTURE_JD=2461213.25`): 1280×880 PNG
    **1,121,048 B**, sha256
    `5366e5ade6cad3bb7b00accdea4704455ed0852b137b7c04df25e8f1b239dd8f`;
    `status_osm=loc: 192 buildings, 400 cells (chicago, fixture)`, no
    `procedural terrain (no DEM)`; vision: observer **Chicago**, status
    `loc: 192 buildings, 400 cells (chicago, fixture)`, no procedural line.
  - **GOLDEN chip click** (scratch script `msg set_jd 2461213.25`, `msg
    set_site golden`, `SKY_HUD_PANELS=sky`): 1/1 steps; capture 1280×880
    **1,257,100 B**, sha256
    `c68eba6e4e6c9b0876a68cca803bc88fcb8bf66b12f57af2b4fd4b231b29108e`;
    vision: SITE section `AUTO SYN LOOP` / `RES IND GOLDEN` with **GOLDEN**
    highlighted, `effective: golden`, status
    `loc: 233 buildings, 400 cells (golden, fixture) · from_data 97.4 %`, no
    clipping in the panel.
  - **Weather fixture from the bundle** (`SKY_WEATHER=fixture:sct_kmdw_281153Z
    SKY_SITE=chicago_res`): `qa_bundle_weather.script` **9/9** —
    `weather_state_kind=obs`,
    `weather_status_line=clouds: 50 % SCT 25000 ft, FEW 1800 ft (METAR KMDW
    281153Z)`, `clouds_cover_pct=50`, `clouds_layers=2`, `clouds_occ=0.3125`,
    `clouds_draw=on`, `clouds_occlude_on=on`, `layer_weather=on` (deck bound
    from `data/weather/sct_kmdw_281153Z.*`).
  - **About-on capture** (`SKY_HUD=1 SKY_HUD_ABOUT=1 SKY_ABOUT=1
    SKY_CAPTURE_JD=2461213.25`): 1280×880 **1,011,300 B**, sha256
    `fa185e67a6c5126460ad5b109f8b27f895370dd7f0f660c5947deb2d8c743e0f`;
    vision read: **`Version 1.3.0`** + all 7 attribution lines (OSM, Overture,
    Mapzen, Poly Haven, ambientCG Grass004, NOAA/NWS AWC METAR + Open-Meteo,
    Built with Plasma), none clipped/overlapping.
- **Repo-mode pitfalls:** `SKY_QA=selftest` / matrix / capture fixtures still
  need the repo fixtures (dev harness, not a shipping path); repo mode (no
  `data/sites`) keeps `SKY_SITE` default `synthetic`, so the committed
  captures and the golden matrix are unaffected apart from the HUD re-captures
  (see README §Wave 12 Phase 6).
- **Not included:** README (not bundled); phase3 capture PNG/NOTES (excluding
  the phase3 runtime fixture); no credentials, no GBA data, no live weather
  fetch in tests.

## Release artifact — 1.4.0 (Wave 13 closeout, 2026-12-29)

- **Build command:** `scripts/package_dmg.sh 1.4.0` (default VERSION is now
  1.4.0; `sky.hud.APP_VERSION = "1.4.0"` mirrors it and feeds the About card).
  Final pins: gpu3d v0.16.0 `a349bbd`, terrain v0.7.0 `e837403`, facade v0.8.0
  `4ce22cc`, flora v0.9.0 `1a9e95d`, weather v0.1.1 `077ac14`, typology v0.1.0
  `974d9d3`, plasma root `274bbea`.
- **Artifact:** `dist/SkiesAbove-1.4.0.dmg` — **155,394,997 bytes** (148.2 MiB;
  ceiling **≤ 175 MB**), sha256
  `77e3dd438c4a0573b6f8ca4086de3d276dcd8bc9be3c65d65fb0df08848bd6a4`
  (1.3.0 was 133,364,311 B; +22,030,686 B for the Wave 13 scanned substrate /
  terrain tiles / hero leaf atlas). `dist/` is gitignored; rebuild from the
  closeout commit. **First build was 188,079,109 B (over the 175 MB ceiling)**
  because `data/assets/terrain_materials/` (25 MiB build-time scanned sources)
  and the new `data/assets/facade_substrate/` (6.6 MiB) were copied into the
  bundle; both are build-time only (never uploaded at runtime — repo bake
  tools/tests read them), so `package_dmg.sh` now removes them after copying
  `data/assets` (1.3.0 carried `terrain_materials`; 1.4.0 does not).
- **Bundle:** `SkiesAbove.app` **156,960 KiB** (data **149,284 KiB**; binary
  `Contents/MacOS/SkiesAbove-bin` **6,177,376 bytes**, sha256
  `210d8ed55ab1148194fe7d8ad86eded5c3093d62b73e49a9dfb970f1900dce94`,
  arm64 Mach-O release, Blood 0.0.19). Data carries `data/sites` 20 files,
  `data/dem` 56, `data/weather` 21, `data/fixtures/phase3` 10, plus runtime
  `data/assets/{facade_tiles,flora_tiles,terrain_tiles}` (and gpu/art).
  `Contents/Resources/NOTICE.md` is bundled with the Wave 13 scanned CC0
  sets (Poly Haven terrain/facade, ambientCG Plaster001 + LeafSet004/005;
  no Qwen line — licence gate NO-GO). README not bundled.
- **DMG verify:** `hdiutil verify` → checksum **VALID** (CRC32 `$9258CA07`);
  `hdiutil attach -nobrowse -readonly` mounted at a scratch mountpoint
  (volume `Skies Above 1.4.0`, `Applications` symlink + `SkiesAbove.app`);
  `hdiutil detach` clean (`disk4 ejected`, 0 leftover 1.4.0 volumes).
- **Mounted bundle verification** (from the mounted image, then copied out to
  a scratch dir):
  - `plutil -lint Contents/Info.plist` → OK; `CFBundleIdentifier =
    com.alejandrodelvillar.skiesabove`, `CFBundleShortVersionString = 1.4.0`,
    `CFBundleVersion = 1.4.0`, `CFBundleName = Skies Above`,
    `CFBundleExecutable = SkiesAbove`, `CFBundleIconFile = AppIcon`,
    `CFBundlePackageType = APPL`.
  - `Contents/Resources/AppIcon.icns` sha256
    `75a6610013619d85b6b3871fd0fb0eadb8c1469ed824bea68f6a0b727e6df683` —
    byte-identical to `packaging/AppIcon.icns`.
  - `codesign -dv --verbose=2` → `Identifier=com.alejandrodelvillar.skiesabove`,
    `Format=app bundle with generic`, `Signature=adhoc`, `TeamIdentifier=not
    set`; `codesign --verify --deep --strict` passed at build (`valid on disk /
    satisfies its Designated Requirement`).
  - Copied-out binary byte-identical to the build tree (6,177,376 B, same
    sha256 `210d8ed5…`).
- **Copied-out bundle runs** (cwd `…/Copied/SkiesAbove.app/Contents/Resources`,
  `SKY_OFFLINE=1`, scratch store):
  - **`qa_bundle_site.script` 41/41** (boot `auto` → bundled `chicago`, status
    `site: chicago (bundled)`, 192 buildings, base 181.2906, `status_terrain`
    empty; chips `chicago_res` 493 / `golden` 233 / `synthetic` / New York
    fallback `site: 40.7128,-74.0060 (no bundled site; offline)`).
  - **`qa_bundle_weather.script` 9/9** with `SKY_SITE=chicago_res
    SKY_WEATHER=fixture:sct_kmdw_281153Z`: `weather_state_kind=obs`,
    `weather_status_line=clouds: 50 % SCT 25000 ft, FEW 1800 ft (METAR KMDW
    281153Z)`, `clouds_draw=on`.
  - **Boot auto day capture** (`SKY_HUD=1 SKY_CAPTURE_JD=2461213.25`, default
    view): 1280×880 **994,128 B**, sha256
    `90f840bf0345928f12423045274d5f11d585553324c402f1e94e8d138628e523`;
    vision: HUD present/unclipped, Chicago, `loc: 192 buildings, 400 cells
    (chicago, fixture)`, no rendering failure (default illustrative view).
  - **Bundle day content capture** (same, `SKY_LAYERS=osm`, chicago view
    X 40 / Z −9 / yaw 118 / pitch 12 / FOV 70 / eye 8): 1280×880
    **1,841,947 B**, sha256
    `bcb4abe9eba0272d3f500d1be543617aea90e953100497b3c6ed086c7293b041`;
    vision: textured facade relief/windows on the centre building, mid-rise
    window grid, towers, textured road/sidewalk/verge, no black voids or
    missing facade textures; status `(chicago, fixture)` 192 buildings.
  - **Bundle golden day content capture** (`SKY_SITE=golden SKY_LAYERS=osm`,
    golden view X −120 / Z 180 / yaw 190 / pitch −4 / FOV 70 / eye 24):
    1280×880 **1,504,364 B**, sha256
    `06e09253d4cc1711778c97295c363313e14a5561d578b058975a63af60664800`;
    vision: dry ochre/straw ground (not lush green), dry tufts, textured
    buildings/roofs/roads, Golden status 233 buildings — dry biome present.
  - **GOLDEN chip capture** (scratch script `msg set_jd 2461213.25`, `msg
    set_site golden`, `SKY_HUD_PANELS=sky SKY_QA_HUD=on`): 1280×880
    **1,098,630 B**, sha256
    `c8cf61ed0c87b7731df86fe2b8ffd1b5b22cf93952cc6847e6c000d7e7b1304f`
    (1/1 steps).
  - **About-on capture** (`SKY_HUD=1 SKY_HUD_ABOUT=1 SKY_ABOUT=1
    SKY_CAPTURE_JD=2461213.25`): 1280×880 **934,684 B**, sha256
    `fae8fae21bb4684f474085f2b8ee6bae6b187e249ec7f8329537a848fdb06296`;
    vision read: **`Version 1.4.0`** + all 9 attribution lines (incl. the two
    `Scanned materials` lines: Poly Haven CC0 asphalt_05…bitumen and
    ambientCG CC0 Plaster001/LeafSet004/LeafSet005) legible, unclipped, panel
    fits the frame.
- **Not included:** README; build-time scan sources (`terrain_materials/`,
  `facade_substrate/`); phase capture PNG/NOTES; no credentials, no Qwen
  assets, no GBA data, no live weather fetch in tests.

## Release artifact — 1.5.0 (Wave 15 Phase A, 2026-12-29)

- **DMG:** `dist/SkiesAbove-1.5.0.dmg` **145,769,956 B** sha256
  `bccd94bf230ae88d45428e470c831f4954be6a8b251e4904df8469446e3f188c`
  (≤ 175 MB; previous 1.4.0 155,394,997 B). `hdiutil verify` VALID; mounted
  `-nobrowse -readonly`: plist `CFBundleIdentifier com.alejandrodelvillar.skiesabove`
  + `CFBundleShortVersionString/CFBundleVersion 1.5.0`; adhoc codesign ok;
  icon `75a66100…`; binary 6,455,088 B `0bfc7556…`; detach clean.
- **BCn packaging (A.1 rule T1):** `package_dmg.sh` parses
  `data/assets/bcn_manifest.tsv` and removes the PNG twin of every `ship=bcn`
  row from the bundle: 95 `.bcn` shipped (4 kit atlas bcn / 0 kit PNG twins;
  3 sign bcn / 0 sign PNG; terrain road lanes 12 bcn / 0 PNG twins; 45 wall
  PNGs kept — CPU-transformed `*_wall*`/`*_storefront_lights` families never
  ship BCn). PNG twins remain in the repo for QA A/B (`SKY_BCN=off`).
- **Copied-out runs (bundle Resources cwd):** `qa_bundle_site` 41/41,
  `qa_bundle_weather` (SKY_WEATHER=fixture:sct_kmdw_281153Z, SKY_QA_HUD=off)
  9/9, `qa_about` 6/6 (bundle capture `03f959f1…`, 976,348 B — bundle About
  card, differs from repo `phase16/about_hud.png` e1a08f1a… as before),
  default auto day capture 1,019,118 B `45efe09c…` (1280×880).

## Wave 15b rebuild — 1.5.0 (2026-12-29, same version, in place)

- **DMG:** `dist/SkiesAbove-1.5.0.dmg` **145,773,235 B** sha256
  `98e34c2aa7846f8a8c55f6a3da755048dff9d6f61603bde9c2f32520f16e6305`
  (≤ 175 MB). `hdiutil verify` checksum VALID ("verified CRC32 $E6590858");
  mounted `-nobrowse -readonly`: plist `com.alejandrodelvillar.skiesabove` +
  1.5.0 in both version keys, adhoc codesign valid, icon `75a66100…`,
  binary 6,455,088 B `d4a5b451…`; 95 `.bcn` shipped (kit 4 bcn / 0 PNG
  twins; sign 3 bcn / 0 PNG); NOTICE present; detach clean.
- **Copied-out runs (bundle Resources cwd):** `qa_bundle_site` 41/41,
  `qa_bundle_weather` (fixture:sct_kmdw_281153Z) 9/9, `qa_about` 6/6
  (bundle capture 976,348 B `03f959f1…`), default auto day capture
  1,019,118 B `45efe09c…` (1280×880).
- **Source commit:** Wave 15b fix pass on top of `e468196` (ground_gpu/
  roads_net wiring, 55 capture rows changed + 11 sheets, docs). `verify_fresh.sh`
  all green (363 tests, selftest 98×2, QA scripts, matrix 6/6).

## Release artifact — 1.6.0 (Wave 16 Phase A closeout, 2026-12-30)

- **DMG:** `dist/SkiesAbove-1.6.0.dmg` **147,377,846 B** sha256
  `4ffe104d5473008806ef5e94a3a81bead36b35a734d8b75f4fb15c404ba5bf51`
  (≤ 175 MB; previous 1.5.0 145,773,235 B). `hdiutil verify`: `verified CRC32
  $3F4454D9` + `checksum … is VALID` ("dmg verify ok"). Mounted `-nobrowse
  -readonly`: plist `CFBundleIdentifier com.alejandrodelvillar.skiesabove`,
  `CFBundleShortVersionString`/`CFBundleVersion` = `1.6.0`, `CFBundleIconFile`
  `AppIcon`; adhoc codesign (`Signature=adhoc`, `codesign --verify --deep
  --strict` ok); icon `AppIcon.icns` 1,481,130 B; binary
  `Contents/MacOS/SkiesAbove-bin` 6,903,488 B sha256
  `79f607314b5eac228bbb2ca210698d8d847d5208a6973ff9eeb6d92e3ea639f0`;
  NOTICE.md bundled (15,645 B, incl. Wave 16 sign-atlas / OSM-tags / Overture
  bullets); detach clean.
- **BCn packaging:** 94 `.bcn` in the bundle (111 manifest `ship=bcn` rows
  minus the 17 build-time-only `terrain_materials/`; 1.5.0 shipped 95 — the
  A.1 facade v0.11 re-bake ships `sign_normal.png` as `ship=png`, the other
  two sign maps stay bc7). Families in the bundle: facade_kits 6 bcn (4 kit
  + `sign_albedo.bcn` 11.19 MB + `sign_emissive.bcn` 2.80 MB; `sign_normal.png`
  present as the ship=png row; 0 PNG twins for any bcn row), facade_tiles 17,
  flora_tiles 9, terrain_tiles 62. Manifest covers the new sign atlas:
  `facade_kits/sign_albedo.png` bc7 bcn, `sign_emissive.png` bc7 bcn,
  `sign_normal.png` bc7 png.
- **Copied-out runs** (bundle copied out of the mounted DMG to scratch,
  `Contents/Resources` cwd, `SKY_OFFLINE=1`): `qa_bundle_site` **41/41**,
  `qa_bundle_weather` **9/9** (fixture:sct_kmdw_281153Z; script gained the
  weather v0.2.0 36×`msg tick` bake block — KI-W16-22), `qa_about` **6/6**
  (bundle capture 994,103 B `f7e5079a…`), default auto day capture 1,054,800 B
  `607fd7f6…` (1280×880, first_frame_ms 1509.9 archive-cold).
- **Source commit:** Wave 16 Phase A-IId on top of `011aeeb` (KI-W16-19/20
  fixes, planar coverage cache, shader archive, bench harness, closeout docs).
  `verify_fresh.sh` fresh copy all green (383 tests, selftest 98×2, QA
  scripts, matrix 6/6, captures 171 rows).

## 1.6.0 rebuild — bugfix (2026-12-30, same version, in place)

- **Bug fixed:** KI-W16-27 — bundle-only regression where enabling OSM
  BUILDINGS at an unbundled site collapsed the scene to the illustrative
  placeholder (flat pale-green ground, dark horizon band; no terrain texture,
  no vegetation, no structures). The DMG drops the PNG twin of every
  `ship=bcn` manifest row; the OSM-only facade-style loader
  (`upload_facade_style`) still read 8 tiles as PNG (`render_v1_orm.png`
  `ship=bcn` was the fatal one) → style set aborted → GPU frame never
  rendered. Fix: `sky.gpu.load_rgba_tile` (PNG first, else decode the `.bcn`
  BC7 level 0 via `texbake.decode_bc7`) applied to the facade-style tiles and
  detail/road tiles; `sky.gpu` gains the `texbake` dep; repo layout
  (PNG twins present) byte-identical.
- **Build:** `scripts/package_dmg.sh 1.6.0` at the fix commit.
  `dist/SkiesAbove-1.6.0.dmg` **147,381,938 B** (≤ 175 MB) sha256
  `6139797ca9846fc9ba1fce7cebf132ef9a2ef3111281159912c07831b7b60e7d`;
  `hdiutil verify` VALID; mounted: plist 1.6.0, id
  com.alejandrodelvillar.skiesabove, `codesign --verify --deep --strict` ok,
  binary **6,919,984 B** sha256 `29308c5e8e6fdda5c8ede53a817aa8c1c4984a0999c4a933c5c0449f46dd80ac`,
  **94 `.bcn`**, 0 PNG twins of ship=bcn rows, NOTICE bundled.
- **Verification:** fresh `verify_fresh.sh` all green (**384 tests** = 383 + 1
  `tests/bundle_tiles_tests.blood`, captures check OK 171 rows, selftest
  98×2, QA scripts, matrix 6/6); mounted-DMG binary at Thicket Court
  (29.677 N, 95.903 W; 2026-06-21 11:36 LMT; yaw 179 pitch 3 eye 1.7):
  OSM off → textured ground 41,594 colours; `msg toggle osm` → textured
  ground **37,679 colours** + trees + OSM roads (old bundle: 2 colours =
  placeholder); copied-out runs from the mounted bundle (Resources cwd):
  `qa_bundle_site` **41/41**, `qa_bundle_weather` **9/9**, `qa_about` **6/6**.
- **Source commit:** KI-W16-27 fix on top of `dd3057a` (Wave 16 closeout).

## 1.6.0 rebuild 2 — bugfix KI-W16-28 (2026-12-30, same version, in place)

- **Bug fixed:** KI-W16-28 — bundle-only: OSM road carriageways missing at
  unbundled sites (pale grey zebra bars / kerb ribbons / pavement strips on
  grass, flickering in motion). Three PNG-only `Fs.exists` gates ignored the
  `.bcn` twins shipped for `ship=bcn` rows: `ensure_road_lanes` (gated on
  `road_lane_albedo.png` → the 6-lane road tile atlas never loaded in the DMG)
  and `ensure_terrain` `use_sub` / `use_assets` (gated on `ring0_albedo.png`
  → DMG re-baked procedural terrain tiles; golden lost its dry-biome set).
  Fix: `sky.gpu.tile_present` (PNG or `.bcn` twin) at the three gates;
  `tests/bundle_tiles_tests.blood` second test → **385 tests**.
- **Build:** `scripts/package_dmg.sh 1.6.0` at the fix commit.
  `dist/SkiesAbove-1.6.0.dmg` **147,381,205 B** (≤ 175 MB) sha256
  `d5fa5b7578cefbe20375f8891f54bdd7d0317826d04adaa374b1d35ade6c6621`;
  `hdiutil verify` VALID; plist 1.6.0, `codesign --verify --deep --strict` ok,
  binary **6,919,984 B** sha256 `77c333c0cbf6f6280c2a695d9d3d41ff4d281de2e27af95fc1e5455c337df8c6`,
  **94 `.bcn`**, 0 PNG twins of ship=bcn rows.
- **Verification:** fresh `verify_fresh.sh` all green (385 tests, captures
  check OK 171 rows, selftest 98×2, QA scripts, matrix 6/6); mounted-DMG
  binary at Thicket Court (29.677 N, 95.903 W; 2026-06-21 11:36 LMT; yaw 91
  pitch 1 eye 1.7, OSM on): frame vs repo layout **mean 0.003 DN, 0.00 % px
  > 8 DN** (old bundle 16.72 DN / 31.8 %), dark-asphalt fraction **0.541**
  (old bundle 0.017); full bundle-layout data tree reproduces the same
  (0.003 DN); copied-out runs from the mounted bundle: `qa_bundle_site`
  **41/41**, `qa_bundle_weather` **9/9**, `qa_about` **6/6**.
- **Source commit:** KI-W16-28 fix on top of `6442088`.

## 1.6.0 rebuild 3 — bugfix KI-W16-29 (2026-12-30, same version, in place)

- **Bug fixed:** KI-W16-29 — v2 depth-equal decal paint fragmented / flickering
  over the asphalt (broken zebra bars, triangular slivers and dark wedges;
  `SKY_DECAL_MODE=lift` was clean). Receiver (coarse road/junction mesh over
  the bilinear DEM heightfield) bulged 1–4 cm above the finer marking quads →
  hardware `less_equal` dropped decal fragments along the triangle seams and
  TAA jitter flipped them each frame. Fix: **gpu3d v0.36.0** (`94f0ef6`, tag
  `v0.36.0`) — depth-equal decal draws push the decal vertex 5 cm toward the
  camera along its view ray in the four lit vertex shaders (screen position
  unchanged; occluders > 5 cm still win; non-decal draws byte-identical);
  app `SKY_DECAL_EPS` default 0.02 → 0.09; plasma CATALOG `6623261`;
  `tests/wave36_tests.blood`; app pin tests → gpu3d 0.36.0; w13p3b / w13p4b
  frame-luma / road-median windows re-anchored (+1.0 / +1.7 DN complete road
  paint; night road slab median 35.8 with the dim zebra now present).
- **Capture regen (change-scoped, tags decals,markings,roads,kerbs):**
  133/171 rows affected → 105 commands re-rendered (28 skipped: 15 null-command
  sheet composites kept unchanged — same precedent as KI-W16-17 — and 13
  duplicate commands such as the shared `SKY_QA_MATRIX=1` row); repin
  (`--force --reason` for `phase10/qa_ground_night_plain.png`, same QA script
  side-effect, 0.38 % px changed) → `captures.py check` OK 171 rows, guard
  38/38 PASS.
- **Build:** `scripts/package_dmg.sh 1.6.0` at the fix commit.
  `dist/SkiesAbove-1.6.0.dmg` **147,357,485 B** (≤ 175 MB) sha256
  `6d3a31c86f9a5902bdec2085e1935050c99bf6e8bda9185b772692f92187909b`;
  `hdiutil verify` VALID; plist 1.6.0, `codesign --verify --deep --strict` ok,
  binary **6,919,984 B** sha256 `c720c4b4399a90decf50ee1a619ce85e8fec343a86287f1450c998c22e694cc8`.
- **Verification:** fresh `verify_fresh.sh` all green (385 tests, captures
  check OK 171 rows, selftest 98×2, QA scripts, matrix 6/6); mounted-DMG
  binary at Thicket Court (2026-06-21 11:36 LMT, OSM on) yaw 38 / 91 / 179 vs
  repo-built binary: mean 0.003 / 0.000 / 0.000 DN, 0.00 % px > 8 DN; paint
  continuous (vision before/after; no bleed over kerbs); same-camera temporal
  diff road region 1.33 % → 0.67 % px > 10 DN; copied-out runs from the
  mounted bundle: `qa_bundle_site` 41/41, `qa_bundle_weather` 9/9,
  `qa_about` 6/6.
- **Source commit:** KI-W16-29 fix on top of `43119c5`.

## 1.6.0 rebuild 4 — owner change KI-W16-30, zebra stripes removed (2026-12-30, same version, in place)

- **Change (owner request):** crosswalk (zebra) stripes removed — still
  distracting/flickering under TAA and low value. `build_road_net` no longer
  requests zebra approaches (`marking_opts_add_zebra` loop removed; `zebra_bars`
  / `zebra_approaches` = 0); dropped-kerb ramp zones, stop bars, centre dashes
  and edge lines unchanged. chicago_res marking tris 18,660 → 18,646;
  `ground_zebra_count` 0; QA `strip_decals` 9,323 / `junction_paints` 212;
  tests/pins updated (wave11p52, wave11p5, phase17 qa_loc, phase21
  qa_content_c); w13p3b frame-luma windows re-anchored (res_goldenhour 111.1,
  res_day 119.9); w13p4b night road slab median back to ≤ 20 (1.9).
- **Capture regen (tags decals,markings,roads,kerbs):** 133 affected, 104
  commands ok + `qa_content_day.png` re-rendered after pin update; 28 skipped
  (15 null-command sheet composites, 13 duplicate commands); repin 23 changed
  rows; check OK 171 rows; guard PASS.
- **Build:** `scripts/package_dmg.sh 1.6.0` at the fix commit.
  `dist/SkiesAbove-1.6.0.dmg` **147,381,456 B** (≤ 175 MB) sha256
  `fe7fa5d4644167aef84db47afbefd2ad4fb067c7ce67a807ab12b62d21bbd2d4`;
  `hdiutil verify` VALID; plist 1.6.0, `codesign --verify --deep --strict` ok,
  binary **6,919,984 B** sha256 `ca8d3e146ed70ce0671a93c6169f06bfbff56593ecd1ccb40b48b74a9606b033`.
- **Verification:** fresh `verify_fresh.sh` all green (385 tests, captures
  check OK 171 rows, selftest 98×2, QA scripts, matrix 6/6); mounted-DMG
  binary at Thicket Court (2026-06-21 11:36 LMT, OSM on) yaw 38 / 91 / 179 vs
  repo-built binary: mean 0.003 / 0.000 / 0.000 DN (0.00 % px > 8 DN); vision:
  no zebra bars or leftover fragments, stop line + kerbs/sidewalks intact;
  same-camera road-region temporal diff 0.67 % → 0.46 % px > 10 DN;
  copied-out `qa_bundle_site` 41/41, `qa_bundle_weather` 9/9, `qa_about` 6/6.
- **Source commit:** KI-W16-30 on top of `5211ffb`.

## 1.6.0 rebuild 5 — bugfix KI-W16-31, DAYLIGHT off now shows the night sky (2026-12-30, same version, in place)

- **Bug fixed (owner: "turning daylight off doesn't show the dark night skies"):**
  the v2 HDR dome's day-phase lane used the REAL Sun altitude
  (`sky_hdr.blood`: `day_phase_weight(sun_alt_deg)` → 1.0 at noon) instead of
  the render Sun altitude (−18° with DAYLIGHT off), so the dome stayed on the
  Preetham day palette while the ground/stars/line alphas were already night.
  Fix: `day_phase_weight(render_sun_alt_deg)`; `SkyGpu.dome_day_w` records the
  weight; QA probe `sky_day_phase_w`; new
  `tests/fixtures/phase22/qa_daylight_off.script` (4/4) wired into
  `verify_fresh.sh`; w15 A.6 source pin updated.
- **Evidence:** Thicket Court 2026-06-21 11:36 LMT yaw 38: DAYLIGHT on sky-top
  mean 155.6/188.7/211.7; off now 0.6/9.5/27.0 (dark navy, stars +
  constellation lines, night ground, no bright fog band; looking up 35°
  0.3/6.7/22.9); vision before/after clean. Captures unchanged (no capture
  toggles daylight at daytime).
- **Build:** `scripts/package_dmg.sh 1.6.0`. `dist/SkiesAbove-1.6.0.dmg`
  **147,382,594 B** (≤ 175 MB) sha256
  `0161bc5f3cd20e385e73113af4d8c105be890e100bb8a29b592cf8ebe04d4962`;
  `hdiutil verify` VALID; plist 1.6.0, `codesign --verify --deep --strict` ok,
  binary **6,919,984 B** sha256 `0f855f00a3be49343518b953c078bef10c2ecea6c964f14c2bfa88e7fa7b0d5a`.
- **Verification:** fresh `verify_fresh.sh` all green (385 tests, captures
  check OK 171 rows, selftest 98×2, QA scripts incl. the new daylight-off
  script, matrix 6/6); mounted-DMG binary at Thicket noon DAYLIGHT on/off vs
  repo-built binary: mean 0.003 / 0.000 DN (max 5 / 2), daylight-off sky-top
  mean 0.6/9.5/27.0; copied-out `qa_bundle_site` 41/41, `qa_bundle_weather`
  9/9, `qa_about` 6/6.
- **Source commit:** KI-W16-31 on top of `bd8ab42`.

## 1.6.0 rebuild 6 — HUD HQ AA option (SSAA 2×) KI-W16-32 (2026-12-30, same version, in place)

- **Feature (owner choice #2 for city flicker):** Sky panel **RENDER** row with
  `TAA` (default, 1×) and `SSAA 2×` chips — `sky.hud.Msg.SetAa` →
  `state.apply_aa_choice` (aa_mode 1↔3, aa_scale 1↔2, boot sharpen restored,
  SSAA G-buffer-only `decal_equal` override + OSM ground rebuild so the
  markings mesh lift matches the decal path, TAA history reset on the switch in
  sky_hdr). Row shown in interactive runs and with `SKY_HUD_AA=1` (hidden in
  captures → earlier HUD captures unchanged). QA `msg set_aa ssaa|taa`,
  `aa_scale` probe, `tests/fixtures/phase22/qa_hq_aa.script` (6/6) wired into
  `verify_fresh.sh`. SSAA costs ~2× frame time (bench wall 23–30 → 43–49 ms);
  per-session (defaults to TAA on launch unless `SKY_AA=ssaa`).
- **Evidence:** toggled SSAA byte-identical to a fresh `SKY_AA=ssaa` launch
  (mean 0.000, 0.00 % px > 10), road paint 13,188 bright px; back to TAA paint
  13,206 and TAA same-camera diff 1.19 %; SSAA same-camera 0.00 %; HUD RENDER
  row vision-checked (TAA then SSAA 2× selected). Captures unchanged.
- **Build:** `scripts/package_dmg.sh 1.6.0`. `dist/SkiesAbove-1.6.0.dmg`
  **147,383,408 B** (≤ 175 MB) sha256
  `54019fba79fbc7f136cbef66d03f54026c44522bf167d90a3c2e6c8217754435`;
  `hdiutil verify` VALID; plist 1.6.0, `codesign --verify --deep --strict` ok,
  binary **6,919,984 B** sha256 `5723028d8787208153109930f43acd07812c9804c6882a2b969fa19fc42ebaf4`.
- **Verification:** fresh `verify_fresh.sh` all green (385 tests, captures
  check OK 171 rows, selftest 98×2, QA scripts incl. HQ AA 6/6, matrix 6/6);
  mounted-DMG binary at chicago street TAA/SSAA/back-to-TAA vs repo build mean
  0.003 / 0.005 / 0.003 DN (≤ 0.03 % px > 10), toggled SSAA paint 13,188; HQ AA
  QA 6/6 from the mounted bundle; copied-out `qa_bundle_site` 41/41.
- **Source commit:** KI-W16-32 on top of `7cde440`.

## 1.6.0 rebuild 7 — SETTINGS card KI-W16-33 (2026-12-30, same version, in place)

- **Feature (owner):** top-right **SETTINGS** pill opening a modal Settings
  card (About-card style) with a **RENDERING** section: ANTI-ALIASING
  `TAA` / `SSAA 2×`, AMBIENT OCCLUSION, SHADOWS, POST LOOK GRADE, PLANAR GLASS
  REFLECTIONS, SIGN SPILL (NIGHT) each `ON` / `OFF`; changes apply immediately
  (per session). Sky-panel RENDER row removed (superseded); `SKY_HUD_AA` →
  `SKY_HUD_SETTINGS`; pill hidden in captures (HUD captures unchanged).
  QA verbs `settings_toggle` / `settings_close` / `opt <name> <on|off>`,
  probes `settings_open` / `settings_state`, `tests/fixtures/phase22/
  qa_settings.script` (11/11) in `verify_fresh.sh`.
- **Evidence:** every chip changes the frame at runtime (chicago_res day vs
  base px > 6: AO off 5.14 %, shadows off 6.80 %, grade off 27.88 %, planar off
  3.66 %; night sign spill off 1.95 %), toggling back restores the frame (diff
  = TAA jitter noise); card vision-checked (six rows, two chips each, aligned,
  no clipping, selection follows state); SETTINGS pill vision-checked.
- **Build:** `scripts/package_dmg.sh 1.6.0`. `dist/SkiesAbove-1.6.0.dmg`
  **147,393,043 B** (≤ 175 MB) sha256
  `d8699e03676b4522ad7800c84c34ba95a7ccb681c70c061e897243ee7a32d68a`;
  `hdiutil verify` VALID; plist 1.6.0, `codesign --verify --deep --strict` ok,
  binary **6,919,984 B** sha256 `bb0f43281bfaf40eee3040995daa69adcf6c9ec223ffdd105d8cc17d6c1c8526`.
- **Verification:** fresh `verify_fresh.sh` all green (385 tests, captures
  check OK 171 rows, selftest 98×2, QA scripts incl. Settings 11/11 + HQ AA
  6/6, matrix 6/6); mounted-DMG `qa_settings` 11/11, `qa_hq_aa` 6/6,
  copied-out `qa_bundle_site` 41/41.
- **Source commit:** KI-W16-33 on top of `21d549f`.

## 1.6.0 rebuild 8 — Blood 0.0.28 toolchain upgrade KI-W16-34 (2026-12-30, same version, in place)

- **Toolchain:** Blood 0.0.19 → **0.0.28** (`#43475fb3`, store vintage
  `#b6a0044a`); `~/.blood/toolchains/v0.0.28` + `blood toolchain default
  0.0.28` (v0.0.19 kept for rollback). `blood pkg update` (app + plasma):
  ui/abi/ui.* → `c3b7430d145e` (v0.0.28), new packages color/gpu/motion.
  `blood rewrite --to 0.0.28 --from 0.0.19`: 0 files changed, 6 notes.
- **Source changes:** root `package.blood` (program root + ffi symbols);
  `allow_ffi: true` on every dep chain (sky.app + plasma `_smoke`); 22
  package→dep manifest additions; plasma example mains use `needs` instead of
  roots-only `provide { std.sys.Host }`; 15 JSON-cursor explicit local copies;
  sky.hud plan_gauge view fix; astro test LenderKilled restructure; 3
  `.Wheel { .. }` patterns. Captures: 102 re-rendered + re-pinned (ui 0.0.28
  text rasterization + punctuation word split), matrix baselines regenerated
  (6/6 PASS byte-identical, report.json unchanged `fa9081d8…`); `captures.py
  check` OK 171 rows. `verify_fresh.sh` sets `BLOOD_TEST_TIMEOUT_MS=60000`
  (heaviest GPU tests cross 30 s under parallel contention).
- **Build:** `scripts/package_dmg.sh 1.6.0`. `dist/SkiesAbove-1.6.0.dmg`
  **147,359,387 B** (≤ 175 MB) sha256
  `e8532ea37fdaab04c6e0e1f6f3ede56d0c52fcad9f719af1f796dc35582c995b`;
  `hdiutil verify` VALID; plist 1.6.0, `codesign --verify --deep --strict` ok,
  binary **6,822,272 B** sha256 `c73e90ffe2ba69736d9d782b82deb1b7524666fd63d005414027653b404e4d75`.
- **Verification:** fresh `verify_fresh.sh` exit 0 (385 tests, captures check
  OK 171 rows, selftest 98×2, matrix 6/6, all QA scripts incl. Settings 11/11
  + HQ AA 6/6); mounted-DMG `qa_settings` 11/11, `qa_hq_aa` 6/6, copied-out
  `qa_bundle_site` 41/41, codesign ok, plist 1.6.0. Plasma: `blood check .` ok
  (plasma meta), per-lib test sweeps green (gpu3d 233, facade 137, flora 84,
  terrain 95, png 69, maptile 21, store 15, astro 16, cache 15, golden 18,
  imaging 12, typology 9, starcat 9, streetscape 16; texbake 18/19 one
  pre-existing stale terrain-tile count test).
- **Source commit:** KI-W16-34 on top of `e058f5d`.

## Wave 17 P1 — city tiles (1.7.0 candidate, not yet packaged)

Adds OpenFreeMap city tiles for any location. Submodule pins: `vectile` v0.1.2 (new),
`maptile` v0.3.1, `tiles` v0.2.0, `net` v0.3.0, `terrain` v0.9.2. New capture rows phase23
(5: Chicago Loop day/dusk/night, Barcelona day, `qa_city_tiles.png`); manifest 176 rows.
Release artifact 1.7.0 DMG build is the remaining closeout step.

## Release artifact — 1.7.0 (Wave 17 P1, 2026-12-31)

- **DMG:** `dist/SkiesAbove-1.7.0.dmg` **147,394,019 B** (≤ 175 MB) sha256
  `e33b601b097a72a2cf5140299ae2b441814d99c66fba2abf225f638bbb598bb7` (`scripts/package_dmg.sh 1.7.0`).
- **Mounted check:** `CFBundleShortVersionString` = `1.7.0`; `codesign --verify --deep --strict` ok.
- **Content:** OpenFreeMap city tiles (vectile v0.1.2, maptile v0.3.1, tiles v0.2.0, net v0.3.0,
  terrain v0.9.2); app 1.7.0 (about card, selftest, package_dmg default, qa_about expect).
- **Verify:** tests **388/388**; `verify_fresh.sh` pass (`VERIFY_RC=0`: selftest 98/98 ×2, gate
  tools 38/38 + 11/11, all QA phases green, golden matrix pass); captures check OK (176 rows).
- **Perf (Loop tile city, `SKY_TILE_AT=41.877292,-87.624198`, 1× 1280×880 headless bench):**
  first frame 1.66–1.88 s (ground build 1.42–1.68 s); steady p95 wall 33.0 / 34.0 / 38.9 ms
  (day/dusk/night), GPU p95 7.0 / 9.5 / 11.4 ms. Bundled Chicago reference: first 0.88–0.99 s,
  p95 wall 17.3–32.6 ms, GPU p95 5.5–9.0 ms. Wall p95 is over the 16.7 ms 1× gate (open perf
  issue; road runs 6130 → 2060 after clipping roads to the coverage square; remaining cost is
  more detailed near-band buildings + road mesh). 2× not re-measured after the road clip.

## Release artifact — 1.8.0 (Wave 17 P2, 2026-12-31)

- **DMG:** `dist/SkiesAbove-1.8.0.dmg` **147,422,929 B** (≤ 175 MB) sha256
  `08344077c972cf271b3a803467bd90387ad597ea3f70e35a315c2191191fc609`; mounted: plist `1.8.0`,
  `codesign --verify --deep --strict` ok.
- **Content:** roof forms + tag vocabulary + height inference libraries: `facade` **v0.12.0**
  (7 new OBB roof meshers: gambrel, saltbox, skillion, half-hip, pyramid, cone, spire; ids 6..12),
  `typology` **v0.3.0** (`RoofForm` 13 forms, names/ids/pitch, `parse_roof_shape`), `osmgeo`
  **v0.2.1** (`bldgtags`: unit-aware `metres`, levels, roof shapes/direction, colour/material +
  HSL sanitiser, `bldg_tags`), `typology` v0.2.0 heights (`guess_height`, cells, shed/party-wall/
  under-stack, EUBUCCO policy); `sky.data.tag_policy.tag_roof_code` delegates to
  `osmgeo.roof_shape_of` (codes 6..12).
- **Verify:** tests **389/389**; `verify_fresh.sh` pass (selftest 38/38 + 11/11 + 98/98 ×2, all QA
  phases, golden matrix); captures check OK (176 rows); About re-captured for 1.8.0
  (`about_hud.png` 944,449 B sha `0f902f81…`). No site capture changed: the baked fixtures carry
  only `flat`/`gabled` roof shapes, so new forms affect only buildings tagged with the new
  `roof:shape` values.

## Release artifact — 1.9.0 (Wave 17 P3, 2026-12-31)

- **DMG:** `dist/SkiesAbove-1.9.0.dmg` **148,015,750 B** (≤ 175 MB gate; 141 MiB on disk) sha256
  `98abccd60ec5d759241718e799c4456aee36f0b0f85d5b351c803f823ef73bca`
  (`scripts/package_dmg.sh 1.9.0`; **rebuilt 2026-12-31 on the corrected lake polygon** —
  KI-W17-9); mounted: `CFBundleShortVersionString` = `CFBundleVersion` = `1.9.0`,
  `codesign --verify --deep --strict` ok (`valid on disk` + `satisfies its Designated
  Requirement`), `hdiutil verify` ok, and the mounted
  `Contents/Resources/data/sites/chicago_lake/water.json` is the fixed file — 14,660 B
  `f2bdc14f7d810c73b2d22cabaf7b7d77009a538953aef9aed80e8d28271f0a20`, byte-identical to the repo
  bundle. The first 1.9.0 DMG (bowtie polygon) was 148,015,297 B `3f7af739…`; 1.8.0 was
  147,422,929 B `08344077…`.
- **Content:** app **1.9.0** (`sky.hud.APP_VERSION`, selftest, `package_dmg.sh` default,
  `qa_about` expect, the `wave10p7`/`wave12p6`/`wave15` pins); **lakefront site bundled**:
  `package_dmg.sh` now bundles a fifth site `chicago_lake` (site/buildings/roads/veg_density/
  SOURCES + **`water.json`** + its 16 z14 DEM tiles) — a simple addition to the existing site
  loop, +0.6 MB, no site-count assertions in the script or tests. Bundle QA re-run from the
  copied-out bundle: `qa_bundle_site.script` **41/41** (auto → bundled chicago unchanged);
  `qa_lake.script` **18/19** in bundle mode, the single fail being the loc-summary word
  (`(chicago_lake, bundled)` expected, `fixture` got) → **KI-W17-7** (pre-existing for all five
  bundled sites); water counters identical to repo mode (10 bodies / **3,354** tris / datum
  175.207 — re-run against the rebuilt `build/package/SkiesAbove.app`: `qa_lake.script` **19/19**,
  the loc line reading `(chicago_lake, fixture)` in this bundle, counters 650 + 1,352 + 1,352).
- **Verify:** tests **398/398** (`--release`, no verdict cache); `verify_fresh.sh` exit 0 (fresh
  copy: check ok, tests 398/398, captures check OK **180 rows**, selftest 98/98 ×2, gate tool
  selftests 38/38 + 11/11, all **28 QA script runs** green (50/16/18/18/60/54/34/48/20/30/48/32/
  6/61/39/24 + phase18 27/29/21/21 + 84 + phase21 23/22/15 + phase22 4/6/11 + phase24 19/19,
  golden matrix 6/6);
  `captures.py check` OK 180 rows / `guard --change-tags about` PASS 1 affected, 179/179 unchanged;
  `guard --change-tags water` PASS 4 affected, 176/176 unchanged.
- **About re-capture (about tag; the only capture that moved for the version bump — the four
  phase24 water rows moved separately after the KI-W17-9 bake fix, see below):** `qa_about.script`
  **6/6**
  (`about_version Version 1.9.0`); `tests/fixtures/phase16/about_hud.png` 944,449 B `0f902f81…`
  → **944,305 B** `a02bc4067e5ada5e72bd36b30008d53f61fbaccff2e3f552ef8be56b610418f1`. Frame diff
  vs 1.8.0: **43 px** in x 577–582 / y 341–349 (the `8` → `9` glyph), everything else
  byte-identical; vision read confirms `Skies Above` / `Version 1.9.0`.
- **Water facts (Wave 17 P3, `chicago_lake`; re-baked 2026-12-31, KI-W17-9):** 10 water bodies at
  lake level **175.8 m** (DEM datum 175.207 m → local **+0.593 m**); **surface 650 + bank 1,352 +
  foam 1,352 = 3,354** water tris, `ground_tris` **230,564** (was 653/1,354/1,354 = 3,361 and
  230,571 on the bowtie polygon); draw gate `SKY_WATER=on|off` (default on). Lake Michigan is the
  real **218-point / 2,294,051 m²** ring (was a 219-point, 1,135,936 m² bowtie with 155 of 157
  building centroids "inside" the water); Chicago River 156 pts / 6 holes, Monroe Harbor 136 pts /
  1 hole, DuSable Harbor 73,219 m². Phase24 captures (all 1280×880, framing `VIEW_X=0 VIEW_Z=0
  YAW=340 PITCH=-8 EYE_Y=30`): `lake_day.png` **805,237 B** `00b2dbd1…`, `lake_dusk.png`
  **772,996 B** `d50369c3…`, `lake_night.png` **595,681 B** `855ad021…`, `lake_day_wateroff.png`
  **1,125,631 B** `277a577b…` (was 867,332 `b23c424e…` / 812,766 `07f09b33…` / 646,226
  `1f516e46…` / 1,149,639 `9f5af97b…` at the old `-520,600` view); `qa_lake.script` **19/19** with
  the new expects. Probes: water box mean RGB day ON (63.9, 125.1, 152.5) vs OFF (131.0, 146.7,
  109.4), 591,618 px = 52.5 % of frame changed; night ON (0.0, 12.2, 25.4) vs OFF (10.1, 21.1,
  16.8), 50.5 %; foam band ≥210 near-white **1,286 px ON / 0 OFF** (day), 0 ON at night. Bench
  `SKY_HDR_BENCH=1`, 30 steady frames × 3 runs per arm (measured on the pre-fix bake, not re-run:
  7 tris fewer), host **loaded** (load1 2.82–3.07 → **NOT QUALIFIED** as a budget table): p95
  min/median ON vs OFF day **10.1/10.6 vs 9.9/10.0**, dusk 10.0/10.3 vs 10.1/10.8, night 10.2/10.6
  vs 10.8/13.2; day Δmin **+0.2 ms** meets the ≤ 0.5 ms water-cost target (dusk/night deltas
  negative = below the loaded-host noise floor). Perf issue **KI-W17-1 stays open** (Loop tile city
  1× wall p95 33–39 ms).
- **Open KIs:** W17-1 (Loop tile perf, recorded not solved), W17-2 (roof/wall follow-ups),
  W17-3 (HUD selector cannot offer `chicago_lake`), W17-4 (`water.surface_mesh` ignores holes —
  river islands draw as water), W17-5 (resolved, recorded: custom ground materials need the `gk`
  tint), W17-6 (DEM occludes the flat water plane where terrain ≥ 175.8 m — **re-measured on the
  real polygon: 0.8 % of the water area hidden (207 of 25,295 10 m samples), Lake Michigan alone
  0.5 %; the old ~57 % was measured on the bowtie**, residual is the un-carved inland fringe),
  **W17-7** (new: `status_osm` loc line says `fixture` for data loaded from the DMG bundle),
  **W17-8** (new: `SKY_QA=selftest` traps in a packaged bundle — `st_picker` indexes an empty tile
  list, repo-mode-only harness), **W17-9** (resolved 2026-12-31: the baked Lake Michigan polygon
  was a bowtie over the Loop — `out body geom(bbox)` clipped the relation geometry →
  `relation_rings` stitched one unclosed 471-point polyline → `_clip_rect` closed it; fixed with a
  full-geometry water-relation fetch + unclosed/self-crossing ring guard in `build_water`),
  **W17-10** (new, open: 19 of the 64 veg cells within ±900 m whose centre is in a water polygon
  carry `trees_per_ha > 0` — 820 implied trees — so trees stand in the harbour basin in a
  shore-side framing; 0 of 10,424 OSM tree points are in water).
- **Library-first audit:** the reusable water logic already lives library-side — `plasma/water`
  **v0.2.0** (`mesh.blood`: `surface_mesh`, `bank_strip_mesh`, `foam_band_mesh`, bank ring /
  foam factor), `plasma/dem` **v0.2.0** (`clean.blood` spike rejection), `plasma/terrain`
  **v0.10.0** (`building_base.blood` seat profile). `sky.data` (loader), `sky.gpu/water_gpu.blood`
  (bodies → `MeshBuf`, `build_water_ground`) and `sky.app` (wiring) only compose. Still
  **app-only and should move library-side as a named follow-up:** `WATER_LEVEL_EPS_M`
  (per-body z-fight lift, `packages/sky.gpu/src/water_gpu.blood:85`), `WATER_UV_TILE_M`
  (12 m ripple tile scale, `water_gpu.blood:90`) and `WATER_BANK_RIM_M` (0.35 m,
  `water_gpu.blood:81`) are app constants describing `water` lib geometry — `water` v0.3.0 should
  own them plus the hole-aware meshing (**KI-W17-4**).

## Release artifact — 1.10.0 (Wave 17 P4, 2026-12-31)

- **DMG:** `dist/SkiesAbove-1.10.0.dmg` **148,044,306 B** (≤ 175 MB gate; `du` 141 MiB) sha256
  `872d4b04073965873a08a50097cb9ad20b2c74fd040184d9a7e36ed1dd05c04a`
  (`scripts/package_dmg.sh 1.10.0`, rebuilt after the KI-W17-15 fix — it now bundles
  `data/landmarks`; the first closeout artifact was 148,115,015 B `abe5e3b5…`); mounted:
  `CFBundleShortVersionString` = `CFBundleVersion` =
  `1.10.0`, `codesign --verify --deep --strict` ok (`valid on disk` + `satisfies its Designated
  Requirement`), `hdiutil verify` VALID, the 5 sites present (`chicago`, `chicago_ind`,
  `chicago_lake`, `chicago_res`, `golden`), the mounted
  `Contents/Resources/data/sites/chicago_lake/water.json` is still the fixed file — 14,660 B
  `f2bdc14f7d810c73b2d22cabaf7b7d77009a538953aef9aed80e8d28271f0a20`, and
  `Contents/Resources/data/landmarks/` holds the five site dirs with `heroes.json`. 1.9.0 was
  148,015,750 B `98abccd6…`.
- **Bundle gap — KI-W17-15 (found in T4.7, RESOLVED in the post-closeout fix):** the first
  1.10.0 build never copied `data/landmarks/`, so the shipped bundle read `heroes_n=0` and the
  pre-mask `loc: 192 buildings` line (no ` · heroes: 33`). Fixed in `package_dmg.sh`; bundle-mode
  probe on the rebuilt artifact (`SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm SKY_QA_HUD=off`,
  cwd `Contents/Resources`): `tests/fixtures/phase25/qa_heroes.script` **11/11**, `heroes_n=33`
  day and night.
- **Content:** app **1.10.0** (`sky.hud.APP_VERSION` + doc, `selftest`, `package_dmg.sh` default
  `VERSION` + header comment, `qa_about.script` expect, the `wave10p7`/`wave12p6`/`wave15` pins).
  Libraries: **`facade` v0.13.0** (`3d40e93`; `ROOF_DOME`/`ROOF_ONION`, `src/hero.blood`
  `HeroExtras`/`hero_extras_for`/`add_hero_extras`, `BespokePart`/`add_bespoke_parts`, **149
  tests**, plasma KI-68/69) and **`landmark` v0.2.0** (`78a0bcd`; `HeroRecord`/`parse_heroes_json`,
  Jev-ready scoring, select/dedupe, polygon `FootprintMask` (even-odd ring + `MASK_MARGIN_M` 2 m
  band), `sort_triangle_budget`, `scripts/discover.py` with the city-3d MIT attribution, **17
  tests**).
- **Hero facts (Wave 17 P4):** registry `data/landmarks/<site>/heroes.json` — chicago **33**,
  chicago_lake **6**, golden **3**, chicago_res **0**, chicago_ind **0**. `SKY_HEROES` **default ON**
  since T4.6 (unset/`on`/`1`/`true` = on; `off`/`0`/`false` = off) and read **before**
  `apply_loc_site`; `sky.data.load_landmarks` reads the registry, `sky.gpu` marks by OSM ref
  (`hero_marks_from`, fallback `hero_marks_by_footprint`), drops replaced generic buildings
  (`filter_hero_masked_bldgs` over `landmark.mask_new`), builds heroes at `facade.LOD_NEAR` and
  appends ` · heroes: N` to `status_osm`. Mask counts (v0.2.0 polygon mask): **chicago 192 bundle →
  188 built (4 masked roof/part buildings: Citadel Center roof, The National Building roof, a
  Metcalfe sliver, a John Marshall sliver) / 178 rendered**, **golden 233 → 233 (0 drops)**,
  **chicago_lake 157 → 155 / 144**. The earlier v0.1.0 bounding-box mask gave chicago 182 and
  dropped the 102 m TransUnion Building (`way/73723924`) in the notch of the Board of Trade
  footprint — fixed by v0.2.0 (**KI-W17-13 resolved**).
- **phase25 captures** (LaSalle canyon: view `-205,-70`, yaw 167, pitch 16, fov 62, eye 2.0, BoT
  141 m ahead centred, 1280×880, `SKY_HEROES` default): `heroes_day.png` **1,400,954 B**
  `7c07fc18e25dfc99ee23f4b6952457825cf34f8e2cf7edc3faaa8755ae36531a`, `heroes_night.png`
  **1,137,832 B** `00db8299de2631c80c627dab6042b55310e5d74c0c4c1d7880f8e0e14e979e6b`,
  `heroes_off.png` (`SKY_HEROES=off` A/B, byte-identical across the mask fix) **1,398,866 B**
  `2ae1a1dc638b16f71e6d4061a371db12fce1fc9b21429481aa1151889bdbefb4`; vision **3/5** on all three
  (canyon coherent, hero walls carry visibly finer `LOD_NEAR` panes; the Board of Trade does not
  read as the named landmark — no roof form/extras, KI-W17-12). `qa_heroes.script` **11/11**,
  `qa_lake.script` **21/21** (19 + 2 `heroes_n 6` expects).
- **About re-capture (about tag; the only capture that moved for this bump):** `qa_about.script`
  **6/6** (`about_version Version 1.10.0`); `tests/fixtures/phase16/about_hud.png` 944,305 B
  `a02bc406…` → **944,213 B**
  `24dfff3e31ab0d9c2e86f81320d021b53d422e47ed3d19249f2704fccaa40226`; vision read confirms
  `Skies Above` / `Version 1.10.0` with all 9 attribution lines inside the card, unclipped.
- **Verify:** tests **408/408** (`--release`); `verify_fresh.sh` exit 0 (check ok, tests 408/408,
  captures check OK **183 rows**, selftest 98/98 ×2, gate tool selftests 38/38 + 11/11, all QA
  script runs incl. phase24 21/21 and phase25 11/11, golden matrix 6/6); `captures.py check` OK 183
  rows / **57 vocab** (`landmarks` the 57th word, 40 rows tagged, 33 recaptured hero-site rows
  changed); `guard --change-tags about` PASS 1 affected, 182/182 unchanged.
- **Open KIs:** W17-1 (Loop tile 1× wall p95 33–39 ms), W17-2 (roof/wall follow-ups), W17-3 (HUD
  selector cannot offer `chicago_lake`), W17-4 (`water.surface_mesh` ignores holes), W17-6
  (0.8 % DEM occlusion of the water plane), W17-7 (`status_osm` says `fixture` for DMG-bundle
  data), W17-8 (`SKY_QA=selftest` traps in a bundle), W17-10 (trees in water cells), **W17-11**
  (15-word sign atlas cannot render hero names), **W17-12** (real heroes carry `extras: []` — no
  `roof:shape` tags in the extracts, the extras path is proven only by tests), **W17-14**
  (`rebuild_ground_for_site` does not apply heroes: a runtime site switch renders the pre-hero
  scene), **W17-15** (new: the DMG does not bundle `data/landmarks/`). Resolved: W17-5, W17-9,
  **W17-13** (bbox → polygon mask).
- **Library-first audit:** every reusable hero rule is library-side — the registry (rule, scoring,
  dedupe, polygon mask, triangle budget, `discover.py`) is `plasma/landmark` v0.2.0 and the hero
  geometry (`ROOF_DOME`/`ROOF_ONION`, `HeroExtras`, `BespokePart`) is `plasma/facade` v0.13.0. The
  app only loads the data (`sky.data.load_landmarks`), marks and masks against its own building
  records (`sky.gpu/heroes.blood`: `hero_marks_from`, `hero_marks_by_footprint`,
  `filter_hero_masked_bldgs`, `loc_heroes_shift`), forces `LOD_NEAR` and calls
  `facade.add_hero_extras` (`sky.gpu/loc_city.blood`), and wires state/gate (`sky.app`). Still
  **app-side and named as a follow-up for `landmark` v0.3.0:** the hero↔building matching and the
  view shift (`packages/sky.gpu/src/heroes.blood:78,137,300`) — it is registry logic over
  `HeroRecord` + a building list and has no GPU dependency.

## Release artifact — 1.11.0 (Wave 17 P5, 2026-12-31)

- **DMG:** `dist/SkiesAbove-1.11.0.dmg` **148,065,744 B** (≤ 175 MB gate; `du` 141 MiB) sha256
  `02e39225c0cd4ff164a695bbbcd664692b5dc8971ab7afd5c05c9801202304f7`
  (`scripts/package_dmg.sh 1.11.0`, default `VERSION` bumped); mounted:
  `CFBundleShortVersionString` = `CFBundleVersion` = `1.11.0`, `codesign --verify --deep --strict`
  ok (`valid on disk` + `satisfies its Designated Requirement`), `hdiutil verify` VALID, the 5 sites
  present (`chicago`, `chicago_ind`, `chicago_lake`, `chicago_res`, `golden`), the mounted
  `Contents/Resources/data/sites/chicago_lake/water.json` is still the fixed file — 14,660 B
  `f2bdc14f7d810c73b2d22cabaf7b7d77009a538953aef9aed80e8d28271f0a20`,
  `Contents/Resources/data/landmarks/` holds the five site dirs with `heroes.json`, and
  `Contents/Resources/data/weather/` now ships **six** fixture pairs: the five recorded ones plus
  `snow_kord_271351Z.{metar.txt,openmeteo.json}`. 1.10.0 was 148,044,306 B `872d4b04…`.
- **Snow fixture in the bundle (no repeat of KI-W17-15):** `scripts/package_dmg.sh` copied five
  named weather fixtures; `snow_kord_271351Z` is now the sixth (`package_dmg.sh:97-104`, commented as
  a **synthetic QA fixture** — the packaged app can show the snow field with
  `SKY_WEATHER=fixture:snow_kord_271351Z`). Bundle-mode probes on a copy of the mounted `.app`
  (cwd `Contents/Resources`, `SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm SKY_QA_HUD=off`,
  scratch store): **gates on** (`SKY_CARS=on SKY_CARS_N=40 SKY_SNOW=on SKY_SNOW_N=4000
  SKY_WEATHER=fixture:snow_kord_271351Z`) **6/6** — `ground_ready on`, `traffic_edges 308`,
  `traffic_cars 40`, `traffic_boats 0`, `snow_flakes 4000`, `traffic_tris 480`; **gates off**
  (no gate env) **6/6** — `traffic_edges 0`, `traffic_cars 0`, `traffic_boats 0`, `snow_flakes 0`,
  `traffic_tris 0`.
- **Content:** app **1.11.0** (`sky.hud.APP_VERSION` + doc, `selftest`, `package_dmg.sh` default
  `VERSION` + header comment, `qa_about.script` expect, the `wave10p7`/`wave12p6`/`wave15` pins).
  Libraries: **`traffic` v0.1.0** (new repo `plasma-traffic`, `60c29c6`; `graph_from_ways`,
  `schedule_new` seeded 180 s loop on 0.25 s steps, `boats_from_water`, **21 tests**), **`weather`
  v0.3.0** (`61f6969`; `src/snow.blood` — `SnowParams`/`SnowField`/`snow_init`/`snow_advance`/
  `snow_intensity_for`/`snow_positions`/`snow_pack_points`, **40 tests**, plasma KI-13/14) and
  **`gpu3d` v0.37.0** (`5c471a8`; `streak_ribbon` + `instance_batch_add_box`/`add_car`, **248
  tests**, KI-121..123). Pinned in the app at `47768f6`.
- **P5 facts:** cars on the site road graph (`traffic` v0.1.0) — `chicago` builds **308** road-graph
  edges → 40 cars × 12 tris = `traffic_tris 480` day, 2,160 night (480 + 2 × 40 × 12 lamp bars +
  40 × 18 trail ribbons); boats (`traffic.boats_from_water` over `water.json` bodies, inset ladder
  12 → 6 → 3 m, 24 tris each) — `chicago_lake` yields **1** (DuSable Harbor, **KI-W17-16**), 504
  day / 2,184 night; snow (`weather` v0.3.0 snow field) drawn as a non-additive attenuated point
  cloud, flake count `round(SKY_SNOW_N × snow_intensity_for(condition))` — **the synthetic fixture
  is the only snowing fixture** (`tests/fixtures/weather/snow_kord_271351Z.metar.txt`,
  `… 1/2SM SN OVC020 …`, hand-written, labelled synthetic in `tests/fixtures/weather/NOTES.md`;
  `SKY_WEATHER=fixture:snow_kord_271351Z` is the only path that reaches it — **KI-W17-22**), and the
  A/B is **4000 vs 0** flakes (fixture + `SKY_SNOW=on` → `snow_flakes 4000`; gates off or a
  non-snowing day → `0`). Gates `SKY_CARS` / `SKY_BOATS` / `SKY_SNOW` are **OFF by default**;
  counts `SKY_CARS_N` 40 / `SKY_BOATS_N` 4 / `SKY_SNOW_N` 4000, `SKY_TRAFFIC_T` 10.0,
  `SKY_SNOW_T` 6.0; QA counters `traffic_edges`, `traffic_cars`, `traffic_boats`, `snow_flakes`,
  `traffic_tris`. Night (rendered Sun altitude < −4°) adds the lamp bars + trail ribbons.
- **phase26 captures** (tags `traffic` / `boats` / `snow`, manifest **187 rows / 60 vocab**):
  `traffic_day.png` 2,004,005 B `d2a65cc9…`, `traffic_night.png` 1,493,745 B `9c5c5376…`,
  `boats_lake_day.png` 1,371,461 B `396bb3b4…`, `snow_chicago_day.png` 1,420,751 B `262cc978…`;
  vision **4 / 4 / 3 / 2** (cars read as boxes on the asphalt; night lamps + trails attached; the
  boat sits on the water at the lake level but hugs the bank — KI-W17-16 — among trees standing in
  the basin, KI-W17-10; snow reads only as an overcast sky + ~1 px specks at 4,000 flakes —
  KI-W17-20). `qa_traffic.script` **12/12**, `qa_boats.script` **10/10**.
- **Bench (p95 gate, `SKY_HDR_BENCH=1`, 1280×880, 3 runs/arm ABBA, `chicago`):** tris ON/OFF
  **500,984 / 499,544** day (+1,440 = 120 cars × 12) and **506,056 / 499,576** night (+6,480);
  day p95 max OFF 22.0 / ON 37.2, p95 **min 17.4 → 22.3 (+4.9 ms)**, **median 19.6 → 25.5
  (+5.9 ms)**; night p95 **min 18.5 → 21.7 (+3.2 ms)**, median 19.7 → 23.7 (+4.0 ms);
  GPU p50 **3.6 → 5.1 (+1.5 ms)** day, **4.0 → 5.5 (+1.5 ms)** night. Attribution: cars-only
  (120 cars, 1,440 tris) inside noise; the cost is the **snow point cloud + the snow-condition
  sky** (snow-only median wall 19.0 / p95 28.1 / GPU 5.1; weather-fixture-only gate-off 19.1–19.9).
  Host load1 **2.60–3.45** → the table is annotated **NOT QUALIFIED** (not a budget table), but the
  load-independent GPU median is over the 0.5 ms target too. **Gate: FAIL → KI-W17-21** (open).
- **About re-capture (about tag; the only capture that moved for this bump):** `qa_about.script`
  **6/6** (`about_version Version 1.11.0`); `tests/fixtures/phase16/about_hud.png` 944,213 B
  `24dfff3e…` → **944,379 B**
  `51733fb97b874f0e6c06ac276d871b0c4321e579e7849d96d3690b2bcdd73214`; vision read confirms
  `Skies Above` / `Version 1.11.0` with all 9 attribution lines inside the card, unclipped.
- **Verify:** tests **419/419** (`--release`); `verify_fresh.sh` exit 0 (check ok, tests 419/419,
  captures check OK **187 rows**, selftest 98/98 ×2, gate tool selftests 38/38 + 11/11, all QA
  script runs incl. phase24 21/21, phase25 11/11, phase26 12/12 + 10/10, golden matrix 6/6);
  `captures.py check` OK 187 rows / **60 vocab**; `guard --change-tags about` PASS 1 affected,
  186/186 unchanged.
- **Open KIs:** W17-1, W17-2, W17-3, W17-4, W17-6, W17-7, W17-8, W17-10, W17-11, W17-12, W17-14,
  **W17-16** (`water` v0.2.0 `loop_route` refuses every real shoreline ring at the 12 m boat inset →
  the fallback ladder yields 1 boat on `chicago_lake`), **W17-17** (no animation loop — traffic and
  snow are static frames), **W17-18** (snow needs a snowing weather condition; its "no committed
  snow fixture" clause is stale, see W17-22), **W17-19** (`weather.site_info` has no `chicago_lake`),
  **W17-20** (ground pass only: no mirror reflection, no car shadows, snow points never depth-test),
  **W17-21** (snow point cloud blows the p95 gate: +4.9 ms day / +3.2 ms night min, +1.5 ms GPU
  median), **W17-22** (`WEATHER_FIXTURE_NAMES` is a fixed 5-name const in
  `plasma/weather/src/weather.blood:27` — the snow fixture is reachable only by
  `SKY_WEATHER=fixture:snow_kord_271351Z`), **W17-23** (new: `captures.py repin` pin rewrite is
  blanket over NOTES prose and leaves a trailing digit on comma-form bytes — the 1.10.0 repin had
  clobbered the P3 About line, restored here), **W17-24** (new: the phase16 NOTES capture-table byte
  column had drifted from the manifest on three rows and nothing gates prose tables).
  Resolved: W17-5, W17-9, W17-13, W17-15.
- **Library-first audit:** everything reusable in the P5 layer is library-side — the road graph, the
  180 s/0.25 s seeded schedule and the boat loop routes are `plasma/traffic` v0.1.0
  (`graph_from_ways`, `schedule_new`, `schedule_pose`, `boats_from_water`); the snow field state
  (seeded positions, drift/sway, respawn, condition intensity, packing) is `plasma/weather` v0.3.0
  `src/snow.blood`; the streak-ribbon quads and the instanced box/car batch builders are
  `plasma/gpu3d` v0.37.0 (`streak_ribbon`, `instance_batch_add_box`, `add_car`). The app only maps
  its own data into those shapes and draws them: `sky.gpu/traffic_gpu.blood` (road paths → `Way`,
  water bodies → `water.Body`, car/boat geometry, the `GroundGpu` counters and the night lamp/trail
  batch) and the `ground_gpu` hooks. **Still app-side, named as follow-ups:** the road-class /
  width mapping and the boat **inset ladder** (`BOAT_INSET_FALLBACKS` 12/6/3 m) plus the car/boat
  box dimensions (`4.4 × 1.8 × 1.45`, `6.5 × 1.9`) are traffic/streetscape rules that belong in
  `traffic` v0.2.0; the snow **point packing** (`snow_pack_points` → `gpu3d` point batch) and the
  attenuation/size curves belong in `weather`; and the night lamp/trail batch layout belongs in
  `gpu3d` (it is geometry, not site data).

## Wave 17 bench summary (P6, 2026-12-31) — final attempt on this host

Repeat of the T5.6 p95 gate on the **P6 tree** (HEAD `3cac4cf`, app 1.11.0, release binary
`app`, 7,160,048 B). Method: `SKY_HDR_BENCH=1 SKY_BENCH_FRAMES=30`, 1280×880, `chicago`, day +
night in one process per run, **3 runs per arm, ABBA-alternating**, fresh `SKY_STORE_DIR` per
run, `SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm SKY_STATUS=off`; **OFF** = no gate env,
**ON** = `SKY_CARS=on SKY_CARS_N=120 SKY_SNOW=on SKY_SNOW_N=4000
SKY_WEATHER=fixture:snow_kord_271351Z`. Host macOS 27.2.1, 10 CPUs; `sysctl -n vm.loadavg`
read at the start of each arm. Raw log `~/.hermes/cache/scratch/w17/t6a/bench_out.txt`
(script `bench.sh`, not committed).

| Arm | run | load1 | tris day / night | day p50 / p95 wall | night p50 / p95 wall | day p50 / p95 GPU | night p50 / p95 GPU |
|---|---|---|---|---|---|---|---|
| OFF | 1 | 1.61 | 499544 / 499576 | 16.3 / 19.2 | 15.1 / 16.3 | 3.8 / 5.9 | 4.0 / 5.7 |
| ON | 1 | 1.73 | 500984 / 506056 | 18.5 / 27.1 | 17.7 / 19.6 | 5.1 / 10.8 | 5.5 / 6.7 |
| ON | 2 | 1.83 | 500984 / 506056 | 21.0 / 29.7 | 17.9 / 21.1 | 5.8 / 13.8 | 5.5 / 6.7 |
| OFF | 2 | 2.00 | 499544 / 499576 | 16.3 / 18.6 | 16.4 / 17.7 | 3.6 / 5.7 | 4.3 / 6.1 |
| OFF | 3 | 2.16 | 499544 / 499576 | 24.9 / 31.7 | 16.3 / 23.0 | 7.6 / 13.5 | 4.7 / 10.7 |
| ON | 3 | 2.39 | 500984 / 506056 | 19.2 / 21.2 | 23.0 / 36.9 | 5.1 / 6.7 | 7.4 / 21.2 |

(load1 at the start of the next arm rose 1.61 → 2.39 and `loadavg_end` was **2.56** — the
bench's own 30-frame render loop is what loads the host.)

| Phase | p95 min OFF / ON | Δ min | p95 median OFF / ON | Δ median | p50 median OFF / ON | GPU p50 median OFF / ON |
|---|---|---|---|---|---|---|
| day | 18.6 / 21.2 | **+2.6 ms** | 19.2 / 27.1 | +7.9 ms | 16.3 / 19.2 | 3.8 / 5.1 (+1.3) |
| night | 16.3 / 19.6 | **+3.3 ms** | 17.7 / 21.1 | +3.4 ms | 16.3 / 17.9 | 4.3 / 5.5 (+1.2) |

`tris` deltas reproduce T5.6 exactly: day **+1,440** (120 × 12 car tris), night **+6,480**
(+ 2,880 lamp bars + 2,160 trail quads) — the geometry has not changed.

**Verdict: NOT QUALIFIED, gate still FAIL.** Arms 4–6 (OFF 2, OFF 3, ON 3) started at load1
2.00 / 2.16 / 2.39 — at or above the < 2.0 quiet-host gate — so this table is again annotated
**NOT QUALIFIED** as a budget table (host load is self-inflicted by the bench itself). The
direction is the same as T5.6, and it already shows in the three quiet arms (load1 1.61–1.83):
OFF 19.2 / 16.3 vs ON 27.1 / 19.6 and 29.7 / 21.1 day. The snow p95 delta stays an order of
magnitude over the ≤ 0.5 ms gate, and the load-independent GPU median delta (+1.3 ms day /
+1.2 ms night) is over it too. **KI-W17-21 stays open** (not updated, not closed). A qualified
table needs a host that stays under load1 2.0 for all six arms — e.g. one arm per process
launch with a settle period, or fewer frames per arm.

Bench-line observation: every steady line prints `ao=off ... ao_gpu_ms=0.0 ... prepass_gpu_ms=0.0`
because `ao=` reports the SSAO/pre-pass pass (`sky_gpu.ao_ran`), which renderer v2 does **not**
use — the deferred AO in v2 is the G-buffer path (`gb_ao_ran` / `gb_ao_ms`), which the HDR bench
line never prints. So the bench cannot show the AO cost at all; filed as **KI-W17-25**.

## Wave 17 KI burndown round 3 (2026-12-31) — bench re-run, lake water/boats, notes

**Snow p95 gate re-bench (KI-W17-21).** Method repeated on this host: `SKY_HDR_BENCH=1
SKY_BENCH_FRAMES=30`, 1280×880, `chicago`, day + dusk + night in one process per run,
**3 runs per arm**, ABBA-interleaved, fresh `SKY_STORE_DIR` per run, `SKY_OFFLINE=1 SKY_SITE=chicago
SKY_LAYERS=osm SKY_STATUS=off`; **OFF** = no gate env, **ON 4000** = `SKY_CARS=on SKY_CARS_N=120
SKY_SNOW=on SKY_SNOW_N=4000 SKY_WEATHER=fixture:snow_kord_271351Z`, **ON 2000** = same with
`SKY_SNOW_N=2000`. Host macOS 27.2.1, 10 CPUs; `sysctl -n vm.loadavg` read at the start of each
arm. Raw log `~/.hermes/cache/scratch/w17/bd3/bench.txt` (script `bench.sh`, not committed).

| Arm | run | load1 | tris day / night | day p50 / p95 wall | night p50 / p95 wall | day p50 GPU | night p50 GPU |
|---|---|---|---|---|---|---|---|
| OFF | 1 | 2.25 | 499544 / 499576 | 16.2 / 18.3 | 15.4 / 21.2 | 3.6 | 4.1 |
| ON 4000 | 1 | 2.47 | 500984 / 506056 | 18.7 / 20.2 | 17.6 / 18.9 | 5.1 | 5.5 |
| ON 2000 | 1 | 2.59 | 500984 / 506056 | 18.5 / 24.2 | 17.6 / 19.6 | 4.8 | 5.5 |
| ON 2000 | 2 | 2.70 | 500984 / 506056 | 18.4 / 20.1 | 17.7 / 19.5 | 4.8 | 5.5 |
| ON 4000 | 2 | 2.60 | 500984 / 506056 | 18.7 / 20.5 | 17.8 / 19.5 | 5.1 | 5.5 |
| OFF | 2 | 2.71 | 499544 / 499576 | 16.3 / 17.8 | 15.6 / 17.3 | 3.6 | 4.0 |
| OFF | 3 | 2.73 | 499544 / 499576 | 16.3 / 18.3 | 15.5 / 17.2 | 3.6 | 4.0 |
| ON 4000 | 3 | 2.68 | 500984 / 506056 | 18.6 / 20.3 | 18.0 / 19.4 | 5.1 | 5.5 |
| ON 2000 | 3 | 2.62 | 500984 / 506056 | 18.5 / 19.7 | 17.9 / 20.3 | 4.8 | 5.5 |

| Phase | p95 min OFF | ON 4000 (Δ) | ON 2000 (Δ) | p95 med OFF / 4000 / 2000 | GPU p50 OFF / 4000 / 2000 |
|---|---|---|---|---|---|
| day | 17.8 | 20.2 (+2.4) | 19.7 (+1.9) | 18.3 / 20.3 / 20.1 | 3.6 / 5.1 / 4.8 |
| night | 17.2 | 18.9 (+1.7) | 19.5 (+2.3) | 17.3 / 19.4 / 19.6 | 4.0 / 5.5 / 5.5 |

`tris` deltas reproduce T5.6 exactly: day **+1,440**, night **+6,480**. **Verdict: NOT QUALIFIED**
— every arm started at load1 **2.25–2.73**, above the < 2.0 quiet-host gate — and the gate still
**FAILS**: the ≤ 0.5 ms p95 target is missed by +1.7…+2.4 ms on both counts, and the
load-independent GPU p50 delta is +1.2–1.5 ms at 2000 as at 4000 (the snow **condition** + point
pass costs the same at half the count; the 2000 arm is not a fix). **No default changed**
(`SKY_SNOW_N` stays 4000); **KI-W17-21 stays open.**

**Lake water + boats recapture (burndown round 3, `water` v0.3.0).** `chicago_lake` water meshes
are hole-aware now: surface 650 → **766**, bank 1,352 → **1,558**, foam 1,352 → **1,558**, total
3,354 → **3,882** tris; `ground_tris` 230,480 → **231,008**; boats 1 → **4** (DuSable 12 m, Monroe
9 m, Chicago River 12 m, Chicago Harbor Lock 6 m fallback), `traffic_tris` 504/2,184 →
**576/2,256**. Four phase24 rows + `phase26/boats_lake_day.png` re-rendered (the boats row
reframed to `-631,86` for the new 979 m DuSable loop); the 1.11.0 DMG in `dist/` is **not**
rebuilt here — that is the 1.12.0 closeout.

### P6 polish decisions (T6.1–T6.3, 2026-12-31)

- **T6.1 — EUBUCCO heights: NOT adopted (deferred).** Per plan §10 **Q7** (owner: skip until a
  European site exists); all five baked sites are US (`tests/fixtures/loc/`: `chicago`,
  `chicago_res`, `chicago_ind`, `golden`, and the lakefront `chicago_lake`).
  **Data source when it lands:** EUBUCCO v0.1 (EUropean BUilding stock Characteristics in a
  Common and Open database), **ODbL 1.0** with two regional exceptions (Prague CC-BY-SA,
  Abruzzo CC-BY-NC — filter on `geometry_source`). **Where it plugs in:** a new
  `tools/loc_bake/extract_eubucco.py` writing height / subtype enrichment into
  `buildings.json`, merged under the existing **Overture precedence** already implemented in
  `plasma/typology` v0.2.0 (`src/heights.blood`: ≥40 % footprint coverage, sample median, ×1.2
  floor-count correction). **Trigger:** the first European site bake. NOTICE carries the
  deferred note, not an attribution-as-used.
- **T6.1 — PMTiles reader in `tiles`: NOT adopted.** No consumer: the live-tile path
  (`SKY_CITY_TILES`) caches OpenFreeMap z14 tiles content-addressed in the `cache` store via
  `net`/`tiles`, and the five baked sites ship JSON bundles, so an archive reader would have
  nothing to read. **Trigger:** offline tile bundles (a shipped `.pmtiles`/`.mbtiles` archive
  for a site with no bundle).
- **T6.2 — shade/AO reference (city-3d 384² sky-openness + 224² lamp-glow map): NOT adopted.**
  The renderer already runs G-buffer deferred ambient AO. Measured at HEAD on this host
  (`chicago_res` doors_closeup camera, 1280×880, load1 2.25, scratch script
  `~/.hermes/cache/scratch/w17/t6a/ao_on.script`): `ao_kind gb`, `gb_ambient_on on`,
  **`gb_ao_ms = 0.4661 ms`**; with `SKY_AO=off` the same probe gives `ao_kind off`,
  `gb_ao_ms = 0.0000` — i.e. the whole deferred AO costs ~0.47 ms of GPU per frame. Wave 16's
  16-sample default decision measured `gb_ao_ms` median 0.297 → 0.328 ms
  (`tests/fixtures/phase22/NOTES.md`), and the terrain chunk ORM already carries tile AO × DEM
  cavity AO (`plasma/terrain` v0.10.0, `material.blood`). Adopting the shade map means a new
  bake in `terrain` v0.11.0 + a texture + shader wiring for a marginal gain, and the open AO
  complaint is **glazing over-darkening**, not missing occlusion (`docs/city-3d-analysis.md`
  §3). **Trigger:** AO cost/quality regression (e.g. `gb_ao_ms` ≳ 1.5 ms, or a visible
  missing-sky-openness report on a 1.6 km live-tile site).
- **T6.3 — markings reference (city-3d `markings.ts`): NOT adopted.** The app already emits
  class-gated **centre dashes**, clipped **edge lines**, **stop bars**, **junction paint UVs**
  (the zebra paint moved into the junction apron cell), **dropped-kerb tactile strips**,
  **kerbs** and **sidewalks** — `packages/sky.gpu/src/roads_net.blood` (`road_markings_trimmed`,
  `junction_paint_uvs`, `road_tactile`, `road_kerb`, `road_sidewalk`; `terrain` markings) drawn
  as depth-equal decals since gpu3d v0.36. city-3d's rules are lane lines, junction discs and
  zebra crossings derived from the street graph — the only genuinely new item is **per-class
  dash patterns**, and the owner had the separate zebra stripes **removed** (`KI-W16-30`,
  2026-12-30, `roads_net.blood:992`), so porting their crossing rules would contradict that
  decision. **Trigger:** a real per-road-class dash-pattern spec from a site's OSM tags.

### DMG size history — Wave 17 (from the release sections above)

| Version | DMG bytes | sha256 (first 16) | Δ vs previous |
|---|---:|---|---:|
| 1.7.0 | 147,394,019 | `e33b601b097a72a2` | — |
| 1.8.0 | 147,422,929 | `08344077c972cf27` | +28,910 |
| 1.9.0 | 148,015,750 | `98abccd60ec5d759` | +592,821 |
| 1.10.0 | 148,044,306 | `872d4b0407396587` | +28,556 |
| 1.11.0 | 148,065,744 | `02e39225c0cd4ff1` | +21,438 |
| 1.12.0 | 148,032,356 | `615687eee903a18a` | −33,388 |
| 1.13.0 | 148,122,523 | `2ede1c3d53e737ff` | +90,167 |

Wave 17 growth 1.7.0 → 1.11.0: **+671,725 B (+0.46 %)**, still 26.9 MB under the 175 MB gate
(`dist/SkiesAbove-1.11.0.dmg` re-hashed at HEAD: 148,065,744 B `02e39225c0cd4ff1…`).
1.12.0 is **−33,388 B** below 1.11.0 (`dist/SkiesAbove-1.12.0.dmg` 148,032,356 B `615687ee…`,
26.9 MB under the gate). The payload did not shrink: the app bundle went 187,864 → **187,896 KiB**
(696 files both), the packaged executable 7,118,576 → **7,135,008 B** and
`chicago_lake/veg_density.json` 569,333 → 576,436 B (the re-bake added the per-cell `water_frac`
field to all 400 cells; 19 cells lost their trees_per_ha, 2,135.93 → 2,004.75 per ha × 6.25 ha
= 819.9 trees) — so the smaller image is UDZO compression variance, not a smaller app.
**1.11.0 app size:** `build/package/SkiesAbove.app` (`CFBundleShortVersionString 1.11.0`,
built 2026-12-31 15:04) `du -sk` **187,864 KiB (~183.5 MiB)**, 696 files; the packaged
executable `Contents/MacOS/SkiesAbove-bin` is **7,118,576 B**; the unbundled release binary
`app` rebuilt from HEAD `3cac4cf` is **7,160,048 B**.

## Release artifact — 1.12.0 (Wave 17 P6 + KI burndown, 2026-12-31)

- **DMG:** `dist/SkiesAbove-1.12.0.dmg` **148,032,356 B** (≤ 175 MB gate; `du` 141 MiB) sha256
  `615687eee903a18a982f256255649f9d5063edfe989af79fbe1656afb7bd86db`
  (`scripts/package_dmg.sh 1.12.0`, default `VERSION` now 1.12.0); `hdiutil verify` VALID; mounted:
  `CFBundleShortVersionString` = `CFBundleVersion` = **1.12.0**, `codesign --verify --deep
  --strict` ok (`valid on disk` + `satisfies its Designated Requirement`), the 5 sites present
  (`chicago`, `chicago_ind`, `chicago_lake`, `chicago_res`, `golden`), the mounted
  `Contents/Resources/data/sites/chicago_lake/water.json` is **unchanged** — 14,660 B
  `f2bdc14f7d810c73b2d22cabaf7b7d77009a538953aef9aed80e8d28271f0a20`, `data/landmarks/` holds the
  five site dirs (each with `heroes.json`), `data/weather/` ships the **six** fixture pairs
  including `snow_kord_271351Z.{metar.txt,openmeteo.json}`, and `SOURCES.md` is present in
  `data/sites/chicago/` and `data/weather/`. 1.11.0 was 148,065,744 B `02e39225…`; 1.12.0 is
  **−33,388 B** on a *larger* payload (bundle 187,864 → 187,896 KiB, 696 files; packaged
  executable 7,118,576 → 7,135,008 B; `chicago_lake/veg_density.json` 569,333 → 576,436 B) —
  UDZO compression variance, not a smaller app.
- **Bundle-mode probes** (copied-out `.app` from the mounted DMG, cwd `Contents/Resources`,
  scratch store, `SKY_OFFLINE=1 … SKY_QA_HUD=off`):
  - `SKY_QA=selftest` → **96/96 passed** (KI-W17-8/27 guards hold: no picker tile fixtures needed).
  - gates ON + snow fixture (`SKY_SITE=chicago SKY_LAYERS=osm SKY_CARS=on SKY_CARS_N=40 SKY_SNOW=on
    SKY_SNOW_N=4000 SKY_WEATHER=fixture:snow_kord_271351Z`) → **6/6** — `ground_ready on`,
    `traffic_edges 308`, `traffic_cars 40`, `traffic_boats 0`, `snow_flakes 4000`,
    `traffic_tris 480`.
  - gates OFF (no gate env) → **6/6** — `traffic_edges 0`, `traffic_cars 0`, `traffic_boats 0`,
    `snow_flakes 0`, `traffic_tris 0`.
  - `SKY_SITE=chicago_lake SKY_CARS=on SKY_BOATS=on SKY_BOATS_N=4` → `traffic_edges 1`,
    `traffic_cars 40`, **`traffic_boats 4`**, `traffic_tris 576` (water v0.3.0 robust inset: DuSable
    12 m, Monroe 9 m, Chicago River 12 m, Chicago Harbor Lock 6 m fallback), `water_tris 3882`
    (766 + 1558 + 1558); `ground_tris` **231,584** with the gates on = 231,008 + the 576 traffic
    tris, and **231,008** with the gates off (4/4 probe) — the gates-off baseline matches repo
    `qa_lake`.
  - bundle data word (KI-W17-7 resolved): `status_osm` in the copied-out bundle reads
    `loc: 188 buildings, 400 cells (chicago, bundle) · from_data 98.4% · … · heroes: 33` and for
    the lakefront site `loc: 155 buildings, 400 cells (chicago_lake, bundle) · … · water: 10 bodies
    (level 175.8 m) · heroes: 6`; `tests/fixtures/phase18/qa_bundle_site.script` **41/41** in the
    bundle.
- **Content:** app **1.12.0** (`sky.hud.APP_VERSION` + doc, `selftest`, `package_dmg.sh` default
  `VERSION` + header comment, `qa_about.script` expect, the `wave10p7`/`wave12p6`/`wave15` pins).
  Libraries re-pinned from the local repos: **`water` v0.3.0** (`230c52a`; hole-aware
  surface/bank/foam meshes + the robust `loop_route_inset` ladder — KI-W17-4 and KI-W17-16) and
  **`weather` v0.3.1** (`61f09d3`; `WEATHER_FIXTURE_NAMES` exported so the app reads the fixture
  list, `site_info` with `chicago_lake` — KI-W17-19/22). App wiring only: `sky.gpu/traffic_gpu.blood`
  calls the library mesh/inset builders, `sky.app` reads `weather.weather_fixture_name`.
- **P6 polish decisions (T6.1–T6.3, recorded not coded — see the P6 block above):** EUBUCCO heights
  **deferred** (all five baked sites are US; trigger = first European site bake) and the `tiles`
  PMTiles reader **deferred** (no consumer; trigger = a shipped offline tile archive); city-3d's
  shade/AO map **not adopted** (renderer v2 already runs G-buffer deferred AO at `gb_ao_ms`
  0.297–0.466 ms; trigger = AO cost/quality regression) and its marking rules **not adopted**
  (the app already emits class-gated centre dashes, edge lines, stop bars, junction paint UVs,
  tactile strips, kerbs and sidewalks; the only new item is per-class dash patterns, trigger =
  a real per-class dash spec). T6.4: NOTICE carries city-3d MIT + the Wave 17 source map, README
  final pass, KI-W17-18 stale clause fixed, KI-W17-25 (bench AO fields) resolved.
- **Library-first audit (1.12.0 update):** the burndown moved real logic *into* the libraries
  instead of the app: `water` v0.3.0 owns the hole-aware surface/bank/foam meshing and the robust
  inset (`loop_route_inset`), which `sky.gpu/traffic_gpu.blood:306` now reaches through
  `traffic.boats_from_water`; `weather` v0.3.1 owns the fixture-name table and its membership
  helper, so `sky.data/src/weather.blood:28` re-exports `weather.WEATHER_FIXTURE_NAMES` /
  `weather_fixture_name` instead of keeping its own list, and `site_info` carries `chicago_lake`.
  Still app-side and named as follow-ups: the boat inset ladder constant itself
  (`BOAT_INSET_FALLBACKS` 12/6/3 m, `traffic_gpu.blood:134`), the road-class/width mapping and the
  car/boat box dimensions (`traffic` v0.2.0), the snow point packing + attenuation curves
  (`weather`), and the night lamp/trail batch layout (`gpu3d`).
- **KI burndown status (2026-12-31, end of Wave 17):** **7 open / 5 accepted / 18 resolved of
  30.** Open: **W17-1** (Loop live-tile city 33–39 ms wall p95 at 1×, over the 16.7 ms gate),
  **W17-2** (P2 follow-ups: `typology.guess_height` and `osmgeo.wall_colour_of`/`roof_colour_of`
  are not wired at runtime, OMT tiles carry no roof-shape tags), **W17-3** (the HUD picker
  cannot offer the bundled `chicago_lake` site), **W17-21** (the 4,000-flake snow point cloud
  blows the p95 gate; bench table NOT QUALIFIED), **W17-26** (the fixture NOTES / `SOURCES_MD`
  template prose still says "four sites" after `chicago_lake` became the fifth bundle), **W17-29** (`weather`: no
  `station_fallback` for `chicago_lake` and the snow fixture ties the recorded KORD fixture at
  the same instant, so the time-match path can never pick snow), **W17-30** (a one-site
  `build_bundles.py <site>` run leaves `bake_manifest.json` / `bake_report.json` listing only
  that site). Accepted (5): **W17-6** (the DEM occludes the flat water plane where shore terrain
  rises above the 175.8 m datum), **W17-11** (a hero name cannot render as a sign word — the
  v0.11 atlas carries 15 fixed words), **W17-12** (every committed hero record has `extras: []`),
  **W17-18** (snow needs a snowing condition; only the synthetic fixture reaches it),
  **W17-20** (traffic draws in the ground pass only — no mirror reflection, no car shadows, snow
  points never depth-test). Resolved (18): W17-4, 5, 7, 8, 9, 10, 13, 14, 15, 16, 17, 19, 22, 23,
  24, 25, 27, 28 — the round-3 headliners are water v0.3.0 (W17-4/16), the veg-over-water bake
  (W17-10, `chicago_lake` 55 water cells → 819.9 implied trees removed), the runtime-switch
  hero + water wiring (W17-14/28) and the bundle selftest guards (W17-8/27).
- **Bench (snow p95 gate, KI-W17-21 — round-3 re-run, still NOT QUALIFIED / PASS not reached):**
  `SKY_HDR_BENCH=1 SKY_BENCH_FRAMES=30`, 1280×880, `chicago`, day + dusk + night, 3 runs/arm,
  ABBA-interleaved, `chicago` gates OFF vs ON 4000 vs ON 2000. tris day/night **499,544 /
  499,576** OFF vs **500,984 / 506,056** ON (+1,440 / +6,480, geometry unchanged). p95 min day
  **17.8 → 20.2 (+2.4 ms)** at 4000 and **19.7 (+1.9)** at 2000; night **17.2 → 18.9 (+1.7)** /
  19.5 (+2.3); p95 median day 18.3 → 20.3 / 20.1, night 17.3 → 19.4 / 19.6; GPU p50 day **3.6 →
  5.1 / 4.8**, night **4.0 → 5.5 / 5.5**. Every arm opened at load1 **2.25–2.73** (above the
  < 2.0 quiet-host gate) → table annotated **NOT QUALIFIED**; the ≤ 0.5 ms p95 target is missed,
  and the load-independent GPU p50 delta is over it at 2000 as at 4000 (the snow *condition* costs
  the same at half the count — `SKY_SNOW_N` stays 4000). **Gate: FAIL → KI-W17-21 stays open.**
  Full table: § "Wave 17 KI burndown round 3" above.
- **About re-capture (about tag; the only capture that moved for this bump):**
  `qa_about.script` **6/6** (`about_version Version 1.12.0`, run from the repo root as
  `SKY_OFFLINE=1 SKY_HUD=1 SKY_HUD_ABOUT=1 SKY_STORE_DIR=$(mktemp -d)
  SKY_QA_SCRIPT=tests/fixtures/phase16/qa_about.script ./app`); `tests/fixtures/phase16/about_hud.png`
  944,379 B `51733fb9…` → **944,452 B**
  `e6ff0288c6032d67b3994fb0ee777c2d9c72c27115861c82472cfc59da6ad895`; vision read confirms
  `Skies Above` / `Version 1.12.0` with all 9 attribution lines inside the card, unclipped.
  `qa_about.script` is still 493 B, sha256 now `373cf4f9…` (table row + new NOTES section updated
  by hand; manifest row re-pinned with `captures.py repin --change-tags about`).
- **Verify:** tests **428/428** (`--release`, no verdict cache); `blood check .` ok;
  `verify_fresh.sh` **exit 0** — tests 428/428, `captures.py check` OK **187 rows**, `tables` OK
  (252 rows checked, 31 non-manifest skipped, 30 NOTES files), selftest **98/98 ×2** (repo) +
  **96/96** (bundle), gate tool selftests **38/38 + 11/11**, **31 QA invocations** (phase4 50,
  phase5 16, phase6 18 + 18, phase7 60, phase8 54, phase9 34, phase10 48, phase11 20, phase12 30,
  phase13 48, phase15 32, phase16 6, phase17 61 + 39, phase18 27 + 29 + 21 + 21 + 84, phase19 24,
  phase21 23 + 22 + 15, phase22 4 + 6 + 11, **phase24 21/21** with the v0.3.0 water tris,
  **phase25 11/11**, **phase26 12/12 + 10/10**), golden matrix **6/6**; `captures.py check` OK
  **187 rows / 60 vocab**; `guard --change-tags about` PASS 1 affected / 186 unchanged.

## Release artifact — 1.13.0 (Wave 17 P7 sky-object labels, 2027-01-01)

- **DMG:** `dist/SkiesAbove-1.13.0.dmg` **148,122,523 B** (≤ 175 MB gate; `du` 141 MiB) sha256
  `2ede1c3d53e737fffe62fdb052ffa65ccb5bd2ac6999d7d3bcea0424ec0f72e8`
  (`scripts/package_dmg.sh 1.13.0`, default `VERSION` now 1.13.0); `hdiutil verify` VALID;
  mounted: `CFBundleShortVersionString` = `CFBundleVersion` = **1.13.0**, `codesign --verify
  --deep --strict` ok, the 5 sites present, mounted
  `data/sites/chicago_lake/water.json` unchanged (`f2bdc14f7d810c73…`), `data/landmarks/` five
  site dirs, `data/weather/` 14 files incl. the `snow_kord_271351Z` pair, `SOURCES.md` present in
  `data/sites/chicago/` and `data/weather/`. 1.12.0 was 148,032,356 B `615687ee…` → **+90,167 B**
  (bundle 187,896 KiB / 696 files, packaged executable 7,135,024 B, payload unchanged — app code
  only).
- **Content:** app **1.13.0** (`sky.hud.APP_VERSION` + doc, `selftest` `st_about`,
  `package_dmg.sh` default `VERSION` + header comment, `qa_about.script` expect, the
  `wave10p7`/`wave12p6`/`wave15` pins). The only code change of the bump is the Wave 17 P7
  sky-object label layer (see the P7 section above): `sky.scene` `labels.blood` (`LabelKind`,
  `LabelSpec.kind`, `body_labels`, `cardinal_labels`), `sky.hud` (`HudLabel.kind`,
  `label_kind_priority` 5/4/3/2/1, `label_in_view_kind`, `label_style_rgba`, per-kind
  `draw_labels`), `sky.app` merged pass in `draw_app_hud`, QA expect `sky_body_labels`, selftest
  99 checks (was 98). No library pin moved.
- **Bundle-mode probes** (copied-out `.app` from the mounted DMG, cwd `Contents/Resources`,
  scratch store, `SKY_OFFLINE=1`): `SKY_QA=selftest` → **97/97 passed**; night label capture at
  JD 2461395.75 / yaw 102.3 / pitch 33.1 (`SKY_HUD=1 SKY_HUD_PANELS=sky,layers`) shows the
  `Jupiter` and `Mars` labels on their discs plus `1P/Halley` and `109P/Swift-Tuttle`; the
  `sky_body_labels` count in the bundle is 7 (night) / 12 (day) — the bundle boots with
  site `chicago` (`apply_loc_site` sets the look to yaw 178.9 / pitch 3.0), whereas the repo
  default view gives 4 / 8; both are the same label layer, the QA script
  `tests/fixtures/phase27/qa_labels.script` pins the repo default view.
- **About re-capture (about tag; the only capture that moved for this bump):** `qa_about.script`
  **6/6** (`about_version Version 1.13.0`, run as `SKY_OFFLINE=1 SKY_HUD=1 SKY_HUD_ABOUT=1
  SKY_STORE_DIR=$(mktemp -d) SKY_QA_SCRIPT=tests/fixtures/phase16/qa_about.script ./app`, repo
  root); `tests/fixtures/phase16/about_hud.png` 944,452 B `e6ff0288…` → **944,487 B**
  `9355298ce71cad4dc0839589834e2ac501a85c8d081f728f996a7ad09ca6fb92`; vision read confirms
  `Skies Above` / `Version 1.13.0` with all 9 attribution lines inside the card, unclipped.
  `qa_about.script` 493 B, sha256 now `06bcdea…` (table row + new phase16 NOTES section updated
  by hand; manifest row re-pinned with `captures.py repin --change-tags about`; `captures.py
  check` OK 189 rows, `tables` OK, `guard --change-tags about` PASS 1 affected / 188 unchanged).
- **Verify:** tests **435/435** (`--release`, no verdict cache); `blood check .` ok;
  `verify_fresh.sh` **exit 0** — tests 435/435, `captures.py check` OK **189 rows**, `tables` OK
  (254 rows checked, 31 non-manifest skipped, 31 NOTES files), selftest **99/99 ×2** (repo),
  gate tool selftests **38/38 + 11/11**, **32 QA invocations** (incl. phase27 5/5), golden
  matrix **6/6**.
