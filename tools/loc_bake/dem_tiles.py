#!/usr/bin/env python3
"""z14 terrarium DEM tiles for the four sites (stdlib only, no deps).

Tiles: `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png`
(Slippy XYZ, z14; terrarium encoding `elevation_m = (R*256 + G + B/256) - 32768`).

Two modes:
  python3 dem_tiles.py                      # census: HEAD every tile covering the
                                            # +-2.5 km DEM square, download the centre
                                            # tile to verify the PNG header; writes
                                            # raw/<site>/dem_tiles.json
  python3 dem_tiles.py download chicago_res chicago_ind
                                            # download the full tile set into
                                            # tests/fixtures/dem/<site>/<z>_<x>_<y>.png
                                            # (committed fixtures), decode every tile
                                            # and print centre elevation + relief

The committed Chicago (12 tiles) and Golden (16 tiles) fixtures came from the
same dataset; their count/bytes match the census exactly. Decoding here is a
pure-stdlib PNG reader (8-bit RGB/RGBA, filters 0..4) so the base/relief check
runs without Pillow/rasterio.
"""
import json
import math
import os
import struct
import sys
import time
import urllib.request
import zlib

import sites

USER_AGENT = "skiesabove-loc-bake/0.1 (offline fixture bake)"


def deg2num(lat, lon, z):
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    lat_r = math.radians(lat)
    y = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    return x, y


def num2deg(x, y, z):
    n = 2 ** z
    lon = x / n * 360.0 - 180.0
    lat_r = math.atan(math.sinh(math.pi * (1.0 - 2.0 * y / n)))
    return math.degrees(lat_r), lon


def tile_set(lat, lon, half_m, z=14):
    dlat = half_m / sites.M_PER_DEG_LAT
    dlon = half_m / sites.metres_per_deg_lon(lat)
    x0, y0 = deg2num(lat + dlat, lon - dlon, z)   # NW
    x1, y1 = deg2num(lat - dlat, lon + dlon, z)   # SE
    xs = range(int(math.floor(x0)), int(math.floor(x1)) + 1)
    ys = range(int(math.floor(y0)), int(math.floor(y1)) + 1)
    return [(x, y) for y in ys for x in xs]


def head(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, int(r.headers.get("Content-Length", 0))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def png_size(raw):
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", raw[16:24])
    return w, h


# ---------------------------------------------------------------- PNG decode --
def decode_png_rgb(raw):
    """Minimal PNG reader -> (w, h, bpp, row-major bytes) for 8-bit RGB/RGBA."""
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    at = 8
    w = h = depth = ctype = None
    idat = bytearray()
    while at < len(raw):
        (ln,) = struct.unpack(">I", raw[at:at + 4])
        typ = raw[at + 4:at + 8]
        data = raw[at + 8:at + 8 + ln]
        at += 12 + ln
        if typ == b"IHDR":
            w, h, depth, ctype, comp, filt, inter = struct.unpack(">IIBBBBB", data)
            assert depth == 8 and ctype in (2, 6) and inter == 0, (depth, ctype, inter)
        elif typ == b"IDAT":
            idat += data
        elif typ == b"IEND":
            break
    bpp = 3 if ctype == 2 else 4
    stride = w * bpp
    buf = zlib.decompress(bytes(idat))
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        f = buf[pos]
        pos += 1
        line = bytearray(buf[pos:pos + stride])
        pos += stride
        if f == 1:      # Sub
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif f == 2:    # Up
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:    # Average
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:    # Paeth
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return w, h, bpp, out


def terrarium_elev(raw):
    """Decode a terrarium tile -> (w, h, rows of heights in metres)."""
    w, h, bpp, px = decode_png_rgb(raw)
    rows = []
    for y in range(h):
        base = y * w * bpp
        row = []
        for x in range(w):
            i = base + x * bpp
            row.append((px[i] * 256.0 + px[i + 1] + px[i + 2] / 256.0) - 32768.0)
        rows.append(row)
    return w, h, rows


# ------------------------------------------------------------ decode report --
def decode_region(site, tiles):
    """Decode tiles of a site, sample the +-2.5 km square, return stats."""
    c = sites.SITES[site]
    half = sites.HALF_EXTENT_M
    z = sites.DEM_ZOOM
    samples = []
    centre = None
    for (x, y, raw) in tiles:
        w, h, rows = terrarium_elev(raw)
        lat_n, lon_w = num2deg(x, y, z)          # NW corner
        lat_s, lon_e = num2deg(x + 1, y + 1, z)  # SE corner
        kx = sites.metres_per_deg_lon(c["lat"])
        n = 48
        for j in range(n):
            la = lat_n + (lat_s - lat_n) * (j + 0.5) / n
            dz = (c["lat"] - la) * sites.M_PER_DEG_LAT
            if abs(dz) > half:
                continue
            for i in range(n):
                lo = lon_w + (lon_e - lon_w) * (i + 0.5) / n
                dx = (lo - c["lon"]) * kx
                if abs(dx) > half:
                    continue
                px = (lo - lon_w) / (lon_e - lon_w) * w
                py = (lat_n - la) / (lat_n - lat_s) * h
                samples.append(rows[min(h - 1, int(py))][min(w - 1, int(px))])
        pcx, pcy = deg2num(c["lat"], c["lon"], z)
        if math.floor(pcx) == x and math.floor(pcy) == y:
            fx = int((pcx - x) * w)
            fy = int((pcy - y) * h)
            centre = rows[min(h - 1, fy)][min(w - 1, fx)]
    return {
        "samples": len(samples),
        "centre_m": round(centre, 2) if centre is not None else None,
        "min_m": round(min(samples), 2) if samples else None,
        "max_m": round(max(samples), 2) if samples else None,
        "relief_m": round(max(samples) - min(samples), 2) if samples else None,
    }


def main():
    args = sys.argv[1:]
    mode = "download" if args and args[0] == "download" else "census"
    only = args[1:] if mode == "download" else args
    if mode == "census":
        report = {}
        for site, c in sites.SITES.items():
            ts = tile_set(c["lat"], c["lon"], sites.HALF_EXTENT_M, sites.DEM_ZOOM)
            t0 = time.time()
            tiles = []
            total = 0
            for (x, y) in ts:
                url = sites.TERRARIUM.format(z=sites.DEM_ZOOM, x=x, y=y)
                try:
                    st, size = head(url)
                except Exception as ex:  # noqa: BLE001
                    st, size = str(ex), 0
                tiles.append({"name": "%d_%d_%d.png" % (sites.DEM_ZOOM, x, y), "x": x, "y": y, "url": url,
                              "status": st, "bytes": size})
                total += size
            cx, cy = tiles[len(tiles) // 2]["x"], tiles[len(tiles) // 2]["y"]
            raw = get(sites.TERRARIUM.format(z=sites.DEM_ZOOM, x=cx, y=cy))
            w, h = png_size(raw)
            rec = {"site": site, "zoom": sites.DEM_ZOOM, "half_extent_m": sites.HALF_EXTENT_M,
                   "count": len(ts), "bytes": total,
                   "x_range": [min(t["x"] for t in tiles), max(t["x"] for t in tiles)],
                   "y_range": [min(t["y"] for t in tiles), max(t["y"] for t in tiles)],
                   "tiles": tiles, "head_seconds": round(time.time() - t0, 2),
                   "decode_check": {"tile": tiles[len(tiles) // 2]["name"], "png_px": [w, h], "bytes": len(raw),
                                    "ok": len(raw) == tiles[len(tiles) // 2]["bytes"]},
                   "all_ok": all(t["status"] == 200 for t in tiles)}
            json.dump(rec, open(os.path.join(sites.raw_dir(site), "dem_tiles.json"), "w"), indent=1)
            report[site] = {k: rec[k] for k in ("zoom", "count", "bytes", "x_range", "y_range", "all_ok", "decode_check")}
            print("%s: %d tiles, %d B (%.1f KB), x=%s y=%s ok=%s decode=%s" % (
                site, rec["count"], total, total / 1024.0, rec["x_range"], rec["y_range"], rec["all_ok"],
                rec["decode_check"]["png_px"]), flush=True)
        json.dump(report, open(os.path.join(sites.validation_dir(), "dem_tiles_report.json"), "w"), indent=1)
        return

    # download mode: write tiles into tests/fixtures/dem/<site>/ and decode them
    for site in (only or list(sites.SITES)):
        c = sites.SITES[site]
        ts = tile_set(c["lat"], c["lon"], sites.HALF_EXTENT_M, sites.DEM_ZOOM)
        outdir = os.path.join(sites.DEM_OUT, site)
        os.makedirs(outdir, exist_ok=True)
        loaded = []
        total = 0
        recs = []
        for (x, y) in ts:
            url = sites.TERRARIUM.format(z=sites.DEM_ZOOM, x=x, y=y)
            raw = get(url)
            name = "%d_%d_%d.png" % (sites.DEM_ZOOM, x, y)
            path = os.path.join(outdir, name)
            with open(path, "wb") as f:
                f.write(raw)
            total += len(raw)
            recs.append({"name": name, "x": x, "y": y, "url": url, "status": 200, "bytes": len(raw)})
            loaded.append((x, y, raw))
        dec = decode_region(site, loaded)
        rec = {"site": site, "zoom": sites.DEM_ZOOM, "half_extent_m": sites.HALF_EXTENT_M,
               "count": len(ts), "bytes": total,
               "x_range": [min(x for x, _ in ts), max(x for x, _ in ts)],
               "y_range": [min(y for _, y in ts), max(y for _, y in ts)],
               "tiles": recs, "out_dir": os.path.relpath(outdir, sites.ROOT),
               "decode": dec, "all_ok": True}
        json.dump(rec, open(os.path.join(sites.raw_dir(site), "dem_tiles.json"), "w"), indent=1)
        print("%s: %d tiles, %d B -> %s; centre %.2f m, min %.2f, max %.2f, relief %.2f m (%d samples)" % (
            site, rec["count"], total, rec["out_dir"], dec["centre_m"], dec["min_m"], dec["max_m"],
            dec["relief_m"], dec["samples"]), flush=True)


if __name__ == "__main__":
    main()
