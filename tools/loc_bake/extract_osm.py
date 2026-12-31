#!/usr/bin/env python3
"""OSM Overpass extract for the four Wave 11 sites (stdlib only, no deps).

One Overpass query per site:
  * buildings: `way["building"]` within the 350 m disc (around:350)
  * vegetation + landuse: bbox of the +-2.5 km veg-grid square
      natural=tree (nodes, + crown_diameter/height/species/leaf_type tags)
      natural=tree_row, barrier=hedge (ways, geometry)
      natural=wood|scrub|grassland|heath|wetland|shrubbery
      landuse=* (all — grid classes + building landuse context)
      landcover=trees|grass|scrub|shrubbery
      leisure=park|garden|golf_course|nature_reserve|pitch
`out tags geom;` so every element carries full tags + coordinates.

Water relations (Wave 17 P3 fix): the main query ends with
`out body geom({s},{w},{n},{e})`, so Overpass bbox-clips the *member* geometry of
anything larger than the veg-grid square and writes `null` for every vertex
outside it. relation/1205149 (Lake Michigan, 1231 members, shoreline tens of km
long) then arrived as a few hundred null-holed points, `relation_rings` stitched
them into ONE UNCLOSED 471-point polyline, and `build_water`'s `_clip_rect`
closed that path implicitly — a self-intersecting bowtie covering the Loop. So:
  * the main query asks only for *nodes + ways* tagged water/bay (a way's
    vertices are never clipped by `geom(bbox)` the same way a relation's are),
  * a second query fetches the water *relations* with `out body geom` (NO bbox
    suffix, full member geometry: 4.4 MB for chicago_lake),
  * its elements are merged into the saved extract (dedupe by type/id, the
    full-geometry element replaces the clipped one) and recorded in
    `meta["water_relations"]` so a re-bake is reproducible.

`--merge-water-relations <file>` re-applies a saved response of that second
query to an existing raw/<site>/osm.json without re-running the main extract.

Writes raw/<site>/osm.json with the untouched Overpass JSON plus fetch metadata
(endpoint, query, osm3s timestamp, bytes, seconds). Rate limited: sites are
fetched sequentially with a pause; a descriptive User-Agent is sent.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import sites

ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
USER_AGENT = "skiesabove-loc-bake/0.1 (Wave 11 spike 0c; offline fixture bake)"
PAUSE_S = 15

VEG_CLASSES = "^(wood|scrub|grassland|heath|wetland|shrubbery)$"
LANDCOVER = "^(trees|grass|scrub|shrubbery)$"
LEISURE = "^(park|garden|golf_course|nature_reserve|pitch)$"

QUERY = """[out:json][timeout:{timeout}];
(
  way["building"](around:{r},{lat},{lon});
  nwr["natural"="tree"]({s},{w},{n},{e});
  way["natural"="tree_row"]({s},{w},{n},{e});
  way["barrier"="hedge"]({s},{w},{n},{e});
  nwr["natural"~"{veg}"]({s},{w},{n},{e});
  nwr["landuse"]({s},{w},{n},{e});
  nwr["landcover"~"{lc}"]({s},{w},{n},{e});
  nwr["leisure"~"{leisure}"]({s},{w},{n},{e});
  nw["natural"="water"](around:{r},{lat},{lon});
  nw["natural"="bay"](around:{r},{lat},{lon});
  way["waterway"="riverbank"](around:{r},{lat},{lon});
);
out body geom({s},{w},{n},{e});"""

# Water *relations* need unclipped member geometry: `out body geom` (no bbox
# suffix) returns every vertex of every member way. See the module docstring.
WATER_RELATIONS_QUERY = """[out:json][timeout:{timeout}];
(
  relation["natural"~"^(water|bay)$"](around:{r},{lat},{lon});
  relation["waterway"="riverbank"](around:{r},{lat},{lon});
);
out body geom;"""


def build_query(site, timeout=180):
    c = sites.SITES[site]
    s, w, n, e = sites.site_bbox_lonlat(site, sites.HALF_EXTENT_M)
    return QUERY.format(timeout=timeout, r=int(sites.site_radius(site)), lat=c["lat"], lon=c["lon"],
                        s="%.6f" % s, w="%.6f" % w, n="%.6f" % n, e="%.6f" % e,
                        veg=VEG_CLASSES, lc=LANDCOVER, leisure=LEISURE)


def build_water_relations_query(site, timeout=180):
    c = sites.SITES[site]
    return WATER_RELATIONS_QUERY.format(timeout=timeout, r=int(sites.site_radius(site)),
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


def merge_water_relations(d, wrel):
    """Merge full-geometry water relations into an extract's element list.

    Dedupes by (type, id): the full-geometry element REPLACES the bbox-clipped
    one the main query returned; new ids are appended. Returns (added, replaced).
    """
    els = d.setdefault("elements", [])
    idx = {(e.get("type"), e.get("id")): i for i, e in enumerate(els)}
    added = replaced = 0
    for e in wrel.get("elements", []):
        k = (e.get("type"), e.get("id"))
        if k in idx:
            els[idx[k]] = e
            replaced += 1
        else:
            idx[k] = len(els)
            els.append(e)
            added += 1
    return added, replaced


def water_relations_meta(query, d_wrel, bytes_n, seconds, added, replaced,
                         endpoint=None, source_file=None, errors=None):
    return {"endpoint": endpoint, "source_file": source_file, "query": query,
            "bytes": bytes_n, "seconds": None if seconds is None else round(seconds, 2),
            "osm3s": d_wrel.get("osm3s"), "generator": d_wrel.get("generator"),
            "element_count": len(d_wrel.get("elements", [])),
            "merged_added": added, "merged_replaced": replaced,
            "errors": errors or [],
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def main():
    args = sys.argv[1:]
    merge_file = None
    if "--merge-water-relations" in args:
        i = args.index("--merge-water-relations")
        merge_file = args[i + 1]
        args = args[:i] + args[i + 2:]
    only = args or list(sites.SITES)
    for i, site in enumerate(only):
        p = os.path.join(sites.raw_dir(site), "osm.json")
        if merge_file is not None:
            d_old = json.load(open(p))
            meta = d_old["meta"]
            wrel = json.load(open(merge_file))
            added, replaced = merge_water_relations(d_old["data"], wrel)
            meta["water_relations"] = water_relations_meta(
                build_water_relations_query(site), wrel, os.path.getsize(merge_file), None,
                added, replaced, source_file=os.path.abspath(merge_file))
            meta["element_count"] = len(d_old["data"]["elements"])
            with open(p, "w") as f:
                json.dump(d_old, f)
            print("%s: water relations merged from %s (+%d added, %d replaced of %d elements)"
                  % (site, merge_file, added, replaced, meta["water_relations"]["element_count"]),
                  flush=True)
            continue
        q = build_query(site)
        ep, raw, dt, errs = fetch(q)
        if raw is None:
            print("%s: FAILED %s" % (site, errs), flush=True)
            continue
        d = json.loads(raw)
        meta = {"site": site, "endpoint": ep, "query": q, "seconds": round(dt, 2),
                "bytes": len(raw), "osm3s": d.get("osm3s"), "generator": d.get("generator"),
                "element_count": len(d.get("elements", [])), "errors": errs,
                "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        # second query: water relations with unclipped (full) member geometry
        wq = build_water_relations_query(site)
        ep2, raw2, dt2, errs2 = fetch(wq)
        if raw2 is None:
            print("%s: water relations FAILED %s" % (site, errs2), flush=True)
            meta["water_relations"] = {"query": wq, "errors": errs2}
        else:
            wrel = json.loads(raw2)
            added, replaced = merge_water_relations(d, wrel)
            meta["water_relations"] = water_relations_meta(
                wq, wrel, len(raw2), dt2, added, replaced, endpoint=ep2, errors=errs2)
            meta["element_count"] = len(d.get("elements", []))
        with open(p, "w") as f:
            json.dump({"meta": meta, "data": d}, f)
        print("%s: %d elements, %d B, %.1fs via %s -> %s" % (site, meta["element_count"], meta["bytes"], dt, ep, p), flush=True)
        if i + 1 < len(only):
            time.sleep(PAUSE_S)


if __name__ == "__main__":
    main()
