#!/usr/bin/env python3
"""Generate texture images used by the Algaephyte A-01 Blender scene.

Run with any Python that has Pillow:  python make_textures.py
Outputs go to tools/algaephyte/blender/textures/.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / "studio" / "assets" / "fonts"
OUT = HERE / "textures"
OUT.mkdir(parents=True, exist_ok=True)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def display():
    W, H = 480, 640
    img = Image.new("RGB", (W, H), (5, 16, 11))
    d = ImageDraw.Draw(img)
    emerald = (108, 226, 166)
    amber = (232, 178, 96)
    soft = (196, 212, 198)
    mute = (118, 138, 124)
    rule = (32, 58, 44)

    d.rectangle([0, 0, W, H], outline=(20, 42, 31), width=6)
    # header
    d.text((28, 24), "ALGAEPHYTE", font=font("BarlowCondensed-Bold.ttf", 42), fill=(238, 240, 230))
    d.text((W - 104, 20), "A-01", font=font("BebasNeue-Regular.ttf", 48), fill=amber)
    d.line([28, 84, W - 28, 84], fill=rule, width=2)
    # status pill
    d.rounded_rectangle([28, 104, W - 28, 164], radius=8, fill=(9, 30, 21), outline=rule, width=2)
    d.ellipse([48, 124, 68, 144], fill=emerald)
    d.text((84, 116), "STANDBY  ·  NO ACTUATORS", font=font("ShareTechMono-Regular.ttf", 26), fill=emerald)
    # readings
    rows = [("pH", "8.12", ""), ("DO", "7.4", "mg/L"), ("TEMP", "24.4", "°C"), ("LIGHT", "58", "%")]
    y = 196
    for label, val, unit in rows:
        d.text((30, y + 10), label, font=font("ShareTechMono-Regular.ttf", 28), fill=mute)
        d.text((196, y), val, font=font("ShareTechMono-Regular.ttf", 54), fill=(236, 240, 228))
        if unit:
            uw = d.textlength(unit, font=font("ShareTechMono-Regular.ttf", 24))
            d.text((W - 30 - uw, y + 22), unit, font=font("ShareTechMono-Regular.ttf", 24), fill=mute)
        y += 76
        d.line([28, y - 8, W - 28, y - 8], fill=rule, width=1)
    # sparkline
    d.text((30, 512), "CULTURE TREND  ·  24 h", font=font("ShareTechMono-Regular.ttf", 20), fill=mute)
    pts = [(30, 610), (70, 596), (110, 602), (150, 584), (190, 590), (230, 570), (270, 578),
           (310, 558), (350, 566), (390, 548), (430, 552), (452, 536)]
    d.line(pts, fill=emerald, width=4, joint="curve")
    for x, py in pts[::3]:
        d.ellipse([x - 4, py - 4, x + 4, py + 4], fill=amber)
    # footer
    d.rectangle([0, 618, W, H], fill=(8, 26, 18))
    d.text((28, 622), "SYNTHETIC UI  ·  DESIGN STUDY RENDER", font=font("ShareTechMono-Regular.ttf", 17), fill=mute)
    img.save(OUT / "display.png")


if __name__ == "__main__":
    display()
    print("textures written to", OUT)
