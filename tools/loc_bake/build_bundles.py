#!/usr/bin/env python3
"""Build the four Wave 11 location bundles from the raw extracts (stdlib only).

Reads raw/<site>/{overture_buildings,overture_parts,osm,worldcover_cells,dem_tiles}.json
and writes out/<site>/{buildings.json, veg_density.json, site.json, SOURCES.md}
plus out/bake_manifest.json and out/bake_report.json.

Frame (plan Data-bake contract): local metres x east, z south,
    x = (lon - lon0) * 111320 * cos(lat0), z = (lat0 - lat) * 111320.
"""
import collections
import hashlib
import json
import math
import os
import sys
import time

import sites
import wkb

# ---- veg grid rules (plan A6 / references/osm-vegetation-density.md) --------
CLASS_FACTOR = {"wood": 1.0, "scrub": 0.6, "garden": 0.4, "park": 0.35, "grass": 0.2, "pitch": 0.05}
CLASS_PRIORITY = {"wood": 6, "scrub": 5, "garden": 4, "park": 3, "grass": 2, "pitch": 1}
BASE_DENSITY_PER_HA = 100.0          # closed canopy (factor 1.0) = 10 m x 10 m spacing
CROWN_PRIOR = {"tree": 6.5, "shrub": 2.0, "grass": 0.0, "built": 0.0, "water": 0.0, "bare": 0.0}
WC_KEYS = ["tree", "shrub", "grass", "water", "built", "bare"]

SUB_N = int(round(2 * sites.HALF_EXTENT_M / sites.SUB_M))   # 200
SUBS_PER_CELL = int(round(sites.CELL_M / sites.SUB_M))      # 10


# ---------------------------------------------------------------- geometry ---
def ring_area(ring):
    a = 0.0
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return a / 2.0


def ring_centroid(ring):
    a = 0.0
    cx = 0.0
    cz = 0.0
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        cr = x1 * y2 - x2 * y1
        a += cr
        cx += (x1 + x2) * cr
        cz += (y1 + y2) * cr
    if abs(a) < 1e-9:
        xs = [p[0] for p in ring]
        zs = [p[1] for p in ring]
        return (sum(xs) / len(xs), sum(zs) / len(zs))
    return (cx / (3.0 * a), cz / (3.0 * a))


def point_in_rings(px, pz, rings):
    """Even-odd test across all rings (outer + holes)."""
    inside = False
    for ring in rings:
        n = len(ring)
        j = n - 1
        for i in range(n):
            xi, zi = ring[i]
            xj, zj = ring[j]
            if (zi > pz) != (zj > pz):
                xint = xi + (pz - zi) * (xj - xi) / (zj - zi)
                if px < xint:
                    inside = not inside
            j = i
    return inside


def rings_bbox(rings):
    xs = [p[0] for r in rings for p in r]
    zs = [p[1] for r in rings for p in r]
    return min(xs), min(zs), max(xs), max(zs)


def project_ring(site, ll_ring):
    out = []
    for lon, lat in ll_ring:
        x, z = sites.project(site, lat, lon)
        out.append([round(x, 2), round(z, 2)])
    return out


# --------------------------------------------------------------- osm parse ---
def osm_way_ring(geom):
    """Overpass `out geom` way -> list of (lon, lat); drops a closing repeat."""
    if not geom:
        return []
    pts = [(g["lon"], g["lat"]) for g in geom if g is not None]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    return pts


def is_closed(geom):
    if not geom:
        return False
    geo = [g for g in geom if g]
    if len(geo) < 4:
        return False
    return geo[0]["lat"] == geo[-1]["lat"] and geo[0]["lon"] == geo[-1]["lon"]


def relation_rings(el):
    """Multipolygon relation -> (outer_rings, hole_rings) as [(lon,lat)] lists.

    A member way that is already closed KEEPS its closing vertex (first == last)
    so `stitch` sees it as a complete ring; open member arcs are stitched by
    exact endpoint match. Stripping the closing repeat (as this did before
    KI-W17-9) turned every closed member way into an "unclosed" chain that only
    `_clip_rect`'s implicit closure ever re-closed — the same implicit closure
    that turned the bbox-clipped Lake Michigan polyline into a bowtie. A chain
    still open after stitching is not a ring and `build_water` refuses it."""
    outers, inners = [], []
    for m in el.get("members", []):
        g = m.get("geometry")
        if not g or len(g) < 2:
            continue
        pts = [(p["lon"], p["lat"]) for p in g if p]
        if len(pts) < 2:
            continue
        (outers if m.get("role") == "outer" else inners).append(pts)
    # stitch open outer pieces (rare; closed member ways already complete)
    def stitch(pieces):
        if not pieces:
            return []
        pieces = [list(p) for p in pieces]
        rings = []
        while pieces:
            cur = pieces.pop(0)
            changed = True
            while changed and cur[0] != cur[-1]:
                changed = False
                for i, p in enumerate(pieces):
                    if not p:
                        continue
                    if p[0] == cur[-1]:
                        cur += p[1:]
                        pieces.pop(i)
                        changed = True
                        break
                    if p[-1] == cur[-1]:
                        cur += list(reversed(p))[1:]
                        pieces.pop(i)
                        changed = True
                        break
                    if p[-1] == cur[0]:
                        cur = p[:-1] + cur
                        pieces.pop(i)
                        changed = True
                        break
                    if p[0] == cur[0]:
                        cur = list(reversed(p))[:-1] + cur
                        pieces.pop(i)
                        changed = True
                        break
            rings.append(cur)
        return rings
    return stitch(outers), stitch(inners)


def parse_float(v):
    if v is None:
        return None
    try:
        return float(str(v).lower().replace("m", "").strip())
    except Exception:  # noqa: BLE001
        return None


def parse_int(v):
    f = parse_float(v)
    if f is None:
        return None
    try:
        return int(round(f))
    except Exception:  # noqa: BLE001
        return None


def veg_class_from_tags(tg):
    """Deterministic OSM veg class (wood|scrub|garden|park|grass|pitch) or None."""
    nat = tg.get("natural", "")
    lc = tg.get("landcover", "")
    lu = tg.get("landuse", "")
    le = tg.get("leisure", "")
    if nat == "wood" or lc == "trees" or lu == "forest":
        return "wood"
    if nat == "scrub" or lc in ("scrub", "shrubbery"):
        return "scrub"
    if le == "garden":
        return "garden"
    if le == "park" or le == "golf_course" or le == "nature_reserve":
        return "park"
    if le == "pitch":
        return "pitch"
    if nat in ("grassland", "heath", "wetland", "shrubbery"):
        return "grass"
    if lc == "grass":
        return "grass"
    if lu in ("meadow", "grass", "farmland", "recreation_ground", "village_green", "orchard", "vineyard", "cemetery"):
        return "grass"
    return None


def load_osm(site):
    d = json.load(open(os.path.join(sites.RAW, site, "osm.json")))
    els = d["data"]["elements"]
    b = {"buildings": [], "trees": [], "tree_rows": [], "hedges": [], "veg_polys": [], "landuse_polys": [], "water": []}
    for e in els:
        tg = e.get("tags", {})
        t = e["type"]
        if t == "way" and "building" in tg:
            b["buildings"].append(e)
            continue
        if t == "node" and tg.get("natural") == "tree":
            b["trees"].append(e)
            continue
        if tg.get("natural") == "tree_row":
            if t == "way" and e.get("geometry"):
                b["tree_rows"].append(e)
            continue
        if tg.get("barrier") == "hedge":
            if t == "way" and e.get("geometry"):
                b["hedges"].append(e)
            continue
        if tg.get("natural") in ("water", "bay") or tg.get("waterway") == "riverbank":
            b["water"].append(e)
        if "landuse" in tg:
            b["landuse_polys"].append(e)
        vc = veg_class_from_tags(tg)
        if vc is not None:
            b["veg_polys"].append((vc, e))
    return b, d["meta"]


# ------------------------------------------------------------- overture parse -
def overture_osm_ref(src_json):
    """Overture sources -> (osm_ref 'way/123', dataset list)."""
    if not src_json:
        return None, []
    try:
        srcs = json.loads(src_json) if isinstance(src_json, str) else src_json
    except Exception:  # noqa: BLE001
        return None, []
    datasets = []
    ref = None
    for s in srcs or []:
        ds = s.get("dataset")
        if ds:
            datasets.append(ds)
        if ds == "OpenStreetMap" and s.get("record_id"):
            rid = s["record_id"].split("@")[0]
            if rid[:1] == "w":
                ref = "way/" + rid[1:]
            elif rid[:1] == "n":
                ref = "node/" + rid[1:]
            elif rid[:1] == "r":
                ref = "relation/" + rid[1:]
    return ref, datasets


def build_buildings(site, osm, osm_meta):
    """Overture primary + OSM fill -> buildings.json records + coverage stats."""
    raw_b = json.load(open(os.path.join(sites.RAW, site, "overture_buildings.json")))
    raw_p = json.load(open(os.path.join(sites.RAW, site, "overture_parts.json")))

    parts_by_bid = collections.defaultdict(list)
    for r in raw_p["rows"]:
        polys = wkb.parse(r["wkb"])
        if not polys:
            continue
        rings = [project_ring(site, p[0]) for p in polys]
        holes = [project_ring(site, h) for p in polys for h in p[1:]]
        parts_by_bid[r["building_id"]].append({
            "height_m": r["height"], "min_height_m": r["min_height"], "num_floors": r["num_floors"],
            "roof_shape": r["roof_shape"], "level": r["level"], "rings": rings, "holes": holes,
        })

    # OSM buildings indexed by way id (projected rings)
    osm_b = {}
    for e in osm["buildings"]:
        g = e.get("geometry") or []
        if len(g) < 4:
            continue
        ring_ll = [(p["lon"], p["lat"]) for p in g]
        if ring_ll[0] == ring_ll[-1]:
            ring_ll = ring_ll[:-1]
        ring = project_ring(site, ring_ll)
        if len(ring) < 3:
            continue
        c = ring_centroid(ring)
        osm_b[e["id"]] = {"id": e["id"], "tags": e.get("tags", {}), "ring": ring, "centroid": c,
                          "area": abs(ring_area(ring))}

    claimed = set()
    records = []
    claimed_by_ref = {}
    disc_r = sites.site_radius(site)
    n_before = 0
    for r in raw_b["rows"]:
        polys = wkb.parse(r["wkb"])
        if not polys:
            continue
        rings = [project_ring(site, p[0]) for p in polys]
        holes = [project_ring(site, h) for p in polys for h in p[1:]]
        # centroid of largest outer ring
        largest = max(rings, key=lambda rr: abs(ring_area(rr)))
        cx, cz = ring_centroid(largest)
        n_before += 1
        if math.hypot(cx, cz) > disc_r:
            continue
        ref, datasets = overture_osm_ref(r.get("sources_json"))
        if ref and ref.startswith("way/"):
            claimed.add(int(ref.split("/")[1]))
        parts = parts_by_bid.get(r["id"], [])
        records.append({
            "id": r["id"],
            "rings": rings,
            "holes": holes,
            "class": r["class"],
            "subtype": r["subtype"],
            "levels": r["num_floors"],
            "height_m": r["height"],
            "min_height_m": r["min_height"],
            "roof_shape": r["roof_shape"],
            "has_parts": bool(r["has_parts"]) if r["has_parts"] is not None else None,
            "parts": parts,
            "landuse": None,
            "osm": None,
            "source": "overture",
            "osm_id": ref,
            "_centroid": (cx, cz),
            "_name": r.get("name"),
            "_facade_material": r.get("facade_material"),
            "_roof_material": r.get("roof_material"),
            "_level": r.get("level"),
            "_area": abs(ring_area(largest)),
        })

    # OSM tags onto Overture records by claimed way id
    by_osm_id = {}
    for rec in records:
        if rec["osm_id"]:
            by_osm_id[rec["osm_id"]] = rec
    for rec in records:
        if rec["osm_id"] and rec["osm_id"].startswith("way/"):
            wid = int(rec["osm_id"].split("/")[1])
            if wid in osm_b:
                rec["osm"] = osm_tags_block(osm_b[wid]["tags"])
                rec["source"] = "overture+osm"

    # OSM-only buildings: not claimed by any Overture source, not a geometric dup
    # spatial hash of Overture centroids (10 m cells)
    grid = collections.defaultdict(list)
    for rec in records:
        cx, cz = rec["_centroid"]
        grid[(int(cx // 10), int(cz // 10))].append(rec)

    def near_overture(c):
        gx, gz = int(c[0] // 10), int(c[1] // 10)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for rec in grid.get((gx + dx, gz + dz), []):
                    if math.hypot(rec["_centroid"][0] - c[0], rec["_centroid"][1] - c[1]) <= 4.0:
                        return rec
        return None

    osm_only = 0
    osm_dup = 0
    for wid, ob in osm_b.items():
        cx, cz = ob["centroid"]
        if math.hypot(cx, cz) > disc_r:
            continue
        if wid in claimed:
            continue
        nrec = near_overture((cx, cz))
        if nrec is not None:
            osm_dup += 1
            if nrec["osm"] is None:
                nrec["osm"] = osm_tags_block(ob["tags"])
                if nrec["source"] == "overture":
                    nrec["source"] = "overture+osm"
            continue
        t = ob["tags"]
        records.append({
            "id": "osm/way/%d" % wid,
            "rings": [ob["ring"]],
            "holes": [],
            "class": None,
            "subtype": None,
            "levels": parse_int(t.get("building:levels")),
            "height_m": parse_float(t.get("height")),
            "min_height_m": None,
            "roof_shape": t.get("roof:shape"),
            "has_parts": None,
            "parts": [],
            "landuse": None,
            "osm": osm_tags_block(t),
            "source": "osm",
            "osm_id": "way/%d" % wid,
            "_centroid": (cx, cz),
            "_name": t.get("name"),
            "_facade_material": t.get("building:material"),
            "_roof_material": t.get("roof:material"),
            "_level": None,
            "_area": ob["area"],
        })
        osm_only += 1

    # landuse context: smallest-area containing landuse polygon (local metres)
    lu_polys = []
    for e in osm["landuse_polys"]:
        rings_ll = []
        if e["type"] == "way" and e.get("geometry"):
            if not is_closed(e["geometry"]):
                continue
            rings_ll = [osm_way_ring(e["geometry"])]
        elif e["type"] == "relation":
            o, inn = relation_rings(e)
            rings_ll = o + inn
            if not o:
                continue
        else:
            continue
        rings = [project_ring(site, rr) for rr in rings_ll if len(rr) >= 3]
        if not rings:
            continue
        bx = rings_bbox(rings)
        if bx[2] < -disc_r or bx[0] > disc_r or bx[3] < -disc_r or bx[1] > disc_r:
            continue
        lu_polys.append({"landuse": e["tags"]["landuse"], "rings": rings,
                         "bbox": bx, "area": abs(ring_area(rings[0]))})
    for rec in records:
        cx, cz = rec["_centroid"]
        best = None
        for p in lu_polys:
            bx = p["bbox"]
            if not (bx[0] <= cx <= bx[2] and bx[1] <= cz <= bx[3]):
                continue
            if point_in_rings(cx, cz, p["rings"]):
                if best is None or p["area"] < best["area"]:
                    best = p
        rec["landuse"] = best["landuse"] if best else None

    # finalize: drop private fields, order deterministically by id
    for rec in records:
        rec.pop("_centroid", None)
    records.sort(key=lambda r: r["id"])

    stats = {
        "overture_rows_in_bbox": n_before,
        "overture_buildings_in_disc": sum(1 for r in records if r["source"].startswith("overture")),
        "osm_buildings_in_disc_by_centroid": sum(1 for ob in osm_b.values() if math.hypot(*ob["centroid"]) <= disc_r),
        "osm_buildings_fetched_around": len(osm_b),
        "osm_only_added": osm_only,
        "osm_duplicates_matched_by_centroid": osm_dup,
        "matched_osm_ref": sum(1 for r in records if r["source"] == "overture+osm"),
        "total_buildings": len(records),
        "osm_only_way_ids": sorted("way/%d" % w for w, ob in osm_b.items() if math.hypot(*ob["centroid"]) <= disc_r),
    }
    return records, stats


def osm_tags_block(t):
    return {
        "building": t.get("building"),
        "levels": parse_int(t.get("building:levels")),
        "height": parse_float(t.get("height")),
        "roof_shape": t.get("roof:shape"),
        "material": t.get("building:material"),
        "roof_material": t.get("roof:material"),
        "name": t.get("name"),
    }


def pick_view(records, roads, clearance_min=6.0, max_dist=120.0):
    """Deterministic observer viewpoint for a site (Wave 11 Phase 5).

    The fixtures are baked around each site centre, but two of the four
    centres (chicago_res, chicago_ind) fall *inside* a building footprint, so
    a camera at the local origin would sit inside walls. Rule: sample every
    drivable road (footways skipped) every 5 m within `max_dist` of the
    centre, keep samples with >= `clearance_min` m to every building edge,
    and pick the minimum of `distance_from_centre + class_penalty`. The
    returned `yaw_deg` is the road heading through that point (0 = north =
    -z, positive = east = +x) so street captures look down the street.
    """
    import math

    def pip(x, z, ring):
        inside = False
        n = len(ring)
        j = n - 1
        for i in range(n):
            xi, zi = ring[i]
            xj, zj = ring[j]
            if ((zi > z) != (zj > z)) and (x < (xj - xi) * (z - zi) / (zj - zi + 1e-30) + xi):
                inside = not inside
            j = i
        return inside

    def seg_closest(px, pz, ax, az, bx, bz):
        dx, dz = bx - ax, bz - az
        L = dx * dx + dz * dz
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / L))
        qx, qz = ax + t * dx, az + t * dz
        return math.hypot(px - qx, pz - qz), qx, qz

    rings = [r["rings"][0] for r in records if r.get("rings")]
    penalty = {"living_street": 0, "residential": 0, "tertiary": 0, "unclassified": 10,
               "secondary": 20, "service": 40, "primary": 60}
    best = None
    for r in roads or []:
        cls = r.get("class")
        if cls not in penalty:
            continue
        pts = r["points_xz"]
        for i in range(0, len(pts) - 2, 2):
            ax, az, bx, bz = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
            L = math.hypot(bx - ax, bz - az)
            steps = max(1, int(L // 5))
            for k in range(steps + 1):
                t = k / steps
                qx, qz = ax + (bx - ax) * t, az + (bz - az) * t
                d0 = math.hypot(qx, qz)
                if d0 > max_dist:
                    continue
                if any(pip(qx, qz, rg) for rg in rings):
                    continue
                cl = 1e9
                for rg in rings:
                    n = len(rg)
                    for j in range(n):
                        dd = seg_closest(qx, qz, rg[j][0], rg[j][1], rg[(j + 1) % n][0], rg[(j + 1) % n][1])[0]
                        if dd < cl:
                            cl = dd
                if cl < clearance_min:
                    continue
                key = (round(d0 + penalty[cls], 3), round(d0, 3), r["id"], round(qx, 2), round(qz, 2))
                if best is None or key < best[0]:
                    yaw = math.degrees(math.atan2(bx - ax, -(bz - az)))
                    best = (key, {"x": round(qx, 2), "z": round(qz, 2), "yaw_deg": round(yaw, 1),
                                  "road_class": cls, "road_id": r["id"], "clearance_m": round(cl, 2),
                                  "rule": "nearest drivable road sample (>=%.0f m clearance, <=%.0f m)" % (clearance_min, max_dist)})
    if best is None:
        return {"x": 0.0, "z": 0.0, "yaw_deg": 0.0, "road_class": "", "road_id": "", "clearance_m": 0.0,
                "origin_in_building": any(pip(0.0, 0.0, rg) for rg in rings),
                "rule": "no road sample with clearance; origin fallback"}
    v = best[1]
    v["origin_in_building"] = any(pip(0.0, 0.0, rg) for rg in rings)
    return v


def coverage_stats(records):
    def present(key, pred=None):
        n = 0
        for r in records:
            v = r.get(key)
            if v is None:
                continue
            if pred is not None and not pred(v):
                continue
            n += 1
        return n

    ov = [r for r in records if r["source"].startswith("overture")]
    out = {
        "n_total": len(records),
        "n_overture": len(ov),
        "n_osm_only": sum(1 for r in records if r["source"] == "osm"),
        "overture": {
            "class": present("class"), "subtype": present("subtype"),
            "height_m": present("height_m"), "levels": present("levels"),
            "min_height_m": present("min_height_m"), "roof_shape": present("roof_shape"),
            "has_parts_true": sum(1 for r in ov if r.get("has_parts")), "has_parts_false": sum(1 for r in ov if r.get("has_parts") is False),
            "parts_records": sum(len(r["parts"]) for r in ov),
            "buildings_with_parts": sum(1 for r in ov if r["parts"]),
            "parts_with_height": sum(1 for r in ov for p in r["parts"] if p["height_m"] is not None),
            "parts_with_min_height": sum(1 for r in ov for p in r["parts"] if p["min_height_m"] is not None),
            "parts_with_num_floors": sum(1 for r in ov for p in r["parts"] if p["num_floors"] is not None),
            "landuse": sum(1 for r in ov if r["landuse"]),
        },
        "osm": {
            "n": sum(1 for r in records if r["osm"]),
            "building_tag": sum(1 for r in records if r["osm"] and r["osm"].get("building")),
            "levels": sum(1 for r in records if r["osm"] and r["osm"].get("levels") is not None),
            "height": sum(1 for r in records if r["osm"] and r["osm"].get("height") is not None),
            "roof_shape": sum(1 for r in records if r["osm"] and r["osm"].get("roof_shape")),
            "material": sum(1 for r in records if r["osm"] and r["osm"].get("material")),
        },
        "parts_kinds": dict(collections.Counter(p.get("kind") for r in records for p in r["parts"])),
        "classes": dict(collections.Counter(r["class"] for r in records if r["class"]).most_common(14)),
        "osm_building_tags": dict(collections.Counter(r["osm"]["building"] for r in records if r["osm"] and r["osm"].get("building")).most_common(14)),
    }
    for k in ("class", "subtype", "height_m", "levels", "min_height_m", "roof_shape"):
        out["overture"]["%s_pct" % k] = round(100.0 * out["overture"][k] / max(out["n_overture"], 1), 1)
    for k in ("building_tag", "levels", "height", "roof_shape", "material"):
        out["osm"]["%s_pct" % k] = round(100.0 * out["osm"][k] / max(out["osm"]["n"], 1), 1)
    return out


def assign_part_kinds(records):
    """kind: tower / podium / part from measured part height vs building height."""
    for r in records:
        parts = r["parts"]
        if not parts:
            continue
        bld_h = r["height_m"]
        effs = []
        for p in parts:
            if p["height_m"] is not None:
                effs.append(p["height_m"])
            elif p["num_floors"] is not None:
                effs.append(p["num_floors"] * 3.1)
            else:
                effs.append(None)
        known = [e for e in effs if e is not None]
        if bld_h is None and known:
            bld_h = max(known)
        for p, eff in zip(parts, effs):
            if eff is None or not bld_h:
                p["kind"] = "part"
            elif eff >= 0.8 * bld_h:
                p["kind"] = "tower"
            elif eff <= 0.35 * bld_h:
                p["kind"] = "podium"
            else:
                p["kind"] = "part"
        for p in parts:
            p["kind"] = p["kind"]
            p.pop("level", None)
            p.pop("roof_shape", None)
            # contract keys first; num_floors kept as measured storeys
            ordered = {k: p[k] for k in ("kind", "rings", "holes", "height_m", "min_height_m", "num_floors")}
            p.clear()
            p.update(ordered)


# ------------------------------------------------------------------ veg grid -
# Wave 17 P3: lakefront surface level per site (metres above the local datums;
# Chicago lakefront = 175.8 m IGLD) and small-water cutoff (matches plasma water
# MIN_AREA_M2).
WATER_LEVEL_M = {"chicago_lake": 175.8}
WATER_MIN_AREA_M2 = 4.0


def _clip_rect(ring, half):
    """Sutherland-Hodgman clip of an (x, z) ring to the square [-half, half]^2."""
    def clip(pts, inside, cross):
        out = []
        if not pts:
            return out
        prev = pts[-1]
        pin = inside(prev)
        for p in pts:
            pin2 = inside(p)
            if pin2:
                if not pin:
                    out.append(cross(prev, p))
                out.append(p)
            elif pin:
                out.append(cross(prev, p))
            prev, pin = p, pin2
        return out
    def cross_v(a, b, x):
        t = (x - a[0]) / (b[0] - a[0])
        return (x, a[1] + t * (b[1] - a[1]))
    def cross_h(a, b, z):
        t = (z - a[1]) / (b[1] - a[1])
        return (a[0] + t * (b[0] - a[0]), z)
    cur = list(ring)
    cur = clip(cur, lambda p: p[0] >= -half, lambda a, b: cross_v(a, b, -half))
    cur = clip(cur, lambda p: p[0] <= half, lambda a, b: cross_v(a, b, half))
    cur = clip(cur, lambda p: p[1] >= -half, lambda a, b: cross_h(a, b, -half))
    cur = clip(cur, lambda p: p[1] <= half, lambda a, b: cross_h(a, b, half))
    return cur


def _ring_area(ring):
    n = len(ring)
    if n < 3:
        return 0.0
    acc = 0.0
    for i in range(n):
        x0, z0 = ring[i]
        x1, z1 = ring[(i + 1) % n]
        acc += x0 * z1 - x1 * z0
    return abs(acc) * 0.5


def _ring_closed(ring):
    """A stitched multipolygon ring is only a ring when it closes on itself."""
    return len(ring) >= 4 and ring[0] == ring[-1]


def _seg_cross(a, b, c, d):
    """Proper crossing of segments ab and cd: their orientations are strictly
    opposite on both sides. Touching endpoints and collinear runs are NOT
    reported — Sutherland-Hodgman clipping legitimately leaves the clipped ring
    walking along the clip edges more than once, so collinear overlap is a
    clipping artifact, not a malformed ring."""
    def orient(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        if abs(v) < 1e-9:
            return 0
        return 1 if v > 0 else -1
    o1, o2 = orient(a, b, c), orient(a, b, d)
    o3, o4 = orient(c, d, a), orient(c, d, b)
    return bool(o1 and o2 and o3 and o4 and o1 != o2 and o3 != o4)


def ring_self_intersects(ring):
    """True when a closed (x, z) ring crosses itself (non-adjacent segments)."""
    n = len(ring)
    if n < 4:
        return False
    if ring[0] == ring[-1]:
        n -= 1
        ring = ring[:n]
    segs = [(ring[i], ring[(i + 1) % n]) for i in range(n)]
    for i in range(n):
        a, b = segs[i]
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue                      # adjacent segments share a vertex
            c, d = segs[j]
            if _seg_cross(a, b, c, d):
                return True
    return False


def _water_ring_ok(el, role, ring, skipped):
    """Guard an OSM water ring before it is clipped and written (KI-W17-9).

    `extract_osm`'s first query ended with `out body geom(bbox)`, so Overpass
    bbox-clipped relation member geometry: nulls were dropped and `relation_rings`
    stitched the surviving pieces into ONE unclosed polyline, which `_clip_rect`
    then closed implicitly — a self-intersecting bowtie over the city. An unclosed
    ring is refused here instead of being written to water.json."""
    if _ring_closed(ring):
        return True
    skipped[role + "_open"] += 1
    if role == "outer":
        print("build_water: %s/%s OUTER ring NOT CLOSED (%d pts, first != last) — skipped: "
              "malformed relation geometry (re-fetch water relations with `out body geom` "
              "and no bbox)" % (el.get("type"), el.get("id"), len(ring)), flush=True)
    return False


def build_water(site, osm):
    """Water bodies for a site bundle from the Overpass extract: closed ways and
    multipolygon relations tagged natural=water / waterway=riverbank /
    natural=bay, projected to local metres, clipped to the site square
    (radius * 1.05) and dropped below WATER_MIN_AREA_M2. Writes bodies with a
    body-level `level_m` (site lake level; None elsewhere). Malformed relation
    rings — unclosed after stitching, or self-crossing once clipped — are
    skipped with a printed warning (KI-W17-9)."""
    r = sites.site_radius(site)
    level = WATER_LEVEL_M.get(site)
    half = r * 1.05
    bodies = []
    for el in osm.get("water", []):
        tg = el.get("tags") or {}
        cls = None
        if tg.get("natural") == "water":
            cls = tg.get("water") or "lake"
        elif tg.get("waterway") == "riverbank":
            cls = "riverbank"
        elif tg.get("natural") == "bay":
            cls = "bay"
        if cls is None:
            continue
        polys = []
        if el.get("type") == "way":
            g = el.get("geometry") or []
            g = [pt for pt in g if pt]
            if len(g) >= 4 and g[0]["lat"] == g[-1]["lat"] and g[0]["lon"] == g[-1]["lon"]:
                ring = project_ring(site, [(pt["lon"], pt["lat"]) for pt in g[:-1]])
                ring = _clip_rect(ring, half)
                if len(ring) >= 3 and _ring_area(ring) >= WATER_MIN_AREA_M2:
                    polys.append({"exterior": [[round(x, 2), round(z, 2)] for x, z in ring], "holes": []})
        elif el.get("type") == "relation":
            outers, inners = relation_rings(el)
            hole_rings = []
            skipped = {"inner_open": 0, "inner_cross": 0, "outer_open": 0, "outer_cross": 0}
            for h in inners:
                if not _water_ring_ok(el, "inner", h, skipped):
                    continue
                hr = _clip_rect(project_ring(site, h), half)
                if len(hr) >= 3 and ring_self_intersects(hr):
                    skipped["inner_cross"] += 1
                    continue
                if len(hr) >= 3 and _ring_area(hr) >= WATER_MIN_AREA_M2:
                    hole_rings.append([[round(x, 2), round(z, 2)] for x, z in hr])
            for o in outers:
                if not _water_ring_ok(el, "outer", o, skipped):
                    continue
                orr = _clip_rect(project_ring(site, o), half)
                if len(orr) >= 3 and ring_self_intersects(orr):
                    skipped["outer_cross"] += 1
                    print("build_water: %s/%s OUTER ring SELF-CROSSES after clip (%d pts) — skipped"
                          % (el.get("type"), el.get("id"), len(orr)), flush=True)
                    continue
                if len(orr) >= 3 and _ring_area(orr) >= WATER_MIN_AREA_M2:
                    polys.append({"exterior": [[round(x, 2), round(z, 2)] for x, z in orr],
                                  "holes": hole_rings})
            if any(skipped.values()):
                print("build_water: %s/%s skipped malformed rings: %s"
                      % (el.get("type"), el.get("id"),
                         ", ".join("%s=%d" % (k, v) for k, v in sorted(skipped.items()) if v)), flush=True)
        if polys:
            bodies.append({"id": "%s/%s" % (el.get("type"), el.get("id")), "class": cls,
                           "name": tg.get("name"), "level_m": level, "polys": polys})
    return {"site": site, "level_m": level, "min_area_m2": WATER_MIN_AREA_M2,
            "bodies": bodies,
            "counts": {"bodies": len(bodies),
                       "polygons": sum(len(b["polys"]) for b in bodies),
                       "by_class": {c: sum(1 for b in bodies if b["class"] == c) for c in sorted({b["class"] for b in bodies})}}}


def build_veg(site, osm, wc_raw, water_bundle=None):
    half = sites.HALF_EXTENT_M
    grid = [[None] * SUB_N for _ in range(SUB_N)]   # [sz][sx] -> class key
    sub = sites.SUB_M

    def poly_cells(rings, cb):
        # outer rings (index 0 of each polygon) handled by caller; rings here = all rings
        bx = rings_bbox(rings)
        sx0 = max(0, int(math.floor((bx[0] + half) / sub)))
        sx1 = min(SUB_N - 1, int(math.floor((bx[2] + half) / sub)))
        sz0 = max(0, int(math.floor((bx[1] + half) / sub)))
        sz1 = min(SUB_N - 1, int(math.floor((bx[3] + half) / sub)))
        for sz in range(sz0, sz1 + 1):
            pz = -half + (sz + 0.5) * sub
            row = grid[sz]
            for sx in range(sx0, sx1 + 1):
                px = -half + (sx + 0.5) * sub
                if point_in_rings(px, pz, rings):
                    cb(sx, sz)

    # Wave 17 KI-W17-10: water mask from the baked water bodies (the `build_water`
    # polygons, local metres; exterior + holes, even-odd). Cells whose centre is
    # inside a water polygon are water cells (dominant_class `water`, trees_per_ha
    # 0) and tree points / tree-row samples inside a water ring are dropped, so no
    # trees stand in the harbour basin or the river.
    water_rings = []
    for body in (water_bundle or {}).get("bodies", []):
        for poly in body.get("polys", []):
            water_rings.append([poly["exterior"]] + list(poly.get("holes", [])))

    def in_water(x, z):
        for rings in water_rings:
            if point_in_rings(x, z, rings):
                return True
        return False

    water_sub = [[False] * SUB_N for _ in range(SUB_N)]
    for rings in water_rings:
        bx = rings_bbox(rings)
        sx0 = max(0, int(math.floor((bx[0] + half) / sub)))
        sx1 = min(SUB_N - 1, int(math.floor((bx[2] + half) / sub)))
        sz0 = max(0, int(math.floor((bx[1] + half) / sub)))
        sz1 = min(SUB_N - 1, int(math.floor((bx[3] + half) / sub)))
        for sz in range(sz0, sz1 + 1):
            pz = -half + (sz + 0.5) * sub
            wrow = water_sub[sz]
            for sx in range(sx0, sx1 + 1):
                px = -half + (sx + 0.5) * sub
                if in_water(px, pz):
                    wrow[sx] = True

    for vc, e in osm["veg_polys"]:
        prio = CLASS_PRIORITY[vc]
        if e["type"] == "way":
            g = e.get("geometry") or []
            if not is_closed(g):
                continue
            rings = [project_ring(site, osm_way_ring(g))]
        elif e["type"] == "relation":
            o, inn = relation_rings(e)
            if not o:
                continue
            rings = [project_ring(site, rr) for rr in o if len(rr) >= 3] + \
                    [project_ring(site, rr) for rr in inn if len(rr) >= 3]
        else:
            continue
        if not rings:
            continue
        # only polygons that touch the grid
        bx = rings_bbox(rings)
        if bx[2] < -half or bx[0] > half or bx[3] < -half or bx[1] > half:
            continue

        def cb(sx, sz, vc=vc, prio=prio):
            cur = grid[sz][sx]
            if cur is None or CLASS_PRIORITY[cur] < prio:
                grid[sz][sx] = vc
        poly_cells(rings, cb)

    # OSM trees
    pts = []
    dropped_pts = 0
    for e in osm["trees"]:
        lat, lon = e.get("lat"), e.get("lon")
        if lat is None or lon is None:
            t = e.get("tags", {})
            continue
        x, z = sites.project(site, lat, lon)
        if abs(x) > half or abs(z) > half:
            continue
        if in_water(x, z):
            dropped_pts += 1
            continue
        tg = e.get("tags", {})
        crown = parse_float(tg.get("crown_diameter"))
        h = parse_float(tg.get("height"))
        pts.append((x, z, crown, h, tg.get("species"), tg.get("leaf_type")))
    pts.sort(key=lambda p: (p[0], p[1]))

    # tree_rows and hedges: polylines in local metres
    def polyline_ll(e):
        return [(g["lon"], g["lat"]) for g in e["geometry"]]

    tree_rows = []
    hedge_lines = []
    for e in osm["tree_rows"]:
        ll = polyline_ll(e)
        if len(ll) < 2:
            continue
        tr = [project_ring(site, [p])[0] for p in ll]
        # keep rows intersecting the grid square (clip by bbox filter; keep vertices inside)
        if all(abs(x) > half or abs(z) > half for x, z in tr):
            continue
        tree_rows.append(tr)
    for e in osm["hedges"]:
        ll = polyline_ll(e)
        if len(ll) < 2:
            continue
        hl = [project_ring(site, [p])[0] for p in ll]
        if all(abs(x) > half or abs(z) > half for x, z in hl):
            continue
        hedge_lines.append(hl)

    # length per 250 m cell (5 m sampling along each polyline, midpoint rule)
    def lengths_by_cell(lines, skip_water=False):
        L = collections.defaultdict(float)
        for line in lines:
            for i in range(len(line) - 1):
                x0, z0 = line[i]
                x1, z1 = line[i + 1]
                seg = math.hypot(x1 - x0, z1 - z0)
                if seg <= 0:
                    continue
                n = max(1, int(math.ceil(seg / 5.0)))
                ds = seg / n
                for k in range(n):
                    t = (k + 0.5) / n
                    xm = x0 + (x1 - x0) * t
                    zm = z0 + (z1 - z0) * t
                    if abs(xm) >= half or abs(zm) >= half:
                        continue
                    if skip_water and in_water(xm, zm):
                        continue
                    ix = int((xm + half) // sites.CELL_M)
                    iz = int((zm + half) // sites.CELL_M)
                    ix = min(max(ix, 0), sites.NX - 1)
                    iz = min(max(iz, 0), sites.NZ - 1)
                    L[iz * sites.NX + ix] += ds
        return L

    row_len_cell = lengths_by_cell(tree_rows, skip_water=True)
    hedge_len_cell = lengths_by_cell(hedge_lines)
    hedge_m = sum(math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1])
                  for line in hedge_lines for i in range(len(line) - 1))

    # per-cell accumulators
    n_cells = sites.NX * sites.NZ
    cell_area_ha = (sites.CELL_M * sites.CELL_M) / 10000.0
    pts_by_cell = [[] for _ in range(n_cells)]
    for p in pts:
        ix = min(max(int((p[0] + half) // sites.CELL_M), 0), sites.NX - 1)
        iz = min(max(int((p[1] + half) // sites.CELL_M), 0), sites.NZ - 1)
        pts_by_cell[iz * sites.NX + ix].append(p)

    cells = []
    water_cells_n = 0
    water_trees_removed = 0.0
    for iz in range(sites.NZ):
        for ix in range(sites.NX):
            idx = iz * sites.NX + ix
            # OSM rasterised cover fractions from 10 x 10 subcells
            cls_counts = collections.Counter()
            for sz in range(iz * SUBS_PER_CELL, (iz + 1) * SUBS_PER_CELL):
                row = grid[sz]
                for sx in range(ix * SUBS_PER_CELL, (ix + 1) * SUBS_PER_CELL):
                    c = row[sx]
                    if c is not None:
                        cls_counts[c] += 1
            nsub = SUBS_PER_CELL * SUBS_PER_CELL
            osm_fracs = {k: round(v / nsub, 4) for k, v in cls_counts.items()}
            # water mask fraction from the baked water polygons (subcell centres)
            wsub = 0
            for sz in range(iz * SUBS_PER_CELL, (iz + 1) * SUBS_PER_CELL):
                wrow = water_sub[sz]
                for sx in range(ix * SUBS_PER_CELL, (ix + 1) * SUBS_PER_CELL):
                    if wrow[sx]:
                        wsub += 1
            water_frac = round(wsub / nsub, 4)
            water_cell = False
            if water_rings:
                cx = -half + (ix + 0.5) * sites.CELL_M
                cz = -half + (iz + 0.5) * sites.CELL_M
                water_cell = in_water(cx, cz)
            osm_veg_cover = round(sum(cls_counts.values()) / nsub, 4)
            osm_weighted = sum((v / nsub) * CLASS_FACTOR[k] for k, v in cls_counts.items())
            # WorldCover
            wcell = wc_raw["cells"][idx]
            fr = wcell["class_fracs"]
            wc_valid = wcell["px_valid"] > 0
            wc_tree = fr["tree"]
            wc_veg = fr["tree"] + fr["shrub"] + fr["grass"]
            # point density
            plist = pts_by_cell[idx]
            points_per_ha = len(plist) / cell_area_ha
            cover_score = max(osm_weighted, wc_tree)
            cover_per_ha = BASE_DENSITY_PER_HA * cover_score
            trees_per_ha = max(points_per_ha, cover_per_ha)
            veg_fraction = max(osm_veg_cover, wc_veg if wc_valid else 0.0)
            # dominant class
            veg_c = {"tree": fr["tree"], "shrub": fr["shrub"], "grass": fr["grass"]}
            if max(veg_c.values()) >= 0.15:
                dominant = max(veg_c, key=lambda k: veg_c[k])
            elif wc_valid:
                dominant = max(WC_KEYS, key=lambda k: fr[k])
            else:
                dominant = "grass"
            # mean crown: OSM crown_diameter (>=3) else OSM height*0.55 (>=3) else prior
            crowns = [p[2] for p in plist if p[2] is not None]
            hs = [p[3] for p in plist if p[3] is not None]
            crown_src = None
            # dominant *vegetation* class drives the crown prior (a built cell with
            # a few street trees still has tree crowns)
            veg_dom = max(veg_c, key=lambda k: veg_c[k])
            if len(crowns) >= 3:
                mean_crown = sum(crowns) / len(crowns)
                crown_src = "osm_crown_diameter"
            elif len(hs) >= 3:
                mean_crown = 0.55 * sum(hs) / len(hs)
                crown_src = "osm_height_x0.55"
            elif veg_c[veg_dom] >= 0.05:
                mean_crown = CROWN_PRIOR.get(veg_dom, 0.0)
                crown_src = "class_prior:" + veg_dom
            else:
                mean_crown = 0.0
                crown_src = "none"
            if water_cell:
                # KI-W17-10: a cell whose centre lies in water carries no trees
                # and is classed water, so the scatter never seats trees in the basin.
                water_cells_n += 1
                water_trees_removed += trees_per_ha * cell_area_ha
                trees_per_ha = 0.0
                dominant = "water"
            cells.append({
                "trees_per_ha": round(trees_per_ha, 2),
                "veg_fraction": round(veg_fraction, 4),
                "dominant_class": dominant,
                "mean_crown_m": round(mean_crown, 2),
                "class_fracs": fr,
                "water_frac": water_frac,
                "source": "osm+worldcover" if wc_valid else "osm",
                "points_per_ha": round(points_per_ha, 2),
                "cover_per_ha": round(cover_per_ha, 2),
                "wc_tree_frac": round(wc_tree, 4),
                "osm_veg_cover": osm_veg_cover,
                "osm_fracs": osm_fracs,
                "osm_points": len(plist),
                "osm_tree_row_m": round(row_len_cell.get(idx, 0.0), 1),
                "osm_hedge_m": round(hedge_len_cell.get(idx, 0.0), 1),
                "crown_source": crown_src,
            })

    tree_points = [[round(p[0], 1), round(p[1], 1),
                    round(p[2], 1) if p[2] is not None else None,
                    round(p[3], 1) if p[3] is not None else None,
                    p[4], p[5]] for p in pts]
    veg = {
        "cell_m": sites.CELL_M,
        "origin_x": -half,
        "origin_z": -half,
        "nx": sites.NX,
        "nz": sites.NZ,
        "index": "iz*nx+ix ; cell (ix,iz) covers x in [origin_x+ix*cell_m, +cell_m), z south likewise; iz=0 is the north row",
        "rules": {
            "base_density_per_ha": BASE_DENSITY_PER_HA,
            "class_factor": CLASS_FACTOR,
            "trees_per_ha": "max(points_per_ha, base_density * max(osm_weighted_cover, worldcover_tree_frac))",
            "veg_fraction": "max(osm_veg_polygon_cover, worldcover(tree+shrub+grass))",
            "mean_crown": "mean osm crown_diameter (>=3 pts) else 0.55*mean osm height (>=3) else prior of dominant veg class if its frac >= 0.05 (tree 6.5, shrub 2.0), else 0",
            "crown_prior_m": CROWN_PRIOR,
            "water_frac": "fraction of 10x10 subcell centres inside a baked water polygon (build_water bodies, exterior minus holes); a cell whose centre lies in water is dominant_class `water` with trees_per_ha 0 (KI-W17-10)",
            "tree_points": "OSM tree points inside a water polygon are dropped (KI-W17-10)",
            "subcell_m": sites.SUB_M,
            "tree_point_tuple": "[x, z, crown_m, height_m, species, leaf_type] (first five per contract; leaf_type appended for the species-mix resolver)",
        },
        "cells": cells,
        "tree_points": tree_points,
        "tree_rows": tree_rows,
        "hedge_m": round(hedge_m, 1),
        "hedges": hedge_lines,
    }
    stats = {
        "cells": len(cells),
        "osm_veg_polygons": len(osm["veg_polys"]),
        "osm_trees": len(tree_points),
        "osm_tree_rows": len(tree_rows),
        "tree_row_m": round(sum(math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1])
                                for line in tree_rows for i in range(len(line) - 1)), 1),
        "hedge_m": round(hedge_m, 1),
        "cells_with_osm_points": sum(1 for c in cells if c["osm_points"] > 0),
        "cells_trees_per_ha_max": max(c["trees_per_ha"] for c in cells),
        "cells_trees_per_ha_mean": round(sum(c["trees_per_ha"] for c in cells) / len(cells), 2),
        "cells_veg_fraction_mean": round(sum(c["veg_fraction"] for c in cells) / len(cells), 4),
        "dominant_class_counts": dict(collections.Counter(c["dominant_class"] for c in cells)),
        "crown_source_counts": dict(collections.Counter(c["crown_source"] for c in cells)),
        "tree_point_leaf_type": dict(collections.Counter(p[5] for p in tree_points if p[5])),
        "tree_point_species": dict(collections.Counter(p[4] for p in tree_points if p[4])),
        "tree_tag_coverage": {
            "n": len(tree_points),
            "crown_diameter": sum(1 for p in tree_points if p[2] is not None),
            "height": sum(1 for p in tree_points if p[3] is not None),
            "species": sum(1 for p in tree_points if p[4]),
            "leaf_type": sum(1 for p in tree_points if p[5]),
        },
        "osm_veg_poly_by_class": dict(collections.Counter(vc for vc, _ in osm["veg_polys"])),
        "osm_landuse_polys": dict(collections.Counter(e["tags"]["landuse"] for e in osm["landuse_polys"]).most_common(12)),
        "cells_by_veg_fraction_over_0.5": sum(1 for c in cells if c["veg_fraction"] >= 0.5),
        "cells_trees_per_ha_zero": sum(1 for c in cells if c["trees_per_ha"] == 0),
        "water_cells": water_cells_n,
        "water_trees_removed_implied": round(water_trees_removed, 1),
        "tree_points_dropped_in_water": dropped_pts,
    }
    return veg, stats


# ------------------------------------------------------------------- outputs --
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


SOURCES_MD = """# Skies Above — location data — data sources (site `{site}`)

Centre `{lat}, {lon}`; building disc {radius:.0f} m; vegetation grid {cell:.0f} m cells over the ±{half:.0f} m DEM square.
Baked {ran_at} by `tools/loc_bake` (`{tool}`). Regenerate with `tools/loc_bake/README.md`.

| Dataset | Layer / query | Licence | Attribution line for NOTICE | Records |
|---|---|---|---|---|
| Overture Maps Buildings | release `{release}`, `theme=buildings/type=building` (+ `building_part`), bbox {bbox} | **{ov_license}** (as published in the STAC collection for this release; Overture's other themes are CDLA-Permissive-2.0) | "Contains data from Overture Maps Foundation, Buildings theme, release {release} ({ov_license}). © Overture Maps Foundation, 2025." | {n_ov} buildings (overture), {n_parts} part rows |
| OpenStreetMap (Overpass) | `overpass-api.de`, `out tags geom`, osm_base {osm_ts} | ODbL 1.0 | "© OpenStreetMap contributors, ODbL 1.0 — https://www.openstreetmap.org/copyright" | {n_osm} buildings, {n_trees} trees, {n_veg} veg polygons |
| OpenStreetMap roads (Overpass) | `way["highway"~(residential|tertiary|secondary|primary|service|unclassified|footway|living_street)](around:350)`, `out tags geom`, osm_base {roads_ts} | ODbL 1.0 | same OSM attribution | {n_roads} roads {road_classes} |
| ESA WorldCover 10 m v100 (2020) | `{esa_tile}` (CC BY 4.0) | CC BY 4.0 | "ESA WorldCover 10 m 2020 v100 © ESA WorldCover project 2020 / Contains modified Copernicus Sentinel data (2020) processed by ESA WorldCover consortium" | {n_cells} cells (class fractions) |
| Mapzen terrarium DEM (zoom 14) | elevation-tiles-prod, tiles `{n_dem}` at `tests/fixtures/dem/{site}/` (committed) | Mapzen/OpenStreetMap attribution | "Elevation tiles: Mapzen Terrarium, https://registry.opendata.aws/terrain-tiles/" | {n_dem} tiles / {dem_bytes:,} B |

**Licence note (measured, not assumed):** the STAC collection
`https://stac.overturemaps.org/{release}/buildings/building/collection.json`
declares `"license": "{ov_license}"`. Overture's buildings theme for this release is
ODbL-1.0 (other Overture themes publish CDLA-Permissive-2.0); every extracted row's
`sources[]` is also `OpenStreetMap / ODbL-1.0`. ODbL is an attribution + share-alike
licence, so this derived bundle stays ODbL and is attributed in NOTICE.

**Layers actually in the fixture.**
`buildings.json` (Overture `building` rows + `building_part` rows + OSM fill-in): Overture fields `class, subtype, height, num_floors (JSON key levels), min_height, roof_shape, has_parts`, the footprint `rings`/`holes`, `parts` (kind/rings/height/min_height/num_floors), the containing OSM `landuse` tag, and the linked OSM tags (`osm`: building, levels, height, roof_shape, material, roof_material, name); `source` = `overture|overture+osm|osm`; `osm_id` kept for traceability. Not present in the data: Overture `roof_shape` and `min_height` are null on every building at all four sites (measured, spike 0c), `has_parts` is true on the Loop only.
`veg_density.json` (OSM polygons/points + ESA WorldCover class fractions): `{{cell_m, origin_x, origin_z, nx, nz, index, rules, cells[], tree_points[], tree_rows[], hedge_m, hedges[]}}`; each cell `{{trees_per_ha, veg_fraction, dominant_class, mean_crown_m, class_fracs: {{tree, shrub, grass, water, built, bare}}, source, points_per_ha, cover_per_ha, wc_tree_frac, osm_veg_cover, osm_fracs, osm_points, osm_tree_row_m, osm_hedge_m, crown_source}}`. OSM tree tags are near-empty (`crown_diameter` 0 %, `species` 0 %, `height` 0.07 %) so `mean_crown_m` is a class prior (tree 6.5 m, shrub 2.0 m) on nearly every cell. `tree_points` rows are `[x, z, crown_m, height_m, species, leaf_type?]` — the first five are the contract tuple; the 6th (`leaf_type`) is an **optional** element kept for the species-mix resolver (present on ~10 % of Chicago trees, absent elsewhere; `null` when untagged).
`site.json`: `{{name, lat, lon, radius_m, dem_zoom, frame, bake: {{tool, overture_release, overpass_server, overpass_timestamp, esa_layer, ran_at}}, counts}}`. `roads.json` (Wave 11 Phase 5.2, `extract_roads.py`): `{{site, radius_m, frame, class_order, width_hint_m, lane_class, counts, overpass, roads[]}}`; each road `{{id ("way/<osm id>"), class (highway tag), lane_class (terrain LANE_CLASS_* 0..7), oneway (bool), name, width_m (hint: OSM width tag when present else terrain class default), width_source ("tag"|"class"), points_xz (flat [x0,z0,...] local metres, ways sorted by OSM id)}}`; shared OSM junction vertices project to identical coordinates, so the app road network joins by shared vertices (no node ids in `out geom`). DEM tiles ship separately under `tests/fixtures/dem/{site}/` (`<z>_<x>_<y>.png`).

**Not included (validation only, never in this bundle):** GlobalBuildingAtlas
`GBA.LoD1` / `GBA.Height` (CC BY-NC 4.0) — `gba_validate.py` / `gba_compare.py` are
validation-only tools that write `tools/loc_bake/validation/gba_validation.{{json,md}}`
(gitignored) and `raw/gba_*_heights.json`; they never write a bundle. No `gba_*` field
exists in `buildings.json` or `veg_density.json`.

Raw extracts sha256: `bake_manifest.json` (`raw_sha256`; raw extracts are gitignored).
"""


def main():
    only = sys.argv[1:] or list(sites.SITES)
    os.makedirs(sites.OUT, exist_ok=True)
    manifest = {"tool": sites.TOOL_VERSION, "overture_release": sites.OVERTURE_RELEASE,
                "frame": "osmgeo local metres: x east, z south, 111320 m/deg, lon * cos(lat0)",
                "notes": {
                    "chicago_ind": "re-centred 41.83070,-87.71857 (owner-confirmed; 70 buildings, 95,545 m2 / 35 m warehouse, 36.4 % footprint coverage)",
                    "tree_points": "[x, z, crown_m, height_m, species, leaf_type?] — first five per contract, optional 6th leaf_type for the species-mix resolver",
                    "licences": "Overture buildings theme ODbL-1.0; OSM ODbL 1.0; ESA WorldCover CC BY 4.0; Mapzen terrarium attribution; GBA (CC BY-NC 4.0) validation only, never in a bundle",
                    "dem_tiles": "shipped under tests/fixtures/dem/<site>/ (<z>_<x>_<y>.png); replicated in dem_tiles.json",
                    "determinism": "same raw extracts -> byte-identical buildings.json / veg_density.json; only ran_at / generated_at timestamps change",
                },
                "sites": {}, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    report = {"tool": sites.TOOL_VERSION, "overture_release": sites.OVERTURE_RELEASE, "sites": {}}

    for site in only:
        t_site = time.time()
        c = sites.SITES[site]
        osm, osm_meta = load_osm(site)
        wc_raw = json.load(open(os.path.join(sites.RAW, site, "worldcover_cells.json")))
        dem_raw = json.load(open(os.path.join(sites.RAW, site, "dem_tiles.json")))
        ov_raw = json.load(open(os.path.join(sites.RAW, site, "overture_buildings.json")))
        ov_parts = json.load(open(os.path.join(sites.RAW, site, "overture_parts.json")))
        # Wave 11 Phase 5: roads extracted by extract_roads.py (raw/<site>/roads.json).
        roads_bundle = None
        roads_counts = {"roads": 0, "by_class": {}, "points": 0}
        roads_meta = {}
        roads_raw_p = os.path.join(sites.RAW, site, "roads.json")
        if os.path.exists(roads_raw_p):
            rd = json.load(open(roads_raw_p))
            import extract_roads as _er
            roads_meta = rd.get("meta") or {}
            roads_bundle = _er.bundle_for(site, rd["data"], roads_meta.get("endpoint"))
            roads_counts = roads_bundle["counts"]

        t0 = time.time()
        records, bstats = build_buildings(site, osm, osm_meta)
        assign_part_kinds(records)
        # drop private fields after kind assignment
        for r in records:
            for k in list(r.keys()):
                if k.startswith("_"):
                    r.pop(k)
        cov = coverage_stats(records)
        t_bld = time.time() - t0

        # Wave 17 P3: water bodies (chicago_lake; empty for sites whose raw
        # Overpass extract predates the water query). Built before the veg grid
        # so the veg water mask (KI-W17-10) uses the same polygons.
        t0 = time.time()
        water_bundle = build_water(site, osm)
        t_water = time.time() - t0

        t0 = time.time()
        veg, vstats = build_veg(site, osm, wc_raw, water_bundle)
        t_veg = time.time() - t0

        outdir = sites.out_dir(site)
        bpath = os.path.join(outdir, "buildings.json")
        vpath = os.path.join(outdir, "veg_density.json")
        opath = os.path.join(outdir, "site.json")
        spath = os.path.join(outdir, "SOURCES.md")

        json.dump(records, open(bpath, "w"), separators=(",", ":"))
        json.dump(veg, open(vpath, "w"), separators=(",", ":"))
        rpath = os.path.join(outdir, "roads.json")
        if roads_bundle is not None:
            json.dump(roads_bundle, open(rpath, "w"), separators=(",", ":"))
        wpath = os.path.join(outdir, "water.json")
        if water_bundle["counts"]["bodies"] > 0:
            json.dump(water_bundle, open(wpath, "w"), separators=(",", ":"))
        view = pick_view(records, roads_bundle["roads"] if roads_bundle is not None else [])
        site_json = {
            "name": site, "lat": c["lat"], "lon": c["lon"], "radius_m": sites.site_radius(site),
            "dem_zoom": sites.DEM_ZOOM, "frame": "osmgeo",
            "bake": {
                "tool": sites.TOOL_VERSION,
                "overture_release": sites.OVERTURE_RELEASE,
                "overpass_server": osm_meta.get("endpoint"),
                "overpass_timestamp": (osm_meta.get("osm3s") or {}).get("timestamp_osm_base"),
                "esa_layer": wc_raw["layer"] + " " + wc_raw["tile"],
                "ran_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            },
            "counts": {
                "buildings": len(records),
                "buildings_overture": cov["n_overture"],
                "buildings_osm_only": cov["n_osm_only"],
                "building_parts": sum(len(r["parts"]) for r in records),
                "tree_points": vstats["osm_trees"],
                "tree_points_dropped_in_water": vstats["tree_points_dropped_in_water"],
                "veg_water_cells": vstats["water_cells"],
                "tree_rows": vstats["osm_tree_rows"],
                "veg_polygons_osm": vstats["osm_veg_polygons"],
                "veg_cells": vstats["cells"],
                "hedge_m": vstats["hedge_m"],
                "dem_tiles": dem_raw["count"],
                "roads": roads_counts["roads"],
                "road_classes": roads_counts["by_class"],
                "water_bodies": water_bundle["counts"]["bodies"],
                "water_polygons": water_bundle["counts"]["polygons"],
                "water_level_m": water_bundle["level_m"],
            },
            "view": view,
        }
        json.dump(site_json, open(opath, "w"), indent=1)
        s, w, n, e = sites.site_bbox_lonlat(site, sites.site_radius(site))
        open(spath, "w").write(SOURCES_MD.format(
            title="Skies Above — location data", site=site, lat=c["lat"], lon=c["lon"],
            radius=sites.site_radius(site), cell=sites.CELL_M, half=sites.HALF_EXTENT_M,
            ran_at=site_json["bake"]["ran_at"], tool=sites.TOOL_VERSION, release=sites.OVERTURE_RELEASE,
            ov_license="ODbL-1.0", bbox="[%.5f, %.5f, %.5f, %.5f]" % (s, w, n, e),
            n_ov=len(records), n_parts=sum(len(r["parts"]) for r in records),
            osm_ts=(osm_meta.get("osm3s") or {}).get("timestamp_osm_base"),
            n_osm=bstats["osm_buildings_in_disc_by_centroid"], n_trees=vstats["osm_trees"],
            n_veg=vstats["osm_veg_polygons"], esa_tile=wc_raw["tile"], n_cells=vstats["cells"],
            n_dem=dem_raw["count"], dem_bytes=dem_raw["bytes"],
            n_roads=roads_counts["roads"], road_classes=roads_counts["by_class"],
            roads_ts=((roads_bundle or {}).get("overpass") or {}).get("timestamp_osm_base")))

        raw_sha = {}
        for fn in ("overture_buildings.json", "overture_parts.json", "osm.json", "worldcover_cells.json", "dem_tiles.json", "roads.json"):
            p = os.path.join(sites.RAW, site, fn)
            if os.path.exists(p):
                raw_sha[fn] = {"sha256": sha256_file(p), "bytes": os.path.getsize(p)}

        manifest["sites"][site] = {
            "lat": c["lat"], "lon": c["lon"],
            "bbox_deg_350m": [round(v, 6) for v in (s, w, n, e)],
            "veg_grid_bbox_deg": [round(v, 6) for v in sites.site_bbox_lonlat(site, sites.HALF_EXTENT_M)],
            "overture_partition_item": ov_raw["partition_item"],
            "overture_parquet": ov_raw["parquet_uri"],
            "overture_part_parquet": ov_parts["parquet_uri"],
            "overture_rows_in_bbox": bstats["overture_rows_in_bbox"],
            "overture_parts_rows_in_bbox": len(ov_parts["rows"]),
            "overture_scan_seconds": [ov_raw["scan_seconds"], ov_parts["scan_seconds"]],
            "overture_query": ov_raw["query"],
            "overpass_endpoint": osm_meta.get("endpoint"),
            "overpass_query": osm_meta.get("query"),
            # Wave 17 P3 fix: the second query (water relations, full member
            # geometry, no bbox) — recorded so the re-bake is reproducible.
            "overpass_water_relations": osm_meta.get("water_relations"),
            "overpass_timestamp": (osm_meta.get("osm3s") or {}).get("timestamp_osm_base"),
            "overpass_fetched_at": osm_meta.get("fetched_at"),
            "overpass_bytes": osm_meta.get("bytes"),
            "overpass_seconds": osm_meta.get("seconds"),
            "worldcover_tile": wc_raw["tile"], "worldcover_url": wc_raw["url"],
            "worldcover_read_seconds": wc_raw["read_seconds"],
            "dem_tiles": {"count": dem_raw["count"], "bytes": dem_raw["bytes"],
                          "x_range": dem_raw["x_range"], "y_range": dem_raw["y_range"]},
            "raw_sha256": raw_sha,
            "bundle_sha256": {"buildings.json": sha256_file(bpath), "veg_density.json": sha256_file(vpath),
                              "site.json": sha256_file(opath),
                              **({"roads.json": sha256_file(rpath)} if roads_bundle is not None else {}),
                              **({"water.json": sha256_file(wpath)} if os.path.exists(wpath) else {})},
            "bundle_bytes": {"buildings.json": os.path.getsize(bpath), "veg_density.json": os.path.getsize(vpath),
                             "site.json": os.path.getsize(opath), "SOURCES.md": os.path.getsize(spath),
                             **({"roads.json": os.path.getsize(rpath)} if roads_bundle is not None else {}),
                             **({"water.json": os.path.getsize(wpath)} if os.path.exists(wpath) else {})},
            "build_seconds": {"buildings": round(t_bld, 2), "veg": round(t_veg, 2)},
        }
        report["sites"][site] = {
            "buildings": {"stats": bstats, "coverage": cov},
            "veg": vstats,
            "bundle_bytes": manifest["sites"][site]["bundle_bytes"],
            "build_seconds": manifest["sites"][site]["build_seconds"],
            "dem_tiles": manifest["sites"][site]["dem_tiles"],
            "site_seconds": round(time.time() - t_site, 2),
        }
        print("%s: %d buildings (ov %d / osm-only %d / +osm %d), %d parts; veg cells %d trees %d; bytes b=%d v=%d; build %.1fs+%.1fs" % (
            site, len(records), cov["n_overture"], cov["n_osm_only"], bstats["matched_osm_ref"],
            sum(len(r["parts"]) for r in records), len(veg["cells"]), vstats["osm_trees"],
            os.path.getsize(bpath), os.path.getsize(vpath), t_bld, t_veg), flush=True)

    # ---- totals (measured, not estimated) ---------------------------------
    tot = {"overture_extract_s": 0.0, "overpass_s": 0.0, "worldcover_s": 0.0,
           "dem_census_s": 0.0, "build_s": 0.0, "gba_validation_s": 0.0,
           "bundle_bytes": {"buildings.json": 0, "veg_density.json": 0, "site.json": 0, "SOURCES.md": 0, "roads.json": 0, "water.json": 0},
           "raw_extract_bytes": {"osm.json": 0, "overture_buildings.json": 0, "overture_parts.json": 0,
                                 "worldcover_cells.json": 0, "dem_tiles.json": 0, "roads.json": 0}}
    for site, m in manifest["sites"].items():
        tot["overture_extract_s"] += sum(m["overture_scan_seconds"])
        tot["overpass_s"] += m["overpass_seconds"] or 0.0
        tot["worldcover_s"] += m["worldcover_read_seconds"]
        dem_raw = json.load(open(os.path.join(sites.RAW, site, "dem_tiles.json")))
        tot["dem_census_s"] += dem_raw.get("head_seconds", 0.0)
        tot["build_s"] += sum(m["build_seconds"].values())
        for k, v in m["bundle_bytes"].items():
            tot["bundle_bytes"][k] += v
        for k, v in m["raw_sha256"].items():
            tot["raw_extract_bytes"][k] += v["bytes"]
    # GBA time: shared per tile; reported from each site's meta seconds summed only over distinct tiles
    tiles = {}
    for site in manifest["sites"]:
        p = os.path.join(sites.RAW, "gba_%s_heights.json" % site)
        if os.path.exists(p):
            g = json.load(open(p))
            tiles[g["meta"]["tile"]] = g["meta"]["seconds"]
    tot["gba_validation_s"] = round(sum(tiles.values()), 1)
    tot["gba_tiles_streamed"] = {k: round(v, 1) for k, v in tiles.items()}
    tot["bundle_bytes"]["total"] = sum(tot["bundle_bytes"].values())
    tot["raw_extract_bytes"]["total"] = sum(tot["raw_extract_bytes"].values())
    tot["wall_clock_total_s"] = round(sum(tot[k] for k in ("overture_extract_s", "overpass_s", "worldcover_s",
                                                           "dem_census_s", "build_s")) + tot["gba_validation_s"], 1)
    tot["data_bake_wall_clock_s"] = round(tot["wall_clock_total_s"] - tot["gba_validation_s"], 1)
    report["totals"] = tot

    json.dump(manifest, open(os.path.join(sites.OUT, "bake_manifest.json"), "w"), indent=1)
    json.dump(report, open(os.path.join(sites.validation_dir(), "bake_report.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
