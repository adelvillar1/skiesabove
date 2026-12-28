#!/usr/bin/env python3
"""OSM Overpass road extract for the four Wave 11 sites (Wave 11 Phase 5 / 5.2).

One Overpass query per site:
  way["highway"~(residential|tertiary|secondary|primary|service|unclassified|
                 footway|living_street)](around:350,lat,lon); out tags geom;

Projects every way's node list to local tangent-plane metres (sites.project,
x east / z south, same osmgeo frame as buildings.json) and writes
  raw/<site>/roads.json                  (untouched Overpass JSON + meta)
  tests/fixtures/loc/<site>/roads.json   (projected bundle file)
The bundle file is deterministic: ways sorted by numeric OSM id, points in
Overpass node order, coordinates rounded to 2 decimals.

Wave 11 Phase 5.2 road-network fields per way (terrain v0.5.0
`roads_network` contract):
  id            "way/<osm id>"
  class         OSM `highway` tag
  lane_class    terrain `LANE_CLASS_*` code (unclassified 0, service 1,
                residential 2, living_street 3, tertiary 4, secondary 5,
                primary 6, footway 7)
  oneway        bool from the `oneway` tag (yes/true/1/-1 -> true)
  width_m       hint in metres: the OSM `width` tag when present (parsed for
                feet-inches `26'0"` and plain metres, e.g. `12`), else the
                terrain class default (`WIDTH_HINT` = road_width_for_class)
  width_source  "tag" | "class"
  name          optional
  points_xz     flat [x0, z0, ...] local metres

Shared OSM junction vertices project to identical coordinates in both ways
(Overpass `out geom` carries no node ids), so the app's 0.5 m vertex cluster
joins the network without node ids; verified by a T-junction shared-vertex
probe (see tests/fixtures/phase17/NOTES.md).

Run from the repo root:
    python3 tools/loc_bake/extract_roads.py [site ...]
    python3 tools/loc_bake/extract_roads.py --from-raw [site ...]
      (re-projects the cached raw/<site>/roads.json without network — used to
      re-bake the bundle deterministically after a schema change)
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

# Width hints in metres per highway class = terrain v0.5.0
# `road_width_for_class(class)` (carriageway, before shoulders). footway is a
# path class (no carriageway: 0.0).
WIDTH_HINT = {
    "primary": 14.0,
    "secondary": 11.0,
    "tertiary": 8.5,
    "residential": 7.0,
    "unclassified": 6.5,
    "living_street": 6.0,
    "service": 5.0,
    "footway": 0.0,
}
# OSM `highway` tag -> terrain `LANE_CLASS_*` code.
LANE_CLASS = {
    "unclassified": 0,
    "service": 1,
    "residential": 2,
    "living_street": 3,
    "tertiary": 4,
    "secondary": 5,
    "primary": 6,
    "footway": 7,
}
CLASS_ORDER = ["primary", "secondary", "tertiary", "residential", "unclassified",
               "living_street", "service", "footway"]


def parse_width_tag(raw):
    """OSM `width` tag -> metres (float) or None.

    Accepts feet-inches (`26'0"`, `14'8"`), feet (`26'`), plain metres (`12`,
    `7.5`, `7.5 m`) and feet-with-suffix (`26 ft`). Returns None on anything
    else (the caller then falls back to the class default)."""
    s = (raw or "").strip().lower()
    if not s:
        return None
    try:
        if "'" in s:
            parts = s.split("'", 1)
            feet = float(parts[0])
            rest = parts[1].replace('"', "").replace("''", "").strip()
            inches = float(rest) if rest else 0.0
            return round(feet * 0.3048 + inches * 0.0254, 2)
        if s.endswith("ft"):
            return round(float(s[:-2].strip()) * 0.3048, 2)
        if s.endswith("m"):
            return round(float(s[:-1].strip()), 2)
        return round(float(s), 2)
    except ValueError:
        return None


def parse_oneway(raw):
    """OSM `oneway` tag -> bool (yes/true/1/-1 are one-way; no/reversible not)."""
    s = (raw or "").strip().lower()
    return s in ("yes", "true", "1", "-1")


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
    wtag = parse_width_tag(tags.get("width"))
    width_m = wtag if wtag is not None else WIDTH_HINT[cls]
    return {
        "id": "way/%d" % int(el["id"]),
        "class": cls,
        "lane_class": LANE_CLASS[cls],
        "oneway": parse_oneway(tags.get("oneway")),
        "name": tags.get("name") or "",
        "width_m": width_m,
        "width_source": "tag" if wtag is not None else "class",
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


def bundle_for(site, d, ep):
    """The deterministic projected roads bundle dict for an Overpass payload."""
    roads = build_roads(site, d)
    return {
        "site": site,
        "radius_m": sites.RADIUS_M,
        "frame": "osmgeo local metres (x east, z south)",
        "class_order": CLASS_ORDER,
        "width_hint_m": WIDTH_HINT,
        "lane_class": LANE_CLASS,
        "counts": {"roads": len(roads), "by_class": class_counts(roads),
                   "points": sum(len(r["points_xz"]) // 2 for r in roads),
                   "oneway": sum(1 for r in roads if r["oneway"]),
                   "width_tag": sum(1 for r in roads if r["width_source"] == "tag")},
        "overpass": {"endpoint": ep, "timestamp_osm_base": (d.get("osm3s") or {}).get("timestamp_osm_base")},
        "roads": roads,
    }


def write_bundle(site, d, ep, op, dt):
    """Writes the deterministic projected bundle from an Overpass `d` payload."""
    bundle = bundle_for(site, d, ep)
    # Deterministic bundle bytes: fixed key order, compact separators, no timestamp.
    with open(op, "w") as f:
        json.dump(bundle, f, separators=(",", ":"))
    print("%s: %d roads %s, %d B, %.1fs via %s -> %s" % (
        site, len(bundle["roads"]), class_counts(bundle["roads"]), os.path.getsize(op), dt, ep, op), flush=True)


def main():
    args = sys.argv[1:]
    from_raw = "--from-raw" in args
    only = [a for a in args if not a.startswith("--")] or list(sites.SITES)
    for i, site in enumerate(only):
        od = sites.out_dir(site)
        op = os.path.join(od, "roads.json")
        if from_raw:
            rp = os.path.join(sites.RAW, site, "roads.json")
            cached = json.load(open(rp))
            meta = cached.get("meta") or {}
            d = cached.get("data") or {}
            write_bundle(site, d, meta.get("endpoint") or "raw-cache", op, 0.0)
            continue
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
        write_bundle(site, d, ep, op, dt)
        if i + 1 < len(only):
            time.sleep(PAUSE_S)


if __name__ == "__main__":
    main()
