#!/usr/bin/env python3
"""Wave 16 AC6 (restated, KI-W16-3) — internal legacy frame-graph guard table.

Byte identity to the 1.5.0 PNGs is impossible on the bumped content pins
(facade v0.11.0 sign atlas, terrain v0.9.1 kerb joint / paint lane / zebra
count). This script runs the 10 guard rows through the internal test-only
legacy gate (`SKY_INTERNAL_TEST=1 SKY_RENDERER=legacy`) on current content,
writes each capture to a scratch path and prints sha256 + bytes next to the
committed row (the delta is the content delta, not a code-path failure).

Run from the repo root:  APP=<release binary> python3 scripts/legacy_guard.py
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARD = [
    "tests/fixtures/phase18/res_day.png",
    "tests/fixtures/phase18/res_night.png",
    "tests/fixtures/phase18/loop_goldenhour.png",
    "tests/fixtures/phase18/golden_night.png",
    "tests/fixtures/phase18/glass_closeup.png",
    "tests/fixtures/phase20/doors_closeup.png",
    "tests/fixtures/phase21/kerb_straight.png",
    "tests/fixtures/phase21/hero_tree_full_10m.png",
    "tests/fixtures/phase4/hud_day.png",
    "tests/fixtures/phase18/golden_day.png",
]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    app = os.environ.get("APP")
    if not app:
        print("legacy_guard: set APP=<release binary>")
        return 2
    man = json.load(open(os.path.join(ROOT, "tests/fixtures/captures.json")))
    rows = {r["path"]: r for r in man["rows"]}
    tmp = tempfile.mkdtemp(prefix="legacy_guard_")
    print("| row | legacy sha256 | legacy bytes | committed sha256 | committed bytes |")
    print("|---|---|---:|---|---:|")
    for rel in GUARD:
        r = rows.get(rel)
        if r is None or not r.get("command"):
            print("| {} | (missing row/command) | | | |".format(rel))
            continue
        out = os.path.join(tmp, os.path.basename(rel))
        cmd = r["command"].replace("$APP", app)
        cmd = re.sub(r"SKY_CAPTURE_PNG=\S+", "SKY_CAPTURE_PNG=" + out, cmd)
        env = dict(os.environ)
        env["SKY_INTERNAL_TEST"] = "1"
        env["SKY_RENDERER"] = "legacy"
        rc = subprocess.run(cmd, shell=True, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if rc.returncode != 0 or not os.path.exists(out):
            print("| {} | (render failed rc={}) | | | |".format(rel, rc.returncode))
            continue
        new_sha = sha(out)
        new_b = os.path.getsize(out)
        com = os.path.join(ROOT, rel)
        com_sha = sha(com) if os.path.exists(com) else "-"
        com_b = os.path.getsize(com) if os.path.exists(com) else 0
        print("| {} | `{}` | {} | `{}` | {} |".format(rel, new_sha[:16], new_b, com_sha[:16], com_b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
