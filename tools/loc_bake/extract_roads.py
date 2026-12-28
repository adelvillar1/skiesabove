#!/usr/bin/env python3
"""OSM Overpass road extract for the four Wave 11 sites (Wave 11 Phase 5).

One Overpass query per site:
  way["highway"~(residential|tertiary|secondary|primary|service|unclassified|
                 footway|living_street)](around:350,lat,lon); out tags geom;

Projects every way's node list to local tangent-plane metres (sites.project,
x east / z south, same osmgeo frame as buildings.json), keeps the highway
class, optional name and a width hint (metres, class default), and writes
  raw/<site>/roads.json                  (untouched Overpass JSON + meta)
  tests/fixtures/loc/<site>/roads.json   (projected bundle file)
The bundle file is deterministic: ways sorted by numeric OSM id, points in
Overpass node order, coordinates rounded to 2 decimals.

Run from the repo root:
    python3 tools/loc_bake/extract_roads.py [site ...]
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import sites

ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
USER_AGENT = "skiesabove-loc-bake/0.1 (Wave 11 Phase 5 roads; offline fixture bake)"
PAUSE_S = 15

HIGHWAY_RE = "^(residential|tertiary|secondary|primary|service|unclassified|footway|living_street)$"

QUERY = """[out:json][timeout:{timeout}];
way["highway"~"{hw}"](around:{r},{lat},{lon});
out tags geom;"""

# Width hints in metres per highway class (carriageway, before shoulders).
WIDTH_HINT = {
    "primary": 12.0,
    "secondary": 10.0,
    "tertiary": 8.0,
    "residential": 7.0,
    "unclassified": 6.0,
    "living_street": 6.0,
    "service": 5.0,
    "footway": 2.0,
}
CLASS_ORDER = ["primary", "secondary", "tertiary", "residential", "unclassified",
               "living_street", "service", "footway"]


def build_query(site, timeout=120):
    c = sites.SITES[site]
    return QUERY.format(timeout=timeout, hw=HIGHWAY_RE, r=int(sites.RADIUS_M),
                        lat=c["lat"], lon=c["lon"])


def fetch(query):
    body = urllib.parse.urlencode({"data": query}).encode()
    errs = []
    for ep in ENDPOINTS:
        t0 = time.time()
        try:
            req = urllib.request.Request(ep, data=body, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=240) as r:
                raw = r.read()
            return ep, raw, time.time() - t0, errs
        except Exception as ex:  # noqa: BLE001 - record and try the mirror
            errs.append("%s: %s" % (ep, ex))
            time.sleep(4)
    return None, None, 0.0, errs


def project_element(site, el):
    geom = el.get("geometry") or []
    if len(geom) < 2:
        return None
    tags = el.get("tags") or {}
    cls = tags.get("highway") or ""
    if cls not in WIDTH_HINT:
        return None
    pts = []
    for g in geom:
        x, z = sites.project(site, g["lat"], g["lon"])
        pts.append([round(x, 2), round(z, 2)])
    # Drop consecutive duplicates (closed-loop joins / zero-length nodes).
    clean = []
    for p in pts:
        if not clean or clean[-1] != p:
            clean.append(p)
    if len(clean) < 2:
        return None
    return {
        "id": "way/%d" % int(el["id"]),
        "class": cls,
        "name": tags.get("name") or "",
        "width_m": WIDTH_HINT[cls],
        "points_xz": [c for p in clean for c in p],
    }


def build_roads(site, data):
    """Projected, deterministic road list from the raw Overpass JSON."""
    out = []
    for el in data.get("elements", []):
        if el.get("type") != "way":
            continue
        r = project_element(site, el)
        if r is not None:
            out.append((int(el["id"]), r))
    out.sort(key=lambda t: t[0])
    return [r for _, r in out]


def class_counts(roads):
    cc = {}
    for r in roads:
        cc[r["class"]] = cc.get(r["class"], 0) + 1
    return {k: cc[k] for k in CLASS_ORDER if k in cc}


def main():
    only = sys.argv[1:] or list(sites.SITES)
    for i, site in enumerate(only):
        q = build_query(site)
        ep, raw, dt, errs = fetch(q)
        if raw is None:
            print("%s: FAILED %s" % (site, errs), flush=True)
            continue
        d = json.loads(raw)
        os.makedirs(os.path.join(sites.RAW, site), exist_ok=True)
        rp = os.path.join(sites.RAW, site, "roads.json")
        meta = {"site": site, "endpoint": ep, "query": q, "seconds": round(dt, 2),
                "bytes": len(raw), "osm3s": d.get("osm3s"), "generator": d.get("generator"),
                "element_count": len(d.get("elements", [])), "errors": errs,
                "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(rp, "w") as f:
            json.dump({"meta": meta, "data": d}, f)
        roads = build_roads(site, d)
        od = sites.out_dir(site)
        op = os.path.join(od, "roads.json")
        bundle = {
            "site": site,
            "radius_m": sites.RADIUS_M,
            "frame": "osmgeo local metres (x east, z south)",
            "class_order": CLASS_ORDER,
            "width_hint_m": WIDTH_HINT,
            "counts": {"roads": len(roads), "by_class": class_counts(roads),
                       "points": sum(len(r["points_xz"]) // 2 for r in roads)},
            "overpass": {"endpoint": ep, "timestamp_osm_base": (d.get("osm3s") or {}).get("timestamp_osm_base")},
            "roads": roads,
        }
        # Deterministic bundle bytes: fixed key order, compact separators, no timestamp.
        with open(op, "w") as f:
            json.dump(bundle, f, separators=(",", ":"))
        print("%s: %d roads %s, %d B, %.1fs via %s -> %s" % (
            site, len(roads), class_counts(roads), os.path.getsize(op), dt, ep, op), flush=True)
        if i + 1 < len(only):
            time.sleep(PAUSE_S)


if __name__ == "__main__":
    main()
