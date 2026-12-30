#!/usr/bin/env python3
"""Wave 15 Phase A.6: rebuild tests/fixtures/phase18/tod_strip.png.

Six chicago_res frames at 320x880 (the res_day camera) at the district
time-of-day hours 06:30 / 09:00 / 12:00 / 15:00 / 18:30 / 20:15 CDT
(2026-06-21), concatenated left-to-right into a 1920x880 strip.

Usage (from the repo root):
    SKY_OFFLINE=1 python3 scripts/make_tod_strip.py <out.png> <app-binary>

Each frame is a normal headless capture (`SKY_CAPTURE_*` env): the 20:15 CDT
panel (JD 2461213.552083, Sun +1.4 deg) is the day-phase boundary probe
(`day_phase_weight` ~0.74 at Sun +1.4 deg, no longer the HEAD hard switch).
"""
import os
import subprocess
import sys
import tempfile
from PIL import Image

HOURS = [  # (label CDT, JD)
    ("06:30", "2461212.979167"),
    ("09:00", "2461213.083333"),
    ("12:00", "2461213.208333"),
    ("15:00", "2461213.333333"),
    ("18:30", "2461213.479167"),
    ("20:15", "2461213.552083"),
]

BASE_ENV = {
    "SKY_OFFLINE": "1",
    "SKY_SITE": "chicago_res",
    "SKY_LAYERS": "osm",
    "SKY_STATUS": "off",
    "SKY_LOD_NEAR": "130",
    "SKY_LOD_MID": "400",
    "SKY_CAPTURE_VIEW_X": "127.9",
    "SKY_CAPTURE_VIEW_Z": "111.0",
    "SKY_CAPTURE_YAW": "80",
    "SKY_CAPTURE_PITCH": "6",
    "SKY_CAPTURE_FOV": "62",
    "SKY_CAPTURE_EYE_Y": "2.4",
    "SKY_CAPTURE_SIZE": "320x880",
}


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: make_tod_strip.py <out.png> <app-binary>", file=sys.stderr)
        return 2
    out, app = sys.argv[1], sys.argv[2]
    panels = []
    with tempfile.TemporaryDirectory() as td:
        for _label, jd in HOURS:
            png = os.path.join(td, "p_%s.png" % jd)
            env = dict(os.environ)
            env.update(BASE_ENV)
            env["SKY_CAPTURE_JD"] = jd
            env["SKY_CAPTURE_PNG"] = png
            env["SKY_STORE_DIR"] = tempfile.mkdtemp(dir=td)
            subprocess.run([app], env=env, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            panels.append(Image.open(png).convert("RGB"))
    w = sum(p.size[0] for p in panels)
    h = max(p.size[1] for p in panels)
    strip = Image.new("RGB", (w, h), (0, 0, 0))
    x = 0
    for p in panels:
        strip.paste(p, (x, 0))
        x += p.size[0]
    strip.save(out)
    print("wrote %s (%dx%d)" % (out, w, h))
    return 0


if __name__ == "__main__":
    sys.exit(main())
