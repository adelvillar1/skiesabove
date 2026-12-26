#!/usr/bin/env python3
"""Generate Wave 5 GPU data assets for Skies Above Blood from the reference app.

Reads the read-only reference app (``~/Projects/skiesabove``) at its recorded
git commit and emits deterministic, offline, provenance-tracked files under
``data/gpu/``:

  data/gpu/textures/*            17 Solar System Scope maps + manifest.json,
                                 copied byte-for-byte from public/lib/textures
  data/gpu/galaxies.json         10 Galaxy Atlas records from
                                 public/views/galaxies-data.js (all fields,
                                 measured/adopted rows, sources, notes, models)
  data/gpu/milkyway_model.json   Milky Way structure model from
                                 public/views/milky-way.html (COUNTS, P/ARMS,
                                 rotation curve, LOOK, VIEWS, labels, HUD
                                 measured/adopted rows and sources)
  data/gpu/solar_system_model.json  Solar System model from
                                 public/views/solar-system.html (planets, Pluto,
                                 moons, Sun, belts, constants, prebake inventory)
  data/gpu/NOTES.md              provenance, sha256 tables, source line ranges,
                                 sampling/bake inventories and Wave 5 port notes

Python 3 standard library only; no network access; deterministic output.
Run from the repo root: ``python3 scripts/gen_gpu_assets.py``.
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_assets import (  # noqa: E402  (reuse the safe literal parser + helpers)
    GenError,
    LiteralParser,
    check_json_types,
    json_identical,
    read_git_commit,
    require,
    sha256_hex,
    strip_js_comments,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = Path("/Users/alejandrodelvillar/Projects/skiesabove")
DEFAULT_OUT = REPO_ROOT / "data" / "gpu"

EXPECTED_TEXTURE_IMAGES = [
    "earth.jpg",
    "earth_clouds.png",
    "earth_clouds_bump.jpg",
    "earth_night.jpg",
    "earth_normal.jpg",
    "earth_rough.jpg",
    "jupiter.jpg",
    "mars.jpg",
    "mercury.jpg",
    "moon.jpg",
    "neptune.jpg",
    "saturn.jpg",
    "saturn_ring.png",
    "stars_milky_way.jpg",
    "sun.jpg",
    "uranus.jpg",
    "venus.jpg",
]
EXPECTED_TEXTURE_MANIFEST = "manifest.json"
EXPECTED_TEXTURES = 17

EXPECTED_GALAXIES = 10
GALAXY_REQUIRED = (
    "id",
    "name",
    "designation",
    "constellation",
    "eyebrow",
    "title",
    "measured",
    "sources",
    "adopted",
    "note",
    "model",
)

EXPECTED_MILKY_COUNTS = {
    "bulge": 34000,
    "bar": 26000,
    "thin": 145000,
    "thick": 26000,
    "halo": 11000,
    "young": 34000,
    "open": 9800,
    "glob": 9600,
    "hii": 1500,
    "dust": 24000,
}
EXPECTED_MILKY_TOTAL = 320900

EXPECTED_PLANETS = [
    "Mercury",
    "Venus",
    "Earth",
    "Mars",
    "Jupiter",
    "Saturn",
    "Uranus",
    "Neptune",
]
EXPECTED_MOONS = ["Luna", "Io", "Europa", "Ganymede", "Callisto", "Titan"]

NOTICE_REQUIRED = [
    "## Solar System Model — KyleGough",
    "PolyForm Noncommercial License 1.0.0",
    "## Planet and night maps",
    "Solar System Scope",
    "CC BY 4.0",
    "## Constellation illustrations (AI-generated, original work)",
    "sky.webp",
    "## Comet orbital elements",
    "JPL Small-Body Database",
]


# ---------------------------------------------------------------------------
# Safe JS expression evaluation (arithmetic only; no eval/exec)
# ---------------------------------------------------------------------------

_MATH_CONSTS = {"PI": math.pi, "E": math.e, "SQRT2": math.sqrt(2.0), "LN10": math.log(10.0)}
_MATH_FUNCS = {
    "log": math.log,
    "log10": math.log10,
    "tan": math.tan,
    "sin": math.sin,
    "cos": math.cos,
    "sqrt": math.sqrt,
    "pow": math.pow,
    "abs": abs,
    "max": max,
    "min": min,
}


def eval_numeric_expr(expr: str, env: dict, funcs: dict | None = None):
    """Evaluate a small arithmetic JS expression from the source (safe AST walk)."""
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError as exc:
        raise GenError(f"cannot parse JS expression {expr!r}: {exc}") from exc

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise GenError(f"unsupported literal in expression {expr!r}")
            return node.value
        if isinstance(node, ast.Name):
            if node.id == "DEG":
                return math.pi / 180.0
            if node.id == "TAU":
                return math.pi * 2.0
            require(node.id in env, f"unknown identifier {node.id!r} in expression {expr!r}")
            return env[node.id]
        if isinstance(node, ast.Attribute):
            chain = []
            cur = node
            while isinstance(cur, ast.Attribute):
                chain.append(cur.attr)
                cur = cur.value
            if isinstance(cur, ast.Name) and len(chain) == 1:
                if cur.id == "Math":
                    require(chain[0] in _MATH_CONSTS, f"unsupported Math.{chain[0]} in expression {expr!r}")
                    return _MATH_CONSTS[chain[0]]
                obj = env.get(cur.id)
                if isinstance(obj, dict) and chain[0] in obj:
                    return obj[chain[0]]
            raise GenError(f"unsupported attribute access in expression {expr!r}")
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            val = ev(node.operand)
            return -val if isinstance(node.op, ast.USub) else val
        if isinstance(node, ast.BinOp):
            left = ev(node.left)
            right = ev(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.Pow):
                return left**right
            if isinstance(node.op, ast.Mod):
                return left % right
            raise GenError(f"unsupported operator in expression {expr!r}")
        if isinstance(node, ast.List):
            return [ev(item) for item in node.elts]
        if isinstance(node, ast.Call):
            args = [ev(arg) for arg in node.args]
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == "Math":
                fn = _MATH_FUNCS.get(node.func.attr)
                require(fn is not None, f"unsupported Math call in expression {expr!r}")
                return fn(*args)
            if isinstance(node.func, ast.Name) and funcs and node.func.id in funcs:
                return funcs[node.func.id](*args)
            raise GenError(f"unsupported call in expression {expr!r}")
        raise GenError(f"unsupported syntax in expression {expr!r}")

    value = ev(tree)
    if isinstance(value, float):
        require(math.isfinite(value), f"non-finite expression result in {expr!r}")
    return value


# ---------------------------------------------------------------------------
# Safe JS literal extraction (comments stripped, then literal parsed)
# ---------------------------------------------------------------------------


def strip_module_script(html: str) -> str:
    """Comment-strip the inline ``<script type="module">`` block of an HTML page.

    The stripped script is padded with leading newlines so offsets/line numbers
    stay aligned with the original HTML file. (Stripping comments on the whole
    HTML would mis-track quotes inside prose apostrophes.)
    """
    open_tag = '<script type="module">'
    idx = html.find(open_tag)
    require(idx != -1, "inline <script type=\"module\"> block not found")
    start = idx + len(open_tag)
    end = html.find("</script>", start)
    require(end != -1, "inline module script closing tag not found")
    prefix = "\n" * html[:start].count("\n")
    return prefix + strip_js_comments(html[start:end])


def extract_js_const(stripped: str, name: str):
    """Parse ``[export] const NAME [: Type] = <literal>;`` from stripped JS."""
    pattern = re.compile(
        r"(?<![A-Za-z0-9_$])(?:export\s+)?const\s+" + re.escape(name) + r"(?![A-Za-z0-9_$])\s*(?::[^=;]+)?="
    )
    match = pattern.search(stripped)
    require(match is not None, f"declaration 'const {name}' not found")
    parser = LiteralParser(stripped, match.end())
    value = parser.parse_value()
    parser.skip_ws()
    if stripped[parser.i : parser.i + 8] == "as const":
        parser.i += 8
        parser.skip_ws()
    require(
        parser.i < parser.n and stripped[parser.i] == ";",
        f"expected ';' after the initializer of {name}",
    )
    return value


def find_block_braces(text: str, start: int) -> tuple[int, int]:
    """Given the index of '{' or '[', return (index_after_open, index_of_close)."""
    open_ch = text[start]
    close_ch = "}" if open_ch == "{" else "]"
    depth = 0
    quote = None
    i = start
    n = len(text)
    while i < n:
        c = text[i]
        if quote is not None:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in ('"', "'", "`"):
            quote = c
            i += 1
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return start + 1, i
        i += 1
    raise GenError(f"unbalanced {open_ch}{close_ch} block in JS source")


def find_decl_block(stripped: str, name: str) -> tuple[str, int]:
    """Return (block_text_inside_braces_or_brackets, start_offset) for `const name = ...`."""
    pattern = re.compile(
        r"(?<![A-Za-z0-9_$])(?:export\s+)?const\s+" + re.escape(name) + r"(?![A-Za-z0-9_$])\s*(?::[^=;]+)?=\s*"
    )
    match = pattern.search(stripped)
    require(match is not None, f"declaration 'const {name}' not found")
    pos = match.end()
    require(pos < len(stripped) and stripped[pos] in "{([", f"{name}: initializer is not an object/array literal")
    inner_start, close_at = find_block_braces(stripped, pos)
    return stripped[inner_start:close_at], pos


def split_top_level(text: str, sep: str = ",") -> list[str]:
    """Split on a separator at bracket depth 0, respecting quoted strings."""
    parts: list[str] = []
    depth = 0
    quote = None
    buf: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if quote is not None:
            buf.append(c)
            if c == "\\" and i + 1 < n:
                buf.append(text[i + 1])
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in ('"', "'", "`"):
            quote = c
            buf.append(c)
        elif c in "([{":
            depth += 1
            buf.append(c)
        elif c in ")]}":
            depth -= 1
            buf.append(c)
        elif c == sep and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(c)
        i += 1
    parts.append("".join(buf))
    return parts


def split_key_value(entry: str) -> tuple[str, str]:
    """Split an object entry ``key: value`` at the top-level colon."""
    depth = 0
    quote = None
    i = 0
    n = len(entry)
    while i < n:
        c = entry[i]
        if quote is not None:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in ('"', "'", "`"):
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ":" and depth == 0:
            key = entry[:i].strip()
            if len(key) >= 2 and key[0] == key[-1] and key[0] in ('"', "'"):
                key = parse_js_string(key)
            return key, entry[i + 1 :].strip()
        i += 1
    raise GenError(f"object entry lacks a top-level colon: {entry.strip()[:60]!r}")


def parse_js_string(token: str) -> str:
    parser = LiteralParser(token, 0)
    value = parser.parse_value()
    parser.skip_ws()
    require(isinstance(value, str) and parser.i == len(token), f"bad string literal {token!r}")
    return value


def parse_expr_object(block: str, env: dict, funcs: dict | None = None) -> tuple[dict, dict]:
    """Parse ``key: expr, ...`` entries; return (values, raw_expressions)."""
    values: dict = {}
    exprs: dict = {}
    for entry in split_top_level(block):
        raw = entry.strip()
        if not raw:
            continue
        key, expr = split_key_value(raw)
        require(key not in values, f"duplicate key {key!r} in expression object")
        exprs[key] = expr
        if expr and expr[0] in ('"', "'"):
            values[key] = parse_js_string(expr)
        else:
            values[key] = eval_numeric_expr(expr, env, funcs)
    return values, exprs


def parse_expr_array_of_objects(block: str, env: dict, funcs: dict | None = None) -> list[dict]:
    """Parse ``{ key: expr, ... }, ...`` entries inside an array literal."""
    items: list[dict] = []
    for raw in split_top_level(block):
        raw = raw.strip()
        if not raw:
            continue
        require(raw.startswith("{") and raw.endswith("}"), f"expected object entry, found {raw[:40]!r}")
        vals, _ = parse_expr_object(raw[1:-1], env, funcs)
        items.append(vals)
    return items


# ---------------------------------------------------------------------------
# SHA / file helpers
# ---------------------------------------------------------------------------


def source_meta(source_dir: Path, commit: str, files: dict[str, str]) -> dict:
    return {
        "repository": str(source_dir),
        "commit": commit,
        "files": files,
    }


def block_range(lines: list[str], start_contains: str, end_contains: str | None = None) -> list[int]:
    start = None
    for idx, line in enumerate(lines, 1):
        if start_contains in line:
            start = idx
            break
    require(start is not None, f"line marker not found: {start_contains!r}")
    if end_contains is None:
        return [start, start]
    for idx in range(start, len(lines) + 1):
        if end_contains in lines[idx - 1]:
            return [start, idx]
    raise GenError(f"end marker {end_contains!r} not found after line {start}")


def brace_block_range(lines: list[str], start_contains: str) -> list[int]:
    """Line range of a top-level declaration starting with ``{`` or ``[``."""
    start = None
    for idx, line in enumerate(lines, 1):
        if start_contains in line:
            start = idx
            break
    require(start is not None, f"line marker not found: {start_contains!r}")
    depth = 0
    opened = False
    for idx in range(start, len(lines) + 1):
        for ch in lines[idx - 1]:
            if ch in "{[(":
                depth += 1
                opened = True
            elif ch in "}])":
                depth -= 1
        if opened and depth == 0:
            return [start, idx]
    raise GenError(f"unterminated block after line {start} ({start_contains!r})")


def top_level_inventory(lines: list[str], roles: dict[str, str], default_role: str = "support") -> list[dict]:
    """Inventory top-level function/const/let declarations with line spans.

    Each span runs from the declaration line to the line before the next
    top-level declaration (so it includes the body and any trailing blanks).
    """
    decls: list[tuple[int, str, str]] = []
    in_template = False
    for idx, line in enumerate(lines, 1):
        if not in_template:
            m = re.match(r"^(?:async\s+)?function\s+([A-Za-z0-9_$]+)\s*\(", line)
            if m:
                decls.append((idx, m.group(1), "function"))
            else:
                m = re.match(r"^const\s+([A-Za-z0-9_$]+)\s*=", line)
                if m:
                    decls.append((idx, m.group(1), "const"))
                else:
                    m = re.match(r"^let\s+([A-Za-z0-9_$]+)\s*=", line)
                    if m:
                        decls.append((idx, m.group(1), "let"))
        # Track template literals opened/closed at top level (rough parity count).
        backticks = 0
        i = 0
        while i < len(line):
            if line[i] == "\\":
                i += 2
                continue
            if line[i] == "`":
                backticks += 1
            i += 1
        if backticks % 2 == 1:
            in_template = not in_template
    inventory: list[dict] = []
    for pos, (line_no, name, kind) in enumerate(decls):
        end = decls[pos + 1][0] - 1 if pos + 1 < len(decls) else len(lines)
        inventory.append(
            {
                "name": name,
                "kind": kind,
                "role": roles.get(name, default_role),
                "lines": [line_no, max(end, line_no)],
            }
        )
    return inventory


# ---------------------------------------------------------------------------
# Textures
# ---------------------------------------------------------------------------


def build_textures(source_dir: Path, out_dir: Path) -> dict:
    src_tex = source_dir / "public" / "lib" / "textures"
    require(src_tex.is_dir(), f"texture source directory not found: {src_tex}")
    expected = set(EXPECTED_TEXTURE_IMAGES) | {EXPECTED_TEXTURE_MANIFEST}
    present = {p.name for p in src_tex.iterdir() if p.is_file()}
    missing = sorted(expected - present)
    extra = sorted(present - expected)
    require(not missing, f"missing source texture files: {missing}")
    require(not extra, f"unexpected source texture files: {extra}")

    files: dict[str, bytes] = {}
    table: list[dict] = []
    for name in sorted(expected):
        data = (src_tex / name).read_bytes()
        files[name] = data
        table.append({"file": name, "bytes": len(data), "sha256": sha256_hex(data)})
    images = [row for row in table if row["file"] != EXPECTED_TEXTURE_MANIFEST]
    require(len(images) == EXPECTED_TEXTURES, f"expected {EXPECTED_TEXTURES} texture images, found {len(images)}")

    manifest_raw = files[EXPECTED_TEXTURE_MANIFEST].decode("utf-8")
    manifest = json.loads(manifest_raw)
    require(isinstance(manifest, dict), "textures manifest.json is not an object")
    require(
        manifest.get("license", "").startswith("CC BY 4.0"),
        f"unexpected manifest license: {manifest.get('license')!r}",
    )
    manifest_files = manifest.get("files")
    require(isinstance(manifest_files, list), "manifest.json has no files array")
    require(
        len(manifest_files) == EXPECTED_TEXTURES,
        f"manifest.json lists {len(manifest_files)} files; expected {EXPECTED_TEXTURES}",
    )
    by_name = {row["file"]: row for row in images}
    for entry in manifest_files:
        require(isinstance(entry, dict), "manifest files entry is not an object")
        fname = entry.get("file")
        require(isinstance(fname, str) and fname in by_name, f"manifest references unknown file {fname!r}")
        require(entry.get("sha256") == by_name[fname]["sha256"], f"manifest sha256 mismatch for {fname}")
        require(entry.get("bytes") == by_name[fname]["bytes"], f"manifest byte size mismatch for {fname}")

    image_bytes = sum(row["bytes"] for row in images)
    manifest_bytes = len(files[EXPECTED_TEXTURE_MANIFEST])
    return {
        "files": files,
        "table": table,
        "manifest": manifest,
        "image_bytes": image_bytes,
        "manifest_bytes": manifest_bytes,
        "total_bytes": image_bytes + manifest_bytes,
    }


# ---------------------------------------------------------------------------
# Galaxies (public/views/galaxies-data.js + engine inventory)
# ---------------------------------------------------------------------------


def build_galaxies(source_dir: Path, commit: str) -> dict:
    data_path = source_dir / "public" / "views" / "galaxies-data.js"
    engine_path = source_dir / "public" / "views" / "galaxies-engine.js"
    require(data_path.is_file(), f"galaxies-data.js not found: {data_path}")
    require(engine_path.is_file(), f"galaxies-engine.js not found: {engine_path}")

    text = data_path.read_text(encoding="utf-8")
    stripped = strip_js_comments(text)
    order = extract_js_const(stripped, "GALAXY_ORDER")
    require(
        isinstance(order, list) and len(order) == EXPECTED_GALAXIES and all(isinstance(x, str) for x in order),
        f"GALAXY_ORDER must list {EXPECTED_GALAXIES} ids",
    )
    require(len(set(order)) == len(order), "GALAXY_ORDER has duplicate ids")

    # GALAXIES export is object shorthand `{ m31, m33, ... }` — verify its key list.
    m = re.search(r"export\s+const\s+GALAXIES\s*=\s*\{([^}]*)\}", stripped)
    require(m is not None, "export const GALAXIES declaration not found")
    exported = [tok.strip() for tok in m.group(1).split(",") if tok.strip()]
    require(exported == order, f"GALAXIES shorthand {exported} differs from GALAXY_ORDER {order}")

    galaxies: list[dict] = []
    sampled: dict[str, int] = {}
    for gid in order:
        decl = re.search(r"(?<![A-Za-z0-9_$])const\s+" + re.escape(gid) + r"\s*=\s*", stripped)
        require(decl is not None, f"const {gid} declaration not found")
        parser = LiteralParser(stripped, decl.end())
        record = parser.parse_value()
        parser.skip_ws()
        require(stripped[parser.i : parser.i + 1] == ";", f"expected ';' after const {gid}")
        require(isinstance(record, dict), f"{gid}: record is not an object")
        for field in GALAXY_REQUIRED:
            require(field in record, f"{gid}: missing required field {field!r}")
        require(record["id"] == gid, f"{gid}: record id is {record['id']!r}")
        require(isinstance(record["name"], str) and record["name"], f"{gid}: empty name")
        require(isinstance(record["measured"], list) and record["measured"], f"{gid}: empty measured rows")
        require(isinstance(record["adopted"], list) and record["adopted"], f"{gid}: empty adopted rows")
        require(isinstance(record["sources"], list) and record["sources"], f"{gid}: empty sources")
        require(isinstance(record["note"], str) and record["note"], f"{gid}: empty note")
        for row in record["measured"]:
            require(
                isinstance(row, dict)
                and all(isinstance(row.get(k), str) and row.get(k) for k in ("k", "v", "src")),
                f"{gid}: measured row needs k/v/src strings: {row!r}",
            )
        for row in record["adopted"]:
            require(
                isinstance(row, list)
                and len(row) == 3
                and all(isinstance(v, str) and v for v in row),
                f"{gid}: adopted row must be [label, value, tag]: {row!r}",
            )
        model = record["model"]
        require(isinstance(model, dict), f"{gid}: model is not an object")
        for key in ("seed", "Rmax", "inclination", "pa", "counts", "arms", "look", "bake", "colors", "views"):
            require(key in model, f"{gid}: model missing {key!r}")
        counts = model["counts"]
        require(isinstance(counts, dict) and counts, f"{gid}: model.counts is empty")
        require(
            all(isinstance(k, str) and isinstance(v, int) and not isinstance(v, bool) and v >= 0 for k, v in counts.items()),
            f"{gid}: model.counts must map names to non-negative integers",
        )
        require(isinstance(model["arms"], list) and model["arms"], f"{gid}: model.arms is empty")
        sampled[gid] = sum(counts.values())
        galaxies.append(record)

    check_json_types(galaxies, "galaxies")
    payload = {
        "source": source_meta(
            source_dir,
            commit,
            {
                "public/views/galaxies-data.js": sha256_hex(data_path.read_bytes()),
                "public/views/galaxies-engine.js": sha256_hex(engine_path.read_bytes()),
            },
        ),
        "count": len(galaxies),
        "order": order,
        "sampled_points": sampled,
        "galaxies": galaxies,
    }
    check_json_types(payload, "galaxies.json")
    text_out = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    json_identical(json.loads(text_out), payload, "galaxies.json")

    engine_lines = engine_path.read_text(encoding="utf-8").splitlines()
    roles = {
        "mulberry32": "rng",
        "youngStar": "sampling/color",
        "oldStar": "sampling/color",
        "kelvinRGB": "density/color",
        "starColor": "density/color",
        "gauss": "sampling",
        "sphereDir": "sampling",
        "expR": "sampling/density-law",
        "haloR": "sampling/density-law",
        "angDiff": "sampling/geometry",
        "armTheta": "density/arm",
        "armWeight": "density/arm",
        "pickArm": "sampling",
        "makeStore": "sampling/store",
        "put": "sampling/store",
        "buildBulge": "sampling/component",
        "buildBar": "sampling/component",
        "buildThin": "sampling/component",
        "buildThick": "sampling/component",
        "buildHalo": "sampling/component",
        "buildYoung": "sampling/component",
        "buildOpen": "sampling/component",
        "buildGlob": "sampling/component",
        "buildHII": "sampling/component",
        "buildDust": "sampling/component",
        "buildCompanion": "sampling/component",
        "bakeFrag": "baked-texture/shader",
        "fnum": "baked-texture/shader",
        "VERT_HEAD": "shader",
        "STAR_VERT": "shader",
        "STAR_FRAG": "shader",
        "DUST_VERT": "shader",
        "DUST_FRAG": "shader",
        "GLOW_VERT": "shader",
        "GLOW_FRAG": "shader",
        "VEIL_FRAG": "veil/shader",
        "BG_VERT": "shader",
        "BG_FRAG": "shader",
        "bakeGlow": "baked-texture",
        "radialTexture": "baked-texture/sprite",
        "initStage": "renderer",
        "buildScene": "scene/glow+veil+layers",
        "storeGeometry": "renderer/geometry",
        "starMaterial": "renderer/material",
        "dustMaterial": "veil/material",
        "addStarLayer": "scene/layer",
        "poseFor": "camera/pose",
        "applyRootRoll": "camera/pose",
        "setView": "camera/views",
        "actualPose": "camera/pose",
        "initRenderer": "renderer",
        "onResize": "renderer",
        "buildBackdrop": "renderer/backdrop",
        "rebuildGalaxy": "boot/lifecycle",
        "teardownGalaxy": "boot/lifecycle",
        "disposeMaterial": "boot/lifecycle",
        "renderLayerRows": "hud/layers",
        "LAYERS_lastToggle": "hud/layers",
        "renderParams": "hud/rows",
        "applyHud": "hud",
        "initLabels": "hud/labels",
        "updateLabels": "hud/labels",
        "totalSampled": "hud/rows",
        "updateReadouts": "hud/readouts",
        "updateScale": "hud/scale",
        "audit": "qa",
        "progress": "boot/loader",
        "tick": "boot/loader",
        "initUI": "hud",
        "boot": "boot",
        "loop": "loop",
        "TAU": "const",
        "DEG": "const",
        "K_ROT": "const",
        "clamp": "support/math",
        "lerp": "support/math",
        "smoothstep": "support/math",
        "G": "state",
        "rng": "state",
        "LAYERS": "state",
        "U": "state",
        "state": "state",
    }
    inventory = top_level_inventory(engine_lines, roles)
    return {
        "payload": payload,
        "text": text_out,
        "inventory": inventory,
        "source_murky": {
            "data_lines": len(text.splitlines()),
            "engine_lines": len(engine_lines),
        },
    }


# ---------------------------------------------------------------------------
# Milky Way (public/views/milky-way.html)
# ---------------------------------------------------------------------------


def build_milkyway(source_dir: Path, commit: str) -> dict:
    path = source_dir / "public" / "views" / "milky-way.html"
    require(path.is_file(), f"milky-way.html not found: {path}")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    stripped = strip_module_script(text)

    counts = extract_js_const(stripped, "COUNTS")
    require(counts == EXPECTED_MILKY_COUNTS, f"COUNTS table changed: {counts}")
    counts_total = sum(counts.values())
    require(counts_total == EXPECTED_MILKY_TOTAL, f"COUNTS total {counts_total} != {EXPECTED_MILKY_TOTAL}")

    arms = extract_js_const(stripped, "ARMS")
    look = extract_js_const(stripped, "LOOK")
    views = extract_js_const(stripped, "VIEWS")
    param_rows = extract_js_const(stripped, "PARAM_ROWS")
    sources = extract_js_const(stripped, "SOURCES")
    require(len(arms) == 4, f"expected 4 spiral arms, found {len(arms)}")
    require(len(param_rows) == 12, f"expected 12 parameter rows, found {len(param_rows)}")
    require(len(sources) == 7, f"expected 7 sources, found {len(sources)}")
    require(param_rows[-1][2] == "adopted", "last PARAM_ROWS row should be tagged adopted")
    require(list(views.keys()) == ["oblique", "face", "edge", "sun"], f"unexpected views: {list(views)}")

    # P is an expression object (`barAngle: 27 * DEG`, `sunTheta: Math.PI`, `K: 1.0227e-3`).
    p_block, _ = find_decl_block(stripped, "P")
    params, param_exprs = parse_expr_object(p_block, {})
    require(params["R0"] == 8.178 and params["vFlat"] == 229.0 and params["rCore"] == 1.5, "P rotation constants changed")
    require(params["omegaP"] == 25.0, "P.omegaP changed")
    require(abs(params["barAngle"] - 27.0 * math.pi / 180.0) < 1e-12, "P.barAngle is not 27 deg in radians")
    require(abs(params["armPitch"] - 13.5 * math.pi / 180.0) < 1e-12, "P.armPitch is not 13.5 deg in radians")
    require(abs(params["sunTheta"] - math.pi) < 1e-12, "P.sunTheta is not pi")
    require(params["K"] == 1.0227e-3, "P.K changed")

    seed_match = re.search(r"let\s+rng\s*=\s*mulberry32\((\d+)\)", stripped)
    require(seed_match is not None, "mulberry32 seed not found")
    seed = int(seed_match.group(1))

    # LABEL_DEFS uses P constants and armTheta(k, r).
    def arm_theta(k, r):
        arm = arms[int(k)]
        r0 = params["rBar"] * arm["start"]
        return arm["a"] * math.pi / 180.0 - math.log(max(r, r0) / r0) / math.tan(params["armPitch"])

    label_block, _ = find_decl_block(stripped, "LABEL_DEFS")
    labels = parse_expr_array_of_objects(label_block, {**params, "P": params}, {"armTheta": arm_theta})
    require(len(labels) == 8, f"expected 8 label defs, found {len(labels)}")
    for lbl in labels:
        for key in ("id", "name", "r", "th", "h", "pri"):
            require(key in lbl, f"label def missing {key}: {lbl}")

    view_buttons = [
        {"id": bid, "label": label.strip()}
        for bid, label in re.findall(r'data-v="([a-z]+)"[^>]*>([^<]+)<', text)
    ]
    require(
        [b["id"] for b in view_buttons] == ["oblique", "face", "edge", "sun"],
        f"unexpected view button order: {view_buttons}",
    )

    line_ranges = {
        "counts": brace_block_range(lines, "const COUNTS = {"),
        "params": brace_block_range(lines, "const P = {"),
        "arms": brace_block_range(lines, "const ARMS = ["),
        "look": brace_block_range(lines, "const LOOK = {"),
        "views": brace_block_range(lines, "const VIEWS = {"),
        "param_rows": brace_block_range(lines, "const PARAM_ROWS = ["),
        "sources": brace_block_range(lines, "const SOURCES = ["),
        "labels": brace_block_range(lines, "const LABEL_DEFS = ["),
        "seed": block_range(lines, "let rng = mulberry32"),
        "rotation": block_range(lines, "function vCirc(r)", "return vCirc(r) / Math.max(r, 0.08);"),
        "bake_glow": block_range(lines, "function bakeGlow()", "return { emission: emission.texture, trans: trans.texture };"),
        "build_scene": block_range(lines, "function buildScene(stores)", "return { ring, spoke };"),
        "boot": block_range(lines, "async function boot()", "window.__MW.ready = true;"),
    }

    rotation = {
        "R0": params["R0"],
        "vFlat": params["vFlat"],
        "rCore": params["rCore"],
        "omegaP": params["omegaP"],
        "K": params["K"],
        "vcirc_formula": "vCirc(r) = vFlat * r / sqrt(r * r + rCore * rCore)",
        "omega_formula": "omega(r) = vCirc(r) / max(r, 0.08)",
        "flat_speed_km_s": 229.0,
        "corotation_note": "omegaP 25 km/s/kpc adopted; corotation ~9 kpc",
        "epoch_rate_myr_per_s": 10.0,
        "sun_theta": params["sunTheta"],
        "sun_h_kpc": params["sunH"],
    }

    roles = {
        "mulberry32": "rng",
        "kelvinRGB": "color",
        "starColor": "color",
        "angDiff": "sampling/geometry",
        "armWeight": "density/arm",
        "vCirc": "rotation",
        "omega": "rotation",
        "makeStore": "sampling/store",
        "put": "sampling/store",
        "youngStar": "sampling/color",
        "oldStar": "sampling/color",
        "gauss": "sampling",
        "sphereDir": "sampling",
        "expR": "sampling/density-law",
        "haloR": "sampling/density-law",
        "armTheta": "density/arm",
        "pickArm": "sampling",
        "buildBulge": "sampling/component",
        "buildBar": "sampling/component",
        "buildThin": "sampling/component",
        "buildThick": "sampling/component",
        "buildHalo": "sampling/component",
        "buildYoung": "sampling/component",
        "buildOpen": "sampling/component",
        "buildGlob": "sampling/component",
        "buildHII": "sampling/component",
        "buildDust": "sampling/component",
        "SHARED_UNIFORMS": "shader",
        "VERT_HEAD": "shader",
        "STAR_VERT": "shader",
        "STAR_FRAG": "shader",
        "DUST_VERT": "shader",
        "DUST_FRAG": "shader",
        "GLOW_VERT": "shader",
        "GLOW_FRAG": "shader",
        "VEIL_FRAG": "veil/shader",
        "GLOW_ANALYTIC_FRAG": "shader",
        "BG_VERT": "shader",
        "BG_FRAG": "shader",
        "COUNTS": "data",
        "P": "data",
        "ARMS": "data",
        "LOOK": "render-look",
        "U": "state",
        "LAYERS": "state",
        "radialTexture": "baked-texture/sprite",
        "bakeGlow": "baked-texture",
        "initRenderer": "renderer",
        "onResize": "renderer",
        "storeGeometry": "renderer/geometry",
        "starMaterial": "renderer/material",
        "dustMaterial": "veil/material",
        "addStarLayer": "scene/layer",
        "buildBackdrop": "renderer/backdrop",
        "buildScene": "scene/glow+veil+layers",
        "sunWorld": "scene/sun",
        "LABEL_DEFS": "hud/labels",
        "PARAM_ROWS": "hud/rows",
        "SOURCES": "hud/sources",
        "VIEWS": "camera/views",
        "initLabels": "hud/labels",
        "updateLabels": "hud/labels",
        "setView": "camera/views",
        "totalStars": "hud/rows",
        "updateReadouts": "hud/readouts",
        "NICE": "hud/scale",
        "updateScale": "hud/scale",
        "initUI": "hud",
        "loop": "loop",
        "audit": "qa",
        "progress": "boot/loader",
        "tick": "boot/loader",
        "boot": "boot",
        "TAU": "const",
        "DEG": "const",
        "clamp": "support/math",
        "lerp": "support/math",
        "rng": "state",
    }
    inventory = top_level_inventory(lines, roles)

    payload = {
        "source": {
            **source_meta(source_dir, commit, {"public/views/milky-way.html": sha256_hex(path.read_bytes())}),
            "line_count": len(lines),
            "line_ranges": line_ranges,
        },
        "seed": seed,
        "counts": counts,
        "counts_total": counts_total,
        "params": params,
        "param_expressions": param_exprs,
        "arms": arms,
        "rotation": rotation,
        "look": look,
        "views": views,
        "view_buttons": view_buttons,
        "labels": labels,
        "param_rows": param_rows,
        "sources": sources,
    }
    check_json_types(payload, "milkyway_model.json")
    text_out = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    json_identical(json.loads(text_out), payload, "milkyway_model.json")
    return {"payload": payload, "text": text_out, "inventory": inventory, "line_count": len(lines)}


# ---------------------------------------------------------------------------
# Solar System (public/views/solar-system.html)
# ---------------------------------------------------------------------------


def seed_of(name: str, salt: int = 0) -> int:
    """Python mirror of the page's FNV-1a style seedOf(name, salt)."""
    h = 2166136261
    for ch in name:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return ((h & 0xFFFFFFFF) + salt) % 99991


def js_round(x: float) -> int:
    return int(math.floor(x + 0.5))


def extract_call_strings(text: str, name: str) -> list[str]:
    """Extract call expressions ``name(...)`` with balanced parens (skip definitions)."""
    calls: list[str] = []
    needle = name + "("
    idx = 0
    while True:
        pos = text.find(needle, idx)
        if pos == -1:
            break
        prefix = text[:pos].rstrip()
        if prefix.endswith("function"):
            idx = pos + len(needle)
            continue
        depth = 0
        i = pos + len(name)
        captured = None
        while i < len(text):
            c = text[i]
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    captured = text[pos : i + 1]
                    break
            i += 1
        require(captured is not None, f"unbalanced parenthesis in call {name}(")
        calls.append(captured)
        idx = pos + len(needle)
    return calls


def build_solar_system(source_dir: Path, commit: str) -> dict:
    path = source_dir / "public" / "views" / "solar-system.html"
    comets_path = source_dir / "public" / "views" / "comets-data.js"
    require(path.is_file(), f"solar-system.html not found: {path}")
    require(comets_path.is_file(), f"comets-data.js not found: {comets_path}")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    stripped = strip_module_script(text)

    planets = extract_js_const(stripped, "PLANETS")
    pluto = extract_js_const(stripped, "PLUTO")
    moons = extract_js_const(stripped, "MOONS")
    require(isinstance(planets, list) and len(planets) == 8, f"expected 8 planets, found {len(planets)}")
    require([p["name"] for p in planets] == EXPECTED_PLANETS, "planet order/names changed")
    require(pluto.get("name") == "Pluto", "PLUTO record changed")
    require(isinstance(moons, list) and [m["name"] for m in moons] == EXPECTED_MOONS, "moons list changed")

    sun_block, _ = find_decl_block(stripped, "SUN")
    sun_vals, _ = parse_expr_object(sun_block, {"SUN_R": 695700}, None)
    # SUN uses `R: SUN_R`; string fields are unquoted by parse_expr_object.
    sun = {key: sun_vals[key] for key in ("name", "kind", "colour", "R", "rotP", "tilt")}
    for key in ("name", "kind", "colour"):
        require(isinstance(sun[key], str) and sun[key], f"SUN.{key} missing")
    require(sun["R"] == 695700 and sun["rotP"] == 25.38 and sun["tilt"] == 7.25, f"SUN constants changed: {sun}")

    def const_number(name: str, expected):
        m = re.search(r"(?<![A-Za-z0-9_$])const\s+" + re.escape(name) + r"\s*=\s*([-0-9.eE+]+)\s*;", stripped)
        require(m is not None, f"const {name} not found")
        raw = m.group(1)
        val = float(raw) if any(ch in raw for ch in ".eE") else int(raw)
        require(val == expected, f"const {name} = {val!r}; expected {expected!r}")
        return val

    constants = {
        "SUN_R": const_number("SUN_R", 695700),
        "AU_KM": const_number("AU_KM", 1.495978707e8),
        "JD_1950": const_number("JD_1950", 2433282.5),
        "JD_2050": const_number("JD_2050", 2469807.5),
        "JD_J2000": const_number("JD_J2000", 2451545.0),
        "K_GAUSS": const_number("K_GAUSS", 0.01720209895),
        "COMET_PATH_N": const_number("COMET_PATH_N", 480),
        "ORBIT_N": const_number("ORBIT_N", 420),
        "BASE_DAYS_PER_SEC": const_number("BASE_DAYS_PER_SEC", 6),
        "COMET_RCAP": const_number("COMET_RCAP", 260),
        "SPHERE_SEGMENTS": {"width": 64, "height": 44},
    }
    require(
        "new THREE.SphereGeometry(1, 64, 44)" in text,
        "shared body sphere geometry SphereGeometry(1, 64, 44) not found",
    )

    # Scale compromise formulas: previously seen string literals in function bodies.
    scale_exprs = {
        "radial_u": {"expr": "4.0 * Math.log10(1 + Math.max(au, 0) / 0.12)", "factor": 4.0, "offset_au": 0.12},
        "body_radius": {"expr": "0.55 * Math.pow(Rkm / SUN_R, 0.38)", "factor": 0.55, "exponent": 0.38},
        "moon_orbit": {"expr": "planetR * (1.9 + 0.55 * Math.log10(aKm / RpKm))", "base": 1.9, "factor": 0.55},
        "moon_radius": {"expr": "bodyRadius(hostRkm) * (moonRkm / hostRkm)", "rule": "true ratio to host"},
    }
    for key, spec in scale_exprs.items():
        require(spec["expr"] in text, f"scale formula for {key} changed in source: {spec['expr']!r}")
    motion = {
        "clouds_rotation_period_factor": 0.93,
        "clouds_high_period_factor": 0.84,
        "moon_angle_jitter_mod": 7,
        "sun_sphere_rotation": "texture uTime drift + vnoise granulation (SUN_FRAG)",
    }
    require("node.data.rotP * 0.93" in text and "node.data.rotP * 0.84" in text, "cloud rotation factors changed")
    require("m.data.name.charCodeAt(0) % 7" in text, "moon angle jitter changed")

    # Belts parsed from the two beltGeometry(...) calls + beltNodes.push names.
    belt_calls = re.findall(
        r"beltGeometry\((\d+),\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+),\s*'([^']+)'\)",
        text,
    )
    belt_names = re.findall(r"beltNodes\.push\(\{\s*name:\s*'([^']+)'", text)
    require(len(belt_calls) == 2 and len(belt_names) == 2, "belt geometry calls/names changed")
    belts = []
    for name, row in zip(belt_names, belt_calls):
        n, rmin, rmax, thick, smin, smax, colour = row
        belts.append(
            {
                "name": name,
                "count": int(n),
                "rMin": float(rmin),
                "rMax": float(rmax),
                "thick": float(thick),
                "sizeMin": float(smin),
                "sizeMax": float(smax),
                "colour": colour,
            }
        )
    require(belts[0]["count"] == 14000 and belts[1]["count"] == 7000, "belt counts changed")

    # Photo maps loaded at boot (loadPhotoMaps).
    names_match = re.search(r"const\s+names\s*=\s*(\[[^\]]*\])\s*;", stripped)
    require(names_match is not None, "loadPhotoMaps names array not found")
    photo_names = LiteralParser(stripped, names_match.start(1)).parse_value()
    require(photo_names == ["Sun", "Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Moon"], "photo map names changed")
    extra_files = re.findall(r"loadMap\(loader,\s*base,\s*'([^']+)'", text)
    require(
        extra_files == [
            "earth_night.jpg",
            "earth_clouds.png",
            "earth_clouds_bump.jpg",
            "earth_normal.jpg",
            "earth_rough.jpg",
            "saturn_ring.png",
            "stars_milky_way.jpg",
        ],
        f"photo extra maps changed: {extra_files}",
    )
    photo_maps = {
        "albedo": [n.lower() + ".jpg" for n in photo_names],
        "extras": extra_files,
        "nominal_names": photo_names,
    }

    # Prebake inventory: procedural canvases baked at boot in the page.
    prebake_fn_names = [
        "gridFor",
        "noise2",
        "fbm",
        "craters",
        "makeSurface",
        "data_storm",
        "makeClouds",
        "makeSunTexture",
        "sunCoronaTexture",
    ]
    decl_positions: list[tuple[int, int, str]] = []
    for idx, line in enumerate(lines, 1):
        m = re.match(r"^(?:async\s+)?function\s+([A-Za-z0-9_$]+)\s*\(", line)
        if m:
            decl_positions.append((idx, idx, m.group(1)))
    starts = {name: pos for pos, (lo, hi, name) in enumerate(decl_positions)}
    prebake_functions: list[dict] = []
    for name in prebake_fn_names:
        require(name in starts, f"prebake function {name} not found")
        pos = starts[name]
        lo = decl_positions[pos][0]
        hi = decl_positions[pos + 1][0] - 1 if pos + 1 < len(decl_positions) else len(lines)
        body = "\n".join(lines[lo - 1 : hi])
        fbm_calls = extract_call_strings(body, "fbm")
        craters_calls = extract_call_strings(body, "craters")
        entry = {"name": name, "lines": [lo, hi], "fbm_calls": fbm_calls}
        if craters_calls:
            entry["craters_calls"] = craters_calls
        prebake_functions.append(entry)

    body_surfaces: list[dict] = []
    all_bodies = list(planets) + [pluto]
    for d in all_bodies:
        rocky = d["kind"] in ("rock", "pluto", "mars")
        entry = {
            "name": d["name"],
            "kind": d["kind"],
            "colour": d["colour"],
            "seed": seed_of(d["name"]),
            "w": 640,
            "h": 320,
            "with_bump": rocky,
            "craters_map": (30 if d["kind"] == "mars" else js_round(640 / 6)) if rocky else 0,
            "craters_bump": js_round(640 / 9) if d["kind"] in ("rock", "pluto") else 0,
        }
        body_surfaces.append(entry)
    moon_surfaces = [
        {
            "name": m["name"],
            "host": m["host"],
            "colour": m["colour"],
            "seed": seed_of(m["name"], 3),
            "w": 320,
            "h": 160,
            "with_bump": True,
            "craters_map": js_round(320 / 6),
            "craters_bump": js_round(320 / 9),
        }
        for m in moons
    ]
    sun_surface = {
        "name": "Sun",
        "baker": "makeSunTexture",
        "seed": seed_of("sun"),
        "w": 1024,
        "h": 512,
    }
    clouds_surface = {
        "name": "clouds",
        "baker": "makeClouds",
        "seed": seed_of("Earth") + 5,
        "w": 640,
        "h": 320,
    }
    require("SURFACES['Sun'] = makeSunTexture(seedOf('sun'))" in text, "Sun boot bake line changed")
    require("SURFACES['clouds'] = makeClouds(seedOf('Earth') + 5, 640, 320)" in text, "clouds bake line changed")
    require("SURFACES[m.name] = makeSurface('rock', m.colour, seedOf(m.name, 3), 320, 160, true)" in text, "moon bake line changed")
    require("makeSurface(d.kind, d.colour, seedOf(d.name), 640, 320, rocky)" in text, "body bake line changed")

    # View / scene constants (W5b: camera framing, selection defaults, star
    # field, belt material, Saturn ring geometry, Sun halo, Earth shells).
    view_snippets = [
        "camera.position.set(9, 11, 22);",
        "new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.015, 3000)",
        "controls.minDistance = 0.05;",
        "controls.maxDistance = 120;",
        "controls.maxPolarAngle = Math.PI * 0.98;",
        "const dist = Math.max(node.size * 8, 0.45);",
        "const dir = new THREE.Vector3(0.55, 0.42, 0.72).normalize().multiplyScalar(dist);",
        "const dist = Math.max(moon.size * 9, 0.03);",
        "let R = 13.5;",
        "R *= 1.24;",
        "Math.tan(22.5 * DEG)",
        "const dir = new THREE.Vector3(0.10, 0.66, 0.74).normalize();",
        "const N = 9000;",
        "const R = 900;",
        "const bright = Math.pow(trng(), 4.5);",
        "size[i] = 0.55 + bright * 2.3;",
        "const t = Math.pow(trng(), 1.7);",
        "uPx: { value: 1.35 }",
        "uPx: { value: 0.85 }, uBright: { value: 0.20 }",
        "gl_PointSize = clamp(aSize*uPx, 1.0, 2.3)",
        "const r = rMin + Math.pow(trng(), 0.85) * (rMax - rMin);",
        "const v = 0.72 + trng() * 0.5;",
        "new THREE.RingGeometry(1.28, 2.32, 256, 1)",
        "saturnRing.scale.setScalar(size * 1.02);",
        "uOpacity: { value: 0.9 }",
        "sunGlow.scale.setScalar(S * 3.1);",
        "opacity: 0.7",
        "sunCorona.scale.setScalar(S * 6.4);",
        "opacity: 0.44",
        "clouds.scale.setScalar(size * (EXTRA.clouds ? 1.012 : 1.016));",
        "cloudShadow.scale.setScalar(size * 1.006);",
        "cloudsHigh.scale.setScalar(size * 1.035);",
        "opacity: 0.46",
        "hiMat.opacity = 0.32;",
        "earthAtmo.scale.setScalar(size * 1.048);",
        "opacity: 0.88, alphaTest: 0.008",
        "opacity: PHOTO['Earth'] ? 0.42 : 0.92",
        "metalness: 0.02,",
        "emissiveIntensity = 1.7;",
        "new THREE.AmbientLight(0xbcd0e8, 0.08)",
        "new THREE.PointLight(0xfff3dc, 3.0, 0, 0)",
        "renderer.setClearColor(0x04060c, 1);",
        "renderer.toneMapping = THREE.ACESFilmicToneMapping;",
        "new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.45, 0.42, 1.40)",
    ]
    for snippet in view_snippets:
        require(snippet in text, f"view constant snippet missing from solar-system.html: {snippet!r}")
    comet_colours = extract_js_const(stripped, "COMET_COLOURS")
    comet_short = extract_js_const(stripped, "COMET_SHORT")
    require(isinstance(comet_colours, list) and len(comet_colours) == 10, "COMET_COLOURS changed")
    require(isinstance(comet_short, dict) and len(comet_short) == 10, "COMET_SHORT changed")
    view = {
        "camera": {
            "default_eye": [9.0, 11.0, 22.0],
            "fov_deg": 45.0,
            "near": 0.015,
            "far": 3000.0,
            "min_distance": 0.05,
            "max_distance": 120.0,
            "max_polar_rad": "0.98 * PI",
            "max_polar_deg": 176.4,
            "clear_hex": "#04060c",
            "tone_mapping": "ACESFilmic",
            "ambient": {"colour": "#bcd0e8", "intensity": 0.08},
            "sun_light": {"colour": "#fff3dc", "intensity": 3.0, "distance": 0.0, "decay": 0.0},
            "bloom": {"strength": 0.45, "radius": 0.42, "threshold": 1.40},
        },
        "selection": {
            "body_dir": [0.55, 0.42, 0.72],
            "body_size_factor": 8.0,
            "body_min_dist": 0.45,
            "moon_size_factor": 9.0,
            "moon_min_dist": 0.03,
        },
        "outer_view": {
            "dir": [0.10, 0.66, 0.74],
            "min_R": 13.5,
            "pad": 1.24,
            "half_fov_deg": 22.5,
            "note": "comet path sample max world radius * pad fits min(vertical, horizontal) half-FOV",
        },
        "stars": {
            "count": 9000,
            "radius": 900.0,
            "bright_pow": 4.5,
            "size_base": 0.55,
            "size_span": 2.3,
            "temp_pow": 1.7,
            "warm": [1.0, 0.84, 0.68],
            "cool": [0.74, 0.84, 1.0],
            "size_unit": 1.35,
            "size_min": 1.0,
            "size_max": 4.0,
            "intensity": 1.15,
        },
        "belts": {
            "r_pow": 0.85,
            "size_unit": 0.85,
            "size_min": 1.0,
            "size_max": 2.3,
            "brightness": 0.20,
            "value_base": 0.72,
            "value_span": 0.5,
        },
        "saturn_ring": {
            "inner": 1.28,
            "outer": 2.32,
            "segments": 256,
            "scale": 1.02,
            "opacity": 0.9,
            "tint": [2.756, 2.652, 2.47],
            "tint_note": "s.rgb * 2.6 * (1.06, 1.02, 0.95) back-lit trip",
        },
        "sun": {
            "glow_scale": 3.1,
            "glow_opacity": 0.7,
            "corona_scale": 6.4,
            "corona_opacity": 0.44,
            "frag_gain": 1.36,
            "limb_pow": 1.8,
        },
        "earth": {
            "clouds_scale": 1.012,
            "shadow_scale": 1.006,
            "shadow_offset": [0.028, -0.012],
            "high_scale": 1.035,
            "clouds_opacity": 0.88,
            "shadow_opacity": 0.46,
            "high_opacity": 0.32,
            "atmo_scale": 1.048,
            "night_intensity": 1.7,
        },
        "comets": {
            "marker_colour": "#d8efff",
            "marker_size": 6.5,
            "marker_opacity": 0.98,
            "halo_colour": "#8fd8ff",
            "halo_size": 15.0,
            "halo_opacity": 0.16,
            "path_opacity": 0.42,
            "path_highlight_opacity": 0.88,
            "path_dash": 0.30,
            "path_gap": 0.20,
            "colours": comet_colours,
            "short": comet_short,
        },
        "photo_override": {
            "rule": "map = PHOTO[name] || SURFACES[name]; moons: Luna -> moon.jpg, others procedural rock",
            "procedural_in_use": ["Pluto", "Io", "Europa", "Ganymede", "Callisto", "Titan"],
        },
    }

    # Comets source (solar-system imports public/views/comets-data.js).
    comets_raw = comets_path.read_text(encoding="utf-8")
    comets = extract_js_const(strip_js_comments(comets_raw), "COMETS")
    require(isinstance(comets, list) and len(comets) == 10, "comets-data.js must have 10 comets")

    line_ranges = {
        "planets": brace_block_range(lines, "const PLANETS = ["),
        "pluto": brace_block_range(lines, "const PLUTO = {"),
        "moons": brace_block_range(lines, "const MOONS = ["),
        "sun": brace_block_range(lines, "const SUN = {"),
        "scale": block_range(lines, "function radialU(au)", "return bodyRadius(hostRkm) * (moonRkm / hostRkm);"),
        "constants": block_range(lines, "const JD_1950 = 2433282.5;", "const JD_J2000 = 2451545.0;"),
        "belts": block_range(lines, "function buildBelts()", "beltNodes.push({ name: 'Kuiper belt', obj: kuiper, count: 7000 });"),
        "photo_maps": block_range(lines, "function loadMap(loader, base, file, setup)", "progress && progress('surfaces');"),
        "boot": block_range(lines, "async function boot()", "window.__SOLAR.ready = true;"),
        "view_camera": block_range(lines, "function initRenderer()", "bloom.setSize(w, h);"),
        "comets_render": block_range(lines, "function buildComets()", "attr.needsUpdate = true;"),
    }

    payload = {
        "source": {
            **source_meta(
                source_dir,
                commit,
                {
                    "public/views/solar-system.html": sha256_hex(path.read_bytes()),
                    "public/views/comets-data.js": sha256_hex(comets_path.read_bytes()),
                },
            ),
            "line_count": len(lines),
            "line_ranges": line_ranges,
        },
        "constants": constants,
        "scale": scale_exprs,
        "motion": motion,
        "view": view,
        "sun": sun,
        "planets": planets,
        "pluto": pluto,
        "moons": moons,
        "belts": belts,
        "prebake": {
            "functions": prebake_functions,
            "sun": sun_surface,
            "surfaces": body_surfaces,
            "moons": moon_surfaces,
            "clouds": clouds_surface,
            "photo_maps": photo_maps,
        },
        "comets": {
            "count": len(comets),
            "source_file": "public/views/comets-data.js",
            "source_sha256": sha256_hex(comets_path.read_bytes()),
            "asset": "data/assets/comets.json",
            "note": "Same ten JPL SBDB comet records that Wave 4 ships in data/assets/comets.json (generated from src/comets.ts); W5b reads the existing asset rather than duplicating it here.",
        },
    }
    check_json_types(payload, "solar_system_model.json")
    text_out = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    json_identical(json.loads(text_out), payload, "solar_system_model.json")
    return {"payload": payload, "text": text_out, "line_count": len(lines)}


# ---------------------------------------------------------------------------
# NOTES.md
# ---------------------------------------------------------------------------


def build_notes(
    repo_root: Path,
    source_dir: Path,
    commit: str,
    textures: dict,
    galaxies: dict,
    milkyway: dict,
    solar: dict,
    source_hashes: dict,
    emitted_hashes: dict,
) -> str:
    notice = (repo_root / "NOTICE.md").read_text(encoding="utf-8")
    missing_notice = [marker for marker in NOTICE_REQUIRED if marker not in notice]
    require(not missing_notice, f"NOTICE.md is missing attribution sections: {missing_notice}")
    notice_sha = sha256_hex(notice.encode("utf-8"))

    gp = galaxies["payload"]
    mw = milkyway["payload"]
    ss = solar["payload"]

    lines: list[str] = [
        "# Skies Above GPU data assets (Wave 5)",
        "",
        "Generated by `scripts/gen_gpu_assets.py` in this repo (Python 3 standard",
        "library only, deterministic, no network access). The generator reads the",
        "read-only reference app; it does not execute JavaScript and does not modify",
        "the source. Re-running it produces byte-identical output.",
        "",
        "## Provenance",
        "",
        f"- Source repository: `{source_dir}`",
        f"- Source commit: `{commit}`",
        "- Source files (sha256):",
    ]
    for rel in sorted(source_hashes):
        lines.append(f"  - `{rel}` — `{source_hashes[rel]}`")
    lines += [
        "- Parsing approach: every JS/TS source is comment-stripped in Python",
        "  (`strip_js_comments`) and read with a safe literal parser (no `eval`, no",
        "  Node execution). The Milky Way `P` object and label definitions contain",
        "  arithmetic (`27 * DEG`, `Math.PI`, `armTheta(k, r)`) and are evaluated with",
        "  a small whitelisted AST arithmetic evaluator (`eval_numeric_expr`); raw",
        "  expression strings are kept in `param_expressions`.",
        "",
        "## Wave 5 asset requirements",
        "",
        "- **Wave 5a — view card host + Galaxy Atlas + Milky Way card**: no texture",
        "  files are needed from `data/gpu/textures/`; both views are procedural point",
        "  clouds with in-shader/boot-baked diffuse light (Galaxy Atlas `bakeFrag`,",
        "  Milky Way `bakeGlow`). They consume `data/gpu/galaxies.json` and",
        "  `data/gpu/milkyway_model.json`, plus the inventories below for porting.",
        "- **Wave 5b — Solar System card**: uses all 17 maps in `data/gpu/textures/`",
        "  (10 albedo `*.jpg` maps + 7 Earth/ring/backdrop extras) and",
        "  `data/gpu/solar_system_model.json`. The page also bakes 17 procedural",
        "  canvas surfaces at boot (Sun, 9 planets/Pluto, 6 moons, clouds); no offline",
        "  prebake PNGs are committed because those bakers are pure functions to port",
        "  to Blood for W5b (inventory below).",
        "- **Wave 5c — on-sky art plates**: uses `data/art/art.json` and the 89",
        "  `data/art/sky/<slug>.sky.webp` plates (see `data/art/NOTES.md`).",
        "",
        "## NOTICE verification (textures / art / solar system)",
        "",
        f"- `NOTICE.md` sha256 at generation: `{notice_sha}`",
        "- Verified it already carries the required attribution/credits:",
        "  - `## Planet and night maps` — Solar System Scope (CC BY 4.0), 2048×1024",
        "    high-resolution set, manifest provenance;",
        "  - `## Solar System Model — KyleGough` — PolyForm Noncommercial License 1.0.0",
        "    (bloom layer + night lights technique; https://github.com/KyleGough/solar-system);",
        "  - `## Comet orbital elements` — JPL Small-Body Database / Horizons;",
        "  - `## Constellation illustrations (AI-generated, original work)` — includes",
        "    the `sky.webp` projection layers and the card copy statement.",
        "- No NOTICE edit was required for Wave 5; the texture and sky-plate files are",
        "  byte-for-byte copies of the credited source assets.",
        "",
        "## Textures (`data/gpu/textures/`)",
        "",
        "- Source directory: `public/lib/textures/` — copied verbatim (no re-encode).",
        f"- Counts: **17** images + `manifest.json` (18 files) = {textures['total_bytes']} bytes",
        f"  ({textures['image_bytes']} image bytes + {textures['manifest_bytes']} manifest bytes).",
        "- `manifest.json` parsed and verified: license `CC BY 4.0`, 17 `files`",
        "  rows; each row's sha256 and byte count match the copied file.",
        "- Attribution credit: Solar System Scope — Solar Textures, CC BY 4.0",
        "  (<https://www.solarsystemscope.com/textures/>); see root `NOTICE.md`.",
        "",
        "| File | Bytes | sha256 |",
        "| --- | ---: | --- |",
    ]
    for row in textures["table"]:
        lines.append(f"| `{row['file']}` | {row['bytes']} | `{row['sha256']}` |")
    lines += [
        "",
        "### Which maps each Wave 5 surface needs",
        "",
        "- **Wave 5a** (Galaxy Atlas, Milky Way card): none of these maps. Both are",
        "  sampled point clouds; the Galaxy Atlas diffuse-light texture is baked at",
        "  boot from `model.bake` in GLSL (`bakeFrag`/`bakeGlow`), not loaded from",
        "  disk, and the Milky Way bakes its own emission/transmittance target.",
        "- **Wave 5b** (Solar System card): all 17. `loadPhotoMaps()` reads 10",
        "  albedo maps (`sun.jpg`, `mercury.jpg`, `venus.jpg`, `earth.jpg`,",
        "  `mars.jpg`, `jupiter.jpg`, `saturn.jpg`, `uranus.jpg`, `neptune.jpg`,",
        "  `moon.jpg`) plus 7 extras (`earth_night.jpg`, `earth_clouds.png`,",
        "  `earth_clouds_bump.jpg`, `earth_normal.jpg`, `earth_rough.jpg`,",
        "  `saturn_ring.png`, `stars_milky_way.jpg`). Largest files:",
        "  `earth_clouds.png` 2,071,975 B, `moon.jpg` 1,053,869 B, `mercury.jpg`",
        "  872,555 B, `sun.jpg` 822,427 B, `mars.jpg` 750,547 B.",
        "- `earth_normal.jpg` and `earth_rough.jpg` + `earth_clouds_bump.jpg` are",
        "  Data-space maps (non-colour); `saturn_ring.png` is a 1-D radial alpha",
        "  strip sampled with ClampToEdge; `stars_milky_way.jpg` is the faint",
        "  sky-dome backdrop at gain 16 (not needed if 5b keeps the procedural sky).",
        "",
        "## Generated data files (sha256)",
        "",
        "| Asset | Bytes | sha256 |",
        "| --- | ---: | --- |",
        f"| `data/gpu/galaxies.json` | {emitted_hashes['galaxies.json']['bytes']} | `{emitted_hashes['galaxies.json']['sha256']}` |",
        f"| `data/gpu/milkyway_model.json` | {emitted_hashes['milkyway_model.json']['bytes']} | `{emitted_hashes['milkyway_model.json']['sha256']}` |",
        f"| `data/gpu/solar_system_model.json` | {emitted_hashes['solar_system_model.json']['bytes']} | `{emitted_hashes['solar_system_model.json']['sha256']}` |",
        "",
        "## Galaxy Atlas (`data/gpu/galaxies.json`)",
        "",
        "- Source: `public/views/galaxies-data.js` (711 lines) — ten `const <id> = {…}`",
        "  records plus `GALAXY_ORDER` and the `GALAXIES` shorthand object. Each",
        "  record is parsed with the safe literal parser and preserved field-for-field",
        "  (`id`, `name`, optional `short`, `designation`, `constellation`,",
        "  `eyebrow`, `title`, `measured`, `sources`, `adopted`, `note`, `model`) in",
        "  `GALAXY_ORDER` order. Nothing is recomputed or reformatted except JSON",
        "  serialisation; keys and array orders match the source.",
        f"- Count: **{gp['count']}** records; total sampled points across the ten =",
        f"  {sum(gp['sampled_points'].values())}.",
        "- Measured/adopted contract: every `measured` row is `{k, v, src}`; every",
        "  `adopted` row is `[label, value, tag]`; sampled point counts live under",
        "  `model.counts` (rendering samples, not censuses).",
        "",
        "| Galaxy | Name | Inclination ° | PA ° | Counts keys | Sampled points |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for rec in gp["galaxies"]:
        model = rec["model"]
        lines.append(
            f"| `{rec['id']}` | {rec['name']} | {model['inclination']} | {model['pa']} | "
            f"{len(model['counts'])} | {gp['sampled_points'][rec['id']]} |"
        )
    lines += [
        "",
        "### Galaxy engine inventory (`public/views/galaxies-engine.js`, 1,256 lines)",
        "",
        "Spans are declaration line to the line before the next top-level",
        "declaration (they include the body and trailing blank lines). Port",
        "guidance for W5a:",
        "",
        "- **RNG + colour**: `mulberry32(seed)` per galaxy `model.seed`; `kelvinRGB`",
        "  (Tanner Helland fit) + `starColor(k, desat=look.sat)`; `youngStar`/`oldStar`",
        "  draw size/brightness.",
        "- **Density laws / arms**: `expR(scale, a, b)` truncated exponential;",
        "  `haloR(a, b)` `rho ~ r^-3.5`; `armTheta(k, r)` logarithmic spiral;",
        "  `armWeight(r, th, sigma)` Gaussian arm ridge with `smoothstep` gate;",
        "  `pickArm()` amp-weighted arm pick.",
        "- **Sampling builders** (each writes a cylindrical `store` of",
        "  `{cyl[r,th], h, col[rgb], size, bright]`): `makeStore`, `put`, then",
        "  `buildBulge`, `buildBar`, `buildThin`, `buildThick`, `buildHalo`,",
        "  `buildYoung`, `buildOpen`, `buildGlob`, `buildHII`, `buildDust`,",
        "  `buildCompanion` (M51/NGC 5195 when `model.companion` exists).",
        "- **Baked diffuse light**: `bakeFrag()` generates the GLSL string from the",
        "  active profile (`M.bake`, `M.dust`, `M.colors`, `M.arms`, optional `bar`,",
        "  `lopsided`); mode 0 writes `emit` (RGB) and mode 1 writes transmittance",
        "  `exp(-tau * dustColor)`. `bakeGlow()` renders both modes to 2048×2048",
        "  render targets at boot (HalfFloat when supported) and returns",
        "  `{emission, trans}` textures.",
        "- **Diffuse-light plane + veils**: `GLOW_VERT`/`GLOW_FRAG` draw the emission",
        "  texture additively on a 2.75·Rmax plane in the XZ galactic plane;",
        "  `VEIL_FRAG` draws the transmittance texture as a coplanar additive dust",
        "  veil (`uStrength = look.veil`, renderOrder 5) via the same YXZ-rotated",
        "  plane (spin about Y before laying flat). `radialTexture` makes radial",
        "  gradient sprite textures for nucleus/bulge/spheroid/halo sprites;",
        "  `starMaterial`/`dustMaterial` set the additive point sprites and",
        "  multiplicative dust (`One, One` custom blend) materials.",
        "- **Camera / pose**: `poseFor(view)` computes eye from `inclination` and",
        "  `views.dist` (`face` → 0.01°, `edge` → 88.5°, `close` → dist × 0.55) and",
        "  a roll quaternion so screen major-axis PA equals `model.pa`;",
        "  `applyRootRoll`; `setView`; `actualPose` (probe readback). Views:",
        "  `observed`, `face`, `edge`, `close`.",
        "- **HUD**: `renderParams` builds the measured/adopted rows (from the JSON",
        "  record's `measured` list and `adopted` rows); `renderLayerRows`,",
        "  `LAYERS_lastToggle`, `applyHud`, `updateReadouts`, `updateScale`; labels",
        "  from `model.labels` (`Nucleus`, `Dark dust ring`, ...).",
        "",
        "| Span | Name | Kind | Role |",
        "| --- | --- | --- | --- |",
    ]
    for item in galaxies["inventory"]:
        lines.append(
            f"| {item['lines'][0]}–{item['lines'][1]} | `{item['name']}` | {item['kind']} | {item['role']} |"
        )

    lines += [
        "",
        "## Milky Way model (`data/gpu/milkyway_model.json`)",
        "",
        "- Source: `public/views/milky-way.html` (1,848 lines single file).",
        "- Extracted with the safe literal parser (COUNTS, ARMS, LOOK, VIEWS,",
        "  PARAM_ROWS, SOURCES) and the arithmetic evaluator (P, LABEL_DEFS with",
        "  `armTheta`). `seed` is `let rng = mulberry32(20260817)`.",
        "- COUNTS table (10 components) — sum **320900**; the page's title",
        "  placeholder says 260,000 but `initUI` overwrites `#nStars` with",
        "  `totalStars()` (sum of star + dust layer counts = 320,900):",
        "",
        "| Component | Count |",
        "| --- | ---: |",
    ]
    for key, val in mw["counts"].items():
        lines.append(f"| `{key}` | {val} |")
    lines += [
        f"| **total** | **{mw['counts_total']}** |",
        "",
        "- Rotation curve: `vCirc(r) = vFlat·r / √(r² + rCore²)` with `vFlat = 229.0`",
        "  km/s, `rCore = 1.5` kpc, `R0 = 8.178` kpc; `omega(r) = vCirc(r)/max(r, 0.08)`;",
        "  pattern speed `omegaP = 25.0` km/s/kpc (adopted); `K = 1.0227e-3`",
        "  converts (km/s/kpc) to rad/Myr in the vertex shader; epoch advances 10 Myr/s.",
        "- Key structural parameters (`params`, radians after evaluation):",
        f"  `barAngle = 27° = {mw['params']['barAngle']:.12f}` rad,",
        f"  `armPitch = 13.5° = {mw['params']['armPitch']:.12f}` rad, `sunTheta = π`,",
        "  `armSigma = 0.200`, `armSigmaY = 0.150`, `rBar = 5.0`, `Rmax = 16.0`,",
        "  `haloR = 30.0`, `bulgeScale = [0.70, 0.441, 0.182]`, `bulgeMax = 2.5`,",
        "  `thinHR/HZ = 2.6/0.30`, `thickHR/HZ = 2.0/0.90`, `sunH = 0.0055`.",
        "- Spiral arms (`ARMS`, 4): Scutum–Centaurus (27°, amp 1.0), Norma (117°,",
        "  0.32), Perseus (207°, 1.0), Sagittarius–Carina (297°, 0.32) with start",
        "  offsets 1.0/1.12/0.92/1.08.",
        "- Presets/views (`VIEWS` + UI order): `oblique` [21, 14.5, 23.5], `face`",
        "  [0.02, 40, 0.02], `edge` [0, 0.8, 25], `sun` [−8.178, 0.035, 0] (labels",
        "  Oblique / Face-on / Edge-on / From the Sun).",
        "- Labels (`LABEL_DEFS`, 8): gc (Galactic Centre), sun, bar (Central bar),",
        "  per (Perseus), sc (Scutum–Centaurus), sgr (Sagittarius–Carina), norma,",
        "  loc (Local Arm); resolved `r/theta/h` values in the JSON.",
        "- HUD measured/adopted rows (`PARAM_ROWS`, 12) and `SOURCES` (7) are",
        "  preserved verbatim in the JSON; the last row (`Pattern speed Ω_p`,",
        "  `25 km/s/kpc`) is tagged `adopted`.",
        "- Line ranges recorded in JSON `source.line_ranges`: "
        + ", ".join(f"{k} {v[0]}–{v[1]}" for k, v in mw["source"]["line_ranges"].items())
        + ".",
        "",
        "### Milky Way sampling/render inventory (W5a port map)",
        "",
        "| Span | Name | Kind | Role |",
        "| --- | --- | --- | --- |",
    ]
    for item in milkyway["inventory"]:
        lines.append(
            f"| {item['lines'][0]}–{item['lines'][1]} | `{item['name']}` | {item['kind']} | {item['role']} |"
        )

    lines += [
        "",
        "## Solar System model (`data/gpu/solar_system_model.json`)",
        "",
        "- Source: `public/views/solar-system.html` (2,109 lines) +",
        "  `public/views/comets-data.js` (10 comets).",
        "- Bodies in the source: **Sun** + **8 planets** (Mercury, Venus, Earth,",
        "  Mars, Jupiter, Saturn, Uranus, Neptune) + **Pluto** (dwarf planet, JPL",
        "  SBDB elements) + **6 moons** (Luna, Io, Europa, Ganymede, Callisto,",
        "  Titan). There is no Draco or other extra body in the source.",
        "- Belts: asteroid belt (14,000 points, 2.06–3.28 au) and Kuiper belt",
        "  (7,000 points, 30–50 au), both additive point fields with the shared",
        "  radial log compression.",
        "- Comets: the page imports `COMETS` from `comets-data.js`; Wave 4 already",
        "  ships the identical ten records in `data/assets/comets.json` (from",
        "  `src/comets.ts`) — W5b should reuse that asset; `solar_system_model.json`",
        "  records its count/sha256 rather than duplicating the array.",
        "- Orbital elements (`a, e, I, L, w, om` as `[value, rate_per_century]`),",
        "  physical radii, rotation periods, obliquity, colours, moons and Pluto are",
        "  preserved verbatim in the JSON.",
        "- Constants: `SUN_R = 695700` km, `AU_KM = 1.495978707e8`,",
        "  `JD_1950 = 2433282.5`, `JD_2050 = 2469807.5`, `JD_J2000 = 2451545.0`,",
        "  `K_GAUSS = 0.01720209895`, `ORBIT_N = 420`, `COMET_PATH_N = 480`.",
        "- Scale compromises (verified strings in `scale`): radius",
        "  `4.0·log10(1 + au/0.12)`; body radius `0.55·(R/SUN_R)^0.38`; moon orbit",
        "  `planetR·(1.9 + 0.55·log10(aKm/RpKm))`; moon radius at true ratio to host.",
        "- Moon angle jitter `(days/P)·TAU + name.charCodeAt(0) % 7`; Earth cloud",
        "  shells spin at rotP×0.93 (shadow) and rotP×0.84 (high deck).",
        "- View/scene constants (`view` block, verified snippets from",
        "  `initRenderer`/`setView`/`selectNode`/`outerCameraPosition`/`buildStars`/",
        "  `buildBelts`/`buildBodies`/`buildSun`): default camera eye (9, 11, 22) at",
        "  fov 45°, near 0.015, far 3000, OrbitControls distance 0.05–120 and max",
        "  polar 0.98π; body focus `size·8` (min 0.45) and moon focus `size·9` (min",
        "  0.03) along normalized (0.55, 0.42, 0.72); outer comet view fits",
        "  max(13.5, max path world radius)·1.24 into min half-FOV 22.5° along",
        "  (0.10, 0.66, 0.74); 9,000 star points at R=900; belts 14,000/7,000 with",
        "  `trng` LCG seed 998244353 (`r = rMin + trng^0.85·(rMax−rMin)`, size",
        "  clamp(aSize·0.85, 1, 2.3), brightness 0.20); Saturn ring `RingGeometry(",
        "  1.28, 2.32, 256, 1)` scaled `size·1.02`, opacity 0.9, alpha strip ×",
        "  `2.6·(1.06, 1.02, 0.95)`; Sun glow `S·3.1` @0.7, corona `S·6.4` @0.44;",
        "  Earth shells ×1.012 clouds / ×1.006 shadow / ×1.035 high deck / ×1.048",
        "  atmosphere; comet markers 6.5 px, halo 15 px, ten `COMET_COLOURS` +",
        "  `COMET_SHORT` preserved verbatim in `view.comets`. Photo maps override",
        "  the procedural surfaces for Sun + 9 bodies + Moon; procedural bakes stay",
        "  in use for Pluto, Io, Europa, Ganymede, Callisto, Titan.",
        "",
        "### Prebake inventory — procedural textures baked at boot in-page",
        "",
        "The page synthesises canvas textures at boot (`boot()` lines "
        + f"{ss['source']['line_ranges']['boot'][0]}–{ss['source']['line_ranges']['boot'][1]}"
        + "): Sun via `makeSunTexture(seedOf('sun'))` at 1024×512; then one per",
        "frame for 9 planets/Pluto via `makeSurface(kind, colour, seedOf(name),",
        "640, 320, rocky)` (bump for rock/pluto/mars); 6 moons via",
        "`makeSurface('rock', colour, seedOf(name, 3), 320, 160, true)`; Earth clouds",
        "via `makeClouds(seedOf('Earth') + 5, 640, 320)`. No offline prebake PNGs",
        "are committed: these are pure deterministic functions to port into W5b",
        "Blood generators/bakers; W5b can bake at boot exactly like the web page.",
        "",
        "| Baker function | Lines | fbm calls | craters calls |",
        "| --- | --- | --- | --- |",
    ]
    for fn in ss["prebake"]["functions"]:
        fbm = "; ".join(fn["fbm_calls"]) if fn["fbm_calls"] else "—"
        cr = "; ".join(fn.get("craters_calls", [])) if fn.get("craters_calls") else "—"
        lines.append(f"| `{fn['name']}` | {fn['lines'][0]}–{fn['lines'][1]} | `{fbm}` | `{cr}` |")

    lines += [
        "",
        "Baked surfaces (seed rule `seedOf(name, salt)` = FNV-1a-style hash mod",
        "99991; verified against a Node run of the page's own function):",
        "",
        "| Surface | Kind | Seed | Size | Bump | Craters (map / bump) |",
        "| --- | --- | ---: | --- | --- | --- |",
        f"| Sun | sun | {ss['prebake']['sun']['seed']} | 1024×512 | no | — |",
    ]
    for s in ss["prebake"]["surfaces"]:
        cr = f"{s['craters_map']} / {s['craters_bump']}" if s["craters_map"] or s["craters_bump"] else "—"
        lines.append(
            f"| {s['name']} | {s['kind']} | {s['seed']} | {s['w']}×{s['h']} | "
            f"{'yes' if s['with_bump'] else 'no'} | {cr} |"
        )
    for m in ss["prebake"]["moons"]:
        lines.append(
            f"| {m['name']} (moon of {m['host']}) | rock | {m['seed']} | {m['w']}×{m['h']} | "
            f"yes | {m['craters_map']} / {m['craters_bump']} |"
        )
    c = ss["prebake"]["clouds"]
    lines.append(f"| clouds | clouds (alpha) | {c['seed']} | {c['w']}×{c['h']} | no | — |")

    lines += [
        "",
        "Photo maps loaded after the procedural bakes (`loadPhotoMaps`, lines "
        + f"{ss['source']['line_ranges']['photo_maps'][0]}–{ss['source']['line_ranges']['photo_maps'][1]}):"
        + " albedo " + ", ".join(f"`{f}`" for f in ss["prebake"]["photo_maps"]["albedo"]) + "; extras "
        + ", ".join(f"`{f}`" for f in ss["prebake"]["photo_maps"]["extras"]) + ".",
        "",
        "### Solar System W5b port notes",
        "",
        "- Ordinary maps come from `data/gpu/textures/`; the procedural surfaces are",
        "  the pure bakers above (grid noise `gridFor`/`noise2`, `fbm` with doubling",
        "  cell counts, `craters` radial-gradient splats, `makeSurface` per-kind",
        "  colour recipes: gas/ice banded + storms, earth domain-warped continents +",
        "  ice caps, venus warped bands, mars dark maria + polar caps, rock/pluto",
        "  mottling + Pluto heart, plus optional half-height bump canvases).",
        "- Rotation/orbit kinematics: JPL Standish Keplerian elements via",
        "  `orbitPosition`/`solveKepler`, `toWorld` radial log compression; comet",
        "  propagation uses `cometHelio` (elliptic/parabolic/hyperbolic branches) and",
        "  `cometOrbitPath` (open arcs capped at 260 au).",
        "- Pure Blood port plan: port `makeSurface` family + `makeClouds` +",
        "  `makeSunTexture` as deterministic RGBA generators, upload via `gpu3d`/",
        "  `imaging`, draw lit textured spheres + ring quad + additive belts +",
        "  SUN_FRAG-style emissive shader with W5b shaders; reuse comets asset.",
        "",
        "## Determinism",
        "",
        "- No timestamps, randomness, or network access in the generator.",
        "- Verified: running `python3 scripts/gen_gpu_assets.py` twice into two",
        "  scratch output directories yields byte-identical files (same sha256 for",
        "  every emitted asset and this NOTES.md).",
        "- Offline shape/parity tests live in `tests/w5_assets_tests.blood` and read",
        "  only committed files.",
        "",
        "## Regeneration",
        "",
        "From the repo root (`~/Projects/skiesabove-blood`):",
        "",
        "```sh",
        "python3 scripts/gen_gpu_assets.py",
        "```",
        "",
        "Optional flags: `--source DIR` (default",
        f"`{DEFAULT_SOURCE}`), `--out DIR` (default `data/gpu`). The generator",
        "fails loudly if counts, field shapes, source constants or NOTICE markers",
        "differ from the expectations encoded above.",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def write_if_changed(path: Path, data: bytes) -> None:
    if path.is_file() and path.read_bytes() == data:
        return
    path.write_bytes(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Wave 5 GPU data assets (textures + JSON models).")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)

    source_dir = args.source.resolve()
    out_dir = args.out.resolve()
    textures_dir = out_dir / "textures"

    try:
        require(source_dir.is_dir(), f"source directory not found: {source_dir}")
        commit = read_git_commit(source_dir)
        textures = build_textures(source_dir, out_dir)
        galaxies = build_galaxies(source_dir, commit)
        milkyway = build_milkyway(source_dir, commit)
        solar = build_solar_system(source_dir, commit)

        emitted = {
            "galaxies.json": galaxies["text"].encode("utf-8"),
            "milkyway_model.json": milkyway["text"].encode("utf-8"),
            "solar_system_model.json": solar["text"].encode("utf-8"),
        }
        emitted_hashes = {
            name: {"bytes": len(data), "sha256": sha256_hex(data)}
            for name, data in emitted.items()
        }
        source_paths = [
            "public/lib/textures/manifest.json",
            "public/views/galaxies-data.js",
            "public/views/galaxies-engine.js",
            "public/views/milky-way.html",
            "public/views/solar-system.html",
            "public/views/comets-data.js",
        ]
        source_hashes = {
            rel: sha256_hex((source_dir / rel).read_bytes()) for rel in source_paths
        }
        notes = build_notes(
            REPO_ROOT,
            source_dir,
            commit,
            textures,
            galaxies,
            milkyway,
            solar,
            source_hashes,
            emitted_hashes,
        )

        out_dir.mkdir(parents=True, exist_ok=True)
        textures_dir.mkdir(parents=True, exist_ok=True)
        wanted = set(textures["files"])
        for stale in sorted(textures_dir.iterdir()):
            if stale.is_file() and stale.name not in wanted:
                stale.unlink()
        for name, data in textures["files"].items():
            write_if_changed(textures_dir / name, data)
        for name, data in emitted.items():
            write_if_changed(out_dir / name, data)
        write_if_changed(out_dir / "NOTES.md", notes.encode("utf-8"))
    except GenError as exc:
        print(f"gen_gpu_assets: error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"gen_gpu_assets: error: {exc}", file=sys.stderr)
        return 1

    print(
        f"gen_gpu_assets: {textures['total_bytes']} texture bytes (17 images + manifest), "
        f"galaxies={galaxies['payload']['count']}, milky_counts={milkyway['payload']['counts_total']}, "
        f"planets={len(solar['payload']['planets'])}, moons={len(solar['payload']['moons'])}, "
        f"belts={len(solar['payload']['belts'])}"
    )
    print(f"gen_gpu_assets: source commit {commit}")
    for name in sorted(emitted_hashes):
        info = emitted_hashes[name]
        print(f"  {name}: {info['bytes']} bytes sha256={info['sha256']}")
    print(f"  NOTES.md: {len(notes.encode('utf-8'))} bytes sha256={sha256_hex(notes.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
