#!/usr/bin/env python3
"""VALIDATION ONLY — GlobalBuildingAtlas heights vs Overture/OSM heights.

GBA.Height (3 m raster) is on mediaTUM (https://mediatum.ub.tum.de/1782307),
which is behind an Anubis proof-of-work bot wall from this host (every endpoint
returns the challenge HTML with HTTP 200) and whose tiles are multi-GB. The
same predicted heights are published per building in GBA.LoD1 (HuggingFace
zhu-xlab/GBA.LoD1, CC BY-NC 4.0) as a 5-degree tile dict keyed `<osm id>USA`
-> {"height", "var"}; the LoD1 height is the GBA.Height value aggregated over
the building polygon, so this is the per-building form of the same measurement.

This script streams a GBA.LoD1 5-degree tile over HTTPS, keeps only the keys
that match the OSM way ids of our bundle buildings, and writes
raw/gba_<site>_heights.json (gitignored). Nothing here enters a shipped
bundle: GBA is CC BY-NC 4.0 and validation-only (plan D13); this tool never
writes to tests/fixtures/loc. The comparison report is written by
`gba_compare.py` to tools/loc_bake/validation/gba_validation.{json,md}.
"""
import json
import os
import re
import sys
import time
import urllib.request

import sites

HF_BASE = "https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/LoD1/northamerica/"
TILES = {
    "chicago": ("w090_n45_w085_n40.json", 862091722),
    "chicago_res": ("w090_n45_w085_n40.json", 862091722),
    "chicago_ind": ("w090_n45_w085_n40.json", 862091722),
    "golden": ("w110_n40_w105_n35.json", 140563505),
}
USER_AGENT = "skiesabove-loc-bake/0.1 (Wave 11 spike 0c; GBA validation only)"
KEY_RE = re.compile(rb'"osm(\d+)(?:USA|[A-Z]{3})": \{"height": ([^,}]+), "var": ([^,}]+)\}')


def stream_subset(site, osm_ids, tile, total_hint):
    url = HF_BASE + tile
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    hits = {}
    t0 = time.time()
    got = 0
    tail = b""
    with urllib.request.urlopen(req, timeout=120) as r:
        while True:
            chunk = r.read(1 << 22)  # 4 MiB
            if not chunk:
                break
            buf = tail + chunk
            got += len(chunk)
            for m in KEY_RE.finditer(buf):
                oid = int(m.group(1))
                if oid in osm_ids:
                    hits[oid] = {"height": float(m.group(2)), "var": float(m.group(3))}
            tail = buf[-200:]
            if got % (1 << 26) < (1 << 22):
                print("  %s %d/%d MB (%.0f%%) %.0fs" % (site, got >> 20, total_hint >> 20, 100.0 * got / total_hint, time.time() - t0), flush=True)
    return hits, {"tile": tile, "url": url, "bytes": got, "seconds": round(time.time() - t0, 1),
                  "matched": len(hits), "looked_for": len(osm_ids)}


def main():
    only = sys.argv[1:] or list(sites.SITES)
    # group sites by GBA tile so a shared tile is streamed once
    groups = {}
    for site in only:
        tile, _ = TILES[site]
        groups.setdefault(tile, []).append(site)
    for tile, group in groups.items():
        ids = {}
        site_ids = {}
        for site in group:
            b = json.load(open(os.path.join(sites.OUT, site, "buildings.json")))
            sid = {}
            for rec in b:
                oid = rec.get("osm_id")
                if oid and oid.startswith("way/"):
                    n = int(oid.split("/")[1])
                    ids[n] = rec["id"]
                    sid[n] = rec["id"]
            site_ids[site] = sid
        hits, meta = stream_subset("+".join(group), set(ids), tile, TILES[group[0]][1])
        for site in group:
            sh = {k: v for k, v in hits.items() if k in site_ids[site]}
            out = {"site": site, "licence": "CC BY-NC 4.0 (validation only, never shipped)",
                   "meta": dict(meta, tile=tile, matched=len(sh), looked_for=len(site_ids[site])),
                   "heights": {str(k): v for k, v in sorted(sh.items())}}
            p = os.path.join(sites.RAW, "gba_%s_heights.json" % site)
            json.dump(out, open(p, "w"))
            print("%s: %d/%d OSM ways with GBA.LoD1 height -> %s" % (site, len(sh), len(site_ids[site]), p), flush=True)


if __name__ == "__main__":
    main()
