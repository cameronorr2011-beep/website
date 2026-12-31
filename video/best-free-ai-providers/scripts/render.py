#!/usr/bin/env python3
"""Render "10 Best Free AI Model Providers Right Now" (1080x1920, 30 fps), frame by frame.

Graphics: Anton + Barlow Condensed. Backgrounds: live Pexels b-roll frames from the
downloaded asset library, plus an AI-generated hyper-real opening photo
(images/hook-code.jpg, illustrative). Screenshots: real captures of each provider's
site. Panels: Poly Haven metal_plate PBR texture. Photographic finish on every frame:
soft bloom on the highlights, animated film grain and a gentle vignette.
Voice/timeline: film_data.py (edge-tts word timings).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import captions as cap
import film_data as fd

ROOT = fd.ROOT
FONTS = ROOT / "fonts"
SHOTS = ROOT / "screenshots"
IMAGES = ROOT / "images"
BROLL = ROOT / "broll"
CARDS = ROOT / "cards"
ASSETS = ROOT.parents[1] / ".assets"
SHOT_ROOT = ASSETS / "textures" / "polyhaven" / "metal_plate" / "4k" / "metal_plate_diff_4k.jpg"

W, H, FPS, DUR = fd.W, fd.H, fd.FPS, fd.DUR
TOTAL_FRAMES = int(round(DUR * FPS))

WHITE = (255, 255, 255)
INK = (8, 8, 12)
GOLD = (255, 209, 92)
LIME = (199, 240, 90)
F_ANTON = FONTS / "Anton-Regular.ttf"
F_BLACK = FONTS / "BarlowCondensed-Black.ttf"
F_BOLD = FONTS / "BarlowCondensed-Bold.ttf"
F_MED = FONTS / "BarlowCondensed-Medium.ttf"

VOICE_DELAY = fd.VOICE_DELAY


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


def fit_anton_size(draw: ImageDraw.ImageDraw, text: str, max_width: float, start: int, minimum: int = 34) -> int:
    for size in range(start, minimum - 1, -2):
        if draw.textlength(text, font=font(str(F_ANTON), size)) <= max_width:
            return size
    return minimum


def fit_font_size(draw: ImageDraw.ImageDraw, text: str, path: Path, max_width: float, start: int, minimum: int = 18) -> int:
    for size in range(start, minimum - 1, -1):
        if draw.textlength(text, font=font(str(path), size)) <= max_width:
            return size
    return minimum


def wrap_text(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, max_width: float) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and draw.textlength(trial, font=f) > max_width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Backgrounds: Pexels b-roll frames + textures
# ---------------------------------------------------------------------------
META = json.loads((BROLL / "meta.json").read_text())
BASE_W, BASE_H = 1188, 2112


@lru_cache(maxsize=10)
def broll_base(clip: str, idx: int) -> Image.Image:
    path = BROLL / clip / f"f{idx + 1:04d}.jpg"
    im = Image.open(path).convert("RGB")
    return im.resize((BASE_W, BASE_H), Image.Resampling.BICUBIC)


def broll_index(clip: str, local: float) -> int:
    n = META[clip]["frames"]
    return int(max(0.0, local) * META[clip]["fps"]) % n


@lru_cache(maxsize=4)
def shot_image(name: str) -> Image.Image:
    return Image.open(SHOTS / name).convert("RGB")


@lru_cache(maxsize=8)
def dark_texture(w: int, h: int) -> Image.Image:
    src = Image.open(SHOT_ROOT).convert("RGB")
    sw, sh = src.size
    scale = max(w / sw, h / sh)
    src = src.resize((max(w, int(sw * scale)), max(h, int(sh * scale))), Image.Resampling.LANCZOS)
    left, top = (src.width - w) // 2, (src.height - h) // 2
    src = src.crop((left, top, left + w, top + h))
    src = ImageEnhance.Brightness(src).enhance(0.22)
    src = ImageEnhance.Color(src).enhance(0.55)
    return src


def crop_bg(base: Image.Image, zoom: float, fx: float, fy: float, sx: float = 0.0, sy: float = 0.0) -> Image.Image:
    bw, bh = base.size
    ww = W / zoom
    wh = H / zoom
    cx = clamp(fx * bw + sx, ww / 2, bw - ww / 2)
    cy = clamp(fy * bh + sy, wh / 2, bh - wh / 2)
    box = (cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2)
    return base.resize((W, H), Image.Resampling.BICUBIC, box=box)


def make_overlay(kind: str) -> Image.Image:
    arr = bytearray()
    for y in range(H):
        if kind == "tier":
            a = 1 - (1 - 0.90 * (1 - smooth((y - 380) / 130))) * (1 - 0.52 * smooth((y - 492) / 40) * (1 - smooth((y - 1150) / 70))) \
                * (1 - 0.92 * smooth((y - 1175) / 230))
        elif kind == "hook":
            a = 1 - (1 - 0.64 * (1 - smooth((y - 120) / 300))) * (1 - 0.38 * smooth((y - 420) / 260)) \
                * (1 - 0.95 * smooth((y - 1150) / 300))
        elif kind == "title":
            a = 1 - (1 - 0.60 * (1 - smooth((y - 140) / 280))) * (1 - 0.44 * smooth((y - 260) / 280)) \
                * (1 - 0.94 * smooth((y - 1280) / 300))
        else:  # outro
            a = 1 - (1 - 0.86 * (1 - smooth((y - 160) / 220))) * (1 - 0.58 * smooth((y - 300) / 260)) \
                * (1 - 0.94 * smooth((y - 1300) / 280))
        row = bytes((7, 7, 11, int(round(clamp(a) * 255)))) * W
        arr.extend(row)
    return Image.frombytes("RGBA", (W, H), bytes(arr))


OVERLAYS = {k: make_overlay(k) for k in ("tier", "hook", "title", "outro")}
WHITE_IMG = Image.new("RGB", (W, H), (255, 255, 255))


def flash(frame: Image.Image, strength: float) -> Image.Image:
    if strength <= 0.004:
        return frame
    return Image.blend(frame, WHITE_IMG, clamp(strength, 0.0, 0.5))


def clip_frame(clip: str, offset: float, t: float, shot_start: float, shot_dur: float,
               z0: float = 1.04, z1: float = 1.16, fx0: float = 0.5, fx1: float = 0.5,
               fy0: float = 0.5, fy1: float = 0.5, impact: bool = True) -> Image.Image:
    idx = broll_index(clip, offset + (t - shot_start))
    base = broll_base(clip, idx)
    p = ease_in_out(clamp((t - shot_start) / max(shot_dur, 0.7)))
    zoom = lerp(z0, z1, p)
    fx = lerp(fx0, fx1, p) + 0.010 * math.sin(t * 2.1)
    fy = lerp(fy0, fy1, p) + 0.008 * math.sin(t * 1.7)
    dt = t - shot_start
    frame = None
    if impact:
        imp = math.exp(-dt * 16.0)
        zoom += 0.07 * imp
        amp = 12.0 * math.exp(-dt * 19.0)
        sx = amp * math.sin(dt * 95.0)
        sy = amp * math.cos(dt * 81.0)
        frame = crop_bg(base, zoom, fx, fy, sx, sy)
        frame = flash(frame, 0.24 * math.exp(-dt * 26.0))
    if frame is None:
        frame = crop_bg(base, zoom, fx, fy)
    return frame


@lru_cache(maxsize=2)
def hero_photo(name: str) -> Image.Image:
    """Photoreal AI still, cover-scaled and centre-cropped to the b-roll base canvas."""
    im = Image.open(IMAGES / name).convert("RGB")
    sw, sh = im.size
    scale = max(BASE_W / sw, BASE_H / sh) * 1.012
    im = im.resize((int(round(sw * scale)), int(round(sh * scale))), Image.Resampling.LANCZOS)
    left, top = (im.width - BASE_W) // 2, (im.height - BASE_H) // 2
    return im.crop((left, top, left + BASE_W, top + BASE_H))


# ---------------------------------------------------------------------------
# Hyper-real photographic finish: bloom, animated grain, vignette
# ---------------------------------------------------------------------------
_GRAIN: list[np.ndarray] = []
_VIGNETTE: np.ndarray | None = None


def _init_finish() -> None:
    global _VIGNETTE
    rng = np.random.default_rng(20261229)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx / (W - 1) - 0.5) * 2.0
    ny = (yy / (H - 1) - 0.5) * 2.0
    r = np.sqrt(nx * nx + (ny * 0.92) ** 2) / 1.36
    v = 1.0 - 0.30 * np.clip((r - 0.42) / 0.58, 0.0, 1.0) ** 1.8
    _VIGNETTE = v[..., None].astype(np.float32)
    for _ in range(6):
        _GRAIN.append(rng.normal(0.0, 1.0, (H, W)).astype(np.float32))


_init_finish()
_HIGHLIGHT_BASE: dict[tuple[int, int], Image.Image] = {}


def photo_finish(frame: Image.Image, n: int) -> Image.Image:
    """Halation on the highlights, animated film grain and a gentle lens vignette."""
    sw, sh = W // 4, H // 4
    small = frame.resize((sw, sh), Image.Resampling.BILINEAR)
    base = _HIGHLIGHT_BASE.get((sw, sh))
    if base is None:
        base = Image.new("RGB", (sw, sh), (108, 108, 108))
        _HIGHLIGHT_BASE[(sw, sh)] = base
    hi = ImageChops.subtract(small, base, scale=1.0)
    hi = hi.filter(ImageFilter.GaussianBlur(5.5))
    hi = ImageEnhance.Brightness(hi).enhance(0.85)
    glow = hi.resize((W, H), Image.Resampling.BILINEAR)
    out = ImageChops.screen(frame, glow)
    arr = np.asarray(out, dtype=np.float32)
    g = _GRAIN[n % len(_GRAIN)]
    arr += (g * 5.0)[..., None]
    arr *= _VIGNETTE
    np.clip(arr, 0.0, 255.0, out=arr)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


# ---------------------------------------------------------------------------
# Title mosaic: the ten real screenshots drift on their own phases
# ---------------------------------------------------------------------------
MOSAIC_W, MOSAIC_H = 660, 1174
M_COLS, M_ROWS, M_GAP, M_MARGIN = 4, 3, 14, 14
M_TW = (MOSAIC_W - M_MARGIN * 2 - M_GAP * (M_COLS - 1)) // M_COLS
M_TH = (MOSAIC_H - M_MARGIN * 2 - M_GAP * (M_ROWS - 1)) // M_ROWS
M_OVER = 1.20


def _build_mosaic_tiles() -> list[Image.Image]:
    ordered = list(reversed(fd.PROVIDERS))  # #10 first at top-left, #1 last
    tiles: list[Image.Image] = []
    for i in range(M_COLS * M_ROWS):
        if i < len(ordered):
            shot = shot_image(ordered[i]["shot"])
            sw, sh = shot.size
            sc = max(M_TW / sw, M_TH / sh) * M_OVER
            tile = shot.resize((int(sw * sc) + 1, int(sh * sc) + 1), Image.Resampling.LANCZOS)
            tile = ImageEnhance.Brightness(tile).enhance(0.5)
            tile = ImageEnhance.Color(tile).enhance(1.15)
        else:
            tile = Image.new("RGB", (int(M_TW * M_OVER) + 2, int(M_TH * M_OVER) + 2),
                             (34, 26, 10) if i == 10 else (18, 18, 26))
        tiles.append(tile)
    return tiles


MOSAIC_TILES = _build_mosaic_tiles()


def mosaic_frame(t: float) -> Image.Image:
    """Live mosaic: each screenshot tile drifts and breathes on its own phase."""
    canvas = Image.new("RGB", (MOSAIC_W, MOSAIC_H), INK)
    for i, tile in enumerate(MOSAIC_TILES):
        col, row = i % M_COLS, i // M_COLS
        x = M_MARGIN + col * (M_TW + M_GAP)
        y = M_MARGIN + row * (M_TH + M_GAP)
        tw, th = tile.size
        base_w, base_h = tw / M_OVER, th / M_OVER
        ph = i * 1.37
        z = 1.0 + 0.045 * (0.5 + 0.5 * math.sin(t * 0.95 + ph))
        cw, ch = base_w / z, base_h / z
        ax, ay = (tw - cw) / 2.0, (th - ch) / 2.0
        cx = clamp(ax + ax * 0.72 * math.sin(t * 0.8 + ph * 2.1), 0.0, tw - cw)
        cy = clamp(ay + ay * 0.72 * math.cos(t * 0.7 + ph * 1.7), 0.0, th - ch)
        piece = tile.resize((M_TW, M_TH), Image.Resampling.BICUBIC, box=(cx, cy, cx + cw, cy + ch))
        canvas.paste(piece, (x, y))
    canvas = canvas.filter(ImageFilter.GaussianBlur(1.4))
    return canvas.resize((BASE_W, BASE_H), Image.Resampling.BICUBIC)


# ---------------------------------------------------------------------------
# Panel texture tile + card shadow (precomputed)
# ---------------------------------------------------------------------------
TILE_W, TILE_H, TILE_GAP, TILES_Y = 312, 180, 18, 964
TILES_X0 = 54
CHIP_X, CHIP_W, CHIP_H, CHIP_GAP, CHIP_Y0 = 54, 322, 56, 12, 544
CARD_X, CARD_Y, CARD_W, CARD_H, CHROME_H = 392, 524, 632, 420, 44
CATCH_Y0, CATCH_Y1 = 1166, 1304


def rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return m


TILE_MASK = rounded_mask(TILE_W, TILE_H, 26)
TILE_TEX = dark_texture(TILE_W, TILE_H)
TILE_RGBA = ImageEnhance.Brightness(TILE_TEX).enhance(1.7).convert("RGBA")
TILE_RGBA.putalpha(TILE_MASK.point(lambda v: int(v * 0.82)))
CARD_MASK = rounded_mask(CARD_W, CARD_H, 24)

_sw, _sh = CARD_W + 140, CARD_H + 140
_shadow = Image.new("RGBA", (_sw, _sh), (0, 0, 0, 0))
ImageDraw.Draw(_shadow).rounded_rectangle((70, 78, 70 + CARD_W, 78 + CARD_H), radius=26, fill=(0, 0, 0, 185))
CARD_SHADOW = _shadow.filter(ImageFilter.GaussianBlur(20))


# ---------------------------------------------------------------------------
# Captions (tokens, cue chunks and line breaks) come from captions.py
# ---------------------------------------------------------------------------
CHUNKS = cap.CHUNKS


def caption_size(draw: ImageDraw.ImageDraw, chunk: dict) -> int:
    for size in (112, 104, 96, 90, 84, 78, 72, 66, 60):
        f = font(str(F_ANTON), size)
        ok = True
        for line in chunk["lines"]:
            text = " ".join(tok["text"] for tok in line)
            if draw.textlength(text, font=f) > 956:
                ok = False
                break
        if ok:
            return size
    return 60


def draw_caption(draw: ImageDraw.ImageDraw, t: float, accent: tuple[int, int, int]) -> None:
    if t < fd.FIRST_SEG_TIME or t >= fd.OUTRO["start"]:
        return
    chunk = None
    for c in CHUNKS:
        if c["start"] <= t < c["end"]:
            chunk = c
            break
    if chunk is None:
        return
    size = caption_size(draw, chunk)
    f_base = font(str(F_ANTON), size)
    line_h = size * 0.90
    n_lines = len(chunk["lines"])
    block_h = line_h * n_lines
    p_in = ease_out((t - chunk["start"]) / 0.12)
    slide = (1 - p_in) * 40
    top_y = 1500 - block_h / 2 + slide + line_h * 0.5

    active = None
    for tok in chunk["tokens"]:
        if tok["start"] <= t + 1e-6:
            active = tok

    bar_w = 104 * p_in
    draw.rounded_rectangle((540 - bar_w / 2, top_y - line_h * 0.5 - 32, 540 + bar_w / 2, top_y - line_h * 0.5 - 22),
                           radius=5, fill=(*accent, 255))

    for li, line in enumerate(chunk["lines"]):
        cy = top_y + li * line_h
        word_gap = size * 0.24
        widths = [draw.textlength(tok["text"], font=f_base) for tok in line]
        total = sum(widths) + word_gap * (len(line) - 1)
        x = 540 - total / 2
        for tok, w in zip(line, widths):
            wcx = x + w / 2
            txt = tok["text"]
            if tok is active:
                age = t - tok["start"]
                pop = 1.06 + 0.07 * math.exp(-max(0.0, age) * 14.0)
                f_act = font(str(F_ANTON), int(size * pop))
                draw.text((wcx + 5, cy - 1), txt, font=f_act, fill=(0, 0, 0, 195), anchor="mm")
                draw.text((wcx, cy - 7), txt, font=f_act, fill=(*accent, 255), anchor="mm",
                          stroke_width=7, stroke_fill=(0, 0, 0, 255))
            elif active is None or tok["start"] > active["start"]:
                draw.text((wcx, cy), txt, font=f_base, fill=(0, 0, 0, 150), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 150))
                draw.text((wcx, cy), txt, font=f_base, fill=(255, 255, 255, 142), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 140))
            else:
                draw.text((wcx + 4, cy + 6), txt, font=f_base, fill=(0, 0, 0, 195), anchor="mm")
                draw.text((wcx, cy), txt, font=f_base, fill=(*WHITE, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
            x += w + word_gap


# ---------------------------------------------------------------------------
# Provider frame
# ---------------------------------------------------------------------------
def draw_top_bar(draw: ImageDraw.ImageDraw, t: float, p: dict | None) -> None:
    draw_tracked(draw, 64, 60, "BEST FREE AI  •  2026", font(str(F_BLACK), 34), (255, 255, 255, 230), 3.0)
    if p is not None:
        acc = p["accent_rgb"]
        f_r = font(str(F_BLACK), 34)
        tail = f" / {len(fd.PROVIDERS)}"
        w_tail = tracked_width(draw, tail, f_r, 2.2)
        x_tail = 1016 - w_tail
        draw_tracked(draw, x_tail, 60, tail, f_r, (255, 255, 255, 230), 2.2)
        num = str(p["rank"])
        w_num = tracked_width(draw, num, f_r, 2.2)
        x_num = x_tail - w_num
        draw_tracked(draw, x_num, 60, num, f_r, (*acc, 255), 2.2)
        w_rank = tracked_width(draw, "RANK ", f_r, 2.2)
        draw_tracked(draw, x_num - w_rank, 60, "RANK ", f_r, (255, 255, 255, 230), 2.2)
    draw.line((64, 110, 1016, 110), fill=(255, 255, 255, 70), width=2)


def draw_meter(draw: ImageDraw.ImageDraw, t: float, p: dict) -> None:
    acc = p["accent_rgb"]
    dur = p["end"] - p["start"]
    t0 = p["start"] + min(0.55, dur * 0.08)
    prog = ease_out((t - t0) / 0.75)
    fill_score = p["score"] * prog
    x0, x1, y0, hh, gap = 64, 1016, 420, 30, 8
    seg_w = (x1 - x0 - gap * 9) / 10.0
    for i in range(10):
        sx0 = x0 + i * (seg_w + gap)
        draw.rounded_rectangle((sx0, y0, sx0 + seg_w, y0 + hh), radius=7, fill=(255, 255, 255, 40))
        frac = clamp(fill_score - i)
        if frac > 0.01:
            draw.rounded_rectangle((sx0, y0, sx0 + max(8, seg_w * frac), y0 + hh), radius=7, fill=(*acc, 255))
    done = ease_out((t - t0 - 0.75) / 0.4)
    num_txt = f"{p['score'] * done:.1f}"
    f_small = font(str(F_BOLD), 23)
    draw_tracked(draw, 64, 460, "LOW", f_small, (255, 255, 255, 160), 2.2)
    w_high = tracked_width(draw, "HIGH", f_small, 2.2)
    draw_tracked(draw, 1016, 460, "HIGH", f_small, (255, 255, 255, 160), 2.2, "r")
    if t >= t0:
        draw_tracked(draw, 1016 - w_high - 14, 458, num_txt, font(str(F_BLACK), 25), (*acc, 255), 1.2, "r")
    draw_tracked(draw, 540, 460, "FREE VALUE SCORE  •  OUR RATING", f_small, (255, 255, 255, 150), 2.0, "m")


def draw_badge(draw: ImageDraw.ImageDraw, t: float, p: dict) -> None:
    acc = p["accent_rgb"]
    enter = ease_out((t - p["start"]) / 0.24)
    bump = 1.0 + 0.05 * math.exp(-max(0.0, t - p["start"] - 0.15) * 12.0)
    x0, y0, x1, y1 = 744, 146, 1016, 392
    draw.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(8, 8, 13, 205), outline=(*acc, 255), width=3)
    if p.get("winner"):
        draw.rounded_rectangle((776, 122, 984, 162), radius=20, fill=(*acc, 255))
        draw_tracked(draw, 880, 130, "OUR NO. 1", font(str(F_BLACK), 27), (8, 8, 12, 255), 3.0, "m")
        label_y = 176
    else:
        label_y = 170
    draw_tracked(draw, 880, label_y, p["badge"]["label"], font(str(F_BLACK), 23), (*acc, 255), 2.4, "m")
    val = p["badge"]["value"]
    vsize = fit_anton_size(draw, val, 236, 98)
    vsize = int(vsize * min(1.08, bump))
    vt = str(vsize)
    draw.text((886, 276), val, font=font(str(F_ANTON), int(vt)), fill=(0, 0, 0, 180), anchor="mm")
    draw.text((880, 268), val, font=font(str(F_ANTON), int(vt)), fill=(*acc, 255), anchor="mm")
    f_sub = font(str(F_BOLD), 22)
    sub_lines = wrap_text(draw, p["badge"]["sub"], f_sub, 228)[:2]
    y = 338
    for line in sub_lines:
        draw.text((880, y), line, font=f_sub, fill=(255, 255, 255, 205), anchor="ma")
        y += 26


def draw_shot_card(canvas: Image.Image, draw: ImageDraw.ImageDraw, local: float, p: dict, t: float) -> None:
    p_in = ease_back(clamp((local - 0.03) / 0.36), 1.5)
    slide = (1 - p_in) * 150
    if p_in <= 0.001:
        return
    tilt = lerp(-4.6, -1.4, ease_out(clamp(local / 1.1)))
    # composited screenshot area
    img = shot_image(p["shot"])
    sw, sh = img.size
    zoom = lerp(1.02, 1.12, ease_in_out(clamp(local / max(p["end"] - p["start"], 1.0))))
    crop_w = sw / zoom
    crop_h = crop_w * (CARD_H - CHROME_H) / CARD_W
    fx = 0.5 + 0.012 * math.sin(t * 0.9)
    fy = lerp(0.40, 0.52, ease_in_out(clamp(local / max(p["end"] - p["start"], 1.0))))
    cx = clamp(fx * sw, crop_w / 2, sw - crop_w / 2)
    cy = clamp(fy * sh, crop_h / 2, sh - crop_h / 2)
    area = img.resize((CARD_W, CARD_H - CHROME_H), Image.Resampling.BICUBIC,
                      box=(cx - crop_w / 2, cy - crop_h / 2, cx + crop_w / 2, cy + crop_h / 2))

    card = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, CARD_W - 1, CARD_H - 1), radius=24, fill=(13, 13, 19, 255))
    card.paste(area, (0, CHROME_H))
    cd.rectangle((0, 0, CARD_W - 1, CHROME_H), fill=(25, 25, 36, 255))
    cd.rectangle((0, CHROME_H - 10, CARD_W - 1, CHROME_H), fill=(25, 25, 36, 255))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        cd.ellipse((18 + i * 24, 15, 30 + i * 24, 27), fill=(*c, 255))
    url_txt = p["url"]
    f_url = font(str(F_BOLD), 20)
    size_u = fit_font_size(cd, url_txt, F_BOLD, 420, 20, 14)
    f_url = font(str(F_BOLD), size_u)
    tw_u = cd.textlength(url_txt, font=f_url)
    cd.rounded_rectangle((104, 8, min(CARD_W - 14, 104 + tw_u + 44), 36), radius=14, fill=(44, 44, 60, 255))
    cd.ellipse((116, 17, 126, 27), fill=(120, 230, 140, 255))
    cd.text((136, 22), url_txt, font=f_url, fill=(232, 232, 240, 255), anchor="lm")
    # accent corner tag
    cd.rounded_rectangle((CARD_W - 116, 50, CARD_W - 16, 86), radius=18, fill=(*p["accent_rgb"], 255))
    cd.text((CARD_W - 66, 68), "REAL SITE", font=font(str(F_BLACK), 21), fill=(8, 8, 12, 255), anchor="mm")
    # rounded corners + border
    card.putalpha(CARD_MASK)
    cd.rounded_rectangle((0, 0, CARD_W - 1, CARD_H - 1), radius=24, outline=(255, 255, 255, 80), width=2)
    rotated = card.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)

    cx_card = CARD_X + CARD_W // 2 + slide
    cy_card = CARD_Y + CARD_H // 2
    sh_a = CARD_SHADOW.copy()
    if p_in < 1.0:
        alpha = sh_a.getchannel("A").point(lambda v: int(v * clamp(p_in)))
        sh_a.putalpha(alpha)
    canvas.alpha_composite(sh_a, (int(cx_card - _sw // 2), int(cy_card - _sh // 2)))
    canvas.alpha_composite(rotated, (int(cx_card - rotated.width / 2), int(cy_card - rotated.height / 2)))


def draw_chips(draw: ImageDraw.ImageDraw, t: float, p: dict) -> None:
    acc = p["accent_rgb"]
    for i, ((text, _), cue) in enumerate(zip(p["chips"], p["chip_times"])):
        if t < cue:
            continue
        pr = ease_back(clamp((t - cue) / 0.24), 1.8)
        x = CHIP_X - (1 - pr) * 60
        y = CHIP_Y0 + i * (CHIP_H + CHIP_GAP)
        draw.rounded_rectangle((x + 3, y + 5, x + CHIP_W + 3, y + CHIP_H + 5), radius=16, fill=(0, 0, 0, 130))
        draw.rounded_rectangle((x, y, x + CHIP_W, y + CHIP_H), radius=16, fill=(10, 10, 16, 222),
                               outline=(255, 255, 255, 42), width=2)
        draw.rounded_rectangle((x, y, x + 9, y + CHIP_H), radius=4, fill=(*acc, 255))
        size = fit_font_size(draw, text, F_BLACK, CHIP_W - 40, 29, 18)
        draw.text((x + 24, y + CHIP_H / 2 + 1), text, font=font(str(F_BLACK), size), fill=(*WHITE, 255), anchor="lm")
    # source stamp under the chips
    stamp_t = p["start"] + 0.42
    if t >= stamp_t:
        pr = ease_out((t - stamp_t) / 0.3)
        y = 862
        draw.rounded_rectangle((CHIP_X, y, CHIP_X + CHIP_W, y + 48), radius=24, fill=(8, 12, 10, 205),
                               outline=(110, 230, 140, 150), width=2)
        draw.ellipse((CHIP_X + 18, y + 18, CHIP_X + 30, y + 30), fill=(110, 230, 140, int(255 * pr)))
        draw_tracked(draw, CHIP_X + 42, y + 13, "CHECKED 29 DEC 2026", font(str(F_BLACK), 21), (215, 255, 225, int(230 * pr)), 1.8)


NUM_RE = re.compile(r"^([~$]?)(\d[\d,]*\.?\d*)(.*)$")


def parse_tile_value(val: str):
    m = NUM_RE.match(val)
    if not m:
        return None
    prefix, num_s, suffix = m.groups()
    num_s_clean = num_s.replace(",", "")
    decimals = len(num_s_clean.split(".")[1]) if "." in num_s_clean else 0
    return prefix, float(num_s_clean), decimals, suffix


def fmt_num(v: float, decimals: int) -> str:
    if decimals > 0:
        return f"{v:.{decimals}f}"
    return f"{int(round(v)):,}"


def draw_tiles(canvas: Image.Image, draw: ImageDraw.ImageDraw, t: float, p: dict) -> None:
    acc = p["accent_rgb"]
    for i, ((value, label, _), cue) in enumerate(zip(p["tiles"], p["tile_times"])):
        pop_t = p["start"] + 0.28 + 0.15 * i
        if t < pop_t:
            continue
        pr = ease_back(clamp((t - pop_t) / 0.26), 1.7)
        dy = (1 - pr) * 42
        x = TILES_X0 + i * (TILE_W + TILE_GAP)
        y = TILES_Y + dy
        # textured glass tile
        draw.rounded_rectangle((x + 4, y + 7, x + TILE_W + 4, y + TILE_H + 7), radius=26, fill=(0, 0, 0, 120))
        draw.rounded_rectangle((x, y, x + TILE_W, y + TILE_H), radius=26, fill=(9, 9, 14, 235))
        canvas.alpha_composite(TILE_RGBA, (int(x), int(y)))
        draw.rounded_rectangle((x, y, x + TILE_W, y + TILE_H), radius=26, outline=(255, 255, 255, 52), width=2)
        draw.rounded_rectangle((x + 10, y, x + TILE_W - 10, y + 7), radius=4, fill=(*acc, 235))

        # value: placeholder dash until the cue, then count up / pop
        active_t = max(cue, pop_t)
        v_cx = x + TILE_W / 2
        v_cy = y + 70
        parsed = parse_tile_value(value)
        if t < active_t:
            draw.text((v_cx, v_cy), "—", font=font(str(F_ANTON), 64), fill=(255, 255, 255, 70), anchor="mm")
        else:
            lt = t - active_t
            cp = ease_out(clamp(lt / 0.6))
            bump = 1.0 + 0.10 * math.exp(-lt * 11.0)
            if parsed is None:
                num = 1.0
                txt = value
            else:
                prefix, num, decimals, suffix = parsed
                if num <= 1 and suffix.strip() in ("M",):
                    shown = 1.0 if cp > 0.25 else 0.0
                    txt = f"{prefix}{fmt_num(shown, 0)}{suffix}" if shown else f"{prefix}0{suffix}"
                else:
                    shown = num * cp
                    txt = f"{prefix}{fmt_num(shown, decimals)}{suffix}"
            size = fit_anton_size(draw, value, TILE_W - 34, 72)
            size = int(min(84, size * min(1.09, bump)))
            draw.text((v_cx + 3, v_cy + 4), txt, font=font(str(F_ANTON), size), fill=(0, 0, 0, 170), anchor="mm")
            draw.text((v_cx, v_cy), txt, font=font(str(F_ANTON), int(size)), fill=(*acc, 255), anchor="mm")
        # label
        f_lab = font(str(F_BOLD), 21)
        lab_lines = wrap_text(draw, label, f_lab, TILE_W - 34)[:2]
        ly = y + 118 if len(lab_lines) == 1 else y + 106
        for line in lab_lines:
            draw.text((v_cx, ly), line, font=f_lab, fill=(255, 255, 255, 210), anchor="ma")
            ly += 25
        # loading bar
        bx0, bx1, by = x + 22, x + TILE_W - 22, y + TILE_H - 20
        draw.rounded_rectangle((bx0, by, bx1, by + 6), radius=3, fill=(255, 255, 255, 40))
        if t >= active_t:
            bp = ease_out(clamp((t - active_t) / 0.7))
            draw.rounded_rectangle((bx0, by, bx0 + max(6, (bx1 - bx0) * bp), by + 6), radius=3, fill=(*acc, 255))


def draw_catch(draw: ImageDraw.ImageDraw, t: float, p: dict) -> None:
    cue = p["catch_time"]
    if t < cue:
        return
    acc = p["accent_rgb"]
    lt = t - cue
    pr = ease_back(clamp(lt / 0.26), 1.5)
    dy = (1 - pr) * 48
    x0, y0, x1, y1 = 54, CATCH_Y0 + dy, 1026, CATCH_Y1 + dy
    draw.rounded_rectangle((x0 + 4, y0 + 8, x1 + 4, y1 + 8), radius=28, fill=(0, 0, 0, 130))
    draw.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(8, 8, 13, 228), outline=(*acc, 255), width=4)
    # label pill
    draw.rounded_rectangle((x0 + 26, y0 + 20, x0 + 26 + 190, y0 + 20 + 42), radius=21, fill=(*acc, 255))
    draw_tracked(draw, x0 + 26 + 95, y0 + 27, "THE CATCH", font(str(F_BLACK), 27), (8, 8, 12, 255), 3.2, "m")
    # warning ticks on the right
    for k in range(3):
        tx = x1 - 44 - k * 20
        draw.polygon([(tx, y0 + 26), (tx + 8, y0 + 42), (tx - 8, y0 + 42)], fill=(*acc, int(220 - k * 50)))
    # message
    msg = p["catch"]
    for size in (40, 37, 34, 31, 28):
        f_msg = font(str(F_BLACK), size)
        lines = wrap_text(draw, msg, f_msg, 900)
        if len(lines) <= 2:
            break
    ly = y0 + 74 if len(lines) == 2 else y0 + 86
    for line in lines[:2]:
        draw.text((x0 + 28, ly), line, font=f_msg, fill=(*WHITE, 255), anchor="la")
        ly += int(size * 1.06)


def provider_frame(t: float) -> Image.Image:
    p = fd.provider_at(t)
    assert p is not None
    acc = p["accent_rgb"]
    s = p["start"]
    local = t - s
    clip1, off1 = p["broll"]
    clip2, off2 = p["broll2"]
    if t < p["bcut_time"]:
        bg = clip_frame(clip1, off1, t, s, p["bcut_time"] - s, z0=1.05, z1=1.17, fx0=0.48, fx1=0.52, fy0=0.48, fy1=0.52)
    else:
        bg = clip_frame(clip2, off2, t, p["bcut_time"], p["end"] - p["bcut_time"], z0=1.17, z1=1.05, fx0=0.54, fx1=0.48,
                        fy0=0.46, fy1=0.52)
    canvas = bg.convert("RGBA")
    canvas.alpha_composite(OVERLAYS["tier"])
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw_top_bar(draw, t, p)
    # tag + title
    enter = ease_out(local / 0.24)
    xoff = -75 * (1 - enter)
    draw_tracked(draw, 64 + xoff, 136, p["tag"], font(str(F_BLACK), 33), (*acc, 255), 3.2)
    y_line = 172
    for i, (text, size) in enumerate(p["title"]):
        pp = ease_back(clamp((local - 0.03 - 0.06 * i) / 0.24), 1.8)
        if pp <= 0.001:
            continue
        dx = 64 + xoff + (1 - pp) * 40
        fill = WHITE if i == 0 and len(p["title"]) == 1 else (WHITE if i == 0 else acc)
        if len(p["title"]) == 1:
            fill = WHITE
        f_t = font(str(F_ANTON), size)
        draw.text((dx + 5, y_line + 7), text, font=f_t, fill=(0, 0, 0, 190), anchor="la")
        draw.text((dx, y_line), text, font=f_t, fill=(*fill, 255), anchor="la")
        y_line += int(size * 0.90)

    draw_badge(draw, t, p)
    draw_meter(draw, t, p)
    draw_shot_card(canvas, draw, local, p, t)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw_chips(draw, t, p)
    draw_tiles(canvas, draw, t, p)
    draw_catch(draw, t, p)
    draw_caption(draw, t, acc)

    # bottom brand line
    draw_tracked(draw, 64, 1824, "BEST FREE AI PROVIDERS  •  DEC 2026", font(str(F_BOLD), 23), (255, 255, 255, 135), 2.8)
    draw_tracked(draw, 1016, 1824, f"{p['rank']:02d} / 10", font(str(F_BLACK), 23), (*acc, 205), 2.4, "r")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# Intro frames (hook + title card)
# ---------------------------------------------------------------------------
def render_hook(t: float) -> Image.Image:
    intro = fd.INTRO
    if t < intro["free"]:
        # hyper-real opening photo (AI-generated, illustrative): coder at night, slow push-in
        base = hero_photo("hook-code.jpg")
        p = ease_in_out(clamp(t / max(intro["free"], 0.1)))
        zoom = lerp(1.075, 1.155, p)
        fx = 0.50 + 0.006 * math.sin(t * 1.8)
        fy = lerp(0.50, 0.53, p)
        sx = 5.0 * math.sin(t * 2.3)
        sy = 4.0 * math.cos(t * 1.9)
        bg = crop_bg(base, zoom, fx, fy, sx, sy)
        bg = ImageEnhance.Brightness(bg).enhance(1.0 + 0.028 * math.sin(t * 9.0))
    else:
        bg = clip_frame("9847377_city-night-drone", 2.0, t, intro["free"], intro["ten"] - intro["free"], z0=1.20, z1=1.06,
                        fx0=0.56, fx1=0.5, fy0=0.44, fy1=0.5)
    canvas = bg.convert("RGBA")
    canvas.alpha_composite(OVERLAYS["hook"])
    draw = ImageDraw.Draw(canvas, "RGBA")
    hot = rgb("#C7F05A")

    p1 = ease_back(t / 0.22, 2.0)
    draw_mixed_line(draw, 540, 588 + (1 - p1) * 60, [("STRONG AI", WHITE)], font(str(F_ANTON), fit_anton_size(draw, "STRONG AI", 950, 168)), 9)
    p1b = ease_back((t - 0.10) / 0.24, 2.0)
    draw_mixed_line(draw, 540, 758 + (1 - p1b) * 60, [("MODELS.", WHITE)], font(str(F_ANTON), 168), 9)

    if t >= intro["free"] - 0.02:
        lt = t - (intro["free"] - 0.02)
        pf = ease_back(lt / 0.24, 2.2)
        dy = (1 - pf) * 90
        draw_mixed_line(draw, 540, 950 + dy, [("FREE.", hot)], font(str(F_ANTON), 270), 13)
        if lt > 0.12:
            lw = 620 * ease_out((lt - 0.12) / 0.26)
            draw.rounded_rectangle((540 - lw / 2, 1232, 540 + lw / 2, 1252), radius=10, fill=(*hot, 255))
    if t >= intro["now"] - 0.02:
        lt = t - (intro["now"] - 0.02)
        pn = ease_back(lt / 0.22, 2.0)
        dy = (1 - pn) * 70
        draw_mixed_line(draw, 540, 1290 + dy, [("RIGHT NOW.", WHITE)], font(str(F_ANTON), 150), 11)
    draw_tracked(draw, 540, 1560, "10 PROVIDERS  •  ZERO DOLLARS  •  DEC 2026", font(str(F_BLACK), 35),
                 (255, 255, 255, 225), 3.4, "m", shadow=True)
    for y in (0, 1888):
        for i in range(-2, 20):
            x = i * 64 + int((t * 40) % 64)
            draw.polygon([(x, y), (x + 34, y), (x + 22, y + 32), (x - 12, y + 32)], fill=(*hot, 95))
    return canvas.convert("RGB")


def render_title(t: float) -> Image.Image:
    intro = fd.INTRO
    lt = t - intro["ten"]
    dur = intro["end"] - intro["ten"]
    p = clamp(lt / dur)
    pe = ease_in_out(p)
    zoom = 1.035 + 0.06 * pe + 0.065 * math.exp(-lt * 16)
    fx = 0.50 + 0.012 * math.sin(t * 1.7)
    fy = 0.50 + 0.008 * math.cos(t * 1.4)
    sx = 10 * math.exp(-lt * 20) * math.sin(lt * 90)
    sy = 8 * math.exp(-lt * 20) * math.cos(lt * 72)
    bg = crop_bg(mosaic_frame(t), zoom, fx, fy, sx, sy)
    bg = flash(bg, 0.30 * math.exp(-lt * 24))
    canvas = bg.convert("RGBA")
    canvas.alpha_composite(OVERLAYS["title"])
    draw = ImageDraw.Draw(canvas, "RGBA")
    gold = GOLD
    hot = rgb("#FF7A1A")

    p0 = ease_out(lt / 0.22)
    draw_tracked(draw, 540, 138 + (1 - p0) * -30, "DECEMBER 2026  •  VERIFIED", font(str(F_BLACK), 46), (*gold, 255), 3.6, "m", shadow=True)
    draw_tracked(draw, 540, 204, "REAL FREE TIERS  •  REAL LIMITS  •  NO SPONSORS", font(str(F_BOLD), 27), (255, 255, 255, 195), 3.0, "m")

    line_specs = [
        ([("10 ", gold), ("BEST FREE", WHITE)], 166, 356, 0.00),
        ([("AI MODEL", WHITE)], 166, 524, 0.10),
        ([("PROVIDERS", gold)], 176, 692, 0.20),
        ([("RIGHT NOW", WHITE)], 176, 878, 0.30),
    ]
    for segs, size, y, delay in line_specs:
        if lt < delay:
            continue
        full = "".join(s for s, _ in segs)
        fit = fit_anton_size(draw, full, 980, size)
        pp = ease_back((lt - delay) / 0.26, 1.9)
        dy = (1 - pp) * 80
        draw_mixed_line(draw, 540, y + dy, segs, font(str(F_ANTON), fit), 11)

    if lt > 0.42:
        lw = 420 * ease_out((lt - 0.42) / 0.3)
        draw.rounded_rectangle((540 - lw / 2, 1086, 540 + lw / 2, 1108), radius=11, fill=(*hot, 255))

    # pills revealed on the spoken words
    if t >= intro["ten"] + 0.12:
        pp = ease_back((t - intro["ten"] - 0.12) / 0.24, 1.8)
        y = 1196 + (1 - pp) * 46
        draw.rounded_rectangle((126, y, 520, y + 92), radius=46, fill=(*gold, 255))
        draw_tracked(draw, 323, y + 22, "TEN PROVIDERS", font(str(F_BLACK), 43), (8, 8, 12, 255), 2.2, "m")
    if t >= intro["zero"] - 0.02:
        pp = ease_back((t - intro["zero"] + 0.02) / 0.24, 1.8)
        y = 1196 + (1 - pp) * 46
        draw.rounded_rectangle((546, y, 954, y + 92), radius=46, fill=(8, 8, 12, 200), outline=(*gold, 255), width=3)
        draw_tracked(draw, 750, y + 24, "ZERO DOLLARS", font(str(F_BLACK), 41), (*WHITE, 255), 2.0, "m")
    if t >= intro["title"] - 0.02:
        pp = ease_back((t - intro["title"] + 0.02) / 0.24, 1.8)
        y = 1318 + (1 - pp) * 40
        draw.rounded_rectangle((236, y, 844, y + 84), radius=42, fill=(8, 8, 12, 205), outline=(*hot, 255), width=3)
        draw_tracked(draw, 540, y + 17, "RANKED 10 TO 1  •  LET'S GO", font(str(F_BLACK), 40), (*gold, 255), 2.4, "m")

    draw_tracked(draw, 540, 1470, "PRICES, MODELS & LIMITS CHECKED DEC 2026", font(str(F_BLACK), 28),
                 (255, 255, 255, 190), 2.8, "m", shadow=True)
    for y in (0, 1888):
        for i in range(-2, 20):
            x = i * 64 + int((t * 40) % 64)
            draw.polygon([(x, y), (x + 34, y), (x + 22, y + 32), (x - 12, y + 32)], fill=(*gold, 95))
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# Outro
# ---------------------------------------------------------------------------
OUTRO_ROWS = [
    ("q1", "CHAT FREE?", "QWEN  •  DEEPSEEK  •  MISTRAL", "#B48CFF"),
    ("q2", "API FREE?", "GOOGLE AI STUDIO  •  OPENROUTER  •  GROQ", "#5B8CFF"),
    ("q3", "CODING AGENT?", "FREEBUFF", "#FFB020"),
    ("q4", "GPU?", "KAGGLE", "#36C5F0"),
]


def render_outro(t: float) -> Image.Image:
    o = fd.OUTRO
    lt = t - o["start"]
    dur = o["end"] - o["start"]
    p = clamp(lt / dur)
    pe = ease_in_out(p)
    bg = clip_frame("28291384_forest-sunset", 1.5, t, o["start"], dur, z0=1.05, z1=1.18, fx0=0.48, fx1=0.54, fy0=0.5, fy1=0.46)
    bg = Image.blend(bg, Image.new("RGB", (W, H), (70, 42, 8)), 0.10)
    canvas = bg.convert("RGBA")
    canvas.alpha_composite(OVERLAYS["outro"])
    draw = ImageDraw.Draw(canvas, "RGBA")
    gold = GOLD
    gold_soft = rgb("#FFE7A3")

    # drifting gold sparkles
    rnd = random.Random(77)
    for _ in range(30):
        bx, by = rnd.uniform(40, 1040), rnd.uniform(120, 1800)
        phase, speed = rnd.uniform(0, 6.28), rnd.uniform(0.5, 1.3)
        tw = 0.5 + 0.5 * math.sin(phase + t * speed * 2.2)
        yy = (by - lt * rnd.uniform(6, 20)) % 1800 + 80
        r = rnd.uniform(2.5, 5.5) * (0.6 + 0.5 * tw)
        a = int(55 + 140 * tw)
        draw.ellipse((bx - r, yy - r, bx + r, yy + r), fill=(*gold_soft, a))

    p0 = ease_out(lt / 0.22)
    draw_tracked(draw, 540, 74 + (1 - p0) * -25, "PICK YOUR TRADE", font(str(F_BLACK), 46), (*gold, 255), 5.0, "m", shadow=True)
    draw_tracked(draw, 540, 132, "FOUR WAYS TO USE STRONG MODELS FOR FREE", font(str(F_BOLD), 26), (255, 255, 255, 190), 3.2, "m")

    for i, (key, label, picks, color_hex) in enumerate(OUTRO_ROWS):
        cue = o[key]
        if t < cue - 0.02:
            continue
        col = rgb(color_hex)
        pp = ease_back((t - cue + 0.02) / 0.26, 1.7)
        dy = (1 - pp) * 46
        x0, y0, x1, y1 = 54, 182 + i * 156 + dy, 1026, 182 + i * 156 + 144 + dy
        draw.rounded_rectangle((x0 + 4, y0 + 7, x1 + 4, y1 + 7), radius=28, fill=(0, 0, 0, 130))
        draw.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(8, 8, 13, 212), outline=(*col, 255), width=3)
        draw.rounded_rectangle((x0, y0, x0 + 10, y1), radius=5, fill=(*col, 255))
        draw_tracked(draw, x0 + 34, y0 + 16, label, font(str(F_BLACK), 31), (*col, 255), 3.0)
        size = fit_anton_size(draw, picks, 900, 52, 28)
        draw.text((x0 + 34, y0 + 56), picks, font=font(str(F_ANTON), size), fill=(*WHITE, 255), anchor="la")

    if t >= o["line"] - 0.02:
        pp = ease_back((t - o["line"] + 0.02) / 0.26, 1.9)
        dy = (1 - pp) * 70
        fit1 = fit_anton_size(draw, "FREE IS NEVER", 960, 128)
        draw_mixed_line(draw, 540, 812 + dy, [("FREE IS NEVER", WHITE)], font(str(F_ANTON), fit1), 10)
        fit2 = fit_anton_size(draw, "QUITE FREE.", 960, 136)
        draw_mixed_line(draw, 540, 934 + dy, [("QUITE FREE.", gold)], font(str(F_ANTON), fit2), 10)

    if t >= o["check"] - 0.02:
        pp = ease_back((t - o["check"] + 0.02) / 0.24, 1.8)
        dy = (1 - pp) * 40
        draw_tracked(draw, 540, 1112 + dy, "CHECK THE LIMITS.  PICK YOUR TRADE.", font(str(F_BLACK), 40),
                     (*gold_soft, 240), 3.0, "m", shadow=True)

    # comment callout
    if t >= o["pick"] - 0.02:
        pp = ease_back((t - o["pick"] + 0.02) / 0.26, 1.8)
        dy = (1 - pp) * 50
        y0, y1 = 1336 + dy, 1540 + dy
        draw.rounded_rectangle((68, y0, 1012, y1), radius=34, fill=(8, 8, 13, 212), outline=(*gold, 255), width=4)
        draw_tracked(draw, 540, y0 + 24, "COMMENT YOUR", font(str(F_BLACK), 38), (*gold, 255), 3.6, "m")
        f_big = font(str(F_ANTON), 92)
        draw.text((540, y0 + 124), "NUMBER ONE PICK", font=f_big, fill=(*WHITE, 255), anchor="mm", stroke_width=1, stroke_fill=(*WHITE, 255))
        draw_tracked(draw, 540, y0 + 170, "WHICH PROVIDER DO YOU ACTUALLY USE?", font(str(F_BOLD), 26),
                     (255, 255, 255, 190), 2.8, "m")

    # follow button
    if t >= o["follow"] - 0.02:
        lt_f = t - (o["follow"] - 0.02)
        pp = ease_back(lt_f / 0.26, 1.8)
        bw = 850 * min(1.0, pp) if pp < 1.0 else 850
        bh = 108
        cy0 = 1596 + (1 - min(1.0, pp)) * 35
        draw.rounded_rectangle((540 - bw / 2, cy0, 540 + bw / 2, cy0 + bh), radius=54, fill=(*gold, 255))
        if pp > 0.6:
            draw_tracked(draw, 540, cy0 + 26, "FOLLOW FOR MORE AI, EXPLAINED", font(str(F_BLACK), 46), (8, 8, 12, 255), 2.0, "m")

    draw_tracked(draw, 540, 1748, "SOURCES: PRICING, DOCS & CONSOLE LIMITS  •  CHECKED 29 DEC 2026", font(str(F_BOLD), 23),
                 (255, 255, 255, 180), 2.4, "m", shadow=True)
    draw_tracked(draw, 540, 1824, "BEST FREE AI PROVIDERS  •  DEC 2026", font(str(F_BOLD), 23), (255, 255, 255, 135), 2.8, "m")
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# Dispatcher + rendering
# ---------------------------------------------------------------------------
def render_frame(t: float) -> Image.Image:
    if t < fd.INTRO["ten"]:
        frame = render_hook(t)
    elif t < fd.INTRO["end"]:
        frame = render_title(t)
    elif t < fd.OUTRO["start"]:
        frame = provider_frame(t)
    else:
        frame = render_outro(t)
    return photo_finish(frame, int(round(t * FPS)))


def render_stills(times: list[float], target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    for t in times:
        frame = render_frame(t)
        out = target_dir / f"frame-{t:06.2f}.jpg"
        frame.save(out, quality=92)
        print("still", out.name, f"{t:.2f}s", flush=True)


def render_video(output: Path, f0: int, f1: int, crf: int | None, preset: str) -> None:
    crf = crf if crf is not None else 21
    output.parent.mkdir(parents=True, exist_ok=True)
    ff_cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-level", "4.2", "-movflags", "+faststart", "-g", "60", str(output),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    try:
        for n, fi in enumerate(range(f0, f1)):
            t = fi / FPS
            frame = render_frame(t)
            proc.stdin.write(frame.tobytes())
            if n % 150 == 0:
                elapsed = time.time() - t_start
                rate = n / max(elapsed, 0.001)
                print(f"frame {n}/{f1 - f0}  t={t:6.2f}s  {rate:4.1f} fps  elapsed {elapsed:5.0f}s", flush=True)
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise SystemExit(f"ffmpeg failed with exit code {rc}")
    except BrokenPipeError:
        raise SystemExit(f"ffmpeg pipe closed early; exit code {proc.wait()}")
    print(f"rendered {f1 - f0} frames in {time.time() - t_start:.1f}s -> {output}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", help="comma-separated times to render as JPEG stills")
    ap.add_argument("--stills-dir", default=str(CARDS / "final-frames"))
    ap.add_argument("--part", help="i/n to render one silent video part")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=DUR)
    ap.add_argument("--crf", type=int, default=21)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--output", default=str(ROOT / "parts" / "video.mp4"))
    args = ap.parse_args()
    if args.stills:
        times = [float(x) for x in args.stills.split(",")]
        render_stills(times, Path(args.stills_dir))
        return
    if args.part:
        i, n = (int(x) for x in args.part.split("/"))
        total = TOTAL_FRAMES
        edges = [round(total * k / n) for k in range(n + 1)]
        f0, f1 = edges[i], edges[i + 1]
        render_video(Path(args.output), f0, f1, args.crf, args.preset)
        return
    if args.render:
        f0, f1 = int(round(args.start * FPS)), min(TOTAL_FRAMES, int(round(args.end * FPS)))
        render_video(Path(args.output), f0, f1, args.crf, args.preset)


if __name__ == "__main__":
    main()
