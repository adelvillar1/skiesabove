#!/usr/bin/env bash
# Package Skies Above (Blood native macOS app) as SkiesAbove.app + SkiesAbove-<ver>.dmg
#
# Usage: scripts/package_dmg.sh [version]
#   version defaults to 1.11.0
#
# Wave 12 Phase 6 (D15): bundles the real data under Contents/Resources/data:
#   data/sites/{chicago,chicago_res,chicago_ind,golden,chicago_lake}/ (site.json,
#     buildings.json, roads.json, veg_density.json, SOURCES.md; chicago_lake
#     also ships water.json — Wave 17 P3 lakefront water bodies)
#   data/dem/{chicago,chicago_res,chicago_ind,golden,chicago_lake}/ (z14
#     terrarium tiles)
#   data/weather/ (the 5 recorded fixture pairs, the synthetic snow QA pair
#     snow_kord_271351Z, SOURCES.md + raw/)
#   data/fixtures/phase3/ (overpass_chicago.json + terrain/ runtime only —
#     not the 1.1 MB capture PNG or NOTES)
# plus data/assets, data/gpu, data/art, data/landmarks (hero registry, Wave 17
# P4) and NOTICE.md (README is not bundled).
#
# Outputs: build/package/SkiesAbove.app, dist/SkiesAbove-<version>.dmg
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-1.11.0}"
BUILD="$ROOT/build/package"
APP="$BUILD/SkiesAbove.app"
DIST="$ROOT/dist"
DMG="$DIST/SkiesAbove-$VERSION.dmg"
export PATH="$HOME/.blood/bin:$PATH"

echo "== building release binary"
mkdir -p "$BUILD" "$DIST"
cd "$ROOT"
blood build --release sky.app.main -o "$BUILD/SkiesAbove-bin"

echo "== assembling bundle"
rm -rf "$APP" "$BUILD/dmg-root"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

# real binary
cp "$BUILD/SkiesAbove-bin" "$APP/Contents/MacOS/SkiesAbove-bin"
chmod 755 "$APP/Contents/MacOS/SkiesAbove-bin"

# launcher: run from Contents/Resources so the app's relative data/ paths resolve
cat > "$APP/Contents/MacOS/SkiesAbove" <<'LAUNCH'
#!/bin/sh
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../Resources" || exit 1
exec "$HERE/SkiesAbove-bin" "$@"
LAUNCH
chmod 755 "$APP/Contents/MacOS/SkiesAbove"

# icon
cp "$ROOT/packaging/AppIcon.icns" "$APP/Contents/Resources/AppIcon.icns"

# runtime data (data/assets, data/gpu, data/art)
mkdir -p "$APP/Contents/Resources/data"
cp -R "$ROOT/data/assets" "$APP/Contents/Resources/data/assets"
# Wave 13 Phase 5: scanned material sources are build-time only (never
# uploaded at runtime; repo bake tools and tests read them from data/assets).
# Excluding them keeps the DMG inside the <= 175 MB ceiling.
rm -rf "$APP/Contents/Resources/data/assets/terrain_materials" \
       "$APP/Contents/Resources/data/assets/facade_substrate"
# Wave 15 Phase A (A.1, rule T1): ship the BCn file for every ship=bcn row and
# drop its PNG twin from the bundle (PNG twins stay in the repo for SKY_BCN=off
# QA A/B; the app falls back to PNG only when no .bcn exists).
if [ -f "$ROOT/data/assets/bcn_manifest.tsv" ]; then
  while IFS=$'\t' read -r m_file m_fmt m_w m_h m_lev m_png m_bcn m_psnr m_nm m_np m_ship; do
    if [ "$m_ship" = "bcn" ]; then
      rm -f "$APP/Contents/Resources/data/assets/$m_file"
    fi
  done < <(tail -n +2 "$ROOT/data/assets/bcn_manifest.tsv")
fi
cp -R "$ROOT/data/gpu" "$APP/Contents/Resources/data/gpu"
cp -R "$ROOT/data/art" "$APP/Contents/Resources/data/art"
# Wave 17 P4 (KI-W17-15): the hero registry `data/landmarks/<site>/heroes.json`
# must ship with the bundle or the packaged app renders the pre-hero scene
# (sky.data.load_landmarks resolves `data/landmarks` against the Resources cwd).
cp -R "$ROOT/data/landmarks" "$APP/Contents/Resources/data/landmarks"

# Wave 12 Phase 6: real-data sites, DEM tiles, weather fixtures, phase3 runtime
echo "== bundling real data (sites, dem, weather, fixtures/phase3)"
mkdir -p "$APP/Contents/Resources/data/sites" "$APP/Contents/Resources/data/dem" \
         "$APP/Contents/Resources/data/weather" "$APP/Contents/Resources/data/fixtures/phase3/terrain"
for site in chicago chicago_res chicago_ind golden chicago_lake; do
  mkdir -p "$APP/Contents/Resources/data/sites/$site" "$APP/Contents/Resources/data/dem/$site"
  for f in site.json buildings.json roads.json veg_density.json SOURCES.md; do
    cp "$ROOT/tests/fixtures/loc/$site/$f" "$APP/Contents/Resources/data/sites/$site/$f"
  done
  # Wave 17 P3: the lakefront site carries `water.json` (10 water bodies at
  # 175.8 m); the four earlier sites have none and must stay water-less.
  if [ -f "$ROOT/tests/fixtures/loc/$site/water.json" ]; then
    cp "$ROOT/tests/fixtures/loc/$site/water.json" "$APP/Contents/Resources/data/sites/$site/water.json"
  fi
  cp "$ROOT/tests/fixtures/dem/$site/"*.png "$APP/Contents/Resources/data/dem/$site/"
done
# Wave 17 P5 (KI-W17-22): the six fixture pairs — the five recorded ones plus
# `snow_kord_271351Z`, a SYNTHETIC QA fixture (hand-written METAR, not a
# recorded observation; labelled as such in tests/fixtures/weather/NOTES.md).
# It is the only fixture that produces snow, so the packaged app can still
# demonstrate the snow field via `SKY_WEATHER=fixture:snow_kord_271351Z`
# (the auto/time weather match cannot reach it — WEATHER_FIXTURE_NAMES is a
# fixed list in plasma/weather, see KI-W17-22).
for name in sct_kmdw_281153Z ovc_kord_271351Z clear_kord_280251Z golden_clear_kbjc_281215Z golden_bkn_kbjc_252150Z snow_kord_271351Z; do
  cp "$ROOT/tests/fixtures/weather/$name.metar.txt" "$APP/Contents/Resources/data/weather/"
  cp "$ROOT/tests/fixtures/weather/$name.openmeteo.json" "$APP/Contents/Resources/data/weather/"
done
cp "$ROOT/tests/fixtures/weather/SOURCES.md" "$APP/Contents/Resources/data/weather/SOURCES.md"
cp -R "$ROOT/tests/fixtures/weather/raw" "$APP/Contents/Resources/data/weather/raw"
cp "$ROOT/tests/fixtures/phase3/overpass_chicago.json" "$APP/Contents/Resources/data/fixtures/phase3/"
cp "$ROOT/tests/fixtures/phase3/terrain/"*.png "$APP/Contents/Resources/data/fixtures/phase3/terrain/"

cp "$ROOT/NOTICE.md" "$APP/Contents/Resources/NOTICE.md" 2>/dev/null || true

# Info.plist
cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key><string>en</string>
    <key>CFBundleExecutable</key><string>SkiesAbove</string>
    <key>CFBundleIconFile</key><string>AppIcon</string>
    <key>CFBundleIdentifier</key><string>com.alejandrodelvillar.skiesabove</string>
    <key>CFBundleInfoDictionaryVersion</key><string>6.0</string>
    <key>CFBundleName</key><string>Skies Above</string>
    <key>CFBundleDisplayName</key><string>Skies Above</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleShortVersionString</key><string>${VERSION}</string>
    <key>CFBundleVersion</key><string>${VERSION}</string>
    <key>LSMinimumSystemVersion</key><string>13.0</string>
    <key>LSApplicationCategoryType</key><string>public.app-category.education</string>
    <key>NSHighResolutionCapable</key><true/>
    <key>NSSupportsAutomaticGraphicsSwitching</key><true/>
    <key>NSHumanReadableCopyright</key><string>Skies Above — topocentric sky viewer. Data: OpenStreetMap contributors (ODbL), NASA/JPL, HYG/Stellarium catalogue, NGC/IC.</string>
</dict>
</plist>
PLIST

echo "== ad-hoc codesign"
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict --verbose=1 "$APP"

echo "== staging DMG"
mkdir -p "$BUILD/dmg-root"
cp -R "$APP" "$BUILD/dmg-root/SkiesAbove.app"
ln -s /Applications "$BUILD/dmg-root/Applications"
rm -f "$DMG"
hdiutil create -volname "Skies Above $VERSION" -srcfolder "$BUILD/dmg-root" -ov -format UDZO -fs HFS+ "$DMG" >/dev/null
hdiutil verify "$DMG" >/dev/null && echo "dmg verify ok"

echo "== sizes"
du -sh "$APP" "$APP/Contents/MacOS/SkiesAbove-bin" "$APP/Contents/Resources/data" "$DMG"
shasum -a 256 "$DMG"
