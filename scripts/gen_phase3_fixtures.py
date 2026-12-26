#!/usr/bin/env python3
"""Generate deterministic Phase-3 offline fixtures for the Skies Above app.

Run from the repo root:

    python3 scripts/gen_phase3_fixtures.py

Python 3 standard library only, no network access, deterministic output.
Writes:

    tests/fixtures/phase3/overpass_chicago.json
    tests/fixtures/phase3/terrain/<z>_<x>_<y>.png

The Overpass body is **synthesized** in the exact `out tags geom` shape of
the Overpass API for a 350 m window around Chicago (41.8781, -87.6298): it is
not a live capture. The terrarium PNG tiles are synthetic 256x256 RGB tiles
covering the same radius at zoom 10 with a clear hill to the north-northwest
and a smaller rise north-northeast so the real-horizon curtain is visibly
distinct from the illustrative ridge. Provenance and hashes are recorded in
tests/fixtures/phase3/NOTES.md.
"""
import hashlib
import json
import math
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tests", "fixtures", "phase3")
TERRAIN_OUT = os.path.join(OUT, "terrain")

LAT0 = 41.8781
LON0 = -87.6298
OSM_RADIUS_M = 350.0
TERRAIN_RADIUS_M = 35000.0
TERRAIN_ZOOM = 10
METRES_PER_DEGREE = 111320.0

# ---------------------------------------------------------------- png encoder


def png_chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def encode_rgb_png(w, h, rows):
    """8-bit RGB, filter 0 on every row (rows: list of bytes of length w*3)."""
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


# ---------------------------------------------------------------- mercator


def lon_to_tile_x(lon, z):
    return (lon + 180.0) / 360.0 * (2 ** z)


def lat_to_tile_y(lat, z):
    r = math.radians(lat)
    return (1.0 - math.log(math.tan(r) + 1.0 / math.cos(r)) / math.pi) / 2.0 * (2 ** z)


def tile_lon(px, z):
    return (px / (2 ** z * 256.0)) * 360.0 - 180.0


def tile_lat(py, z):
    n = math.pi * (1.0 - 2.0 * py / (2 ** z * 256.0))
    return math.degrees(math.atan(math.sinh(n)))


def bbox_of_radius(lat_deg, lon_deg, radius_m):
    half_lat = radius_m / METRES_PER_DEGREE
    m_per_deg_lon = METRES_PER_DEGREE * max(0.15, math.cos(math.radians(lat_deg)))
    half_lon = radius_m / m_per_deg_lon
    return (lat_deg - half_lat, lon_deg - half_lon, lat_deg + half_lat, lon_deg + half_lon)


def covering_tiles(lat_deg, lon_deg, radius_m, z):
    min_lat, min_lon, max_lat, max_lon = bbox_of_radius(lat_deg, lon_deg, radius_m)
    x0 = math.floor(lon_to_tile_x(min_lon, z))
    x1 = math.floor(lon_to_tile_x(max_lon, z))
    y0 = math.floor(lat_to_tile_y(max_lat, z))
    y1 = math.floor(lat_to_tile_y(min_lat, z))
    out = []
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            out.append((z, x, y))
    return out


# ---------------------------------------------------------------- overpass body


def closed_ring(lat_c, lon_c, half_lat, half_lon):
    """Closed rectangular `out geom` ring (closing point repeated)."""
    pts = [
        (lat_c - half_lat, lon_c - half_lon),
        (lat_c - half_lat, lon_c + half_lon),
        (lat_c + half_lat, lon_c + half_lon),
        (lat_c + half_lat, lon_c - half_lon),
        (lat_c - half_lat, lon_c - half_lon),
    ]
    return [{"lat": round(la, 7), "lon": round(lo, 7)} for la, lo in pts]


def line(points):
    return [{"lat": round(la, 7), "lon": round(lo, 7)} for la, lo in points]


def overpass_body():
    elements = [
        {
            "type": "way",
            "id": 1001001,
            "tags": {
                "building": "yes",
                "height": "60",
                "name": "Synthetic Tower A",
            },
            "geometry": closed_ring(41.8796, -87.6305, 0.00018, 0.00024),
        },
        {
            "type": "way",
            "id": 1001002,
            "tags": {
                "building": "office",
                "building:levels": "10",
                "name": "Synthetic Offices B",
            },
            "geometry": closed_ring(41.8792, -87.6280, 0.00014, 0.00018),
        },
        {
            "type": "way",
            "id": 1001003,
            "tags": {
                "building": "commercial",
                "height": "96 m",
                "building:levels": "24",
                "name": "Synthetic Tower C",
            },
            "geometry": closed_ring(41.8803, -87.6290, 0.00022, 0.00030),
        },
        {
            "type": "way",
            "id": 1001004,
            "tags": {
                "building": "garage",
                "name": "Synthetic Garage D",
            },
            # Small garage footprint 100 m north-west (11.7 x 8.9 m): the old
            # 27 x 25 m shed at 305 m read as a pale featureless horizon slab
            # under the web's 35..520 m fade (58% haze on a 3.5 m wall).
            "geometry": closed_ring(41.8790, -87.6306, 0.00004, 0.00007),
        },
        {
            "type": "way",
            "id": 1001005,
            "tags": {
                "building": "apartments",
                "height": "24.5",
                "name": "Synthetic Flats E",
            },
            "geometry": closed_ring(41.8779, -87.6288, 0.00013, 0.00017),
        },
        {
            "type": "way",
            "id": 1001006,
            "tags": {
                "building": "church",
                "name": "Synthetic Church F",
            },
            "geometry": closed_ring(41.8805, -87.6260, 0.00015, 0.00020),
        },
        {
            "type": "way",
            "id": 1001007,
            "tags": {
                "building": "house",
                "height": "6.4",
                "name": "Synthetic House G",
            },
            # Near street-front building 23-29 m north-east of the observer
            # (11 x 6 m footprint, 6.4 m = two 3.2 m storeys tall, 3-4 bays
            # wide): the fixture had no foreground caster, so the directional
            # sun shadow (Wave 6b.2) landed only on the horizon rows behind the
            # towers. Its morning shadow falls west across the visible
            # foreground ground, its afternoon shadow east, giving the day
            # ground pass a readable cast shadow for the shadow evidence
            # capture. Size picked on the facade grid (BAY_M/FLOOR_M 3.2 m) so
            # the window rows read as a proper two-storey building.
            "geometry": closed_ring(41.878334, -87.629601, 0.0000270, 0.0000664),
        },
        {
            "type": "way",
            "id": 2002001,
            "tags": {
                "highway": "residential",
                "name": "Synthetic North Road",
            },
            # Runs north through the observer's block (x -33..+33 m, was
            # 33..116 m west: only a 1-px wedge at the frame's left edge) so
            # the default north-looking view shows the ribbon crossing the ground.
            "geometry": line([
                (41.8775, -87.6302),
                (41.8805, -87.6299),
                (41.8840, -87.6294),
            ]),
        },
        {
            "type": "way",
            "id": 2002002,
            "tags": {
                "highway": "tertiary",
                "name": "Synthetic Cross Street",
            },
            # ~36 m north of the eye (was 211 m: 8 m wide subtended 0.3 px in
            # the default view, invisible without MSAA).
            "geometry": line([
                (41.87842, -87.6340),
                (41.87842, -87.6295),
                (41.87842, -87.6220),
            ]),
        },
    ]
    return {
        "version": 0.6,
        "generator": "skiesabove-blood synthetic fixture (Overpass out tags geom shape)",
        "osm3s": {
            "timestamp_osm_base": "2026-12-25T00:00:00Z",
            "copyright": "Synthetic test fixture; not derived from OpenStreetMap data",
        },
        "elements": elements,
    }


# ---------------------------------------------------------------- terrain tiles


def elevation_at(lat, lon):
    """Synthetic smooth ground elevation in metres (deterministic)."""
    e = 180.0
    # Main hill north-northwest of the observer (~6.4 deg from the eye).
    e += 1400.0 * math.exp(
        -(
            ((lat - 41.980) / 0.030) ** 2
            + ((lon - (-87.690)) / 0.032) ** 2
        )
        / 2.0
    )
    # Secondary hill north-northeast (~2.9 deg).
    e += 900.0 * math.exp(
        -(
            ((lat - 42.020) / 0.032) ** 2
            + ((lon - (-87.540)) / 0.035) ** 2
        )
        / 2.0
    )
    # Low western rise.
    e += 400.0 * math.exp(
        -(
            ((lat - 41.900) / 0.040) ** 2
            + ((lon - (-87.960)) / 0.045) ** 2
        )
        / 2.0
    )
    return e


def terrarium_rgb(elev_m):
    v = int(round(elev_m)) + 32768
    if v < 0:
        v = 0
    if v > 65535:
        v = 65535
    return ((v >> 8) & 0xFF, v & 0xFF, 0)


def terrain_tile_png(z, x, y):
    w = 256
    h = 256
    rows = []
    for py in range(h):
        row = bytearray()
        gpy = y * h + py
        lat = tile_lat(gpy + 0.5, z)
        for px in range(w):
            gpx = x * w + px
            lon = tile_lon(gpx + 0.5, z)
            r, g, b = terrarium_rgb(elevation_at(lat, lon))
            row.append(r)
            row.append(g)
            row.append(b)
        rows.append(bytes(row))
    return encode_rgb_png(w, h, rows)


# ---------------------------------------------------------------- main


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main():
    os.makedirs(TERRAIN_OUT, exist_ok=True)
    written = []

    body = json.dumps(overpass_body(), indent=2) + "\n"
    opath = os.path.join(OUT, "overpass_chicago.json")
    with open(opath, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    written.append(opath)

    for z, x, y in covering_tiles(LAT0, LON0, TERRAIN_RADIUS_M, TERRAIN_ZOOM):
        data = terrain_tile_png(z, x, y)
        tpath = os.path.join(TERRAIN_OUT, "%d_%d_%d.png" % (z, x, y))
        with open(tpath, "wb") as fh:
            fh.write(data)
        written.append(tpath)

    print("wrote %d fixtures under %s" % (len(written), OUT))
    for path in written:
        print(
            "%s  %d bytes  sha256 %s"
            % (os.path.relpath(path, ROOT), os.path.getsize(path), sha256_file(path))
        )


if __name__ == "__main__":
    main()
