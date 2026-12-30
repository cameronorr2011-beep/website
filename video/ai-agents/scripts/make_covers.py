#!/usr/bin/env python3
"""Build the four cover stills (three 9:16 + one 16:9) from Cycles still renders.

Inputs (rendered with agent_scene.py --mode still into /tmp/aifilm/covers/):
  base_01.png  D8b core hero   720x1280
  base_02.png  D5b overflow    720x1280
  base_03.png  D6b loop capsule 720x1280
  base_16x9.png D8 wide        1280x720
Outputs: video/ai-agents/covers/cover_01_core.jpg, cover_02_overflow.jpg, cover_03_loop.jpg, cover_16x9.jpg
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compose as C

ROOT = HERE.parent
SRC = Path("/tmp/aifilm/covers")
OUT = ROOT / "covers"
W, H = 1080, 1920


def scrim(w, h, top=0, bottom=0, left=0):
    import numpy as np
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    a = np.zeros((h, w), dtype=np.float32)
    if top:
        a = np.maximum(a, top * np.clip(1.0 - yy / (h * 0.42), 0, 1) ** 1.4)
    if bottom:
        a = np.maximum(a, bottom * np.clip((yy - h * 0.58) / (h * 0.42), 0, 1) ** 1.3)
    if left:
        a = np.maximum(a, left * np.clip(1.0 - xx / (w * 0.62), 0, 1) ** 1.3)
    rgba = np.dstack([np.zeros((h, w, 3), dtype=np.uint8), np.broadcast_to((a * 255).astype(np.uint8), (h, w))]).copy()
    return Image.fromarray(rgba, "RGBA")


def base_image(name, w, h, bloom_s=0.46, thresh=164):
    im = Image.open(SRC / name).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    if (w, h) == (W, H):
        im = C.bloom(im, bloom_s, thresh)
        im = ImageEnhance.Color(im).enhance(1.10)
        im = ImageEnhance.Contrast(im).enhance(1.05)
        im = ImageChops.multiply(im, C._VIG)
    else:
        # 16:9: simple bloom
        small = im.resize((480, 270), Image.BILINEAR)
        g = small.convert("L").point(lambda v: max(0, min(255, int((v - thresh) * 3.2))))
        b = g.filter(ImageFilter.GaussianBlur(7)).resize((w, h), Image.BILINEAR)
        glow = Image.merge("RGB", (b.point(lambda v: int(v * 0.36)), b.point(lambda v: int(v * 0.43)), b.point(lambda v: int(v * 0.46))))
        im = ImageChops.screen(im, glow)
        im = ImageEnhance.Color(im).enhance(1.10)
        im = ImageEnhance.Contrast(im).enhance(1.06)
    return im


def grain(im, seed=1):
    rng = C.np.random.default_rng(seed)
    n = rng.normal(0, 4.5, (im.height // 2, im.width // 2, 3)).astype(C.np.float32)
    n = C.np.repeat(C.np.repeat(n, 2, axis=0), 2, axis=1)[: im.height, : im.width]
    t = Image.fromarray(C.np.clip(128 + n, 0, 255).astype(C.np.uint8), "RGB")
    return ImageChops.add(im, t, 1.0, -128)


def plate(im, cx, cy, w, h, alpha=0.80, r=16):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), radius=r, fill=(6, 8, 12, int(255 * alpha)))
    im.paste(ov, (0, 0), ov)


def cover_01():
    im = base_image("base_01.png", W, H)
    s1 = scrim(W, H, top=0.90, bottom=0.88); im.paste(s1, (0, 0), s1)
    plate(im, 540, 128, 700, 60, 0.82)
    C.stamp_text(im, "HOW AI AGENTS ACTUALLY WORK", "plex", 32, 540, 128, C.WHITE, tracking=6)
    C.stamp_text(im, "PROMPT ENGINEERING", "anton", 100, 540, 250, C.WHITE)
    C.stamp_text(im, "IS DEAD.", "anton", 172, 540, 438, C.AMBER, strike=(1.0, C.RED))
    C.stamp_text(im, "CONTEXT ENGINEERING", "anton", 92, 540, 1500, C.CYAN)
    C.stamp_text(im, "IS NEXT.", "anton", 148, 540, 1668, C.WHITE)
    C.stamp_text(im, "CAMERON ORR", "archivo", 34, 540, 1832, C.WHITE, tracking=10)
    grain(im, 1).save(OUT / "cover_01_core.jpg", quality=95, subsampling=1)


def cover_02():
    im = base_image("base_02.png", W, H)
    s1 = scrim(W, H, top=0.86, bottom=0.90); im.paste(s1, (0, 0), s1)
    C.stamp_text(im, "CONTEXT ENGINEERING", "plex", 34, 540, 126, C.CYAN, tracking=6)
    C.stamp_text(im, "THE CONTEXT", "anton", 116, 540, 252, C.WHITE)
    C.stamp_text(im, "WINDOW IS FULL.", "anton", 128, 540, 420, C.RED)
    C.stamp_text(im, "How AI agents actually work", "anton", 66, 540, 1668, C.WHITE)
    plate(im, 540, 1744, 760, 48, 0.86)
    C.stamp_text(im, "OVERFLOW  •  STALE MEMORY  •  THE LOOP", "plex", 26, 540, 1744, C.AMBER, tracking=3)
    C.stamp_text(im, "CAMERON ORR", "archivo", 32, 540, 1830, C.WHITE, tracking=10)
    grain(im, 2).save(OUT / "cover_02_overflow.jpg", quality=95, subsampling=1)


def cover_03():
    im = base_image("base_03.png", W, H)
    s1 = scrim(W, H, top=0.90, bottom=0.88); im.paste(s1, (0, 0), s1)
    plate(im, 540, 124, 470, 62, 0.82)
    C.stamp_text(im, "THE AGENT LOOP", "plex", 36, 540, 124, C.WHITE, tracking=8)
    C.stamp_text(im, "PLAN. ACT.", "anton", 160, 540, 262, C.WHITE)
    C.stamp_text(im, "OBSERVE. REPEAT.", "anton", 128, 540, 432, C.CYAN)
    C.stamp_text(im, "How AI agents actually work", "anton", 66, 540, 1640, C.WHITE)
    C.stamp_text(im, "TOOLS  •  MEMORY  •  THE LOOP", "plex", 30, 540, 1724, C.AMBER, tracking=4)
    C.stamp_text(im, "CAMERON ORR", "archivo", 32, 540, 1822, C.WHITE, tracking=10)
    grain(im, 3).save(OUT / "cover_03_loop.jpg", quality=95, subsampling=1)


def cover_16x9():
    w, h = 1920, 1080
    im = base_image("base_16x9.png", w, h)
    s = scrim(w, h, left=0.86, top=0.30); im.paste(s, (0, 0), s)
    C.stamp_text(im, "HOW AI AGENTS ACTUALLY WORK", "plex", 28, 560, 190, C.DIM, tracking=6)
    C.stamp_text(im, "PROMPT ENGINEERING", "anton", 112, 560, 322, C.WHITE)
    C.stamp_text(im, "IS DEAD.", "anton", 176, 560, 520, C.AMBER, strike=(1.0, C.RED))
    C.stamp_text(im, "CONTEXT ENGINEERING", "anton", 92, 520, 742, C.CYAN)
    C.stamp_text(im, "IS NEXT.", "anton", 128, 420, 888, C.WHITE)
    C.stamp_text(im, "CAMERON ORR", "archivo", 30, 260, 1010, C.WHITE, tracking=8)
    im.save(OUT / "cover_16x9.jpg", quality=95, subsampling=1)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    C.init_worker()
    cover_01(); cover_02(); cover_03(); cover_16x9()
    for n in ("cover_01_core.jpg", "cover_02_overflow.jpg", "cover_03_loop.jpg", "cover_16x9.jpg"):
        im = Image.open(OUT / n)
        print(n, im.size)


if __name__ == "__main__":
    main()
