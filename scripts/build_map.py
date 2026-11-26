#!/usr/bin/env python3
"""
Builds the images for the home-page map of Colombia:

  site/assets/map/colombia-stone.webp    the country in grey stone, rough edges, light relief
  site/assets/map/<culture>.png          ochre line drawings traced from our own earring photos

Needs Pillow and NumPy:  pip install pillow numpy
Then:                    python3 scripts/build_map.py

Labels, positions and links are added on top by site/js/map.js,
which uses the same projection (S, LON0, LAT0 below).
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = SITE / "assets" / "map"

# Projection — keep in sync with js/map.js
S = 52            # px per degree (map units)
LON0, LAT0 = -79.6, 12.9
W = round((-66.4 - LON0) * S)
H = round((LAT0 - -4.7) * S)
SCALE = 2         # raster at 2x for sharp screens

# Detailed outline of mainland Colombia (github.com/mledoze/countries, every 2nd point)
OUTLINE = json.loads((ROOT / "scripts" / "data" / "colombia_outline.json").read_text())

# Mountain ranges, roughly: (lon, lat) along each crest, with height and width in degrees
RIDGES = [
    ([(-77.7, 0.9), (-77.1, 1.9), (-76.7, 3.1), (-76.35, 4.4), (-76.1, 5.7), (-76.0, 6.9), (-76.2, 7.7)], 0.7, 0.42),
    ([(-77.3, 1.0), (-76.5, 1.9), (-76.0, 2.9), (-75.6, 4.1), (-75.35, 5.2), (-75.4, 6.4), (-75.55, 7.5)], 1.0, 0.5),
    ([(-76.5, 1.8), (-75.7, 2.5), (-74.9, 3.5), (-74.1, 4.5), (-73.3, 5.5), (-72.75, 6.5), (-72.6, 7.5),
      (-72.95, 8.5), (-73.05, 9.5), (-72.85, 10.4)], 0.9, 0.6),
    ([(-74.0, 10.75), (-73.6, 10.9), (-73.3, 10.8)], 1.1, 0.42),
    ([(-74.0, 2.3), (-73.8, 3.1)], 0.35, 0.25),
    ([(-77.35, 5.6), (-77.4, 6.6), (-77.6, 7.3)], 0.3, 0.2),
]

DRAW_COLOUR = (196, 146, 28)   # ochre, the colour of the region names on the Cultures page

PIECES = {
    # culture: (image, use alpha channel?, crop box as fractions or None)
    "tairona": ("assets/earrings/earring-01.png", True, None),
    "zenu": ("assets/earrings/earring-06.png", True, None),
    "quimbaya": ("assets/earrings/earring-03.png", True, None),
    # the Calima photo shows the pair: keep only the left earring
    "calima": ("assets/products/calima-nariguera/hero.webp", False, (0.0, 0.0, 0.5, 1.0)),
}


def project(lon, lat, scale=1):
    return ((lon - LON0) * S * scale, (LAT0 - lat) * S * scale)


def noise(h, w, scale, octaves, seed):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale / 2**o))
        grid = rng.random((h // s + 2, w // s + 2))
        layer = np.asarray(Image.fromarray((grid * 255).astype("uint8")).resize((w, h), Image.BICUBIC)) / 255
        acc += amp * layer
        total += amp
        amp *= 0.5
    return acc / total


def blurred(mask, radius):
    return np.asarray(mask.filter(ImageFilter.GaussianBlur(radius))).astype(float) / 255


def heightfield(w, h):
    q = 4
    xs = np.linspace(0, W, w // q)
    ys = np.linspace(0, H, h // q)
    X, Y = np.meshgrid(xs / S + LON0, LAT0 - ys / S)
    height = np.zeros_like(X)
    for pts, peak, width in RIDGES:
        dense = []
        for (a, b), (c, d) in zip(pts, pts[1:]):
            for t in np.linspace(0, 1, 30):
                dense.append((a + (c - a) * t, b + (d - b) * t))
        dmin = np.full(X.shape, 1e9)
        for lon, lat in dense:
            dmin = np.minimum(dmin, np.hypot(X - lon, Y - lat))
        height += peak * np.exp(-(dmin / width) ** 2)
    img = Image.fromarray(np.clip(height, 0, 2).astype("float32"), "F").resize((w, h), Image.BICUBIC)
    height = np.asarray(img).astype(float)
    return height * (0.4 + 0.9 * noise(h, w, 90, 5, 7) + 0.4 * noise(h, w, 26, 4, 11))


def stone_map():
    """Grey stone with soft mottling, slightly rough edges and a light relief on the Andes."""
    w, h = W * SCALE, H * SCALE
    big = Image.new("L", (w * 3, h * 3), 0)
    ImageDraw.Draw(big).polygon([project(lon, lat, SCALE * 3) for lon, lat in OUTLINE], fill=255)
    mask = big.resize((w, h), Image.LANCZOS)

    # Rough edge: nudge the outline in and out with fine and medium noise
    near = np.clip(blurred(mask, 16) * 3, 0, 1)
    field = blurred(mask, 2.5) + near * (0.22 * (noise(h, w, 14, 3, 21) - 0.5) + 0.18 * (noise(h, w, 3, 2, 22) - 0.5))
    alpha = np.clip((field - 0.5) / 0.06 + 0.5, 0, 1)

    # Stone: mid grey with cloudy darker and lighter patches and a fine grain
    base = 104 + 26 * (noise(h, w, 160, 4, 31) - 0.5) + 14 * (noise(h, w, 22, 3, 32) - 0.5) + 10 * (noise(h, w, 2, 1, 33) - 0.5)
    rgb = np.dstack([base, base * 0.985, base * 0.975])

    # Light relief: a gentle hillshade, much softer than before
    height = heightfield(w, h)
    gy, gx = np.gradient(height * 70)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az, alt = math.radians(315), math.radians(45)
    shade = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    rgb = rgb * (1 + 0.38 * (shade - np.sin(alt)))[..., None]

    img = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype("uint8"))
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / "colombia-stone.webp", quality=88, method=6)
    print("wrote", OUT / "colombia-stone.webp", img.size)


def sobel(x):
    gx = np.zeros_like(x)
    gy = np.zeros_like(x)
    gx[:, 1:-1] = x[:, 2:] - x[:, :-2]
    gy[1:-1, :] = x[2:, :] - x[:-2, :]
    return np.hypot(gx, gy)


def drawing(src, use_alpha, crop, out, height=360):
    """Trace the relief and outline of a photographed earring into ochre engraving-like lines."""
    im = Image.open(SITE / src)
    if crop:
        W0, H0 = im.size
        im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    rgb = im.convert("RGB")
    if use_alpha:
        alpha = im.getchannel("A")
    else:  # photographed on black: lift the piece off the background by brightness
        lum = np.asarray(rgb.convert("L")).astype(float)
        alpha = Image.fromarray((np.clip((lum - 28) / 40, 0, 1) * 255).astype("uint8"))
    g = np.asarray(rgb.convert("L").filter(ImageFilter.GaussianBlur(1.6))).astype(float) / 255
    a = np.asarray(alpha).astype(float) / 255
    ab = np.asarray(alpha.filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
    e = np.clip(sobel(g) * a * 3.2 + sobel(ab) * 2.2, 0, 1)
    e = np.clip((np.where(e < 0.12, 0, e) - 0.12) / 0.5, 0, 1) ** 0.8
    colour = np.broadcast_to(np.array(DRAW_COLOUR, "uint8"), e.shape + (3,))
    out_img = Image.fromarray(np.dstack([colour, (e * 255).astype("uint8")]))
    box = out_img.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()
    out_img = out_img.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6))
    out_img = out_img.resize((round(out_img.width * height / out_img.height), height), Image.LANCZOS)
    out_img.save(out, optimize=True)
    print("wrote", out, out_img.size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for culture, (src, use_alpha, crop) in PIECES.items():
        drawing(src, use_alpha, crop, OUT / f"{culture}.png")
    stone_map()


if __name__ == "__main__":
    main()
