"""Shared constants for tools/loc_bake (Wave 11 offline location-data bake).

Frame: local tangent-plane metres, same flat-earth constants as Plasma
`geodesy` / `osmgeo` (x east, z south):
    x = (lon - lon0) * 111320 * cos(lat0)
    z = (lat0 - lat) * 111320

Paths (relative to the app repo root, i.e. two directories above this file):
    raw/          raw extracts (gitignored)     tools/loc_bake/raw/<site>/
    bundles/      committed fixtures            tests/fixtures/loc/<site>/
    validation/   GBA NC validation scratch     tools/loc_bake/validation/
    DEM tiles     committed fixtures            tests/fixtures/dem/<site>/
Each group can be redirected with LOC_BAKE_RAW / LOC_BAKE_OUT /
LOC_BAKE_VALIDATION / LOC_BAKE_DEM_OUT (used by tests and scratch runs).
"""
import os

TOOL_VERSION = "loc_bake/0.1"
OVERTURE_RELEASE = "2026-12-16.0"
OVERTURE_BUCKET = "s3://overturemaps-us-west-2/release/%s" % OVERTURE_RELEASE
STAC_BASE = "https://stac.overturemaps.org/%s" % OVERTURE_RELEASE

# Plan D14 sites; `chicago_ind` re-centred 2026-12-27 (owner-confirmed) from
# 41.826,-87.718 (29 buildings, 4.6 % footprint) to 41.83070,-87.71857
# (70 buildings, 36.4 % footprint, 95,545 m2 / 35 m warehouse).
SITES = {
    "chicago":     {"lat": 41.8781, "lon": -87.6298},
    "chicago_res": {"lat": 41.9680, "lon": -87.6750},
    "chicago_ind": {"lat": 41.83070, "lon": -87.71857},
    "golden":      {"lat": 39.7555, "lon": -105.2211},
    # Wave 17 P3: lakefront site (Lake Michigan / Burnham Park harbour, radius 900 m,
    # lake surface level 175.8 m IGLD).
    "chicago_lake": {"lat": 41.8870, "lon": -87.6050, "radius_m": 900.0},
}

RADIUS_M = 350.0            # building disc per site (plan D14)


def site_radius(site):
    """Building disc radius for a site (default RADIUS_M; SITES may override)."""
    return float(SITES[site].get("radius_m", RADIUS_M))
HALF_EXTENT_M = 2500.0      # DEM area / veg grid extent: +-2.5 km square
CELL_M = 250.0              # veg grid cell size
SUB_M = 25.0                # OSM polygon rasterisation subcell (10 x 10 per cell)
NX = int(round(2 * HALF_EXTENT_M / CELL_M))     # 20
NZ = NX

M_PER_DEG = 111320.0
M_PER_DEG_LAT = 111320.0

ESA_LAYER = "v100/2020"
ESA_BASE = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/%s/map/" % ESA_LAYER
# ESA WorldCover 10 m v100 (2020) 3-degree tiles covering the sites.
# Chicago (41.88, -87.63) -> N39W090 ; Golden (39.76, -105.22) -> N39W108
ESA_TILES = {
    "chicago": "ESA_WorldCover_10m_2020_v100_N39W090_Map.tif",
    "chicago_res": "ESA_WorldCover_10m_2020_v100_N39W090_Map.tif",
    "chicago_ind": "ESA_WorldCover_10m_2020_v100_N39W090_Map.tif",
    "golden": "ESA_WorldCover_10m_2020_v100_N39W108_Map.tif",
    "chicago_lake": "ESA_WorldCover_10m_2020_v100_N39W090_Map.tif",
}

DEM_ZOOM = 14
TERRARIUM = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RAW = os.environ.get("LOC_BAKE_RAW") or os.path.join(ROOT, "tools", "loc_bake", "raw")
OUT = os.environ.get("LOC_BAKE_OUT") or os.path.join(ROOT, "tests", "fixtures", "loc")
VALIDATION = os.environ.get("LOC_BAKE_VALIDATION") or os.path.join(ROOT, "tools", "loc_bake", "validation")
DEM_OUT = os.environ.get("LOC_BAKE_DEM_OUT") or os.path.join(ROOT, "tests", "fixtures", "dem")


def metres_per_deg_lon(lat_deg):
    import math
    return M_PER_DEG * math.cos(math.radians(lat_deg))


def project(site, lat, lon):
    """(lat, lon) -> (x east, z south) local metres."""
    c = SITES[site]
    kx = metres_per_deg_lon(c["lat"])
    return ((lon - c["lon"]) * kx, (c["lat"] - lat) * M_PER_DEG_LAT)


def unproject(site, x, z):
    c = SITES[site]
    kx = metres_per_deg_lon(c["lat"])
    return (c["lat"] - z / M_PER_DEG_LAT, c["lon"] + x / kx)


def site_bbox_lonlat(site, radius_m):
    """(south, west, north, east) degrees around the site centre."""
    c = SITES[site]
    dlat = radius_m / M_PER_DEG_LAT
    dlon = radius_m / metres_per_deg_lon(c["lat"])
    return (c["lat"] - dlat, c["lon"] - dlon, c["lat"] + dlat, c["lon"] + dlon)


def raw_dir(site):
    d = os.path.join(RAW, site)
    os.makedirs(d, exist_ok=True)
    return d


def out_dir(site):
    d = os.path.join(OUT, site)
    os.makedirs(d, exist_ok=True)
    return d


def validation_dir():
    os.makedirs(VALIDATION, exist_ok=True)
    return VALIDATION
