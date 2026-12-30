#!/usr/bin/env python3
"""Typography + finishing look for the Petrichor short (CPU only, no 3D rendering)."""
from __future__ import annotations

import functools
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SCENE_LEN = 150
END_START = 942          # 31.4 s: end card begins
END_FADE = 15
BLACK_FADE_START = 1036  # fade to black over the last 14 frames
TITLE_COLOR = (255, 252, 244, 255)
ACCENT = (244, 199, 144, 255)
STROKE = (10, 10, 13, 255)
FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"

SCENE_META = [
    ("asphalt", "01", "FIRST RAIN ON HOT ASPHALT", "First rain on asphalt"),
    ("soil", "02", "DRY SOIL TURNING DARK", "Dry soil turning dark"),
    ("porch", "03", "RAIN ON A TIN PORCH ROOF", "Tin porch roof"),
    ("forest", "04", "FOREST TRAIL AFTER THE STORM", "Forest trail after storm"),
    ("window", "05", "RAIN STREAKS BY A WARM LAMP", "Rain by a warm lamp"),
    ("petals", "06", "BEADS ON PETALS AND LEAVES", "Beads on petals"),
    ("steam", "07", "STEAM RISING IN THE SUN", "Steam in the sun"),
]
TITLE_LINES = [["Which", "petrichor"], ["hits", "hardest?"]]
WORD_STARTS = [0.35, 0.78, 1.21, 1.64]
WORD_DUR = 0.42


def smooth(x):
    x = max(0.0, min(1.0, float(x)))
    return x * x * (3.0 - 2.0 * x)


@functools.lru_cache(maxsize=None)
def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def _empty():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _blur_layer(layer, radius):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(radius))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.putalpha(a)
    return out


def _alpha_scale(layer, k):
    if k >= 0.999:
        return layer
    a = layer.split()[3].point(lambda v: int(v * k))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.putalpha(a)
    return out


def _composite_shift(dst, layer, dx=0, dy=0, k=1.0):
    if k <= 0.001:
        return dst
    if dx or dy:
        shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shifted.paste(layer, (int(round(dx)), int(round(dy))))
        layer = shifted
    return Image.alpha_composite(dst, _alpha_scale(layer, k))


def _draw_tracked(draw, x, y, text, fnt, fill, tracking=0.0, stroke_width=0, stroke_fill=None, anchor="l"):
    widths = [fnt.getlength(ch) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    cx = x - total / 2.0 if anchor == "c" else x
    for ch, w in zip(text, widths):
        draw.text((cx, y), ch, font=fnt, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
        cx += w + tracking
    return total


# --------------------------------------------------------------------------- title
@functools.lru_cache(maxsize=80)
def _title_at(tkey):
    """tkey = frame/3 (tenths of a second), capped for the hold."""
    t = tkey / 10.0
    f_main = font("Archivo-Bold.ttf", 104)
    gap = 28.0
    lines = []
    for line in TITLE_LINES:
        ws = [f_main.getlength(w) for w in line]
        total = sum(ws) + gap * (len(ws) - 1)
        lines.append((line, ws, total))
    top = [142.0, 260.0]
    shadow = _empty()
    sd = ImageDraw.Draw(shadow)
    text = _empty()
    td = ImageDraw.Draw(text)
    wi = 0
    for li, (line, ws, total) in enumerate(lines):
        x = (W - total) / 2.0
        for w, ww in zip(line, ws):
            e = smooth((t - WORD_STARTS[wi]) / WORD_DUR)
            if e > 0.001:
                yy = top[li] + (1.0 - e) * 24.0
                sd.text((x, yy + 9), w, font=f_main, fill=(0, 0, 0, 165))
                td.text((x, yy), w, font=f_main, fill=TITLE_COLOR, stroke_width=10, stroke_fill=STROKE)
            x += ww + gap
            wi += 1
    shadow = _blur_layer(shadow, 9)
    # keep shadow colour black at lowered alpha
    out = Image.alpha_composite(shadow, text)
    return out


def title_layer(t):
    tkey = int(round(min(t, 3.0) * 10))
    return _title_at(tkey)


# --------------------------------------------------------------------------- scene label
def label_layer(scene_i, local, t):
    if scene_i >= len(SCENE_META):
        return None
    _, num, label, _ = SCENE_META[scene_i]
    a_in = smooth((local - 12) / 12.0)
    a_out = 1.0 - smooth((local - 136) / 12.0)
    if scene_i == 6:
        a_out *= 1.0 - smooth((local - 30) / 12.0)
    a = a_in * a_out
    if a <= 0.002:
        return None
    f_num = font("BarlowCondensed-Bold.ttf", 48)
    f_lab = font("BarlowCondensed-Bold.ttf", 46)
    wn = f_num.getlength(num)
    wl = sum(f_lab.getlength(ch) for ch in label) + 3.2 * (len(label) - 1)
    gap = 20.0
    total = wn + gap + wl
    x0 = (W - total) / 2.0
    slide = (1.0 - a_in) * 12.0
    y = 1498.0 + slide
    shadow = _empty(); sd = ImageDraw.Draw(shadow)
    text = _empty(); td = ImageDraw.Draw(text)
    sd.text((x0, y + 4), num, font=f_num, fill=(0, 0, 0, 150), stroke_width=6, stroke_fill=(0, 0, 0, 150))
    sd.text((x0 + wn + gap, y + 4), label, font=f_lab, fill=(0, 0, 0, 150), stroke_width=6, stroke_fill=(0, 0, 0, 150))
    td.text((x0, y), num, font=f_num, fill=ACCENT, stroke_width=6, stroke_fill=STROKE)
    _draw_tracked(td, x0 + wn + gap, y, label, f_lab, TITLE_COLOR, tracking=3.2, stroke_width=6, stroke_fill=STROKE)
    shadow = _blur_layer(shadow, 6)
    out = Image.alpha_composite(shadow, text)
    return out, a


# --------------------------------------------------------------------------- end card
PANEL = (96, 598, 984, 1182)
PANEL_R = 40


@functools.lru_cache(maxsize=1)
def _endcard_text_layer():
    layer = _empty()
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = PANEL
    cx = W / 2.0
    # eyebrow
    f_eye = font("BarlowCondensed-Bold.ttf", 33)
    _draw_tracked(d, cx, y0 + 38, "YOUR TURN", f_eye, ACCENT, tracking=6.0, stroke_width=0, anchor="c")
    # heading
    f_head = font("InstrumentSerif-Regular.ttf", 86)
    hw = d.textlength("Comment your number.", font=f_head)
    d.text((cx - hw / 2.0, y0 + 80), "Comment your number.", font=f_head, fill=(255, 252, 245, 255))
    # divider 1
    d.line([(x0 + 56, y0 + 194), (x1 - 56, y0 + 194)], fill=(255, 246, 232, 52), width=2)
    # numbered list, two columns
    f_num = font("BarlowCondensed-Bold.ttf", 38)
    f_lab = font("Archivo-Medium.ttf", 27)
    col_x = [x0 + 46, x0 + 458]
    row_y = [y0 + 220, y0 + 276, y0 + 332, y0 + 388]
    for i, (_, num, _, short) in enumerate(SCENE_META):
        c = 0 if i < 4 else 1
        r = i if i < 4 else i - 4
        xx = col_x[c]; yy = row_y[r]
        d.text((xx, yy), num, font=f_num, fill=ACCENT)
        d.text((xx + 46, yy + 4), short, font=f_lab, fill=(252, 248, 240, 242))
    # divider 2
    d.line([(x0 + 56, y0 + 446), (x1 - 56, y0 + 446)], fill=(255, 246, 232, 44), width=2)
    # music credit
    f_c1 = font("Archivo-Medium.ttf", 26)
    c1 = 'Music  ·  "Let Go" by Ark Patrol feat. Veronika Redd'
    w1 = d.textlength(c1, font=f_c1)
    d.text((cx - w1 / 2.0, y0 + 470), c1, font=f_c1, fill=(252, 248, 240, 236))
    f_c2 = font("IBMPlexMono-Medium.ttf", 20)
    c2 = "slowed + reverb edit  ·  all rights remain with the artists and labels"
    w2 = d.textlength(c2, font=f_c2)
    d.text((cx - w2 / 2.0, y0 + 512), c2, font=f_c2, fill=(236, 228, 216, 178))
    return layer


def endcard_alpha(t):
    return smooth((t - END_START) / END_FADE)


def apply_endcard(img_rgb, t):
    a = endcard_alpha(t)
    if a <= 0.002:
        return img_rgb
    x0, y0, x1, y1 = PANEL
    pw, ph = x1 - x0, y1 - y0
    base = img_rgb.convert("RGBA")
    crop = img_rgb.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(24))
    arr = np.asarray(crop, dtype=np.float32) / 255.0
    arr = arr * 0.46 + np.array([0.012, 0.014, 0.020], dtype=np.float32)
    # soft vertical gradient: darker at the bottom for the credits
    grad = np.linspace(1.05, 0.92, ph, dtype=np.float32)[:, None, None]
    arr = np.clip(arr * grad, 0.0, 1.0)
    panel_rgb = Image.fromarray((arr * 255).astype(np.uint8), "RGB")
    # rounded panel with slight slide-up
    e = smooth((t - END_START) / END_FADE)
    dy = int(round((1.0 - e) * 26))
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=PANEL_R, fill=255)
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    panel.paste(panel_rgb, (x0, y0 + dy), mask)
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle([x0, y0 + dy, x1 - 1, y1 - 1 + dy], radius=PANEL_R, outline=(255, 244, 228, 62), width=2)
    panel = _alpha_scale(panel, a)
    base = Image.alpha_composite(base, panel)
    text = _endcard_text_layer()
    base = _composite_shift(base, text, 0, dy, a)
    return base.convert("RGB")


# --------------------------------------------------------------------------- grading
@functools.lru_cache(maxsize=1)
def _vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W / 2.0) / (W / 2.0)
    ny = (yy - H / 2.0) / (H / 2.0)
    r = np.sqrt((nx * 0.92) ** 2 + (ny * 0.82) ** 2)
    v = 1.0 - 0.24 * np.clip((r - 0.42) / 0.75, 0.0, 1.0) ** 1.4
    return v[..., None].astype(np.float32)


def grade_frame(img_rgb, t):
    """Subtle finishing pass: gentle bloom, warm highlights, cool shadows, soft vignette, fine grain."""
    arr = np.asarray(img_rgb.convert("RGB"), dtype=np.float32) / 255.0
    # highlight bloom computed at quarter resolution for speed
    small = img_rgb.resize((W // 4, H // 4), Image.BILINEAR)
    sa = np.asarray(small, dtype=np.float32) / 255.0
    lum_s = sa @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    hl = sa * (np.clip((lum_s - 0.68) / 0.32, 0.0, 1.0) ** 1.4)[..., None]
    hl_img = Image.fromarray(np.clip(hl * 255.0, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(9))
    bloom = np.asarray(hl_img.resize((W, H), Image.BICUBIC), dtype=np.float32) / 255.0
    arr = arr + 0.105 * bloom
    # gentle contrast curve
    arr = np.clip((arr - 0.5) * 1.055 + 0.5 + 0.004, 0.0, 1.0)
    # split tone
    lum = arr @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    arr[..., 0] += 0.020 * (lum ** 2.0) + 0.004
    arr[..., 2] += 0.022 * ((1.0 - lum) ** 2.0) - 0.002
    arr[..., 1] += 0.006 * (lum ** 1.5)
    # vignette
    arr = arr * _vignette()
    # fine animated grain (luma weighted)
    rng = np.random.default_rng(7000 + int(t))
    n = rng.normal(0.0, 0.0085, (H // 2, W // 2)).astype(np.float32)
    n = np.repeat(np.repeat(n, 2, axis=0), 2, axis=1)
    arr = arr + n[..., None] * (0.60 + 0.55 * (1.0 - lum[..., None]))
    arr = np.clip(arr, 0.0, 1.0)
    out = Image.fromarray((arr * 255.0 + 0.5).astype(np.uint8), "RGB")
    out = out.filter(ImageFilter.UnsharpMask(radius=2.0, percent=58, threshold=2))
    return out


def apply_overlays(img_rgb, t, scene_i=None, local=None, include_end=True):
    """Grade a raw timeline frame and draw title, scene label and end card."""
    frame = grade_frame(img_rgb, t)
    # title (persistent after the word-by-word reveal)
    frame = Image.alpha_composite(frame.convert("RGBA"), title_layer(t / FPS))
    if scene_i is not None and local is not None:
        lab = label_layer(scene_i, local, t)
        if lab is not None:
            layer, a = lab
            if scene_i == 6:
                a *= 1.0 - endcard_alpha(t)
            if a > 0.002:
                frame = _composite_shift(frame, layer, 0, 0, a)
    frame = frame.convert("RGB")
    if include_end:
        frame = apply_endcard(frame, t)
    # final fade to black
    k = 1.0 - smooth((t - BLACK_FADE_START) / 13.0)
    if k < 0.999:
        arr = np.asarray(frame, dtype=np.float32) * k
        frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    return frame
