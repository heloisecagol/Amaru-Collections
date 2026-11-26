#!/usr/bin/env python3
"""
Builds the images for the home-page map of Colombia:

  site/assets/map/colombia-torn.webp     the country, like a piece of paper torn from a page
  site/assets/map/<culture>.png          gold line drawings traced from our own earring photos

Needs Pillow and NumPy:  pip install pillow numpy
Then:                    python3 scripts/build_map.py

Labels, positions and links are added on top by site/js/map.js,
which uses the same projection (S, LON0, LAT0 below).
"""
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

# Natural Earth outline of mainland Colombia (via github.com/johan/world.geo.json)
OUTLINE = [[-75.373223,-0.152032],[-75.801466,0.084801],[-76.292314,0.416047],[-76.57638,0.256936],[-77.424984,0.395687],[-77.668613,0.825893],[-77.855061,0.809925],[-78.855259,1.380924],[-78.990935,1.69137],[-78.617831,1.766404],[-78.662118,2.267355],[-78.42761,2.629556],[-77.931543,2.696606],[-77.510431,3.325017],[-77.12769,3.849636],[-77.496272,4.087606],[-77.307601,4.667984],[-77.533221,5.582812],[-77.318815,5.845354],[-77.476661,6.691116],[-77.881571,7.223771],[-77.753414,7.70984],[-77.431108,7.638061],[-77.242566,7.935278],[-77.474723,8.524286],[-77.353361,8.670505],[-76.836674,8.638749],[-76.086384,9.336821],[-75.6746,9.443248],[-75.664704,9.774003],[-75.480426,10.61899],[-74.906895,11.083045],[-74.276753,11.102036],[-74.197223,11.310473],[-73.414764,11.227015],[-72.627835,11.731972],[-72.238195,11.95555],[-71.75409,12.437303],[-71.399822,12.376041],[-71.137461,12.112982],[-71.331584,11.776284],[-71.973922,11.608672],[-72.227575,11.108702],[-72.614658,10.821975],[-72.905286,10.450344],[-73.027604,9.73677],[-73.304952,9.152],[-72.78873,9.085027],[-72.660495,8.625288],[-72.439862,8.405275],[-72.360901,8.002638],[-72.479679,7.632506],[-72.444487,7.423785],[-72.198352,7.340431],[-71.960176,6.991615],[-70.674234,7.087785],[-70.093313,6.960376],[-69.38948,6.099861],[-68.985319,6.206805],[-68.265052,6.153268],[-67.695087,6.267318],[-67.34144,6.095468],[-67.521532,5.55687],[-67.744697,5.221129],[-67.823012,4.503937],[-67.621836,3.839482],[-67.337564,3.542342],[-67.303173,3.318454],[-67.809938,2.820655],[-67.447092,2.600281],[-67.181294,2.250638],[-66.876326,1.253361],[-67.065048,1.130112],[-67.259998,1.719999],[-67.53781,2.037163],[-67.868565,1.692455],[-69.816973,1.714805],[-69.804597,1.089081],[-69.218638,0.985677],[-69.252434,0.602651],[-69.452396,0.706159],[-70.015566,0.541414],[-70.020656,-0.185156],[-69.577065,-0.549992],[-69.420486,-1.122619],[-69.444102,-1.556287],[-69.893635,-4.298187],[-70.394044,-3.766591],[-70.692682,-3.742872],[-70.047709,-2.725156],[-70.813476,-2.256865],[-71.413646,-2.342802],[-71.774761,-2.16979],[-72.325787,-2.434218],[-73.070392,-2.308954],[-73.659504,-1.260491],[-74.122395,-1.002833],[-74.441601,-0.53082],[-75.106625,-0.057205]]

PIECES = {
    # culture: (image, use alpha channel?)  — the earring each drawing is traced from
    "tairona": ("assets/earrings/earring-01.png", True),
    "zenu": ("assets/earrings/earring-06.png", True),
    "quimbaya": ("assets/earrings/earring-03.png", True),
    "calima": ("assets/products/calima-nariguera/hero.webp", False),
}


def project(lon, lat, scale=1):
    return ((lon - LON0) * S * scale, (LAT0 - lat) * S * scale)


def smooth(points, steps=14):
    """Closed Catmull-Rom spline through the outline (same curve as the old SVG)."""
    p = [project(*pt, SCALE) for pt in points]
    n = len(p)
    out = []
    for i in range(n):
        p0, p1, p2, p3 = p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        for k in range(steps):
            t = k / steps
            mt = 1 - t
            x = mt**3 * p1[0] + 3 * mt**2 * t * c1[0] + 3 * mt * t**2 * c2[0] + t**3 * p2[0]
            y = mt**3 * p1[1] + 3 * mt**2 * t * c1[1] + 3 * mt * t**2 * c2[1] + t**3 * p2[1]
            out.append((x, y))
    return out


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


def torn_paper():
    """The country as a piece of dark paper torn from a page: rough fibrous edge,
    a pale torn fringe around it and a soft shadow underneath. No relief."""
    w, h = W * SCALE, H * SCALE
    big = Image.new("L", (w * 3, h * 3), 0)
    ImageDraw.Draw(big).polygon([(x * 3, y * 3) for x, y in smooth(OUTLINE)], fill=255)
    mask = big.resize((w, h), Image.LANCZOS)

    near = np.clip(blurred(mask, 22) * 3.5, 0, 1)  # tearing only happens along the edge

    def edge(radius, tear, tear_scale, fibres, threshold, seed):
        field = blurred(mask, radius) + near * (
            tear * (noise(h, w, tear_scale, 3, seed) - 0.5)
            + fibres * (noise(h, w, 3, 2, seed + 1) - 0.5))
        return np.clip((field - threshold) / 0.05 + 0.5, 0, 1)

    paper = edge(4, 0.42, 16, 0.30, 0.55, 21)    # the dark sheet, ragged
    fringe = edge(14, 0.55, 26, 0.45, 0.30, 31)  # wider torn band of pale fibres
    fringe = np.maximum(fringe, paper)
    shadow = np.roll(blurred(Image.fromarray((fringe * 255).astype("uint8")), 7), (7, 4), (0, 1))

    rgba = np.zeros((h, w, 4))
    # shadow
    rgba[..., :3] = np.array([40, 24, 16])
    rgba[..., 3] = shadow * 0.3
    # pale torn fringe, with a little fibre texture
    fib = 0.9 + 0.12 * noise(h, w, 2, 2, 41)
    cream = np.array([229, 217, 199])[None, None, :] * fib[..., None]
    a_f = fringe
    rgba[..., :3] = rgba[..., :3] * (1 - a_f[..., None]) + cream * a_f[..., None]
    rgba[..., 3] = rgba[..., 3] * (1 - a_f) + a_f
    # dark paper with a faint grain (flat: no mountains)
    grain = 1 + 0.035 * (noise(h, w, 2, 1, 51) - 0.5) + 0.03 * (noise(h, w, 60, 3, 61) - 0.5)
    sheet = np.array([59, 36, 24])[None, None, :] * grain[..., None]
    rgba[..., :3] = rgba[..., :3] * (1 - paper[..., None]) + sheet * paper[..., None]
    rgba[..., 3] = np.maximum(rgba[..., 3], paper)

    img = Image.fromarray(np.clip(rgba * [1, 1, 1, 255], 0, 255).astype("uint8"))
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / "colombia-torn.webp", quality=90, method=6)
    print("wrote", OUT / "colombia-torn.webp", img.size)


def sobel(x):
    gx = np.zeros_like(x)
    gy = np.zeros_like(x)
    gx[:, 1:-1] = x[:, 2:] - x[:, :-2]
    gy[1:-1, :] = x[2:, :] - x[:-2, :]
    return np.hypot(gx, gy)


def drawing(src, use_alpha, out, height=360):
    """Trace the relief and outline of a photographed earring into gold engraving-like lines."""
    im = Image.open(SITE / src)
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
    gold = np.broadcast_to(np.array([226, 186, 96], "uint8"), e.shape + (3,))
    out_img = Image.fromarray(np.dstack([gold, (e * 255).astype("uint8")]))
    box = out_img.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()
    out_img = out_img.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6))
    out_img = out_img.resize((round(out_img.width * height / out_img.height), height), Image.LANCZOS)
    out_img.save(out, optimize=True)
    print("wrote", out, out_img.size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for culture, (src, use_alpha) in PIECES.items():
        drawing(src, use_alpha, OUT / f"{culture}.png")
    torn_paper()


if __name__ == "__main__":
    main()
