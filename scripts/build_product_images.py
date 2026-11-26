#!/usr/bin/env python3
"""
Rebuilds the product photos for earrings 01–06 from the original shots in the project
folder (01_tairona_black.jpg … 06_zenu_black.jpg):

  - warms the gold to match the lighting of the Nariguera Earrings photo
  - places each piece on black at its true relative size, using DROP_MM below
  - writes site/assets/products/<id>/hero.jpg and a close-up detail.jpg

Needs Pillow and NumPy:  pip install pillow numpy
Then:                    python3 scripts/build_product_images.py

Replace the DROP_MM values with the real total length of each earring (top of the stud
to the bottom of the drop, in millimetres) and run the script again.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / "site" / "assets" / "products"

SOURCES = {
    "earring-01": "01_tairona_black.jpg",
    "earring-02": "02_zenu_black.jpg",
    "earring-03": "03_quimbaya_black.jpg",
    "earring-04": "04_zenu_black.jpg",
    "earring-05": "05_zenu_black.jpg",
    "earring-06": "06_zenu_black.jpg",
}

# [PLACEHOLDER] total drop in mm. Until measured: the pitch deck's size classes,
# small/medium (designs 1, 2, 3, 7) and large (4, 5, 6). The tapered bar is shorter.
DROP_MM = {
    "earring-01": 40,
    "earring-02": 40,
    "earring-03": 34,
    "earring-04": 52,
    "earring-05": 52,
    "earring-06": 52,
}

# Reference: one Nariguera earring (design 7) fills about 41% of its photo's height.
REFERENCE_DROP_MM = 40
REFERENCE_FRACTION = 0.41

W, H = 1080, 1350


def gold_mean(img):
    a = np.asarray(img.convert("RGB")).astype(float)
    return a[a.mean(2) > 90].mean(0)


def main():
    target = gold_mean(Image.open(PRODUCTS / "calima-nariguera" / "hero.webp"))
    frame_mm = REFERENCE_DROP_MM / REFERENCE_FRACTION

    for pid, src in SOURCES.items():
        im = Image.open(ROOT / src).convert("RGB")
        a = np.asarray(im).astype(float)

        # 1. Lighting: per-channel gain so the gold matches the Nariguera photo
        gain = target / gold_mean(im)
        a = np.clip(a * gain, 0, 255)
        graded = Image.fromarray(a.astype("uint8"))

        # 2. Find the piece (and its soft glow) and lift it off the background
        lum = a.mean(2)
        ys, xs = np.where(lum > 40)
        top, bottom, left, right = ys.min(), ys.max(), xs.min(), xs.max()
        pad = 60
        box = (max(0, left - pad), max(0, top - pad), min(W, right + pad), min(H, bottom + pad))
        piece = graded.crop(box)
        mask = Image.fromarray((np.clip((lum - 6) / 30, 0, 1) * 255).astype("uint8")).crop(box)
        mask = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8))

        # 3. Scale to its true relative size and centre it on black
        want = DROP_MM[pid] / frame_mm * H
        k = want / (bottom - top)
        size = (round(piece.width * k), round(piece.height * k))
        piece = piece.resize(size, Image.LANCZOS)
        mask = mask.resize(size, Image.LANCZOS)
        hero = Image.new("RGB", (W, H), (0, 0, 0))
        hero.paste(piece, ((W - size[0]) // 2, (H - size[1]) // 2), mask)
        out = PRODUCTS / pid
        hero.save(out / "hero.jpg", quality=88)

        # 4. Close-up: the piece filling the frame, from the full-resolution photo
        cx, cy = (left + right) / 2, (top + bottom) / 2
        ch = max((bottom - top) * 1.08, (right - left) * 1.25 * 1.08)
        cw = ch * 0.8
        detail = graded.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2)))
        detail.resize((W, H), Image.LANCZOS).save(out / "detail.jpg", quality=86)
        print(f"{pid}: gain {np.round(gain, 2)}, piece {round(want)}px tall")


if __name__ == "__main__":
    main()
