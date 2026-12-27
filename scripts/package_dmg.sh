#!/usr/bin/env bash
# Package Skies Above (Blood native macOS app) as SkiesAbove.app + SkiesAbove-<ver>.dmg
#
# Usage: scripts/package_dmg.sh [version]
#   version defaults to 1.0.0
#
# Outputs: build/package/SkiesAbove.app, dist/SkiesAbove-<version>.dmg
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-1.0.0}"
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
cp -R "$ROOT/data/gpu" "$APP/Contents/Resources/data/gpu"
cp -R "$ROOT/data/art" "$APP/Contents/Resources/data/art"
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
