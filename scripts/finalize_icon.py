#!/usr/bin/env python3
"""Finalize an AI-generated square icon (e.g. qwen-image-3.0-pro) into the
Skies Above macOS app icon.

The generator may bake opaque white outside a rounded tile; this script:
  1. detects near-white corner regions and inpaints them from neighbouring
     artwork (deterministic diffusion inpainting, art pixels never modified),
  2. scales the full-bleed art onto the macOS icon grid (824 px shape inside a
     1024 px canvas, continuous-corner superellipse mask, transparent outside),
  3. writes packaging/AppIcon-1024.png, packaging/AppIcon.icns and the
     preview / size contact sheets.

Usage: python3 scripts/finalize_icon.py [raw.png]
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packaging"
CANVAS = 1024
BODY = 824  # macOS squircle body (Apple grid: 824 inside 1024)
P = 5.0     # superellipse exponent


def squircle_mask(n: int = CANVAS, body: int = BODY, p: float = P, ss: int = 4) -> np.ndarray:
    m = n * ss
    yy, xx = np.mgrid[0:m, 0:m].astype(np.float32)
    c = (m - 1) / 2.0
    half = (body * ss) / 2.0
    u = (xx - c) / half
    v = (yy - c) / half
    r = (np.abs(u) ** p + np.abs(v) ** p) ** (1.0 / p)
    a = np.clip((1.0 - r) * (half / (1.2 * ss)) + 0.5, 0.0, 1.0)
    a_img = Image.fromarray((a * 255).astype(np.uint8))
    return np.asarray(a_img.resize((n, n), Image.LANCZOS), dtype=np.float32) / 255.0


def inpaint_white(arr: np.ndarray, thresh: int = 244, iters: int = 600) -> np.ndarray:
    """Replace near-white (baked corner) pixels with diffused neighbours."""
    a = arr.astype(np.float32).copy()
    white = (a[..., 0] >= thresh) & (a[..., 1] >= thresh) & (a[..., 2] >= thresh)
    # Only treat large connected white areas as outside; keep tiny bright stars.
    # Corner regions: flood restrict to pixels connected to image corners via white.
    from collections import deque

    h, w = white.shape
    outside = np.zeros_like(white)
    # Also include pixels close to pure white with a light neighbour (antialias fringe)
    near = (a.min(axis=-1) >= 225) & (a.max(axis=-1) - a.min(axis=-1) <= 14)
    seed = white & (a.min(axis=-1) >= 248)
    dq = deque()
    for sy, sx in [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)]:
        if seed[sy, sx]:
            dq.append((sy, sx))
            outside[sy, sx] = True
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not outside[ny, nx] and (white[ny, nx] or near[ny, nx]):
                outside[ny, nx] = True
                dq.append((ny, nx))
    if not outside.any():
        return arr.copy()
    # grow a 2px margin around outside to remove white fringe
    grow = outside.copy()
    for _ in range(3):
        g = grow.copy()
        g[1:, :] |= grow[:-1, :]
        g[:-1, :] |= grow[1:, :]
        g[:, 1:] |= grow[:, :-1]
        g[:, :-1] |= grow[:, 1:]
        grow = g
    mask = grow
    # init masked pixels with nearest-inside average (diffusion)
    known = ~mask
    filled = a.copy()
    filled[mask] = 0.0
    wsum = known.astype(np.float32)
    # multi-step neighbor diffusion
    cur = filled
    avail = known.astype(np.float32)
    for _ in range(iters):
        acc = np.zeros_like(cur)
        cnt = np.zeros_like(avail)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            shifted = np.zeros_like(cur)
            sh_a = np.zeros_like(avail)
            ys = slice(max(dy, 0), h + min(dy, 0))
            yt = slice(max(-dy, 0), h + min(-dy, 0))
            xs = slice(max(dx, 0), w + min(dx, 0))
            xt = slice(max(-dx, 0), w + min(-dx, 0))
            shifted[yt, xt] = cur[ys, xs]
            sh_a[yt, xt] = avail[ys, xs]
            acc += shifted * sh_a[..., None]
            cnt += sh_a
        upd = mask & (cnt > 0)
        if not upd.any():
            break
        cur[upd] = acc[upd] / cnt[upd][:, None]
        avail = np.where(upd, 1.0, avail).astype(np.float32)
    return np.clip(cur, 0, 255).astype(np.uint8)


def main():
    raw_path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "qwen_icon_raw.png"
    raw = Image.open(raw_path).convert("RGB")
    if raw.size != (CANVAS, CANVAS):
        side = min(raw.size)
        raw = raw.crop(((raw.width - side) // 2, (raw.height - side) // 2,
                        (raw.width + side) // 2, (raw.height + side) // 2))
        raw = raw.resize((CANVAS, CANVAS), Image.LANCZOS)

    arr = np.asarray(raw)
    cleaned = inpaint_white(arr, iters=700)
    white_after = ((cleaned[..., 0] >= 250) & (cleaned[..., 1] >= 250) & (cleaned[..., 2] >= 250)).sum()
    print("inpainted corner pixels:", int(((arr[..., 0] >= 244) & (arr[..., 1] >= 244) & (arr[..., 2] >= 244)).sum() - (cleaned.min(axis=-1) >= 244).sum()), "white remaining:", int(white_after))
    Image.fromarray(cleaned).save(OUT / "qwen_icon_clean.png")

    # scale full-bleed art slightly overscanned into the squircle body so no
    # baked-corner residue can sit inside the mask
    scale = 1.06
    body_px = int(round(BODY * scale))
    art = Image.fromarray(cleaned).resize((body_px, body_px), Image.LANCZOS)
    canvas = Image.new("RGB", (CANVAS, CANVAS), (0, 0, 0))
    off = (CANVAS - body_px) // 2
    canvas.paste(art, (off, off))

    mask = squircle_mask()
    rgba = np.dstack([np.asarray(canvas, dtype=np.float32), mask[..., None] * 255.0])
    icon = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")
    icon.save(OUT / "AppIcon-1024.png")
    print("wrote", OUT / "AppIcon-1024.png")

    # sanity: no near-white inside the mask
    inside = mask > 0.98
    inc = np.asarray(canvas)[inside]
    nwhite = ((inc[:, 0] >= 248) & (inc[:, 1] >= 248) & (inc[:, 2] >= 248)).sum()
    print("near-white pixels inside squircle:", int(nwhite))

    iconset = OUT / "AppIcon.iconset"
    iconset.mkdir(exist_ok=True)
    for name, px in [
        ("icon_16x16.png", 16), ("icon_16x16@2x.png", 32),
        ("icon_32x32.png", 32), ("icon_32x32@2x.png", 64),
        ("icon_128x128.png", 128), ("icon_128x128@2x.png", 256),
        ("icon_256x256.png", 256), ("icon_256x256@2x.png", 512),
        ("icon_512x512.png", 512), ("icon_512x512@2x.png", 1024),
    ]:
        icon.resize((px, px), Image.LANCZOS).save(iconset / name)
    icns = OUT / "AppIcon.icns"
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(icns)], check=True)
    print("wrote", icns, icns.stat().st_size, "bytes")

    prev = Image.new("RGB", (1024, 512), (236, 238, 242))
    light = icon.resize((460, 460), Image.LANCZOS)
    prev.paste(light, (26, 26), light)
    dark_bg = Image.new("RGB", (512, 512), (32, 34, 42))
    prev.paste(dark_bg, (512, 0))
    prev.paste(icon.resize((460, 460), Image.LANCZOS), (512 + 26, 26), icon.resize((460, 460), Image.LANCZOS))
    prev.save(OUT / "icon_preview.png")

    sheet = Image.new("RGB", (16 + 32 + 64 + 128 + 256 + 5 * 24 + 16, 300), (236, 238, 242))
    x = 16
    for px in (16, 32, 64, 128, 256):
        im = icon.resize((px, px), Image.LANCZOS)
        sheet.paste(im, (x, 22), im)
        x += px + 24
    sheet.save(OUT / "icon_sizes.png")
    print("ok")


if __name__ == "__main__":
    main()
