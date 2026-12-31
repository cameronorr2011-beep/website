#!/usr/bin/env python3
"""Crop the real Freebuff UI panels out of the full-page captures taken 29 Dec 2026."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "shots" / "raw"
OUT = ROOT / "shots" / "ui"
OUT.mkdir(parents=True, exist_ok=True)

CROPS = {
    # name: (source, (x0, y0, x1, y1))
    "buffy_app":   ("desktop-buffy-full.png", (140, 720, 1940, 1800)),
    "buffy_sched": ("desktop-buffy-full.png", (140, 3540, 1940, 4500)),
    "buffy_phone": ("desktop-buffy-full.png", (1560, 6740, 2330, 7900)),
    "code_app":    ("desktop-code-full.png",  (319, 780, 2588, 1805)),
    "code_browser": ("desktop-code-full.png", (144, 4050, 1988, 5120)),
    "home_buffy":  ("desktop-home-full.png",  (144, 845, 935, 1360)),
    "home_code":   ("desktop-home-full.png",  (970, 845, 1770, 1360)),
    "home_chat":   ("desktop-home-full.png",  (1815, 845, 2620, 1360)),
    "home_chat_app": ("desktop-home-full.png", (144, 6450, 1940, 7150)),
    "free_ad":     ("desktop-free-full.png",  (1280, 1020, 2600, 1700)),
    "free_phone":  ("desktop-free-full.png",  (1470, 2360, 2010, 3520)),
    "chat_window": ("desktop-chat-full.png",  (300, 2840, 2595, 3940)),
    "chat_docs":   ("desktop-chat-full.png",  (300, 1090, 2600, 1560)),
}

if __name__ == "__main__":
    for name, (src, box) in CROPS.items():
        im = Image.open(RAW / src).convert("RGB")
        c = im.crop(box)
        c.save(OUT / f"{name}.png")
        print(f"{name:14s} {c.size} from {src} {box}")
    # contact sheet
    thumbs = []
    for name in CROPS:
        im = Image.open(OUT / f"{name}.png").convert("RGB")
        w = 420
        im = im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)
        thumbs.append((name, im))
    cols = 4
    cw = 430
    rows = (len(thumbs) + cols - 1) // cols
    row_h = [0] * rows
    for i, (_, im) in enumerate(thumbs):
        row_h[i // cols] = max(row_h[i // cols], im.height)
    sheet = Image.new("RGB", (cw * cols, sum(row_h) + 10 * rows), (30, 30, 30))
    y = 0
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            if i < len(thumbs):
                sheet.paste(thumbs[i][1], (c * cw, y))
        y += row_h[r] + 10
    sheet.save(OUT / "_contact_sheet.jpg", quality=88)
    print("sheet", sheet.size)
