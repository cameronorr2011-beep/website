#!/usr/bin/env python3
"""Build the illustrative jar label texture (2400x512): cream front panel + deep-green back panel."""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "fonts"
OUT = ROOT / "assets" / "jar_label.png"

CREAM = (244, 237, 220)
CREAM_HI = (252, 247, 235)
DEEP = (9, 48, 34)
INK = (14, 58, 42)
GOLD = (190, 148, 74)
LIME = (96, 168, 88)
SAGE = (196, 208, 178)

W, H = 2400, 512


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def tracked(draw, xy, text, fnt, fill, tracking=0, anchor="la"):
    """Draw text with letter spacing; return total width."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill, anchor="l" + anchor[1])
        x += w + tracking
    return total


def textured_bg(size, base, seed=1):
    w, h = size
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), base)
    px = img.load()
    for _ in range(w * h // 26):
        x, y = rng.randrange(w), rng.randrange(h)
        r, g, b = px[x, y]
        d = rng.randint(-9, 9)
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    return img.filter(ImageFilter.GaussianBlur(0.7))


def helix_mark(draw, cx, cy, r, col, width=6, turns=2.2):
    pts = []
    for i in range(120):
        u = i / 119
        ang = 2 * math.pi * turns * u
        rr = r * (0.30 + 0.70 * math.sin(math.pi * u) ** 0.5) * (0.62 + 0.38 * abs(math.cos(ang)))
        x = cx + rr * math.cos(ang)
        y = cy + (u - 0.5) * 2 * r * math.sin(ang) * 0.78
        pts.append((x, y))
    draw.line(pts, fill=col, width=width, joint="curve")
    for p in (pts[0], pts[-1]):
        draw.ellipse([p[0] - width, p[1] - width, p[0] + width, p[1] + width], fill=col)


def build_front():
    img = textured_bg((1200, 512), CREAM, seed=3)
    d = ImageDraw.Draw(img)
    # thin double frame
    d.rounded_rectangle([22, 22, 1178, 490], radius=26, outline=DEEP, width=6)
    d.rounded_rectangle([36, 36, 1164, 476], radius=18, outline=GOLD, width=2)
    # top eyebrow
    f_eyebrow = font("BarlowCondensed-Bold.ttf", 30)
    tracked(d, (600, 58), "SINGLE-INGREDIENT  ·  ARTHROSPIRA PLATENSIS", f_eyebrow, INK, tracking=4.2, anchor="ma")
    # wordmark
    f_brand = font("Anton-Regular.ttf", 196)
    tracked(d, (600, 128), "SPIRULINA", f_brand, DEEP, tracking=5, anchor="ma")
    # gold rule with helix emblem at each side
    d.line([(110, 372), (470, 372)], fill=GOLD, width=4)
    d.line([(730, 372), (1090, 372)], fill=GOLD, width=4)
    helix_mark(d, 520, 372, 34, INK, width=7)
    helix_mark(d, 600, 372, 34, INK, width=7)
    helix_mark(d, 680, 372, 34, GOLD, width=7)
    # footer band
    d.rounded_rectangle([92, 414, 1108, 462], radius=24, fill=DEEP)
    f_foot = font("BarlowCondensed-Bold.ttf", 28)
    tracked(d, (600, 430), "DIETARY SUPPLEMENT   ·   ILLUSTRATIVE 3D RENDER", f_foot, CREAM_HI, tracking=3.4, anchor="ma")
    return img


def build_back():
    img = textured_bg((1200, 512), DEEP, seed=8)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([22, 22, 1178, 490], radius=26, outline=CREAM, width=4)
    d.rounded_rectangle([36, 36, 1164, 476], radius=18, outline=GOLD, width=2)
    helix_mark(d, 130, 256, 72, GOLD, width=9, turns=2.4)
    f_brand = font("Anton-Regular.ttf", 104)
    tracked(d, (236, 76), "SPIRULINA", f_brand, CREAM_HI, tracking=4)
    f_sub = font("BarlowCondensed-Bold.ttf", 36)
    tracked(d, (238, 190), "ARTHROSPIRA PLATENSIS", f_sub, GOLD, tracking=4.6)
    d.line([(238, 250), (1120, 250)], fill=(214, 198, 160), width=2)
    f_body = font("BarlowCondensed-Medium.ttf", 31)
    tracked(d, (238, 276), "DIETARY SUPPLEMENT  ·  SPIRULINA POWDER", f_body, CREAM_HI, tracking=2.6)
    tracked(d, (238, 322), "ILLUSTRATIVE 3D RENDER — NOT ACTUAL PACKAGING", f_body, SAGE, tracking=2.2)
    tracked(d, (238, 380), "NOT FOR RESALE", f_body, GOLD, tracking=3.2)
    return img


def main():
    front, back = build_front(), build_back()
    sheet = Image.new("RGB", (W, H), DEEP)
    sheet.paste(front, (0, 0))
    sheet.paste(back, (1200, 0))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT, "PNG")
    print("wrote", OUT, sheet.size)


if __name__ == "__main__":
    main()
