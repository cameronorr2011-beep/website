#!/usr/bin/env python3
"""Render "Tablets, Explained" (1080x1920, 30 fps) frame by frame with Pillow + FFmpeg."""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "source"
IMG = SRC / "images"
FONTS = SRC / "fonts"
AUDIO = SRC / "audio"
QA = SRC / "qa"
REPO = ROOT.parents[1]
ASSETS = REPO / ".assets"
OUT = ROOT / "tablets-explained.mp4"

W, H, FPS = 1080, 1920, 30
WHITE = (255, 255, 255)
INK = (7, 9, 16)
F_ANTON = str(FONTS / "Anton-Regular.ttf")
F_BLACK = str(FONTS / "BarlowCondensed-Black.ttf")
F_BOLD = str(FONTS / "BarlowCondensed-Bold.ttf")
F_MED = str(FONTS / "BarlowCondensed-Medium.ttf")

DATA = json.loads((SRC / "data" / "tablets.json").read_text())
TL = json.loads((SRC / "data" / "timeline.json").read_text())
KG = json.loads((SRC / "data" / "kaggle-stats.json").read_text())
TOTAL = TL["total"]
CUES = TL["cues"]
SECS = {s["name"]: s for s in TL["sections"]}
CARDS = DATA["cards"]
CARD_SEC = {}
for c in CARDS:
    for name in SECS:
        if name.startswith(f"{c['num']:02d}-"):
            CARD_SEC[c["num"]] = SECS[name]
MAX_PRICE = max(c["price"] for c in CARDS)


# --------------------------------------------------------------------------- helpers
@lru_cache(maxsize=1024)
def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, max(6, int(size)))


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


def rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore


def mixc(a, b, p: float):
    return tuple(int(round(lerp(a[i], b[i], p))) for i in range(3))


def rgba(c, a=255):
    return (c[0], c[1], c[2], int(clamp(a, 0, 255)))


def text_w(draw, text: str, f) -> float:
    return draw.textlength(text, font=f)


def fit_font(draw, text: str, path: str, max_w: float, start: int, minimum: int = 18, tracking: float = 0.0):
    size = start
    while size > minimum:
        f = font(path, size)
        w = text_w(draw, text, f) + tracking * max(0, len(text) - 1)
        if w <= max_w:
            return f
        size -= 2
    return font(path, minimum)


def fit_lines(draw, lines: list[str], path: str, max_w: float, start: int, minimum: int = 24, max_h: float | None = None, lh: float = 0.92):
    size = start
    while size > minimum:
        f = font(path, size)
        ok = all(text_w(draw, l, f) <= max_w for l in lines)
        if ok and max_h is not None and size * lh * len(lines) > max_h:
            ok = False
        if ok:
            return f
        size -= 2
    return font(path, minimum)


def draw_tracked(draw, x: float, y: float, text: str, f, fill, tracking: float = 0.0, align: str = "l", shadow: bool = False) -> float:
    tw = sum(text_w(draw, ch, f) for ch in text) + tracking * max(0, len(text) - 1)
    if align == "m":
        x -= tw / 2
    elif align == "r":
        x -= tw
    passes = [(4, 5, (0, 0, 0, 170)), (0, 0, fill)] if shadow else [(0, 0, fill)]
    for dx, dy, col in passes:
        cx, cy = x + dx, y + dy
        for ch in text:
            draw.text((cx, cy), ch, font=f, fill=col, anchor="la")
            cx += text_w(draw, ch, f) + tracking
    return tw


def rounded_mask(size, radius: int) -> Image.Image:
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def load_rgb(path: Path) -> Image.Image:
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (0, 0, 0, 0))
        return Image.alpha_composite(bg, im).convert("RGB"), im.split()[-1]
    return im.convert("RGB"), None


def cover(im: Image.Image, w: int, h: int) -> Image.Image:
    sw, sh = im.size
    s = max(w / sw, h / sh)
    nw, nh = int(math.ceil(sw * s)), int(math.ceil(sh * s))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    return im.crop(((nw - w) // 2, (nh - h) // 2, (nw - w) // 2 + w, (nh - h) // 2 + h))


# --------------------------------------------------------------------------- background plates
def make_bg_texture() -> Image.Image:
    """PBR metal texture from the asset library, darkened for a studio backdrop."""
    tex_path = ASSETS / "textures" / "polyhaven" / "metal_plate" / "4k" / "metal_plate_diff_4k.jpg"
    if tex_path.exists():
        tex = Image.open(tex_path).convert("L")
        tex = cover(tex, W, H).filter(ImageFilter.GaussianBlur(0.6))
        arr = (np.asarray(tex, dtype=np.float32) / 255.0)
        arr = (arr - arr.mean()) * 0.22  # subtle
        out = np.zeros((H, W, 3), dtype=np.float32)
        base = np.array([9, 12, 22], dtype=np.float32)
        out[:] = base
        out += (arr * 26.0)[:, :, None]
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
    return Image.new("RGB", (W, H), (9, 12, 22))


def radial_glow(arr: np.ndarray, cx: float, cy: float, sx: float, sy: float, color, strength: float) -> None:
    ys = np.arange(H, dtype=np.float32)[:, None]
    xs = np.arange(W, dtype=np.float32)[None, :]
    g = np.exp(-(((xs - cx) / sx) ** 2 + ((ys - cy) / sy) ** 2)).astype(np.float32) * strength
    for i in range(3):
        arr[:, :, i] += g * color[i]


BG_TEX = make_bg_texture()
BG_TEX_NP = np.asarray(BG_TEX, dtype=np.float32)


def make_stage_bg(accent, accent2, glow_y=690.0) -> Image.Image:
    arr = BG_TEX_NP.copy()
    radial_glow(arr, 540, glow_y, 520, 380, accent, 0.22)
    radial_glow(arr, 120, 150, 420, 420, accent2, 0.10)
    radial_glow(arr, 980, 1800, 460, 460, accent, 0.10)
    # vignette
    ys = np.arange(H, dtype=np.float32)[:, None]
    xs = np.arange(W, dtype=np.float32)[None, :]
    v = 1.0 - 0.35 * (((xs - 540) / 720) ** 2 + ((ys - 960) / 1250) ** 2)
    arr *= np.clip(v, 0.55, 1.0)[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def draw_grid(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, step: int, col) -> None:
    for x in range(x0, x1 + 1, step):
        draw.line((x, y0, x, y1), fill=col, width=1)
    for y in range(y0, y1 + 1, step):
        draw.line((x0, y, x1, y), fill=col, width=1)


# --------------------------------------------------------------------------- product image prep
STAGE = (44, 420, 1036, 980)  # stage panel
PROD_BOX = (64, 438, 1016, 962)  # product area inside stage
PROD_W = PROD_BOX[2] - PROD_BOX[0]
PROD_H = PROD_BOX[3] - PROD_BOX[1]


def prep_product(filename: str, box_w: int = PROD_W, box_h: int = PROD_H):
    """Return (rgba_or_rgb image, light_bg flag, (w,h))."""
    path = IMG / filename
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        alpha = im.split()[-1]
        has_alpha = alpha.getextrema()[0] < 250
        rgbim = Image.new("RGB", im.size, (0, 0, 0))
        rgbim.paste(im, mask=alpha)
        corners = [rgbim.getpixel((2, 2)), rgbim.getpixel((im.width - 3, 2))]
    else:
        rgbim = im.convert("RGB")
        has_alpha = False
        corners = [rgbim.getpixel((2, 2)), rgbim.getpixel((rgbim.width - 3, 2))]
    light = (not has_alpha) and sum(sum(c) for c in corners) / 6 > 150
    # crop black borders for dark-bg product renders (legion)
    if not light and not has_alpha:
        arr = np.asarray(rgbim.convert("L"))
        ys, xs = np.where(arr > 18)
        if len(xs) > 100:
            pad = 6
            rgbim = rgbim.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(rgbim.width, xs.max() + pad), min(rgbim.height, ys.max() + pad)))
            if im.mode in ("RGBA", "LA", "P"):
                alpha = alpha.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(im.width, xs.max() + pad), min(im.height, ys.max() + pad)))
    sw, sh = rgbim.size
    s = min(box_w / sw, box_h / sh)
    nw, nh = max(1, int(sw * s)), max(1, int(sh * s))
    rgbim = rgbim.resize((nw, nh), Image.Resampling.LANCZOS)
    mask = rounded_mask((nw, nh), max(8, int(min(nw, nh) * 0.06)))
    out = rgbim.convert("RGBA")
    out.putalpha(mask)
    return out, light


# --------------------------------------------------------------------------- karaoke captions
def display_word(text: str) -> str:
    t = text.upper().strip()
    t = t.rstrip(".,;:")
    return t


def build_chunks(words: list[dict], start: float, end: float):
    toks = [{"text": w["text"], "start": w["start"], "end": w["end"], "abs": display_word(w["text"])} for w in words]
    chunks = []
    i = 0
    n = len(toks)
    while i < n:
        # grow a chunk until 6 spoken words or ~26 displayed chars, max 2 lines
        cur = []
        chars = 0
        while i < n and len(cur) < 6:
            w = toks[i]
            add = len(w["abs"]) + 1
            if cur and (chars + add > 24 or len(cur) >= 4 and len(" ".join(x["abs"] for x in cur + [w])) > 24):
                break
            cur.append(w)
            chars += add
            i += 1
        # split into lines of at most 2
        if len(cur) <= 2:
            lines = [cur]
        elif len(cur) <= 4:
            half = (len(cur) + 1) // 2
            lines = [cur[:half], cur[half:]]
        else:
            lines = [cur[:3], cur[3:]]
        c_start = cur[0]["start"]
        c_end = toks[i]["start"] if i < n else end
        chunks.append({"lines": lines, "start": c_start, "end": max(c_start + 0.25, c_end)})
    return chunks


CARD_CHUNKS = {}
for c in CARDS:
    sec = CARD_SEC[c["num"]]
    CARD_CHUNKS[c["num"]] = build_chunks(sec["words"], sec["start"], sec["end"] + 0.3)


def draw_captions(frame: Image.Image, t: float, chunks, accent, y_center: float = 1700.0, max_w: float = 960.0) -> None:
    d = ImageDraw.Draw(frame, "RGBA")
    ch = None
    for c in chunks:
        if c["start"] <= t < c["end"]:
            ch = c
            break
    if ch is None:
        return
    flat = [w for line in ch["lines"] for w in line]
    # fit font
    size = 104
    while size > 52:
        f = font(F_ANTON, size)
        if all(sum(text_w(d, w["abs"], f) for w in line) + 0.28 * size * (len(line) - 1) <= max_w for line in ch["lines"]):
            break
        size -= 4
    f_base = font(F_ANTON, size)
    lh = size * 0.98
    n_lines = len(ch["lines"])
    block_h = lh * n_lines
    pin = ease_out((t - ch["start"]) / 0.12)
    slide = (1 - pin) * 26
    top = y_center - block_h / 2 + slide
    active = None
    for w in flat:
        if w["start"] <= t:
            active = w
    for li, line in enumerate(ch["lines"]):
        cy = top + li * lh + lh * 0.5
        gap = 0.28 * size
        widths = [text_w(d, w["abs"], f_base) for w in line]
        total = sum(widths) + gap * (len(line) - 1)
        x = 540 - total / 2
        for w, wd in zip(line, widths):
            cx = x + wd / 2
            if w is active:
                age = t - w["start"]
                pop = 1.06 + 0.08 * math.exp(-age * 14.0)
                fa = font(F_ANTON, int(size * pop))
                d.text((cx + 5, cy + 7), w["abs"], font=fa, fill=(0, 0, 0, 190), anchor="mm")
                d.text((cx, cy - 4), w["abs"], font=fa, fill=rgba(accent), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, 255))
            elif active is None or w["start"] > active["start"]:
                d.text((cx, cy), w["abs"], font=f_base, fill=(235, 238, 248, 130), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 150))
            else:
                d.text((cx + 4, cy + 6), w["abs"], font=f_base, fill=(0, 0, 0, 190), anchor="mm")
                d.text((cx, cy), w["abs"], font=f_base, fill=(255, 255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
            x += wd + gap


# --------------------------------------------------------------------------- demo panels
DEMO_RECT = (52, 1306, 1028, 1562)


def draw_demo_panel(frame: Image.Image, t: float, c: dict, demos: dict, t_local: float) -> None:
    d = ImageDraw.Draw(frame, "RGBA")
    acc, acc2 = c["accent_rgb"], c["accent2_rgb"]
    x0, y0, x1, y1 = DEMO_RECT
    pin = ease_out((t - (card_start(c) + 1.0)) / 0.35)
    if pin <= 0:
        return
    dy = int((1 - pin) * 30)
    d.rounded_rectangle((x0, y0 + dy, x1, y1 + dy), radius=26, fill=(10, 14, 26, 225), outline=rgba(acc, 140), width=2)
    demo = c["demo"]
    draw_tracked(d, x0 + 26, y0 + 16 + dy, demo["label"], font(F_BLACK, 28), rgba(acc), 2.2)
    draw_tracked(d, x1 - 24, y0 + 18 + dy, "DEMO", font(F_BOLD, 22), (255, 255, 255, 95), 2.5, "r")
    p = ease_out((t - (card_start(c) + 1.15)) / 0.8)
    kind = demo["type"]
    area = (x0 + 26, y0 + 54 + dy, x1 - 26, y1 - 14 + dy)
    fn = demos[kind]
    fn(d, area, p, t_local, c)


def demo_price_ladder(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    n = len(CARDS)
    gap = 10
    bw = (ax1 - ax0 - gap * (n - 1)) / n
    base = ay1 - 26
    maxh = (ay1 - ay0) - 44
    for i, cc in enumerate(CARDS):
        e = ease_out(clamp(p * 1.6 - i * 0.05))
        h = max(6, maxh * (cc["price"] / MAX_PRICE) * e)
        x = ax0 + i * (bw + gap)
        col = rgba(cc["accent_rgb"]) if cc["num"] == c["num"] else (255, 255, 255, 46)
        d.rounded_rectangle((x, base - h, x + bw, base), radius=8, fill=col)
        f = font(F_BOLD, 22)
        lbl = f"${cc['price']:,.0f}"
        d.text((x + bw / 2, base + 14), lbl, font=f, fill=rgba(cc["accent_rgb"]) if cc["num"] == c["num"] else (255, 255, 255, 120), anchor="mm")
    # pulse on current
    i = [cc["num"] for cc in CARDS].index(c["num"])
    x = ax0 + i * (bw + gap)
    h = max(6, maxh * (c["price"] / MAX_PRICE))
    pulse = 0.5 + 0.5 * math.sin(tl * 5)
    d.rounded_rectangle((x - 4 - 3 * pulse, base - h - 4 - 3 * pulse, x + bw + 4 + 3 * pulse, base + 4), radius=10, outline=rgba(c["accent_rgb"], 160 + 80 * pulse), width=3)


def demo_screen_size(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    eh = (ay1 - ay0) - 8
    # reference 8.5" outline, then 11" outline growing
    def rect(inches, cx, cy, col, width, fill=None, scale=1.0):
        hh = eh * (inches / 13.0) * scale
        ww = hh * 1.6
        d.rounded_rectangle((cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2), radius=14, fill=fill, outline=col, width=width)
        return ww, hh
    cx = ax0 + 240
    cy = (ay0 + ay1) / 2
    rect(8.5, cx, cy, (255, 255, 255, 80), 2, scale=1.0)
    d.text((cx, ay1 - 4), "8.5\"", font=font(F_BOLD, 24), fill=(255, 255, 255, 110), anchor="mb")
    e = ease_back(p)
    ww, hh = rect(11.0, cx, cy, rgba(c["accent_rgb"]), 4, fill=rgba(c["accent_rgb"], 38), scale=0.7 + 0.3 * e)
    d.text((cx, cy), "11\"", font=font(F_ANTON, int(64 * e)), fill=(255, 255, 255, 255), anchor="mm")
    # refresh sweep 90 Hz
    bx0, bx1 = ax0 + 470, ax1 - 20
    d.rounded_rectangle((bx0, ay0 + 6, bx1, ay1 - 8), radius=14, fill=(255, 255, 255, 18))
    hz = c["demo"]["hz"]
    period = 1.0 / 1.6
    prog = (tl * period) % 1.0
    sweep_x = bx0 + (bx1 - bx0) * prog
    d.rounded_rectangle((bx0, ay0 + 6, max(bx0 + 12, sweep_x), ay1 - 8), radius=14, fill=rgba(c["accent_rgb"], 70))
    d.line((sweep_x, ay0 + 6, sweep_x, ay1 - 8), fill=(255, 255, 255, 230), width=4)
    d.text((bx0 + 22, ay0 + 26), f"{hz} Hz", font=font(F_ANTON, 62), fill=rgba(c["accent2_rgb"]), anchor="la")
    d.text((bx0 + 24, ay0 + 104), "SMOOTH SCROLLING", font=font(F_BOLD, 24), fill=(255, 255, 255, 160), anchor="la")


def demo_pen_stroke(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    # notepad
    px0, px1 = ax0, ax0 + 330
    d.rounded_rectangle((px0, ay0 + 2, px1, ay1 - 2), radius=16, fill=(244, 247, 252, 245))
    for gy in range(ay0 + 16, ay1 - 6, 22):
        d.line((px0 + 14, gy, px1 - 14, gy), fill=(190, 200, 220, 160), width=1)
    # check stroke path
    pts = [(px0 + 50, ay0 + 86), (px0 + 110, ay0 + 150), (px0 + 270, ay0 + 24)]
    prog = clamp((tl - 0.2) / 0.9 if tl < 1.2 else 1.0) if p > 0.2 else 0.0
    if tl > 2.6:
        prog = clamp((tl - 2.6) / 0.9)
    def along(q):
        if q < 0.45:
            a, b, u = pts[0], pts[1], q / 0.45
        else:
            a, b, u = pts[1], pts[2], (q - 0.45) / 0.55
        return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
    if prog > 0.02:
        poly = [along(prog * i / 24) for i in range(25)]
        d.line(poly, fill=rgba(c["accent_rgb"]), width=11, joint="curve")
        tip = poly[-1]
        d.ellipse((tip[0] - 13, tip[1] - 13, tip[0] + 13, tip[1] + 13), fill=(30, 30, 40, 255))
    # pen body
    if prog > 0.02:
        px, py = along(prog)
        d.line((px + 10, py - 70, px, py), fill=(225, 230, 240, 255), width=13)
        d.line((px + 10, py - 70, px + 18, py - 104, px - 6, py - 108, px + 10, py - 70), fill=rgba(c["accent2_rgb"]), width=9)
    # right side: facts
    tx = px1 + 40
    d.text((tx, ay0 + 18), "S PEN", font=font(F_ANTON, 64), fill=(255, 255, 255, 245), anchor="la")
    d.text((tx, ay0 + 84), "IN THE BOX", font=font(F_BLACK, 34), fill=rgba(c["accent_rgb"]), anchor="la")
    d.text((tx, ay0 + 130), "Write. Sketch. Tap.", font=font(F_BOLD, 28), fill=(255, 255, 255, 150), anchor="la")


def demo_cores(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    cpu, gpu = c["demo"]["cpu"], c["demo"]["gpu"]
    acc, acc2 = c["accent_rgb"], c["accent2_rgb"]
    rows = [("CPU", cpu, acc, ay0 + 6), ("GPU", gpu, acc2, ay0 + 92)]
    for label, n, col, y in rows:
        d.text((ax0, y + 22), label, font=font(F_BLACK, 40), fill=(255, 255, 255, 230), anchor="la")
        maxn = 9
        r = 11
        spacing = min(52, (ax1 - ax0 - 150) / maxn)
        lit = p * n + 0.25
        for i in range(maxn):
            cx = ax0 + 130 + i * spacing
            cy = y + 44
            if i < n:
                on = clamp(lit - i)
                colr = rgba(mixc((255, 255, 255), col, on), 60 + 195 * on)
                d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), outline=rgba(col, 90 + 120 * on), width=3)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=colr)
            else:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 22))
        d.text((ax0 + 130 + n * spacing - 6, y + 10), f"{n} CORES", font=font(F_BOLD, 24), fill=rgba(col), anchor="la")
    # pulse wave
    wave_x = ax0 + 20 + ((tl * 300) % max(1, (ax1 - ax0 - 40)))
    d.line((wave_x, ay0 + 4, wave_x, ay1 - 2), fill=rgba(acc, 90), width=2)


def demo_fps(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    hz = c["demo"]["hz"]
    acc = c["accent_rgb"]
    # big counter
    frames = int(hz * tl) % (hz * 10)
    d.text((ax0, ay0 + 2), f"{hz} Hz", font=font(F_ANTON, 74), fill=rgba(acc), anchor="la")
    d.text((ax0 + 4, ay0 + 78), "FRAME RATE", font=font(F_BOLD, 24), fill=(255, 255, 255, 140), anchor="la")
    lx0, lx1 = ax0 + 280, ax1
    lanes = [("60", 60), ("120", 120), (f"{hz}", hz)]
    for i, (lab, v) in enumerate(lanes):
        y = ay0 + 14 + i * 46
        cur = (i == 2)
        d.rounded_rectangle((lx0, y, lx1, y + 34), radius=17, fill=(255, 255, 255, 16 if not cur else 30))
        d.text((lx0 + 14, y + 17), f"{lab}", font=font(F_BLACK, 22), fill=(255, 255, 255, 200 if cur else 110), anchor="lm")
        x_track0, x_track1 = lx0 + 74, lx1 - 26
        speed = v / 165.0
        pos = (tl * 0.75 * speed) % 1.0
        cx = x_track0 + (x_track1 - x_track0) * pos
        # trail
        for k in range(5):
            tx = cx - k * 16 * speed
            if tx > x_track0:
                d.ellipse((tx - 9, y + 17 - 9, tx + 9, y + 17 + 9), fill=rgba(acc if cur else (255, 255, 255), (150 - k * 28) if cur else (70 - k * 12)))
        d.ellipse((cx - 11, y + 6, cx + 11, y + 28), fill=rgba(acc) if cur else (255, 255, 255, 150))
        # tick marks on the right
        for t in range(0, 8):
            tx = x_track1 - t * 10
            d.line((tx, y + 4, tx, y + 30), fill=rgba(acc, 120 if cur else 40), width=2)


def demo_weight_bar(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    acc = c["accent_rgb"]
    g = c["demo"]["grams"]
    ref = 895
    bx0, bx1 = ax0, ax1
    y = ay0 + 40
    d.rounded_rectangle((bx0, y, bx1, y + 44), radius=22, fill=(255, 255, 255, 18))
    e = ease_out(p)
    w = (bx1 - bx0) * (g / ref) * e
    d.rounded_rectangle((bx0, y, bx0 + max(30, w), y + 44), radius=22, fill=rgba(acc))
    d.text((bx0 + 4, y - 8), f"{g} g", font=font(F_ANTON, 58), fill=(255, 255, 255, 250), anchor="lb")
    # reference marker
    rx = bx1
    d.line((rx, y - 8, rx, y + 52), fill=(255, 255, 255, 150), width=3)
    d.text((rx, y + 60), "Surface Pro 13: 895 g", font=font(F_BOLD, 24), fill=(255, 255, 255, 130), anchor="ra")
    d.text((bx0, y + 60), "LIGHTEST OF THE 10 PICKS", font=font(F_BLACK, 24), fill=rgba(acc), anchor="la")
    # feather-like floating dots
    for k in range(5):
        px = bx0 + 30 + ((tl * 90 + k * 130) % max(1, bx1 - bx0 - 60))
        py = ay0 + 10 + 8 * math.sin(tl * 2 + k)
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 255, 80))


def demo_refresh_race(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    acc, acc2 = c["accent_rgb"], c["accent2_rgb"]
    d.text((ax0, ay0 + 6), "60 Hz", font=font(F_BLACK, 34), fill=(255, 255, 255, 150), anchor="la")
    d.text((ax0, ay0 + 78), "120 Hz", font=font(F_BLACK, 34), fill=rgba(acc), anchor="la")
    x0, x1 = ax0 + 130, ax1
    for i, (v, cur) in enumerate(((60, False), (120, True))):
        y = ay0 + 24 + i * 72
        d.rounded_rectangle((x0, y - 6, x1, y + 40), radius=22, fill=(255, 255, 255, 20 if cur else 12))
        speed = v / 120.0
        pos = (tl * 0.62 * speed) % 1.0
        cx = x0 + 24 + (x1 - x0 - 48) * pos
        col = acc if cur else (255, 255, 255)
        for k in range(6):
            tx = cx - k * 20 * speed
            if tx > x0 + 14:
                d.ellipse((tx - 12, y + 17 - 12, tx + 12, y + 17 + 12), fill=rgba(col, (150 - k * 22) if cur else (80 - k * 12)))
        d.ellipse((cx - 16, y + 1, cx + 16, y + 33), fill=rgba(col) if cur else (255, 255, 255, 170))
    d.text((x1, ay1 - 4), "SAME TIME, TWICE THE FRAMES", font=font(F_BLACK, 22), fill=rgba(acc2), anchor="rb")


def demo_mode_flip(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    acc = c["accent_rgb"]
    cyc = (tl * 0.5) % 1.0
    flip = ease_in_out(clamp(cyc / 0.22) if cyc < 0.5 else clamp((1 - cyc) / 0.22))
    cx, cy = ax0 + 130, (ay0 + ay1) / 2 + 8
    # tablet body
    tw, th = 150, 108
    d.rounded_rectangle((cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2), radius=12, fill=(24, 30, 46, 255), outline=rgba(acc), width=4)
    # screen with 4 tiles
    pad = 10
    sw, sh = tw - pad * 2, th - pad * 2
    for i in range(4):
        gx, gy = i % 2, i // 2
        col = c["accent_rgb"] if (gx + gy) % 2 == 0 else c["accent2_rgb"]
        d.rounded_rectangle((cx - sw / 2 + gx * (sw / 2 - 2), cy - sh / 2 + gy * (sh / 2 - 2),
                             cx + gx * (sw / 2 - 2), cy + gy * (sh / 2 - 2)), radius=4, fill=rgba(col, 230))
    # kickstand / keyboard base grows out
    kb_w = tw + 110 * flip
    d.rounded_rectangle((cx - kb_w / 2, cy + th / 2 + 2, cx + kb_w / 2, cy + th / 2 + 14 + 4 * flip), radius=6, fill=(210, 216, 228, 255))
    d.line((cx, cy + th / 2 + 2, cx - 40, cy + th / 2 - 40 * flip - 2), fill=(200, 206, 220, 200), width=5)
    # mode labels
    tx = ax0 + 290
    mode_tab = flip < 0.5
    d.text((tx, ay0 + 16), "TABLET" if mode_tab else "LAPTOP", font=font(F_ANTON, 66), fill=rgba(acc) if not mode_tab else (255, 255, 255, 250), anchor="la")
    d.text((tx, ay0 + 86), "WITH KICKSTAND + KEYBOARD" if not mode_tab else "TOUCH, PEN AND WINDOWS 11", font=font(F_BLACK, 25), fill=(255, 255, 255, 150), anchor="la")


def demo_pixel_grid(d, area, p, tl, c):
    ax0, ay0, ax1, ay1 = area
    acc, acc2 = c["accent_rgb"], c["accent2_rgb"]
    cols, rows = 24, 9
    gx0, gy0 = ax0, ay0 + 4
    cw = (ax1 - ax0 - 300) / cols
    ch = (ay1 - ay0 - 8) / rows
    for r in range(rows):
        for q in range(cols):
            v = 0.5 + 0.5 * math.sin((q * 0.55 + r * 0.8) - tl * 2.2)
            col = mixc(acc, acc2, (q / cols * 0.6 + r / rows * 0.4))
            col = mixc((20, 26, 44), col, 0.18 + 0.82 * v)
            d.rectangle((gx0 + q * cw + 1, gy0 + r * ch + 1, gx0 + (q + 1) * cw - 1, gy0 + (r + 1) * ch - 1), fill=rgba(col, 235))
    tx = ax1 - 275
    d.text((tx, ay0 + 8), "13\"", font=font(F_ANTON, 70), fill=(255, 255, 255, 250), anchor="la")
    d.text((tx, ay0 + 78), c["demo"]["res"], font=font(F_BLACK, 34), fill=rgba(acc), anchor="la")
    d.text((tx, ay0 + 118), "TANDEM OLED", font=font(F_BOLD, 25), fill=(255, 255, 255, 160), anchor="la")


DEMOS = {
    "price_ladder": demo_price_ladder, "screen_size": demo_screen_size, "pen_stroke": demo_pen_stroke,
    "cores": demo_cores, "fps": demo_fps, "weight_bar": demo_weight_bar, "refresh_race": demo_refresh_race,
    "mode_flip": demo_mode_flip, "pixel_grid": demo_pixel_grid,
}


# --------------------------------------------------------------------------- card scene
CARD_BASE = {}
CARD_PROD = {}


def card_start(c: dict) -> float:
    return CARD_SEC[c["num"]]["start"]


def prepare_card(c: dict) -> None:
    c["accent_rgb"] = rgb(c["accent"])
    c["accent2_rgb"] = rgb(c["accent2"])
    base = make_stage_bg(c["accent_rgb"], c["accent2_rgb"])
    d = ImageDraw.Draw(base, "RGBA")
    # stage panel
    x0, y0, x1, y1 = STAGE
    d.rounded_rectangle((x0, y0, x1, y1), radius=40, fill=(12, 16, 30, 170), outline=rgba(c["accent_rgb"], 120), width=3)
    draw_grid(d, x0 + 22, y0 + 22, x1 - 22, y1 - 22, 56, rgba(c["accent_rgb"], 16))
    # corner brackets
    for (bx, by, dx, dy) in ((x0 + 22, y0 + 22, 1, 1), (x1 - 22, y0 + 22, -1, 1), (x0 + 22, y1 - 22, 1, -1), (x1 - 22, y1 - 22, -1, -1)):
        d.line((bx, by, bx + 46 * dx, by), fill=rgba(c["accent_rgb"], 220), width=5)
        d.line((bx, by, bx, by + 46 * dy), fill=rgba(c["accent_rgb"], 220), width=5)
    CARD_BASE[c["num"]] = base

    main_img, light = prep_product(c["image"])
    cx = (PROD_BOX[0] + PROD_BOX[2]) // 2 - main_img.width // 2
    cy = (PROD_BOX[1] + PROD_BOX[3]) // 2 - main_img.height // 2
    alt = None
    if c.get("extra_image"):
        alt_img, alt_light = prep_product(c["extra_image"], PROD_W, PROD_H)
        alt = (alt_img, alt_light, (PROD_BOX[0] + PROD_BOX[2]) // 2 - alt_img.width // 2, (PROD_BOX[1] + PROD_BOX[3]) // 2 - alt_img.height // 2)
    CARD_PROD[c["num"]] = (main_img, light, cx, cy, alt)


def draw_card(frame: Image.Image, t: float, c: dict, ti: int) -> None:
    d = ImageDraw.Draw(frame, "RGBA")
    acc, acc2 = c["accent_rgb"], c["accent2_rgb"]
    st = card_start(c)
    en = CARD_SEC[c["num"]]["end"] + (0.32 if c["num"] > 1 else 0.0)
    tl = t - st
    enter = ease_out(tl / 0.45)

    # ---- animated background glow shift
    # (base is static; add moving light sweep on stage)
    sweep_x = STAGE[0] + ((tl * 260) % (STAGE[2] - STAGE[0] + 300)) - 150
    d.polygon([(sweep_x, STAGE[1] + 6), (sweep_x + 70, STAGE[1] + 6), (sweep_x - 40, STAGE[3] - 6), (sweep_x - 110, STAGE[3] - 6)], fill=(255, 255, 255, 10))

    # ---- header bar
    d.rectangle((0, 0, W, 108), fill=(6, 8, 15, 210))
    draw_tracked(d, 48, 34, "TABLETS, EXPLAINED", font(F_BLACK, 34), (255, 255, 255, 235), 2.6)
    draw_tracked(d, 1032, 34, "PRICES CHECKED DEC 29, 2026", font(F_BLACK, 28), rgba(acc), 2.2, "r")
    d.line((0, 108, W, 108), fill=(255, 255, 255, 40), width=2)
    # progress ticks 10 -> 1
    for i in range(10):
        num = 10 - i
        x = 48 + i * 99
        col = rgba(acc) if num == c["num"] else (rgba(acc, 110) if num > c["num"] else (255, 255, 255, 40))
        d.rounded_rectangle((x, 118, x + 89, 126), radius=4, fill=col)

    # ---- title block
    ty = 150
    tagtxt = f"NUMBER {c['num']}   •   {c['tier']}"
    p0 = ease_out(tl / 0.3)
    draw_tracked(d, 50 - 40 * (1 - p0), ty, tagtxt, font(F_BLACK, 34), rgba(acc), 3.0)
    # tagline pill on the right
    tg_f = font(F_BLACK, 28)
    tag_w = sum(text_w(d, ch, tg_f) for ch in c["tag"]) + 2.0 * (len(c["tag"]) - 1) + 36
    tx0 = 1032 - tag_w
    d.rounded_rectangle((tx0, ty - 6, 1032, ty + 42), radius=24, fill=rgba(acc, 235))
    draw_tracked(d, tx0 + 18, ty + 4, c["tag"], tg_f, (10, 12, 20, 255), 2.0)
    # name lines
    ny = 200
    f_name = fit_lines(d, c["name"], F_ANTON, 980, 112, 60, max_h=200, lh=0.90)
    lh = f_name.size * 0.92
    for i, line in enumerate(c["name"]):
        pp = ease_back(clamp((tl - 0.06 - i * 0.07) / 0.32), 1.6)
        dx = (1 - pp) * 70
        y = ny + i * lh + (1 - pp) * 12
        col = WHITE if i == 0 else acc
        d.text((50 + dx + 5, y + 6), line, font=f_name, fill=(0, 0, 0, 170), anchor="la")
        d.text((50 + dx, y), line, font=f_name, fill=rgba(col), anchor="la")

    # ---- product stage
    img, light, cx, cy, alt = CARD_PROD[c["num"]]
    show_alt = False
    if alt is not None:
        cyc = (tl - 2.6) % 6.2
        if tl > 2.6 and (cyc < 2.6):
            show_alt = True
    use_img, use_cx, use_cy = (alt[0], alt[2], alt[3]) if show_alt else (img, cx, cy)
    floaty = int(6 * math.sin(tl * 1.9))
    slide_in = int((1 - enter) * 90)
    ix, iy = use_cx, use_cy + floaty + slide_in
    # shadow
    sh = Image.new("RGBA", use_img.size, (0, 0, 0, 0))
    sh.putalpha(use_img.split()[-1].point(lambda v: int(v * 0.55)))
    frame.paste(Image.new("RGB", use_img.size, (0, 0, 0)), (ix + 10, iy + 16), sh)
    frame.paste(use_img, (ix, iy), use_img)
    if show_alt and alt is not None:
        # wipe flash line
        wy = (STAGE[3] - 6) - ((tl - 2.6) % 2.6) / 2.6 * (STAGE[3] - STAGE[1] - 12)
        d.line((STAGE[0] + 10, wy, STAGE[2] - 10, wy), fill=rgba(acc, 180), width=3)
    # screen switch label
    if alt is not None and tl > 2.5:
        lbl = "BACK VIEW" if show_alt else "FRONT VIEW"
        d.rounded_rectangle((STAGE[0] + 18, STAGE[1] + 18, STAGE[0] + 200, STAGE[1] + 58), radius=20, fill=(8, 10, 18, 200), outline=rgba(acc, 160), width=2)
        draw_tracked(d, STAGE[0] + 34, STAGE[1] + 26, lbl, font(F_BLACK, 24), rgba(acc), 2.0)

    # brand watermark inside stage bottom-left
    draw_tracked(d, STAGE[0] + 22, STAGE[3] - 46, c["brand"], font(F_BLACK, 26), (255, 255, 255, 120), 4.0)

    # ---- price badge
    pb = ease_back(clamp((tl - 0.72) / 0.42), 1.5)
    if pb > 0:
        price = c["price"]
        cnt = ease_out(clamp((tl - 0.75) / 0.75))
        shown = price * cnt
        ptext = f"${shown:,.2f}" if price != int(price) and cnt >= 1 else (f"${shown:,.0f}" if cnt < 1 and price == int(price) else (f"${shown:,.2f}" if price != int(price) else f"${shown:,.0f}"))
        if cnt >= 1:
            ptext = c["price_text"]
        f_p = font(F_ANTON, 84)
        tw = text_w(d, ptext, f_p)
        bw = tw + 64
        bx1 = STAGE[2] - 18 + (1 - pb) * 120
        bx0 = bx1 - bw
        by0 = STAGE[1] - 34
        by1 = by0 + 108
        d.rounded_rectangle((bx0 + 6, by0 + 8, bx1 + 6, by1 + 8), radius=26, fill=(0, 0, 0, 120))
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=26, fill=rgba(acc), outline=(255, 255, 255, 220), width=3)
        d.text(((bx0 + bx1) / 2, (by0 + by1) / 2 - 8), ptext, font=f_p, fill=(8, 10, 18, 255), anchor="mm")
        draw_tracked(d, (bx0 + bx1) / 2, by1 - 28, "US PRICE • DEC 29, 2026", font(F_BLACK, 20), (8, 10, 18, 210), 1.6, "m")

    # ---- spec tiles (2x2)
    tiles = [("SCREEN", c["screen"], c["screen_sub"]), ("CHIP", c["chip"], c["chip_sub"]),
             ("BATTERY", c["battery"], c["battery_sub"]), ("WEIGHT", c["weight"], c["weight_sub"])]
    tw_, th_ = 478, 112
    for i, (lab, val, sub) in enumerate(tiles):
        pp = ease_out((tl - 0.5 - i * 0.1) / 0.32)
        if pp <= 0:
            continue
        col_i, row_i = i % 2, i // 2
        tx = 52 + col_i * (tw_ + 20)
        y = 978 + row_i * (th_ + 10) + int((1 - pp) * 34)
        d.rounded_rectangle((tx, y, tx + tw_, y + th_), radius=22, fill=(12, 16, 30, 222), outline=rgba(acc, 80), width=2)
        d.rounded_rectangle((tx, y + 16, tx + 7, y + th_ - 16), radius=3, fill=rgba(acc))
        draw_tracked(d, tx + 24, y + 7, lab, font(F_BLACK, 22), rgba(acc), 2.2)
        f_val = fit_font(d, val, F_BLACK, tw_ - 44, 42, 26)
        d.text((tx + 24, y + 27), val, font=f_val, fill=(255, 255, 255, 250), anchor="la")
        f_sub = fit_font(d, sub, F_MED, tw_ - 44, 24, 17)
        d.text((tx + 24, y + 80), sub, font=f_sub, fill=(190, 198, 220, 200), anchor="la")

    # ---- best-for strip
    pp = ease_out((tl - 1.0) / 0.34)
    if pp > 0:
        y = 1230 + int((1 - pp) * 24)
        d.rounded_rectangle((52, y, 1028, y + 60), radius=30, fill=rgba(acc, 238))
        draw_tracked(d, 78, y + 14, "BEST FOR", font(F_BLACK, 28), (10, 12, 20, 220), 2.4)
        d.line((226, y + 14, 226, y + 46), fill=(10, 12, 20, 110), width=3)
        f_bf = fit_font(d, c["best_for"].upper(), F_BLACK, 1028 - 250, 34, 22, 1.0)
        draw_tracked(d, 246, y + 14, c["best_for"].upper(), f_bf, (10, 12, 20, 255), 1.0)

    # ---- demo panel
    draw_demo_panel(frame, t, c, DEMOS, tl)

    # ---- captions
    draw_captions(frame, t, CARD_CHUNKS[c["num"]], acc, 1700.0)

    # ---- footer
    d.line((52, 1848, 1028, 1848), fill=(255, 255, 255, 36), width=2)
    draw_tracked(d, 52, 1866, "SPECS + PRICES: OFFICIAL US STORES • SEE SOURCES IN DESCRIPTION", font(F_BOLD, 23), (255, 255, 255, 130), 2.0)
    draw_tracked(d, 1028, 1862, "@OrrBiologicals", font(F_BLACK, 26), rgba(acc, 220), 1.6, "r")

    # ---- cut flash
    if tl < 0.22:
        fl = Image.new("RGB", (W, H), (255, 255, 255))
        frame.paste(Image.blend(frame, fl, 0.28 * (1 - tl / 0.22)), (0, 0))


def card_frame(t: float) -> Image.Image | None:
    for ti, c in enumerate(CARDS):
        st = card_start(c)
        nxt = card_start(CARDS[ti + 1]) if ti + 1 < len(CARDS) else SECS["11-checklist"]["start"]
        if st <= t < nxt:
            frame = CARD_BASE[c["num"]].copy()
            draw_card(frame, t, c, ti)
            return frame
    return None


# --------------------------------------------------------------------------- intro
INTRO = SECS["00-intro"]
INTRO_IMAGES = [(c, prep_product(c["image"], 460, 300)) for c in CARDS]
INTRO_BYTES = None
BROLL = {p.stem: cover(Image.open(p).convert("RGB"), W, H) for p in (IMG / "broll").glob("*.jpg")}


def make_intro_bg(key: str, accent=(255, 194, 75), glow=(60, 120, 255)) -> Image.Image:
    if key in BROLL:
        base = BROLL[key].copy()
    else:
        base = make_stage_bg(accent, glow, 900.0)
    if key in BROLL:
        base = ImageEnhance.Brightness(base).enhance(0.34)
        base = base.filter(ImageFilter.GaussianBlur(2.0))
        base = Image.blend(base, Image.new("RGB", (W, H), (8, 10, 20)), 0.35)
        arr = np.asarray(base, dtype=np.float32) + np.asarray(make_stage_bg(accent, glow), dtype=np.float32) * 0.42
        base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    return base


INTRO_BG = {}
for k in ("36328529", "6804117", "9847377", "39006644"):
    INTRO_BG[k] = make_intro_bg(k)
INTRO_BG["studio"] = make_stage_bg((255, 194, 75), (255, 120, 60), 880.0)
INTRO_BG["studio_blue"] = make_stage_bg((80, 170, 255), (120, 90, 255), 880.0)


def draw_montage(frame: Image.Image, t: float, dim: float = 0.0, drift: float = 26.0) -> None:
    """Fan of the 10 real product renders, drifting slowly in a tidy 2 x 5 grid."""
    cols, rows = 2, 5
    tw, th = 380, 240
    gapx, gapy = 28, 26
    total_w = cols * tw + gapx
    x0 = (W - total_w) // 2 - 30
    y0 = 150
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, (c, (img, light)) in enumerate(INTRO_IMAGES):
        col_i, row_i = i % cols, i // cols
        sway = int(16 * math.sin(t * 0.9 + i * 0.8))
        bob = int(10 * math.cos(t * 1.1 + i * 0.5))
        x = x0 + col_i * (tw + gapx) + (30 if row_i % 2 else 0) + sway
        y = y0 + row_i * (th + gapy) + bob
        sc = min(tw / img.width, th / img.height)
        nw, nh = int(img.width * sc), int(img.height * sc)
        th_im = img.resize((nw, nh), Image.Resampling.LANCZOS)
        px, py = x + (tw - nw) // 2, y + (th - nh) // 2
        if light:
            d.rounded_rectangle((px - 12, py - 12, px + nw + 12, py + nh + 12), radius=20, fill=(244, 247, 252, 240))
        layer.alpha_composite(th_im, (px, py))
        d.rounded_rectangle((px + 6, py - 28, px + 140, py + 2), radius=15, fill=rgba(c["accent_rgb"], 248))
        d.text((px + 73, py - 13), c["price_text"], font=font(F_BLACK, 26), fill=(8, 10, 18, 255), anchor="mm")
    if dim > 0:
        a = layer.split()[3].point(lambda v: int(v * (1 - dim)))
        layer.putalpha(a)
    frame.paste(layer, (0, 0), layer)


def draw_intro(frame: Image.Image, t: float) -> None:
    d = ImageDraw.Draw(frame, "RGBA")
    c_q, c_date, c_range, c_title = CUES["question"], CUES["date"], CUES["range"], CUES["title"]
    gold = (255, 194, 75)
    blue = (80, 170, 255)

    # --- hook
    if t < c_q:
        draw_montage(frame, t, dim=0.55)
        ov = Image.new("RGBA", (W, H), (6, 8, 16, 110))
        frame.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(frame, "RGBA")
        p1 = ease_back(t / 0.3, 1.8)
        d.text((540, 760 + (1 - p1) * 60), "10 TABLETS.", font=font(F_ANTON, 196), fill=(255, 255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
        p2 = ease_back((t - 0.25) / 0.3, 1.8)
        d.text((540, 960 + (1 - p2) * 60), "1 QUESTION.", font=font(F_ANTON, 150), fill=rgba(gold), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
        if t > 0.6:
            lw = 620 * ease_out((t - 0.6) / 0.3)
            d.rounded_rectangle((540 - lw / 2, 1080, 540 + lw / 2, 1100), radius=10, fill=rgba(gold))
        draw_tracked(d, 540, 1520, "TABLETS, EXPLAINED", font(F_BLACK, 40), (255, 255, 255, 230), 6.0, "m", shadow=True)
        return

    # --- question
    if t < c_date:
        frame.paste(INTRO_BG["36328529"], (0, 0))
        ov = Image.new("RGBA", (W, H), (6, 8, 16, 120))
        frame.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(frame, "RGBA")
        lt = t - c_q
        pp = ease_back(lt / 0.3, 1.8)
        d.text((540, 700 + (1 - pp) * 50), "WHICH ONE", font=font(F_ANTON, 180), fill=(255, 255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
        d.text((540, 880 + (1 - pp) * 50), "SHOULD YOU", font=font(F_ANTON, 180), fill=(255, 255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
        d.text((540, 1070), "BUY RIGHT NOW?", font=font(F_ANTON, 138), fill=rgba(gold), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
        # price ticker strip
        y = 1320
        d.rounded_rectangle((60, y, 1020, y + 84), radius=22, fill=(8, 10, 18, 220), outline=rgba(gold, 160), width=2)
        draw_tracked(d, 84, y + 26, "LIVE PRICE CHECK", font(F_BLACK, 30), rgba(gold), 2.4)
        tick = " · ".join(f"{c['price_text']}" for c in sorted(CARDS, key=lambda x: x["num"]))
        f_t = font(F_BLACK, 30)
        tw = text_w(d, tick, f_t)
        off = -((t * 130) % (tw + 200))
        d.text((84 + tw + 200 + off, y + 26), tick, font=f_t, fill=(255, 255, 255, 200), anchor="la")
        tx = Image.new("RGBA", (W - 168, 60), (0, 0, 0, 0))
        return

    # --- date card
    if t < c_range:
        frame.paste(INTRO_BG["studio"], (0, 0))
        d = ImageDraw.Draw(frame, "RGBA")
        lt = t - c_date
        p0 = ease_out(lt / 0.3)
        draw_tracked(d, 540, 500 + (1 - p0) * -30, "EVERY PRICE CHECKED", font(F_BLACK, 54), rgba(gold), 4.0, "m", shadow=True)
        # stamp
        ps = ease_back(lt / 0.35, 1.6)
        sc = 1.0 + 0.25 * (1 - ps)
        stamp_w, stamp_h = 860 * sc, 330 * sc
        cx, cy = 540, 830
        d.rounded_rectangle((cx - stamp_w / 2, cy - stamp_h / 2, cx + stamp_w / 2, cy + stamp_h / 2), radius=36, fill=(10, 12, 22, 235), outline=rgba(gold), width=6)
        d.text((cx, cy - 46), "DEC 29, 2026", font=font(F_ANTON, int(146 * sc)), fill=rgba(gold), anchor="mm")
        draw_tracked(d, cx, cy + 60, "OFFICIAL US STORES  •  ONE DAY", font(F_BLACK, 34), (255, 255, 255, 220), 3.0, "m")
        # store rows
        stores = [("APPLE", "iPad, iPad Air, iPad mini, iPad Pro"), ("SAMSUNG", "Galaxy Tab A11+, S10 FE, S11"), ("LENOVO", "Legion Tab Gen 5"), ("MICROSOFT", "Surface Pro 13"), ("AMAZON", "Fire HD 10")]
        for i, (s, sub) in enumerate(stores):
            pp = ease_out((lt - 0.3 - i * 0.09) / 0.3)
            if pp <= 0:
                continue
            y = 1110 + i * 110 + int((1 - pp) * 30)
            d.rounded_rectangle((90, y, 990, y + 90), radius=22, fill=(10, 14, 26, 220), outline=(255, 255, 255, 40), width=2)
            d.rounded_rectangle((90, y, 100, y + 90), radius=6, fill=rgba(gold))
            draw_tracked(d, 128, y + 26, s, font(F_BLACK, 40), (255, 255, 255, 250), 2.2)
            d.text((990 - 24, y + 45), sub, font=font(F_BOLD, 30), fill=(200, 208, 228, 210), anchor="rm")
        return

    # --- title card
    if t >= c_title:
        frame.paste(INTRO_BG["studio_blue"], (0, 0))
        draw_montage(frame, t, dim=0.45)
        ov = Image.new("RGBA", (W, H), (6, 8, 18, 120))
        frame.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(frame, "RGBA")
        lt = t - c_title
        p0 = ease_back(lt / 0.35, 1.8)
        draw_tracked(d, 540, 300, "THE 10 BEST TABLETS YOU CAN BUY RIGHT NOW", font(F_BLACK, 40), rgba(gold), 3.2, "m", shadow=True)
        d.text((540, 520 + (1 - p0) * 70), "TABLETS,", font=font(F_ANTON, 210), fill=(255, 255, 255, 255), anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0, 255))
        d.text((540, 760 + (1 - p0) * 70), "EXPLAINED", font=font(F_ANTON, 226), fill=rgba(gold), anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0, 255))
        # badge
        pb = ease_back((lt - 0.35) / 0.3, 1.6)
        if pb > 0:
            y = 1010
            d.rounded_rectangle((110, y, 970, y + 96), radius=48, fill=rgba(gold), outline=(255, 255, 255, 230), width=3)
            draw_tracked(d, 540, y + 24, "PRICES CHECKED DEC 29, 2026", font(F_BLACK, 46), (10, 12, 20, 255), 2.2, "m")
        # tier chips
        chips = [("BUDGET", "$155 - $449", (53, 208, 186)), ("MID-RANGE", "$699 - $749", (182, 255, 59)), ("PREMIUM", "$1,199 - $1,399", (255, 194, 75))]
        for i, (lab, rng, col) in enumerate(chips):
            pp = ease_back((lt - 0.55 - i * 0.1) / 0.3, 1.6)
            if pp <= 0:
                continue
            x = 60 + i * 326
            y = 1150 + int((1 - pp) * 40)
            d.rounded_rectangle((x + 6, y + 8, x + 316, y + 196), radius=26, fill=(0, 0, 0, 110))
            d.rounded_rectangle((x, y, x + 310, y + 188), radius=26, fill=(10, 14, 26, 230), outline=rgba(col), width=3)
            draw_tracked(d, x + 24, y + 22, lab, font(F_BLACK, 40), rgba(col), 2.0)
            d.text((x + 24, y + 78), rng, font=font(F_ANTON, 46), fill=(255, 255, 255, 250), anchor="la")
            d.text((x + 24, y + 134), ["4 PICKS", "4 PICKS", "2 PICKS"][i], font=font(F_BOLD, 28), fill=(200, 208, 228, 190), anchor="la")
        draw_tracked(d, 540, 1400, "iPADS  •  ANDROID  •  GAMING  •  2-IN-1", font(F_BLACK, 36), (255, 255, 255, 230), 3.0, "m", shadow=True)
        draw_tracked(d, 540, 1750, "NO PRESENTER  •  REAL PRODUCTS  •  REAL PRICES", font(F_BOLD, 26), (255, 255, 255, 140), 2.4, "m")
        if lt < 0.2:
            frame.paste(Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), 0.3 * (1 - lt / 0.2)), (0, 0))
        return

    # --- price spectrum diagram
    frame.paste(INTRO_BG["studio"], (0, 0))
    d = ImageDraw.Draw(frame, "RGBA")
    lt = t - c_range
    p0 = ease_out(lt / 0.3)
    draw_tracked(d, 60, 210, "THE LINE-UP", font(F_BLACK, 40), rgba(gold), 4.0, shadow=True)
    d.text((60, 262), "FROM $155 TO $1,399", font=font(F_ANTON, 92), fill=(255, 255, 255, 255), anchor="la", stroke_width=6, stroke_fill=(0, 0, 0, 180))
    # axis
    ax0, ax1, ay = 100, 980, 1180
    zones = [("BUDGET", 0, 500, (53, 208, 186)), ("MID-RANGE", 500, 1000, (182, 255, 59)), ("PREMIUM", 1000, 1450, (255, 194, 75))]
    for lab, a, b, col in zones:
        zx0 = ax0 + (ax1 - ax0) * a / 1450
        zx1 = ax0 + (ax1 - ax0) * b / 1450
        d.rounded_rectangle((zx0, ay - 14, zx1 - 8, ay + 14), radius=10, fill=rgba(col, 220))
        draw_tracked(d, (zx0 + zx1) / 2 - 4, ay + 30, lab, font(F_BLACK, 30), rgba(col), 2.4, "m")
        d.text(((zx0 + zx1) / 2, ay - 52), f"${a} - ${b}" if b < 1450 else "$1,000+", font=font(F_BOLD, 28), fill=(235, 238, 248, 200), anchor="mm")
    # dots for picks
    for i, c in enumerate(sorted(CARDS, key=lambda x: x["price"])):
        pp = ease_back(clamp((lt - 0.25 - i * 0.16) / 0.3), 1.8)
        if pp <= 0:
            continue
        x = ax0 + (ax1 - ax0) * c["price"] / 1450
        y = 720 + (i % 3) * 96
        d.line((x, y + 30, x, ay - 18), fill=rgba(c["accent_rgb"], 90), width=2)
        d.ellipse((x - 32 * pp, y - 32 * pp, x + 32 * pp, y + 32 * pp), fill=rgba(c["accent_rgb"]), outline=(255, 255, 255, 235), width=3)
        d.text((x, y), f"{c['num']}", font=font(F_ANTON, int(38 * pp)), fill=(8, 10, 18, 255), anchor="mm")
        d.text((x, y + 46), c["price_text"], font=font(F_BLACK, 26), fill=(255, 255, 255, 235), anchor="mm")
    # callout
    pc = ease_out((lt - 2.0) / 0.35)
    if pc > 0:
        y = 1420
        d.rounded_rectangle((60, y, 1020, y + 130), radius=28, fill=(10, 14, 26, 230), outline=rgba(gold, 180), width=3)
        d.text((90, y + 22), "10 PICKS", font=font(F_ANTON, 60), fill=rgba(gold), anchor="la")
        d.text((430, y + 26), "ONE DAY OF PRICE CHECKS", font=font(F_BLACK, 36), fill=(255, 255, 255, 240), anchor="la")
        d.text((430, y + 74), "Dec 29, 2026  •  official US stores", font=font(F_BOLD, 30), fill=(200, 208, 228, 210), anchor="la")
    if lt < 0.2:
        frame.paste(Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), 0.3 * (1 - lt / 0.2)), (0, 0))


# --------------------------------------------------------------------------- checklist
CHK = SECS["11-checklist"]
CHK_CHUNKS = build_chunks(CHK["words"], CHK["start"], CHK["end"] + 0.3)
CHECK_ITEMS = [
    ("SET YOUR BUDGET", "Under $300: streaming  •  $300-$800: school and work  •  $800+: pro work", "01"),
    ("CHECK THE SCREEN", "Size, OLED or LCD, and refresh rate  •  higher Hz = smoother motion", "02"),
    ("MATCH THE CHIP", "A16, M4, M5, Exynos, Dimensity or Snapdragon: pick for your apps", "03"),
    ("CHECK BATTERY AND WEIGHT", "Look at video hours and grams, not just milliamp-hours", "04"),
    ("COUNT THE EXTRAS", "Pen, keyboard, storage and years of updates", "05"),
]
CHK_BG = None


def prepare_checklist() -> None:
    global CHK_BG
    bg = make_stage_bg((53, 208, 186), (255, 194, 75), 500.0)
    arr = np.asarray(bg, dtype=np.float32) + np.asarray(BROLL["6804117"], dtype=np.float32) * 0.22
    CHK_BG = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def draw_checklist(frame: Image.Image, t: float) -> None:
    frame.paste(CHK_BG, (0, 0))
    ov = Image.new("RGBA", (W, H), (6, 8, 18, 95))
    frame.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(frame, "RGBA")
    lt = t - CHK["start"]
    teal, gold = (53, 208, 186), (255, 194, 75)
    d.rectangle((0, 0, W, 108), fill=(6, 8, 15, 210))
    draw_tracked(d, 48, 34, "TABLETS, EXPLAINED", font(F_BLACK, 34), (255, 255, 255, 235), 2.6)
    draw_tracked(d, 1032, 34, "HOW TO CHOOSE", font(F_BLACK, 30), rgba(gold), 2.6, "r")
    d.line((0, 108, W, 108), fill=(255, 255, 255, 40), width=2)
    p0 = ease_back(lt / 0.3, 1.6)
    draw_tracked(d, 52, 150, "THE 5-POINT CHECKLIST", font(F_BLACK, 38), rgba(teal), 3.4)
    d.text((52, 196 + (1 - p0) * 30), "HOW TO CHOOSE", font=font(F_ANTON, 118), fill=(255, 255, 255, 255), anchor="la", stroke_width=6, stroke_fill=(0, 0, 0, 160))
    # rows
    for i, (title, sub, num) in enumerate(CHECK_ITEMS):
        cue = CUES["check"][i]
        pp = ease_out((t - (cue - 0.08)) / 0.32)
        if pp <= 0:
            continue
        y = 408 + i * 212 + int((1 - pp) * 46)
        active = t >= cue - 0.08 and (i == 4 or t < CUES["check"][i + 1] - 0.08)
        col = gold if active else teal
        d.rounded_rectangle((52, y, 1028, y + 184), radius=28, fill=(10, 14, 26, 225), outline=rgba(col, 220 if active else 90), width=3 if active else 2)
        # number circle
        d.ellipse((76, y + 40, 180, y + 144), fill=rgba(col, 240))
        d.text((128, y + 92), num, font=font(F_ANTON, 58), fill=(8, 10, 18, 255), anchor="mm")
        f_title = fit_font(d, title, F_ANTON, 760, 58, 36)
        d.text((204, y + 26), title, font=f_title, fill=(255, 255, 255, 255), anchor="la")
        f_sub = fit_font(d, sub, F_BOLD, 760, 32, 22)
        d.text((204, y + 98), sub, font=f_sub, fill=(200, 208, 228, 220), anchor="la")
        # tick mark appears with swish
        if pp > 0.7:
            tx, ty = 960, y + 92
            d.line((tx - 26, ty, tx - 6, ty + 20, tx + 30, ty - 22), fill=rgba(col), width=9, joint="curve")
    # kaggle callout
    kgp = ease_back((t - (CUES["kaggle"] - 0.1)) / 0.3, 1.6)
    if kgp > 0:
        y = 1470 + int((1 - kgp) * 30)
        d.rounded_rectangle((52, y, 1028, y + 122), radius=26, fill=(10, 14, 26, 235), outline=rgba(gold, 200), width=3)
        d.rounded_rectangle((72, y + 22, 300, y + 100), radius=18, fill=(32, 190, 140, 240))
        draw_tracked(d, 186, y + 40, "KAGGLE", font(F_BLACK, 40), (8, 12, 18, 255), 2.4, "m")
        d.text((324, y + 20), "3 IN 4 LISTED SCREENS HIT 120 Hz", font=font(F_BLACK, 42), fill=(255, 255, 255, 250), anchor="la")
        d.text((324, y + 74), f"{KG['at_least_120hz']} of {KG['with_refresh']} tablets in the 390-row dataset (CC0)", font=font(F_BOLD, 27), fill=(200, 208, 228, 200), anchor="la")
    # pick banner
    pkp = ease_back((t - (CUES["pick"] - 0.1)) / 0.32, 1.6)
    if pkp > 0:
        y = 1612 + int((1 - pkp) * 30)
        d.rounded_rectangle((52, y, 1028, y + 78), radius=39, fill=rgba(gold, 240))
        draw_tracked(d, 540, y + 18, "PICK THE CHEAPEST ONE THAT FITS YOUR LIST", font(F_BLACK, 38), (10, 12, 20, 255), 1.6, "m")
    draw_captions(frame, t, CHK_CHUNKS, gold, 1790.0, max_w=970)
    if lt < 0.2:
        frame.paste(Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), 0.28 * (1 - lt / 0.2)), (0, 0))


# --------------------------------------------------------------------------- outro
OUTRO = SECS["12-outro"]
OUTRO_CHUNKS = build_chunks(OUTRO["words"], OUTRO["start"], OUTRO["end"] + 0.3)
OUTRO_BG = None


def prepare_outro() -> None:
    global OUTRO_BG
    bg = make_stage_bg((255, 194, 75), (255, 120, 60), 760.0)
    arr = np.asarray(bg, dtype=np.float32) + np.asarray(BROLL["9847377"], dtype=np.float32) * 0.30
    OUTRO_BG = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def draw_outro(frame: Image.Image, t: float) -> None:
    frame.paste(OUTRO_BG, (0, 0))
    d = ImageDraw.Draw(frame, "RGBA")
    gold = (255, 194, 75)
    lt = t - OUTRO["start"]
    p0 = ease_back(lt / 0.34, 1.7)
    draw_tracked(d, 540, 172, "PRICES CHECKED", font(F_BLACK, 44), rgba(gold), 4.4, "m", shadow=True)
    d.rounded_rectangle((170, 232, 910, 372), radius=30, fill=(10, 14, 26, 232), outline=rgba(gold), width=4)
    d.text((540, 302), "DEC 29, 2026", font=font(F_ANTON, 104), fill=rgba(gold), anchor="mm")
    d.text((540, 452 + (1 - p0) * 50), "WHICH TABLET", font=font(F_ANTON, 150), fill=(255, 255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0, 255))
    d.text((540, 610 + (1 - p0) * 50), "WOULD YOU PICK?", font=font(F_ANTON, 122), fill=rgba(gold), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0, 255))
    # top 3 recap chips
    for i, c in enumerate(CARDS[:3]):
        pp = ease_back((lt - 0.4 - i * 0.12) / 0.3, 1.6)
        if pp <= 0:
            continue
        y = 760 + i * 132 + int((1 - pp) * 30)
        d.rounded_rectangle((70, y, 1010, y + 112), radius=26, fill=(10, 14, 26, 230), outline=rgba(c["accent_rgb"], 180), width=3)
        d.ellipse((92, y + 22, 160, y + 90), fill=rgba(c["accent_rgb"]))
        d.text((126, y + 56), str(c["num"]), font=font(F_ANTON, 42), fill=(8, 10, 18, 255), anchor="mm")
        nm = " ".join(c["name"])
        d.text((186, y + 56), nm, font=fit_font(d, nm, F_BLACK, 540, 46, 28), fill=(255, 255, 255, 250), anchor="lm")
        d.text((986, y + 56), c["price_text"], font=font(F_ANTON, 52), fill=rgba(c["accent_rgb"]), anchor="rm")
    # comment callout
    pc = ease_back((lt - 0.9) / 0.3, 1.6)
    if pc > 0:
        y = 1196 + int((1 - pc) * 30)
        d.rounded_rectangle((70, y, 1010, y + 178), radius=34, fill=rgba(gold, 245))
        draw_tracked(d, 540, y + 28, "COMMENT YOUR PICK", font(F_BLACK, 56), (10, 12, 20, 255), 2.6, "m")
        draw_tracked(d, 540, y + 104, "NUMBER 1 TO 10 BELOW", font(F_BLACK, 40), (10, 12, 20, 200), 3.0, "m")
    # follow pill
    pf = ease_back((lt - 1.4) / 0.3, 1.6)
    if pf > 0:
        y = 1410 + int((1 - pf) * 30)
        d.rounded_rectangle((150, y, 930, y + 108), radius=54, fill=(10, 14, 26, 235), outline=rgba(gold), width=4)
        draw_tracked(d, 540, y + 28, "FOLLOW FOR MORE EXPLAINERS", font(F_BLACK, 44), (255, 255, 255, 250), 2.0, "m")
    draw_tracked(d, 540, 1560, "@OrrBiologicals  •  ORRBIOLOGICALS.COM", font(F_BLACK, 32), (255, 255, 255, 200), 2.6, "m", shadow=True)
    draw_captions(frame, t, OUTRO_CHUNKS, gold, 1790.0, max_w=970)
    if lt < 0.2:
        frame.paste(Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), 0.3 * (1 - lt / 0.2)), (0, 0))


# --------------------------------------------------------------------------- master frame
def render_frame(t: float) -> Image.Image:
    if t < INTRO["start"] + INTRO["dur"] + 0.32:
        frame = INTRO_BG["studio"].copy()
        draw_intro(frame, t)
        return frame
    cf = card_frame(t)
    if cf is not None:
        return cf
    if t < OUTRO["start"]:
        frame = CHK_BG.copy()
        draw_checklist(frame, t)
        return frame
    frame = OUTRO_BG.copy()
    draw_outro(frame, t)
    # global fade out
    rem = TOTAL - t
    if rem < 0.6:
        frame = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), frame, clamp(rem / 0.6))
    return frame


def init_assets() -> None:
    for c in CARDS:
        prepare_card(c)
    prepare_checklist()
    prepare_outro()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", help="comma list of times (s) to write JPEGs to source/qa/")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--crf", default="20")
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    args = ap.parse_args()
    init_assets()
    if args.stills:
        QA.mkdir(exist_ok=True)
        for s in args.stills.split(","):
            t = float(s)
            im = render_frame(t)
            p = QA / f"still-{t:06.2f}.jpg"
            im.save(p, quality=90)
            print("wrote", p)
        return
    if args.render:
        t0 = time.time()
        t_end = args.end if args.end is not None else TOTAL
        n0 = int(round(args.start * FPS))
        n1 = int(round(t_end * FPS))
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-i", str(AUDIO / "mix.wav"), "-c:v", "libx264", "-preset", args.preset, "-crf", args.crf, "-pix_fmt", "yuv420p",
               "-profile:v", "high", "-level", "4.2", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-shortest", args.out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        for n in range(n0, n1):
            frame = render_frame(n / FPS)
            proc.stdin.write(frame.tobytes())
            if (n - n0) % 150 == 0:
                el = time.time() - t0
                print(f"frame {n}/{n1}  ({el:.0f}s, {(n - n0) / max(el, 0.1):.1f} fps)", flush=True)
        proc.stdin.close()
        rc = proc.wait()
        print(f"done rc={rc} in {time.time() - t0:.0f}s -> {args.out}", flush=True)
        sys.exit(rc)


if __name__ == "__main__":
    main()
