#!/usr/bin/env python3
"""Attach Overture `building_part` rows to buildings and resolve part heights
(Wave 16 Phase D.2). Stdlib only.

Reads the compact extracts written by `overture_fetch.py` and (optionally) the
OSM tags asset from `structures_fetch`:

    data/assets/overture/<site>/buildings.geojson
    data/assets/overture/<site>/parts.geojson
    data/assets/osm_tags/<site>/osm_tags.json      (optional, for height/typology)

Writes `data/assets/overture/<site>/attach.json` + `.sha256`:

    site, release, counts, height_source, coverage
    buildings: [{id, name, class, subtype, height_m, levels, roof_shape,
                 roof_material, typology, sign_word,
                 parts: [{id, class, top_m, base_m, height_m, area_m2,
                          floors, containment, height_source}]}]
    parked: buildings with parts flagged upstream that got none, with reason

Height resolution (deterministic; mirrors the plan's D.2 rule):
  parent H = max(building height, OSM height, OSM levels x 3.1, max part height,
                 building floors x 3.1)
  part top = part height tag (absolute) -> "part_tag"
             floors / max(part floors) x H            -> "floors_ratio"
             largest part H, others 0.6 H             -> "parent_share"
             same, no floors data                     -> "fallback"
  part base = part min_height tag -> "min_tag"
              top of the enclosing lower part (podium podium) -> "podium_base"
              0
  A part top is clamped to [3 m, H]; base kept >= 3 m below top.

Part class (area + height heuristics):
  podium  top <= 0.5 H, or (part floors <= 0.35 x max floors and area >= 20 %)
  tower   top >= 0.85 H
  wing    aspect (bbox) >= 2.2 and top > 0.5 H
  part    otherwise

Usage:
    python3 tools/overture_fetch/overture_attach.py --all
    python3 tools/overture_fetch/overture_attach.py --site chicago_loop
    python3 tools/overture_fetch/overture_attach.py --selftest
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DEFAULT_OUT = os.path.join(ROOT, "data", "assets", "overture")
DEFAULT_OSM = os.path.join(ROOT, "data", "assets", "osm_tags")
FLOOR_M = 3.1
APP_DISC_M = 350.0
M_PER_DEG_LAT = 111320.0


# ------------------------------------------------------------------ geometry

def lonlat_to_local(lat0, lon0, lon, lat):
    kx = M_PER_DEG_LAT * math.cos(math.radians(lat0))
    return ((lon - lon0) * kx, (lat0 - lat) * M_PER_DEG_LAT)


def rings_of(geom):
    """Polygon -> [ring]; MultiPolygon -> flattened rings (outer+inner)."""
    t = geom.get("type")
    if t == "Polygon":
        return geom["coordinates"]
    if t == "MultiPolygon":
        out = []
        for poly in geom["coordinates"]:
            out.extend(poly)
        return out
    return []


def outer_ring(geom):
    rs = rings_of(geom)
    if not rs:
        return []
    r = rs[0]
    # GeoJSON closes rings by repeating the first vertex; drop it so vertex
    # containment counts every corner exactly once.
    if len(r) > 1 and r[0] == r[-1]:
        return r[:-1]
    return r


def local_ring(geom, lat0, lon0):
    return [lonlat_to_local(lat0, lon0, p[0], p[1]) for p in outer_ring(geom)]


def local_rings(geom, lat0, lon0):
    return [[lonlat_to_local(lat0, lon0, p[0], p[1]) for p in r] for r in rings_of(geom)]


def ring_area(ring):
    a = 0.0
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def bbox_of(ring):
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def point_in_ring(pt, ring):
    x, y = pt
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def on_segment(pt, a, b, eps=1e-9):
    (x, y), (x1, y1), (x2, y2) = pt, a, b
    cross = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)
    if abs(cross) > eps * max(1.0, abs(x2 - x1) + abs(y2 - y1)):
        return False
    return min(x1, x2) - eps <= x <= max(x1, x2) + eps and min(y1, y2) - eps <= y <= max(y1, y2) + eps


def inside_or_boundary(pt, ring):
    if point_in_ring(pt, ring):
        return True
    n = len(ring)
    for i in range(n):
        if on_segment(pt, ring[i], ring[(i + 1) % n]):
            return True
    return False


def containment(ring_in, ring_out):
    """Share of `ring_in` vertices inside or on `ring_out` (0..1)."""
    if not ring_in or not ring_out:
        return 0.0
    hit = sum(1 for p in ring_in if inside_or_boundary(p, ring_out))
    return hit / len(ring_in)


def overlap_frac(ring_a, ring_b, cells=8):
    """Grid-sample bbox intersection; share of samples inside both rings."""
    ax0, ay0, ax1, ay1 = bbox_of(ring_a)
    bx0, by0, bx1, by1 = bbox_of(ring_b)
    x0, y0 = max(ax0, bx0), max(ay0, by0)
    x1, y1 = min(ax1, bx1), min(ay1, by1)
    if x1 <= x0 or y1 <= y0:
        return 0.0
    tot = 0
    both = 0
    for i in range(cells):
        for j in range(cells):
            x = x0 + (x1 - x0) * (i + 0.5) / cells
            y = y0 + (y1 - y0) * (j + 0.5) / cells
            tot += 1
            if point_in_ring((x, y), ring_a) and point_in_ring((x, y), ring_b):
                both += 1
    return both / tot if tot else 0.0


# ------------------------------------------------------------------ heights

def parse_num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        s = str(v).strip().lower().replace("m", "").strip()
        return float(s.split()[0])
    except (ValueError, IndexError):
        return None


def osm_index(osm):
    if not osm or not osm.get("buildings"):
        return {}
    return {b["osm_id"]: b.get("tags", {}) for b in osm["buildings"]}


def parent_height(bld, parts, osm_tags):
    cands = []
    h = parse_num(bld.get("height"))
    if h and h > 0:
        cands.append(h)
    if osm_tags:
        oh = parse_num(osm_tags.get("height"))
        if oh and oh > 0:
            cands.append(oh)
        lv = parse_num(osm_tags.get("building:levels"))
        if lv and lv > 0:
            cands.append(lv * FLOOR_M)
    for p in parts:
        ph = parse_num(p.get("height"))
        if ph and ph > 0:
            cands.append(ph)
    nf = parse_num(bld.get("num_floors"))
    if nf and nf > 0:
        cands.append(nf * FLOOR_M)
    return max(cands) if cands else 0.0


def part_class(top, h, area_share, floors, max_floors, aspect):
    """Area + height heuristic. Tiny tall fragments (stair cores, parapet
    slivers) stay "part" so the massing builder never extrudes them as towers."""
    if h <= 0:
        return "part"
    ratio = top / h
    if ratio <= 0.5:
        return "podium" if area_share >= 0.03 else "part"
    if floors and max_floors and floors <= 0.35 * max_floors and area_share >= 0.20:
        return "podium"
    if ratio >= 0.85:
        return "tower" if area_share >= 0.08 else "part"
    if aspect >= 2.2 and area_share >= 0.05:
        return "wing"
    return "part"


def resolve_parts(bld_ring, parts, h, osm_tags):
    """Attach + classify + height-resolve the parts of one building."""
    binfo = []
    if not parts:
        return binfo
    a_bld = max(ring_area(bld_ring), 1e-6)
    max_floors = max([parse_num(p.get("num_floors")) or 0.0 for p in parts] + [0.0])
    max_area = max([ring_area(p["ring"]) for p in parts] + [1e-6])
    for p in parts:
        ring = p["ring"]
        area = ring_area(ring)
        bx0, by0, bx1, by1 = bbox_of(ring)
        w, d = max(bx1 - bx0, 1e-6), max(by1 - by0, 1e-6)
        aspect = max(w, d) / min(w, d)
        floors = parse_num(p.get("num_floors"))
        htag = parse_num(p.get("height"))
        src = ""
        if htag and htag > 0:
            top = htag
            src = "part_tag"
        elif floors and max_floors and h > 0:
            top = h * floors / max_floors
            src = "floors_ratio"
        elif h > 0:
            top = h if area >= 0.5 * max_area else 0.6 * h
            src = "parent_share" if (floors is not None) else "fallback"
        else:
            top = 0.0
            src = "fallback"
        top = min(max(top, 3.0), h if h > 0 else 3.0)
        base = parse_num(p.get("min_height"))
        base_src = "min_tag"
        base = base if base is not None else 0.0
        if p.get("_podium_top") is not None:
            base = max(base, p["_podium_top"])
            base_src = "podium_base"
        if base >= top - 3.0:
            base = max(0.0, top - 3.0)
        cls = part_class(top, h, area / a_bld, floors, max_floors, aspect)
        binfo.append({
            "id": p["id"],
            "class": cls,
            "top_m": round(top, 2),
            "base_m": round(base, 2),
            "height_m": round(max(top - base, 0.0), 2),
            "area_m2": round(area, 1),
            "floors": int(floors) if floors else None,
            "containment": round(containment(ring, bld_ring), 3),
            "height_source": src,
            "base_source": base_src,
        })
    # podium bases: a taller part whose footprint sits inside a lower part
    for a in binfo:
        pa = next(p for p in parts if p["id"] == a["id"])
        ra = pa["ring"]
        best = None
        for b in binfo:
            if b["id"] == a["id"] or b["top_m"] >= a["top_m"]:
                continue
            pb = next(p for p in parts if p["id"] == b["id"])
            rb = pb["ring"]
            if containment(ra, rb) >= 0.6 or overlap_frac(ra, rb) >= 0.6:
                if best is None or b["top_m"] > best:
                    best = b["top_m"]
        if best is not None and best < a["top_m"] - 3.0:
            a["base_m"] = round(best, 2)
            a["height_m"] = round(a["top_m"] - best, 2)
            a["base_source"] = "podium_base"
    return binfo


# ------------------------------------------------------------------ classify

TYPE_WORDS = {
    "office": "OFFICE", "commercial": "MARKET", "retail": "SHOP", "hotel": "HOTEL",
    "apartments": "RESIDENCES", "residential": "HOMES", "university": "CAMPUS",
    "school": "SCHOOL", "government": "CIVIC", "industrial": "WORKS",
    "warehouse": "DEPOT", "garage": "PARKING", "parking": "PARKING",
    "church": "CHAPEL", "place_of_worship": "CHAPEL", "theatre": "THEATRE",
    "restaurant": "DINING", "cafe": "CAFE", "bank": "BANK", "fast_food": "DELI",
    "shelter": "SHELTER", "roof": "ROOF", "yes": "BUILDING",
}


def typology(bld, osm_tags):
    if osm_tags:
        for k in ("shop", "amenity", "office", "tourism", "leisure", "craft", "building"):
            v = osm_tags.get(k)
            if v:
                return "%s=%s" % (k, v)
    cls = bld.get("class") or bld.get("subtype")
    return cls or "unknown"


GENERIC_WORDS = {
    "THE", "OF", "AND", "AT", "ON", "IN", "BUILDING", "BLDG", "CENTER", "CENTRE",
    "TOWER", "PLAZA", "HOTEL", "APARTMENTS", "APARTMENT", "CONDOMINIUM", "CONDO",
    "CHICAGO", "NORTH", "SOUTH", "EAST", "WEST", "STREET", "AVENUE", "ST", "AVE",
    "INN", "SUITES", "OFFICE", "OFFICES", "COMPANY", "GROUP", "HOUSE", "PARK",
    "PLACE", "COURT", "ONE", "TWO", "THREE", "FOUR", "FIVE", "FIRST", "SECOND",
}
COMMERCE_WORDS = ("CAFE", "DELI", "MARKET", "HOTEL", "BANK", "BOOKS", "BAKERY",
                  "SHOP", "GRILL", "PIZZA", "DINER", "BAR", "CLUB", "THEATRE")


def sign_word(bld, osm_tags):
    """Single uppercase word candidate for the kit sign atlas: a distinctive
    name token (3-11 letters, generic tower/place words removed), else a
    commerce word from the POI class, else the class word."""
    if osm_tags and osm_tags.get("building") in ("roof", "shelter", "garage", "parking"):
        return ""
    if osm_tags:
        name = osm_tags.get("name") or osm_tags.get("brand")
        if name:
            words = [w.strip(".,'&()").upper() for w in str(name).split()]
            words = [w for w in words if w.isalpha() and 3 <= len(w) <= 11]
            distinct = [w for w in words if w not in GENERIC_WORDS]
            pref = [w for w in distinct if w in COMMERCE_WORDS]
            if pref:
                return pref[0]
            if distinct:
                return max(distinct, key=len)
        for k in ("shop", "amenity", "tourism", "office", "leisure", "craft"):
            v = osm_tags.get(k)
            if v and TYPE_WORDS.get(v):
                return TYPE_WORDS[v]
    cls = bld.get("class") or ""
    return TYPE_WORDS.get(cls, "")


# ------------------------------------------------------------------ main pass

def load_json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def attach_site(site, out_root, osm_root):
    d = os.path.join(out_root, site)
    meta = load_json(os.path.join(d, "meta.json"), {}) or {}
    bld_fc = load_json(os.path.join(d, "buildings.geojson"), {"features": []})
    part_fc = load_json(os.path.join(d, "parts.geojson"), {"features": []})
    osm = load_json(os.path.join(osm_root, site, "osm_tags.json"))
    otags = osm_index(osm)
    lat0 = meta.get("centre", {}).get("lat", 41.8781)
    lon0 = meta.get("centre", {}).get("lon", -87.6298)

    buildings = {}
    for feat in bld_fc.get("features", []):
        p = feat["properties"]
        rl = local_rings(feat["geometry"], lat0, lon0)
        buildings[p["id"]] = {
            "bld": p,
            "geom": feat["geometry"],
            "ring": rl[0] if rl else [],
            "parts": [],
        }
    parts_by_bid = {}
    orphan_parts = []
    for feat in part_fc.get("features", []):
        p = feat["properties"]
        rl = local_rings(feat["geometry"], lat0, lon0)
        row = {"id": p["id"], "geometry": feat["geometry"], "ring": rl[0] if rl else [], **p}
        bid = p.get("building_id")
        if bid and bid in buildings:
            parts_by_bid.setdefault(bid, []).append(row)
        else:
            orphan_parts.append(row)

    # centroid fallback: a part without a matching building_id, placed by containment
    for p in list(orphan_parts):
        ring = p["ring"]
        for bid, b in buildings.items():
            if containment(ring, b["ring"]) >= 0.5:
                parts_by_bid.setdefault(bid, []).append(p)
                orphan_parts.remove(p)
                break

    # OSM spatial join: nearest OSM building centroid within 15 m (the fixture
    # bundles carry `osm_id`; the raw Overture extract does not, so match by
    # footprint centroid in the same local-metre frame).
    osm_rows = []
    if osm:
        for ob in osm["buildings"]:
            ring = [(p[0], p[1]) for p in ob.get("ring", [])]
            osm_rows.append((ob["osm_id"], ob.get("tags", {}),
                             (ob.get("cx"), ob.get("cz")),
                             ob.get("area_m2") or (ring_area(ring) if ring else 0.0),
                             ring))
    osm_hits = {}
    for bid, b in buildings.items():
        ring = b["ring"]
        if not ring:
            continue
        mx = sum(p[0] for p in ring) / len(ring)
        my = sum(p[1] for p in ring) / len(ring)
        a_b = max(ring_area(ring), 1e-6)
        best = None
        best_score = 1e18
        best_d = 0.0
        # 1) polygon containment (the OSM ring holds the Overture centroid) with
        #    the closest footprint area wins (nested courtyards / annexes).
        for oid, tags, c, a_o, o_ring in osm_rows:
            if not o_ring or a_o <= 0:
                continue
            if point_in_ring((mx, my), o_ring):
                score = abs(math.log(max(a_o, 1e-6) / a_b))
                if score < best_score:
                    best_score = score
                    best = (oid, tags)
                    best_d = math.hypot((c[0] or 0) - mx, (c[1] or 0) - my) if c else 0.0
        # 2) nearest centroid fallback within 6 m
        if best is None:
            for oid, tags, c, a_o, o_ring in osm_rows:
                if not c or c[0] is None:
                    continue
                dist = math.hypot(c[0] - mx, c[1] - my)
                if dist < 6.0 and dist < best_score:
                    best_score = dist
                    best = (oid, tags)
                    best_d = dist
        if best is not None:
            osm_hits[bid] = (best[0], best[1], best_d)

    recs = []
    height_source = {}
    src_buildings = {}
    for bid, b in sorted(buildings.items()):
        bld = b["bld"]
        hm = osm_hits.get(bid)
        osm_id = hm[0] if hm else None
        tags = hm[1] if hm else {}
        parts = parts_by_bid.get(bid, [])
        ring = b["ring"]
        h = parent_height(bld, parts, tags)
        binfo = resolve_parts(ring, parts, h, tags)
        for pi in binfo:
            height_source[pi["height_source"]] = height_source.get(pi["height_source"], 0) + 1
        if binfo:
            src_buildings[binfo[0]["height_source"] if len(binfo) == 1 else "mixed"] = \
                src_buildings.get(binfo[0]["height_source"] if len(binfo) == 1 else "mixed", 0) + 1
        recs.append({
            "id": bid,
            "name": bld.get("name"),
            "class": bld.get("class"),
            "subtype": bld.get("subtype"),
            "height_m": round(h, 2),
            "levels": parse_num(bld.get("num_floors")),
            "roof_shape": (tags.get("roof:shape") or bld.get("roof_shape")),
            "roof_material": (tags.get("roof:material") or bld.get("roof_material")),
            "typology": typology(bld, tags),
            "sign_word": sign_word(bld, tags),
            "osm_id": osm_id,
            "osm_match_m": round(hm[2], 1) if hm else None,
            "parts": binfo,
        })

    # coverage
    n_b = len(recs)
    n_parts = sum(len(r["parts"]) for r in recs)
    with_parts = [r for r in recs if r["parts"]]
    multi = [r for r in recs if len(r["parts"]) >= 2]
    cx, cz = meta.get("centre", {}).get("lat"), meta.get("centre", {}).get("lon")
    disc = {}
    if cx is not None:
        in_disc = 0
        in_disc_parts = 0
        in_disc_rows = 0
        in_disc_multi = 0
        for r in recs:
            ring = buildings[r["id"]]["ring"]
            mx = sum(p[0] for p in ring) / len(ring)
            my = sum(p[1] for p in ring) / len(ring)
            if math.hypot(mx, my) <= APP_DISC_M:
                in_disc += 1
                if r["parts"]:
                    in_disc_parts += 1
                    in_disc_rows += len(r["parts"])
                    if len(r["parts"]) >= 2:
                        in_disc_multi += 1
        disc = {"buildings_within_350m": in_disc, "buildings_within_350m_with_parts": in_disc_parts,
                "part_rows_within_350m": in_disc_rows, "multi_part_within_350m": in_disc_multi}
    parked = []
    for p in orphan_parts:
        parked.append({"part_id": p["id"], "building_id": p.get("building_id"),
                       "reason": "no building row in bbox (or building_id mismatch)"})
    for r in recs:
        if r["parts"]:
            continue
        bld = buildings[r["id"]]["bld"]
        if bld.get("has_parts"):
            parked.append({"building_id": r["id"], "name": r["name"],
                           "reason": "has_parts true but no building_part row in bbox"})

    out = {
        "site": site,
        "release": meta.get("release"),
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "generator": "overture_attach/0.1",
        "counts": {
            "buildings": n_b,
            "parts": n_parts,
            "buildings_with_parts": len(with_parts),
            "multi_part_buildings": len(multi),
            "unattached_parts": len(orphan_parts),
            "parts_flagged_buildings_without_rows": sum(1 for p in parked if "building_id" in p and "part_id" not in p),
        },
        "height_source": height_source,
        "coverage": disc,
        "buildings": recs,
        "parked": parked,
    }
    path = os.path.join(d, "attach.json")
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)
    with open(path + ".sha256", "w") as f:
        f.write("%s  attach.json\n" % sha_file(path))
    print("%-14s buildings=%-4d parts=%-4d with_parts=%-3d multi=%-3d within350=%s sources=%s"
          % (site, n_b, n_parts, len(with_parts), len(multi), disc, height_source), flush=True)
    return out


# ------------------------------------------------------------------ selftest

def selftest():
    """Synthetic checks for the attach/height/class rules (10 assertions)."""
    ok = 0
    total = 0

    def chk(name, cond):
        nonlocal ok, total
        total += 1
        if cond:
            ok += 1
        else:
            print("FAIL:", name)

    sq = lambda x, y, s: {"type": "Polygon", "coordinates": [[[x, y], [x + s, y], [x + s, y + s], [x, y + s]]]}
    bld = {"id": "b1", "height": 30.0, "num_floors": 3, "class": "office"}
    ring = outer_ring(sq(0, 0, 40))
    chk("building area 1600 m2", abs(ring_area(ring) - 1600) < 1.0)
    chk("containment self 1.0", containment(ring, ring) == 1.0)
    chk("point inside", point_in_ring((20, 20), ring))
    chk("point outside", not point_in_ring((100, 20), ring))

    # one podium + one tower inside the podium, no heights -> floors_ratio
    parts = [
        {"id": "p1", "geometry": sq(0, 0, 40), "ring": ring, "num_floors": 3, "height": None, "min_height": None},
        {"id": "p2", "geometry": sq(12, 12, 16), "ring": outer_ring(sq(12, 12, 16)), "num_floors": 30, "height": None, "min_height": None},
    ]
    info = resolve_parts(ring, parts, 93.0, {})
    p2 = [x for x in info if x["id"] == "p2"][0]
    p1 = [x for x in info if x["id"] == "p1"][0]
    chk("tower top = H", abs(p2["top_m"] - 93.0) < 0.1)
    chk("podium class", p1["class"] == "podium")
    chk("tower class", p2["class"] == "tower")
    chk("tower base = podium top", abs(p2["base_m"] - p1["top_m"]) < 0.1)
    chk("floors_ratio source", p2["height_source"] == "floors_ratio")

    # explicit part height wins
    parts2 = [{"id": "p3", "geometry": sq(0, 0, 20), "ring": outer_ring(sq(0, 0, 20)), "num_floors": None, "height": 60.0, "min_height": None}]
    i3 = resolve_parts(outer_ring(sq(0, 0, 40)), parts2, 80.0, {})
    chk("part_tag source", i3[0]["height_source"] == "part_tag")
    chk("parent height max", abs(parent_height({"height": 20.0, "num_floors": None}, parts2, {"height": "55"}) - 60.0) < 0.1)
    print("selftest: %d/%d" % (ok, total))
    return 0 if ok == total else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", action="append", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--osm", default=DEFAULT_OSM)
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.all:
        cfg = load_json(os.path.join(HERE, "sites.json"), {"sites": {}})
        names = list(cfg["sites"])
    else:
        names = args.site or [d for d in os.listdir(args.out)
                              if os.path.isdir(os.path.join(args.out, d))]
    rc = 0
    for nm in sorted(names):
        try:
            attach_site(nm, args.out, args.osm)
        except Exception as ex:  # noqa: BLE001 - report which site failed
            print("%s: FAILED %s" % (nm, ex))
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
