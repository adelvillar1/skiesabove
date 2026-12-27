#!/usr/bin/env python3
"""Generate the Skies Above app icon (macOS squircle).

Outputs:
  packaging/AppIcon-1024.png     master 1024x1024 icon (transparent outside squircle)
  packaging/AppIcon.icns         macOS icon bundle (via iconutil)
  packaging/icon_preview.png     large preview on light/dark backdrops
  packaging/icon_sizes.png       contact sheet 16/32/64/128/256 for readability checks
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "packaging"
S = 4096  # 4x supersample


def squircle_mask(n: int, margin_frac: float = 0.095, p: float = 5.0) -> np.ndarray:
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2.0
    half = c * (1.0 - 2.0 * margin_frac)
    u = (xx - c) / half
    v = (yy - c) / half
    r = (np.abs(u) ** p + np.abs(v) ** p) ** (1.0 / p)
    aa = 1.7 / (n / 1024.0)
    return np.clip((1.0 - r) * (half / (aa * n * 0.5) * 0.5) + 0.5, 0.0, 1.0)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def build_master(n: int = S) -> Image.Image:
    rng = np.random.default_rng(20260621)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    t = yy / (n - 1.0)

    # --- sky gradient: zenith navy -> indigo -> teal -> warm horizon glow
    stops = [
        (0.00, (8, 12, 38)),
        (0.24, (16, 26, 74)),
        (0.46, (30, 54, 118)),
        (0.62, (66, 96, 152)),
        (0.715, (146, 122, 150)),
        (0.775, (240, 150, 116)),
        (0.815, (255, 196, 140)),
        (0.865, (255, 222, 178)),
        (0.92, (236, 150, 110)),
        (1.00, (24, 22, 40)),
    ]
    sky = np.zeros((n, n, 3), dtype=np.float32)
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        m = (t >= t0) & (t <= t1)
        if not m.any():
            continue
        k = ((t - t0) / max(t1 - t0, 1e-6))[..., None]
        k = k * k * (3.0 - 2.0 * k)
        seg = np.array(c0, dtype=np.float32) * (1 - k) + np.array(c1, dtype=np.float32) * k
        sky[m] = seg[m]
    # gentle vertical-only vignette toward the edges
    vx = (xx - n * 0.5) / (n * 0.5)
    vig = 1.0 - 0.16 * np.clip(np.abs(vx) ** 2.4, 0, 1)
    sky *= vig[..., None]

    # --- Milky Way: soft diagonal band from lower-left to upper-right, low noise
    noise = rng.normal(0.0, 1.0, (n // 64, n // 64)).astype(np.float32)
    nimg = Image.fromarray(((noise * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
    nz = np.asarray(nimg, dtype=np.float32) / 255.0
    ang = math.radians(-34)
    dx = xx - n * 0.52
    dy = yy - n * 0.40
    d = dx * math.cos(ang) + dy * math.sin(ang)
    along = -dx * math.sin(ang) + dy * math.cos(ang)
    band = np.exp(-(d / (n * 0.070)) ** 2) * (0.35 + 0.65 * np.exp(-(along / (n * 0.40)) ** 2))
    band *= 0.72 + 0.55 * (nz - 0.5)
    lane = np.exp(-((d + n * 0.016) / (n * 0.020)) ** 2) * np.exp(-(along / (n * 0.30)) ** 2)
    band = band * (1.0 - 0.5 * lane)
    mw = np.stack([band * 96.0, band * 104.0, band * 150.0], axis=-1).astype(np.float32)
    sky = np.clip(sky + mw, 0, 255)

    # --- stars: modest count, small, no clipped edge stars
    star = Image.new("L", (n, n), 0)
    sd = ImageDraw.Draw(star)
    u = n / 1024.0
    cx = cy = n / 2.0
    inner_r = n * 0.40
    placed = 0
    while placed < 130:
        sx = rng.uniform(0.13, 0.87) * n
        sy = rng.uniform(0.10, 0.70) * n
        if (sx - cx) ** 2 + (sy - cy) ** 2 > inner_r ** 2 * 1.02:
            continue
        # fade toward horizon
        hfade = float(np.clip((0.70 - sy / n) / 0.18, 0.0, 1.0))
        if rng.uniform() > 0.15 + 0.85 * hfade:
            continue
        r = float(rng.choice([1.0, 1.4, 1.9, 2.6, 3.4], p=[0.36, 0.30, 0.20, 0.10, 0.04])) * u
        b = float(rng.uniform(0.45, 1.0))
        sd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=int(255 * b))
        placed += 1
    stars = np.asarray(star, dtype=np.float32)[..., None]
    glow = np.asarray(star.filter(ImageFilter.GaussianBlur(radius=5.5 * u)), dtype=np.float32)[..., None]
    sky = np.clip(sky + stars * 0.92 + glow * 0.55, 0, 255)

    # --- hero four-point sparkle, clean (single layer, no extra blob)
    hx, hy = n * 0.700, n * 0.235
    spark = Image.new("L", (n, n), 0)
    pd = ImageDraw.Draw(spark)
    arm = n * 0.070
    wdt = n * 0.0075
    pd.polygon([(hx - arm, hy), (hx, hy - wdt), (hx + arm, hy), (hx, hy + wdt)], fill=230)
    pd.polygon([(hx, hy - arm * 0.82), (hx - wdt, hy), (hx, hy + arm * 0.82), (hx + wdt, hy)], fill=230)
    pd.ellipse([hx - n * 0.011, hy - n * 0.011, hx + n * 0.011, hy + n * 0.011], fill=255)
    sp = np.asarray(spark.filter(ImageFilter.GaussianBlur(radius=1.1 * u)), dtype=np.float32)[..., None] / 255.0
    spg = np.asarray(spark.filter(ImageFilter.GaussianBlur(radius=14.0 * u)), dtype=np.float32)[..., None] / 255.0
    sky = np.clip(sky + sp * np.array([255, 250, 235]) * 0.85 + spg * np.array([255, 236, 205]) * 0.7, 0, 255)

    # --- simplified mountain ridges (two-tone, no same-tone overlap with foreground)
    def ridge_mask(base, amp, seed, waves=4):
        rr = np.random.default_rng(seed)
        xs = np.linspace(0.0, 1.0, 64)
        prof = np.zeros_like(xs)
        for k in range(1, waves + 1):
            prof += (1.0 / (k ** 1.15)) * np.sin(2 * math.pi * k * xs * (0.85 + 0.35 * rr.uniform()) + rr.uniform(0, 6.28))
        prof = prof - prof.min()
        prof = prof / max(prof.max(), 1e-6)
        colh = np.interp(np.linspace(0, 1, n), xs, (base - prof * amp)) * n
        edge = yy - colh[None, :]
        return np.clip(edge + 0.8, 0.0, 1.0)

    m_far = ridge_mask(0.790, 0.085, 11, 3)
    c_far = np.array((50, 58, 100), dtype=np.float32)
    sky = sky * (1 - m_far[..., None]) + c_far * m_far[..., None]
    m_mid = ridge_mask(0.845, 0.070, 23, 3)
    c_mid = np.array((28, 34, 66), dtype=np.float32)
    sky = sky * (1 - m_mid[..., None]) + c_mid * m_mid[..., None]

    # --- foreground hill: dark near-black, crest around y ~0.855 so figures fit inside
    xs = np.linspace(0.0, 1.0, n)
    crest = 0.900 - 0.035 * np.clip((xs - 0.18) / 0.82, 0, 1) ** 1.2 - 0.010 * np.sin(xs * 5.5 + 0.6)
    fg_h = crest * n
    fg_m = np.clip((yy - fg_h[None, :]) + 1.0, 0.0, 1.0)
    c_fg = np.array((7, 9, 20), dtype=np.float32)
    sky = sky * (1 - fg_m[..., None]) + c_fg * fg_m[..., None]

    # --- warm rim glow behind the observer cluster so the silhouette separates
    warm_spot = np.exp(-(((xx - n * 0.56) / (n * 0.16)) ** 2 + ((yy - n * 0.80) / (n * 0.085)) ** 2))
    sky = np.clip(sky + warm_spot[..., None] * np.array([70, 44, 16], dtype=np.float32) * 0.35, 0, 255)

    # --- observer + telescope silhouette: large, on the crest, fully inside
    sil = Image.new("L", (n, n), 0)
    d2 = ImageDraw.Draw(sil)

    def crest_y(frac):
        i = int(np.clip(frac, 0, 1) * (n - 1))
        return float(fg_h[i])

    # census: telescope centred ~0.63, observer left of it ~0.48
    tx, ty = n * 0.645, crest_y(0.645) + 4 * u

    def U(v):
        return v * u * 1.72  # figure design scale (1.72x the original draft)

    # tripod
    for dx in (-46, 46):
        d2.line([(tx + 3 * U(1), ty - U(150)), (tx + dx * u * 1.72 * 0.72, ty + U(1))], fill=255, width=int(12 * u))
    d2.line([(tx + 3 * U(1), ty - U(150)), (tx + 3 * U(1), ty + U(0.5))], fill=255, width=int(10 * u))
    # mount head
    d2.rectangle([tx - U(22), ty - U(176), tx + U(30), ty - U(146)], fill=255)
    # tube tilted up-right ~35°
    tube_len, tube_w = U(196), U(44)
    ang = math.radians(-35)
    cxx, cyy = tx + U(6), ty - U(196)
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = -sa, ca
    half = tube_len / 2
    quad = [
        (cxx - ca * half - px * tube_w / 2, cyy - sa * half - py * tube_w / 2),
        (cxx + ca * half - px * tube_w / 2, cyy + sa * half - py * tube_w / 2),
        (cxx + ca * half + px * tube_w / 2, cyy + sa * half + py * tube_w / 2),
        (cxx - ca * half + px * tube_w / 2, cyy - sa * half + py * tube_w / 2),
    ]
    d2.polygon(quad, fill=255)
    # eyepiece
    ex, ey = cxx - ca * half, cyy - sa * half
    d2.ellipse([ex - U(16), ey - U(16), ex + U(16), ey + U(16)], fill=255)
    # finder scope (small tube on top)
    fx, fy = cxx + U(18), cyy - U(26)
    fl = U(70)
    fw = U(14)
    fq = [
        (fx - ca * fl / 2 - px * fw / 2, fy - sa * fl / 2 - py * fw / 2),
        (fx + ca * fl / 2 - px * fw / 2, fy + sa * fl / 2 - py * fw / 2),
        (fx + ca * fl / 2 + px * fw / 2, fy + sa * fl / 2 + py * fw / 2),
        (fx - ca * fl / 2 + px * fw / 2, fy - sa * fl / 2 + py * fw / 2),
    ]
    d2.polygon(fq, fill=255)

    # observer: standing figure left of telescope, reaching slightly to the eyepiece
    ox = n * 0.470
    oy = crest_y(0.470) + U(1)
    # legs
    d2.line([(ox - U(6), oy - U(78)), (ox - U(12), oy)], fill=255, width=int(U(13)))
    d2.line([(ox + U(6), oy - U(78)), (ox + U(12), oy)], fill=255, width=int(U(13)))
    # torso
    d2.polygon([
        (ox - U(20), oy - U(150)), (ox + U(22), oy - U(152)),
        (ox + U(15), oy - U(74)), (ox - U(14), oy - U(74)),
    ], fill=255)
    # head
    d2.ellipse([ox - U(15), oy - U(192), ox + U(15), oy - U(158)], fill=255)
    # arm toward eyepiece
    d2.line([(ox + U(16), oy - U(140)), (ex - U(8), ey + U(6))], fill=255, width=int(U(10)))

    sil_np = np.asarray(sil.filter(ImageFilter.GaussianBlur(radius=0.7 * u)), dtype=np.float32)[..., None] / 255.0
    sil_col = np.array((5, 6, 15), dtype=np.float32)
    sky = sky * (1 - sil_np) + sil_col * sil_np

    return Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8))


def main():
    OUT.mkdir(exist_ok=True)
    master = build_master(S)
    mask = squircle_mask(S)

    rgba = np.dstack([np.asarray(master, dtype=np.float32), mask[..., None] * 255.0])
    big = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")

    # subtle inner edge highlight
    edge = np.clip(mask - np.clip(mask * 1.9 - 0.9, 0, 1), 0, 1)
    hi = np.zeros((S, S, 4), dtype=np.float32)
    hi[..., :3] = 255
    hi[..., 3] = edge * 60.0
    big = Image.alpha_composite(big, Image.fromarray(hi.astype(np.uint8), "RGBA"))

    icon = big.resize((1024, 1024), Image.LANCZOS)
    master_path = OUT / "AppIcon-1024.png"
    icon.save(master_path)
    print("wrote", master_path)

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

    # previews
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
