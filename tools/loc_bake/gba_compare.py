#!/usr/bin/env python3
"""VALIDATION ONLY — compare Overture/OSM building heights with GBA heights.

Reads tests/fixtures/loc/<site>/buildings.json and raw/gba_<site>_heights.json
(GBA.LoD1 per-OSM-way predicted heights, CC BY-NC 4.0) and reports RMSE / bias /
MAE / p90 per site and per coarse archetype bucket. Writes
tools/loc_bake/validation/gba_validation.json and .md (gitignored scratch).
Never writes into a bundle or fixture.
"""
import json
import math
import os
import sys

import sites


def bucket(rec):
    h = rec.get("height_m")
    cls = rec.get("class")
    sub = rec.get("subtype")
    osm = (rec.get("osm") or {}).get("building")
    if cls == "parking" or osm == "parking":
        return "parking"
    if cls in ("warehouse", "industrial", "storage", "service") or osm in ("warehouse", "industrial", "shed", "service", "hangar"):
        return "warehouse_industrial"
    if cls in ("garage", "roof", "shed", "carport", "barn", "farm_auxiliary", "outbuilding") or osm in ("garage", "roof", "shed", "carport", "barn", "garages"):
        return "outbuilding_garage"
    if cls in ("university", "school", "college", "government", "civic", "religious", "place_of_worship", "fire_station",
               "hospital", "library", "museum", "transportation", "train_station", "public") or \
       osm in ("university", "school", "college", "civic", "government", "public", "church", "place_of_worship", "hospital", "train_station"):
        return "civic_education_religious"
    if h is not None and h >= 45.0:
        return "glass_tower"
    if cls in ("office", "commercial", "retail", "hotel", "mixed_use") or osm in ("office", "commercial", "retail", "hotel", "mixed_use"):
        return "midrise_office_commercial"
    if cls in ("apartments", "residential", "dormitory") or osm in ("apartments", "residential", "dormitory", "terrace"):
        return "lowrise_apartment"
    if cls in ("house", "detached", "villa") or osm in ("house", "detached", "villa"):
        return "detached_house"
    if cls in ("terrace", "semidetached_house", "semidetached") or osm in ("terrace", "semidetached_house", "semi", "semidetached_house"):
        return "semi_terrace"
    return "unclassified"


def stats(pairs):
    if not pairs:
        return None
    errs = [a - b for a, b in pairs]
    n = len(errs)
    bias = sum(errs) / n
    rmse = math.sqrt(sum(e * e for e in errs) / n)
    mae = sum(abs(e) for e in errs) / n
    abs_sorted = sorted(abs(e) for e in errs)
    p90 = abs_sorted[min(n - 1, int(round(0.9 * (n - 1))))]
    return {"n": n, "bias_m": round(bias, 2), "rmse_m": round(rmse, 2), "mae_m": round(mae, 2), "p90_abs_m": round(p90, 2)}


def corr(pairs):
    if len(pairs) < 3:
        return None
    xs = [a for a, _ in pairs]
    ys = [b for _, b in pairs]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return round(num / (dx * dy), 3) if dx > 0 and dy > 0 else None


def main():
    out = {"licence": "GBA.LoD1 / GBA.Height: CC BY-NC 4.0 — VALIDATION ONLY, scratch, never shipped",
           "source": "https://huggingface.co/datasets/zhu-xlab/GBA.LoD1 (LoD1/northamerica); mediaTUM 10.14459/2025mp1782307 blocked by bot wall",
           "sites": {}}
    lines = ["# GBA height validation (scratch only, CC BY-NC 4.0 — never shipped)", "",
             "Source: `GBA.LoD1` per-building predicted heights (the per-building form of `GBA.Height`), keyed by OSM way id.",
             "`mediaTUM` (10.14459/2025mp1782307) returned an Anubis proof-of-work challenge for every URL from this host.", ""]
    for site in (sys.argv[1:] or list(sites.SITES)):
        b = {r["id"]: r for r in json.load(open(os.path.join(sites.OUT, site, "buildings.json")))}
        g = json.load(open(os.path.join(sites.RAW, "gba_%s_heights.json" % site)))
        pairs_ov = []
        pairs_osm = []
        rows = []
        for oid, v in g["heights"].items():
            for rec in b.values():
                if rec.get("osm_id") == "way/" + oid:
                    break
            else:
                continue
            gh = v["height"]
            if rec.get("height_m") is not None:
                pairs_ov.append((rec["height_m"], gh))
                rows.append((rec, gh, rec["height_m"], "overture"))
            if rec.get("osm") and rec["osm"].get("height") is not None:
                pairs_osm.append((rec["osm"]["height"], gh))
                rows.append((rec, gh, rec["osm"]["height"], "osm"))
        by_bucket = {}
        for rec, gh, h, src in rows:
            if src != "overture":
                continue
            by_bucket.setdefault(bucket(rec), []).append((h, gh))
        site_out = {
            "gba_matched_buildings": len(g["heights"]),
            "overture_vs_gba": stats(pairs_ov),
            "overture_vs_gba_corr": corr(pairs_ov),
            "osm_height_vs_gba": stats(pairs_osm),
            "osm_height_vs_gba_corr": corr(pairs_osm),
            "by_archetype_overture_vs_gba": {k: stats(v) for k, v in sorted(by_bucket.items())},
        }
        out["sites"][site] = site_out
        lines.append("## %s" % site)
        lines.append("")
        lines.append("| comparison | n | bias m | RMSE m | MAE m | p90 | corr |")
        lines.append("|---|---|---|---|---|---|---|")
        o = site_out["overture_vs_gba"]
        if o:
            lines.append("| Overture height vs GBA | %d | %+.2f | %.2f | %.2f | %.2f | %s |" % (
                o["n"], o["bias_m"], o["rmse_m"], o["mae_m"], o["p90_abs_m"], site_out["overture_vs_gba_corr"]))
        s = site_out["osm_height_vs_gba"]
        if s:
            lines.append("| OSM `height` tag vs GBA | %d | %+.2f | %.2f | %.2f | %.2f | %s |" % (
                s["n"], s["bias_m"], s["rmse_m"], s["mae_m"], s["p90_abs_m"], site_out["osm_height_vs_gba_corr"]))
        lines.append("")
        lines.append("| archetype bucket (coarse) | n | bias m | RMSE m | MAE m | p90 |")
        lines.append("|---|---|---|---|---|---|")
        for k, v in sorted(by_bucket.items(), key=lambda kv: -len(kv[1])):
            st = stats(v)
            lines.append("| %s | %d | %+.2f | %.2f | %.2f | %.2f |" % (k, st["n"], st["bias_m"], st["rmse_m"], st["mae_m"], st["p90_abs_m"]))
        lines.append("")
        print(site, site_out["overture_vs_gba"], site_out["osm_height_vs_gba"])
        print("   by archetype:", {k: (v["n"], v["rmse_m"], v["bias_m"]) for k, v in site_out["by_archetype_overture_vs_gba"].items()})
    vdir = sites.validation_dir()
    json.dump(out, open(os.path.join(vdir, "gba_validation.json"), "w"), indent=1)
    open(os.path.join(vdir, "gba_validation.md"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
