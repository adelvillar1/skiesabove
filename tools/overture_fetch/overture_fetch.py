#!/usr/bin/env python3
"""Overture Maps `building` + `building_part` bbox extract (Wave 16 Phase D.2).

Dev-only dependency: duckdb (run via `uv run --with duckdb python overture_fetch.py`).
Reads the public Overture GeoParquet over S3 httpfs with a bbox filter and
writes COMPACT GeoJSON under `data/assets/overture/<site>/`:

    buildings.geojson   FeatureCollection, WGS84, 6-decimal coordinates
    parts.geojson       FeatureCollection of building_part rows
    meta.json           release, partition items, parquet URIs, bbox, counts, shas
    <file>.sha256       one line per written file (`<hex>  <name>`)

The release is resolved from the Overture STAC catalog at run time (the
`latest` release) unless `--release` pins one. One scan per spatial partition
that intersects the site bbox; row-group pruning on the `bbox` struct keeps a
350 m site to ~1-2 s and the 800 m Loop bbox to a few seconds.

Usage (from the app repo root):
    uv run --with duckdb python tools/overture_fetch/overture_fetch.py --all
    uv run --with duckdb python tools/overture_fetch/overture_fetch.py --site chicago_loop
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DEFAULT_OUT = os.path.join(ROOT, "data", "assets", "overture")
STAC_CACHE = os.path.join(HERE, "raw", "_stac")

M_PER_DEG_LAT = 111320.0
UA = "skiesabove-overture-fetch/0.1 (Wave 16 Phase D.2 offline data bake)"

REQUIRED_TAGS = [
    "height", "building:levels", "min_height", "roof:height", "roof:levels",
    "roof:shape", "roof:material", "building:material", "building:colour",
    "shop", "name", "brand", "amenity", "tourism", "office", "craft",
    "leisure", "building",
]

BUILDING_COLS = """
    id, names.primary AS name, class, subtype, height, num_floors, min_height,
    roof_shape, roof_material, facade_material, roof_height, has_parts,
    level, min_floor, ST_AsGeoJSON(geometry) AS gj
"""
PART_COLS = """
    id, building_id, height, min_height, num_floors, roof_shape, level,
    ST_AsGeoJSON(geometry) AS gj
"""


def http_json(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def resolve_release(pin):
    """Return (release, catalog_json). `latest` follows the STAC catalog."""
    if pin and pin != "latest":
        return pin, http_json("https://stac.overturemaps.org/%s/catalog.json" % pin)
    cat = http_json("https://stac.overturemaps.org/catalog.json")
    rel = cat.get("latest")
    if not rel:
        raise SystemExit("STAC catalog carries no latest release")
    return rel, cat


def collection(release, kind):
    os.makedirs(STAC_CACHE, exist_ok=True)
    p = os.path.join(STAC_CACHE, "%s_%s_collection.json" % (release, kind))
    if not os.path.exists(p):
        d = http_json("https://stac.overturemaps.org/%s/buildings/%s/collection.json" % (release, kind))
        with open(p, "w") as f:
            json.dump(d, f)
    return json.load(open(p))


def item_partitions(release, kind, s, w, n, e):
    """Yield (item_id, https_parquet_uri) for every partition intersecting the bbox."""
    col = collection(release, kind)
    links = [l for l in col["links"] if l.get("rel") == "item"]
    if kind == "building_part":
        # one global item for the part theme
        cand = links
    else:
        bbs = col["extent"]["spatial"]["bbox"]
        cand = []
        for i, l in enumerate(links):
            bb = bbs[i + 1] if len(bbs) > len(links) else bbs[i]
            if bb[0] <= e and bb[2] >= w and bb[1] <= n and bb[3] >= s:
                cand.append(l)
        if not cand:  # fall back to the one item if bbox bookkeeping differs
            cand = links[:1]
    for l in cand:
        sid = l["href"].rstrip("/").split("/")[-1].replace(".json", "")
        ip = os.path.join(STAC_CACHE, "%s_%s_item_%s.json" % (release, kind, sid))
        if not os.path.exists(ip):
            json.dump(http_json(l["href"]), open(ip, "w"))
        it = json.load(open(ip))
        yield sid, it["assets"]["aws"]["href"], it


def s3_uri(https_uri):
    return https_uri.replace("https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/",
                             "s3://overturemaps-us-west-2/")


def round_coords(obj, nd=6):
    if isinstance(obj, float):
        return round(obj, nd)
    if isinstance(obj, list):
        return [round_coords(x, nd) for x in obj]
    if isinstance(obj, dict):
        return {k: round_coords(v, nd) for k, v in obj.items()}
    return obj


def site_bbox(site):
    lat, lon, r = site["lat"], site["lon"], site["radius_m"]
    dlat = r / M_PER_DEG_LAT
    dlon = r / (M_PER_DEG_LAT * math.cos(math.radians(lat)))
    return lat - dlat, lon - dlon, lat + dlat, lon + dlon


def feature(row, kind):
    props = {k: v for k, v in row.items() if k != "gj"}
    props = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in props.items()}
    return {
        "type": "Feature",
        "properties": props,
        "geometry": round_coords(json.loads(row["gj"])),
    }


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_geojson(path, feats, meta):
    fc = {"type": "FeatureCollection", "features": feats}
    with open(path, "w") as f:
        json.dump(fc, f, separators=(",", ":"), ensure_ascii=False)
    return os.path.getsize(path)


def run_site(con, release, name, site, out_root):
    s, w, n, e = site_bbox(site)
    out_dir = os.path.join(out_root, name)
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    parts_uris, bld_uris, items = [], [], {}
    bld_feats, part_feats = [], []

    for sid, uri, it in item_partitions(release, "building", s, w, n, e):
        s3 = s3_uri(uri)
        bld_uris.append(s3)
        items.setdefault("building", []).append(
            {"item": sid, "parquet": s3, "rows": it["properties"].get("num_rows"),
             "row_groups": it["properties"].get("num_row_groups"), "bbox": it.get("bbox")})
        q = ("SELECT " + BUILDING_COLS + " FROM read_parquet('" + s3 + "') "
             "WHERE bbox.xmin <= %s AND bbox.xmax >= %s AND bbox.ymin <= %s AND bbox.ymax >= %s" % (e, w, n, s))
        cur = con.execute(q)
        cols = [d[0] for d in cur.description]
        for r in cur.fetchall():
            bld_feats.append(feature(dict(zip(cols, r)), "building"))

    for sid, uri, it in item_partitions(release, "building_part", s, w, n, e):
        s3 = s3_uri(uri)
        parts_uris.append(s3)
        items.setdefault("building_part", []).append(
            {"item": sid, "parquet": s3, "rows": it["properties"].get("num_rows"),
             "row_groups": it["properties"].get("num_row_groups"), "bbox": it.get("bbox")})
        q = ("SELECT " + PART_COLS + " FROM read_parquet('" + s3 + "') "
             "WHERE bbox.xmin <= %s AND bbox.xmax >= %s AND bbox.ymin <= %s AND bbox.ymax >= %s" % (e, w, n, s))
        cur = con.execute(q)
        cols = [d[0] for d in cur.description]
        for r in cur.fetchall():
            part_feats.append(feature(dict(zip(cols, r)), "part"))

    bld_feats.sort(key=lambda f: f["properties"]["id"])
    part_feats.sort(key=lambda f: (f["properties"].get("building_id") or "", f["properties"]["id"]))
    bpath = os.path.join(out_dir, "buildings.geojson")
    ppath = os.path.join(out_dir, "parts.geojson")
    bb = write_geojson(bpath, bld_feats, None)
    pb = write_geojson(ppath, part_feats, None)
    meta = {
        "site": name,
        "release": release,
        "bbox_deg": {"south": round(s, 6), "west": round(w, 6), "north": round(n, 6), "east": round(e, 6)},
        "site": name,
        "centre": {"lat": site["lat"], "lon": site["lon"]},
        "radius_m": site["radius_m"],
        "source": site.get("source"),
        "partitions": items,
        "counts": {"buildings": len(bld_feats), "parts": len(part_feats),
                   "buildings_with_parts_flag": sum(1 for f in bld_feats if f["properties"].get("has_parts"))},
        "bytes": {"buildings": bb, "parts": pb},
        "sha256": {"buildings": sha_file(bpath), "parts": sha_file(ppath)},
        "seconds": round(time.time() - t0, 2),
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "generator": "overture_fetch/0.1",
    }
    # `site` key is written once; rebuild cleanly to avoid duplicate-key confusion
    meta.pop("site")
    meta = {"site": name, **meta}
    mpath = os.path.join(out_dir, "meta.json")
    with open(mpath, "w") as f:
        json.dump(meta, f, indent=1, sort_keys=False)
    for fname in ("buildings.geojson", "parts.geojson"):
        p = os.path.join(out_dir, fname)
        with open(p + ".sha256", "w") as f:
            f.write("%s  %s\n" % (sha_file(p), fname))
    with open(mpath + ".sha256", "w") as f:
        f.write("%s  meta.json\n" % sha_file(mpath))
    print("%-14s release=%s buildings=%-5d parts=%-4d parts_flag=%-4d %.1fs bytes=%d/%d"
          % (name, release, len(bld_feats), len(part_feats),
             meta["counts"]["buildings_with_parts_flag"], meta["seconds"], bb, pb), flush=True)
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", action="append", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--release", default=None, help="Overture release id or 'latest'")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--sites-file", default=os.path.join(HERE, "sites.json"))
    args = ap.parse_args()

    cfg = json.load(open(args.sites_file))
    sites = cfg["sites"]
    names = list(sites) if args.all else (args.site or list(sites))
    for nm in names:
        if nm not in sites:
            raise SystemExit("unknown site %r (have %s)" % (nm, ", ".join(sites)))

    release, _ = resolve_release(args.release or cfg.get("release") or "latest")
    print("Overture release: %s" % release, flush=True)

    import duckdb
    con = duckdb.connect()
    con.execute("LOAD httpfs; LOAD spatial;")
    con.execute("SET s3_region='us-west-2';")

    for nm in names:
        run_site(con, release, nm, sites[nm], args.out)


if __name__ == "__main__":
    main()
