#!/usr/bin/env python3
"""Generate the printed enamel graduation scale and the paper label for the flask shot.

Outputs (RGBA PNG, transparent where no print):
  assets/flask/grad_print.png  - white enamel graduation scale (50/100/150/200 mL + 250 mL mark)
  assets/flask/label.png       - off-white printed strain label with a paper grain and soft edge

Run:  python make_flask_textures.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "flask"
FONTS = ROOT / "fonts"
OUT.mkdir(parents=True, exist_ok=True)

# --- flask inner-cavity shape (metres); must match bc_flask.py ------------------------------
WALL = 0.0028
Z_BOT_IN = 0.0056
Z_CONE_TOP = 0.097
Z_NECK_TOP = 0.136


def r_out(z: float) -> float:
    if z < 0.004:
        return 0.036 + (0.0425 - 0.036) * math.sqrt(max(0.0, z) / 0.004)
    if z < Z_CONE_TOP:
        t = (z - 0.004) / (Z_CONE_TOP - 0.004)
        return 0.0425 + (0.0162 - 0.0425) * t
    if z < Z_NECK_TOP:
        return 0.0162 - 0.0006 * min(1.0, (z - Z_CONE_TOP) / 0.012)
    return 0.0162 + 0.0014 * min(1.0, (z - Z_NECK_TOP) / 0.006)


def r_in(z: float) -> float:
    if z <= Z_BOT_IN:
        return 0.0395
    return r_out(z) - WALL


def vol_ml(z_top: float) -> float:
    n = 400
    z0 = Z_BOT_IN
    dz = (z_top - z0) / n
    v = 0.0
    for i in range(n):
        z = z0 + (i + 0.5) * dz
        v += math.pi * r_in(z) ** 2 * dz
    return v * 1e6


def z_for_ml(ml: float) -> float:
    lo, hi = Z_BOT_IN, Z_CONE_TOP
    for _ in range(50):
        mid = (lo + hi) / 2
        if vol_ml(mid) < ml:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


# --- 1. enamel graduation scale ----------------------------------------------------------------
def make_grad():
    W, H = 1024, 1024
    SS = 2
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    white = (236, 240, 232, 255)
    # patch covers z 0.008 .. 0.096 across a 2.0 rad arc (arc length ~ 0.056 m at mid radius)
    Z0, Z1 = 0.008, 0.096
    ARC = 0.056

    def y_of(z: float) -> float:
        return (Z1 - z) / (Z1 - Z0) * H * SS

    def x_of(arc: float) -> float:
        return (1.0 - arc / ARC) * W * SS  # arc measured from the right edge of the patch (front)

    # long ticks with numbers: printed on the right third of the patch
    f_num = font("BarlowCondensed-Bold.ttf", 92 * SS)
    f_unit = font("BarlowCondensed-Bold.ttf", 74 * SS)
    for ml in (50, 100, 150, 200):
        z = z_for_ml(ml)
        y = y_of(z)
        x1 = x_of(0.004)
        x0 = x_of(0.0185)
        d.rectangle((x0, y - 5 * SS, x1, y + 5 * SS), fill=white)
        d.text((x0 - 12 * SS, y - 52 * SS), f"{ml}", font=f_num, fill=white, anchor="ra")
        # minor ticks every 10 mL between the main marks
    for ml in range(10, 210, 10):
        if ml % 50 == 0:
            continue
        z = z_for_ml(ml)
        y = y_of(z)
        x1 = x_of(0.004)
        x0 = x_of(0.0105)
        d.rectangle((x0, y - 3 * SS, x1, y + 3 * SS), fill=white)
    z250 = z_for_ml(218)
    y = y_of(0.0915)
    d.text((x_of(0.005), y - 40 * SS), "250 mL", font=f_unit, fill=white, anchor="ra")
    y2 = y_of(0.0855)
    d.text((x_of(0.0045), y2), "APPROX. VOL.", font=font("BarlowCondensed-Medium.ttf", 44 * SS), fill=white, anchor="ra")
    # enamel print edge softness (silk-screen on glass)
    im = im.resize((W, H), Image.LANCZOS)
    a = im.split()[3].filter(ImageFilter.GaussianBlur(0.7))
    im.putalpha(a)
    im.save(OUT / "grad_print.png")
    print("grad_print.png", im.size, "marks z:", {m: round(z_for_ml(m), 4) for m in (50, 100, 150, 200, 218)})


# --- 2. paper label ---------------------------------------------------------------------------
def make_label():
    W, H = 1024, 600
    SS = 2
    rng = random.Random(12)
    paper = (236, 231, 214, 255)
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # slightly irregular die-cut label with rounded corners
    pad = 10 * SS
    d.rounded_rectangle((pad, pad, W * SS - pad, H * SS - pad), radius=26 * SS, fill=paper)
    # thin green rule frame
    green = (24, 92, 54, 255)
    ink = (22, 24, 22, 255)
    d.rectangle((pad + 26 * SS, pad + 26 * SS, W * SS - pad - 26 * SS, pad + 34 * SS), fill=green)
    d.text((pad + 44 * SS, pad + 56 * SS), "ORR BIOLOGICALS  ·  CULTURE LABEL", font=font("IBMPlexMono-Medium.ttf", 38 * SS), fill=green)
    d.text((pad + 44 * SS, pad + 116 * SS), "Botryococcus braunii", font=font("InstrumentSerif-Italic.ttf", 128 * SS), fill=ink)
    d.text((pad + 44 * SS, pad + 284 * SS), "STRAIN BB-7  ·  RACE B", font=font("BarlowCondensed-Bold.ttf", 70 * SS), fill=ink)
    d.line((pad + 44 * SS, pad + 372 * SS, W * SS - pad - 44 * SS, pad + 372 * SS), fill=green, width=4 * SS)
    d.text((pad + 44 * SS, pad + 394 * SS), "BG-11  ·  25 °C  ·  14 d  ·  120 rpm", font=font("IBMPlexMono-Medium.ttf", 42 * SS), fill=ink)
    d.text((pad + 44 * SS, pad + 462 * SS), "Sub: 2026-12-30   ·   J. Carter", font=font("IBMPlexMono-Medium.ttf", 42 * SS), fill=ink)
    # paper fibre speckle and slight yellowing at the edges
    im = im.resize((W, H), Image.LANCZOS)
    px = im.load()
    for _ in range(9000):
        x = rng.randrange(W)
        y = rng.randrange(H)
        r, g, b, a = px[x, y]
        if a > 10:
            k = rng.uniform(-10, 8)
            px[x, y] = (int(max(0, min(255, r + k))), int(max(0, min(255, g + k))), int(max(0, min(255, b + k * 0.8))), a)
    im.save(OUT / "label.png")
    print("label.png", im.size)


if __name__ == "__main__":
    print("fill volume at z=0.050:", round(vol_ml(0.050), 1), "mL")
    make_grad()
    make_label()
