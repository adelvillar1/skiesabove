#!/usr/bin/env python3
"""Overture Maps Buildings extract for the four Wave 11 sites.

Dev-only dependency: duckdb (run via `uv run --with duckdb python extract_overture.py`).
Reads the public Overture GeoParquet over S3 httpfs with a bbox filter, for the
release pinned in sites.OVERTURE_RELEASE. The STAC collection lists 512
spatially-partitioned `type=building` items (one parquet each, ~500 MB); the
item bbox containing each site selects the partition, so each site scans one
partition only. Row-group pruning on the `bbox` struct keeps the scan to
~1-2 s per site.

Writes raw/<site>/overture_buildings.json and raw/<site>/overture_parts.json
(rows as extracted, WKB geometry as hex, plus scan metadata) — these raw files
are what build_bundles.py projects to local metres and what the manifest
sha256 covers.
"""
import json
import math
import os
import sys
import time
import urllib.request

import sites

STAC_DIR = os.path.join(sites.RAW, "_stac")


def http_json(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "skiesabove-loc-bake/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def stac_collection(kind):
    os.makedirs(STAC_DIR, exist_ok=True)
    p = os.path.join(STAC_DIR, "building_collection.json" if kind == "building" else "building_part_collection.json")
    if not os.path.exists(p):
        d = http_json("%s/buildings/%s/collection.json" % (sites.STAC_BASE, kind))
        with open(p, "w") as f:
            json.dump(d, f)
    return json.load(open(p))


def resolve_partition(kind, lat, lon, pad_deg=0.01):
    """Return (item_id, parquet_uri) for the spatial partition covering (lat, lon)."""
    col = stac_collection(kind)
    if kind == "building_part":
        item = [l for l in col["links"] if l.get("rel") == "item"][0]
        sid = item["href"].rstrip("/").split("/")[-1].replace(".json", "")
        ip = os.path.join(STAC_DIR, "building_part_item_%s.json" % sid)
        if not os.path.exists(ip):
            json.dump(http_json(item["href"]), open(ip, "w"))
        it = json.load(open(ip))
        return sid, it["assets"]["aws"]["href"], it
    bb = col["extent"]["spatial"]["bbox"][1:]
    items = [l for l in col["links"] if l.get("rel") == "item"]
    assert len(bb) == len(items), (len(bb), len(items))
    hits = [i for i, b in enumerate(bb)
            if b[0] - pad_deg <= lon <= b[2] + pad_deg and b[1] - pad_deg <= lat <= b[3] + pad_deg]
    assert len(hits) == 1, "expected 1 partition, got %s" % hits
    i = hits[0]
    sid = items[i]["href"].rstrip("/").split("/")[-1].replace(".json", "")
    ip = os.path.join(STAC_DIR, "building_item_%s.json" % sid)
    if not os.path.exists(ip):
        json.dump(http_json(items[i]["href"]), open(ip, "w"))
    it = json.load(open(ip))
    return sid, it["assets"]["aws"]["href"], it


BUILDING_SQL = """
SELECT id, names.primary AS name, class, subtype, height, num_floors, min_height,
       roof_shape, has_parts, level, min_floor, facade_material, roof_material,
       roof_height, to_json(sources) AS sources_json, ST_AsWKB(geometry) AS wkb
FROM read_parquet('{uri}')
WHERE bbox.xmin <= {e} AND bbox.xmax >= {w} AND bbox.ymin <= {n} AND bbox.ymax >= {s}
"""

PART_SQL = """
SELECT id, building_id, height, min_height, num_floors, roof_shape, level,
       ST_AsWKB(geometry) AS wkb
FROM read_parquet('{uri}')
WHERE bbox.xmin <= {e} AND bbox.xmax >= {w} AND bbox.ymin <= {n} AND bbox.ymax >= {s}
"""


def rows_to_json(rows, cols):
    out = []
    for r in rows:
        d = {}
        for c, v in zip(cols, r):
            if isinstance(v, bytes):
                v = v.hex()
            d[c] = v
        out.append(d)
    return out


def main():
    import duckdb
    con = duckdb.connect()
    con.execute("LOAD httpfs; LOAD spatial;")
    con.execute("SET s3_region='us-west-2';")

    only = sys.argv[1:] or list(sites.SITES)
    for site in only:
        c = sites.SITES[site]
        s, w, n, e = sites.site_bbox_lonlat(site, sites.site_radius(site))
        raw = sites.raw_dir(site)

        t0 = time.time()
        sid, uri, it = resolve_partition("building", c["lat"], c["lon"])
        s3_uri = uri.replace("https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/", "s3://overturemaps-us-west-2/")
        q = BUILDING_SQL.format(uri=s3_uri, e=e, w=w, n=n, s=s)
        cur = con.execute(q)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        dt_b = time.time() - t0
        bpath = os.path.join(raw, "overture_buildings.json")
        with open(bpath, "w") as f:
            json.dump({"release": sites.OVERTURE_RELEASE, "theme": "buildings", "type": "building",
                       "partition_item": sid, "parquet_uri": s3_uri,
                       "parquet_rows": it["properties"]["num_rows"], "parquet_row_groups": it["properties"]["num_row_groups"],
                       "partition_bbox": it["bbox"],
                       "site_bbox_deg": [s, w, n, e], "scan_seconds": round(dt_b, 3),
                       "query": " ".join(q.split()),
                       "rows": rows_to_json(rows, cols)}, f)
        print("%s building: %d rows in bbox, %.2fs -> %s" % (site, len(rows), dt_b, bpath), flush=True)

        t0 = time.time()
        pid, puri, pit = resolve_partition("building_part", c["lat"], c["lon"])
        ps3 = puri.replace("https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/", "s3://overturemaps-us-west-2/")
        qp = PART_SQL.format(uri=ps3, e=e, w=w, n=n, s=s)
        cur = con.execute(qp)
        pcols = [d[0] for d in cur.description]
        prows = cur.fetchall()
        dt_p = time.time() - t0
        ppath = os.path.join(raw, "overture_parts.json")
        with open(ppath, "w") as f:
            json.dump({"release": sites.OVERTURE_RELEASE, "theme": "buildings", "type": "building_part",
                       "partition_item": pid, "parquet_uri": ps3,
                       "parquet_rows": pit["properties"]["num_rows"], "parquet_row_groups": pit["properties"]["num_row_groups"],
                       "site_bbox_deg": [s, w, n, e], "scan_seconds": round(dt_p, 3),
                       "query": " ".join(qp.split()),
                       "rows": rows_to_json(prows, pcols)}, f)
        print("%s building_part: %d rows in bbox, %.2fs -> %s" % (site, len(prows), dt_p, ppath), flush=True)


if __name__ == "__main__":
    main()
