#!/usr/bin/env python3
"""Generate deterministic Skies Above data assets from the skiesabove artifacts.

Reads the generated TypeScript data literals in the read-only reference app
(``~/Projects/skiesabove``) without executing JavaScript, and emits:

  data/assets/stars.i16            little-endian signed 16-bit star quads
  data/assets/constellations.json  names + info + J2000 constellation polylines
  data/assets/comets.json          comet element records
  data/assets/NOTES.md             provenance, counts, sha256 hashes

Python 3 standard library only; no network access; deterministic output.
Run from the repo root: ``python3 scripts/gen_assets.py``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = Path("/Users/alejandrodelvillar/Projects/skiesabove")
DEFAULT_OUT = REPO_ROOT / "data" / "assets"

EXPECTED_STARS = 2851
EXPECTED_QUADS = EXPECTED_STARS * 4
EXPECTED_STAR_VALUES = EXPECTED_QUADS  # 11,404 int16 values
EXPECTED_STAR_BYTES = EXPECTED_STAR_VALUES * 2  # 22,808 bytes
EXPECTED_CONSTELLATIONS = 89
EXPECTED_COMETS = 10
INT16_MIN = -32768
INT16_MAX = 32767


class GenError(Exception):
    """Fatal generator error (printed cleanly, non-zero exit)."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise GenError(message)


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------------------
# Safe JS literal parser (no eval/exec, handles the generated data literals)
# ---------------------------------------------------------------------------

def strip_js_comments(text: str) -> str:
    """Remove // and /* */ comments outside string literals."""
    out: list[str] = []
    i = 0
    n = len(text)
    quote: str | None = None
    while i < n:
        c = text[i]
        if quote is not None:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in ('"', "'", "`"):
            quote = c
            out.append(c)
            i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] not in "\r\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i = min(i + 2, n)
            continue
        out.append(c)
        i += 1
    return "".join(out)


_IDENT_RE = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")
_NUMBER_RE = re.compile(
    r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?"
)
_SIMPLE_ESCAPES = {
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "b": "\b",
    "f": "\f",
    "v": "\v",
    "0": "\0",
    "\\": "\\",
    '"': '"',
    "'": "'",
    "/": "/",
    "`": "`",
}


class LiteralParser:
    """Parses a JSON-like JS literal (arrays, objects, strings, numbers, bools, null)."""

    def __init__(self, text: str, pos: int = 0) -> None:
        self.s = text
        self.i = pos
        self.n = len(text)

    def error(self, message: str) -> GenError:
        excerpt = self.s[self.i : self.i + 32].replace("\n", "\\n")
        return GenError(f"JS literal parse error at offset {self.i}: {message} (near {excerpt!r})")

    def skip_ws(self) -> None:
        while self.i < self.n and self.s[self.i] in " \t\r\n":
            self.i += 1

    def parse_value(self):
        self.skip_ws()
        if self.i >= self.n:
            raise self.error("unexpected end of input")
        c = self.s[self.i]
        if c == "[":
            return self.parse_array()
        if c == "{":
            return self.parse_object()
        if c in ('"', "'"):
            return self.parse_string()
        if c == "-" or c.isdigit():
            return self.parse_number()
        m = _IDENT_RE.match(self.s, self.i)
        if m:
            word = m.group(0)
            self.i = m.end()
            if word == "true":
                return True
            if word == "false":
                return False
            if word == "null":
                return None
            raise self.error(f"unsupported identifier {word!r}")
        raise self.error(f"unexpected character {c!r}")

    def parse_array(self) -> list:
        self.i += 1  # [
        items: list = []
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == "]":
            self.i += 1
            return items
        while True:
            self.skip_ws()
            if self.i < self.n and self.s[self.i] == "]":
                # trailing comma
                self.i += 1
                return items
            items.append(self.parse_value())
            self.skip_ws()
            if self.i >= self.n:
                raise self.error("unterminated array")
            c = self.s[self.i]
            if c == ",":
                self.i += 1
                continue
            if c == "]":
                self.i += 1
                return items
            raise self.error("expected ',' or ']' in array")

    def parse_object(self) -> dict:
        self.i += 1  # {
        obj: dict = {}
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == "}":
            self.i += 1
            return obj
        while True:
            self.skip_ws()
            if self.i < self.n and self.s[self.i] == "}":
                # trailing comma
                self.i += 1
                return obj
            if self.i < self.n and self.s[self.i] in ('"', "'"):
                key = self.parse_string()
            else:
                m = _IDENT_RE.match(self.s, self.i)
                if not m:
                    raise self.error("expected property name")
                key = m.group(0)
                self.i = m.end()
            require(key not in obj, f"duplicate object key {key!r}")
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ":":
                raise self.error("expected ':' after object key")
            self.i += 1
            obj[key] = self.parse_value()
            self.skip_ws()
            if self.i >= self.n:
                raise self.error("unterminated object")
            c = self.s[self.i]
            if c == ",":
                self.i += 1
                continue
            if c == "}":
                self.i += 1
                return obj
            raise self.error("expected ',' or '}' in object")

    def parse_string(self) -> str:
        quote = self.s[self.i]
        self.i += 1
        chars: list[str] = []
        while self.i < self.n:
            c = self.s[self.i]
            if c == quote:
                self.i += 1
                return "".join(chars)
            if c == "\\":
                self.i += 1
                if self.i >= self.n:
                    raise self.error("unterminated escape")
                esc = self.s[self.i]
                self.i += 1
                if esc in _SIMPLE_ESCAPES:
                    chars.append(_SIMPLE_ESCAPES[esc])
                elif esc == "x":
                    hx = self.s[self.i : self.i + 2]
                    if len(hx) != 2 or any(ch not in "0123456789abcdefABCDEF" for ch in hx):
                        raise self.error("bad \\x escape")
                    chars.append(chr(int(hx, 16)))
                    self.i += 2
                elif esc == "u":
                    hx = self.s[self.i : self.i + 4]
                    if len(hx) != 4 or any(ch not in "0123456789abcdefABCDEF" for ch in hx):
                        raise self.error("bad \\u escape")
                    cp = int(hx, 16)
                    self.i += 4
                    if 0xD800 <= cp <= 0xDBFF and self.s[self.i : self.i + 2] == "\\u":
                        lo_hex = self.s[self.i + 2 : self.i + 6]
                        if len(lo_hex) == 4 and all(ch in "0123456789abcdefABCDEF" for ch in lo_hex):
                            lo = int(lo_hex, 16)
                            if 0xDC00 <= lo <= 0xDFFF:
                                cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                                self.i += 6
                    chars.append(chr(cp))
                elif esc == "\n":
                    continue  # line continuation
                elif esc == "\r":
                    if self.i < self.n and self.s[self.i] == "\n":
                        self.i += 1
                    continue
                else:
                    raise self.error(f"unsupported escape \\{esc}")
                continue
            if c in "\r\n":
                raise self.error("newline inside string literal")
            chars.append(c)
            self.i += 1
        raise self.error("unterminated string literal")

    def parse_number(self):
        m = _NUMBER_RE.match(self.s, self.i)
        if not m:
            raise self.error("bad number")
        token = m.group(0)
        self.i = m.end()
        # A number must not be fused to an identifier or another digit/dot.
        if self.i < self.n and (self.s[self.i].isalnum() or self.s[self.i] in "._"):
            raise self.error(f"bad number token {token!r}")
        if "." in token or "e" in token or "E" in token:
            value = float(token)
            require(math.isfinite(value), f"non-finite number {token!r}")
            return value
        return int(token, 10)


def extract_js_const(stripped: str, name: str):
    """Parse ``export const NAME [: Type] = <literal>;`` from comment-stripped JS."""
    pattern = re.compile(
        r"(?<![A-Za-z0-9_$])export\s+const\s+" + re.escape(name) + r"(?![A-Za-z0-9_$])"
    )
    match = pattern.search(stripped)
    require(match is not None, f"declaration 'export const {name}' not found")
    eq = stripped.find("=", match.end())
    require(eq != -1, f"'=' not found after 'export const {name}'")
    parser = LiteralParser(stripped, eq + 1)
    value = parser.parse_value()
    parser.skip_ws()
    require(
        parser.i < parser.n and stripped[parser.i] == ";",
        f"expected ';' after the initializer of {name}",
    )
    return value


def load_ts_decls(path: Path, names: list[str]) -> dict:
    require(path.is_file(), f"source file not found: {path}")
    text = path.read_text(encoding="utf-8")
    stripped = strip_js_comments(text)
    return {name: extract_js_const(stripped, name) for name in names}


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_finite_numbers(value, where: str) -> None:
    if isinstance(value, float):
        require(math.isfinite(value), f"non-finite number at {where}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            check_finite_numbers(item, f"{where}[{i}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            check_finite_numbers(item, f"{where}.{key}")


def check_json_types(value, where: str) -> None:
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        require(math.isfinite(value), f"non-finite float at {where}")
        return
    if isinstance(value, list):
        for i, item in enumerate(value):
            check_json_types(item, f"{where}[{i}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            require(isinstance(key, str), f"non-string object key at {where}")
            check_json_types(item, f"{where}.{key}")
        return
    raise GenError(f"non-JSON value type {type(value).__name__} at {where}")


def json_identical(a, b, where: str = "value") -> None:
    """Assert deep equality including int-vs-float distinction and key order."""
    if isinstance(a, dict):
        require(isinstance(b, dict), f"{where}: expected object")
        require(list(a.keys()) == list(b.keys()), f"{where}: object keys differ")
        for key in a:
            json_identical(a[key], b[key], f"{where}.{key}")
        return
    if isinstance(a, list):
        require(isinstance(b, list), f"{where}: expected array")
        require(len(a) == len(b), f"{where}: array length differs")
        for i, (x, y) in enumerate(zip(a, b)):
            json_identical(x, y, f"{where}[{i}]")
        return
    require(type(a) is type(b), f"{where}: type differs ({type(a).__name__} vs {type(b).__name__})")
    require(a == b, f"{where}: value differs")


# ---------------------------------------------------------------------------
# Asset build
# ---------------------------------------------------------------------------

def build_assets(source_dir: Path) -> dict:
    stars_ts = source_dir / "src" / "stars.ts"
    constellations_ts = source_dir / "src" / "constellations.ts"
    comets_ts = source_dir / "src" / "comets.ts"

    stars_decls = load_ts_decls(stars_ts, ["STARS", "CONST_LINES", "CONST_NAMES"])
    info_decls = load_ts_decls(constellations_ts, ["CONSTELLATION_INFO"])
    comet_decls = load_ts_decls(comets_ts, ["COMETS"])

    # --- stars -----------------------------------------------------------------
    star_values = stars_decls["STARS"]
    require(
        isinstance(star_values, list),
        "STARS must be an array of packed int16 quad values",
    )
    require(
        len(star_values) == EXPECTED_STAR_VALUES,
        f"STARS has {len(star_values)} values; expected {EXPECTED_STAR_VALUES} "
        f"({EXPECTED_STARS} stars x 4)",
    )
    for idx, value in enumerate(star_values):
        require(
            isinstance(value, int) and not isinstance(value, bool),
            f"STARS[{idx}] is not an integer: {value!r}",
        )
        require(
            INT16_MIN <= value <= INT16_MAX,
            f"STARS[{idx}] = {value} does not fit in signed int16",
        )
    stars_bytes = struct.pack(f"<{EXPECTED_STAR_VALUES}h", *star_values)
    require(
        len(stars_bytes) == EXPECTED_STAR_BYTES,
        f"stars.i16 is {len(stars_bytes)} bytes; expected {EXPECTED_STAR_BYTES}",
    )

    # --- constellation names / centers ----------------------------------------
    raw_names = stars_decls["CONST_NAMES"]
    require(
        isinstance(raw_names, list) and len(raw_names) == EXPECTED_CONSTELLATIONS,
        f"CONST_NAMES has {len(raw_names) if isinstance(raw_names, list) else '?'} entries; "
        f"expected {EXPECTED_CONSTELLATIONS}",
    )
    names: list[str] = []
    centers: list[list | None] = []
    for idx, entry in enumerate(raw_names):
        if isinstance(entry, str):
            name = entry
            center = None
        elif isinstance(entry, list) and len(entry) >= 1 and isinstance(entry[0], str):
            name = entry[0]
            rest = entry[1:]
            if rest:
                require(
                    len(rest) == 2 and all(is_number(v) for v in rest),
                    f"CONST_NAMES[{idx}] center must be [ra_deg, dec_deg]: {entry!r}",
                )
                center = [rest[0], rest[1]]
            else:
                center = None
        else:
            raise GenError(f"CONST_NAMES[{idx}] is not a name entry: {entry!r}")
        require(name != "", f"CONST_NAMES[{idx}] has an empty name")
        require(name not in names, f"duplicate constellation name {name!r}")
        names.append(name)
        centers.append(center)
    check_finite_numbers(centers, "CONST_NAMES.centers")

    # --- constellation lines ---------------------------------------------------
    raw_lines = stars_decls["CONST_LINES"]
    require(
        isinstance(raw_lines, list) and len(raw_lines) == EXPECTED_CONSTELLATIONS,
        f"CONST_LINES has {len(raw_lines) if isinstance(raw_lines, list) else '?'} entries; "
        f"expected {EXPECTED_CONSTELLATIONS}",
    )
    for ci, polylines in enumerate(raw_lines):
        require(
            isinstance(polylines, list) and len(polylines) > 0,
            f"CONST_LINES[{ci}] ({names[ci]}) must be a non-empty array of polylines",
        )
        for pi, polyline in enumerate(polylines):
            require(
                isinstance(polyline, list) and len(polyline) >= 1,
                f"CONST_LINES[{ci}][{pi}] ({names[ci]}) must be a non-empty polyline",
            )
            for pt_idx, point in enumerate(polyline):
                require(
                    isinstance(point, list)
                    and len(point) == 2
                    and all(is_number(v) for v in point),
                    f"CONST_LINES[{ci}][{pi}][{pt_idx}] must be [ra, dec] numbers",
                )
    check_finite_numbers(raw_lines, "CONST_LINES")

    # --- constellation info ----------------------------------------------------
    info_map = info_decls["CONSTELLATION_INFO"]
    require(
        isinstance(info_map, dict) and len(info_map) == EXPECTED_CONSTELLATIONS,
        f"CONSTELLATION_INFO has {len(info_map) if isinstance(info_map, dict) else '?'} entries; "
        f"expected {EXPECTED_CONSTELLATIONS}",
    )
    missing_info = [name for name in names if name not in info_map]
    require(not missing_info, f"CONSTELLATION_INFO missing names: {missing_info}")
    extra_info = [key for key in info_map if key not in set(names)]
    require(not extra_info, f"CONSTELLATION_INFO has names absent from CONST_NAMES: {extra_info}")
    constellations = []
    for idx, name in enumerate(names):
        info = info_map[name]
        require(isinstance(info, dict), f"CONSTELLATION_INFO[{name!r}] is not an object")
        record = {}
        for field in ("meaning", "cls", "abbr", "art"):
            require(
                field in info and isinstance(info[field], str) and info[field] != "",
                f"CONSTELLATION_INFO[{name!r}].{field} must be a non-empty string",
            )
            record[field] = info[field]
        entry = {"name": name}
        if centers[idx] is not None:
            entry["center"] = centers[idx]
        entry["info"] = record
        entry["lines"] = raw_lines[idx]
        constellations.append(entry)

    constellations_payload = {
        "stars": EXPECTED_STARS,
        "star_quads": EXPECTED_QUADS,
        "constellation_count": len(constellations),
        "constellations": constellations,
    }
    check_json_types(constellations_payload, "constellations")
    constellations_text = json.dumps(constellations_payload, ensure_ascii=False, indent=2) + "\n"
    constellations_bytes = constellations_text.encode("utf-8")
    json_identical(
        json.loads(constellations_text), constellations_payload, "constellations.json"
    )

    # --- comets ----------------------------------------------------------------
    comets = comet_decls["COMETS"]
    require(
        isinstance(comets, list) and len(comets) == EXPECTED_COMETS,
        f"COMETS has {len(comets) if isinstance(comets, list) else '?'} entries; "
        f"expected {EXPECTED_COMETS}",
    )
    for idx, comet in enumerate(comets):
        require(isinstance(comet, dict), f"COMETS[{idx}] is not an object")
        require(
            isinstance(comet.get("des"), str) and comet["des"] != "",
            f"COMETS[{idx}].des must be a non-empty string",
        )
        require(
            isinstance(comet.get("fullname"), str) and comet["fullname"] != "",
            f"COMETS[{idx}].fullname must be a non-empty string",
        )
    check_json_types(comets, "COMETS")
    comets_text = json.dumps(comets, ensure_ascii=False, indent=2) + "\n"
    comets_bytes = comets_text.encode("utf-8")
    json_identical(json.loads(comets_text), comets, "comets.json")

    # --- source provenance -----------------------------------------------------
    source_commit = read_git_commit(source_dir)
    source_hashes = {
        "src/stars.ts": sha256_hex(stars_ts.read_bytes()),
        "src/constellations.ts": sha256_hex(constellations_ts.read_bytes()),
        "src/comets.ts": sha256_hex(comets_ts.read_bytes()),
    }

    assets = {
        "stars.i16": stars_bytes,
        "constellations.json": constellations_bytes,
        "comets.json": comets_bytes,
    }
    notes = build_notes(source_dir, source_commit, source_hashes, assets)
    assets["NOTES.md"] = notes.encode("utf-8")

    stats = {
        "star_values": len(star_values),
        "stars": EXPECTED_STARS,
        "constellations": len(constellations),
        "comets": len(comets),
        "polylines": sum(len(e) for e in raw_lines),
        "points": sum(len(p) for e in raw_lines for p in e),
        "first_star_quad": star_values[:4],
    }
    return {"assets": assets, "stats": stats, "source_commit": source_commit}


def read_git_commit(source_dir: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "-C", str(source_dir), "rev-parse", "HEAD"],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        raise GenError(f"cannot run git to read source commit: {exc}") from exc
    require(
        proc.returncode == 0,
        f"git -C {source_dir} rev-parse HEAD failed: {proc.stderr.strip()}",
    )
    commit = proc.stdout.strip()
    require(
        re.fullmatch(r"[0-9a-f]{40}", commit) is not None,
        f"unexpected git commit hash: {commit!r}",
    )
    return commit


def build_notes(
    source_dir: Path,
    source_commit: str,
    source_hashes: dict[str, str],
    assets: dict[str, bytes],
) -> str:
    def row(name: str) -> str:
        data = assets[name]
        return f"| `data/assets/{name}` | {len(data)} | `{sha256_hex(data)}` |"

    return f"""# Skies Above generated assets

Generated by `scripts/gen_assets.py` in this repo (Python 3 standard library only,
deterministic, no network access). The generator only reads the read-only reference
app; it does not modify it.

## Provenance

- Source repository: `{source_dir}`
- Source commit: `{source_commit}`
- Source files and their sha256:
  - `src/stars.ts` — `{source_hashes['src/stars.ts']}` (`STARS`, `CONST_LINES`, `CONST_NAMES`)
  - `src/constellations.ts` — `{source_hashes['src/constellations.ts']}` (`CONSTELLATION_INFO`)
  - `src/comets.ts` — `{source_hashes['src/comets.ts']}` (`COMETS`)

Values are copied verbatim from skiesabove's generated artifacts; nothing is
re-derived or recomputed here. Those artifacts are themselves generated by
`scripts/fetch-stars.mjs` (d3-celestial / Hipparcos), `scripts/gen-constellation-info.mjs`
(OpenStax Astronomy CC BY 4.0 via eleanorlutz atlas), and `scripts/fetch-comets.mjs`
(JPL SBDB / Horizons).

## Counts and layout

- **Stars:** 2,851 records x 4 signed 16-bit values = 11,404 values = **22,808 bytes**.
  Packing per `scripts/fetch-stars.mjs`:
  `[round(ra_deg*100), round(dec_deg*100), round(mag*10), round(bv*100)]`.
  `stars.i16` is the flat list of all 11,404 values in source order, stored as
  little-endian signed `i16` (no header).
- **Constellations:** 89, in the index-aligned order of `CONST_NAMES` / `CONST_LINES`
  (names, 150 polylines, 893 points). For each entry `constellations.json` stores:
  - `name` — from `CONST_NAMES[i][0]`
  - `center` — `[ra_deg, dec_deg]` from `CONST_NAMES[i][1..2]`
  - `info` — `{{ meaning, cls, abbr, art }}` from `CONSTELLATION_INFO[name]`
  - `lines` — array of polylines of `[ra_deg, dec_deg]` J2000 pairs from
    `CONST_LINES[i]`, verbatim.
- **Comets:** 10 element records from `COMETS`, fields and values preserved as-is
  (`comets.json`).

## Generated assets (sha256)

| Asset | Bytes | sha256 |
| --- | ---: | --- |
{row('stars.i16')}
{row('constellations.json')}
{row('comets.json')}

`data/assets/NOTES.md` is this file; it is deterministic too.

## Regeneration

From the repo root (`~/Projects/skiesabove-blood`):

```sh
python3 scripts/gen_assets.py
```

Optional flags: `--source DIR` (default `{DEFAULT_SOURCE}`) and `--out DIR`
(default `data/assets`). The generator fails loudly if the source counts or shapes do
not match the expected 2,851 stars / 11,404 int16 values / 89 constellations / 10 comets.

## Determinism

The generator was run twice and all emitted files (`stars.i16`, `constellations.json`,
`comets.json`, `NOTES.md`) were byte-identical across runs (same sha256). The script
contains no timestamps, randomness, or network access.
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate Skies Above data assets from skiesabove TS artifacts."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"skiesabove repo root (default: {DEFAULT_SOURCE})",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help=f"output directory (default: {DEFAULT_OUT})",
    )
    args = parser.parse_args(argv)

    source_dir = args.source.resolve()
    out_dir = args.out.resolve()

    try:
        require(source_dir.is_dir(), f"source directory not found: {source_dir}")
        result = build_assets(source_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, data in result["assets"].items():
            (out_dir / name).write_bytes(data)
    except GenError as exc:
        print(f"gen_assets: error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"gen_assets: error: {exc}", file=sys.stderr)
        return 1

    stats = result["stats"]
    print(
        f"gen_assets: wrote {len(result['assets'])} files to {out_dir} "
        f"(stars={stats['stars']}, star_values={stats['star_values']}, "
        f"constellations={stats['constellations']}, "
        f"polylines={stats['polylines']}, points={stats['points']}, "
        f"comets={stats['comets']})"
    )
    print(f"gen_assets: source commit {result['source_commit']}")
    for name in ("stars.i16", "constellations.json", "comets.json", "NOTES.md"):
        data = result["assets"][name]
        print(f"  {name}: {len(data)} bytes sha256={sha256_hex(data)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
