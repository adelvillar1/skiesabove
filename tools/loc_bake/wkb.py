"""Minimal WKB (OGC well-known binary) reader for Polygon / MultiPolygon.

Stdlib only. Returns a list of polygons; each polygon is a list of rings
(outer ring first, then holes); each ring is a list of (lon, lat) float pairs
without the repeated closing point (same convention as Overpass `out geom`).
"""
import struct


def _read_ring(buf, off):
    n = struct.unpack_from("<I", buf, off)[0]
    off += 4
    pts = []
    for _ in range(n):
        x, y = struct.unpack_from("<dd", buf, off)
        off += 16
        pts.append((x, y))
    return pts, off


def _read_polygon(buf, off):
    nrings = struct.unpack_from("<I", buf, off)[0]
    off += 4
    rings = []
    for _ in range(nrings):
        r, off = _read_ring(buf, off)
        if len(r) > 1 and r[0] == r[-1]:
            r = r[:-1]
        rings.append(r)
    return rings, off


def parse(wkb):
    """bytes -> list of polygons (each a list of rings of (x, y))."""
    if isinstance(wkb, str):
        wkb = bytes.fromhex(wkb)
    if wkb is None or len(wkb) < 9:
        return []
    bo = wkb[0]
    endian = "<" if bo == 1 else ">"
    gtype = struct.unpack_from(endian + "I", wkb, 1)[0]
    off = 5
    base = gtype % 1000
    is_ewkb = gtype & 0x80000000 or gtype & 0x40000000
    if is_ewkb:  # EWKB flags carry extra srid bytes
        if gtype & 0x20000000:
            off += 4
        if gtype & 0x80000000:
            off += 4
        gtype = gtype & 0xFF
        base = gtype
    if base == 3:  # Polygon
        rings, off = _read_polygon(wkb, off)
        return [rings]
    if base == 6:  # MultiPolygon
        n = struct.unpack_from(endian + "I", wkb, off)[0]
        off += 4
        polys = []
        for _ in range(n):
            bo2 = wkb[off]
            g2 = struct.unpack_from(("<" if bo2 == 1 else ">") + "I", wkb, off + 1)[0] & 0xFF
            off += 5
            assert g2 == 3, "expected polygon child in multipolygon, got %d" % g2
            rings, off = _read_polygon(wkb, off)
            polys.append(rings)
        return polys
    raise ValueError("unsupported WKB geometry type %d" % base)
