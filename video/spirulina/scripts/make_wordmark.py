#!/usr/bin/env python3
"""Render the SPIRULINA wordmark PNGs (white, cream, ink, green, deep, lime, gold) with Anton + tracking."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "fonts" / "Anton-Regular.ttf"
OUT = ROOT / "assets"
COLORS = {
    "cream": (246, 249, 242),
    "white": (255, 255, 255),
    "ink": (7, 14, 11),
    "green": (62, 150, 86),
    "deep": (16, 66, 42),
    "lime": (154, 255, 96),
    "gold": (240, 190, 110),
}
TEXT = "SPIRULINA"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    size = 220
    tracking = 4
    f = ImageFont.truetype(str(FONT), size)
    widths = [f.getlength(ch) for ch in TEXT]
    asc, desc = f.getmetrics()
    pad = 24
    w = int(sum(widths) + tracking * (len(TEXT) - 1))
    h = asc + desc
    for name, col in COLORS.items():
        im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x = float(pad)
        for ch, cw in zip(TEXT, widths):
            d.text((x, pad), ch, font=f, fill=(*col, 255))
            x += cw + tracking
        bb = im.getbbox()
        im = im.crop(bb) if bb else im
        # normalise width to 1400 px for crisp downscaling
        tw = 1400
        th = int(round(im.height * tw / im.width))
        im = im.resize((tw, th), Image.Resampling.LANCZOS)
        im.save(OUT / f"wordmark_{name}.png")
        print("wrote", name, im.size)


if __name__ == "__main__":
    main()
