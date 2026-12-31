#!/usr/bin/env python3
"""Build the detail-pass close-up stills in qa/closeups/ from full-res stage stills.

Sources (rendered by `node src/render.mjs stage ...`, no UI overlay):
  qa/stills/close_src/s0_t6.jpg    stage 0 (raw clay) at t = 6.0
  qa/stills/close_src/s1_t6.jpg    stage 1 (PBR textures) at t = 6.0
  qa/stills/close_src/s10_t6.jpg   stage 10 (all fixes) at t = 6.0
  qa/stills/close_src/s10_t30.jpg  stage 10 at t = 30.0
  qa/stills/close_src/s0_t30.jpg   stage 0 at t = 30.0
  qa/stills/close_src/s1_t30.jpg   stage 1 at t = 30.0
  qa/stills/close_src/s10_t46.jpg  stage 10 at t = 46.0
  qa/stills/close_src/s{0..10}_t12.jpg  stage sweep at t = 12.0
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "qa/stills/close_src"
OUT = ROOT / "qa/closeups"
OUT.mkdir(parents=True, exist_ok=True)

FONT = None
for cand in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
    if Path(cand).exists():
        FONT = cand
        break


def load(name):
    return Image.open(SRC / name).convert("RGB")


def tag(im, text, size=22):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size) if FONT else ImageFont.load_default()
    w = int(d.textlength(text, font=f)) + 18
    d.rectangle([0, 0, w, size + 14], fill=(8, 10, 16))
    d.text((9, 5), text, fill=(255, 220, 60), font=f)
    return im


def save(im, name, q=93):
    im.save(OUT / name, quality=q, subsampling=0)
    print(name, im.size)


s0_6, s1_6, s10_6 = load("s0_t6.jpg"), load("s1_t6.jpg"), load("s10_t6.jpg")
s0_30, s1_30, s10_30, s10_46 = load("s0_t30.jpg"), load("s1_t30.jpg"), load("s10_t30.jpg"), load("s10_t46.jpg")

# full frames: BEFORE (clay), BEFORE (first fix), AFTER (all ten)
save(tag(s10_30.copy(), "AFTER · all 10 fixes · t=30s"), "01_after_full.jpg")
save(tag(s0_30.copy(), "BEFORE · raw clay · t=30s"), "02_before_clay_full.jpg")
save(tag(s1_30.copy(), "BEFORE · after Fix 01 (PBR textures) · t=30s"), "03_before_pbr_full.jpg")
save(tag(s10_6.copy(), "AFTER · all 10 fixes · t=6s"), "04_after_t6_full.jpg")

# 100 % crops (no resampling) from the t=6 frame
save(tag(s10_6.crop((640, 560, 1080, 1240)), "AFTER · right wall: vending, sign, flyer, stickers", 18), "05_crop_right_wall_after.jpg")
save(tag(s0_6.crop((640, 560, 1080, 1240)), "BEFORE (clay) · same crop", 18), "06_crop_right_wall_clay.jpg")
save(tag(s10_6.crop((90, 1180, 780, 1760)), "AFTER · street: manhole, puddles, flyers, litter", 18), "07_crop_street_after.jpg")
save(tag(s10_6.crop((0, 600, 620, 1330)), "AFTER · stall: counter, stools, lanterns, wet floor", 18), "08_crop_stall_after.jpg")
save(tag(s1_6.crop((0, 1180, 780, 1760)), "BEFORE · after Fix 01 only: cracks, wet patches, clay props", 18), "09_crop_street_pbr_before.jpg")

# v1 vs v2 at t = 28 s (v1 frame f_00840 is the old film frame with UI; new is clean)
old = None
for cand in (ROOT / "qa/v1_refs/old_00840.jpg",):
    if cand.exists():
        old = Image.open(cand).convert("RGB")
if old is not None:
    a = old.crop((540, 420, 1080, 1180))
    b = s10_6.crop((540, 420, 1080, 1180))  # same camera region (slight time offset)
    c = Image.new("RGB", (1100, 780), (10, 11, 16))
    c.paste(tag(a, "v1 · 100% crop", 18), (0, 0))
    c.paste(tag(b, "v2 · 100% crop", 18), (560, 0))
    save(c, "10_v1_vs_v2_crop.jpg")

# stage sweep 0..10 at t = 12 s
tiles = []
for k in range(11):
    p = SRC / f"s{k}_t12.jpg"
    if p.exists():
        tiles.append(tag(Image.open(p).convert("RGB").resize((270, 480), Image.LANCZOS), f"stage {k:02d}", 15))
if tiles:
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * 276 + 6, rows * 486 + 6), (10, 11, 16))
    for i, t in enumerate(tiles):
        sh.paste(t, (6 + (i % cols) * 276, 6 + (i // cols) * 486))
    save(sh, "11_stage_sweep_t12.jpg", q=90)
