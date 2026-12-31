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
  nwr["natural"="water"](around:{r},{lat},{lon});
  nwr["natural"="bay"](around:{r},{lat},{lon});
  way["waterway"="riverbank"](around:{r},{lat},{lon});
);
out body geom({s},{w},{n},{e});"""


def build_query(site, timeout=180):
    c = sites.SITES[site]
    s, w, n, e = sites.site_bbox_lonlat(site, sites.HALF_EXTENT_M)
    return QUERY.format(timeout=timeout, r=int(sites.site_radius(site)), lat=c["lat"], lon=c["lon"],
                        s="%.6f" % s, w="%.6f" % w, n="%.6f" % n, e="%.6f" % e,
                        veg=VEG_CLASSES, lc=LANDCOVER, leisure=LEISURE)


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


def main():
    only = sys.argv[1:] or list(sites.SITES)
    for i, site in enumerate(only):
        q = build_query(site)
        ep, raw, dt, errs = fetch(q)
        if raw is None:
            print("%s: FAILED %s" % (site, errs), flush=True)
            continue
        d = json.loads(raw)
        p = os.path.join(sites.raw_dir(site), "osm.json")
        meta = {"site": site, "endpoint": ep, "query": q, "seconds": round(dt, 2),
                "bytes": len(raw), "osm3s": d.get("osm3s"), "generator": d.get("generator"),
                "element_count": len(d.get("elements", [])), "errors": errs,
                "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(p, "w") as f:
            json.dump({"meta": meta, "data": d}, f)
        print("%s: %d elements, %d B, %.1fs via %s -> %s" % (site, meta["element_count"], meta["bytes"], dt, ep, p), flush=True)
        if i + 1 < len(only):
            time.sleep(PAUSE_S)


if __name__ == "__main__":
    main()
