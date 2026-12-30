#!/usr/bin/env python3
"""Compositor for "How AI agents actually work" (1080x1920, 30 fps, 88.2 s).

Reads the Cycles sequences (/tmp/aifilm/seq) and the 9:16 real-footage clips
(/tmp/aifilm/real) according to timeline.EDL, then applies:
  - 3x Lanczos upscale + unsharp for 3D, Ken Burns zoom/pan for real footage
  - cinematic bloom, grade, vignette and animated film grain
  - cyan/amber flash hits on the big cuts
  - kinetic word captions from the Kokoro word timings
  - hook title, section chips, failure/fix checklists, animated end card
and pipes the frames to ffmpeg (H.264 + AAC master).

Modes:
  compose.py --mode video --out out.mp4 [--crf 17] [--workers 4]
  compose.py --mode grab --times 1.0,2.5,... --outdir dir
  compose.py --mode srt --out captions.srt
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import subprocess
import sys
import time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import DUR, EDL, FPS, VO_START
from lines import LINES, TITLE

ROOT = HERE.parent
W, H = 1080, 1920
N = int(round(DUR * FPS))
FFMPEG = "/opt/freebuff/ffmpeg/b6.1.1/ffmpeg"
SEQ = Path("/tmp/aifilm/seq")
REAL = Path("/tmp/aifilm/real")
AUDIO = ROOT / "audio" / "mix.wav"
FDIR = "/tmp/fonts/"

WHITE = (244, 247, 251)
CYAN = (84, 214, 255)
AMBER = (255, 168, 66)
RED = (255, 82, 62)
INK = (7, 10, 15)
DIM = (150, 162, 178)

ACCENT_WORDS = {
    "DEAD": AMBER, "NEXT": CYAN, "PROMPT": AMBER, "CONTEXT": CYAN, "TOOLS": CYAN, "TOOL": CYAN, "MEMORY": AMBER,
    "LOOP": CYAN, "PLAN": CYAN, "ACT": CYAN, "OBSERVE": CYAN, "REPEAT": CYAN, "RESULT": CYAN, "FORGETS": AMBER,
    "RANKS": CYAN, "OVERFLOWS": RED, "STALE": AMBER, "NEVER": RED, "STOPS": RED, "TRIM": CYAN, "SAVE": CYAN,
    "CHECK": CYAN, "DESIGN": CYAN, "DESIGNING": CYAN, "FORGETS,": AMBER,
}

CHIPS = [
    ("01", "TOOLS", 13.40, 24.00, "cyan"),
    ("02", "MEMORY", 24.00, 38.90, "amber"),
    ("03", "CONTEXT WINDOW", 38.90, 54.40, "amber"),
    ("04", "THE LOOP", 54.40, 66.90, "cyan"),
    ("05", "FAILURE", 66.90, 73.20, "red"),
    ("06", "THE FIX", 73.20, 80.40, "cyan"),
    ("07", "DESIGN THE LOOP", 80.40, 84.40, "cyan"),
]
CHIP_COL = {"cyan": CYAN, "amber": AMBER, "red": RED}

FAIL_ITEMS = [("CONTEXT OVERFLOWS", 69.22), ("MEMORY GOES STALE", 70.76), ("THE LOOP NEVER STOPS", 71.64)]
FIX_ITEMS = [("TRIM WHAT GOES IN", 74.90), ("SAVE WHAT MATTERS", 76.46), ("CHECK THE RESULT", 77.82), ("THEN LOOP AGAIN", 79.04)]
FAIL_T = (67.05, 73.15)
FIX_T = (73.55, 80.30)

FLASHES = [(0.80, 0.30, CYAN), (7.20, 0.20, CYAN), (24.20, 0.22, AMBER), (39.60, 0.22, AMBER), (54.40, 0.32, CYAN),
           (67.40, 0.32, RED), (73.20, 0.26, CYAN), (84.40, 0.36, CYAN)]


# --------------------------------------------------------------------------- fonts
@lru_cache(maxsize=64)
def F(name, size):
    files = {
        "anton": "Anton-Regular.ttf", "archivo": "Archivo-Black.ttf", "archivo_b": "Archivo-Bold.ttf",
        "barlow": "BarlowCondensed-Black.ttf", "barlow_b": "BarlowCondensed-Bold.ttf", "plex": "IBMPlexMono-Medium.ttf",
    }
    return ImageFont.truetype(FDIR + files[name], int(size))


def tw(s, fnt, tracking=0.0):
    if not tracking:
        return fnt.getlength(s)
    return sum(fnt.getlength(ch) + tracking for ch in s) - tracking


def draw_tracked(d, x, y, s, fnt, fill, tracking=0.0, anchor_center=False):
    if anchor_center:
        x = x - tw(s, fnt, tracking) / 2.0
    if tracking:
        for ch in s:
            d.text((x, y), ch, font=fnt, fill=fill)
            x += fnt.getlength(ch) + tracking
    else:
        d.text((x, y), s, font=fnt, fill=fill)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def stamp_text(base: Image.Image, s: str, fontname: str, size: int, cx: float, cy: float, fill, *, tracking=0.0,
               scale=1.0, stroke=0, stroke_fill=(4, 6, 10), alpha=1.0, shadow=True, strike=None):
    """Draw one line of text centred at (cx, cy) with optional pop scale, shadow, stroke and strike-through."""
    fnt = F(fontname, size)
    w = int(tw(s, fnt, tracking)) + size + 40
    h = int(size * 1.45)
    pad = 18
    layer = Image.new("RGBA", (w + 60, h + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = 30, pad
    a = int(255 * max(0.0, min(1.0, alpha)))
    if shadow:
        d.text((ox + 5, oy + 8), s, font=fnt, fill=(0, 0, 0, int(150 * alpha)), stroke_width=stroke, stroke_fill=(0, 0, 0, int(150 * alpha)))
    if stroke:
        draw_tracked(d, ox, oy, s, fnt, fill + (a,), tracking)
        draw_tracked(d, ox, oy, s, fnt, fill + (a,), tracking)
        # thicker outline: draw text with stroke
        tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        td.text((ox, oy), s, font=fnt, fill=fill + (a,), stroke_width=stroke, stroke_fill=stroke_fill + (a,))
        if tracking:
            td.text((ox, oy), s, font=fnt, fill=fill + (a,), stroke_width=stroke, stroke_fill=stroke_fill + (a,))
        layer = tmp
        d = ImageDraw.Draw(layer)
    else:
        draw_tracked(d, ox, oy, s, fnt, fill + (a,), tracking)
    if strike is not None:
        frac, col = strike
        bbox = d.textbbox((ox, oy), s, font=fnt)
        x0, x1 = bbox[0] - 8, bbox[2] + 8
        ym = (bbox[1] + bbox[3]) / 2 + 4
        xe = x0 + (x1 - x0) * max(0.0, min(1.0, frac))
        d.rectangle((x0, ym - 5, xe, ym + 5), fill=col + (a,))
    if abs(scale - 1.0) > 1e-3:
        nw, nh = max(1, int(layer.width * scale)), max(1, int(layer.height * scale))
        layer = layer.resize((nw, nh), Image.BILINEAR)
    px = int(cx - layer.width / 2)
    py = int(cy - layer.height / 2)
    base.paste(layer, (px, py), layer)
    return base


# --------------------------------------------------------------------------- captions
def clean_word(w):
    w = w.strip().strip('.,;:!?"“”()[]')
    w = w.replace("’", "'").upper()
    return w


def build_chunks():
    vt = json.loads((ROOT / "audio" / "vo_timing.json").read_text())
    chunks = []
    for key, t0 in VO_START.items():
        if key == "l23":
            continue
        ws = []
        for w in vt["lines"][key]["words"]:
            cw = clean_word(w["w"])
            if not cw:
                continue
            ws.append({"w": cw, "s": t0 + w["start"], "e": t0 + w["end"]})
        cur, curlen = [], 0
        for w in ws:
            if cur and (len(cur) >= 3 or curlen + 1 + len(w["w"]) > 21):
                chunks.append(cur); cur, curlen = [], 0
            cur.append(w); curlen += len(w["w"]) + (1 if curlen else 0)
        if cur:
            chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        s = c[0]["s"] - 0.06
        e = c[-1]["e"] + 0.24
        if i + 1 < len(chunks):
            e = min(e, chunks[i + 1][0]["s"] - 0.075)
        out.append({"words": c, "start": s, "end": e})
    return out


CHUNKS = build_chunks()


def draw_captions(img, t):
    ch = None
    for c in CHUNKS:
        if c["start"] <= t < c["end"]:
            ch = c
            break
    if ch is None:
        return img
    base = 96
    f = F("barlow", base)
    gap = 26
    words = ch["words"]
    total = sum(tw(w["w"], f) for w in words) + gap * (len(words) - 1)
    if total > 950:
        base = int(base * 950 / total)
        f = F("barlow", base)
        total = sum(tw(w["w"], f) for w in words) + gap * (len(words) - 1)
    enter = ease_out((t - ch["start"]) / 0.11)
    y = 1428 + int(18 * (1 - enter))
    x = 540 - total / 2
    layer = Image.new("RGBA", (W, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    oy = 60
    for w in words:
        active = w["s"] - 0.04 <= t <= w["e"] + 0.03
        spoken = t > w["e"] + 0.03
        if active:
            fnt = F("barlow", int(base * 1.08)); col = ACCENT_WORDS.get(w["w"], AMBER)
        else:
            fnt = f; col = WHITE if spoken else DIM
        ww = tw(w["w"], fnt)
        # shadow
        d.text((x - 3 + 5, oy + 8), w["w"], font=fnt, fill=(0, 0, 0, 150), stroke_width=9, stroke_fill=(0, 0, 0, 150))
        d.text((x - 3, oy + (base - fnt.size) * 0.85), w["w"], font=fnt, fill=col + (255,), stroke_width=8, stroke_fill=(5, 7, 11, 255))
        x += tw(w["w"], f) + gap
    img.paste(layer, (0, y - oy), layer)
    return img


# --------------------------------------------------------------------------- overlays
def draw_title(img, t):
    if not (0.85 <= t <= 4.52):
        return img
    img.paste(_SCRIM, (0, 0), _SCRIM)
    if t < 2.82:
        k = ease_out((t - 0.85) / 0.16)
        stamp_text(img, "HOW AI AGENTS ACTUALLY WORK", "plex", 30, 540, 132, DIM, tracking=5, alpha=min(1.0, (t - 0.85) / 0.2))
        stamp_text(img, "PROMPT ENGINEERING", "anton", 92, 540, 232, WHITE, scale=1.0 + 0.16 * (1 - k), alpha=min(1.0, (t - 0.85) / 0.08))
        st = (ease_out((t - 0.95) / 0.22) if t > 0.95 else 0.0, RED)
        stamp_text(img, "IS DEAD.", "anton", 156, 540, 388, AMBER, scale=1.0 + 0.18 * (1 - ease_out((t - 0.92) / 0.14)), alpha=min(1.0, (t - 0.92) / 0.07), strike=st)
    else:
        k = ease_out((t - 2.82) / 0.15)
        stamp_text(img, "HOW AI AGENTS ACTUALLY WORK", "plex", 30, 540, 132, DIM, tracking=5)
        stamp_text(img, "CONTEXT ENGINEERING", "anton", 84, 540, 228, CYAN, scale=1.0 + 0.16 * (1 - k), alpha=min(1.0, (t - 2.82) / 0.08))
        stamp_text(img, "IS NEXT.", "anton", 156, 540, 378, WHITE, scale=1.0 + 0.18 * (1 - ease_out((t - 2.88) / 0.14)), alpha=min(1.0, (t - 2.88) / 0.07))
    return img


def draw_chips(img, t):
    for num, label, s, e, colk in CHIPS:
        if s <= t < e:
            col = CHIP_COL[colk]
            k = ease_out((t - s) / 0.25)
            dx = int(-46 * (1 - k))
            f_num = F("plex", 32); f_lab = F("barlow_b", 46)
            wl = tw(label, f_lab, 3.5)
            wn = tw(num, f_num, 1.0)
            pw = int(34 + wn + 22 + wl + 40); ph = 72
            x0, y0 = 50 + dx, 122
            layer = Image.new("RGBA", (pw + 20, ph + 16), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.rounded_rectangle((6, 6, pw + 4, ph + 4), radius=14, fill=(6, 9, 14, 175), outline=col + (120,), width=2)
            d.rounded_rectangle((6, 6, 16, ph + 4), radius=5, fill=col + (255,))
            d.text((32, 17), num, font=f_num, fill=col + (255,))
            draw_tracked(d, 32 + wn + 22, 9, label, f_lab, WHITE + (255,), 3.5)
            img.paste(layer, (x0 - 6, y0 - 6), layer)
            break
    return img


def draw_list(img, t, items, t0, t1, kind):
    if not (t0 <= t < t1):
        return img
    col = RED if kind == "fail" else CYAN
    header = "AGENTS FAIL IN THREE WAYS" if kind == "fail" else "THE FIX IS DESIGN"
    n = len(items)
    ph = 132 + n * 88
    layer = Image.new("RGBA", (W, ph + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((48, 10, W - 48, ph + 12), radius=22, fill=(6, 9, 14, 168), outline=col + (110,), width=2)
    fa = min(1.0, (t - t0) / 0.18)
    d.text((86, 32), header, font=F("barlow_b", 42), fill=col + (int(255 * fa),))
    for i, (label, ts) in enumerate(items):
        if t < ts:
            continue
        k = ease_out((t - ts) / 0.18)
        a = min(1.0, (t - ts) / 0.10)
        y = 104 + i * 88
        ix, iy = 88, y + 22
        if kind == "fail":
            d.line((ix - 14, iy - 14, ix + 14, iy + 14), fill=col + (int(255 * a),), width=8)
            d.line((ix + 14, iy - 14, ix - 14, iy + 14), fill=col + (int(255 * a),), width=8)
        else:
            d.line((ix - 17, iy + 1, ix - 4, iy + 15), fill=col + (int(255 * a),), width=8)
            d.line((ix - 4, iy + 15, ix + 20, iy - 15), fill=col + (int(255 * a),), width=8)
        stamp_text(layer, label, "anton", 60, 0, 0, WHITE, alpha=a, scale=1.0 + 0.12 * (1 - k), shadow=False, stroke=0) if False else None
        # draw label directly (left aligned, x offset animated)
        fnt = F("anton", int(60 * (1.0 + 0.10 * (1 - k))))
        d.text((140 + int(18 * (1 - k)), y + 4), label, font=fnt, fill=(244, 247, 251, int(255 * a)))
    img.paste(layer, (0, 206), layer)
    return img


def draw_flash(img, t):
    for tf, amp, col in FLASHES:
        dt = t - tf
        if 0 <= dt < 0.22:
            a = amp * math.exp(-dt / 0.05)
            if a > 0.01:
                solid = Image.new("RGB", img.size, col)
                img = Image.blend(img, ImageChops.screen(img, solid), min(0.85, a * 1.6))
        elif -0.001 <= dt < 0:
            pass
    return img


# --------------------------------------------------------------------------- end card
def _card_bg():
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 6 + 6 * yy
    base[..., 1] = 9 + 7 * yy
    base[..., 2] = 14 + 9 * yy
    # cyan glow behind the loop ring
    r2 = ((xx - 0.5) / 0.55) ** 2 + ((yy - 0.29) / 0.22) ** 2
    g = np.exp(-r2 * 1.6)
    base[..., 0] += 10 * g; base[..., 1] += 62 * g; base[..., 2] += 88 * g
    # amber glow low right
    r3 = ((xx - 0.85) / 0.5) ** 2 + ((yy - 0.78) / 0.25) ** 2
    g2 = np.exp(-r3 * 1.8)
    base[..., 0] += 46 * g2; base[..., 1] += 22 * g2; base[..., 2] += 4 * g2
    arr = np.clip(base, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


_CARD_BG = None


def render_card(t):
    """Animated end card, t = local seconds (0..3.8)."""
    global _CARD_BG
    if _CARD_BG is None:
        _CARD_BG = _card_bg()
    img = _CARD_BG.copy()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # loop ring
    k = ease_out(t / 0.5)
    rx, ry = 342 * (0.86 + 0.14 * k), 204 * (0.86 + 0.14 * k)
    cx, cy = 540, 560 + int(8 * math.sin(t * 0.9))
    a_ring = int(200 * min(1.0, t / 0.3))
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=CYAN + (a_ring,), width=7)
    d.ellipse((cx - rx + 26, cy - ry + 16, cx + rx - 26, cy + ry - 16), outline=CYAN + (int(a_ring * 0.45),), width=4)
    # station dots + labels
    for name, ang in (("PLAN", -90), ("ACT", 180), ("OBSERVE", 90), ("REPEAT", 0)):
        a = math.radians(ang)
        sx, sy = cx + rx * math.cos(a), cy + ry * math.sin(a)
        near = 0.0
        th = (-90 + 260 * (t / 3.8)) % 360
        dth = abs(((th - ang + 180) % 360) - 180)
        near = math.exp(-(dth / 26.0) ** 2)
        col = CYAN if near > 0.5 else (150, 190, 205)
        r = 9 + 5 * near
        d.ellipse((sx - r - 6, sy - r - 6, sx + r + 6, sy + r + 6), fill=CYAN + (int(40 * near),))
        d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=col + (int(255 * min(1.0, t / 0.3)),))
        fnt = F("plex", 24)
        if name == "PLAN":
            lx, ly = sx - tw(name, fnt, 3) / 2, sy - 52
        elif name == "OBSERVE":
            lx, ly = sx - tw(name, fnt, 3) / 2, sy + 22
        elif name == "ACT":
            lx, ly = sx - tw(name, fnt, 3) - 24, sy - 14
        else:
            lx, ly = sx + 24, sy - 14
        draw_tracked(d, lx, ly, name, fnt, (215, 228, 238, int(230 * min(1.0, t / 0.3))), 3)
    # capsule
    th = math.radians(-90 + 260 * (t / 3.8))
    px, py = cx + rx * math.cos(th), cy + ry * math.sin(th)
    for rr, aa in ((34, 34), (22, 80), (13, 255)):
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=AMBER + (aa,))
    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(255, 240, 215, 255))
    img.paste(layer, (0, 0), layer)

    # kicker
    if t > 0.05:
        stamp_text(img, "HOW AI AGENTS ACTUALLY WORK", "plex", 30, 540, 268, DIM, tracking=6, alpha=min(1.0, (t - 0.05) / 0.25))
    if t > 0.18:
        kk = ease_out((t - 0.18) / 0.16)
        stamp_text(img, "PROMPT ENGINEERING", "anton", 92, 540, 880, WHITE, scale=1.0 + 0.16 * (1 - kk), alpha=min(1.0, (t - 0.18) / 0.08))
    if t > 0.34:
        kk = ease_out((t - 0.34) / 0.16)
        st = (ease_out((t - 0.52) / 0.24) if t > 0.52 else 0.0, RED)
        stamp_text(img, "IS DEAD.", "anton", 158, 540, 1030, AMBER, scale=1.0 + 0.18 * (1 - kk), alpha=min(1.0, (t - 0.34) / 0.08), strike=st)
    if t > 1.00:
        a = min(1.0, (t - 1.00) / 0.25)
        layer = Image.new("RGBA", (W, 12), (0, 0, 0, 0)); d2 = ImageDraw.Draw(layer)
        d2.rectangle((540 - 150 * ease_out((t - 1.0) / 0.3), 4, 540 + 150 * ease_out((t - 1.0) / 0.3), 8), fill=CYAN + (int(220 * a),))
        img.paste(layer, (0, 1146), layer)
    if t > 1.14:
        kk = ease_out((t - 1.14) / 0.16)
        stamp_text(img, "CONTEXT ENGINEERING", "anton", 82, 540, 1232, CYAN, scale=1.0 + 0.16 * (1 - kk), alpha=min(1.0, (t - 1.14) / 0.08))
    if t > 1.30:
        kk = ease_out((t - 1.30) / 0.16)
        stamp_text(img, "IS NEXT.", "anton", 158, 540, 1378, WHITE, scale=1.0 + 0.18 * (1 - kk), alpha=min(1.0, (t - 1.30) / 0.08))
    if t > 1.95:
        a = min(1.0, (t - 1.95) / 0.25)
        layer = Image.new("RGBA", (W, 80), (0, 0, 0, 0)); d2 = ImageDraw.Draw(layer)
        f = F("archivo", 44)
        draw_tracked(d2, 540, 14, "CAMERON ORR", f, WHITE + (int(255 * a),), 12, anchor_center=True)
        img.paste(layer, (0, 1565), layer)
    if t > 2.20:
        kk = ease_out((t - 2.20) / 0.22)
        pw, ph = 760, 96
        layer = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0)); d2 = ImageDraw.Draw(layer)
        d2.rounded_rectangle((20, 20, 20 + pw, 20 + ph), radius=48, fill=CYAN + (255,))
        f = F("archivo", 33)
        draw_tracked(d2, 20 + pw / 2, 20 + 27, "FOLLOW FOR MORE AI, MADE SIMPLE", f, INK + (255,), 1.5, anchor_center=True)
        sc = 0.88 + 0.12 * kk
        if abs(sc - 1.0) > 1e-3:
            layer = layer.resize((int(layer.width * sc), int(layer.height * sc)), Image.BILINEAR)
        img.paste(layer, (int(540 - layer.width / 2), int(1662 - layer.height / 2 + 50)), layer)
    # fade to black over the last 0.6 s
    if t > 3.2:
        f = max(0.0, 1.0 - (t - 3.2) / 0.6)
        img = ImageEnhance.Brightness(img).enhance(f)
    return img


# --------------------------------------------------------------------------- frame providers
ITEMS = []
MAP = [None] * N
for idx, (kind, start, dur, payload) in enumerate(EDL):
    f0 = int(round(start * FPS))
    f1 = int(round((start + dur) * FPS))
    for f in range(f0, min(f1, N)):
        MAP[f] = (idx, f - f0)
    ITEMS.append({"idx": idx, "kind": kind, "start": start, "dur": dur, "payload": payload, "frames": f1 - f0})

_VIG = None
_NOISE = None
_MASK_COOL = None
_SCRIM = None


def init_worker():
    global _VIG, _NOISE, _MASK_COOL, _SCRIM
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W / 2) / (W / 2); ny = (yy - H / 2) / (H / 2)
    r = np.sqrt(nx * nx * 0.82 + ny * ny * 0.80) / math.sqrt(1.62)
    v = 1.0 - 0.42 * np.clip((r - 0.46) / 0.74, 0, 1) ** 1.5
    vig = np.stack([v, v * 0.99, v * 0.975], axis=-1)
    _VIG = Image.fromarray(np.clip(vig * 255, 0, 255).astype(np.uint8), "RGB")
    rng = np.random.default_rng(77)
    tiles = []
    for i in range(8):
        n = rng.normal(0, 5.2, (H // 2, W // 2, 3)).astype(np.float32)
        n = np.repeat(np.repeat(n, 2, axis=0), 2, axis=1)
        t = np.clip(128 + n, 0, 255).astype(np.uint8)
        tiles.append(Image.fromarray(t, "RGB"))
    _NOISE = tiles
    _MASK_COOL = Image.new("RGB", (W, H), (236, 243, 252))
    ya = np.clip(1.0 - np.arange(H, dtype=np.float32) / 640.0, 0, 1) ** 1.5
    alpha = np.repeat((ya * 168).astype(np.uint8)[:, None], W, axis=1)
    sc = np.dstack([np.zeros((H, W, 3), dtype=np.uint8), alpha])
    _SCRIM = Image.fromarray(sc, "RGBA")


def bloom(img, strength=0.46, thresh=166):
    small = img.resize((270, 480), Image.BILINEAR)
    g = small.convert("L").point(lambda v: max(0, min(255, int((v - thresh) * 3.4))))
    blur = g.filter(ImageFilter.GaussianBlur(8))
    glow = Image.merge("RGB", (blur.point(lambda v: min(255, int(v * 0.80 * strength))),
                               blur.point(lambda v: min(255, int(v * 0.95 * strength))),
                               blur.point(lambda v: min(255, int(v * 1.0 * strength)))))
    glow = glow.resize((W, H), Image.BILINEAR)
    return ImageChops.screen(img, glow)


def load_3d(item, lf):
    key = item["payload"]
    n = item["frames"]
    lf = max(0, min(n - 1, lf))
    p = SEQ / key / f"{key}_{lf + 1:04d}.jpg"
    if not p.exists():
        cand = sorted((SEQ / key).glob("*.jpg"))
        p = cand[min(len(cand) - 1, lf)] if cand else None
    im = Image.open(p).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=72, threshold=2))
    im = bloom(im, 0.46, 164)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    return im


def load_real(item, lf):
    n = item["frames"]
    u = (lf / max(1, n - 1))
    d = REAL / str(item["idx"])
    cand = sorted(d.glob("f_*.jpg"))
    lf = max(0, min(len(cand) - 1, lf))
    im = Image.open(cand[lf]).convert("RGB")
    # Ken Burns: alternate push-in / pull-out and a gentle lateral drift
    push = 1.0 if item["idx"] % 2 == 0 else -1.0
    z = 1.045 + 0.055 * (u if push > 0 else 1 - u) + 0.012 * math.sin(u * math.pi)
    cw, ch = 540 / z, 960 / z
    px = 22 * math.sin((item["idx"] * 1.7) % 3.0) * (u - 0.5)
    py = 12 * math.cos((item["idx"] * 0.9) % 2.4) * (u - 0.5)
    cx, cy = 270 + px, 480 + py
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    im = im.resize((W, H), Image.Resampling.LANCZOS, box=box)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
    im = ImageChops.multiply(im, _MASK_COOL)
    im = bloom(im, 0.34, 178)
    im = ImageEnhance.Color(im).enhance(1.04)
    im = ImageEnhance.Contrast(im).enhance(1.09)
    return im


def frame_at(f):
    t = f / FPS
    idx, lf = MAP[f]
    item = ITEMS[idx]
    if item["kind"] == "card":
        img = render_card(lf / FPS)
    else:
        img = load_3d(item, lf) if item["kind"] == "3d" else load_real(item, lf)
        img = ImageChops.multiply(img, _VIG)
        img = draw_flash(img, t)
        img = draw_title(img, t)
        img = draw_chips(img, t)
        img = draw_list(img, t, FAIL_ITEMS, *FAIL_T, "fail")
        img = draw_list(img, t, FIX_ITEMS, *FIX_T, "fix")
        img = draw_captions(img, t)
    img = ImageChops.add(img, _NOISE[(f * 5 + 3) % 8], 1.0, -128)
    return img


def render_jpeg(f):
    img = frame_at(f)
    bio = io.BytesIO()
    img.save(bio, "JPEG", quality=95, subsampling=1)
    return bio.getvalue()


def render_raw(f):
    return frame_at(f).tobytes()


# --------------------------------------------------------------------------- srt
def write_srt(path):
    vt = json.loads((ROOT / "audio" / "vo_timing.json").read_text())
    lines = [(k, t) for k, t in LINES]
    out = []
    idx = 1
    for i, (k, text) in enumerate(lines):
        s = VO_START[k]
        e = s + vt["lines"][k]["dur"]
        if i + 1 < len(lines):
            e = min(e + 0.18, VO_START[lines[i + 1][0]] - 0.06)
        else:
            e = e + 0.2

        def ts(x):
            ms = int(round(x * 1000))
            h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

        out.append(f"{idx}\n{ts(s)} --> {ts(e)}\n{text}\n")
        idx += 1
    Path(path).write_text("\n".join(out), encoding="utf-8")
    print("wrote", path, "cues", idx - 1)


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="video", choices=["video", "grab", "srt", "frames"])
    ap.add_argument("--out", default=str(ROOT / "how-ai-agents-work_1080x1920_master.mp4"))
    ap.add_argument("--outdir", default="/tmp/aifilm/grabs")
    ap.add_argument("--times", default="")
    ap.add_argument("--frames", default="")
    ap.add_argument("--crf", type=int, default=21)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--maxrate", default="8M")
    ap.add_argument("--bufsize", default="16M")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--audio", default=str(AUDIO))
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=N)
    a = ap.parse_args()

    if a.mode == "srt":
        write_srt(a.out)
        return
    if a.mode == "grab":
        os.makedirs(a.outdir, exist_ok=True)
        times = [float(x) for x in a.times.split(",") if x.strip()] if a.times else [i * 2.0 for i in range(int(DUR / 2))]
        with Pool(max(1, min(a.workers, len(times))), initializer=init_worker) as pool:
            imgs = pool.map(frame_at, [int(round(t * FPS)) for t in times])
        paths = []
        for t, im in zip(times, imgs):
            p = Path(a.outdir) / f"grab_{t:06.2f}.jpg"
            im.save(p, quality=93)
            paths.append(str(p))
        json.dump(paths, open(Path(a.outdir) / "grabs.json", "w"))
        print("grabbed", len(paths), "frames ->", a.outdir)
        return
    if a.mode == "frames":
        os.makedirs(a.outdir, exist_ok=True)
        f0, f1 = (int(x) for x in a.frames.split(":"))
        out = subprocess.Popen([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(Path(a.outdir) / "part.mp4")], stdin=subprocess.PIPE)
        with Pool(a.workers, initializer=init_worker) as pool:
            for buf in pool.imap(render_raw, range(f0, f1), chunksize=4):
                out.stdin.write(buf)
        out.stdin.close(); out.wait()
        print("frames", f0, f1, "rc", out.returncode)
        return

    t0 = time.time()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if not a.no_audio:
        cmd += ["-i", a.audio]
    cmd += ["-c:v", "libx264", "-preset", a.preset, "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
            "-maxrate", a.maxrate, "-bufsize", a.bufsize,
           "-x264-params", "keyint=60:min-keyint=30:bframes=2:rc-lookahead=40",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    if not a.no_audio:
        cmd += ["-c:a", "aac", "-b:a", "320k", "-ar", "48000"]
    cmd += ["-movflags", "+faststart", "-t", f"{DUR:.3f}", a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    done = 0
    with Pool(a.workers, initializer=init_worker) as pool:
        for buf in pool.imap(render_raw, range(a.start, a.end), chunksize=4):
            ff.stdin.write(buf)
            done += 1
            if done % 150 == 0:
                el = time.time() - t0
                print(f"[compose] {done}/{a.end - a.start} frames, {el:.0f}s, {done / el:.1f} fps", flush=True)
    ff.stdin.close()
    rc = ff.wait()
    print("encode rc", rc, "frames", done, "in", round(time.time() - t0, 1), "s ->", a.out)


if __name__ == "__main__":
    main()
