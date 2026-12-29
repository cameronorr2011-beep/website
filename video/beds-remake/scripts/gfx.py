#!/usr/bin/env python3
"""Typography and graphic overlays for "What Bed Are You Sleeping In?" (remake).

Everything is drawn with Pillow on a 1080x1920 RGBA layer per frame:
  - top micro-title and a gold progress line
  - opening hook statement, then the film title
  - per-shot label block (BED N° 06 / The Cliff / micro tags)
  - word-synced captions with the spoken word highlighted
  - closing question, gold COMMENT pill, numbered answer list and follow line
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import DUR, SHOTS, VO_START, W, H, all_words, line_words

FONTS = HERE.parent / "fonts"

INK = (26, 19, 14)
CREAM = (247, 240, 229)
GOLD = (236, 186, 118)
WHITE = (255, 255, 255)

FILES = {
    "serif": "InstrumentSerif-Regular.ttf",
    "serif_i": "InstrumentSerif-Italic.ttf",
    "sans": "Archivo-SemiBold.ttf",
    "sans_b": "Archivo-Bold.ttf",
    "sans_blk": "Archivo-Black.ttf",
    "cond": "BarlowCondensed-Medium.ttf",
    "cond_b": "BarlowCondensed-Bold.ttf",
    "cond_blk": "BarlowCondensed-Black.ttf",
    "mono": "IBMPlexMono-Medium.ttf",
}

_fonts: dict = {}


def font(name: str, size: int):
    key = (name, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(str(FONTS / FILES[name]), size)
    return _fonts[key]


def tw(text: str, f, tracking: float = 0.0) -> float:
    if not text:
        return 0.0
    return sum(f.getlength(ch) for ch in text) + tracking * (len(text) - 1)


def draw_track(d, x, y, text, f, fill, tracking=0.0, anchor="l"):
    w = tw(text, f, tracking)
    if anchor == "c":
        x -= w / 2.0
    elif anchor == "r":
        x -= w
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking
    return w


def with_alpha(c, a):
    return (c[0], c[1], c[2], int(max(0, min(255, a))))


def smoothstep(a, b, x):
    if a == b:
        return 0.0 if x < a else 1.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# --------------------------------------------------------------------------- static scrims
def _vertical_scrim(top_a: float, bot_a: float, y0: float, y1: float) -> Image.Image:
    """Black alpha gradient in [y0, y1] (px), soft both ends."""
    g = Image.new("L", (1, H), 0)
    px = g.load()
    for y in range(H):
        if y < y0 or y > y1:
            a = 0.0
        else:
            u = (y - y0) / (y1 - y0)
            a = top_a + (bot_a - top_a) * (u ** 1.5)
        px[0, y] = int(255 * a)
    g = g.resize((W, H))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.putalpha(g)
    return im


def _make_scrim_bottom() -> Image.Image:
    """Left-weighted gradient from mid-frame down: keeps labels and captions legible on bright linen."""
    def _ss(a, b, v):
        u = np.clip((v - a) / (b - a), 0.0, 1.0)
        return u * u * (3 - 2 * u)
    ys = np.arange(H, dtype=np.float32) / H
    xs = np.arange(W, dtype=np.float32) / W
    ay = 0.46 * _ss(0.44, 0.68, ys) + 0.22 * _ss(0.70, 1.0, ys)
    fx = 1.0 - 0.28 * _ss(0.28, 0.92, xs)
    a = np.clip(ay[:, None] * fx[None, :], 0.0, 0.70)
    g = Image.fromarray((a * 255).astype(np.uint8), "L")
    im = Image.new("RGBA", (W, H), (4, 3, 3, 0))
    im.putalpha(g)
    return im


_SCRIM_BOTTOM = _make_scrim_bottom()
_SCRIM_TOP = _vertical_scrim(0.42, 0.0, 0, 300)


def _make_close_dim() -> Image.Image:
    im = Image.new("RGBA", (W, H), (8, 6, 5, 0))
    px = im.load()
    for y in range(H):
        for x in range(0, W, 4):
            nx = (x - W / 2) / (W / 2)
            ny = (y - H * 0.45) / (H * 0.55)
            r = math.sqrt(nx * nx * 0.9 + ny * ny * 0.7)
            a = 0.38 + 0.30 * smoothstep(0.25, 1.15, r) + 0.10 * smoothstep(0.35, 1.0, y / H)
            c = (8, 6, 5, int(255 * min(0.82, a)))
            for dx in range(4):
                if x + dx < W:
                    px[x + dx, y] = c
    return im.filter(ImageFilter.GaussianBlur(6))


_CLOSE_DIM = _make_close_dim()


# --------------------------------------------------------------------------- captions
CHUNK_TEXT = {
    "cliff1": ["Bed number six:", "the cliff.", "Waves below.", "First light", "on your face."],
    "cliff2": ["You wake before", "your alarm.", "The horizon is", "already awake."],
    "rain1": ["Number five:", "the glass room.", "Let it pour."],
    "rain2": ["You are warm.", "You are dry.", "And the storm is", "right outside."],
    "aurora1": ["Number four:", "the forest.", "Snow falls soft.", "No sound."],
    "aurora2": ["Just green light,", "moving across", "the sky,", "above the pines."],
    "neon1": ["Number three:", "the rooftop.", "A city that", "never switches off."],
    "neon2": ["You sleep above", "all of it."],
    "desert1": ["Number two:", "the desert.", "No walls.", "No noise."],
    "desert2": ["Just still, warm air,", "and more stars", "than you knew existed."],
    "lagoon1": ["Number one:", "the lagoon.", "Turquoise water", "under the floorboards."],
    "lagoon2": ["Time slows down,", "to the speed of", "one small wave."],
    "home1": ["But here is the truth.", "You do not need", "a cliff,", "or an aurora."],
    "home2": ["You need the bed", "that makes you", "want tomorrow."],
    "home3": ["It decides", "how you wake up."],
}


def _chunks():
    """Caption chunks: hand-broken phrases, each word timed from the aligned voice track."""
    out = []
    for key in VO_START:
        if key not in CHUNK_TEXT:
            continue
        ws = line_words(key)
        k = 0
        for phrase in CHUNK_TEXT[key]:
            pw = phrase.split()
            chunk = []
            for w in pw:
                sw, s, e = ws[k]
                k += 1
                chunk.append((sw, s, e))
            out.append(chunk)
        assert k == len(ws), (key, k, len(ws))
    return out


_CAP_CHUNKS = _chunks()


def _caption_layer(t: float, img: Image.Image, d: ImageDraw.ImageDraw):
    chunk = None
    idx = -1
    for ch in _CAP_CHUNKS:
        if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.16:
            chunk = ch
            break
    if chunk is None:
        return
    t_in = chunk[0][1]
    a_in = smoothstep(0.0, 0.12, t - t_in + 0.05)
    rise = (1 - a_in) * 14
    f = font("sans", 50)
    tracking = 2.4
    space = f.getlength(" ") + tracking
    words = [w for w, _, _ in chunk]
    widths = [tw(w.upper(), f, tracking) for w in words]
    total = sum(widths) + space * (len(words) - 1)
    x = W / 2 - total / 2
    y = 1590 + rise
    # active word index
    active = 0
    for i, (w, s, e) in enumerate(chunk):
        if t >= s - 0.02:
            active = i
    # soft shadow
    for i, w in enumerate(words):
        txt = w.upper()
        draw_track(d, x + 2, y + 4, txt, f, (0, 0, 0, int(150 * a_in)), tracking)
        draw_track(d, x + 1, y + 2, txt, f, (0, 0, 0, int(90 * a_in)), tracking)
        x += widths[i] + space
    x = W / 2 - total / 2
    for i, w in enumerate(words):
        txt = w.upper()
        if i == active and t >= chunk[i][1] - 0.02:
            col = with_alpha(GOLD, 255 * a_in)
        elif i < active:
            col = with_alpha(WHITE, 248 * a_in)
        else:
            col = with_alpha(WHITE, 150 * a_in)
        draw_track(d, x, y, txt, f, col, tracking)
        x += widths[i] + space


# --------------------------------------------------------------------------- shot labels
SHOT_INFO = {s[0]: s for s in SHOTS}


def _label_block(t: float, key: str, img: Image.Image, d: ImageDraw.ImageDraw):
    sh = SHOT_INFO[key]
    _, a, b, num, title, tags = sh
    if key == "cliff":
        t0 = 6.35
    else:
        t0 = a + 0.22
    if t < t0 or t > b + 0.05:
        return
    out = smoothstep(b - 0.05, b - 0.30, t)
    p_over = ease_out((t - t0) / 0.45)
    p_title = ease_out((t - t0 - 0.10) / 0.55)
    p_tags = ease_out((t - t0 - 0.24) / 0.55)
    if p_title <= 0:
        return
    vis = min(1.0, out)
    x0 = 74
    # gold rule that grows
    rw = 96 * p_over
    d.rectangle([x0, 1064, x0 + rw, 1064 + 4], fill=with_alpha(GOLD, 235 * vis * p_over))
    # overline
    f_over = font("cond_b", 44)
    draw_track(d, x0 + 1, 1086 + (1 - p_over) * 18, f"BED N° {num}", f_over, with_alpha(GOLD, 245 * vis * p_over), 9.0)
    # title (Instrument Serif Italic), shadow first
    f_title = font("serif_i", 176)
    ty = 1134 + (1 - p_title) * 26
    title_main, _, title_tail = title.partition(" ")
    # draw title as a single tracked string (italic serif has natural kerning)
    wtitle = tw(title, f_title, 0)
    # keep "Your Own Bed" on one line; "The Glass Room" one line at 176 fits (~1050? measure)
    if wtitle > W - 2 * x0:
        f_title = font("serif_i", int(176 * (W - 2 * x0) / wtitle))
        wtitle = tw(title, f_title, 0)
    for (ox, oy, al) in ((3, 6, 150), (1, 3, 110)):
        d.text((x0 + ox, ty + oy), title, font=f_title, fill=(0, 0, 0, int(al * vis * p_title)))
    d.text((x0, ty), title, font=f_title, fill=with_alpha(CREAM, 252 * vis * p_title))
    # tags micro line
    f_tags = font("cond", 37)
    draw_track(d, x0 + 2, ty + 222 + (1 - p_tags) * 16, tags, f_tags, with_alpha(WHITE, 225 * vis * p_tags), 5.5)


# --------------------------------------------------------------------------- opening
_HOOK_LINES = [["YOU", "HAVE"], ["NEVER", "SLEPT"], ["IN", "A", "BED"], ["LIKE", "THIS."]]


def _hook_layer(t: float, img: Image.Image, d: ImageDraw.ImageDraw):
    if t < 0.10 or t > 3.05:
        return
    out = 1.0 - smoothstep(2.86, 3.05, t)
    ws = line_words("hook")
    times = [(s, e) for _, s, e in ws]
    f = font("sans_blk", 108)
    tracking = 2.0
    line_h = 122
    y0 = 150
    k = 0
    for li, line in enumerate(_HOOK_LINES):
        texts = line
        space = f.getlength(" ") + tracking
        widths = [tw(wd, f, tracking) for wd in texts]
        total = sum(widths) + space * (len(texts) - 1)
        x = W / 2 - total / 2
        for wi, wd in enumerate(texts):
            if k < len(times):
                s = times[k][0]
            else:
                s = 99
            p = ease_out((t - s + 0.02) / 0.16)
            if p > 0:
                a = p * out
                rise = (1 - p) * 22
                draw_track(d, x + 3, y0 + li * line_h + 6 + rise, wd, f, (0, 0, 0, int(110 * a)), tracking)
                draw_track(d, x, y0 + li * line_h + rise, wd, f, with_alpha(INK, 255 * a), tracking)
            x += widths[wi] + space
            k += 1
    # gold underline grows after the last word lands
    t_last = times[-1][0] if times else 2.2
    p_rule = ease_io((t - t_last - 0.05) / 0.45)
    if p_rule > 0:
        w_r = 110 * p_rule
        d.rectangle([W / 2 - w_r, y0 + 4 * line_h + 6, W / 2 + w_r, y0 + 4 * line_h + 10], fill=with_alpha(GOLD, 235 * out * p_rule))


def _title_layer(t: float, img: Image.Image, d: ImageDraw.ImageDraw):
    if t < 2.95 or t > 6.35:
        return
    a_in = ease_out((t - 2.95) / 0.42)
    a_out = 1.0 - smoothstep(5.95, 6.32, t)
    a = a_in * a_out
    if a <= 0.01:
        return
    rise = (1 - a_in) * 26
    f1 = font("serif", 158)
    f2 = font("serif_i", 170)
    l1, l2 = "What Bed Are", "You Sleeping In?"
    y1, y2 = 200 + rise, 352 + rise
    for txt, f, y in ((l1, f1, y1), (l2, f2, y2)):
        w = tw(txt, f)
        x = W / 2 - w / 2
        for (ox, oy, al) in ((3, 6, 110), (1, 3, 80)):
            d.text((x + ox, y + oy), txt, font=f, fill=(0, 0, 0, int(al * a)))
        d.text((x, y), txt, font=f, fill=with_alpha(INK, 255 * a))
    # rule + micro line
    rw = 120 * a_in
    d.rectangle([W / 2 - rw, 168 + rise, W / 2 + rw, 171 + rise], fill=with_alpha(GOLD, 240 * a))
    f_m = font("cond_b", 36)
    # letter-spaced micro line
    micro = "A SHORT FILM IN SEVEN BEDS"
    wm = tw(micro, f_m, 11.0)
    draw_track(d, W / 2 - wm / 2, 588 + rise, micro, f_m, with_alpha(INK, 215 * a), 11.0)


# --------------------------------------------------------------------------- closing
_OPTIONS = [
    ("01", "Lagoon", 62.05),
    ("02", "Desert", 62.77),
    ("03", "Rooftop", 63.55),
    ("04", "Forest", 64.51),
    ("05", "Glass room", 65.43),
    ("06", "Cliff", 66.78),
    ("07", "Your own", 67.28),
]


def _closing_layer(t: float, img: Image.Image, d: ImageDraw.ImageDraw):
    if t < 58.45:
        return
    t_close = 58.75
    # --- question: big two-line serif, then shrinks up when the list starts
    shrink = ease_io((t - 62.0) / 0.55)
    a_q = ease_out((t - t_close) / 0.45)
    if a_q > 0:
        size1 = 150 + (258 - 150) * 0  # keep it simple: fixed sizes, lerp scale by choosing two layouts
        f1 = font("serif", int(round(134 * (1 - 0.36 * shrink))))
        f2 = font("serif_i", int(round(146 * (1 - 0.36 * shrink))))
        y1 = 196 + (1 - a_q) * 26
        y2 = y1 + int(round(132 * (1 - 0.36 * shrink)))
        w1 = tw("So, what bed", f1)
        w2 = tw("are you sleeping in?", f2)
        for txt, f, y, w in (("So, what bed", f1, y1, w1), ("are you sleeping in?", f2, y2, w2)):
            x = W / 2 - w / 2
            d.text((x + 3, y + 7), txt, font=f, fill=(0, 0, 0, int(150 * a_q)))
            d.text((x, y), txt, font=f, fill=with_alpha(WHITE, 252 * a_q))

    # --- pill COMMENT YOUR NUMBER
    a_p = ease_out((t - 60.62) / 0.30) * (1.0 - smoothstep(63.7, 64.2, t))
    if a_p > 0:
        f_p = font("sans_b", 42)
        txt = "COMMENT YOUR NUMBER"
        w = tw(txt, f_p, 5.0)
        pad_x, ph = 44, 86
        pw = w + 2 * pad_x
        px0 = W / 2 - pw / 2
        py0 = 618 + (1 - a_p) * 16
        d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph / 2, fill=with_alpha(GOLD, 245 * a_p))
        draw_track(d, W / 2 - w / 2, py0 + 20, txt, f_p, with_alpha(INK, 255 * a_p), 5.0)

    # --- numbered options
    if t >= 61.95:
        for i, (num, name, ts) in enumerate(_OPTIONS):
            p = ease_out((t - ts + 0.03) / 0.30)
            if p <= 0:
                continue
            y = 800 + i * 112 + (1 - p) * 26
            last = i == len(_OPTIONS) - 1
            f_n = font("serif_i", 78)
            f_name = font("sans_b", 62)
            col_n = GOLD if not last else (255, 214, 150)
            col_t = WHITE if not last else (255, 226, 176)
            # number right aligned near centre, name left aligned
            nx = W / 2 - 58
            tx = W / 2 - 8
            d.text((nx - tw(num, f_n) + 3, y + 7), num, font=f_n, fill=(0, 0, 0, int(150 * p)))
            d.text((nx - tw(num, f_n), y), num, font=f_n, fill=with_alpha(col_n, 250 * p))
            draw_track(d, tx + 2, y + 17, name.upper(), f_name, (0, 0, 0, int(150 * p)), 3.0)
            draw_track(d, tx, y + 12, name.upper(), f_name, with_alpha(col_t, 250 * p), 3.0)
            # hairline
            ly = y + 100
            d.rectangle([W / 2 - 300, ly, W / 2 + 300, ly + 1], fill=with_alpha(WHITE, 46 * p))

    # --- follow line
    a_f = ease_out((t - 67.45) / 0.45)
    if a_f > 0:
        f_f = font("cond_b", 40)
        line = "FOLLOW FOR MORE"
        w = tw(line, f_f, 11.0)
        yy = 1660 + (1 - a_f) * 14
        draw_track(d, W / 2 - w / 2 + 1, yy + 3, line, f_f, (0, 0, 0, int(150 * a_f)), 11.0)
        draw_track(d, W / 2 - w / 2, yy, line, f_f, with_alpha(WHITE, 240 * a_f), 11.0)
        rw = 44 * a_f
        d.rectangle([W / 2 - rw, yy + 62, W / 2 + rw, yy + 64], fill=with_alpha(GOLD, 230 * a_f))


# --------------------------------------------------------------------------- top bar
def _top_bar(t: float, img: Image.Image, d: ImageDraw.ImageDraw):
    if t < 2.95:
        return
    a = ease_out((t - 2.95) / 0.5)
    if a <= 0:
        return
    f_m = font("cond", 30)
    draw_track(d, 64, 56, "WHAT BED ARE YOU SLEEPING IN?", f_m, with_alpha(CREAM, 205 * a), 6.0)
    # shot counter
    cur = None
    for sh in SHOTS:
        if sh[1] <= t < sh[2]:
            cur = sh
    if cur is not None and cur[0] != "close":
        num = cur[3]
        txt = f"{num} / 07"
    elif cur is not None:
        txt = "THE QUESTION"
    else:
        txt = ""
    if txt:
        f_n = font("mono", 27)
        draw_track(d, W - 64, 58, txt, f_n, with_alpha(CREAM, 200 * a), 1.5, anchor="r")
    # progress line
    x0, x1, y = 64, W - 64, 102
    d.rectangle([x0, y, x1, y + 2], fill=with_alpha(CREAM, 60 * a))
    p = min(1.0, max(0.0, t / DUR))
    d.rectangle([x0, y, x0 + (x1 - x0) * p, y + 2], fill=with_alpha(GOLD, 235 * a))


# --------------------------------------------------------------------------- main overlay
def overlay(t: float, close_dim: bool = True) -> Image.Image:
    """Return the RGBA overlay for global time t (seconds)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    closing = t >= 58.45
    if closing and close_dim:
        img = _CLOSE_DIM.copy()
    else:
        # bottom scrim for captions and label, top scrim for the micro-title
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        img.alpha_composite(_SCRIM_BOTTOM)
        if t >= 2.95:
            img.alpha_composite(_SCRIM_TOP)
    d = ImageDraw.Draw(img)
    _top_bar(t, img, d)
    if t < 3.05:
        _hook_layer(t, img, d)
    elif t < 6.4:
        _title_layer(t, img, d)
    if not closing:
        for sh in SHOTS:
            if sh[1] <= t < sh[2] and sh[0] != "close":
                _label_block(t, sh[0], img, d)
        _caption_layer(t, img, d)
    else:
        _closing_layer(t, img, d)
    return img


if __name__ == "__main__":
    # quick look at a few overlay states over a flat mid-grey
    import time as _t
    for tt in (1.2, 2.6, 4.5, 8.5, 16.0, 44.0, 55.0, 61.0, 65.0, 68.0):
        bg = Image.new("RGBA", (W, H), (120, 110, 100, 255))
        t0 = _t.time()
        ov = overlay(tt)
        out = Image.alpha_composite(bg, ov).convert("RGB").resize((270, 480))
        out.save(f"/tmp/beds/ov_{tt:05.2f}.jpg", quality=85)
        print(tt, "overlay ms", int((_t.time() - t0) * 1000))
