#!/usr/bin/env python3
"""Render the What Bed Are You Sleeping In? vertical short, frame by frame."""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "images"
FONTS = ROOT / "fonts"
AUDIO = ROOT / "audio"
CARDS = ROOT / "cards"
FINAL = ROOT / "what-bed-are-you-sleeping-in.mp4"

W, H, FPS, DUR = 1080, 1920, 30, 58.8
TOTAL_FRAMES = int(round(DUR * FPS))

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
INK = (8, 8, 12)

F_ANTON = FONTS / "Anton-Regular.ttf"
F_BLACK = FONTS / "BarlowCondensed-Black.ttf"
F_BOLD = FONTS / "BarlowCondensed-Bold.ttf"
F_MED = FONTS / "BarlowCondensed-Medium.ttf"


@lru_cache(maxsize=512)
def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, max(8, int(size)))


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else b if x > b else x


def lerp(a: float, b: float, p: float) -> float:
    return a + (b - a) * p


def ease_out(x: float) -> float:
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x: float) -> float:
    x = clamp(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ease_back(x: float, s: float = 1.7) -> float:
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def smooth(x: float) -> float:
    x = clamp(x)
    return x * x * (3 - 2 * x)


def rgb(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
WORDS = json.loads((AUDIO / "words-scaled.json").read_text(encoding="utf-8"))
OUTRO_START = 53.60
TIER_STARTS = [4.20, 8.61, 13.36, 18.08, 23.75, 27.82, 32.77, 37.88, 42.11, 46.36]

TIERS = [
    {
        "rank": 10, "name": "BARE FLOOR", "title": ["BARE", "FLOOR"], "score": 10.0, "accent": "#FF4B2B",
        "image": "10-bare-floor.jpg", "start": 4.20, "end": 8.61, "score_word": 19,
        "shots": [15, 19, 21],
    },
    {
        "rank": 9, "name": "CONCRETE SLAB", "title": ["CONCRETE", "SLAB"], "score": 9.6, "accent": "#FF7A1A",
        "image": "09-concrete-slab.jpg", "start": 8.61, "end": 13.36, "score_word": 30,
        "shots": [27, 30, 33, 37],
    },
    {
        "rank": 8, "name": "SOLID ROCK", "title": ["SOLID", "ROCK"], "score": 9.2, "accent": "#FFB000",
        "image": "08-solid-rock.jpg", "start": 13.36, "end": 18.08, "score_word": 45,
        "shots": [42, 45, 48, 52],
    },
    {
        "rank": 7, "name": "STRAW PALLET", "title": ["STRAW", "PALLET"], "score": 8.5, "accent": "#F4C95D",
        "image": "07-straw-pallet.jpg", "start": 18.08, "end": 23.75, "score_word": 62,
        "shots": [59, 62, 65, 68],
    },
    {
        "rank": 6, "name": "WOODEN PLANK", "title": ["WOODEN", "PLANK"], "score": 7.8, "accent": "#F0A35E",
        "image": "06-wooden-plank.jpg", "start": 23.75, "end": 27.82, "score_word": 75,
        "shots": [72, 75, 78, 81],
    },
    {
        "rank": 5, "name": "PRISON COT", "title": ["PRISON", "COT"], "score": 6.9, "accent": "#5BC0EB",
        "image": "05-prison-cot.jpg", "start": 27.82, "end": 32.77, "score_word": 87,
        "shots": [84, 87, 90, 92, 94],
    },
    {
        "rank": 4, "name": "BUNK BED", "title": ["BUNK", "BED"], "score": 5.8, "accent": "#8FA8FF",
        "image": "04-bunk-bed.jpg", "start": 32.77, "end": 37.88, "score_word": 99,
        "shots": [96, 99, 102, 104, 108],
    },
    {
        "rank": 3, "name": "AIR MATTRESS", "title": ["AIR", "MATTRESS"], "score": 4.5, "accent": "#3EE0D0",
        "image": "03-air-mattress.jpg", "start": 37.88, "end": 42.11, "score_word": 117,
        "shots": [114, 117, 120, 122, 125],
    },
    {
        "rank": 2, "name": "CHEAP MATTRESS", "title": ["CHEAP", "MATTRESS"], "score": 3.1, "accent": "#C7F05A",
        "image": "02-cheap-mattress.jpg", "start": 42.11, "end": 46.36, "score_word": 133,
        "shots": [130, 133, 136, 140],
    },
    {
        "rank": 1, "name": "LUXURY KING BED", "title": ["LUXURY", "KING BED"], "score": 0.5, "accent": "#FFD15C",
        "image": "01-luxury-king-bed.jpg", "start": 46.36, "end": 53.60, "score_word": 151,
        "shots": [145, 151, 156, 162, 168], "winner": True,
    },
]

for tier in TIERS:
    tier["accent_rgb"] = rgb(tier["accent"])
    tier["score_start"] = WORDS[tier["score_word"]]["start"]
    tier["score_done"] = tier["score_start"] + 0.5
    cuts = []
    for i, wi in enumerate(tier["shots"]):
        start = tier["start"] if i == 0 else WORDS[wi]["start"]
        cuts.append(start)
    tier["shot_times"] = cuts

# Karaoke caption chunks: (word indices, line break indices)
CHUNK_DEFS = [
    ([15, 16, 17, 18], [[15, 16], [17, 18]]),
    ([19, 20], [[19, 20]]),
    ([21, 22, 23, 24], [[21, 22], [23, 24]]),
    ([25, 26], [[25, 26]]),
    ([27, 28, 29], [[27], [28, 29]]),
    ([30, 31, 32], [[30, 31, 32]]),
    ([33, 34, 35, 36], [[33, 34, 35], [36]]),
    ([37, 38, 39, 40, 41], [[37, 38, 39], [40, 41]]),
    ([42, 43, 44], [[42], [43, 44]]),
    ([45, 46, 47], [[45, 46, 47]]),
    ([48, 49, 50, 51], [[48, 49, 50], [51]]),
    ([52, 53, 54], [[52, 53, 54]]),
    ([55, 56, 57, 58], [[55, 56], [57, 58]]),
    ([59, 60, 61], [[59], [60, 61]]),
    ([62, 63, 64], [[62, 63, 64]]),
    ([65, 66, 67], [[65, 66, 67]]),
    ([68, 69], [[68, 69]]),
    ([70, 71], [[70, 71]]),
    ([72, 73, 74], [[72], [73, 74]]),
    ([75, 76, 77], [[75, 76, 77]]),
    ([78, 79, 80], [[78, 79, 80]]),
    ([81, 82, 83], [[81, 82, 83]]),
    ([84, 85, 86], [[84], [85, 86]]),
    ([87, 88, 89], [[87, 88, 89]]),
    ([90, 91], [[90, 91]]),
    ([92, 93], [[92, 93]]),
    ([94, 95], [[94, 95]]),
    ([96, 97, 98], [[96], [97, 98]]),
    ([99, 100, 101], [[99, 100, 101]]),
    ([102, 103], [[102, 103]]),
    ([104, 105, 106, 107], [[104, 105], [106, 107]]),
    ([108, 109, 110, 111, 112, 113], [[108, 109, 110], [111, 112, 113]]),
    ([114, 115, 116], [[114], [115, 116]]),
    ([117, 118, 119], [[117, 118, 119]]),
    ([120, 121], [[120, 121]]),
    ([122, 123, 124], [[122, 123, 124]]),
    ([125, 126, 127, 128, 129], [[125, 126, 127], [128, 129]]),
    ([130, 131, 132], [[130], [131, 132]]),
    ([133, 134, 135], [[133, 134, 135]]),
    ([136, 137, 138, 139], [[136, 137], [138, 139]]),
    ([140, 141, 142, 143, 144], [[140, 141], [142, 143, 144]]),
    ([145, 146, 147, 148, 149, 150], [[145], [146, 147, 148], [149, 150]]),
    ([151, 152, 153, 154, 155], [[151, 152, 153], [154, 155]]),
    ([156, 157, 158, 159, 160, 161], [[156, 157, 158, 159], [160, 161]]),
    ([162, 163], [[162, 163]]),
    ([164, 165, 166, 167], [[164, 165], [166, 167]]),
    ([168, 169, 170], [[168, 169, 170]]),
]

DISPLAY_OVERRIDE = {
    4: "HARD?", 16: "TEN:", 18: "FLOOR!", 27: "NINE:", 29: "SLAB!", 36: "FREEZER!",
    41: "LOT!", 42: "EIGHT:", 44: "ROCK!", 51: "CAVEMAN!", 58: "MARK!", 59: "SEVEN:",
    61: "PALLET!", 67: "STONE!", 68: "RUSTIC?", 69: "YES!", 70: "COMFORTABLE?", 71: "NO!",
    72: "SIX:", 74: "PLANK!", 80: "HERE!", 83: "NOT!", 84: "FIVE:", 86: "COT!", 91: "STEEL!",
    93: "MATTRESS!", 95: "SYMPATHY!", 96: "FOUR:", 98: "BED!", 103: "SQUEAKS!", 107: "CLOSE!",
    113: "BUNK!", 114: "THREE:", 116: "MATTRESS!", 121: "MIDNIGHT!", 124: "A.M.!", 129: "FLOOR!",
    130: "TWO:", 132: "MATTRESS!", 135: "ONE!", 139: "BACK!", 144: "MIDDLE!", 145: "NUMBER ONE:",
    150: "BED!", 155: "HARDNESS!", 161: "COMFORT!", 163: "SHEETS!", 167: "PILLOWS!", 170: "SPRAWL!",
}


def display_word(i: int) -> str:
    return DISPLAY_OVERRIDE.get(i, WORDS[i]["text"].upper().rstrip("."))


CHUNKS = []
for n, (indices, lines) in enumerate(CHUNK_DEFS):
    start = WORDS[indices[0]]["start"]
    end = WORDS[CHUNK_DEFS[n + 1][0][0]]["start"] if n + 1 < len(CHUNK_DEFS) else OUTRO_START
    CHUNKS.append({"indices": indices, "lines": lines, "start": start, "end": end})


# ---------------------------------------------------------------------------
# Imagery and overlays
# ---------------------------------------------------------------------------
def load_cover(path: Path, w: int, h: int) -> Image.Image:
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    nw, nh = int(math.ceil(sw * scale)), int(math.ceil(sh * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - w) // 2, (nh - h) // 2
    return im.crop((left, top, left + w, top + h))


def graded(im: Image.Image, contrast: float = 1.05, color: float = 1.04) -> Image.Image:
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    return im


BASE_W, BASE_H = 1350, 2400
TIER_BASE: dict[str, Image.Image] = {}
for t in TIERS:
    TIER_BASE[t["image"]] = graded(load_cover(IMAGES / t["image"], BASE_W, BASE_H))
INTRO_BASE = TIER_BASE["10-bare-floor.jpg"]
OUTRO_BASE = graded(load_cover(IMAGES / "01-luxury-king-bed.jpg", BASE_W, BASE_H), 1.03, 1.08)


def build_mosaic_base() -> Image.Image:
    canvas = Image.new("RGB", (BASE_W, BASE_H), INK)
    cols, rows = 4, 3
    gap = 12
    margin = 12
    tw = (BASE_W - margin * 2 - gap * (cols - 1)) // cols
    th = (BASE_H - margin * 2 - gap * (rows - 1)) // rows
    ordered = list(reversed(TIERS))  # 10 down to 1
    for i in range(cols * rows):
        col, row = i % cols, i // cols
        x = margin + col * (tw + gap)
        y = margin + row * (th + gap)
        if i < len(ordered):
            tile = load_cover(IMAGES / ordered[i]["image"], tw, th)
            tile = ImageEnhance.Brightness(tile).enhance(0.62)
        else:
            tile = Image.new("RGB", (tw, th), (22, 22, 30) if i == 10 else (48, 36, 12))
        canvas.paste(tile, (x, y))
    canvas = canvas.filter(ImageFilter.GaussianBlur(1.6))
    return canvas


MOSAIC_BASE = build_mosaic_base()
WHITE_IMG = Image.new("RGB", (W, H), (255, 255, 255))


def make_overlay(kind: str) -> Image.Image:
    ys = range(H)
    a_top = [0.0] * H
    a_bot = [0.0] * H
    a_flat = [0.0] * H
    for y in ys:
        if kind == "tier":
            a_top[y] = 228.0 * (1 - smooth((y - 430) / 240))
            a_bot[y] = 238.0 * smooth((y - 1210) / 300)
        elif kind == "hook":
            a_top[y] = 150.0 * (1 - smooth((y - 140) / 260))
            a_bot[y] = 236.0 * smooth((y - 1200) / 300)
        elif kind == "title":
            a_top[y] = 130.0 * (1 - smooth((y - 160) / 300))
            a_bot[y] = 242.0 * smooth((y - 1300) / 300)
            a_flat[y] = 95.0
        elif kind == "outro":
            a_top[y] = 215.0 * (1 - smooth((y - 210) / 250))
            a_bot[y] = 240.0 * smooth((y - 1300) / 300)
            a_flat[y] = 104.0
    arr = bytearray()
    for y in ys:
        t = a_top[y] / 255.0
        b = a_bot[y] / 255.0
        f = a_flat[y] / 255.0
        alpha = 1 - (1 - t) * (1 - b) * (1 - f)
        a = int(round(clamp(alpha) * 255))
        row = bytes((7, 7, 11, a)) * W
        arr.extend(row)
    return Image.frombytes("RGBA", (W, H), bytes(arr))


OVERLAYS = {kind: make_overlay(kind) for kind in ("tier", "hook", "title", "outro")}


def crop_bg(base: Image.Image, zoom: float, fx: float, fy: float, sx: float = 0.0, sy: float = 0.0) -> Image.Image:
    bw, bh = base.size
    ww = W / zoom
    wh = H / zoom
    cx = clamp(fx * bw + sx, ww / 2, bw - ww / 2)
    cy = clamp(fy * bh + sy, wh / 2, bh - wh / 2)
    box = (cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2)
    return base.resize((W, H), Image.Resampling.BICUBIC, box=box)


def apply_overlay(frame: Image.Image, kind: str) -> Image.Image:
    return Image.alpha_composite(frame.convert("RGBA"), OVERLAYS[kind]).convert("RGB")


def flash(frame: Image.Image, strength: float) -> Image.Image:
    if strength <= 0.004:
        return frame
    return Image.blend(frame, WHITE_IMG, clamp(strength, 0.0, 0.6))


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------
def tracked_width(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, tracking: float) -> float:
    if not text:
        return 0.0
    return sum(draw.textlength(ch, font=f) for ch in text) + tracking * (len(text) - 1)


def draw_tracked(draw: ImageDraw.ImageDraw, x: float, y: float, text: str, f: ImageFont.FreeTypeFont, fill, tracking: float,
                 align: str = "l", shadow: bool = False) -> float:
    total = tracked_width(draw, text, f, tracking)
    if align == "m":
        x -= total / 2
    elif align == "r":
        x -= total
    passes = [(4, 5, (0, 0, 0, 190)), (0, 0, fill)] if shadow else [(0, 0, fill)]
    for dx, dy, col in passes:
        cx, cy = x + dx, y + dy
        for ch in text:
            draw.text((cx, cy), ch, font=f, fill=col, anchor="la")
            cx += draw.textlength(ch, font=f) + tracking
    return total


def draw_mixed_line(draw: ImageDraw.ImageDraw, cx: float, y: float, segments: list[tuple[str, tuple[int, int, int]]],
                    f: ImageFont.FreeTypeFont, stroke: int = 8, shadow: bool = True) -> None:
    widths = [draw.textlength(txt, font=f) for txt, _ in segments]
    total = sum(widths)
    x = cx - total / 2
    if shadow:
        sx = x + 6
        for (txt, _), w in zip(segments, widths):
            draw.text((sx, y + 8), txt, font=f, fill=(0, 0, 0, 200), anchor="la")
            sx += w
    for (txt, col), w in zip(segments, widths):
        draw.text((x, y), txt, font=f, fill=col, anchor="la", stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        x += w


def fit_anton_size(draw: ImageDraw.ImageDraw, text: str, max_width: float, start: int, minimum: int = 40) -> int:
    for size in range(start, minimum - 1, -2):
        if draw.textlength(text, font=font(str(F_ANTON), size)) <= max_width:
            return size
    return minimum


# ---------------------------------------------------------------------------
# Background shots
# ---------------------------------------------------------------------------
PATTERNS = [
    (1.02, 1.21, (0.50, 0.47), (0.525, 0.51)),
    (1.24, 1.08, (0.60, 0.43), (0.55, 0.47)),
    (1.04, 1.22, (0.42, 0.55), (0.49, 0.51)),
    (1.22, 1.11, (0.60, 0.52), (0.51, 0.58)),
    (1.10, 1.27, (0.46, 0.43), (0.55, 0.48)),
]


def shot_frame(base: Image.Image, shot_idx: int, t: float, shot_start: float, winner: bool = False) -> Image.Image:
    p = clamp((t - shot_start) / 1.6)
    pe = ease_in_out(p)
    if winner:
        z0, z1, f0, f1 = (1.01, 1.17, (0.50, 0.48), (0.52, 0.50))
        if shot_idx % 2 == 1:
            z0, z1, f0, f1 = (1.18, 1.05, (0.55, 0.45), (0.50, 0.50))
    else:
        z0, z1, f0, f1 = PATTERNS[shot_idx % len(PATTERNS)]
    zoom = lerp(z0, z1, pe)
    fx = lerp(f0[0], f1[0], pe) + 0.01 * math.sin(t * 2.2 + shot_idx * 1.3)
    fy = lerp(f0[1], f1[1], pe) + 0.008 * math.sin(t * 1.8 + shot_idx * 0.7)
    dt = t - shot_start
    imp = math.exp(-dt * 17.0)
    zoom += 0.075 * imp
    amp = 11.0 * math.exp(-dt * 19.0)
    sx = amp * math.sin(dt * 95.0 + shot_idx * 1.9)
    sy = amp * math.cos(dt * 81.0 + shot_idx * 0.6)
    frame = crop_bg(base, zoom, fx, fy, sx, sy)
    return flash(frame, 0.25 * math.exp(-dt * 26.0))


# ---------------------------------------------------------------------------
# Tier UI and captions
# ---------------------------------------------------------------------------
def draw_tier_ui(draw: ImageDraw.ImageDraw, t: float, tier: dict) -> None:
    acc = tier["accent_rgb"]
    enter = ease_out((t - tier["start"]) / 0.24)
    xoff = -75 * (1 - enter)

    # top brand row
    draw_tracked(draw, 64, 62, "HARDEST BEDS", font(str(F_BLACK), 34), (255, 255, 255, 225), 3.0)
    right = f"RANK {tier['rank']} / 10"
    f_r = font(str(F_BLACK), 34)
    w_all = tracked_width(draw, right, f_r, 2.2)
    x_r = 1016 - w_all
    draw_tracked(draw, x_r, 62, "RANK ", f_r, (255, 255, 255, 225), 2.2)
    w_rank = tracked_width(draw, str(tier["rank"]), f_r, 2.2)
    x_rank = x_r + tracked_width(draw, "RANK ", f_r, 2.2)
    draw_tracked(draw, x_rank, 62, str(tier["rank"]), f_r, acc, 2.2)
    draw_tracked(draw, x_rank + w_rank, 62, " / 10", f_r, (255, 255, 255, 225), 2.2)
    draw.line((64, 111, 1016, 111), fill=(255, 255, 255, 70), width=2)

    # tier label + title
    tag = "TIER 01  •  WINNER" if tier.get("winner") else f"TIER {tier['rank']:02d}"
    draw_tracked(draw, 64 + xoff, 136, tag, font(str(F_BLACK), 35), acc, 4.0)
    f_title = font(str(F_ANTON), 108)
    y0 = 178
    lh = 95
    for i, line in enumerate(tier["title"]):
        fill = WHITE if i == 0 else acc
        draw.text((64 + xoff + 5, y0 + i * lh + 7), line, font=f_title, fill=(0, 0, 0, 190), anchor="la")
        draw.text((64 + xoff, y0 + i * lh), line, font=f_title, fill=fill, anchor="la")

    # score card
    cx0, cy0, cx1, cy1 = 704, 150, 1016, 398
    p_done = clamp((t - tier["score_done"]) / 0.45)
    bump = 6.0 * math.exp(-max(0.0, t - tier["score_done"]) * 12.0) if t >= tier["score_done"] else 0.0
    bx0, by0, bx1, by1 = cx0 - bump, cy0 - bump, cx1 + bump, cy1 + bump
    draw.rounded_rectangle((bx0, by0, bx1, by1), radius=28, fill=(8, 8, 13, 192), outline=(*acc, 255), width=3)
    if tier.get("winner"):
        draw.rounded_rectangle((760, 128, 960, 170), radius=21, fill=(*acc, 255))
        draw_tracked(draw, 860, 134, "WINNER", font(str(F_BLACK), 30), (8, 8, 12, 255), 3.5, "m")
        label_y = 176
    else:
        label_y = 168
    draw_tracked(draw, 860, label_y, "HARDNESS", font(str(F_BLACK), 27), (*acc, 255), 3.2, "m")
    if t < tier["score_start"]:
        draw.text((860, 294), "?", font=font(str(F_ANTON), 128), fill=(150, 150, 162, 220), anchor="mm")
    else:
        p = ease_out((t - tier["score_start"]) / 0.5)
        shown = tier["score"] * p
        pop = 1.0 + (0.11 * math.exp(-max(0.0, t - tier["score_done"]) * 12.0) if t >= tier["score_done"] else 0.0)
        size = min(148, int(132 * pop))
        txt = f"{shown:.1f}"
        draw.text((866, 302), txt, font=font(str(F_ANTON), size), fill=(0, 0, 0, 180), anchor="mm")
        draw.text((860, 294), txt, font=font(str(F_ANTON), size), fill=(*acc, 255), anchor="mm")
    draw_tracked(draw, 860, 356, "/ 10", font(str(F_BLACK), 29), (255, 255, 255, 225), 2.0, "m")

    # meter
    fill_score = 0.0
    if t >= tier["score_start"]:
        fill_score = tier["score"] * ease_out((t - tier["score_start"]) / 0.5)
    x0, x1, y0m, hh = 64, 1016, 420, 32
    gap = 8
    seg_w = (x1 - x0 - gap * 9) / 10.0
    for i in range(10):
        sx0 = x0 + i * (seg_w + gap)
        sx1 = sx0 + seg_w
        draw.rounded_rectangle((sx0, y0m, sx1, y0m + hh), radius=7, fill=(255, 255, 255, 42))
        frac = clamp(fill_score - i)
        if frac > 0.01:
            draw.rounded_rectangle((sx0, y0m, sx0 + max(8, seg_w * frac), y0m + hh), radius=7, fill=(*acc, 255))
    if tier.get("winner"):
        draw_tracked(draw, 64, 460, "0.5 HARDNESS", font(str(F_BOLD), 24), (*acc, 255), 2.0)
        draw_tracked(draw, 1016, 460, "10/10 COMFORT", font(str(F_BOLD), 24), (*acc, 255), 2.0, "r")
    else:
        draw_tracked(draw, 64, 460, "SOFT", font(str(F_BOLD), 24), (255, 255, 255, 175), 2.2)
        draw_tracked(draw, 1016, 460, "BRUTAL", font(str(F_BOLD), 24), (255, 255, 255, 175), 2.2, "r")
    draw_tracked(draw, 540, 460, "HARDNESS METER", font(str(F_BOLD), 24), (255, 255, 255, 130), 2.2, "m")


def caption_font_size(draw: ImageDraw.ImageDraw, chunk: dict) -> int:
    for size in (118, 110, 102, 94, 86, 78, 70):
        f = font(str(F_ANTON), size)
        ok = True
        for line in chunk["lines"]:
            text = " ".join(display_word(i) for i in line)
            if draw.textlength(text, font=f) > 956:
                ok = False
                break
        if ok:
            return size
    return 70


def draw_caption(draw: ImageDraw.ImageDraw, t: float, tier: dict) -> None:
    if t < 4.20 or t >= OUTRO_START:
        return
    chunk = None
    for c in CHUNKS:
        if c["start"] <= t < c["end"]:
            chunk = c
            break
    if chunk is None:
        return
    acc = tier["accent_rgb"]
    size = caption_font_size(draw, chunk)
    f_base = font(str(F_ANTON), size)
    line_h = size * 0.90
    n_lines = len(chunk["lines"])
    block_h = line_h * n_lines
    p_in = ease_out((t - chunk["start"]) / 0.13)
    slide = (1 - p_in) * 42
    top_y = 1502 - block_h / 2 + slide + line_h * 0.5

    active = None
    for idx in chunk["indices"]:
        if WORDS[idx]["start"] <= t:
            active = idx

    # accent progress tick above the caption block
    bar_w = 104 * p_in
    draw.rounded_rectangle((540 - bar_w / 2, top_y - line_h * 0.5 - 34, 540 + bar_w / 2, top_y - line_h * 0.5 - 24),
                           radius=5, fill=(*acc, 255))

    for li, line in enumerate(chunk["lines"]):
        cy = top_y + li * line_h
        word_gap = draw.textlength(" ", font=f_base) * 0.95
        widths = [draw.textlength(display_word(i), font=f_base) for i in line]
        total = sum(widths) + word_gap * (len(line) - 1)
        x = 540 - total / 2
        for wi, w in zip(line, widths):
            wcx = x + w / 2
            txt = display_word(wi)
            if wi == active:
                age = t - WORDS[wi]["start"]
                pop = 1.065 + 0.07 * math.exp(-age * 14.0)
                f_act = font(str(F_ANTON), int(size * pop))
                draw.text((wcx + 5, cy + 7 - 6), txt, font=f_act, fill=(0, 0, 0, 195), anchor="mm")
                draw.text((wcx, cy - 6), txt, font=f_act, fill=(*acc, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, 255))
            elif active is None or wi > active:
                fill = (255, 255, 255, 138)
                draw.text((wcx, cy), txt, font=f_base, fill=(0, 0, 0, 150), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 150))
                draw.text((wcx, cy), txt, font=f_base, fill=fill, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 140))
            else:
                draw.text((wcx + 4, cy + 6), txt, font=f_base, fill=(0, 0, 0, 195), anchor="mm")
                draw.text((wcx, cy), txt, font=f_base, fill=(*WHITE, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
            x += w + word_gap


# ---------------------------------------------------------------------------
# Intro, title, outro
# ---------------------------------------------------------------------------
def render_intro_frame(t: float) -> Image.Image:
    draw = None
    if t < 1.08:
        p = clamp(t / 1.08)
        pe = ease_in_out(p)
        zoom = lerp(1.04, 1.26, pe) + 0.09 * math.exp(-t * 22)
        fx = lerp(0.50, 0.53, pe) + 0.012 * math.sin(t * 2.6)
        fy = lerp(0.50, 0.44, pe)
        sx = 12 * math.exp(-t * 18) * math.sin(t * 95)
        sy = 10 * math.exp(-t * 18) * math.cos(t * 78)
        frame = crop_bg(INTRO_BASE, zoom, fx, fy, sx, sy)
        frame = flash(frame, 0.34 * math.exp(-t * 26))
        frame = apply_overlay(frame, "hook")
        draw = ImageDraw.Draw(frame, "RGBA")
        acc = (255, 75, 43)
        p1 = ease_back(t / 0.22, 2.2)
        dy1 = (1 - p1) * 55
        draw_mixed_line(draw, 540, 742 + dy1, [("THINK YOUR", WHITE)], font(str(F_ANTON), 128), 9)
        p2 = ease_back((t - 0.10) / 0.24, 2.0)
        dy2 = (1 - p2) * 80
        draw_mixed_line(draw, 540, 882 + dy2, [("BED IS ", WHITE), ("HARD?", acc)], font(str(F_ANTON), 188), 11)
        if t > 0.18:
            lw = 880 * ease_out((t - 0.18) / 0.28)
            draw.rounded_rectangle((540 - lw / 2, 1162, 540 + lw / 2, 1186), radius=12, fill=(*acc, 255))
        draw_tracked(draw, 540, 1528 + (1 - ease_out(t / 0.3)) * 30, "THE HARDEST BED COUNTDOWN", font(str(F_BLACK), 38),
                     (255, 255, 255, 225), 4.0, "m", shadow=True)
        return frame

    if t < 2.09:
        lt = t - 1.08
        p = clamp(lt / 1.01)
        pe = ease_in_out(p)
        zoom = lerp(1.27, 1.08, pe) + 0.08 * math.exp(-lt * 22)
        fx = lerp(0.54, 0.49, pe)
        fy = lerp(0.42, 0.56, pe)
        sx = 12 * math.exp(-lt * 18) * math.sin(lt * 95)
        sy = 10 * math.exp(-lt * 18) * math.cos(lt * 78)
        frame = crop_bg(INTRO_BASE, zoom, fx, fy, sx, sy)
        frame = flash(frame, 0.30 * math.exp(-lt * 26))
        frame = apply_overlay(frame, "hook")
        draw = ImageDraw.Draw(frame, "RGBA")
        acc = rgb("#FFB000")
        p1 = ease_back(lt / 0.20, 2.2)
        draw_mixed_line(draw, 540, 760 + (1 - p1) * 55, [("YOU HAVE", WHITE)], font(str(F_ANTON), 142), 9)
        p2 = ease_back((lt - 0.10) / 0.24, 2.0)
        draw_mixed_line(draw, 540, 918 + (1 - p2) * 85, [("NO IDEA.", acc)], font(str(F_ANTON), 202), 11)
        if lt > 0.16:
            lw = 760 * ease_out((lt - 0.16) / 0.26)
            draw.rounded_rectangle((540 - lw / 2, 1188, 540 + lw / 2, 1210), radius=11, fill=(*acc, 255))
        draw_tracked(draw, 540, 1528, "TEN SLEEPING SPOTS", font(str(F_BLACK), 40), (255, 255, 255, 210), 5.0, "m", shadow=True)
        return frame

    # title card
    lt = t - 2.09
    p = clamp(lt / 2.11)
    pe = ease_in_out(p)
    zoom = 1.035 + 0.07 * pe + 0.065 * math.exp(-lt * 18)
    fx = 0.50 + 0.012 * math.sin(t * 1.7)
    fy = 0.50 + 0.008 * math.cos(t * 1.4)
    sx = 10 * math.exp(-lt * 20) * math.sin(lt * 90)
    sy = 8 * math.exp(-lt * 20) * math.cos(lt * 72)
    frame = crop_bg(MOSAIC_BASE, zoom, fx, fy, sx, sy)
    frame = flash(frame, 0.32 * math.exp(-lt * 25))
    frame = apply_overlay(frame, "title")
    draw = ImageDraw.Draw(frame, "RGBA")
    acc = rgb("#FFD15C")
    hot = rgb("#FF7A1A")

    # top label
    p0 = ease_out(lt / 0.22)
    draw_tracked(draw, 540, 138 + (1 - p0) * -30, "THE HARDEST BED COUNTDOWN", font(str(F_BLACK), 50), (*acc, 255), 3.6, "m", shadow=True)
    draw_tracked(draw, 540, 208, "TEN SLEEPING SPOTS  •  BRUTAL TO BLISS", font(str(F_BOLD), 27), (255, 255, 255, 190), 3.4, "m")

    # title lines
    line_specs = [
        ([("WHAT ", WHITE), ("BED", acc)], 190, 560, 0.00, 590),
        ([("ARE YOU", WHITE)], 190, 750, 0.16, 760),
        ([("SLEEPING IN?", WHITE)], 158, 948, 0.34, 1000),
    ]
    for segs, size, y, delay, maxw in line_specs:
        full = "".join(s for s, _ in segs)
        fit = fit_anton_size(draw, full, maxw, size)
        pp = ease_back((lt - delay) / 0.28, 1.9)
        if lt < delay:
            continue
        dy = (1 - pp) * 85
        draw_mixed_line(draw, 540, y + dy, segs, font(str(F_ANTON), fit), 11)
    # accent underline
    if lt > 0.45:
        lw = 360 * ease_out((lt - 0.45) / 0.3)
        draw.rounded_rectangle((540 - lw / 2, 1146, 540 + lw / 2, 1166), radius=10, fill=(*hot, 255))

    # rank pills appear with "Brutal to bliss"
    lt2 = t - 3.22
    if lt2 >= 0:
        pp = ease_back(lt2 / 0.24, 1.8)
        y = 1238 + (1 - pp) * 45
        # left filled pill
        draw.rounded_rectangle((170, y, 520, y + 96), radius=48, fill=(*acc, 255))
        draw_tracked(draw, 345, y + 14, "RANKED  10 TO 1", font(str(F_BLACK), 45), (8, 8, 12, 255), 2.2, "m")
        # right outlined pill
        draw.rounded_rectangle((544, y, 910, y + 96), radius=48, fill=(8, 8, 12, 185), outline=(*acc, 255), width=3)
        draw_tracked(draw, 727, y + 22, "THE HARDEST BEDS", font(str(F_BLACK), 38), (*WHITE, 255), 2.0, "m")
        draw_tracked(draw, 540, 1432, "HOW HARD IS YOUR BED?", font(str(F_BLACK), 34), (255, 255, 255, 200), 4.0, "m", shadow=True)

    # decorative hazard strips at very top and bottom
    for y in (0, 1888):
        for i in range(-2, 20):
            x = i * 64 + int((t * 40) % 64)
            draw.polygon([(x, y), (x + 34, y), (x + 22, y + 32), (x - 12, y + 32)], fill=(*acc, 95))
    return frame


def render_outro_frame(t: float) -> Image.Image:
    lt = t - OUTRO_START
    p = clamp(lt / 5.2)
    pe = ease_in_out(p)
    zoom = lerp(1.02, 1.14, pe) + 0.075 * math.exp(-lt * 17)
    fx = 0.50 + 0.010 * math.sin(t * 1.7)
    fy = lerp(0.48, 0.50, pe)
    sx = 11 * math.exp(-lt * 18) * math.sin(lt * 90)
    sy = 9 * math.exp(-lt * 18) * math.cos(lt * 75)
    frame = crop_bg(OUTRO_BASE, zoom, fx, fy, sx, sy)
    # warm glow overlay
    frame = Image.blend(frame, Image.new("RGB", (W, H), (70, 42, 8)), 0.06)
    frame = flash(frame, 0.26 * math.exp(-lt * 24))
    frame = apply_overlay(frame, "outro")
    draw = ImageDraw.Draw(frame, "RGBA")
    gold = rgb("#FFD15C")
    gold_soft = rgb("#FFE7A3")

    # drifting gold sparkles
    import random
    rnd = random.Random(44)
    for _ in range(28):
        bx, by = rnd.uniform(40, 1040), rnd.uniform(120, 1800)
        phase, speed = rnd.uniform(0, 6.28), rnd.uniform(0.5, 1.3)
        tw = 0.5 + 0.5 * math.sin(phase + t * speed * 2.2)
        yy = (by - lt * rnd.uniform(6, 20)) % 1800 + 80
        r = rnd.uniform(2.5, 5.5) * (0.6 + 0.5 * tw)
        a = int(60 + 150 * tw)
        draw.ellipse((bx - r, yy - r, bx + r, yy + r), fill=(*gold_soft, a))

    # header
    p0 = ease_out(lt / 0.22)
    draw_tracked(draw, 540, 120 + (1 - p0) * -25, "THE FINAL QUESTION", font(str(F_BLACK), 42), (*gold, 255), 4.5, "m", shadow=True)

    # winner pill
    p_b = ease_out((lt - 0.15) / 0.3)
    if p_b > 0:
        draw.rounded_rectangle((150, 190, 930, 252), radius=31, fill=(8, 8, 12, 188), outline=(*gold, 255), width=3)
        draw_tracked(draw, 540, 201, "WINNER: LUXURY KING BED  •  0.5/10 HARDNESS", font(str(F_BLACK), 29), (*gold_soft, 255), 2.0, "m")

    # big closing question, line-by-line on the voice words
    q_lines = [
        ([("WHAT ", WHITE), ("BED", gold)], 196, 438, 0.00, 650),
        ([("ARE YOU", WHITE)], 196, 640, 0.27, 850),
        ([("SLEEPING IN?", gold_soft)], 166, 850, 0.42, 1010),
    ]
    for segs, size, y, delay, maxw in q_lines:
        if lt < delay:
            continue
        full = "".join(s for s, _ in segs)
        fit = fit_anton_size(draw, full, maxw, size)
        pp = ease_back((lt - delay) / 0.28, 1.9)
        dy = (1 - pp) * 88
        draw_mixed_line(draw, 540, y + dy, segs, font(str(F_ANTON), fit), 11)

    if lt > 0.5:
        lw = 460 * ease_out((lt - 0.5) / 0.35)
        draw.rounded_rectangle((540 - lw / 2, 1064, 540 + lw / 2, 1086), radius=11, fill=(*gold, 255))

    # comment callout
    lt_c = t - 54.69
    if lt_c >= 0:
        pp = ease_back(lt_c / 0.26, 1.8)
        dy = (1 - pp) * 60
        y0, y1 = 1168 + dy, 1388 + dy
        draw.rounded_rectangle((68, y0, 1012, y1), radius=36, fill=(8, 8, 12, 198), outline=(*gold, 255), width=4)
        draw_tracked(draw, 540, y0 + 28, "COMMENT YOUR", font(str(F_BLACK), 42), (*gold, 255), 4.0, "m")
        f_big = font(str(F_ANTON), 98)
        draw.text((540, y0 + 140), "HARDNESS SCORE", font=f_big, fill=(*WHITE, 255), anchor="mm")
        draw.text((540, y0 + 140), "HARDNESS SCORE", font=f_big, fill=(*WHITE, 255), anchor="mm", stroke_width=1, stroke_fill=(*WHITE, 255))
        draw_tracked(draw, 540, y0 + 188, "FROM 1 TO 10 BELOW", font(str(F_BOLD), 28), (255, 255, 255, 185), 3.0, "m")
        # down arrow
        ax, ay = 962, y0 + 62
        draw.polygon([(ax - 22, ay - 22), (ax + 22, ay - 22), (ax + 22, ay + 4), (ax + 40, ay + 4), (ax, ay + 42), (ax - 40, ay + 4), (ax - 22, ay + 4)],
                     fill=(*gold, 255))

    # follow button
    lt_f = t - 56.35
    if lt_f >= 0:
        pp = ease_back(lt_f / 0.26, 1.8)
        bw = 790 * min(1.0, pp) if pp < 1.0 else 790
        bh = 128
        cx0, cx1 = 540 - bw / 2, 540 + bw / 2
        cy0, cy1 = 1452 + (1 - min(1.0, pp)) * 35, 1452 + (1 - min(1.0, pp)) * 35 + bh
        draw.rounded_rectangle((cx0, cy0, cx1, cy1), radius=64, fill=(*gold, 255))
        if pp > 0.6:
            draw_tracked(draw, 540, cy0 + 30, "FOLLOW FOR MORE RANKINGS", font(str(F_BLACK), 51), (8, 8, 12, 255), 1.8, "m")
        # small sparkle ticks on both sides
        if lt_f > 0.2:
            for side in (-1, 1):
                bx = 540 + side * 444
                by = 1516
                draw.polygon([(bx, by - 22), (bx + 7, by - 7), (bx + 22, by), (bx + 7, by + 7), (bx, by + 22), (bx - 7, by + 7), (bx - 22, by), (bx - 7, by - 7)],
                             fill=(*gold_soft, 240))

    # footer brand line
    draw_tracked(draw, 540, 1700, "HARDEST BED COUNTDOWN  •  RANKED 10 TO 1", font(str(F_BLACK), 28), (255, 255, 255, 175), 3.0, "m", shadow=True)
    draw_tracked(draw, 540, 1750, "WHAT BED ARE YOU SLEEPING IN?", font(str(F_BOLD), 25), (*gold, 225), 3.6, "m", shadow=True)
    return frame


# ---------------------------------------------------------------------------
# Main frame dispatcher
# ---------------------------------------------------------------------------
def tier_at(t: float) -> dict:
    for tier in TIERS:
        if tier["start"] <= t < tier["end"]:
            return tier
    return TIERS[-1]


def render_frame(t: float) -> Image.Image:
    if t < 4.20:
        return render_intro_frame(t)
    if t >= OUTRO_START:
        return render_outro_frame(t)
    tier = tier_at(t)
    starts = tier["shot_times"]
    shot_idx = 0
    for i, s in enumerate(starts):
        if t >= s - 1e-6:
            shot_idx = i
    frame = shot_frame(TIER_BASE[tier["image"]], shot_idx, t, starts[shot_idx], bool(tier.get("winner")))
    frame = apply_overlay(frame, "tier")
    draw = ImageDraw.Draw(frame, "RGBA")
    draw_tier_ui(draw, t, tier)
    draw_caption(draw, t, tier)
    # bottom tiny brand line
    draw_tracked(draw, 64, 1824, "HARDEST BEDS  •  HARDNESS METER", font(str(F_BOLD), 23), (255, 255, 255, 125), 3.0)
    draw_tracked(draw, 1016, 1824, f"{tier['rank']:02d} / 10", font(str(F_BLACK), 23), (*tier["accent_rgb"], 190), 2.5, "r")
    return frame


def render_stills(times: list[float], target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    for t in times:
        frame = render_frame(t)
        out = target_dir / f"frame-{t:05.2f}.jpg"
        frame.save(out, quality=92)
        print("still", out.name, f"{t:.2f}s")


def render_video(output: Path, audio: Path, crf: int = 22, preset: str = "medium", start: float = 0.0, end: float = DUR,
                 preview_only: bool = False) -> None:
    if preview_only:
        output = CARDS / "preview.mp4"
    f0 = int(round(start * FPS))
    f1 = int(round(end * FPS))
    ff_cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-ss", f"{start:.3f}", "-t", f"{(f1 - f0) / FPS:.3f}", "-i", str(audio),
        "-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.0:LRA=9[a]",
        "-map", "0:v:0", "-map", "[a]",
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-level", "4.2", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", str(output),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    try:
        for n, fi in enumerate(range(f0, f1)):
            t = fi / FPS
            frame = render_frame(t)
            proc.stdin.write(frame.tobytes())
            if n % 120 == 0:
                elapsed = time.time() - t_start
                rate = n / max(elapsed, 0.001)
                print(f"frame {n}/{f1 - f0}  t={t:5.2f}s  {rate:4.1f} fps  elapsed {elapsed:5.0f}s", flush=True)
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise SystemExit(f"ffmpeg failed with exit code {rc}")
    except BrokenPipeError:
        raise SystemExit(f"ffmpeg pipe closed early; exit code {proc.wait()}")
    print(f"rendered {f1 - f0} frames in {time.time() - t_start:.1f}s -> {output}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", help="comma-separated times to render as JPEG stills")
    ap.add_argument("--stills-dir", default=str(CARDS))
    ap.add_argument("--render", action="store_true", help="render the final MP4")
    ap.add_argument("--preview", action="store_true", help="render a short preview only")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=DUR)
    ap.add_argument("--crf", type=int, default=22)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--output", default=str(FINAL))
    ap.add_argument("--audio", default=str(AUDIO / "mix.wav"))
    args = ap.parse_args()
    if args.stills:
        times = [float(x) for x in args.stills.split(",")]
        render_stills(times, Path(args.stills_dir))
    if args.preview:
        render_video(Path(args.output), Path(args.audio), crf=args.crf, preset="veryfast", start=args.start, end=args.end, preview_only=True)
    elif args.render:
        render_video(Path(args.output), Path(args.audio), crf=args.crf, preset=args.preset, start=args.start, end=args.end)


if __name__ == "__main__":
    main()
