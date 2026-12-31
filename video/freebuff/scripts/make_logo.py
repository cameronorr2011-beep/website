#!/usr/bin/env python3
"""Render the real Freebuff wordmark SVG (from freebuff.com) to transparent PNGs in brand colours."""
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
svg = (ROOT / "shots/raw/freebuff-logo.svg").read_text(encoding="utf-8")
m = re.search(r"<svg[^>]*viewBox=\"([^\"]+)\"[^>]*>(.*)</svg>", svg, re.S)
vb, body = m.group(1), m.group(2)
out = ROOT / "assets"
out.mkdir(exist_ok=True)
colors = {"white": "#FFFFFF", "ink": "#0B100D", "green": "#5FA052", "deep": "#204F00", "lime": "#7CFF3F", "cream": "#F8FAF6", "gold": "#F2B45C"}
W, Hh = 1751, 478  # 4x of 437.75 x 119.5
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": W, "height": Hh}, device_scale_factor=1)
    for name, col in colors.items():
        html = f"""<html><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" style="display:block;width:{W}px;height:{Hh}px" fill="{col}">{body}</svg></body></html>"""
        pg.set_content(html)
        pg.screenshot(path=str(out / f"wordmark_{name}.png"), omit_background=True)
        print("logo", name)
    b.close()
