#!/usr/bin/env python3
"""2D graphics toolkit for the Spirulina farm advert (PIL + numpy, 1080x1920)."""
from __future__ import annotations

import functools
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "fonts"
ASSETS = ROOT / "assets"
REAL = ROOT.parents[1] / "assets" / "real"
PLATES = Path(os.environ.get("SP_PLATES", ROOT / "shots" / "plates"))
UI = ROOT / "assets"

INK = (7, 14, 11)
INK2 = (3, 8, 6)
CREAM = (246, 249, 242)
GREEN = (62, 150, 86)
GREEN_DK = (16, 66, 42)
GREEN_BR = (110, 210, 130)
LIME = (154, 255, 96)
GOLD = (240, 190, 110)
TEAL = (42, 158, 150)
WHITE = (255, 255, 255)
SKY = (120, 180, 255)

FONT_FILES = {
    "anton": "Anton-Regular.ttf",
    "gsf": "Archivo-Bold.ttf",
    "gsf_sb": "Archivo-SemiBold.ttf",
    "gsf_md": "Archivo-Medium.ttf",
    "arch": "Archivo-Bold.ttf",
    "arch_sb": "Archivo-SemiBold.ttf",
    "arch_md": "Archivo-Medium.ttf",
    "arch_bl": "Archivo-Black.ttf",
    "soft": "Archivo-SemiBold.ttf",
    "soft_sb": "Archivo-Medium.ttf",
    "serif": "InstrumentSerif-Regular.ttf",
    "serif_i": "InstrumentSerif-Italic.ttf",
    "bar_b": "BarlowCondensed-Bold.ttf",
    "bar_k": "BarlowCondensed-Black.ttf",
    "bar_m": "BarlowCondensed-Medium.ttf",
    "mono": "IBMPlexMono-Medium.ttf",
}


# --------------------------------------------------------------------------- math
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def prog(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def eo3(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def eo5(x):
    x = clamp(x); return 1 - (1 - x) ** 5


def ei3(x):
    x = clamp(x); return x ** 3


def eio(x):
    x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def eback(x, s=1.70158):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def pop(t, t0, dur=0.34, s=1.9):
    """Overshoot pop progress 0..1 starting at t0."""
    return eback(prog(t, t0, t0 + dur), s)


def lerp(a, b, u):
    return a + (b - a) * u


def pulse(t, hz=1.0, phase=0.0):
    return 0.5 + 0.5 * math.sin(2 * math.pi * (hz * t + phase))


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


# --------------------------------------------------------------------------- fonts/text
@functools.lru_cache(maxsize=1024)
def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / FONT_FILES[name]), size)


@functools.lru_cache(maxsize=600)
def word_img(text: str, fname: str, size: int, fill: tuple, stroke: int = 0, stroke_fill: tuple = (0, 0, 0),
             tracking: int = 0, fill_a: int = 255) -> Image.Image:
    """Tight RGBA sprite of a word/line. fill / stroke_fill are RGB tuples."""
    f = font(fname, size)
    pad = stroke + 4
    if tracking == 0:
        l, tp, r, b = f.getbbox(text, stroke_width=stroke)
        w, h = r - l, b - tp
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if stroke:
            d.text((pad - l, pad - tp), text, font=f, fill=rgba(fill, fill_a), stroke_width=stroke, stroke_fill=rgba(stroke_fill))
        else:
            d.text((pad - l, pad - tp), text, font=f, fill=rgba(fill, fill_a))
        return im
    # tracking: draw char by char
    widths = [f.getlength(ch) for ch in text]
    asc, desc = f.getmetrics()
    total = int(sum(widths) + tracking * (len(text) - 1))
    w, h = total, asc + desc
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = float(pad)
    for ch, cw in zip(text, widths):
        if stroke:
            d.text((x, pad), ch, font=f, fill=rgba(fill, fill_a), stroke_width=stroke, stroke_fill=rgba(stroke_fill))
        else:
            d.text((x, pad), ch, font=f, fill=rgba(fill, fill_a))
        x += cw + tracking
    # tight crop vertically/horizontally
    bb = im.getbbox()
    return im.crop(bb) if bb else im


@functools.lru_cache(maxsize=800)
def word_shadow(alpha_sprite_key: tuple, blur: int = 14, off: tuple = (0, 8), opacity: float = 0.65, color: tuple = (0, 0, 0)) -> Image.Image:
    sp = word_img(*alpha_sprite_key)
    a = sp.getchannel("A")
    pad = blur * 2
    big = Image.new("L", (sp.width + 2 * pad, sp.height + 2 * pad), 0)
    big.paste(a, (pad + off[0], pad + off[1]))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    big = big.point(lambda v: int(min(255, v * opacity * 1.6)))
    out = Image.new("RGBA", big.size, rgba(color, 0))
    out.putalpha(big)
    return out


def put(base: Image.Image, sprite: Image.Image, x: float, y: float, anchor: str = "mm", alpha: float = 1.0,
        scale: float = 1.0, angle: float = 0.0) -> tuple[int, int, int, int]:
    """Alpha-composite sprite on RGBA base. anchor: lt/mt/rt/lm/mm/rm/lb/mb/rb. Returns bbox."""
    if scale != 1.0:
        nw, nh = max(1, int(round(sprite.width * scale))), max(1, int(round(sprite.height * scale)))
        sprite = sprite.resize((nw, nh), Image.Resampling.BILINEAR)
    if angle:
        sprite = sprite.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    if alpha < 0.999:
        a = np.asarray(sprite).copy()
        a[..., 3] = (a[..., 3].astype(np.float32) * alpha).astype(np.uint8)
        sprite = Image.fromarray(a)
    ax = {"l": 0.0, "m": 0.5, "r": 1.0}[anchor[0]]
    ay = {"t": 0.0, "m": 0.5, "b": 1.0}[anchor[1]]
    px = int(round(x - sprite.width * ax))
    py = int(round(y - sprite.height * ay))
    base.alpha_composite(sprite, (px, py))
    return (px, py, px + sprite.width, py + sprite.height)


@functools.lru_cache(maxsize=500)
def _shadow_for(key, blur, off, opacity, color):
    sp = word_img(*key)
    return word_shadow(key, blur, off, opacity, color)


def text_with_shadow(base, text, fname, size, fill, x, y, anchor="mm", alpha=1.0, scale=1.0, angle=0.0,
                     blur=12, off=(0, 6), opacity=0.7, color=(0, 0, 0), stroke=0, stroke_fill=(0, 0, 0), tracking=0, fill_a=255):
    key = (text, fname, size, tuple(fill), stroke, tuple(stroke_fill), tracking, fill_a)
    sp = word_img(*key)
    sh = _shadow_for(key, blur, tuple(off), opacity, tuple(color))
    # shadow sprite is same dimensions as sprite; composite both around the same anchor with offset
    if scale != 1.0:
        sh = sh.resize((max(1, int(sh.width * scale)), max(1, int(sh.height * scale))), Image.Resampling.BILINEAR)
    if angle:
        sh = sh.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        sp = sp.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    if alpha < 0.999:
        a = np.asarray(sh).copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); sh = Image.fromarray(a)
    ax = {"l": 0.0, "m": 0.5, "r": 1.0}[anchor[0]]
    ay = {"t": 0.0, "m": 0.5, "b": 1.0}[anchor[1]]
    px = int(round(x - sp.width * ax)); py = int(round(y - sp.height * ay))
    base.alpha_composite(sh, (px, py))
    put(base, sp, x, y, anchor, alpha, scale, angle)


def text_w(text, fname, size, tracking=0):
    f = font(fname, size)
    if tracking == 0:
        return f.getlength(text)
    return sum(f.getlength(c) for c in text) + tracking * (len(text) - 1)


def fit_size(text, fname, max_w, start, minimum=20, tracking=0):
    s = start
    while s > minimum and text_w(text, fname, s, tracking) > max_w:
        s -= 2
    return s


# --------------------------------------------------------------------------- shapes / backgrounds
@functools.lru_cache(maxsize=64)
def glow_sprite(radius: int, color: tuple, power: float = 2.0) -> Image.Image:
    r = radius
    y, x = np.mgrid[-r:r, -r:r].astype(np.float32) / r
    d = np.sqrt(x * x + y * y)
    a = np.clip(1 - d, 0, 1) ** power
    arr = np.zeros((2 * r, 2 * r, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = color
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr)


def add_glow(base: Image.Image, x: float, y: float, radius: float, color: tuple, alpha: float = 0.6, power: float = 2.0):
    key_r = max(8, int(round(radius / 4) * 4))
    sp = glow_sprite(key_r, tuple(color), power)
    if radius != key_r:
        sc = radius / key_r
        sp = sp.resize((max(2, int(sp.width * sc)), max(2, int(sp.height * sc))), Image.Resampling.BILINEAR)
    if alpha < 0.999:
        a = np.asarray(sp).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * clamp(alpha)).astype(np.uint8); sp = Image.fromarray(a)
    px, py = int(x - sp.width / 2), int(y - sp.height / 2)
    # clip to base
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(base.width, px + sp.width), min(base.height, py + sp.height)
    if x1 > x0 and y1 > y0:
        base.alpha_composite(sp, (x0, y0), (x0 - px, y0 - py, x1 - px, y1 - py))


@functools.lru_cache(maxsize=32)
def radial_bg(size: tuple, c_center: tuple, c_edge: tuple, cx: float = 0.5, cy: float = 0.4, power: float = 1.2) -> Image.Image:
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x / w - cx) * 1.0) ** 2 + ((y / h - cy) * (h / w)) ** 2)
    d = np.clip(d / d.max(), 0, 1) ** power
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for i in range(3):
        arr[..., i] = c_center[i] * (1 - d) + c_edge[i] * d
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


@functools.lru_cache(maxsize=48)
def vgrad_rgba(size: tuple, c_top: tuple, a_top: int, c_bot: tuple, a_bot: int, gamma: float = 1.0) -> Image.Image:
    w, h = size
    u = (np.linspace(0, 1, h, dtype=np.float32) ** gamma)[:, None, None]
    t = np.array([c_top[0], c_top[1], c_top[2], a_top], dtype=np.float32)
    b = np.array([c_bot[0], c_bot[1], c_bot[2], a_bot], dtype=np.float32)
    arr = np.broadcast_to(t * (1 - u) + b * u, (h, w, 4)).astype(np.uint8).copy()
    return Image.fromarray(arr, "RGBA")


def veil(base: Image.Image, top=(0, 0, 0, 0), bottom=(0, 0, 0, 0), y0=0, y1=H, gamma=1.0):
    """Vertical alpha gradient overlay between y0..y1."""
    h = int(y1 - y0)
    g = _vgrad2(base.width, h, tuple(top), tuple(bottom), gamma)
    base.alpha_composite(g, (0, int(y0)))


@functools.lru_cache(maxsize=96)
def _vgrad2(w: int, h: int, top: tuple, bot: tuple, gamma: float) -> Image.Image:
    u = (np.linspace(0, 1, h, dtype=np.float32) ** gamma)[:, None, None]
    t = np.array(top, dtype=np.float32); b = np.array(bot, dtype=np.float32)
    arr = (t * (1 - u) + b * u)
    arr = np.broadcast_to(arr, (h, w, 4)).astype(np.uint8).copy()
    return Image.fromarray(arr, "RGBA")


@functools.lru_cache(maxsize=256)
def pill_sprite(w: int, h: int, color: tuple, alpha: int = 255, outline: int = 0, outline_color: tuple = (0, 0, 0), radius: int | None = None) -> Image.Image:
    r = h // 2 if radius is None else radius
    ss = 3
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=r * ss, fill=rgba(color, alpha),
                        outline=rgba(outline_color, 255) if outline else None, width=outline * ss)
    return im.resize((w, h), Image.Resampling.LANCZOS)


def put_pill(base, cx, cy, w, h, color, alpha=1.0, outline=0, outline_color=(0, 0, 0), radius=None, scale=1.0, angle=0.0):
    sp = pill_sprite(int(w), int(h), tuple(color), 255, outline, tuple(outline_color), radius)
    put(base, sp, cx, cy, "mm", alpha, scale, angle)


@functools.lru_cache(maxsize=64)
def ring_sprite(d: int, width: int, color: tuple) -> Image.Image:
    ss = 2
    im = Image.new("RGBA", (d * ss, d * ss), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse((0, 0, d * ss - 1, d * ss - 1), outline=rgba(color, 255), width=width * ss)
    return im.resize((d, d), Image.Resampling.LANCZOS)


def put_ring(base, cx, cy, d, width, color, alpha=1.0, scale=1.0, progress=None):
    sp = ring_sprite(int(d), int(width), tuple(color))
    if progress is not None:
        # arc: draw partial ring
        w, h = sp.size
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).pieslice((-10, -10, w + 10, h + 10), -90, -90 + 360 * clamp(progress), fill=255)
        a = np.asarray(sp).copy()
        a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(mask).astype(np.float32) / 255.0).astype(np.uint8)
        sp = Image.fromarray(a)
    put(base, sp, cx, cy, "mm", alpha, scale)


# --------------------------------------------------------------------------- icons (vector, drawn at 4x)
@functools.lru_cache(maxsize=128)
def icon_sprite(name: str, size: int, color: tuple) -> Image.Image:
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = rgba(color)
    lw = max(2, s // 11)
    m = s * 0.14
    cx = cy = s / 2
    if name == "check":
        pts = [(s * 0.22, s * 0.52), (s * 0.43, s * 0.72), (s * 0.80, s * 0.30)]
        d.line(pts, fill=c, width=int(lw * 1.25), joint="curve")
        for p in pts:
            d.ellipse((p[0] - lw * 0.62, p[1] - lw * 0.62, p[0] + lw * 0.62, p[1] + lw * 0.62), fill=c)
    elif name == "bell":
        d.arc((s * 0.26, s * 0.20, s * 0.74, s * 0.68), 180, 360, fill=c, width=lw)
        d.line((s * 0.26, s * 0.44, s * 0.22, s * 0.68, s * 0.78, s * 0.68, s * 0.74, s * 0.44), fill=c, width=lw, joint="curve")
        d.ellipse((s * 0.42, s * 0.74, s * 0.58, s * 0.88), fill=c)
        d.line((s * 0.5, s * 0.12, s * 0.5, s * 0.22), fill=c, width=lw)
    elif name == "clock":
        d.ellipse((m, m, s - m, s - m), outline=c, width=lw)
        d.line((cx, cy, cx, s * 0.30), fill=c, width=lw)
        d.line((cx, cy, s * 0.68, s * 0.58), fill=c, width=lw)
    elif name == "bag":
        d.rounded_rectangle((s * 0.22, s * 0.36, s * 0.78, s * 0.84), radius=s * 0.06, outline=c, width=lw)
        d.arc((s * 0.36, s * 0.16, s * 0.64, s * 0.52), 180, 360, fill=c, width=lw)
    elif name == "calendar":
        d.rounded_rectangle((s * 0.18, s * 0.26, s * 0.82, s * 0.84), radius=s * 0.07, outline=c, width=lw)
        d.line((s * 0.18, s * 0.42, s * 0.82, s * 0.42), fill=c, width=lw)
        d.line((s * 0.34, s * 0.16, s * 0.34, s * 0.32), fill=c, width=lw)
        d.line((s * 0.66, s * 0.16, s * 0.66, s * 0.32), fill=c, width=lw)
        d.line([(s * 0.36, s * 0.64), (s * 0.47, s * 0.74), (s * 0.66, s * 0.54)], fill=c, width=lw, joint="curve")
    elif name == "cloud":
        d.ellipse((s * 0.16, s * 0.44, s * 0.50, s * 0.76), fill=c)
        d.ellipse((s * 0.34, s * 0.26, s * 0.74, s * 0.68), fill=c)
        d.ellipse((s * 0.56, s * 0.42, s * 0.86, s * 0.76), fill=c)
        d.rounded_rectangle((s * 0.24, s * 0.56, s * 0.78, s * 0.78), radius=s * 0.1, fill=c)
    elif name == "sparkle":
        pts = [(s * 0.5, s * 0.08), (s * 0.60, s * 0.40), (s * 0.92, s * 0.5), (s * 0.60, s * 0.60), (s * 0.5, s * 0.92),
               (s * 0.40, s * 0.60), (s * 0.08, s * 0.5), (s * 0.40, s * 0.40)]
        d.polygon(pts, fill=c)
    elif name == "bolt":
        d.polygon([(s * 0.56, s * 0.08), (s * 0.22, s * 0.56), (s * 0.46, s * 0.56), (s * 0.40, s * 0.92), (s * 0.78, s * 0.42), (s * 0.54, s * 0.42)], fill=c)
    elif name == "arrow":
        d.line((s * 0.18, s * 0.5, s * 0.80, s * 0.5), fill=c, width=lw)
        d.line([(s * 0.58, s * 0.28), (s * 0.82, s * 0.5), (s * 0.58, s * 0.72)], fill=c, width=lw, joint="curve")
    elif name == "play":
        d.polygon([(s * 0.32, s * 0.2), (s * 0.32, s * 0.8), (s * 0.82, s * 0.5)], fill=c)
    elif name == "code":
        d.line([(s * 0.36, s * 0.28), (s * 0.14, s * 0.5), (s * 0.36, s * 0.72)], fill=c, width=lw, joint="curve")
        d.line([(s * 0.64, s * 0.28), (s * 0.86, s * 0.5), (s * 0.64, s * 0.72)], fill=c, width=lw, joint="curve")
        d.line((s * 0.56, s * 0.2, s * 0.44, s * 0.8), fill=c, width=lw)
    elif name == "chat":
        d.rounded_rectangle((s * 0.14, s * 0.2, s * 0.86, s * 0.68), radius=s * 0.12, outline=c, width=lw)
        d.polygon([(s * 0.30, s * 0.66), (s * 0.30, s * 0.86), (s * 0.48, s * 0.66)], fill=c)
    elif name == "buffy":
        # rounded friendly blob face
        d.ellipse((s * 0.12, s * 0.12, s * 0.88, s * 0.88), fill=c)
        e = rgba((11, 16, 13))
        d.ellipse((s * 0.34, s * 0.40, s * 0.42, s * 0.54), fill=e)
        d.ellipse((s * 0.58, s * 0.40, s * 0.66, s * 0.54), fill=e)
        d.arc((s * 0.38, s * 0.46, s * 0.62, s * 0.70), 20, 160, fill=e, width=int(lw * 0.8))
    elif name == "question":
        f = font("anton", int(s * 0.95))
        d.text((s * 0.5, s * 0.46), "?", font=f, fill=c, anchor="mm")
    elif name == "doc":
        d.rounded_rectangle((s * 0.24, s * 0.12, s * 0.76, s * 0.88), radius=s * 0.06, outline=c, width=lw)
        for yy in (0.36, 0.5, 0.64):
            d.line((s * 0.36, s * yy, s * 0.64, s * yy), fill=c, width=lw)
    elif name == "sun":
        d.ellipse((s * 0.30, s * 0.30, s * 0.70, s * 0.70), fill=c)
        for k in range(8):
            a = k * math.pi / 4
            r0, r1 = s * 0.39, s * 0.47
            d.line((cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1), fill=c, width=lw)
    elif name == "drop":
        d.polygon([(s * 0.5, s * 0.10), (s * 0.24, s * 0.54), (s * 0.5, s * 0.86), (s * 0.76, s * 0.54)], fill=c)
        d.ellipse((s * 0.26, s * 0.42, s * 0.74, s * 0.88), fill=c)
        d.ellipse((s * 0.40, s * 0.58, s * 0.50, s * 0.72), fill=(255, 255, 255, 150))
    elif name == "bubbles":
        for (bx, by, br) in ((0.36, 0.62, 0.17), (0.64, 0.38, 0.12), (0.68, 0.72, 0.08), (0.30, 0.32, 0.07)):
            d.ellipse((s * (bx - br), s * (by - br), s * (bx + br), s * (by + br)), outline=c, width=lw)
    elif name == "helix":
        pts = []
        for i in range(60):
            u = i / 59
            pts.append((s * (0.5 + 0.20 * math.sin(u * math.pi * 6)), s * (0.12 + 0.76 * u)))
        d.line(pts, fill=c, width=int(lw * 1.1), joint="curve")
    elif name == "mesh":
        for off in (0.28, 0.44, 0.60, 0.76):
            d.line((s * off, s * 0.16, s * off, s * 0.84), fill=c, width=max(2, lw // 2))
            d.line((s * 0.16, s * off, s * 0.84, s * off), fill=c, width=max(2, lw // 2))
        d.rectangle((s * 0.16, s * 0.16, s * 0.84, s * 0.84), outline=c, width=lw)
    elif name == "flask":
        d.line((s * 0.40, s * 0.12, s * 0.40, s * 0.40), fill=c, width=lw)
        d.line((s * 0.60, s * 0.12, s * 0.60, s * 0.40), fill=c, width=lw)
        d.line((s * 0.34, s * 0.12, s * 0.66, s * 0.12), fill=c, width=lw)
        d.polygon([(s * 0.40, s * 0.40), (s * 0.60, s * 0.40), (s * 0.82, s * 0.84), (s * 0.18, s * 0.84)], outline=c, width=lw)
        d.polygon([(s * 0.28, s * 0.68), (s * 0.72, s * 0.68), (s * 0.82, s * 0.84), (s * 0.18, s * 0.84)], fill=c)
    elif name == "warm":
        d.rounded_rectangle((s * 0.42, s * 0.10, s * 0.58, s * 0.64), radius=s * 0.08, outline=c, width=lw)
        d.ellipse((s * 0.32, s * 0.52, s * 0.68, s * 0.88), fill=c)
        d.line((s * 0.5, s * 0.30, s * 0.5, s * 0.66), fill=c, width=lw)
    elif name == "leaf":
        d.pieslice((s * 0.12, s * 0.12, s * 0.88, s * 0.88), 180, 270, fill=c)
        d.line((s * 0.20, s * 0.22, s * 0.80, s * 0.82), fill=c, width=lw)
    elif name == "spoon":
        d.line((s * 0.28, s * 0.72, s * 0.68, s * 0.32), fill=c, width=int(lw * 1.2))
        d.ellipse((s * 0.56, s * 0.10, s * 0.88, s * 0.42), fill=c)
        d.ellipse((s * 0.12, s * 0.56, s * 0.44, s * 0.88), fill=c)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def icon(base, name, cx, cy, size, color, alpha=1.0, scale=1.0, angle=0.0):
    put(base, icon_sprite(name, int(size), tuple(color)), cx, cy, "mm", alpha, scale, angle)


# --------------------------------------------------------------------------- UI cards
@functools.lru_cache(maxsize=96)
def ui_card(name: str, width: int, radius: int = 44, shadow: int = 110, shadow_blur: int = 46, shadow_dy: int = 30,
            border: int = 0, border_color: tuple = (255, 255, 255), crop: tuple | None = None) -> Image.Image:
    """Real UI screenshot as a rounded card sprite with a soft drop shadow, RGBA."""
    im = Image.open(UI / name).convert("RGB")
    if crop:
        im = im.crop(crop)
    h = int(round(im.height * width / im.width))
    im = im.resize((width, h), Image.Resampling.LANCZOS)
    pad = shadow_blur * 2 + 8 if shadow else (8 + border)
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad + shadow_dy), (0, 0, 0, 0))
    # rounded mask (supersampled)
    ss = 2
    mask = Image.new("L", (im.width * ss, im.height * ss), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width * ss - 1, im.height * ss - 1), radius=radius * ss, fill=255)
    mask = mask.resize(im.size, Image.Resampling.LANCZOS)
    card = im.convert("RGBA")
    card.putalpha(mask)
    if shadow:
        sh = Image.new("L", out.size, 0)
        sh.paste(mask, (pad, pad + shadow_dy))
        sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
        sh = sh.point(lambda v: int(min(255, v * shadow / 255 * 1.5)))
        sh_rgba = Image.new("RGBA", out.size, (0, 0, 0, 0))
        sh_rgba.putalpha(sh)
        out.alpha_composite(sh_rgba)
    out.alpha_composite(card, (pad, pad))
    if border:
        d = ImageDraw.Draw(out)
        d.rounded_rectangle((pad, pad, pad + im.width - 1, pad + im.height - 1), radius=radius, outline=rgba(border_color), width=border)
    return out


@functools.lru_cache(maxsize=32)
def logo_sprite(color: str, width: int) -> Image.Image:
    im = Image.open(ASSETS / f"wordmark_{color}.png").convert("RGBA")
    bb = im.getbbox()
    im = im.crop(bb)
    h = int(round(im.height * width / im.width))
    return im.resize((width, h), Image.Resampling.LANCZOS)


def put_logo(base, color, width, x, y, anchor="mm", alpha=1.0, scale=1.0, angle=0.0):
    put(base, logo_sprite(color, int(width)), x, y, anchor, alpha, scale, angle)


# --------------------------------------------------------------------------- flares / speed lines / grain
@functools.lru_cache(maxsize=32)
def flare_sprite(size: int, color: tuple) -> Image.Image:
    r = size
    y, x = np.mgrid[-r:r, -r:r].astype(np.float32) / r
    d = np.sqrt(x * x + y * y)
    core = np.clip(1 - d, 0, 1) ** 4
    streak_h = np.clip(1 - np.abs(y) * 28, 0, 1) * np.clip(1 - np.abs(x), 0, 1) ** 1.5
    streak_v = np.clip(1 - np.abs(x) * 28, 0, 1) * np.clip(1 - np.abs(y), 0, 1) ** 1.5
    a = np.clip(core * 1.2 + streak_h * 0.8 + streak_v * 0.6, 0, 1)
    arr = np.zeros((2 * r, 2 * r, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = color
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr)


def add_flare(base, x, y, size, color=(255, 255, 255), alpha=0.9, angle=0.0):
    sp = flare_sprite(int(size), tuple(color))
    put(base, sp, x, y, "mm", alpha, 1.0, angle)


_GRAIN = None
_VIG = None


def _grain_tiles():
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(7)
        _GRAIN = [rng.normal(0, 1, (H // 2 + 2, W // 2 + 2)).astype(np.float32) for _ in range(6)]
    return _GRAIN


@functools.lru_cache(maxsize=1)
def vignette_map() -> np.ndarray:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (x / W - 0.5) * 2
    dy = (y / H - 0.5) * 2
    d = np.sqrt(dx * dx + dy * dy * 0.85)
    v = 1 - 0.34 * np.clip((d - 0.55) / 0.85, 0, 1) ** 1.6
    return v[..., None].astype(np.float32)


def finish_frame(img: Image.Image, frame_idx: int, grain: float = 5.5, vig: float = 0.55, fade: float = 1.0) -> Image.Image:
    """Apply vignette, film grain and optional global fade to an RGB frame. Returns RGB."""
    if img.mode != "RGB":
        img = img.convert("RGB")
    arr = np.asarray(img).astype(np.float32)
    if vig > 0:
        arr *= (1 - vig + vig * vignette_map())
    if grain > 0:
        g = _grain_tiles()[frame_idx % 6]
        oy, ox = (frame_idx * 37) % 2, (frame_idx * 53) % 2
        n = g[oy:oy + H // 2, ox:ox + W // 2]
        n = np.repeat(np.repeat(n, 2, axis=0), 2, axis=1)
        arr += (n * grain)[..., None]
    if fade < 0.999:
        arr *= fade
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def grade(img: Image.Image, brightness: float = 1.0, contrast: float = 1.0, saturation: float = 1.0, tint: tuple | None = None,
          tint_amt: float = 0.0, lift: float = 0.0) -> Image.Image:
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    if saturation != 1.0:
        lum = arr @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        arr = lum[..., None] + (arr - lum[..., None]) * saturation
    if contrast != 1.0:
        arr = (arr - 128) * contrast + 128
    if tint is not None and tint_amt:
        arr = arr * (1 - tint_amt) + (np.array(tint, dtype=np.float32) * (arr.mean(axis=2, keepdims=True) / 128.0)) * tint_amt
    if lift:
        arr = arr + lift
    if brightness != 1.0:
        arr *= brightness
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def speed_lines(base: Image.Image, cx: float, cy: float, t: float, color=(255, 255, 255), n: int = 46, alpha: float = 0.5,
                inner: float = 380.0, seed: int = 3, width: int = 5):
    """Radial anime-style speed lines converging toward (cx, cy)."""
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    R = 2400
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        wdt = rng.uniform(0.004, 0.018) * (1 + 0.5 * rng.random())
        r0 = inner * rng.uniform(0.55, 1.25) + 110 * math.sin(t * 9 + i)
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * R, cy + math.sin(ang) * R
        for off in (-wdt / 2, wdt / 2):
            a2 = ang + off
            d.line((x0, y0, cx + math.cos(a2) * R, cy + math.sin(a2) * R), fill=rgba(color, int(255 * alpha * rng.uniform(0.45, 1.0))), width=width + int(rng.integers(0, 5)))
    base.alpha_composite(ov)


def light_streak(base: Image.Image, x: float, y: float, w: float, h: float, color=(255, 255, 255), alpha=0.8, angle: float = 0.0):
    sp = glow_sprite(64, tuple(color), 1.2)
    sp = sp.resize((max(2, int(w)), max(2, int(h))), Image.Resampling.BILINEAR)
    put(base, sp, x, y, "mm", alpha, 1.0, angle)


# --------------------------------------------------------------------------- photographic / rendered cards
@functools.lru_cache(maxsize=64)
def _card(name: str, width: int, radius: int, shadow: int, shadow_blur: int, shadow_dy: int, border: int, border_color: tuple,
          crop: tuple | None, src: str) -> Image.Image:
    if src == "real":
        im = Image.open(REAL / name).convert("RGB")
    elif src == "plate":
        import os as _os
        cand = [Path(_os.environ.get("SP_PLATES", "/tmp/spirulina/out/frames")) / name, Path(PLATES) / name]
        fp = None
        for d in cand:
            if d.exists():
                fs = sorted(p for p in d.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
                if fs:
                    fp = fs[0]; break
        if fp is None:
            fp = Path(PLATES) / name / "0001.jpg"
        im = Image.open(fp).convert("RGB")
    else:
        im = Image.open(ASSETS / name).convert("RGB")
    if crop:
        im = im.crop(crop)
    h = int(round(im.height * width / im.width))
    im = im.resize((width, h), Image.Resampling.LANCZOS)
    pad = shadow_blur * 2 + 8 if shadow else (8 + border)
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad + shadow_dy), (0, 0, 0, 0))
    ss = 2
    mask = Image.new("L", (im.width * ss, im.height * ss), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width * ss - 1, im.height * ss - 1), radius=radius * ss, fill=255)
    mask = mask.resize(im.size, Image.Resampling.LANCZOS)
    card = im.convert("RGBA")
    card.putalpha(mask)
    if shadow:
        sh = Image.new("L", out.size, 0)
        sh.paste(mask, (pad, pad + shadow_dy))
        sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
        sh = sh.point(lambda v: int(min(255, v * shadow / 255 * 1.5)))
        sh_rgba = Image.new("RGBA", out.size, (0, 0, 0, 0))
        sh_rgba.putalpha(sh)
        out.alpha_composite(sh_rgba)
    out.alpha_composite(card, (pad, pad))
    if border:
        d = ImageDraw.Draw(out)
        d.rounded_rectangle((pad, pad, pad + im.width - 1, pad + im.height - 1), radius=radius, outline=rgba(border_color), width=border)
    return out


def photo_card(name: str, width: int, radius: int = 44, shadow: int = 110, shadow_blur: int = 46, shadow_dy: int = 30,
               border: int = 0, border_color: tuple = (255, 255, 255), crop: tuple | None = None) -> Image.Image:
    """Real photograph from assets/real/ as a rounded card sprite with soft shadow."""
    return _card(name, width, radius, shadow, shadow_blur, shadow_dy, border, border_color, crop, "real")


def plate_card(shot: str, width: int, radius: int = 44, shadow: int = 110, shadow_blur: int = 46, shadow_dy: int = 30,
               border: int = 0, border_color: tuple = (255, 255, 255), crop: tuple | None = None) -> Image.Image:
    """A rendered 3D plate (shots/plates/<shot>/0001.jpg) as a rounded card sprite."""
    return _card(shot, width, radius, shadow, shadow_blur, shadow_dy, border, border_color, crop, "plate")
