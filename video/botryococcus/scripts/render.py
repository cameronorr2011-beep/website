#!/usr/bin/env python3
"""2D composite for the Botryococcus braunii Short.

For every output frame it loads the background (real clip frame or 3D render),
upscales 3D frames to 1080x1920, grades, adds film grain + vignette, draws
typography (title, big words, callouts, chips, stats, captions, end card) and
writes /tmp/bc/final_frames/NNNNN.jpg.

  python render.py frames --workers 4 --out /tmp/bc/final_frames [--start 0 --end 300]
  python render.py still --times 1.5,4.0,9.0 --out /tmp/bc/stills
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import (W, H, FPS, DUR, NFRAMES, ROOT, SEGMENTS, CUTS, CHAPTERS, EVENTS, NOTES,  # noqa: E402
                      CREDIT_STRIPS, CUES, VO, wt, segment_at)

THREED = Path(os.environ.get("BC_THREED", "/tmp/bc/out"))
REAL = Path(os.environ.get("BC_REAL", "/tmp/bc/real"))
FONTS = ROOT / "fonts"

# ------------------------------------------------------------------ palette
CREAM = (245, 237, 217)
LIME = (160, 226, 70)
GOLD = (246, 178, 62)
SAGE = (176, 194, 174)
DEEP = (7, 30, 23)
INK = (9, 16, 13)
WHITE = (255, 255, 255)
COL = {"cream": CREAM, "lime": LIME, "gold": GOLD, "sage": SAGE, "white": WHITE}

_fonts = {}


def font(name, size):
    key = (name, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(str(FONTS / name), size)
    return _fonts[key]


ANTON = "Anton-Regular.ttf"
A_BLACK = "Archivo-Black.ttf"
A_BOLD = "Archivo-Bold.ttf"
B_BLACK = "BarlowCondensed-Black.ttf"
B_BOLD = "BarlowCondensed-Bold.ttf"
B_MED = "BarlowCondensed-Medium.ttf"
MONO = "IBMPlexMono-Medium.ttf"

# ------------------------------------------------------------------ precomputed layers
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2)
VIGNETTE = np.clip(1.0 - 0.34 * np.clip(_r - 0.35, 0, 1) ** 1.6, 0, 1)[..., None].astype(np.float32)
del _yy, _xx, _r

# top and bottom legibility gradients (RGBA)
_g = Image.new("L", (1, H), 0)
for y in range(H):
    a = 0.0
    if y < 420:
        a = max(a, 0.62 * (1 - y / 420) ** 1.6)
    if y > 1180:
        a = max(a, 0.78 * ((y - 1180) / (H - 1180)) ** 1.35)
    _g.putpixel((0, y), int(255 * a))
GRAD = Image.new("RGBA", (W, H), (4, 12, 10, 255))
_gfull = _g.resize((W, H))
GRAD.putalpha(_gfull)


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ primitives
def text_w(text, f, tracking=0.0):
    if tracking == 0.0:
        return f.getlength(text)
    return sum(f.getlength(ch) for ch in text) + tracking * max(0, len(text) - 1)


def draw_text(draw, x, y, text, f, fill, anchor="la", tracking=0.0, shadow=True, align="left", alpha=255):
    """Draw text with optional letter-spacing and drop shadow. align: left|center|right (x is the anchor)."""
    w = text_w(text, f, tracking)
    if align == "center":
        x0 = x - w / 2
    elif align == "right":
        x0 = x - w
    else:
        x0 = x
    a = int(alpha)
    if shadow:
        off = max(2, int(f.size * 0.045))
        sh = (0, 0, 0, int(a * 0.62))
        if tracking == 0.0:
            draw.text((x0 + off, y + off), text, font=f, fill=sh, anchor="la")
        else:
            cx = x0
            for ch in text:
                draw.text((cx + off, y + off), ch, font=f, fill=sh, anchor="la")
                cx += f.getlength(ch) + tracking
    col = (fill[0], fill[1], fill[2], a)
    if tracking == 0.0:
        draw.text((x0, y), text, font=f, fill=col, anchor="la")
    else:
        cx = x0
        for ch in text:
            draw.text((cx, y), ch, font=f, fill=col, anchor="la")
            cx += f.getlength(ch) + tracking
    return w


def draw_text_fit(draw, x, y, text, fname, size, fill, max_w, align="center", tracking=0.0, **kw):
    """Draw text, shrinking the font until it fits max_w."""
    s = size
    while s > 18:
        f = font(fname, s)
        if text_w(text, f, tracking) <= max_w:
            break
        s -= 2
    return draw_text(draw, x, y, text, font(fname, s), fill, anchor="la", tracking=tracking, align=align, **kw)


def pill(draw, x, y, text, fname, size, bg, fg, pad_x=26, pad_y=12, align="center", tracking=1.5, border=None, alpha=255):
    f = font(fname, size)
    tw = text_w(text, f, tracking)
    asc, desc = f.getmetrics()
    th = asc + desc
    w = tw + 2 * pad_x
    h = th + 2 * pad_y
    if align == "center":
        x0 = x - w / 2
    elif align == "right":
        x0 = x - w
    else:
        x0 = x
    y0 = y
    r = h // 2
    draw.rounded_rectangle((x0 + 4, y0 + 5, x0 + w + 4, y0 + h + 5), radius=r, fill=(0, 0, 0, int(alpha * 0.40)))
    draw.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=r, fill=(*bg, alpha))
    if border:
        draw.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=r, outline=(*border, alpha), width=3)
    draw_text(draw, x0 + pad_x, y0 + pad_y - 2, text, f, fg, tracking=tracking, shadow=False, alpha=alpha)
    return w, h


def rounded_panel(draw, box, radius, fill, alpha, outline=None):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle((x0 + 5, y0 + 7, x1 + 5, y1 + 7), radius=radius, fill=(0, 0, 0, int(alpha * 0.45)))
    draw.rounded_rectangle(box, radius=radius, fill=(*fill, alpha))
    if outline:
        draw.rounded_rectangle(box, radius=radius, outline=(*outline, 220), width=3)


# ------------------------------------------------------------------ background
_hold_cache = {}


def load_bg(t):
    seg_i, (t0, t1, kind, name, kw) = next((i, s) for i, s in enumerate(SEGMENTS) if s[0] <= t < s[1]) if t < SEGMENTS[-1][1] else (len(SEGMENTS) - 1, SEGMENTS[-1])
    local = t - t0
    hold = kw.get("hold", False)
    if kind == "real":
        idx = int(local * FPS) + 1
        n = int(round((t1 - t0) * FPS))
        idx = min(idx, n)
        p = REAL / f"{seg_i:02d}" / f"{idx:04d}.jpg"
        im = Image.open(p).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        arr = np.asarray(im, dtype=np.float32)
        # grade: touch of contrast + cool-green shadows
        arr = (arr - 118.0) * 1.07 + 118.0
        arr[..., 2] *= 0.985
        arr[..., 1] *= 1.015
        grain = 4.4
        zoom = 1.0 + 0.025 * (local / max(0.01, t1 - t0))
        tag3d = False
    else:
        fi = kw["f0"] + int(local * FPS)
        fi = max(kw["f0"], min(kw["f1"], fi))
        key = (name, fi)
        if key in _hold_cache:
            im = _hold_cache[key]
        else:
            p = THREED / name / f"{fi:04d}.jpg"
            im0 = Image.open(p).convert("RGB")
            im = im0.resize((W, H), Image.LANCZOS)
            # gentle sharpening after upscale
            im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=3))
            if hold:
                _hold_cache.clear()
                _hold_cache[key] = im
        arr = np.asarray(im, dtype=np.float32)
        arr = (arr - 120.0) * 1.06 + 120.0
        arr[..., 0] *= 1.035   # warm the highlights a touch to sit with the real footage
        arr[..., 1] *= 1.01
        grain = 5.0
        zoom = 1.0 + (0.045 * (local / max(0.01, t1 - t0)) if hold else 0.012 * (local / max(0.01, t1 - t0)))
        tag3d = True
    if zoom > 1.001:
        # centre zoom crop
        zw, zh = int(W / zoom), int(H / zoom)
        x0, y0 = (W - zw) // 2, (H - zh) // 2
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).crop((x0, y0, x0 + zw, y0 + zh)).resize((W, H), Image.BICUBIC)
        arr = np.asarray(im, dtype=np.float32)
    arr *= VIGNETTE
    # film grain (half-res noise, repeated 2x2 for a filmic clump)
    rng = np.random.default_rng(int(t * 1000) + 7919)
    n = rng.normal(0.0, grain, (H // 2, W // 2, 1)).astype(np.float32)
    n = np.repeat(np.repeat(n, 2, axis=0), 2, axis=1)
    arr += n
    return np.clip(arr, 0, 255).astype(np.uint8), kind, kw, tag3d


# ------------------------------------------------------------------ overlays
def draw_chrome(ov, t, kind, tag3d, kw):
    d = ImageDraw.Draw(ov)
    # chapter pill + wordmark top
    if t >= 7.0 and t < 162.0:
        a = 230
        draw_text(d, 56, 118, "ORR BIOLOGICALS", font(B_BOLD, 36), CREAM, tracking=3.0, alpha=a)
        draw_text(d, 56, 162, "MICROALGAE FILES", font(MONO, 22), SAGE, tracking=2.0, alpha=190, shadow=False)
        for (c0, c1, label) in CHAPTERS:
            if c0 <= t < c1:
                pill(d, W - 52, 112, label, B_BOLD, 34, DEEP, LIME, pad_x=22, pad_y=10, align="right", tracking=2.0,
                     border=(160, 226, 70), alpha=235)
                break
    # 3D tag / credit strip in the lower UI band
    if tag3d and t < 162.0:
        pill(d, W - 44, 1612, "ILLUSTRATIVE 3D RENDER", MONO, 22, (6, 14, 12), (214, 222, 208), pad_x=16, pad_y=9,
             align="right", tracking=1.2, alpha=165)
    for (c0, c1, txt) in CREDIT_STRIPS:
        if c0 <= t < c1:
            pill(d, 44, 1612, txt, MONO, 21, (6, 14, 12), (224, 226, 210), pad_x=16, pad_y=9, align="left",
                 tracking=0.8, alpha=160)
    # notes
    for (n0, n1, txt) in NOTES:
        if n0 <= t < n1:
            a = 210 * smooth(min(1.0, (t - n0) / 0.3)) * smooth(min(1.0, (n1 - t) / 0.3))
            f = font(MONO, 21)
            # wrap to max 2 lines at width 960
            words = txt.split()
            lines, cur = [], ""
            for wd in words:
                test = (cur + " " + wd).strip()
                if f.getlength(test) > 940 and cur:
                    lines.append(cur)
                    cur = wd
                else:
                    cur = test
            if cur:
                lines.append(cur)
            y = 1556 - 26 * (len(lines) - 1)
            for ln_ in lines:
                draw_text(d, W // 2, y, ln_, f, SAGE, align="center", alpha=a, shadow=True)
                y += 28


def ev_alpha(t, t0, t1, fin=0.28, fout=0.22):
    if t < t0 or t > t1:
        return 0.0, 0.0
    a_in = smooth((t - t0) / fin)
    a_out = smooth((t1 - t) / fout)
    return min(a_in, a_out), a_in


def draw_events(ov, t, kind, kw, dur):
    d = ImageDraw.Draw(ov)
    real = kind == "real"
    for ev in EVENTS:
        if not (ev["t0"] <= t <= ev["t1"]):
            continue
        a, ain = ev_alpha(t, ev["t0"], ev["t1"])
        if a <= 0.01:
            continue
        ai = int(255 * a)
        slide = int(22 * (1 - ain))
        ek = ev["kind"]
        if ek == "title":
            # dark translucent wash band behind the title
            rounded_panel(d, (56, 590, W - 56, 1330), 34, (5, 18, 14), int(165 * a))
            draw_text_fit(d, W // 2, 630 + slide, ev["l1"], ANTON, 172, CREAM, W - 170, align="center", alpha=ai)
            draw_text_fit(d, W // 2, 800 + slide, ev["l2"], ANTON, 172, GOLD, W - 170, align="center", alpha=ai)
            # gold underline sweep
            prog = smooth((t - ev["t0"]) / 0.6)
            lw = int(760 * prog)
            d.rounded_rectangle((W // 2 - lw // 2, 982, W // 2 + lw // 2, 992), radius=5, fill=(*GOLD, ai))
            pill(d, W // 2, 1042 + slide, ev["pill"], B_BLACK, 52, LIME, INK, pad_x=34, pad_y=16, tracking=2.0, alpha=ai)
            draw_text(d, W // 2, 1206, ev["sub"], font(MONO, 24), SAGE, align="center", tracking=2.0, alpha=int(210 * a), shadow=False)
        elif ek == "big":
            lines = ev["lines"]
            ys = ev.get("y", 400)
            tot = 0
            for (txt_, ck_, size_) in lines:
                s_ = size_
                fnt_ = ANTON if size_ >= 96 else A_BLACK
                while s_ > 18 and text_w(txt_, font(fnt_, s_)) > W - 150:
                    s_ -= 2
                tot += int(font(fnt_, s_).getmetrics()[0] * 1.02) + 10
            endy = ys + tot + (96 if ev.get("pill") else 0) + (44 if ev.get("sub") else 0)
            rounded_panel(d, (58, ys - 28 + slide, W - 58, endy + 14 + slide), 28, (5, 16, 13), int(96 * a))
            y = ys + slide
            for i, (txt, ck, size) in enumerate(lines):
                col = COL[ck]
                draw_text_fit(d, W // 2, y, txt, ANTON if size >= 96 else A_BLACK, size, col, W - 150, align="center", alpha=ai)
                f = font(ANTON if size >= 96 else A_BLACK, size)
                s = size
                while s > 18 and text_w(txt, font(ANTON if size >= 96 else A_BLACK, s)) > W - 150:
                    s -= 2
                y += int(font(ANTON if size >= 96 else A_BLACK, s).getmetrics()[0] * 1.02) + 10
            if ev.get("pill"):
                pill(d, W // 2, y + 18, ev["pill"], B_BLACK, 50, LIME, INK, pad_x=32, pad_y=14, tracking=2.0, alpha=ai)
                y += 96
            if ev.get("sub"):
                draw_text_fit(d, W // 2, y + 26, ev["sub"], MONO, 26, SAGE, W - 140, align="center", alpha=int(225 * a), shadow=True)
        elif ek == "chips":
            y = ev.get("y", 360) + slide
            ch_end = y + (128 if ev.get("heading") else 0) + len(ev["chips"]) * 104 + (44 if ev.get("sub") else 0)
            rounded_panel(d, (84, y - 22, W - 84, ch_end), 26, (5, 16, 13), int(88 * a))
            if ev.get("heading"):
                draw_text_fit(d, W // 2, y, ev["heading"], ANTON, 100, CREAM, W - 150, align="center", alpha=ai)
                y += 128
            for (ct, txt, ck) in ev["chips"]:
                if t < ct:
                    continue
                aa = smooth((t - ct) / 0.25)
                col = COL[ck]
                bg = col if ck in ("lime", "gold") else (8, 22, 18)
                fg = INK if ck in ("lime", "gold") else CREAM
                pill(d, W // 2, y, txt, B_BLACK, 50, bg, fg, pad_x=32, pad_y=15, tracking=1.6, alpha=int(236 * aa),
                     border=None if bg == col else col)
                y += 104
            if ev.get("sub"):
                draw_text(d, W // 2, y + 10, ev["sub"], font(MONO, 25), SAGE, align="center", alpha=int(215 * a), tracking=1.0)
        elif ek == "callout":
            x, y = ev["x"], ev["y"]
            align = "left" if ev["side"] == "left" else "right"
            col = COL[ev["accent"]]
            f1 = font(B_BLACK, 46)
            f2 = font(MONO, 23)
            w1 = text_w(ev["text"], f1, 1.4)
            w2 = text_w(ev["sub"], f2, 0.5) if ev.get("sub") else 0
            ww = int(max(w1, w2) + 44)
            x0 = x if align == "left" else x - ww
            rounded_panel(d, (x0, y, x0 + ww, y + 108), 18, (6, 18, 15), int(178 * a), outline=col)
            d.rounded_rectangle((x0, y, x0 + 8, y + 108), radius=4, fill=(*col, ai))
            draw_text(d, x0 + 24, y + 12, ev["text"], f1, CREAM, tracking=1.4, alpha=ai)
            if ev.get("sub"):
                draw_text(d, x0 + 24, y + 68, ev["sub"], f2, col, tracking=0.5, alpha=int(230 * a), shadow=False)
            # leader line toward the colony
            lx0 = x0 + ww if align == "left" else x0
            lx1 = lx0 + (70 if align == "left" else -70)
            ly = y + 54
            d.line((lx0, ly, lx0 + (40 if align == "left" else -40), ly), fill=(*CREAM, int(170 * a)), width=3)
            d.ellipse((lx1 - 7, ly - 7, lx1 + 7, ly + 7), fill=(*col, ai))
        elif ek == "type":
            col = COL[ev["accent"]]
            rounded_panel(d, (92, 308, W - 92, 660), 28, (5, 16, 13), int(92 * a))
            y = 330 + slide
            pill(d, W // 2, y, ev["tag"], B_BLACK, 46, col, INK, pad_x=30, pad_y=12, tracking=2.0, alpha=ai)
            draw_text_fit(d, W // 2, y + 84, ev["big"], ANTON, 138, CREAM, W - 170, align="center", alpha=ai)
            draw_text_fit(d, W // 2, y + 252, ev["desc"], A_BOLD, 50, col, W - 150, align="center", alpha=ai)
        elif ek == "steps":
            y = 360
            draw_text_fit(d, W // 2, y, "HARVEST", ANTON, 104, CREAM, W - 150, align="center", alpha=ai)
            y += 128
            for i, (st, num, label, sub) in enumerate(ev["steps"]):
                if t < st:
                    continue
                aa = smooth((t - st) / 0.28)
                yy = y + i * 112 + int(16 * (1 - aa))
                rounded_panel(d, (150, yy, W - 150, yy + 92), 18, (6, 18, 15), int(185 * aa), outline=LIME)
                draw_text(d, 184, yy + 14, num, font(ANTON, 58), LIME, alpha=int(255 * aa), shadow=False)
                draw_text(d, 276, yy + 16, label, font(B_BLACK, 48), CREAM, tracking=1.6, alpha=int(255 * aa))
                draw_text(d, W - 184, yy + 28, sub, font(MONO, 25), SAGE, align="right", alpha=int(220 * aa), shadow=False)
            if ev.get("pill_at"):
                pt, ptxt = ev["pill_at"]
                if t >= pt:
                    aa = smooth((t - pt) / 0.25)
                    pill(d, W // 2, y + 3 * 112 + 26, ptxt, B_BLACK, 44, GOLD, INK, pad_x=28, pad_y=13, tracking=1.4, alpha=int(240 * aa))
        elif ek == "stats":
            y = 330
            draw_text_fit(d, W // 2, y - 70, "1982 · HYDROCRACKING TEST", B_BLACK, 48, CREAM, W - 130, align="center", alpha=ai, tracking=2.0)
            for i, (st, big, label, ck) in enumerate(ev["tiles"]):
                if t < st:
                    continue
                aa = smooth((t - st) / 0.26)
                col = COL[ck]
                yy = y + i * 150 + int(18 * (1 - aa))
                rounded_panel(d, (150, yy, W - 150, yy + 132), 20, (6, 18, 15), int(196 * aa), outline=col)
                draw_text(d, 186, yy + 8, big, font(ANTON, 108), col, alpha=int(255 * aa), shadow=False)
                draw_text(d, W - 186, yy + 42, label, font(B_BLACK, 58), CREAM, align="right", tracking=2.0, alpha=int(255 * aa))
            if ev.get("source"):
                draw_text_fit(d, W // 2, y + 3 * 150 + 8, ev["source"], MONO, 23, SAGE, W - 120, align="center",
                              alpha=int(210 * a), shadow=True)
        elif ek == "price":
            col = COL[ev["accent"]]
            rounded_panel(d, (76, 330, W - 76, 760), 28, (5, 16, 13), int(92 * a))
            y = 360 + slide
            draw_text_fit(d, W // 2, y, ev["big"], ANTON, 200, col, W - 150, align="center", alpha=ai)
            draw_text_fit(d, W // 2, y + 232, ev["label"], B_BLACK, 48, CREAM, W - 130, align="center", alpha=ai, tracking=1.6)
            pill(d, W // 2, y + 304, ev["sub"], B_BOLD, 40, GOLD, INK, pad_x=28, pad_y=12, tracking=1.0, alpha=ai)
        elif ek == "endcard":
            # dark veil so the end lockup reads cleanly
            d.rectangle((0, 0, W, H), fill=(4, 12, 10, int(150 * a)))
            yy = 470 + slide
            draw_text(d, W // 2, yy, "ORR BIOLOGICALS", font(ANTON, 128), CREAM, align="center", tracking=4.0, alpha=ai)
            d.rounded_rectangle((W // 2 - 240, yy + 168, W // 2 + 240, yy + 176), radius=4, fill=(*LIME, ai))
            draw_text(d, W // 2, yy + 206, "MICROALGAE FILES · BOTRYOCOCCUS BRAUNII", font(MONO, 25), SAGE, align="center",
                      tracking=1.6, alpha=int(225 * a), shadow=False)
            # CTA pill with gentle pulse
            pulse = 1.0 + 0.035 * math.sin((t - ev["t0"]) * 4.2)
            pill(d, W // 2, yy + 300, "FOLLOW FOR MORE REAL MICROALGAE SCIENCE", B_BLACK, 48, LIME, INK, pad_x=int(34 * pulse),
                 pad_y=int(18 * pulse), tracking=1.4, alpha=ai)
            pill(d, W // 2, yy + 404, "ORRBIOLOGICALS.COM", ANTON, 62, GOLD, INK, pad_x=40, pad_y=14,
                 tracking=2.0, alpha=ai)
            # credits block
            cy = 1180
            d.rounded_rectangle((70, cy, W - 70, cy + 398), radius=24, fill=(5, 16, 13, int(190 * a)), outline=(*SAGE, 90), width=2)
            credit_lines = [
                ("REAL FOOTAGE", "Alexander Klepnev, Anatoly Mikhaltsov (CC BY 4.0) · BCC Bioscience Image Library (CC0)"),
                ("", "AADN Com, Studio Theresa Schubert (CC BY 3.0) · Mixkit (Mixkit Stock Video Free License)"),
                ("3D", "Illustrative renders — Blender 4.5 Cycles. Not photographs of a real reactor, refinery or colony."),
                ("VOICE + MUSIC", "Synthetic narration (Kokoro-82M, Apache-2.0). Music: 'Simulacra', 'Ignis' and 'Starfire' by Scott Buckley (CC BY 4.0)."),
            ]
            y = cy + 26
            for tag, txt in credit_lines:
                if tag:
                    draw_text(d, 100, y, tag, font(B_BLACK, 34), LIME, tracking=1.8, alpha=int(240 * a), shadow=False)
                    y += 40
                f = font(MONO, 21)
                words = txt.split()
                cur = ""
                for wd in words:
                    test = (cur + " " + wd).strip()
                    if f.getlength(test) > W - 200 and cur:
                        draw_text(d, 100, y, cur, f, (214, 220, 206), alpha=int(225 * a), shadow=False)
                        y += 27
                        cur = wd
                    else:
                        cur = test
                if cur:
                    draw_text(d, 100, y, cur, f, (214, 220, 206), alpha=int(225 * a), shadow=False)
                    y += 36
            draw_text_fit(d, W // 2, cy + 432, "Botryococcus braunii Kützing, 1849 · facts checked 2026-12-30 · full credits in credits.md",
                          MONO, 20, SAGE, W - 110, align="center", alpha=int(210 * a), shadow=True)


def draw_captions(ov, t):
    d = ImageDraw.Draw(ov)
    for c in CUES:
        if c["start"] - 0.03 <= t <= c["end"] + 0.05:
            f = font(A_BLACK, 54)
            txt_words = c["words"]
            sp = " "
            widths = [f.getlength(w["w"]) for w in txt_words]
            sw = f.getlength(sp)
            total = sum(widths) + sw * (len(txt_words) - 1)
            scale = min(1.0, 950.0 / max(1.0, total))
            if scale < 1.0:
                f = font(A_BLACK, int(54 * scale))
                widths = [f.getlength(w["w"]) for w in txt_words]
                sw = f.getlength(sp)
                total = sum(widths) + sw * (len(txt_words) - 1)
            x = (W - total) / 2
            y = 1432
            asc, desc = f.getmetrics()
            th = asc + desc
            # band behind the caption
            d.rounded_rectangle((x - 34, y - 14, x + total + 34, y + th + 10), radius=22, fill=(4, 12, 10, 132))
            for i, w in enumerate(txt_words):
                t_abs = c["base"] + w["start"]
                active = t >= t_abs - 0.02
                col = LIME if active else (236, 232, 216)
                d.text((x + 3, y + 4), w["w"], font=f, fill=(0, 0, 0, 150), anchor="la")
                d.text((x, y), w["w"], font=f, fill=(*col, 255), anchor="la")
                x += widths[i] + sw
            break


def compose(t):
    arr, kind, kw, tag3d = load_bg(t)
    img = Image.fromarray(arr, "RGB").convert("RGBA")
    img.alpha_composite(GRAD)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_events(ov, t, kind, kw, DUR)
    draw_captions(ov, t)
    draw_chrome(ov, t, kind, tag3d, kw)
    # light flash on section cuts
    for c in CUTS:
        if 0 <= t - c < 0.10:
            fa = 0.34 * (1 - (t - c) / 0.10) ** 1.5
            d = ImageDraw.Draw(ov)
            d.rectangle((0, 0, W, H), fill=(236, 240, 220, int(255 * fa)))
    img.alpha_composite(ov)
    out = np.asarray(img.convert("RGB"), dtype=np.float32)
    # global fade in / out
    if t < 0.40:
        out *= smooth(t / 0.40)
    if t > DUR - 1.0:
        out *= smooth((DUR - t) / 1.0)
    return np.clip(out, 0, 255).astype(np.uint8)


def _work(args):
    f, out_dir, q = args
    t = f / FPS
    arr = compose(t)
    Image.fromarray(arr, "RGB").save(Path(out_dir) / f"{f:05d}.jpg", quality=q, subsampling=1)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["frames", "still"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default="/tmp/bc/final_frames")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=NFRAMES)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--times", default="")
    ap.add_argument("--quality", type=int, default=93)
    a = ap.parse_args()
    if a.mode == "still":
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        for ts in a.times.split(","):
            tt = float(ts)
            arr = compose(tt)
            Image.fromarray(arr, "RGB").save(out / f"t{tt:06.2f}.jpg", quality=a.quality)
        print("stills saved to", out)
        return
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(f, str(out), a.quality) for f in range(a.start, min(a.end, NFRAMES), a.step)]
    if a.workers <= 1:
        for j in jobs:
            _work(j)
    else:
        from multiprocessing import Pool
        with Pool(a.workers) as pool:
            done = 0
            for _ in pool.imap_unordered(_work, jobs, chunksize=12):
                done += 1
                if done % 300 == 0:
                    print(f"  {done}/{len(jobs)} frames", flush=True)
    print("frames done:", len(jobs))


if __name__ == "__main__":
    main()
