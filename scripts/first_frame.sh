#!/bin/sh
# Wave 16 A.11 — first-frame startup gate measurement.
#
# Usage: scripts/first_frame.sh [<site> [<n>]]     (run from the repo root)
#   site default chicago_res, n default 10 cold launches.
#
# Launches the release binary `n` times in headless capture mode (one fresh
# process per launch, fresh scratch store, offline, OSM layer on), reads the
# `sky.app: first_frame_ms=<ms>` line printed by capture_once (main entry ->
# first completed frame) and prints every sample, p50, p95, max and the host
# load1 at start/end. Gate (soft here, reported): p95 <= 1200 ms, load1 < 3.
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
LOAD0="$(sysctl -n vm.loadavg 2>/dev/null | awk '{print $2}')"
FILE="$TMP/samples.txt"
: > "$FILE"
i=1
while [ "$i" -le "$N" ]; do
  OUT="$(SKY_OFFLINE=1 SKY_STORE_DIR="$(mktemp -d "$TMP/store.XXXXXX")" SKY_SITE="$SITE" SKY_LAYERS=osm \
        SKY_CAPTURE_PNG="$TMP/f_$i.png" "$APP" 2>&1)"
  MS="$(printf '%s\n' "$OUT" | sed -n 's/.*first_frame_ms=\([0-9.]*\).*/\1/p' | head -1)"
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
echo "first_frame site=$SITE n=$N p50_ms=$P50 p95_ms=$P95 max_ms=$MAX load1_start=$LOAD0 load1_end=$LOAD1"
rm -rf "$TMP"
