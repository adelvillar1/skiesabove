#!/usr/bin/env python3
"""Generate deterministic Phase-5 synthetic OSM-style map tile fixtures.

Run from the repo root:

    python3 scripts/gen_phase5_fixtures.py

Python 3 standard library only, no network access, deterministic output.
Writes 256x256 8-bit RGB PNGs to:

    tests/fixtures/phase5/tiles/<z>/<x>/<y>.png

Tile set (Chicago 41.8781, -87.6298):

  z=13  x in {2101, 2102}   y in {3043, 3044, 3045}   (2x3 = 6 tiles)
  z=12  x in {1050, 1051}   y in {1521, 1522, 1523}   (2x3 = 6 tiles)

These are **synthetic** tiles, not downloaded OSM tiles: they are generated
street-grid / land patches aligned on global world-pixel coordinates so
adjacent tiles line up, with a per-tile coordinate label ("z/x/y") and
per-block colour hashes so every tile is visibly distinct. The georeference
of any pixel is known exactly from the Web Mercator tile address (see
tests/fixtures/phase5/NOTES.md). Provenance and sha256 hashes are recorded
there.
"""
import hashlib
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tests", "fixtures", "phase5", "tiles")
TILE = 256

TESTS = {
    13: ([2101, 2102], [3043, 3044, 3045]),
    12: ([1050, 1051], [1521, 1522, 1523]),
}

# ---------------------------------------------------------------- png encoder


def png_chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def encode_rgb_png(w, h, rows):
    raw = bytearray()
    for row in rows:
        raw.append(0)
        raw += row
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + png_chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------- 5x7 font

FONT = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "/": ["00001", "00001", "00010", "00100", "01000", "10000", "10000"],
}


def h32(*parts):
    """Deterministic non-cryptographic 32-bit hash (FNV-1a over packed ints)."""
    h = 2166136261
    for p in parts:
        for shift in (0, 8, 16, 24):
            h ^= (p >> shift) & 0xFF
            h = (h * 16777619) & 0xFFFFFFFF
    return h


LAND = [
    (198, 208, 176),
    (190, 202, 166),
    (206, 199, 173),
    (184, 197, 176),
    (212, 206, 184),
    (173, 187, 163),
]
WATER = (152, 180, 198)
PARK = (171, 199, 155)
BUILDING = [(152, 148, 142), (170, 162, 152), (142, 140, 138)]
MAJOR_ROAD = (214, 212, 204)
MINOR_ROAD = (204, 202, 194)
ROAD_EDGE = (176, 174, 166)
LABEL_BG = (20, 24, 32)
LABEL_FG = (240, 232, 208)
BORDER = (120, 124, 130)


def block_color(z, bx, by):
    h = h32(z, bx, by, 17)
    if h % 13 == 0:
        return WATER
    if h % 7 == 0:
        return PARK
    return LAND[h % len(LAND)]


def tile_rows(z, x, y):
    "Return list of 256 rows of 256*3 bytes."
    rows = []
    for py in range(TILE):
        gy = y * TILE + py
        row = bytearray()
        for px in range(TILE):
            gx = x * TILE + px
            bx, by = gx // 32, gy // 32
            lx, ly = gx % 32, gy % 32
            col = block_color(z, bx, by)
            # Buildings: 0..2 deterministic rectangles inside the 32 px block.
            if col is not WATER and col is not PARK:
                bh = h32(z, bx, by, 29)
                for k in range(bh % 3):
                    rx = 4 + ((bh >> (k * 4 + 2)) & 15)
                    ry = 4 + ((bh >> (k * 4 + 9)) & 15)
                    rw = 6 + ((bh >> (k * 3 + 1)) & 7)
                    rh = 5 + ((bh >> (k * 3 + 12)) & 6)
                    if rx <= lx < rx + rw and ry <= ly < ry + rh:
                        col = BUILDING[(bh + k) % len(BUILDING)]
                        break
            # Roads aligned on global pixel coordinates so tiles meet cleanly.
            mx, my = gx % 128, gy % 128
            mnx, mny = gx % 32, gy % 32
            if mx < 5 or my < 5:
                col = ROAD_EDGE if (mx in (0, 4) or my in (0, 4)) else MAJOR_ROAD
            elif mnx < 2 or mny < 2:
                col = MINOR_ROAD
            row += bytes(col)
        rows.append(row)

    # Coordinate label "z/x/y" near the top-left corner (5x7 glyphs, 1x).
    label = "%d/%d/%d" % (z, x, y)
    lx, ly = 6, 6
    w = len(label) * 6 + 4
    h = 7 + 4
    for yy in range(ly, ly + h):
        for xx in range(lx, lx + w):
            o = xx * 3
            rows[yy][o:o + 3] = bytes(LABEL_BG)
    cx = lx + 2
    for ch in label:
        glyph = FONT[ch]
        for gy_, line in enumerate(glyph):
            for gx_, bit in enumerate(line):
                if bit == "1":
                    o = (cx + gx_) * 3
                    yy = ly + 2 + gy_
                    rows[yy][o:o + 3] = bytes(LABEL_FG)
        cx += 6

    # 1 px border in a mid grey so tile boundaries are visible on the map.
    for xx in range(TILE):
        o = xx * 3
        rows[0][o:o + 3] = bytes(BORDER)
        rows[TILE - 1][o:o + 3] = bytes(BORDER)
    for yy in range(TILE):
        rows[yy][0:3] = bytes(BORDER)
        rows[yy][(TILE - 1) * 3:(TILE - 1) * 3 + 3] = bytes(BORDER)
    return rows


def main():
    total = 0
    for z in sorted(TESTS):
        xs, ys = TESTS[z]
        for x in xs:
            for y in ys:
                path = os.path.join(OUT, str(z), str(x), "%d.png" % y)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                data = encode_rgb_png(TILE, TILE, tile_rows(z, x, y))
                with open(path, "wb") as fh:
                    fh.write(data)
                total += 1
                print("%s  %d B  sha256=%s" % (
                    os.path.relpath(path, ROOT), len(data),
                    hashlib.sha256(data).hexdigest()))
    print("wrote %d tiles" % total)


if __name__ == "__main__":
    main()
