#!/usr/bin/env python3
"""Shared film pieces: 3D plates, screen tracking, captions, backgrounds, kinetic text."""
from __future__ import annotations

import functools
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from gfx import *
from timeline import *

PLATE_DIR = Path(os.environ.get("FB_PLATES", "/tmp/fbfilm/out/frames"))
DEV_DIR = ROOT / "shots" / "plates_dev"
PROBE_DIR = ROOT / "shots" / "probe"
TRACK_DIRS = [ROOT / "shots" / "track", Path("/tmp/fbfilm/track")]


# --------------------------------------------------------------------------- plates
@functools.lru_cache(maxsize=8)
def plate_list(shot: str):
    d = PLATE_DIR / shot
    if d.exists():
        fs = sorted(p for p in d.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
        if fs:
            return (tuple(str(p) for p in fs), "frames")
    d = DEV_DIR / shot
    if d.exists():
        fs = sorted(p for p in d.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
        if fs:
            return (tuple(str(p) for p in fs), "dev")
    fs = sorted(str(p) for p in PROBE_DIR.glob(f"probe_{shot}_*.jpg"))
    if fs:
        return (tuple(fs), "probe")
    return ((), "none")


def plate_source(shot: str) -> str:
    return plate_list(shot)[1]


@functools.lru_cache(maxsize=160)
def _load_plate(path: str) -> Image.Image:
    return Image.open(path).convert("RGB")


def _crop_window(shot: str, t: float, zoom: float, cx: float, cy: float, dx: float, dy: float, size):
    """Single source of truth for which plate frame is used and which crop window it gets.

    Returns (idx, x0, y0, cw, ch) in raw plate pixels. plate() crops with it; plate_xf() moves track quads
    with it, so UI overlays can never drift from the device screens on the rendered plate.
    """
    files, _ = plate_list(shot)
    a, b = PLATES[shot]
    n = len(files)
    idx = 0 if n <= 1 else int(round(clamp((t - a) / (b - a)) * (n - 1)))
    w, h = size
    cw, ch = w / zoom, h / zoom
    x0 = clamp(cx * w - cw / 2 - dx / zoom, 0, w - cw)
    y0 = clamp(cy * h - ch / 2 - dy / zoom, 0, h - ch)
    return idx, x0, y0, cw, ch


def plate(shot: str, t: float, zoom: float = 1.0, cx: float = 0.5, cy: float = 0.5, dx: float = 0.0, dy: float = 0.0,
          rot: float = 0.0, size=(W, H)) -> Image.Image:
    """3D plate for timeline time t, with zoom/pan. Returns RGBA WxH."""
    files, _ = plate_list(shot)
    n = len(files)
    if n == 0:
        out = radial_bg(size, (26, 34, 44), (6, 9, 14), 0.5, 0.5).convert("RGBA")
        if shot == "buffy":
            add_glow(out, 380, 980, 520, GOLD, 0.5, 2.2); add_glow(out, 960, 1100, 300, GREEN_BR, 0.5, 2.2)
        if shot == "logo":
            add_glow(out, 540, 1150, 520, GREEN, 0.6, 2.2)
        return out
    idx, x0, y0, cw, ch = _crop_window(shot, t, zoom, cx, cy, dx, dy, size)
    src = _load_plate(files[idx])
    # normalise to 1080x1920
    if src.size != (W, H):
        sw, sh = src.size
        sc = max(W / sw, H / sh)
        nw, nh = int(math.ceil(sw * sc)), int(math.ceil(sh * sc))
        src = src.resize((nw, nh), Image.Resampling.LANCZOS)
        l, t0 = (nw - W) // 2, (nh - H) // 2
        if size != (W, H):
            src = src.resize((int(nw * size[0] / W), int(nh * size[1] / H)), Image.Resampling.BILINEAR)
            l, t0 = int(l * size[0] / W), int(t0 * size[1] / H)
        src = src.crop((l, t0, l + size[0], t0 + size[1]))
    if zoom != 1.0 or dx or dy or cx != 0.5 or cy != 0.5:
        src = src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize(size, Image.Resampling.BILINEAR)
    out = src.convert("RGBA")
    if rot:
        out = out.rotate(rot, resample=Image.Resampling.BILINEAR)
    return out


def plate_xf(shot: str, t: float, zoom: float = 1.0, cx: float = 0.5, cy: float = 0.5, dx: float = 0.0, dy: float = 0.0,
             size=(W, H)):
    """Crop window and scale that plate() applies for the same arguments, plus the plate frame index.

    Returns (x0, y0, sx, sy, idx). Pass the result to xf_quad() so tracked screen quads stay locked to the
    device screens when the plate is zoomed, panned or shaken.
    """
    idx, x0, y0, cw, ch = _crop_window(shot, t, zoom, cx, cy, dx, dy, size)
    w, h = size
    ix0, iy0 = int(x0), int(y0)
    ix1, iy1 = int(x0 + cw), int(y0 + ch)
    sx = w / max(1, ix1 - ix0)
    sy = h / max(1, iy1 - iy0)
    return ix0, iy0, sx, sy, idx


def xf_quad(quad, xf):
    """Move a track quad from raw plate pixels into the cropped/scaled plate frame (see plate_xf)."""
    x0, y0, sx, sy = xf[0], xf[1], xf[2], xf[3]
    return [[(p[0] - x0) * sx, (p[1] - y0) * sy] + list(p[2:]) for p in quad]


# --------------------------------------------------------------------------- tracks
@functools.lru_cache(maxsize=8)
def _track(shot: str):
    for d in TRACK_DIRS:
        p = d / f"{shot}_track.json"
        if p.exists():
            return json.loads(p.read_text())["frames"]
    return None


def track(shot: str, idx: int):
    fr = _track(shot)
    if fr is None:
        return None
    if isinstance(fr, dict):
        keys = sorted(fr.keys(), key=lambda k: int(k))
        return fr[keys[int(clamp(idx, 0, len(keys) - 1))]]
    return fr[int(clamp(idx, 0, len(fr) - 1))]


def find_coeffs(pa, pb):
    m = []
    for p1, p2 in zip(pa, pb):
        m.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        m.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    return np.linalg.solve(np.array(m, dtype=np.float64), np.array(pb, dtype=np.float64).reshape(8)).tolist()


def paste_quad(base: Image.Image, src: Image.Image, quad, opacity: float = 1.0):
    """Perspective-map RGBA src onto quad [TL,TR,BR,BL] of RGBA base."""
    if opacity <= 0.004:
        return
    xs = [p[0] for p in quad]; ys = [p[1] for p in quad]
    x0, y0 = int(min(xs)) - 3, int(min(ys)) - 3
    x1, y1 = int(max(xs)) + 4, int(max(ys)) + 4
    x0c, y0c = max(0, x0), max(0, y0)
    x1c, y1c = min(base.width, x1), min(base.height, y1)
    if x1c - x0c < 3 or y1c - y0c < 3:
        return
    w, h = x1c - x0c, y1c - y0c
    local = [(p[0] - x0c, p[1] - y0c) for p in quad]
    coeffs = find_coeffs(local, [(0, 0), (src.width, 0), (src.width, src.height), (0, src.height)])
    # supersample the destination: output pixel X maps to local X/ss, so divide the linear terms by ss
    ss = 3
    a, b, c, d, e, f, g, hh = coeffs
    layer = src.transform((w * ss, h * ss), Image.Transform.PERSPECTIVE, [a / ss, b / ss, c, d / ss, e / ss, f, g / ss, hh / ss],
                          Image.Resampling.BICUBIC)
    layer = layer.resize((w, h), Image.Resampling.LANCZOS)
    if opacity < 0.996:
        a = np.asarray(layer).copy()
        a[..., 3] = (a[..., 3].astype(np.float32) * opacity).astype(np.uint8)
        layer = Image.fromarray(a)
    base.alpha_composite(layer, (x0c, y0c))


def quad_center(quad):
    return (sum(p[0] for p in quad) / 4.0, sum(p[1] for p in quad) / 4.0, max(p[0] for p in quad) - min(p[0] for p in quad),
            max(p[1] for p in quad) - min(p[1] for p in quad))


# --------------------------------------------------------------------------- tiny screen mocks for 3D devices
@functools.lru_cache(maxsize=32)
def screen_mock(kind: str, bright: float = 1.0, state: int = 0) -> Image.Image:
    """Simple, legible UI content for tiny tracked device screens (drawn at 2x)."""
    w, h = 480, 900
    bgc = (14, 20, 17) if kind == "code_dark" else (250, 251, 249)
    im = Image.new("RGBA", (w, h), rgba(bgc, 255))
    d = ImageDraw.Draw(im)
    if kind in ("night_code", "code_dark"):
        dark = kind == "code_dark"
        # window chrome
        d.rectangle((0, 0, w, 46), fill=(30, 38, 33, 255) if dark else (232, 237, 231, 255))
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse((18 + i * 26, 16, 34 + i * 26, 32), fill=rgba(c))
        d.rounded_rectangle((120, 10, 330, 36), radius=8, fill=(48, 58, 52, 255) if dark else (250, 252, 249, 255))
        # sidebar
        d.rectangle((0, 46, 96, h), fill=(22, 29, 25, 255) if dark else (240, 244, 238, 255))
        for i in range(6):
            d.rounded_rectangle((22, 80 + i * 40, 74, 88 + i * 40), radius=4,
                                fill=((60, 74, 64, 255) if dark else (208, 218, 206, 255)) if i else rgba(GREEN, 255))
        # code lines
        if dark:
            cols = [(160, 240, 150), (240, 200, 120), (130, 190, 250), (220, 220, 220), (200, 140, 240)]
        else:
            cols = [GREEN, (48, 120, 60), (37, 99, 235), (60, 72, 64), (200, 130, 30)]
        rng = np.random.default_rng(4)
        y = 96
        for i in range(15):
            x = 120 + int(rng.integers(0, 4)) * 22
            for seg in range(int(rng.integers(1, 4))):
                L = int(rng.integers(40, 130))
                d.rounded_rectangle((x, y, x + L, y + 14), radius=7, fill=rgba(cols[int(rng.integers(0, 5))], 235))
                x += L + 12
            y += 40
        # green Run pill
        d.rounded_rectangle((300, 780, 460, 860), radius=40, fill=rgba(GREEN, 255))
        d.ellipse((330, 800, 370, 840), fill=(255, 255, 255, 255))
    elif kind == "buffy_phone":
        # status bar
        d.rounded_rectangle((170, 26, 310, 56), radius=15, fill=(10, 14, 12, 255))
        # header
        d.ellipse((40, 96, 150, 206), fill=rgba(GREEN, 255))
        d.ellipse((70, 130, 86, 150), fill=(10, 14, 12, 255)); d.ellipse((104, 130, 120, 150), fill=(10, 14, 12, 255))
        d.arc((72, 140, 118, 186), 20, 160, fill=(10, 14, 12, 255), width=7)
        f1 = font("gsf", 54); f2 = font("gsf_sb", 38); f3 = font("gsf", 34)
        d.text((176, 110), "Buffy", font=f1, fill=(12, 18, 14, 255))
        d.text((178, 172), "Personal assistant", font=f3, fill=(90, 110, 96, 255))
        # chat bubbles
        def bub(x0, y0, x1, y1, col, txt, tcol=(12, 18, 14, 255)):
            d.rounded_rectangle((x0, y0, x1, y1), radius=34, fill=rgba(col, 255))
            d.text(((x0 + x1) // 2, (y0 + y1) // 2), txt, font=f2, fill=rgba(tcol), anchor="mm")
        if state == 0:
            bub(150, 300, 450, 410, (232, 238, 230), "Plan my week.")
            bub(30, 440, 400, 560, GREEN, "On it. Reminders set.", (255, 255, 255, 255))
            bub(30, 590, 360, 700, GREEN, "Table booked.", (255, 255, 255, 255))
            bub(150, 730, 450, 840, (232, 238, 230), "Thanks!")
        else:
            bub(150, 300, 450, 410, (232, 238, 230), "You there?")
            bub(30, 440, 430, 570, GREEN, "All handled.", (255, 255, 255, 255))
            bub(30, 600, 430, 720, GREEN, "Done while you slept.", (255, 255, 255, 255))
            d.ellipse((330, 610, 400, 680), fill=rgba(LIME, 255))
        # input pill
        d.rounded_rectangle((30, 790, 450, 862), radius=36, outline=(200, 210, 202, 255), width=4)
        d.text((66, 826), "Message Buffy", font=f3, fill=(120, 135, 122, 255), anchor="lm")
    elif kind == "chat_phone":
        d.rounded_rectangle((170, 26, 310, 56), radius=15, fill=(10, 14, 12, 255))
        f1 = font("gsf", 58); f2 = font("gsf_sb", 40); f3 = font("gsf", 34)
        d.text((40, 100), "New chat", font=f1, fill=(12, 18, 14, 255))
        d.rounded_rectangle((30, 220, 450, 330), radius=34, fill=(232, 238, 230, 255))
        d.text((240, 275), "Build a landing page.", font=f2, fill=(12, 18, 14, 255), anchor="mm")
        d.rounded_rectangle((30, 360, 450, 700), radius=34, fill=(238, 246, 235, 255), outline=rgba(GREEN, 255), width=5)
        d.rounded_rectangle((60, 400, 420, 440), radius=10, fill=rgba(GREEN, 255))
        for i in range(4):
            d.rounded_rectangle((60, 470 + i * 44, 420 - i * 40, 486 + i * 44), radius=8, fill=(170, 190, 172, 255))
        d.rounded_rectangle((30, 760, 450, 830), radius=35, fill=(232, 238, 230, 255))
    arr = np.asarray(im).astype(np.float32)
    if bright != 1.0:
        arr[..., :3] = np.clip(arr[..., :3] * bright, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- captions
_CUES = caption_cues(3)


def draw_captions(im: Image.Image, t: float, style: str = "dark", y: int = 1556, size: int = 64):
    cue = None
    for c in _CUES:
        if c["start"] - 0.06 <= t <= c["end"] + 0.12:
            cue = c
            break
    if cue is None:
        return
    words = [w[0].upper() for w in cue["words"]]
    gap = 36
    widths = [text_w(w, "gsf", size) for w in words]
    total = sum(widths) + gap * (len(words) - 1)
    if total > 960:
        k = 960.0 / total
        size = max(34, int(size * k)); gap = int(gap * k)
        widths = [text_w(w, "gsf", size) for w in words]
        total = sum(widths) + gap * (len(words) - 1)
    cue_a = clamp((t - (cue["start"] - 0.06)) / 0.10) * (1 - prog(t, cue["end"] - 0.02, cue["end"] + 0.10))
    if cue_a <= 0.01:
        return
    x = (W - total) / 2
    for i, w in enumerate(words):
        ws = cue["words"][i][1]
        cx = x + widths[i] / 2
        if style == "dark":
            col = (248, 250, 246)
            sh = dict(blur=14, off=(0, 6), opacity=0.8)
        else:
            col = INK
            sh = dict(blur=8, off=(0, 4), opacity=0.10)
        if t >= ws - 0.04:
            pa = clamp(pop(t, ws - 0.04, 0.18, 2.4))
            pw = int(widths[i] + size * 0.80)
            ph = int(size * 1.24)
            put(im, pill_sprite(pw, ph, GREEN, 255, radius=int(size * 0.37)), cx, y + 2, "mm", alpha=cue_a * clamp(pa * 2.2), scale=lerp(0.72, 1.0, pa))
            text_with_shadow(im, w, "gsf", size, (255, 255, 255), cx, y - 1, "mm", alpha=cue_a, scale=lerp(0.8, 1.03, pa), blur=8, off=(0, 3), opacity=0.35)
        else:
            text_with_shadow(im, w, "gsf", size, col, cx, y, "mm", alpha=cue_a * (0.62 if style == "dark" else 0.46), **sh)
        x += widths[i] + gap


# --------------------------------------------------------------------------- backgrounds and shared pieces
def bg_light(t: float, variant: int = 0) -> Image.Image:
    b = radial_bg((W, H), (253, 254, 251), (232, 241, 228), 0.84 if variant == 0 else 0.16, 0.08 if variant == 0 else 0.88, 1.0).convert("RGBA")
    gy = 170 + 46 * math.sin(t * 0.55)
    add_glow(b, 1000 if variant == 0 else 80, gy, 640, GREEN, 0.22, 2.3)
    add_glow(b, 70 if variant == 0 else 1000, 1730, 560, GOLD, 0.15, 2.3)
    return b


def bg_dark(t: float, green: float = 0.30, gold: float = 0.15) -> Image.Image:
    b = radial_bg((W, H), (14, 28, 21), (4, 8, 7), 0.5, 0.42, 1.1).convert("RGBA")
    add_glow(b, 540, 780 + 34 * math.sin(t * 0.8), 780, GREEN, green, 2.4)
    add_glow(b, 120, 280, 520, GOLD, gold, 2.4)
    add_glow(b, 960, 1660, 600, GREEN_BR, 0.15, 2.4)
    return b


def brand_bug(im: Image.Image, t: float, mode: str = "light", alpha: float = 0.92, since: float = 4.35):
    a = alpha * prog(t, since, since + 0.3)
    if a <= 0.01:
        return
    put_logo(im, "ink" if mode == "light" else "cream", 172, 62, 86, "lt", a)


def slam(im, text, fname, size, fill, cx, cy, t, t_in, t_out=None, tracking=0, rot=0.0, alpha=1.0,
         shadow=None, stroke=0, stroke_fill=(0, 0, 0), scale=1.0, from_scale=1.5, out_move="shrink", base_rot=0.0,
         in_dur=0.2, fade=2.5):
    """Word that hits on t_in and leaves at t_out. in_dur/fade shorten the pop for very fast flash words."""
    if t < t_in:
        return
    if t_out is not None and t > t_out + 0.2:
        return
    p = prog(t, t_in, t_in + in_dur)
    e = eo5(p)
    sc = lerp(from_scale, 1.0, e) * scale
    a = clamp(p * fade) * alpha
    dy = lerp(48, 0, e) - 8 * math.sin(p * math.pi)
    dr = rot + lerp(rot * 3.0 + 5.0, 0.0, e)
    if t_out is not None and t > t_out:
        q = prog(t, t_out, t_out + 0.18)
        if out_move == "shrink":
            sc *= lerp(1.0, 0.78, q); a *= (1 - q); dy -= 26 * q
        elif out_move == "up":
            a *= (1 - q); dy -= 150 * q; sc *= lerp(1.0, 0.92, q)
        elif out_move == "down":
            a *= (1 - q); dy += 120 * q
    kw = dict(tracking=tracking, alpha=a, scale=sc, angle=dr)
    if shadow:
        text_with_shadow(im, text, fname, size, fill, cx, cy + dy, "mm", stroke=stroke, stroke_fill=stroke_fill, **kw, **shadow)
    else:
        text_with_shadow(im, text, fname, size, fill, cx, cy + dy, "mm", stroke=stroke, stroke_fill=stroke_fill, **kw, blur=10, off=(0, 4), opacity=0.25)


def highlight_bar(im, x_left, cy, w, h, color, p, alpha=1.0, radius=None, angle=0.0):
    if p <= 0.005 or alpha <= 0.005:
        return
    hp = clamp(p)
    wid = max(6, int(w * hp))
    sp = pill_sprite(wid, int(h), tuple(color), 255, radius=int(h * 0.34) if radius is None else radius)
    put(im, sp, x_left + wid / 2, cy, "mm", alpha=alpha, angle=angle)


def bubble_sprite(text, fname="gsf_sb", size=40, fill=(12, 18, 14), bg=(255, 255, 255), max_w=520, pad_x=34, pad_y=24, radius=34,
                  shadow=True, icon_name=None, icon_color=GREEN, border=0, border_color=(225, 232, 224)) -> Image.Image:
    """Rounded chat bubble with optional icon circle, drop shadow. Returns RGBA sprite."""
    f = font(fname, size)
    lines = text.split("\n")
    tw = max(f.getlength(l) for l in lines)
    lh = int(size * 1.22)
    icon_w = int(size * 1.75) if icon_name else 0
    bw = int(min(max_w, tw + pad_x * 2 + icon_w))
    bh = lh * len(lines) + pad_y * 2
    shp = 46 if shadow else 6
    out = Image.new("RGBA", (bw + shp * 2 + 8, bh + shp * 2 + 8 + (16 if shadow else 0)), (0, 0, 0, 0))
    ox, oy = shp + 4, shp + 4
    if shadow:
        sh = Image.new("L", out.size, 0)
        ImageDraw.Draw(sh).rounded_rectangle((ox, oy + 10, ox + bw, oy + bh + 10), radius=radius, fill=95)
        sh = sh.filter(ImageFilter.GaussianBlur(shp))
        sh_rgba = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh_rgba.putalpha(sh)
        out.alpha_composite(sh_rgba)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((ox, oy, ox + bw, oy + bh), radius=radius, fill=rgba(bg), outline=rgba(border_color) if border else None, width=border)
    tx = ox + pad_x
    if icon_name:
        ic = size * 1.25
        d.ellipse((ox + 22, oy + (bh - ic) / 2 - 2, ox + 22 + ic, oy + (bh - ic) / 2 - 2 + ic), fill=rgba(icon_color))
        out.alpha_composite(icon_sprite(icon_name, int(ic * 0.62), (255, 255, 255) if icon_color != LIME else INK), (int(ox + 22 + ic * 0.19), int(oy + (bh - ic) / 2 - 2 + ic * 0.19)))
        tx = ox + 22 + ic + 22
    for i, l in enumerate(lines):
        d.text((tx, oy + pad_y + i * lh + lh * 0.5), l, font=f, fill=rgba(fill), anchor="lm")
    return out


def put_pill_text(im, text, fname, size, color_text, color_bg, cx, cy, alpha=1.0, scale=1.0, tracking=2, pad_x=34, pad_y=16, radius=None,
                  shadow_opacity=0.25, rot=0.0, outline=0, outline_color=(255, 255, 255)):
    tw = int(text_w(text, fname, size, tracking))
    h = int(size * 1.28 + pad_y * 2)
    w = tw + pad_x * 2
    if shadow_opacity > 0:
        win = 70
        sh = Image.new("RGBA", (w + win * 2, h + win * 2), (0, 0, 0, 0))
        m = Image.new("L", sh.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((win, win + 8, win + w, win + h + 8), radius=(h // 2 if radius is None else radius), fill=int(255 * shadow_opacity))
        m = m.filter(ImageFilter.GaussianBlur(22))
        sh.putalpha(m)
        put(im, sh, cx, cy, "mm", alpha, scale, rot)
    sp = pill_sprite(w, h, tuple(color_bg), 255, radius=(h // 2 if radius is None else radius), outline=outline, outline_color=tuple(outline_color))
    put(im, sp, cx, cy, "mm", alpha, scale, rot)
    # text clipped inside? draw text sprite at same transform
    ts = word_img(text, fname, size, tuple(color_text), 0, (0, 0, 0), tracking, 255)
    put(im, ts, cx, cy - 1, "mm", alpha, scale * (size / size), rot)
    return w, h


def ring_burst(im, cx, cy, t, t0, color=LIME, d0=120, d1=1100, life=0.55, width=10, alpha=0.85):
    """Expanding shock ring."""
    p = prog(t, t0, t0 + life)
    if 0 < p < 1:
        e = eo3(p)
        put_ring(im, cx, cy, lerp(d0, d1, e), max(2, int(width * (1 - 0.6 * p))), color, alpha=alpha * (1 - p) ** 1.2)


def sparkles(im, t, t0, cx, cy, n=14, color=WHITE, radius=520, seed=1, dur=0.8, size=26):
    p = prog(t, t0, t0 + dur)
    if not (0 < p < 1):
        return
    rng = np.random.default_rng(seed)
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi); rr = radius * rng.uniform(0.35, 1.0) * eo3(p)
        x = cx + math.cos(ang) * rr; y = cy + math.sin(ang) * rr * 0.8 + 120 * p * p
        a = (1 - p) ** 1.3 * rng.uniform(0.5, 1.0)
        s = size * rng.uniform(0.35, 1.0) * (1 - 0.5 * p)
        add_flare(im, x, y, max(8, int(s)), tuple(color), a, rng.uniform(0, 45))


def ease_group(t, t_in, dur=0.45):
    return eo5(prog(t, t_in, t_in + dur))


# --------------------------------------------------------------------------- layout helpers
def word_positions(words, fname, size, tracking, x0, align="left"):
    ws = [text_w(w, fname, size, tracking) for w in words]
    sp = text_w(" ", fname, size, 0)
    total = sum(ws) + sp * (len(words) - 1)
    x = x0 if align == "left" else x0 - total / 2
    out = []
    for wd in ws:
        out.append((x + wd / 2, wd))
        x += wd + sp
    return out, total


def pop_line(im, words, times, fname, size, fill, x0, y, tracking=0, align="left", t=None, rot=0.0, shadow=None,
             alpha=1.0, from_scale=1.32, stroke=0, stroke_fill=(0, 0, 0), fill_overrides=None, dy_off=0.0, popdur=0.2):
    pos, total = word_positions(words, fname, size, tracking, x0, align)
    for i, (w, (cx, wd)) in enumerate(zip(words, pos)):
        tt = times[i]
        if t < tt:
            continue
        p = prog(t, tt, tt + popdur)
        e = eo5(p)
        sc = lerp(from_scale, 1.0, e)
        a = clamp(p * 2.6) * alpha
        dy = lerp(36, 0, e) + dy_off
        col = fill_overrides[i] if fill_overrides else fill
        kw = dict(alpha=a, scale=sc, angle=rot, tracking=tracking, stroke=stroke, stroke_fill=stroke_fill)
        if shadow:
            text_with_shadow(im, w, fname, size, col, cx, y + dy, "mm", **kw, **shadow)
        else:
            text_with_shadow(im, w, fname, size, col, cx, y + dy, "mm", **kw, blur=8, off=(0, 4), opacity=0.15)
    return total, pos


def pill_width(text, fname, size, tracking=2, pad_x=28):
    """Pixel width of a pill that put_pill_text / pill_tag draws for the same text and padding."""
    return int(text_w(text, fname, size, tracking)) + pad_x * 2


def pill_tag(im, text, fname, size, fg, bg, x_left, cy, t=0.0, t_in=0.0, tracking=2, pad_x=28, pad_y=12, alpha=1.0,
             shadow_opacity=0.2, outline=0, outline_color=(255, 255, 255), scale=1.0, rot=0.0):
    if t < t_in:
        return 0
    p = clamp(pop(t, t_in, 0.3, 1.8))
    pw = pill_width(text, fname, size, tracking, pad_x)
    put_pill_text(im, text, fname, size, fg, bg, x_left + pw / 2, cy, alpha=clamp(p * 1.6) * alpha, scale=lerp(0.72, 1.0, p) * scale,
                  tracking=tracking, pad_x=pad_x, pad_y=pad_y, shadow_opacity=shadow_opacity, rot=rot, outline=outline, outline_color=outline_color)
    return pw


@functools.lru_cache(maxsize=96)
def feature_card(icon_name: str, title: str, sub: str, w: int = 580, bg: tuple = (255, 255, 255), fg: tuple = INK,
                 sub_fg: tuple = (92, 112, 98), icon_bg: tuple = GREEN, icon_fg: tuple = (255, 255, 255), border: bool = True,
                 h: int = 142, title_fg_override: tuple | None = None) -> Image.Image:
    """Premium notification-style card sprite with icon, title and subtitle (with soft shadow). RGBA."""
    pad = 66
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2 + 14), (0, 0, 0, 0))
    ox, oy = pad, pad
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((ox + 6, oy + 18, ox + w - 6, oy + h + 18), radius=36, fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    sh_rgba = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh_rgba.putalpha(sh)
    out.alpha_composite(sh_rgba)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((ox, oy, ox + w, oy + h), radius=36, fill=rgba(bg, 248), outline=(226, 234, 224, 255) if border else None, width=3)
    ic = 84
    icx, icy = ox + 30, oy + (h - ic) // 2
    d.ellipse((icx, icy, icx + ic, icy + ic), fill=rgba(icon_bg, 255))
    out.alpha_composite(icon_sprite(icon_name, int(ic * 0.62), tuple(icon_fg)), (int(icx + ic * 0.19), int(icy + ic * 0.19)))
    tx = ox + 30 + ic + 24
    f_t = font("gsf", 40); f_s = font("gsf_md", 31)
    d.text((tx, oy + 46), title, font=f_t, fill=rgba(title_fg_override or fg), anchor="lm")
    # shrink sub if too wide
    ssz = 31
    while f_s.getlength(sub) > (ox + w - 26 - tx) and ssz > 20:
        ssz -= 1; f_s = font("gsf_md", ssz)
    d.text((tx, oy + 98), sub, font=f_s, fill=rgba(sub_fg), anchor="lm")
    return out


def overlay(im: Image.Image, color: tuple, alpha: float):
    if alpha <= 0.004:
        return
    a = int(clamp(alpha) * 255)
    ov = Image.new("RGBA", im.size, rgba(color, a))
    im.alpha_composite(ov)


def flicker(t, seed=1.0, amp=0.3, hz=7.0):
    return 1 - amp * (0.5 + 0.5 * math.sin(t * hz * 2 * math.pi + seed))
