#!/bin/sh
# Wave 16 A.11 — first-frame startup gate measurement.
#
# Usage: scripts/first_frame.sh [<site> [<n>]]     (run from the repo root)
#   site default chicago_res, n default 10 cold launches.
#
# Launches the release binary `n` times in headless capture mode (one fresh
# process per launch, offline, OSM layer on) against ONE store dir, so the
# shader pipeline archive (`<store>/shaders.archive`, Wave 16 A.11) is built
# once by a warmup launch and is present for all `n` measured launches
# (steady-state). The archive-cold sample (empty store, shader archive built
# from scratch) is measured separately and printed as `archive_cold_ms`.
# Reads the `sky.app: first_frame_ms=<ms>` line printed by capture_once
# (main entry -> first completed frame) and prints every sample, p50, p95,
# max and the host load1 at start/end. Gate (soft here, reported):
# p95 <= 1200 ms, load1 < 3.
#
# Env: APP=<release binary> (default: builds via `blood build` when unset).
set -u
SITE="${1:-chicago_res}"
N="${2:-10}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
if [ -z "${APP:-}" ]; then
  APP="$ROOT/dist_build/skyapp_ff"
  mkdir -p "$(dirname "$APP")"
  blood build sky.app.main -o "$APP" --release >/dev/null 2>&1 || { echo "first_frame: build failed"; exit 2; }
fi
TMP="${TMPDIR:-/tmp}/sky_ff_$$"
mkdir -p "$TMP"
STORE="$TMP/store"
mkdir -p "$STORE"
run_launch() { # <store> <png> -> prints first_frame_ms to stdout
  SKY_OFFLINE=1 SKY_STORE_DIR="$1" SKY_SITE="$SITE" SKY_LAYERS=osm \
    SKY_CAPTURE_PNG="$2" "$APP" 2>&1 \
    | sed -n 's/.*first_frame_ms=\([0-9.]*\).*/\1/p' | head -1
}
# Warmup launch builds the shader archive in $STORE (not measured).
WARM="$(run_launch "$STORE" "$TMP/warm.png")"
ARCH_BYTES="$(wc -c < "$STORE/shaders.archive" 2>/dev/null | tr -d ' ')"
[ -n "$ARCH_BYTES" ] || ARCH_BYTES=0
echo "first_frame archive warmup_ms=$WARM archive_bytes=$ARCH_BYTES"
LOAD0="$(sysctl -n vm.loadavg 2>/dev/null | awk '{print $2}')"
FILE="$TMP/samples.txt"
: > "$FILE"
i=1
while [ "$i" -le "$N" ]; do
  MS="$(run_launch "$STORE" "$TMP/f_$i.png")"
  if [ -z "$MS" ]; then echo "first_frame: launch $i printed no first_frame_ms"; exit 1; fi
  echo "first_frame sample=$i ms=$MS"
  echo "$MS" >> "$FILE"
  i=$((i + 1))
done
LOAD1="$(sysctl -n vm.loadavg 2>/dev/null | awk '{print $2}')"
SORTED="$TMP/sorted.txt"
sort -n "$FILE" > "$SORTED"
P50_IDX=$(( (N * 50 + 99) / 100 )); [ "$P50_IDX" -lt 1 ] && P50_IDX=1
P95_IDX=$(( (N * 95 + 99) / 100 )); [ "$P95_IDX" -lt 1 ] && P95_IDX=1
P50="$(sed -n "${P50_IDX}p" "$SORTED")"
P95="$(sed -n "${P95_IDX}p" "$SORTED")"
MAX="$(tail -1 "$SORTED")"
# Archive-cold sample: brand-new store, no shaders.archive (reported
# separately — not part of the steady-state gate).
COLD_STORE="$TMP/store_cold"
mkdir -p "$COLD_STORE"
COLD="$(run_launch "$COLD_STORE" "$TMP/cold.png")"
COLD_BYTES="$(wc -c < "$COLD_STORE/shaders.archive" 2>/dev/null | tr -d ' ')"
[ -n "$COLD_BYTES" ] || COLD_BYTES=0
echo "first_frame site=$SITE n=$N p50_ms=$P50 p95_ms=$P95 max_ms=$MAX load1_start=$LOAD0 load1_end=$LOAD1 archive_bytes=$ARCH_BYTES archive_cold_ms=$COLD archive_cold_bytes=$COLD_BYTES"
rm -rf "$TMP"
