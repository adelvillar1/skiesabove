#!/usr/bin/env python3
"""Generate tests/fixtures/captures.json — the single source of truth for
committed capture PNGs (Wave 12 Phase 8, change-scoped QA loop).

One row per committed *capture* PNG under tests/fixtures/:
    { path, bytes, sha256, phase, tags, command, notes }

Data PNGs (runtime fixture tiles, not captures) are excluded:
    tests/fixtures/dem/**            DEM terrarium tiles
    tests/fixtures/phase3/terrain/** terrain fixture tiles
    tests/fixtures/phase5/tiles/**   OSM picker tiles
bytes + sha256 are derived from the files on disk (hashlib). Tags come from the
curated family table below (fixed vocabulary from
references/qa-change-scoped-verification.md). Commands are curated from each
phase's NOTES.md documented capture commands and the Phase 7 recapture script
(scratch w12p7/regen_all.sh); a capture whose full command is not documented in
the repo gets null (never guess).

Run from anywhere:  python3 scripts/gen_captures_manifest.py [--check]
  --check  do not write; exit 1 if tests/fixtures/captures.json is stale.
"""

import hashlib
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(REPO, "tests", "fixtures")
OUT = os.path.join(FIXTURES, "captures.json")

SCHEMA = "skiesabove-captures/1"

# Fixed input-tag vocabulary (policy reference, ordered). Tags are emitted in
# this order for deterministic output.
VOCAB = [
    "env-face", "ssr", "light-rig", "shadows", "look", "exposure", "dome-key",
    "sky-radiance", "aerial", "frame-graph", "aa", "probes",
    "sky-points", "milky", "sky-lines", "planets", "stars", "moon",
    "weather", "clouds", "night-sky", "glass", "sheen", "facade", "kit", "doors", "signage",
    "terrain", "flora", "trees", "sward", "shrubs", "roads", "kerbs", "materials", "tone",
    "markings", "decals", "bcn", "dem", "sites", "hud", "panels", "chips", "about", "toggles",
    "sheets", "envelope", "matrix", "golden", "sunface", "planar", "rt", "ambient",
    "city-tiles", "water", "landmarks", "traffic", "boats", "snow", "labels",
]

# Data PNGs under tests/fixtures/ that are runtime fixture tiles, not captures.
DATA_PNG_PREFIXES = (
    "dem/",
    "phase3/terrain/",
    "phase5/tiles/",
)

# ---------------------------------------------------------------------------
# Curated tag families (reviewable table). Every capture PNG must be covered
# by exactly one entry; an unclassified PNG is an error (no silent fallback).
# ---------------------------------------------------------------------------

DAY_GROUND = [
    "env-face", "light-rig", "shadows", "look", "exposure", "glass", "sheen", "facade", "terrain",
    "flora", "trees", "sward", "shrubs", "roads", "dem", "probes",
]
NIGHT_GROUND = [
    "night-sky", "dome-key", "env-face", "light-rig", "look", "exposure",
    "glass", "sheen", "facade", "terrain", "flora", "trees", "sward", "shrubs", "roads",
    "dem", "probes", "sky-points", "milky", "stars", "sky-lines",
]
DUSK_GROUND = list(NIGHT_GROUND)
GH_GROUND = ["dome-key"] + list(DAY_GROUND)  # golden hour (sun 10 deg)

SITE_DAY = DAY_GROUND + ["kerbs", "markings", "sites", "ssr"]
SITE_NIGHT = NIGHT_GROUND + ["kerbs", "markings", "sites", "ssr"]
SITE_GH = GH_GROUND + ["kerbs", "markings", "sites", "ssr"]

JUNCTION = [
    "env-face", "light-rig", "shadows", "look", "exposure", "facade", "terrain", "dem",
    "roads", "kerbs", "markings", "sites", "probes",
]
SCRUB = [
    "env-face", "light-rig", "shadows", "look", "exposure", "glass", "sheen", "facade", "terrain",
    "dem", "flora", "trees", "sward", "shrubs", "sites", "probes",
]
GLASS_CLOSEUP = [
    "env-face", "ssr", "glass", "sheen", "facade", "light-rig", "shadows", "look", "exposure",
    "terrain", "dem", "flora", "trees", "sward", "shrubs", "roads", "kerbs",
    "markings", "sites", "probes",
]

TAGS = {}


def put(paths, tags):
    for p in paths:
        if p in TAGS:
            raise SystemExit("duplicate tag entry: %s" % p)
        TAGS[p] = list(tags)


# --- phase 2: first full default view (HUD off) ----------------------------
put(["phase2/chicago_day.png"], [
    "env-face", "light-rig", "look", "exposure", "glass", "facade", "terrain",
    "flora", "trees", "sward", "shrubs", "roads", "dem",
    "sky-points", "milky", "stars", "sky-lines", "planets", "moon",
])
put(["phase2/chicago_night.png"], [
    "night-sky", "dome-key", "env-face", "light-rig", "look", "exposure",
    "glass", "facade", "terrain", "flora", "trees", "sward", "shrubs", "roads",
    "dem", "sky-points", "milky", "stars", "sky-lines", "planets", "moon",
])

# --- phase 3: OSM + horizon fixture ----------------------------------------
put(["phase3/chicago_osm_horizon.png"], DAY_GROUND + ["ssr"])

# --- phase 4: HUD captures, QA driver capture, golden matrix ---------------
put(["phase4/hud_day.png"], DAY_GROUND + ["hud", "panels"])
put(["phase4/hud_night.png"], NIGHT_GROUND + ["hud", "panels"])
put(["phase4/qa/qa_script_capture.png"], DAY_GROUND + ["hud", "panels", "moon"])
put(["phase4/matrix/day_1280x880.png", "phase4/matrix/day_1024x768.png"],
    ["matrix"] + DAY_GROUND + ["hud", "panels"])
put(["phase4/matrix/dusk_1280x880.png", "phase4/matrix/dusk_1024x768.png"],
    ["matrix"] + DUSK_GROUND + ["hud", "panels"])
put(["phase4/matrix/night_1280x880.png", "phase4/matrix/night_1024x768.png"],
    ["matrix"] + NIGHT_GROUND + ["hud", "panels"])

# --- phase 5/6: picker, constellation card, located ------------------------
put(["phase5/picker_open.png"], DAY_GROUND + ["hud", "panels"])
put(["phase6/constellation_card.png"], NIGHT_GROUND + ["hud", "panels"])
put(["phase6/located.png"], DAY_GROUND + ["hud", "panels"])

# --- view cards (phase 7 galaxy/milky, phase 8 solar, phase 12 anim) -------
# Wave 14B A2.4 tag widening (recorded in phase20/NOTES.md §A2.4): these QA
# views draw the view card / modal OVER the default illustrative landscape
# (grass, trees, shrubs around the card's edges). The hero v10 + sward horizon
# change moved those background pixels; the rows now declare the ground
# families they actually render (was sky-only tags — a tagging gap, not a
# silent re-pin: the old tag sets omitted `terrain,flora,trees,sward,shrubs`).
SKY_CARD_BG = ["terrain", "flora", "trees", "sward", "shrubs"]
put(["phase7/galaxy_m31_observed.png", "phase7/galaxy_m31_face.png",
     "phase7/galaxy_ngc4565_edge.png", "phase12/galaxy_m31_t10.png"],
    # Wave 13 Phase A: the view card sits above the plain status overlay, so
    # these captures depend on the status footer too (`hud` tag gap fixed).
    ["sky-points", "stars", "hud"] + list(SKY_CARD_BG))
put(["phase7/milkyway_oblique.png", "phase7/milkyway_face.png",
     "phase7/milkyway_sun.png", "phase12/milky_diff_t10.png"],
    ["sky-points", "milky", "stars", "hud"] + list(SKY_CARD_BG))
put(["phase8/solar_overview.png", "phase8/solar_earth.png",
     "phase8/solar_saturn.png", "phase8/solar_comets.png",
     "phase8/solar_comet_1p.png", "phase12/solar_1x.png"],
    ["sky-points", "planets", "stars", "moon", "hud"] + list(SKY_CARD_BG))

# --- phase 9: on-sky ART overlay (main view + HUD drawer) ------------------
put(["phase9/art_night.png", "phase9/art_off.png", "phase9/art_orion.png"],
    NIGHT_GROUND + ["hud", "panels"])
put(["phase9/art_day.png", "phase9/art_day_off.png"],
    DAY_GROUND + ["sky-points", "stars", "hud", "panels"])

# --- phase 10: enhanced ground pass ----------------------------------------
put(["phase10/enhanced_day.png"], DAY_GROUND + ["sky-points"])
put(["phase10/enhanced_night.png"], NIGHT_GROUND)
put(["phase10/enhanced_day_osm.png"], DAY_GROUND + ["ssr"])
put(["phase10/enhanced_night_osm.png"], NIGHT_GROUND + ["ssr"])
put(["phase10/enhanced_dusk_osm.png"], DUSK_GROUND + ["ssr"])
put(["phase10/enhanced_shadows_osm.png"], DAY_GROUND + ["ssr"])
put(["phase10/qa_ground_capture.png"], DAY_GROUND + ["ssr", "hud", "panels"])
put(["phase10/qa_ground_off.png"], DAY_GROUND + ["hud", "panels"])
put(["phase10/qa_ground_night_plain.png"], [
    "night-sky", "dome-key", "light-rig", "look", "exposure",
    "sky-points", "milky", "stars", "sky-lines", "hud", "panels",
])

# --- phase 11: HDR pipeline -------------------------------------------------
put(["phase11/hdr_day.png"], DAY_GROUND + ["sky-points"])
put(["phase11/hdr_dusk.png"], DUSK_GROUND)
put(["phase11/hdr_night.png"], NIGHT_GROUND)
put(["phase11/hdr_day_osm.png"], DAY_GROUND + ["ssr"])
put(["phase11/hdr_night_osm.png"], NIGHT_GROUND + ["ssr"])
put(["phase11/hdr_sun_glare.png"], DAY_GROUND + ["sky-points"])
put(["phase11/hdr_eclipse.png"], [
    "light-rig", "look", "exposure", "sky-points", "moon", "stars", "sky-lines",
])

# --- phase 13: synthetic city ----------------------------------------------
for name, base in [
    ("city_day.png", DAY_GROUND),
    ("city_closeup.png", DAY_GROUND),
    ("city_dusk.png", DUSK_GROUND),
    ("city_night.png", NIGHT_GROUND),
    ("city_signs.png", DUSK_GROUND),
]:
    put(["phase13/" + name], base + ["kerbs", "markings", "ssr"])

# --- phase 14/15: trees + terrain ------------------------------------------
put(["phase14/trees_day.png"], DAY_GROUND)
put(["phase14/trees_dusk.png"], DUSK_GROUND)
put(["phase15/terrain_day.png", "phase15/terrain_horizon.png",
     "phase15/terrain_map.png"], DAY_GROUND)
put(["phase15/terrain_dusk.png"], DUSK_GROUND)
put(["phase15/qa_terrain_day.png"], DAY_GROUND + ["hud", "panels"])
put(["phase15/qa_terrain_dusk.png"], DUSK_GROUND + ["hud", "panels"])

# --- phase 16: clouds, golden DEM hills, About -----------------------------
put(["phase16/trees_closeup.png"], DAY_GROUND)
put(["phase16/sky_clouds.png"], [
    "env-face", "light-rig", "look", "exposure", "terrain", "dem",
    "flora", "trees", "sward", "shrubs", "weather", "clouds", "sky-points",
])
put(["phase16/terrain_dem_hills.png"], DAY_GROUND + ["sites"])
# Wave 14B A2.4: About overlay is drawn over the day landscape → full ground set.
put(["phase16/about_hud.png"], DAY_GROUND + ["hud", "panels", "about"])

# --- phase 17: real-data city path -----------------------------------------
put(["phase17/loop_day.png", "phase17/res_dev_day.png",
     "phase17/ind_day.png", "phase17/golden_day.png",
     "phase17/res_dev_ssr_off.png", "phase17/trees_blades_closeup.png",
     "phase17/loc_switch_golden.png", "phase17/loc_switch_res.png"],
    SITE_DAY)
put(["phase17/loop_dusk.png", "phase17/loop_ssr_off.png"], SITE_NIGHT)
put(["phase17/junction_loop.png", "phase17/junction_res.png",
     "phase17/junction_ind.png", "phase17/junction_golden.png"], JUNCTION)
put(["phase17/golden_scrub.png"], SCRUB)

# --- phase 18: Wave 12 light/life captures ---------------------------------
put(["phase18/loop_day.png", "phase18/res_day.png", "phase18/ind_day.png",
     "phase18/golden_day.png"], SITE_DAY)
put(["phase18/loop_goldenhour.png", "phase18/res_goldenhour.png",
     "phase18/hero_res_goldenhour.png", "phase18/ind_goldenhour.png",
     "phase18/golden_goldenhour.png"], SITE_GH)
put(["phase18/loop_night.png", "phase18/hero_loop_dusk.png",
     "phase18/res_night.png", "phase18/golden_night.png"], SITE_NIGHT)
put(["phase18/glass_closeup.png"], GLASS_CLOSEUP)
put(["phase18/golden_scrub.png"], SCRUB)
for name in ["clouds_clear.png", "clouds_sct.png", "clouds_ovc.png"]:
    put(["phase18/" + name], DAY_GROUND + ["kerbs", "markings", "sites", "ssr", "weather", "clouds"])
put(["phase18/clouds_night_ovc.png"],
    NIGHT_GROUND + ["kerbs", "markings", "sites", "ssr", "weather", "clouds"])
put(["phase18/planets_zoom.png", "phase18/saturn_zoom.png"],
    ["sky-points", "planets", "light-rig", "look", "exposure"])
put(["phase18/layers_weather_veg.png"], ["hud", "panels", "toggles", "weather"])
# Wave 13 Phase A (D11b): HUD-on status footer probe (one pill, <= 3 rows).
put(["phase18/hud_footer.png"], SITE_DAY + ["hud", "panels", "weather", "clouds"])
put(["phase18/qa_light_env.png"], SITE_GH + ["ssr"])
# Wave 14B A2.4: the site chip bar sits over the day landscape (ground set).
put(["phase18/site_chips.png"], DAY_GROUND + ["sites", "hud", "panels", "chips"])
put(["phase18/tod_strip.png"], [
    "night-sky", "dome-key", "env-face", "light-rig", "look", "exposure",
    "glass", "facade", "terrain", "flora", "trees", "sward", "shrubs", "roads",
    "kerbs", "markings", "dem", "sites", "ssr", "stars", "sky-lines",
])

# --- Wave 14B Phase R.2: golden-hour sun-facing captures (phase20) ---------
# The only captures where the aureole / sun-disc caps are evaluable: the phase18
# golden-hour commands with the look turned toward the Sun (yaw 292, pitch 10;
# Sun az 292.6 deg, alt 10.07 deg at both JDs).
put(["phase20/res_golden_sunface.png", "phase20/golden_golden_sunface.png"],
    ["dome-key", "light-rig", "look", "golden", "sunface"])

# --- Wave 14B A2.4: content integration (phase20) ----------------------------
# 7 new captures for the A2.4 change set `facade,doors,signage,terrain,roads,
# kerbs,markings,materials,tone,flora,trees,sward,shrubs,sites,kit`:
#   doors_closeup           near-band kit door + shutter on chicago_res
#   kit_sign_closeup_day    loop BAKERY kit sign + awning + door (day)
#   kit_sign_closeup_night  same view at JD 2461213.60 — emissive lightbox lit
#   kerb_closeup           8-column kerb profile (0.30 m gutter + 0.15 m kerb)
#   glass_sheen_closeup     phase18 glass_closeup view re-shot in phase20
#   hero_tree_5m/10m        hero v10 (Light level) tree, phase3 fixture
put(["phase20/doors_closeup.png"], SITE_DAY + ["kit", "doors", "signage"])
put(["phase20/kit_sign_closeup_day.png"], SITE_DAY + ["kit", "signage"])
put(["phase20/kit_sign_closeup_night.png"], SITE_NIGHT + ["kit", "signage"])
put(["phase20/kerb_closeup.png"], SITE_DAY)
put(["phase20/glass_sheen_closeup.png"], GLASS_CLOSEUP)
put(["phase20/hero_tree_5m.png", "phase20/hero_tree_10m.png"], DAY_GROUND)
# Contact sheets (pairs built with PIL in scratch, see NOTES §A2.4; no single
# capture command — derived from the two rows named in NOTES).
put(["phase20/sheets/probes_off_on_veg.png"],
    ["sheets", "probes", "terrain", "flora", "trees", "sward", "shrubs", "exposure"])
put(["phase20/sheets/sheen_off_on_glass.png"],
    ["sheets", "glass", "sheen", "ssr", "facade", "sites", "exposure"])
put(["phase20/sheets/shadows_off_on_golden.png"],
    ["sheets", "shadows", "dome-key", "light-rig", "look", "exposure", "golden", "terrain", "flora"])
put(["phase20/sheets/kit_off_on_street.png"],
    ["sheets", "kit", "doors", "signage", "facade", "terrain", "flora", "trees", "roads", "kerbs", "sites", "exposure"])
put(["phase20/sheets/kerbs_before_after.png"],
    ["sheets", "kerbs", "roads", "terrain", "markings", "sites", "exposure"])
put(["phase20/sheets/hero_v9_v10.png"],
    ["sheets", "flora", "trees", "sward", "terrain", "exposure"])
put(["phase20/sheets/junction_before_after.png"],
    ["sheets", "kerbs", "roads", "markings", "terrain", "sites", "facade", "exposure"])

# --- Wave 15 Phase A: renderer v2 foundation (phase21) ---------------------
# Captures reframed/added for app 1.5.0 (gpu3d v0.32, facade v0.10, terrain
# v0.9, flora v1.1, BCn textures, decal markings, day-phase weight).
W15_BCN = ["bcn"]
W15_DEC = ["decals"]
put(["phase21/kerb_straight.png"], SITE_DAY + ["materials"] + W15_BCN + W15_DEC)
put(["phase21/kerb_dropped.png"], SITE_DAY + ["materials"] + W15_BCN + W15_DEC)
put(["phase21/hero_tree_full_5m.png", "phase21/hero_tree_full_10m.png"],
    DAY_GROUND + ["sites"] + W15_BCN)
put(["phase21/qa_content_day.png"],
    SITE_DAY + ["materials", "kit", "doors", "signage"] + W15_BCN + W15_DEC)
put(["phase21/qa_protocol_spill_off.png", "phase21/qa_protocol_sign_on.png"],
    SITE_NIGHT + ["kit", "doors", "signage", "materials"] + W15_BCN + W15_DEC)
put(["phase21/qa_hero_lod.png"], DAY_GROUND + ["sites"] + W15_BCN)
put(["phase21/sheets/doors_v09_v10.png"],
    ["sheets", "kit", "doors", "signage", "facade", "terrain", "flora", "trees", "roads", "sites"] + W15_BCN)
put(["phase21/sheets/kerb_v08_v09.png"],
    ["sheets", "kerbs", "roads", "markings", "terrain", "materials", "sites"] + W15_BCN + W15_DEC)
put(["phase21/sheets/hero_v10_v11.png", "phase21/sheets/hero_light_full.png"],
    ["sheets", "flora", "trees", "sward", "terrain", "sites"] + W15_BCN)
put(["phase21/sheets/sign_day_v09_v10.png", "phase21/sheets/sign_night_v09_v10.png",
     "phase21/sheets/kit_sign_night_off_on.png"],
    ["sheets", "kit", "doors", "signage", "facade", "terrain", "roads", "sites"] + W15_BCN)
put(["phase21/sheets/bcn_on_off.png", "phase21/sheets/bcn_off_on_terrain.png"],
    SITE_DAY + ["materials", "tone"] + W15_BCN + ["sheets"])
put(["phase21/sheets/tod_strip_before_after.png"],
    ["sheets", "dome-key", "look", "exposure", "terrain", "flora", "trees", "sward", "roads", "sites"] + W15_BCN)
put(["phase21/sheets/junction_apron_before_after.png"],
    ["sheets", "kerbs", "roads", "markings", "terrain", "sites", "facade"] + W15_BCN + W15_DEC)

# --- Wave 16 Phase A (partial): renderer v2 QA captures (phase22) -----------
# Seen increment: renderer v2 default (TAA 1x, G-buffer AO, depth-equal decals,
# weather spread bake). Planar glass / D18 / RT / structures enrichment are NOT
# in this increment (KI-W16); the global regen was not run.
W16_AA = ["aa"]
put(["phase22/qa_renderer_day.png"],
    SITE_DAY + W16_AA + W15_BCN + W15_DEC)
put(["phase22/qa_aa_day.png"],
    SITE_DAY + W16_AA + W15_BCN + W15_DEC)
put(["phase22/qa_glass_day.png"],
    SITE_DAY + W16_AA + W15_BCN + W15_DEC)

# --- Wave 16 Phase A-IIc2: renderer v2 global regen (phase22 new rows) ------
# New captures for the v2 look: TAA edge/mullion closeup (1x + 2x), planar
# glass closeup, D18 tinted glazing day/dusk/night, loop glazing + tower
# street reframes, structures parts, BAKERY reframe (AC3 day + night).
W16_P = ["planar"]
put(["phase22/aa_edges_closeup.png", "phase22/aa_edges_closeup_2x.png"],
    SITE_DAY + W16_AA + W15_BCN + W15_DEC + W16_P)
put(["phase22/glass_planar_closeup.png"], GLASS_CLOSEUP + W16_AA + W16_P)
put(["phase22/glass_tint_day.png"], SITE_DAY + W16_AA + W16_P)
put(["phase22/glass_tint_dusk.png"], SITE_GH + W16_AA + W16_P + ["sky-radiance", "aerial", "frame-graph"])
put(["phase22/glass_tint_night.png"], SITE_NIGHT + W16_AA + W16_P)
put(["phase22/loop_glazing_day.png", "phase22/loop_tower_street.png", "phase22/loop_parts_day.png"],
    SITE_DAY + W16_AA + W16_P)
put(["phase22/kit_sign_closeup_day.png"], SITE_DAY + ["kit", "signage"] + W16_P)
put(["phase22/kit_sign_closeup_night.png"], SITE_NIGHT + ["kit", "signage"] + W16_P)
# --- Wave 17 P1: OpenFreeMap city tiles (phase23) ---------------------------
CITY_TILES = ["city-tiles", "sites"]
put(["phase23/tiles_chicago_day.png"], DAY_GROUND + CITY_TILES + ["kerbs", "markings", "ssr"])
put(["phase23/tiles_chicago_dusk.png"], GH_GROUND + CITY_TILES + ["kerbs", "markings", "ssr", "sky-radiance", "aerial", "frame-graph"])
put(["phase23/tiles_chicago_night.png"], NIGHT_GROUND + CITY_TILES + ["kerbs", "markings", "ssr"])
put(["phase23/tiles_barcelona_day.png"], DAY_GROUND + CITY_TILES + ["kerbs", "markings", "ssr"])
put(["phase23/qa_city_tiles.png"], DAY_GROUND + CITY_TILES + ["kerbs", "markings", "ssr", "hud", "panels"])
# --- Wave 17 P3 T3.8: lakefront water captures (phase24) --------------------
# `chicago_lake` (900 m bake at 41.8870,-87.6050): 10 water bodies at lake
# level 175.8 m drawn by the T3.7 ground-pass water renderer (surface + bank +
# foam, `SKY_WATER` gate default ON). Framing (view 0,0, yaw 340, pitch -8,
# eye 30 m) is the post-KI-W17-9 recapture: the site centre 0,0 is in Lake
# Michigan and the view looks NNW across open water at Navy Pier, its
# breakwater + lighthouse and the Streeterville towers on the real shore (the
# old -520,600 view stood on land the bogus bowtie polygon had flooded). The
# day/dusk/night rows carry the new `water` tag, and `lake_day_wateroff.png`
# is the `SKY_WATER=off` A/B of the same view (tagged `water` too: it renders
# the same site, the gate A/B must move together when the water look changes).
W17_WATER = ["water"]
put(["phase24/lake_day.png", "phase24/lake_day_wateroff.png"], SITE_DAY + W17_WATER)
put(["phase24/lake_dusk.png"], SITE_NIGHT + W17_WATER)
put(["phase24/lake_night.png"], SITE_NIGHT + W17_WATER)
# --- Wave 17 P4 T4.6: hero-building captures (phase25) ----------------------
# `chicago` (the Loop bundle, 192 buildings, 33 hero records under
# data/landmarks/chicago/heroes.json) with the `SKY_HEROES` gate ON by default
# (T4.6 flipped it): the 33 heroes render at LOD_NEAR, the footprint mask
# drops 10 generic buildings (192 -> 182) and the status line gains the
# ` · heroes: 33` suffix. Framing: South LaSalle Street at street level
# (view -205,-70 = on LaSalle St, yaw 167 down the canyon to the Chicago Board
# of Trade at -171.5,76.8 — 141 m ahead and centred, pitch 16, fov 62, eye
# 2.0 m) so the hero walls stand left/right and the Board of Trade closes the
# canyon. `heroes_off.png` is the `SKY_HEROES=off` A/B of heroes_day.png.
W17_LANDMARKS = ["landmarks"]
put(["phase25/heroes_day.png", "phase25/heroes_off.png"], SITE_DAY + W17_LANDMARKS)
put(["phase25/heroes_night.png"], SITE_NIGHT + W17_LANDMARKS)
# --- Wave 17 P5 T5.6: traffic / boats / snow captures (phase26) ------------
# `chicago` day+night with the `SKY_CARS` gate ON (120 cars on the road graph):
# view 42,-8 is the Dearborn/Jackson junction, eye 55 m, yaw 0 (north) down the
# canyon, pitch -30 — the elevated street framing where the 4.4 m car boxes and
# the night lamps/trails read (the T5.5 300 m overview leaves them 2-4 px).
# `boats_lake_day.png` is `chicago_lake` with `SKY_BOATS` ON: view -631,86
# looks north at the DuSable Harbor boat (t = 10 s pose) 23 m away, eye 6 m.
# (Water v0.3.0 changed the loop: the 979 m 12 m-inset route puts the t = 10 s
# pose at (-630.9, 62.8), so the round-3 recapture moved the view from
# -638,281 to -631,86 — same 23 m standoff.)
# `snow_chicago_day.png` is the phase25 LaSalle canyon framing with the
# `SKY_SNOW` gate ON and the synthetic snow weather fixture (`.Snow` →
# intensity 1.0, 4000 flakes, overcast sky).
W17_TRAFFIC = ["traffic"]
W17_BOATS = ["boats"]
W17_SNOW = ["snow"]
put(["phase26/traffic_day.png"], SITE_DAY + W17_TRAFFIC)
put(["phase26/traffic_night.png"], SITE_NIGHT + W17_TRAFFIC)
put(["phase26/boats_lake_day.png"], SITE_DAY + W17_BOATS)
put(["phase26/snow_chicago_day.png"], SITE_DAY + W17_SNOW)
# --- Wave 17 P7: sky-object labels (phase27) --------------------------------
# The label layer (planets, Sun/Moon, comets, cardinal letters — web
# `label-pass.ts` parity) on two HUD-on frames at the committed night instant
# (JD 2461395.75, Chicago 41.8781 N / 87.6298 W):
#  * `planet_labels_night.png` aims at Jupiter (az 102.3, alt 33.1): the
#    `Jupiter` label sits on the planet's disc, with `Mars`, the comet labels
#    `1P/Halley` + `109P/Swift-Tuttle` and four constellation names around it.
#  * `planet_labels_horizon.png` looks due north down to the horizon (yaw 0,
#    pitch 10): the cardinal `N` on the 0.02 rad horizon line. The default
#    view pitch (26.36 deg) puts N at y = 696, inside the approximate bottom
#    dock obstacle that starts at y = 694 (`sky.hud.hud_obstacles`, the real
#    dock top is y = 739) — KI-W17-31.
W17_LABELS = ["labels"]
put(["phase27/planet_labels_night.png"], NIGHT_GROUND + ["planets", "hud"] + W17_LABELS)
put(["phase27/planet_labels_horizon.png"], NIGHT_GROUND + ["hud"] + W17_LABELS)
# Contact sheets (PIL composites, see phase22 NOTES; no single capture command).
put(["phase22/sheets/aa_off_taa_ssaa.png"], ["sheets", "aa", "light-rig", "exposure", "facade", "terrain", "roads", "sites"])
put(["phase22/sheets/glass_planar_rt_4way.png"], ["sheets", "glass", "planar", "rt", "ssr", "facade", "sites"])
put(["phase22/sheets/glass_tint_vs_head.png"], ["sheets", "glass", "planar", "facade", "sites"])
put(["phase22/sheets/loop_glazing_vs_head.png"], ["sheets", "glass", "planar", "facade", "sites"])
put(["phase22/sheets/ao_gb_vs_ssao.png"], ["sheets", "ambient", "light-rig", "exposure", "facade", "terrain", "sites"])
put(["phase22/sheets/kerb_v091_vs_v090.png"], ["sheets", "kerbs", "roads", "terrain", "materials", "sites"])
put(["phase22/sheets/sign_words_v11.png"], ["sheets", "kit", "signage", "facade", "sites"])
put(["phase22/sheets/overture_parts_vs_head.png"], ["sheets", "facade", "sites"])
put(["phase22/sheets/osm_tags_vs_head.png"], ["sheets", "facade", "sites"])
put(["phase22/sheets/bcn_on_off.png"], SITE_DAY + ["materials", "tone", "bcn", "sheets"])
put(["phase22/sheets/env_face_kept.png"], ["sheets", "env-face", "look", "exposure", "sites"])

# --- Wave 13 Phase 4: content closeups (phase19) ---------------------------
PHASE19 = SITE_DAY + ["materials", "tone"]
put(["phase19/res_street_closeup.png", "phase19/res_tree_closeup.png",
     "phase19/roads_closeup.png"], PHASE19)

# Wave 13 Phase 4: every capture that renders the ground scene depends on the
# terrain/facade/flora material + tone change set (even at night: terrain and
# lit buildings remain visible); pure-sky rows keep their byte-identical guard.
for _p in list(TAGS.keys()):
    _ts = TAGS[_p]
    if any(_t in _ts for _t in ("facade", "terrain", "flora", "trees", "roads", "kerbs")):
        for _t in ("materials", "tone"):
            if _t not in _ts:
                _ts.append(_t)

# --- Wave 13 Phase 3: lit-capture tags -------------------------------------
# The physical radiance dome, luminance-keyed exposure and aerial sky-sample
# change every capture whose rendered Sun altitude is > 0° (day/golden-hour
# captures; night and dusk stay byte-identical on the keyed palette path).
# `frame-graph` marks captures regenerated on the FrameBatch path.
LIT_EXTRA = ["sky-radiance", "aerial", "frame-graph"]
# UI dark-panel captures that still show the lit scene background.
ALWAYS_LIT = {
    "phase18/layers_weather_veg.png",
    "phase18/tod_strip.png",
    # Dusk QA capture rendered immediately after a day frame: the stale day
    # env face set (radiance dome) is still bound for reflections, so this
    # dusk capture genuinely moves with the radiance change (max 29 DN).
    "phase15/qa_terrain_dusk.png",
}
# Space-view cards rendered at night (Sun below the horizon): dome untouched.
NEVER_LIT = {
    "phase18/planets_zoom.png",
    "phase18/saturn_zoom.png",
}

for _p in list(TAGS.keys()):
    _ts = TAGS[_p]
    if _p in NEVER_LIT:
        continue
    _lit = _p in ALWAYS_LIT or ("exposure" in _ts and "night-sky" not in _ts)
    if _lit:
        for _t in LIT_EXTRA:
            if _t not in _ts:
                _ts.append(_t)

# ---------------------------------------------------------------------------
# Curated capture commands (run from repo root; $APP = release binary built
# with `blood build sky.app.main -o /tmp/skyapp --release`). Sources: each
# phase NOTES.md documented commands + scratch w12p7/regen_all.sh. null where
# the repo does not document a complete runnable command.
# ---------------------------------------------------------------------------


def cap(png, jd, extra=""):
    return ("SKY_STORE_DIR=$(mktemp -d) " + extra +
            "SKY_CAPTURE_PNG=%s SKY_CAPTURE_JD=%s SKY_CAPTURE_SIZE=1280x880 $APP" % (png, jd))


def qa(script, env=""):
    return (env + "SKY_STORE_DIR=$(mktemp -d) SKY_QA_SCRIPT=%s $APP" % script)


P17_BASE = ("SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=%s SKY_LAYERS=osm "
            "SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_SSR=%s "
            "SKY_CAPTURE_VIEW_X=%s SKY_CAPTURE_VIEW_Z=%s SKY_CAPTURE_YAW=%s "
            "SKY_CAPTURE_PITCH=%s SKY_CAPTURE_FOV=%s SKY_CAPTURE_EYE_Y=%s "
            "SKY_CAPTURE_JD=%s SKY_CAPTURE_PNG=tests/fixtures/phase17/%s $APP")


def p17(png, site, vx, vz, yaw, pitch, fov, eye, jd, ssr="on"):
    return P17_BASE % (site, ssr, vx, vz, yaw, pitch, fov, eye, jd, png)


P18_BASE = ("SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=%s SKY_LAYERS=osm "
            "%sSKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=%s "
            "SKY_CAPTURE_VIEW_Z=%s SKY_CAPTURE_YAW=%s SKY_CAPTURE_PITCH=%s "
            "SKY_CAPTURE_FOV=%s SKY_CAPTURE_EYE_Y=%s SKY_CAPTURE_JD=%s %s"
            "SKY_CAPTURE_PNG=tests/fixtures/phase18/%s $APP")


def p18(png, site, vx, vz, yaw, pitch, fov, eye, jd, extra="", status_off=True):
    status = "SKY_STATUS=off " if status_off else ""
    return P18_BASE % (site, status, vx, vz, yaw, pitch, fov, eye, jd, extra, png)


P19_BASE = P18_BASE.replace("phase18/", "phase19/")
P20_BASE = P18_BASE.replace("phase18/", "phase20/")
P21_BASE = P18_BASE.replace("phase18/", "phase21/")
P22_BASE = P18_BASE.replace("phase18/", "phase22/")


def p22(png, site, vx, vz, yaw, pitch, fov, eye, jd, extra="", status_off=True):
    status = "SKY_STATUS=off " if status_off else ""
    return P22_BASE % (site, status, vx, vz, yaw, pitch, fov, eye, jd, extra, png)


def p21(png, site, vx, vz, yaw, pitch, fov, eye, jd, extra="", status_off=True):
    status = "SKY_STATUS=off " if status_off else ""
    return P21_BASE % (site, status, vx, vz, yaw, pitch, fov, eye, jd, extra, png)


def p19(png, site, vx, vz, yaw, pitch, fov, eye, jd, extra="", status_off=True):
    status = "SKY_STATUS=off " if status_off else ""
    return P19_BASE % (site, status, vx, vz, yaw, pitch, fov, eye, jd, extra, png)


def p20(png, site, vx, vz, yaw, pitch, fov, eye, jd, extra="", status_off=True):
    status = "SKY_STATUS=off " if status_off else ""
    return P20_BASE % (site, status, vx, vz, yaw, pitch, fov, eye, jd, extra, png)


P3_OSM = "SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase3 SKY_LAYERS=osm,horizon "
# Wave 17 P3 T3.8 lakefront framing (KI-W17-9 recapture): view 0,0 (the site
# centre is in Lake Michigan), yaw 340 (NNW) across open water to Navy Pier,
# its breakwater + lighthouse and the Streeterville towers on the real shore;
# pitch -8, eye 30 m; SKY_LOD_NEAR/MID equal the loc defaults (pinned as
# phase17/18/23 do). `extra` carries `SKY_WATER=off ` for the gate A/B.
P24_BASE = ("SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=chicago_lake SKY_LAYERS=osm "
            "SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=0 "
            "SKY_CAPTURE_VIEW_Z=0 SKY_CAPTURE_YAW=340 SKY_CAPTURE_PITCH=-8 SKY_CAPTURE_EYE_Y=30 "
            "SKY_CAPTURE_JD=%s %sSKY_CAPTURE_PNG=tests/fixtures/phase24/%s $APP")


def p24(png, jd, extra=""):
    return P24_BASE % (jd, extra, png)


# Wave 17 P4 T4.6 hero-city framing: South LaSalle Street at street level
# (view -205,-70 is on the LaSalle roadway, yaw 167 looks down the canyon to
# the Chicago Board of Trade at -171.5,76.8), pitch 16, fov 62, eye 2.0 m.
# `extra` carries `SKY_HEROES=off ` for the gate A/B (phase25/heroes_off.png).
P25_BASE = ("SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=chicago SKY_LAYERS=osm "
            "SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=-205 "
            "SKY_CAPTURE_VIEW_Z=-70 SKY_CAPTURE_YAW=167 SKY_CAPTURE_PITCH=16 SKY_CAPTURE_FOV=62 "
            "SKY_CAPTURE_EYE_Y=2.0 SKY_CAPTURE_JD=%s %sSKY_CAPTURE_PNG=tests/fixtures/phase25/%s $APP")


def p25(png, jd, extra=""):
    return P25_BASE % (jd, extra, png)


# Wave 17 P5 T5.6 traffic/boats/snow framing. `chicago` traffic: view 42,-8 (the
# Dearborn/Jackson junction) at eye 55 m, yaw 0 north down the canyon, pitch -30
# — elevated Loop framing where the 4.4 m car boxes and the night lamps/trails
# read. `extra` carries `SKY_CARS=on SKY_CARS_N=120 ` (120 agents on the 308
# road-graph edges) or `SKY_SNOW=on SKY_SNOW_N=4000 SKY_WEATHER=fixture:... `.
P26_TRAFFIC_BASE = ("SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=chicago SKY_LAYERS=osm "
                    "SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=42 "
                    "SKY_CAPTURE_VIEW_Z=-8 SKY_CAPTURE_YAW=0 SKY_CAPTURE_PITCH=-30 "
                    "SKY_CAPTURE_FOV=62 SKY_CAPTURE_EYE_Y=55 SKY_CAPTURE_JD=%s %s"
                    "SKY_CAPTURE_PNG=tests/fixtures/phase26/%s $APP")


def p26t(png, jd, extra=""):
    return P26_TRAFFIC_BASE % (jd, extra, png)


# `boats_lake_day.png`: view -631,86 looks north at the DuSable Harbor boat
# (the t = 10 s pose of the 979 m 12 m-inset loop, water v0.3.0), eye 6 m —
# 23 m away, the closest framing where the hull + cabin boxes read on the
# water.
P26_BOATS = ("SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=chicago_lake SKY_LAYERS=osm "
             "SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=-631 "
             "SKY_CAPTURE_VIEW_Z=86 SKY_CAPTURE_YAW=2 SKY_CAPTURE_PITCH=-5 SKY_CAPTURE_FOV=62 "
             "SKY_CAPTURE_EYE_Y=6 SKY_CAPTURE_JD=%s SKY_BOATS=on SKY_BOATS_N=4 "
             "SKY_CARS=on SKY_CARS_N=40 SKY_CAPTURE_PNG=tests/fixtures/phase26/%s $APP")


def p26b(png, jd):
    return P26_BOATS % (jd, png)


# `snow_chicago_day.png`: the phase25 LaSalle canyon framing (view -205,-70 on
# the South LaSalle roadway, yaw 167 down the canyon, pitch 16, fov 62, eye
# 2.0 m) — street level, so the `.Snow` overcast sky fills the top of the frame
# and the 1-px flakes read against the dark road and walls.
P26_SNOW_BASE = P25_BASE.replace("tests/fixtures/phase25/", "tests/fixtures/phase26/")


def p26s(png, jd, extra=""):
    return P26_SNOW_BASE % (jd, extra, png)


P18_RES = ("SKY_CAPTURE_VIEW_X=127.9 SKY_CAPTURE_VIEW_Z=111.0 SKY_CAPTURE_YAW=80 "
           "SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=62 SKY_CAPTURE_EYE_Y=2.4 ")

COMMANDS = {
    # phase 2
    "phase2/chicago_day.png": cap("tests/fixtures/phase2/chicago_day.png", "2461213.25"),
    "phase2/chicago_night.png": cap("tests/fixtures/phase2/chicago_night.png", "2461395.75"),
    # phase 3
    "phase3/chicago_osm_horizon.png": cap(
        "tests/fixtures/phase3/chicago_osm_horizon.png", "2461213.375", P3_OSM),
    # phase 4
    "phase4/hud_day.png": cap(
        "tests/fixtures/phase4/hud_day.png", "2461213.25",
        "SKY_HUD=1 SKY_HUD_PANELS=sky,layers "),
    "phase4/hud_night.png": cap(
        "tests/fixtures/phase4/hud_night.png", "2461395.75",
        "SKY_HUD=1 SKY_HUD_PANELS=sky,layers "),
    "phase4/qa/qa_script_capture.png": qa(
        "tests/fixtures/phase4/qa/qa_day_night.script",
        "SKY_DATA_FIXTURES=tests/fixtures/phase3 "),
    # phase 5/6
    "phase5/picker_open.png": qa(
        "tests/fixtures/phase5/qa_picker.script",
        "SKY_TILE_FIXTURES=tests/fixtures/phase5 "
        "SKY_SEARCH_FIXTURE=plasma/geocode/tests/fixtures/search_chicago.json "
        "SKY_HUD_PICKER=1 SKY_HUD_PANELS=sky,layers "),
    "phase6/constellation_card.png": cap(
        "tests/fixtures/phase6/constellation_card.png", "2461395.75",
        "SKY_HUD=1 SKY_HUD_PANELS=sky,layers SKY_CARD=Orion "),
    "phase6/located.png": qa(
        "tests/fixtures/phase6/qa_locate.script",
        "SKY_IPLOC_FIXTURE=plasma/geocode/tests/fixtures/ip_locate_sample.json "
        "SKY_HUD_PICKER=1 SKY_HUD_PANELS=sky,layers "),
    # phase 7/8/9/12 QA-script captures
    "phase7/galaxy_m31_observed.png": qa("tests/fixtures/phase7/qa_views.script"),
    "phase7/galaxy_m31_face.png": qa("tests/fixtures/phase7/qa_views.script"),
    "phase7/galaxy_ngc4565_edge.png": qa("tests/fixtures/phase7/qa_views.script"),
    "phase7/milkyway_oblique.png": qa("tests/fixtures/phase7/qa_views.script"),
    "phase7/milkyway_face.png": qa("tests/fixtures/phase7/qa_views.script"),
    "phase7/milkyway_sun.png": qa("tests/fixtures/phase7/qa_views.script"),
    "phase8/solar_overview.png": qa("tests/fixtures/phase8/qa_solar.script"),
    "phase8/solar_earth.png": qa("tests/fixtures/phase8/qa_solar.script"),
    "phase8/solar_saturn.png": qa("tests/fixtures/phase8/qa_solar.script"),
    "phase8/solar_comets.png": qa("tests/fixtures/phase8/qa_solar.script"),
    "phase8/solar_comet_1p.png": qa("tests/fixtures/phase8/qa_solar.script"),
    "phase9/art_night.png": qa("tests/fixtures/phase9/qa_art.script"),
    "phase9/art_off.png": qa("tests/fixtures/phase9/qa_art.script"),
    "phase9/art_orion.png": qa("tests/fixtures/phase9/qa_art.script"),
    "phase9/art_day.png": qa("tests/fixtures/phase9/qa_art.script"),
    "phase9/art_day_off.png": qa("tests/fixtures/phase9/qa_art.script"),
    "phase12/galaxy_m31_t10.png": qa("tests/fixtures/phase12/qa_anim.script"),
    "phase12/milky_diff_t10.png": qa("tests/fixtures/phase12/qa_anim.script"),
    "phase12/solar_1x.png": qa("tests/fixtures/phase12/qa_anim.script"),
    # phase 10
    "phase10/enhanced_day.png": cap("tests/fixtures/phase10/enhanced_day.png", "2461213.25"),
    "phase10/enhanced_night.png": cap("tests/fixtures/phase10/enhanced_night.png", "2461395.75"),
    "phase10/enhanced_day_osm.png": cap(
        "tests/fixtures/phase10/enhanced_day_osm.png", "2461213.375", P3_OSM),
    "phase10/enhanced_night_osm.png": cap(
        "tests/fixtures/phase10/enhanced_night_osm.png", "2461395.75", P3_OSM),
    "phase10/enhanced_dusk_osm.png": cap(
        "tests/fixtures/phase10/enhanced_dusk_osm.png", "2461213.576388889", P3_OSM),
    "phase10/enhanced_shadows_osm.png": cap(
        "tests/fixtures/phase10/enhanced_shadows_osm.png", "2461213.083333333", P3_OSM),
    "phase10/qa_ground_capture.png": qa(
        "tests/fixtures/phase10/qa_ground.script", P3_OSM),
    "phase10/qa_ground_off.png": qa(
        "tests/fixtures/phase10/qa_ground.script", P3_OSM),
    "phase10/qa_ground_night_plain.png": qa(
        "tests/fixtures/phase10/qa_ground.script", P3_OSM),
    # phase 11
    "phase11/hdr_day.png": cap("tests/fixtures/phase11/hdr_day.png", "2461213.25"),
    "phase11/hdr_dusk.png": cap("tests/fixtures/phase11/hdr_dusk.png", "2461213.576388889"),
    "phase11/hdr_night.png": cap("tests/fixtures/phase11/hdr_night.png", "2461395.75"),
    "phase11/hdr_day_osm.png": cap(
        "tests/fixtures/phase11/hdr_day_osm.png", "2461213.375", P3_OSM),
    "phase11/hdr_night_osm.png": cap(
        "tests/fixtures/phase11/hdr_night_osm.png", "2461395.75", P3_OSM),
    "phase11/hdr_sun_glare.png": (
        "SKY_STORE_DIR=$(mktemp -d) SKY_CAPTURE_PNG=tests/fixtures/phase11/hdr_sun_glare.png "
        "SKY_CAPTURE_JD=2461213.083333333 SKY_CAPTURE_YAW=92.0268 SKY_CAPTURE_PITCH=38.7931 $APP"),
    "phase11/hdr_eclipse.png": (
        "SKY_STORE_DIR=$(mktemp -d) SKY_CAPTURE_PNG=tests/fixtures/phase11/hdr_eclipse.png "
        "SKY_CAPTURE_JD=2460409.279166667 SKY_CAPTURE_YAW=201.3258 SKY_CAPTURE_PITCH=53.9921 "
        "SKY_CAPTURE_FOV=12 $APP"),
    # phase 13
    "phase13/city_day.png": cap(
        "tests/fixtures/phase13/city_day.png", "2461213.145833333",
        "SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase13 SKY_LAYERS=osm "
        "SKY_CAPTURE_YAW=-8 SKY_CAPTURE_PITCH=12 SKY_CAPTURE_FOV=68 SKY_CAPTURE_EYE_Y=2.5 "),
    "phase13/city_dusk.png": cap(
        "tests/fixtures/phase13/city_dusk.png", "2461213.576388889",
        "SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase13 SKY_LAYERS=osm "),
    "phase13/city_night.png": cap(
        "tests/fixtures/phase13/city_night.png", "2461395.75",
        "SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase13 SKY_LAYERS=osm "),
    "phase13/city_closeup.png": cap(
        "tests/fixtures/phase13/city_closeup.png", "2461213.083333333",
        "SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase13 SKY_LAYERS=osm "
        "SKY_CAPTURE_YAW=-26.565 SKY_CAPTURE_PITCH=5.5 SKY_CAPTURE_FOV=24 "),
    "phase13/city_signs.png": cap(
        "tests/fixtures/phase13/city_signs.png", "2461213.576388889",
        "SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase13 SKY_LAYERS=osm "
        "SKY_CAPTURE_YAW=-30.6 SKY_CAPTURE_PITCH=0 SKY_CAPTURE_FOV=36 SKY_CAPTURE_EYE_Y=3.0 "),
    # phase 14
    "phase14/trees_day.png": cap(
        "tests/fixtures/phase14/trees_day.png", "2461213.25",
        P3_OSM + "SKY_CAPTURE_YAW=-140 SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=62 SKY_CAPTURE_EYE_Y=1.6 "),
    "phase14/trees_dusk.png": cap(
        "tests/fixtures/phase14/trees_dusk.png", "2461213.576388889",
        P3_OSM + "SKY_CAPTURE_YAW=0 SKY_CAPTURE_PITCH=10 SKY_CAPTURE_FOV=66 "),
    # phase 15
    "phase15/terrain_day.png": cap(
        "tests/fixtures/phase15/terrain_day.png", "2461213.447916667",
        P3_OSM + "SKY_CAPTURE_YAW=20 SKY_CAPTURE_PITCH=-2 SKY_CAPTURE_FOV=78 "),
    "phase15/terrain_dusk.png": cap(
        "tests/fixtures/phase15/terrain_dusk.png", "2461213.576388889",
        P3_OSM + "SKY_CAPTURE_YAW=20 SKY_CAPTURE_PITCH=-2 SKY_CAPTURE_FOV=78 "),
    "phase15/terrain_horizon.png": cap(
        "tests/fixtures/phase15/terrain_horizon.png", "2461213.375",
        P3_OSM + "SKY_CAPTURE_YAW=0 SKY_CAPTURE_PITCH=-4 SKY_CAPTURE_FOV=78 "),
    "phase15/terrain_map.png": cap(
        "tests/fixtures/phase15/terrain_map.png", "2461213.447916667",
        P3_OSM + "SKY_CAPTURE_YAW=20 SKY_CAPTURE_PITCH=-32 SKY_CAPTURE_FOV=78 "),
    "phase15/qa_terrain_day.png": qa("tests/fixtures/phase15/qa_terrain.script", P3_OSM),
    "phase15/qa_terrain_dusk.png": qa("tests/fixtures/phase15/qa_terrain.script", P3_OSM),
    # phase 16
    "phase16/trees_closeup.png": cap(
        "tests/fixtures/phase16/trees_closeup.png", "2461213.25",
        P3_OSM + "SKY_CAPTURE_YAW=-140 SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=54 SKY_CAPTURE_EYE_Y=1.6 "),
    "phase16/sky_clouds.png": cap(
        "tests/fixtures/phase16/sky_clouds.png", "2461213.25",
        "SKY_OFFLINE=1 SKY_CLOUDS=on SKY_CAPTURE_YAW=55 SKY_CAPTURE_PITCH=34 SKY_CAPTURE_FOV=70 "),
    "phase16/terrain_dem_hills.png": cap(
        "tests/fixtures/phase16/terrain_dem_hills.png", "2461213.375",
        "SKY_OFFLINE=1 SKY_SITE=golden SKY_DATA_FIXTURES=tests/fixtures/phase16 SKY_LAYERS=osm "
        "SKY_CAPTURE_YAW=15 SKY_CAPTURE_PITCH=-8 SKY_CAPTURE_FOV=74 SKY_CAPTURE_EYE_Y=30 "),
    "phase16/about_hud.png": qa(
        "tests/fixtures/phase16/qa_about.script", "SKY_OFFLINE=1 SKY_HUD=1 SKY_HUD_ABOUT=1 "),
    # phase 17
    "phase17/loop_day.png": p17("loop_day.png", "chicago", "40", "-9", "118", "12", "70", "8.0", "2461213.333333"),
    "phase17/res_dev_day.png": p17("res_dev_day.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4", "2461213.333333"),
    "phase17/ind_day.png": p17("ind_day.png", "chicago_ind", "-95", "60", "345", "4", "65", "3.0", "2461213.333333"),
    "phase17/golden_day.png": p17("golden_day.png", "golden", "-120", "180", "190", "-4", "70", "24.0", "2461213.333333"),
    "phase17/loop_dusk.png": p17("loop_dusk.png", "chicago", "40", "-9", "118", "12", "70", "8.0", "2461213.576388889"),
    "phase17/loop_ssr_off.png": p17("loop_ssr_off.png", "chicago", "40", "-9", "118", "12", "70", "8.0", "2461213.576388889", ssr="off"),
    "phase17/res_dev_ssr_off.png": p17("res_dev_ssr_off.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4", "2461213.333333", ssr="off"),
    "phase17/junction_loop.png": p17("junction_loop.png", "chicago", "53.67", "-12.37", "-107.1", "-10", "60", "3.0", "2461213.333333"),
    "phase17/junction_res.png": p17("junction_res.png", "chicago_res", "125.36", "114.42", "72.7", "-10", "60", "3.0", "2461213.333333"),
    "phase17/junction_ind.png": p17("junction_ind.png", "chicago_ind", "-74.25", "-236.86", "128.8", "-10", "60", "3.0", "2461213.333333"),
    "phase17/junction_golden.png": p17("junction_golden.png", "golden", "-11.09", "17.51", "-53.4", "-10", "60", "3.0", "2461213.333333"),
    "phase17/trees_blades_closeup.png": p17("trees_blades_closeup.png", "chicago_res", "127.9", "111.0", "242", "1", "55", "1.25", "2461213.333333"),
    "phase17/golden_scrub.png": p17("golden_scrub.png", "golden", "625", "-125", "200", "-2", "62", "2.2", "2461213.333333"),
    "phase17/loc_switch_golden.png": qa(
        "tests/fixtures/phase17/qa_location.script",
        "SKY_OFFLINE=1 SKY_SITE=synthetic SKY_LAYERS=osm SKY_QA_HUD=off SKY_QA_EYE_Y=30 "),
    "phase17/loc_switch_res.png": qa(
        "tests/fixtures/phase17/qa_location.script",
        "SKY_OFFLINE=1 SKY_SITE=synthetic SKY_LAYERS=osm SKY_QA_HUD=off SKY_QA_EYE_Y=30 "),
    # phase 18
    "phase18/loop_day.png": p18("loop_day.png", "chicago", "40", "-9", "118", "12", "70", "8.0", "2461213.333333"),
    "phase18/loop_goldenhour.png": p18("loop_goldenhour.png", "chicago", "40", "-9", "118", "12", "70", "8.0", "2461213.516227"),
    "phase18/loop_night.png": p18("loop_night.png", "chicago", "40", "-9", "118", "12", "70", "8.0", "2461216.667"),
    "phase18/hero_loop_dusk.png": p18("hero_loop_dusk.png", "chicago", "40", "-9", "112", "14", "62", "8.0", "2461213.576388889"),
    "phase18/res_day.png": p18("res_day.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4", "2461213.333333"),
    "phase18/res_goldenhour.png": p18("res_goldenhour.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4", "2461213.516227"),
    "phase18/res_night.png": p18("res_night.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4", "2461199.667"),
    "phase18/hero_res_goldenhour.png": p18("hero_res_goldenhour.png", "chicago_res", "127.9", "111.0", "84", "6", "52", "2.4", "2461213.516227"),
    "phase18/ind_day.png": p18("ind_day.png", "chicago_ind", "-95", "60", "345", "4", "65", "3.0", "2461213.333333"),
    "phase18/ind_goldenhour.png": p18("ind_goldenhour.png", "chicago_ind", "-95", "60", "345", "4", "65", "3.0", "2461213.516227"),
    "phase18/golden_day.png": p18("golden_day.png", "golden", "-120", "180", "190", "-4", "70", "24.0", "2461213.333333"),
    "phase18/golden_goldenhour.png": p18("golden_goldenhour.png", "golden", "-120", "180", "190", "-4", "70", "24.0", "2461213.561883"),
    "phase18/golden_night.png": p18("golden_night.png", "golden", "-120", "180", "190", "-4", "70", "24.0", "2461220.708"),
    "phase18/glass_closeup.png": p18("glass_closeup.png", "chicago", "40", "-9", "145", "25", "40", "8.0", "2461213.333333"),
    # Wave 13 Phase A (D11b): HUD-on footer probe — HUD sky panel + weather
    # fixture so every status line (loc/clouds/credits) is present at once.
    "phase18/hud_footer.png": "SKY_OFFLINE=1 SKY_HUD=1 SKY_HUD_PANELS=sky SKY_STORE_DIR=$(mktemp -d) SKY_SITE=chicago_res SKY_LAYERS=osm SKY_WEATHER=fixture:sct_kmdw_281153Z SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=127.9 SKY_CAPTURE_VIEW_Z=111.0 SKY_CAPTURE_YAW=80 SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=62 SKY_CAPTURE_EYE_Y=2.4 SKY_CAPTURE_JD=2461213.291667 SKY_CAPTURE_PNG=tests/fixtures/phase18/hud_footer.png $APP",
    "phase18/golden_scrub.png": p18("golden_scrub.png", "golden", "625", "-125", "200", "-2", "62", "2.2", "2461213.333333"),
    "phase18/clouds_clear.png": p18(
        "clouds_clear.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4",
        "2461213.291667", extra="SKY_WEATHER=fixture:clear_kord_280251Z "),
    "phase18/clouds_sct.png": p18(
        "clouds_sct.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4",
        "2461213.291667", extra="SKY_WEATHER=fixture:sct_kmdw_281153Z "),
    "phase18/clouds_ovc.png": p18(
        "clouds_ovc.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4",
        "2461213.291667", extra="SKY_WEATHER=fixture:ovc_kord_271351Z "),
    "phase18/clouds_night_ovc.png": p18(
        "clouds_night_ovc.png", "chicago_res", "127.9", "111.0", "80", "6", "62", "2.4",
        "2461199.667", extra="SKY_WEATHER=fixture:ovc_kord_271351Z ", status_off=False),
    "phase18/planets_zoom.png": p18(
        "planets_zoom.png", "chicago_res", "127.9", "111.0", "130.089", "24.1623", "0.012", "2.4", "2461374.0"),
    "phase18/saturn_zoom.png": p18(
        "saturn_zoom.png", "chicago_res", "127.9", "111.0", "192.6146", "50.422", "0.016", "2.4", "2461278.875"),
    "phase18/layers_weather_veg.png": (
        "SKY_OFFLINE=1 SKY_HUD=1 SKY_HUD_PANELS=layers SKY_STORE_DIR=$(mktemp -d) "
        "SKY_SITE=chicago_res SKY_LAYERS=osm SKY_LOD_NEAR=130 SKY_LOD_MID=400 " + P18_RES +
        "SKY_CAPTURE_JD=2461213.291667 SKY_CAPTURE_PNG=tests/fixtures/phase18/layers_weather_veg.png $APP"),
    "phase18/qa_light_env.png": qa(
        "tests/fixtures/phase18/qa_light.script",
        "SKY_OFFLINE=1 SKY_SITE=chicago_res SKY_LAYERS=osm SKY_QA_HUD=off "),
    "phase18/site_chips.png": qa(
        "tests/fixtures/phase18/qa_site.script", "SKY_OFFLINE=1 SKY_HUD_PANELS=sky "),
    # Composite of six chicago_res frames at fixed JDs (mosaic helper is not
    # in the repo — command intentionally null, see captures_NOTES.md).
    # Wave 15 A.6: the mosaic helper is now scripts/make_tod_strip.py and the
    # strip is re-made with the single day-phase source (JD 2461213.552083
    # = 20:15 CDT panel).
    "phase18/tod_strip.png": ("SKY_OFFLINE=1 python3 scripts/make_tod_strip.py "
                              "tests/fixtures/phase18/tod_strip.png $APP"),
    # --- Wave 14B Phase R.2: phase18 golden-hour commands, look toward the Sun
    # res: eye 30 m (phase18 street eye 2.4 m buries the 10 deg Sun behind the
    # res street wall — a scratch probe at 2.4 m put the disc behind a building,
    # at 30 m the aureole is dead centre; recorded in phase20/NOTES.md §R.2).
    "phase20/res_golden_sunface.png": p20(
        "res_golden_sunface.png", "chicago_res", "127.9", "111.0", "292", "10", "62", "30.0", "2461213.516227"),
    "phase20/golden_golden_sunface.png": p20(
        "golden_golden_sunface.png", "golden", "-120", "180", "292", "10", "70", "24.0", "2461213.561883"),
    # --- Wave 13 Phase 4: content closeups (phase19) -----------------------
    # Street eye on chicago_res: near-band relief + wall opening mask,
    # scanned substrate, lawns/tone, road wear.
    "phase19/res_street_closeup.png": p19(
        "res_street_closeup.png", "chicago_res", "267", "105", "180", "5", "55", "1.7", "2461213.333333"),
    # Hero tree at ~15-25 m on chicago_res (hero atlas + hero ORM transmission,
    # sward blend ring, 16-tri clump lawn).
    "phase19/res_tree_closeup.png": p19(
        "res_tree_closeup.png", "chicago_res", "121", "108", "70", "6", "50", "1.6", "2461213.333333"),
    # Road surface closeup: scanned asphalt wear (wheel polish / kerb grime /
    # gutter streaks), kerb, markings.
    "phase19/roads_closeup.png": p19(
        "roads_closeup.png", "chicago_res", "125.36", "114.42", "72.7", "-13", "56", "2.0", "2461213.333333"),
    # --- Wave 14B A2.4: content integration (phase20) ----------------------
    # Kit door/shutter, kit sign day/night (emissive lightbox), kerb profile,
    # glass sheen, hero v10 tree (phase3 fixture — camera fixed at origin).
    "phase20/doors_closeup.png": p20(
        "doors_closeup.png", "chicago_res", "121.5", "112.5", "28", "0", "30", "1.7", "2461213.333333"),
    "phase20/kit_sign_closeup_day.png": p20(
        "kit_sign_closeup_day.png", "chicago", "97", "-26.1", "270", "0", "42", "1.8", "2461213.333333"),
    "phase20/kit_sign_closeup_night.png": p20(
        "kit_sign_closeup_night.png", "chicago", "97", "-26.1", "270", "0", "42", "1.8", "2461213.60"),
    "phase20/kerb_closeup.png": p20(
        "kerb_closeup.png", "chicago_res", "125.36", "114.42", "100", "-18", "40", "1.6", "2461213.333333"),
    "phase20/glass_sheen_closeup.png": p20(
        "glass_sheen_closeup.png", "chicago", "40", "-9", "145", "25", "40", "8.0", "2461213.333333"),
    "phase20/hero_tree_5m.png": cap(
        "tests/fixtures/phase20/hero_tree_5m.png", "2461213.25",
        P3_OSM + "SKY_CAPTURE_YAW=-140 SKY_CAPTURE_PITCH=10 SKY_CAPTURE_FOV=36 SKY_CAPTURE_EYE_Y=1.6 "),
    "phase20/hero_tree_10m.png": cap(
        "tests/fixtures/phase20/hero_tree_10m.png", "2461213.25",
        P3_OSM + "SKY_CAPTURE_YAW=-140 SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=62 SKY_CAPTURE_EYE_Y=1.6 "),
    # Contact sheets (PIL pairs, see phase20/NOTES.md §A2.4): no single capture
    # command — intentionally null.
    "phase20/sheets/probes_off_on_veg.png": None,
    "phase20/sheets/sheen_off_on_glass.png": None,
    "phase20/sheets/shadows_off_on_golden.png": None,
    "phase20/sheets/kit_off_on_street.png": None,
    "phase20/sheets/kerbs_before_after.png": None,
    "phase20/sheets/hero_v9_v10.png": None,
    "phase20/sheets/junction_before_after.png": None,
    # --- Wave 15 Phase A: renderer v2 foundation (phase21) ------------------
    "phase21/kerb_straight.png": p21(
        "kerb_straight.png", "chicago_res", "115.36", "113.02", "88", "-26", "45", "1.55", "2461213.333333"),
    "phase21/kerb_dropped.png": p21(
        "kerb_dropped.png", "chicago_res", "124.16", "112.22", "132", "-18", "50", "1.6", "2461213.333333"),
    "phase21/hero_tree_full_5m.png": cap(
        "tests/fixtures/phase21/hero_tree_full_5m.png", "2461213.25",
        P3_OSM + "SKY_CAPTURE_YAW=-140 SKY_CAPTURE_PITCH=16 SKY_CAPTURE_FOV=36 SKY_CAPTURE_EYE_Y=1.6 "),
    "phase21/hero_tree_full_10m.png": cap(
        "tests/fixtures/phase21/hero_tree_full_10m.png", "2461213.25",
        P3_OSM + "SKY_CAPTURE_YAW=-140 SKY_CAPTURE_PITCH=10 SKY_CAPTURE_FOV=62 SKY_CAPTURE_EYE_Y=1.6 "),
    "phase21/qa_content_day.png": qa(
        "tests/fixtures/phase21/qa_content_c.script",
        "SKY_QA_HUD=off SKY_OFFLINE=1 SKY_SITE=chicago_res SKY_LAYERS=osm SKY_STATUS=off "
        "SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=121.5 SKY_CAPTURE_VIEW_Z=112.5 "
        "SKY_QA_FOV=30 SKY_QA_EYE_Y=1.7 "),
    "phase21/qa_protocol_spill_off.png": qa(
        "tests/fixtures/phase21/qa_protocol_b.script",
        "SKY_QA_HUD=off SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm SKY_STATUS=off "
        "SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=45 SKY_CAPTURE_VIEW_Z=-6.5 "
        "SKY_QA_FOV=26 SKY_QA_EYE_Y=1.8 "),
    "phase21/qa_protocol_sign_on.png": qa(
        "tests/fixtures/phase21/qa_protocol_b.script",
        "SKY_QA_HUD=off SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm SKY_STATUS=off "
        "SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=45 SKY_CAPTURE_VIEW_Z=-6.5 "
        "SKY_QA_FOV=26 SKY_QA_EYE_Y=1.8 "),
    "phase21/qa_hero_lod.png": qa(
        "tests/fixtures/phase21/qa_hero_lod.script",
        "SKY_QA_HUD=off SKY_OFFLINE=1 SKY_DATA_FIXTURES=tests/fixtures/phase3 "
        "SKY_LAYERS=osm,horizon SKY_QA_FOV=36 SKY_QA_EYE_Y=1.6 "),
    # Contact sheets (PIL pairs; provenance in phase21/NOTES.md): no single
    # capture command — intentionally null.
    "phase21/sheets/doors_v09_v10.png": None,
    "phase21/sheets/kerb_v08_v09.png": None,
    "phase21/sheets/hero_v10_v11.png": None,
    "phase21/sheets/hero_light_full.png": None,
    "phase21/sheets/sign_day_v09_v10.png": None,
    "phase21/sheets/sign_night_v09_v10.png": None,
    "phase21/sheets/kit_sign_night_off_on.png": None,
    "phase21/sheets/bcn_on_off.png": None,
    "phase21/sheets/bcn_off_on_terrain.png": None,
    "phase21/sheets/tod_strip_before_after.png": None,
    "phase21/sheets/junction_apron_before_after.png": None,
    # Wave 16 Phase A (partial): phase22 QA captures.
    "phase22/qa_renderer_day.png": qa(
        "tests/fixtures/phase22/qa_renderer_c.script",
        "SKY_QA_HUD=off SKY_OFFLINE=1 SKY_SITE=chicago_res SKY_LAYERS=osm SKY_STATUS=off "
        "SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=121.5 SKY_CAPTURE_VIEW_Z=112.5 "
        "SKY_QA_FOV=30 SKY_QA_EYE_Y=1.7 "),
    "phase22/qa_aa_day.png": qa(
        "tests/fixtures/phase22/qa_aa_c.script",
        "SKY_AA=off SKY_QA_HUD=off SKY_OFFLINE=1 SKY_SITE=chicago_res SKY_LAYERS=osm SKY_STATUS=off "
        "SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=121.5 SKY_CAPTURE_VIEW_Z=112.5 "
        "SKY_QA_FOV=30 SKY_QA_EYE_Y=1.7 "),
    "phase22/qa_glass_day.png": qa(
        "tests/fixtures/phase22/qa_glass_c.script",
        "SKY_QA_HUD=off SKY_OFFLINE=1 SKY_SITE=chicago SKY_LAYERS=osm SKY_STATUS=off "
        "SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_VIEW_X=40 SKY_CAPTURE_VIEW_Z=-9 "
        "SKY_QA_FOV=40 SKY_QA_EYE_Y=8.0 "),
    # Wave 16 Phase A-IIc2: phase22 new rows (v2 global regen).
    "phase22/aa_edges_closeup.png": cap(
        "tests/fixtures/phase22/aa_edges_closeup.png", "2461213.333333",
        P3_OSM + "SKY_SITE=chicago_res SKY_CAPTURE_YAW=127.9 SKY_CAPTURE_PITCH=6 "
        "SKY_CAPTURE_FOV=62 SKY_CAPTURE_SIZE=1280x880 SKY_WIND_T=0 "),
    "phase22/aa_edges_closeup_2x.png": cap(
        "tests/fixtures/phase22/aa_edges_closeup_2x.png", "2461213.333333",
        P3_OSM + "SKY_SITE=chicago_res SKY_CAPTURE_YAW=127.9 SKY_CAPTURE_PITCH=6 "
        "SKY_CAPTURE_FOV=62 SKY_CAPTURE_SIZE=2560x1760 SKY_WIND_T=0 "),
    "phase22/glass_planar_closeup.png": p22(
        "glass_planar_closeup.png", "chicago", "40", "-9", "145", "25", "40", "8.0", "2461213.333333"),
    "phase22/glass_tint_day.png": p22(
        "glass_tint_day.png", "chicago", "40", "-9", "160", "18", "52", "8.0", "2461213.333333"),
    "phase22/glass_tint_dusk.png": p22(
        "glass_tint_dusk.png", "chicago", "40", "-9", "302", "32", "60", "1.7", "2461213.576388889"),
    "phase22/glass_tint_night.png": p22(
        "glass_tint_night.png", "chicago", "40", "-9", "302", "32", "60", "1.7", "2461216.667"),
    "phase22/loop_glazing_day.png": p22(
        "loop_glazing_day.png", "chicago", "40", "-9", "155", "20", "55", "8.0", "2461213.333333"),
    "phase22/loop_tower_street.png": p22(
        "loop_tower_street.png", "chicago", "40", "-9", "302", "32", "60", "1.7", "2461213.333333"),
    "phase22/loop_parts_day.png": p22(
        "loop_parts_day.png", "chicago", "40", "-9", "118", "12", "70", "8.0", "2461213.333333"),
    "phase22/kit_sign_closeup_day.png": p22(
        "kit_sign_closeup_day.png", "chicago", "136.1", "-51.7", "270", "0", "42", "1.8", "2461213.333333"),
    "phase22/kit_sign_closeup_night.png": p22(
        "kit_sign_closeup_night.png", "chicago", "136.1", "-51.7", "270", "0", "42", "1.8", "2461213.60"),
    "phase22/sheets/aa_off_taa_ssaa.png": None,
    "phase22/sheets/glass_planar_rt_4way.png": None,
    "phase22/sheets/glass_tint_vs_head.png": None,
    "phase22/sheets/loop_glazing_vs_head.png": None,
    "phase22/sheets/ao_gb_vs_ssao.png": None,
    "phase22/sheets/kerb_v091_vs_v090.png": None,
    "phase22/sheets/sign_words_v11.png": None,
    "phase22/sheets/overture_parts_vs_head.png": None,
    "phase22/sheets/osm_tags_vs_head.png": None,
    "phase22/sheets/bcn_on_off.png": None,
    "phase22/sheets/env_face_kept.png": None,
    # phase 23 — Wave 17 P1 city tiles (OpenFreeMap z14 vector tiles)
    "phase23/tiles_chicago_day.png": (
        "SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_CITY_TILES=on SKY_TILE_AT=41.877292,-87.624198 "
        "SKY_LAYERS=osm SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_YAW=3 "
        "SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=65 SKY_CAPTURE_EYE_Y=6.0 SKY_CAPTURE_JD=2461213.333333 "
        "SKY_CAPTURE_PNG=tests/fixtures/phase23/tiles_chicago_day.png $APP"),
    "phase23/tiles_chicago_dusk.png": (
        "SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_CITY_TILES=on SKY_TILE_AT=41.877292,-87.624198 "
        "SKY_LAYERS=osm SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_YAW=3 "
        "SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=65 SKY_CAPTURE_EYE_Y=6.0 SKY_CAPTURE_JD=2461213.576388889 "
        "SKY_CAPTURE_PNG=tests/fixtures/phase23/tiles_chicago_dusk.png $APP"),
    "phase23/tiles_chicago_night.png": (
        "SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_CITY_TILES=on SKY_TILE_AT=41.877292,-87.624198 "
        "SKY_LAYERS=osm SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 SKY_CAPTURE_YAW=3 "
        "SKY_CAPTURE_PITCH=6 SKY_CAPTURE_FOV=65 SKY_CAPTURE_EYE_Y=6.0 SKY_CAPTURE_JD=2461216.667 "
        "SKY_CAPTURE_PNG=tests/fixtures/phase23/tiles_chicago_night.png $APP"),
    "phase23/tiles_barcelona_day.png": (
        "SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=barcelona SKY_CITY_TILES=on "
        "SKY_TILE_AT=41.387461,2.168724 SKY_LAYERS=osm SKY_STATUS=off SKY_LOD_NEAR=130 SKY_LOD_MID=400 "
        "SKY_CAPTURE_YAW=243 SKY_CAPTURE_PITCH=5 SKY_CAPTURE_FOV=65 SKY_CAPTURE_EYE_Y=6.0 "
        "SKY_CAPTURE_JD=2461213.041667 SKY_CAPTURE_PNG=tests/fixtures/phase23/tiles_barcelona_day.png $APP"),
    "phase23/qa_city_tiles.png": qa(
        "tests/fixtures/phase23/qa_city_tiles.script",
        "SKY_OFFLINE=1 SKY_CITY_TILES=on SKY_TILE_AT=41.877292,-87.624198 SKY_LAYERS=osm SKY_QA_HUD=off "),
    # phase 24 — Wave 17 P3 T3.8 lakefront water (chicago_lake, SKY_WATER gate)
    "phase24/lake_day.png": p24("lake_day.png", "2461213.333333"),
    "phase24/lake_dusk.png": p24("lake_dusk.png", "2461213.576388889"),
    "phase24/lake_night.png": p24("lake_night.png", "2461216.667"),
    "phase24/lake_day_wateroff.png": p24("lake_day_wateroff.png", "2461213.333333", "SKY_WATER=off "),
    # Wave 17 P4 T4.6: hero city (chicago, SKY_HEROES default ON) — day, night
    # and the SKY_HEROES=off A/B of the same LaSalle canyon framing.
    "phase25/heroes_day.png": p25("heroes_day.png", "2461213.333333"),
    "phase25/heroes_night.png": p25("heroes_night.png", "2461216.667"),
    "phase25/heroes_off.png": p25("heroes_off.png", "2461213.333333", "SKY_HEROES=off "),
    # phase 26 — Wave 17 P5 T5.6 live traffic, boats and snow (SKY_CARS /
    # SKY_BOATS / SKY_SNOW gates, all off by default)
    "phase26/traffic_day.png": p26t("traffic_day.png", "2461213.333333",
                                    "SKY_CARS=on SKY_CARS_N=120 "),
    "phase26/traffic_night.png": p26t("traffic_night.png", "2461216.667",
                                      "SKY_CARS=on SKY_CARS_N=120 "),
    "phase26/boats_lake_day.png": p26b("boats_lake_day.png", "2461213.333333"),
    # The snow row uses the phase25 LaSalle canyon framing (street level, eye
    # 2.0 m): the only framing where the `.Snow` overcast sky and the flakes read.
    "phase26/snow_chicago_day.png": p26s("snow_chicago_day.png", "2461213.333333",
                                         "SKY_SNOW=on SKY_SNOW_N=4000 "
                                         "SKY_WEATHER=fixture:snow_kord_271351Z "),
    # Wave 17 P7 sky-object labels: HUD on (panels at their default open state,
    # the same frames `phase4/hud_night.png` uses), nothing else overridden.
    "phase27/planet_labels_night.png": cap(
        "tests/fixtures/phase27/planet_labels_night.png", "2461395.75",
        "SKY_HUD=1 SKY_CAPTURE_YAW=102.3 SKY_CAPTURE_PITCH=33.1 "),
    "phase27/planet_labels_horizon.png": cap(
        "tests/fixtures/phase27/planet_labels_horizon.png", "2461395.75",
        "SKY_HUD=1 SKY_CAPTURE_YAW=0 SKY_CAPTURE_PITCH=10 "),
}

# Matrix baselines are produced by the golden matrix run (all six at once).
for _m in ["day_1280x880", "day_1024x768", "dusk_1280x880", "dusk_1024x768",
           "night_1280x880", "night_1024x768"]:
    COMMANDS["phase4/matrix/%s.png" % _m] = "SKY_STORE_DIR=$(mktemp -d) SKY_QA_MATRIX=1 $APP"

# --- Wave 17 P4 T4.6: `landmarks` tag by rendered site ----------------------
# The hero registry is per site (`data/landmarks/<site>/heroes.json`) and the
# `SKY_HEROES` gate is ON by default since T4.6, so every capture whose
# documented command loads a site that HAS heroes moves whenever the landmark
# set does: `chicago` (33 heroes, 10 buildings masked), `chicago_lake` (6),
# `golden` (3). `chicago_res` / `chicago_ind` have empty registries, the
# `synthetic`/fixture and tile-city rows never load a registry — those keep
# their byte-identical guard. Derived from COMMANDS (not hand-listed) so a new
# hero-site capture is tagged the moment its command names the site.
HERO_SITES = ("chicago", "chicago_lake", "golden")


def _cmd_sites(cmd):
    if not cmd:
        return []
    return [tok.split("=", 1)[1] for tok in cmd.split() if tok.startswith("SKY_SITE=")]


for _p in list(TAGS.keys()):
    _sites = _cmd_sites(COMMANDS.get(_p))
    if any(_s in HERO_SITES for _s in _sites):
        if "landmarks" not in TAGS[_p]:
            TAGS[_p].append("landmarks")


def is_data_png(rel):
    return any(rel.startswith(p) for p in DATA_PNG_PREFIXES)


def walk_pngs():
    """Yield repo-relative paths ('tests/fixtures/...') of capture PNGs sorted."""
    out = []
    for root, dirs, files in os.walk(FIXTURES):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in files:
            if not name.lower().endswith(".png"):
                continue
            rel = os.path.relpath(os.path.join(root, name), FIXTURES).replace(os.sep, "/")
            if is_data_png(rel):
                continue
            out.append("tests/fixtures/" + rel)
    return sorted(out)


def notes_for(path):
    d = os.path.dirname(os.path.join(REPO, path))
    while True:
        cand = os.path.join(d, "NOTES.md")
        if os.path.isfile(cand):
            return os.path.relpath(cand, REPO).replace(os.sep, "/")
        parent = os.path.dirname(d)
        if parent == d or not d.startswith(FIXTURES):
            raise SystemExit("no NOTES.md ancestor for %s" % path)
        d = parent


def phase_of(path):
    # tests/fixtures/phase18/loop_day.png -> phase18
    parts = path.split("/")
    return parts[2]


def sort_tags(tags):
    bad = [t for t in tags if t not in VOCAB]
    if bad:
        raise SystemExit("unknown tags %r" % bad)
    # de-duplicate, emit in vocabulary order
    present = set(tags)
    return [t for t in VOCAB if t in present]


def build_rows():
    paths = walk_pngs()
    rel_paths = [p[len("tests/fixtures/"):] for p in paths]
    missing = [p for p in rel_paths if p not in TAGS]
    if missing:
        raise SystemExit("unclassified capture PNGs (add tags in TAGS table):\n  "
                         + "\n  ".join(missing))
    extra = [p for p in TAGS if p not in set(rel_paths)]
    if extra:
        raise SystemExit("TAGS entries for files that do not exist:\n  " + "\n  ".join(sorted(extra)))
    cmd_missing = [p for p in rel_paths if p not in COMMANDS]
    if cmd_missing:
        raise SystemExit("no COMMANDS entry (use None explicitly):\n  " + "\n  ".join(cmd_missing))
    rows = []
    for p in paths:
        full = os.path.join(REPO, p)
        rel = p[len("tests/fixtures/"):]
        with open(full, "rb") as f:
            data = f.read()
        rows.append({
            "path": p,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "phase": phase_of(p),
            "tags": sort_tags(TAGS[rel]),
            "command": COMMANDS[rel],
            "notes": notes_for(p),
        })
    return rows


def build_manifest():
    rows = build_rows()
    return {
        "schema": SCHEMA,
        "generated_by": "scripts/gen_captures_manifest.py",
        "vocabulary": VOCAB,
        "rows": rows,
    }


def serialize(manifest):
    return json.dumps(manifest, indent=2, sort_keys=False, ensure_ascii=True) + "\n"


def main(argv):
    manifest = build_manifest()
    text = serialize(manifest)
    if "--check" in argv:
        old = None
        if os.path.isfile(OUT):
            with open(OUT, "r", encoding="utf-8") as f:
                old = f.read()
        if old != text:
            sys.stderr.write("captures.json is stale — run scripts/gen_captures_manifest.py\n")
            return 1
        print("captures.json up to date (%d rows)" % len(manifest["rows"]))
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote %s (%d rows)" % (os.path.relpath(OUT, REPO), len(manifest["rows"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
