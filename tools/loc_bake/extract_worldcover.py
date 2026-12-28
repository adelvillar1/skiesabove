#!/usr/bin/env python3
"""ESA WorldCover 10 m class fractions per 250 m cell (CC BY 4.0).

Dev-only dependency: rasterio + numpy (run via
`uv run --with rasterio python extract_worldcover.py`). The WorldCover tiles are
public Cloud-Optimized GeoTIFFs on S3; rasterio/GDAL `/vsicurl` reads only the
byte ranges for the site window (no full 80 MB tile download).

For each site: read the +-2.5 km DEM-area square from the 3-degree tile that
covers it (N39W090 for the three Chicago sites, N39W108 for Golden), then count
class pixels per 250 m cell and map WorldCover classes to the veg_density.json
class_fracs keys:
    tree  = 10 (tree cover) + 95 (mangrove)
    shrub = 20 (shrubland)
    grass = 30 (grassland) + 40 (cropland) + 90 (herbaceous wetland) + 100 (moss)
    water = 80 (permanent water)
    built = 50 (built-up)
    bare  = 60 (bare/sparse) + 70 (snow/ice)
Writes raw/<site>/worldcover_cells.json.
"""
import json
import os
import sys
import time

import sites

WC_TO_KEY = {10: "tree", 20: "shrub", 30: "grass", 40: "grass", 50: "built",
             60: "bare", 70: "bare", 80: "water", 90: "grass", 95: "tree", 100: "grass"}
KEYS = ["tree", "shrub", "grass", "water", "built", "bare"]


def main():
    import numpy as np
    import rasterio
    from rasterio.windows import from_bounds

    only = sys.argv[1:] or list(sites.SITES)
    for site in only:
        c = sites.SITES[site]
        tile = sites.ESA_TILES[site]
        url = sites.ESA_BASE + tile
        s, w, n, e = sites.site_bbox_lonlat(site, sites.HALF_EXTENT_M)
        t0 = time.time()
        with rasterio.open(url) as src:
            win = from_bounds(w, s, e, n, src.transform)
            arr = src.read(1, window=win)
            transform = src.window_transform(win)
        t_read = time.time() - t0
        h, wd = arr.shape
        kx = sites.metres_per_deg_lon(c["lat"])
        cells = []
        totals = {k: 0 for k in KEYS}
        other = {}
        for iz in range(sites.NZ):
            z_lo = -sites.HALF_EXTENT_M + iz * sites.CELL_M
            z_hi = z_lo + sites.CELL_M
            lat_n = c["lat"] - z_lo / sites.M_PER_DEG_LAT
            lat_s = c["lat"] - z_hi / sites.M_PER_DEG_LAT
            for ix in range(sites.NX):
                x_lo = -sites.HALF_EXTENT_M + ix * sites.CELL_M
                x_hi = x_lo + sites.CELL_M
                lon_w = c["lon"] + x_lo / kx
                lon_e = c["lon"] + x_hi / kx
                c0 = int(np.floor((lon_w - transform.c) / transform.a))
                c1 = int(np.ceil((lon_e - transform.c) / transform.a))
                r0 = int(np.floor((lat_n - transform.f) / transform.e))
                r1 = int(np.ceil((lat_s - transform.f) / transform.e))
                c0 = max(0, min(wd, c0)); c1 = max(0, min(wd, c1))
                r0 = max(0, min(h, r0)); r1 = max(0, min(h, r1))
                sub = arr[r0:r1, c0:c1]
                vals, counts = np.unique(sub, return_counts=True)
                px = {}
                tot = 0
                for v, cnt in zip(vals.tolist(), counts.tolist()):
                    if v == 0:
                        continue  # nodata
                    key = WC_TO_KEY.get(v)
                    if key is None:
                        other[v] = other.get(v, 0) + cnt
                        continue
                    px[key] = px.get(key, 0) + cnt
                    tot += cnt
                fr = {k: round(px.get(k, 0) / tot, 4) if tot else 0.0 for k in KEYS}
                for k in KEYS:
                    totals[k] += px.get(k, 0)
                cells.append({"px_valid": tot, "class_fracs": fr, "px": px})
        p = os.path.join(sites.raw_dir(site), "worldcover_cells.json")
        with open(p, "w") as f:
            json.dump({"site": site, "tile": tile, "url": url, "layer": sites.ESA_LAYER,
                       "window_bounds_wsen": [w, s, e, n], "window_px": [wd, h],
                       "cell_m": sites.CELL_M, "nx": sites.NX, "nz": sites.NZ,
                       "class_map": {str(k): v for k, v in WC_TO_KEY.items()},
                       "read_seconds": round(t_read, 2), "px_totals": totals,
                       "other_classes_px": other, "cells": cells}, f)
        tot_all = sum(totals.values())
        print("%s: %s %dx%d px in %.2fs  class shares: %s -> %s" % (
            site, tile, wd, h, t_read,
            {k: round(v / tot_all, 3) for k, v in totals.items() if v}, p), flush=True)


if __name__ == "__main__":
    main()
