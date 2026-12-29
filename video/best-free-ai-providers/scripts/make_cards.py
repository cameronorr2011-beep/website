#!/usr/bin/env python3
"""Pull frames from the final MP4: cover, poster, 16-frame contact sheet and per-card sheets."""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MP4 = ROOT / "best-free-ai-providers.mp4"
CARDS = ROOT / "cards"
FRAMES = CARDS / "final-frames"
FONT = ROOT / "fonts" / "BarlowCondensed-Bold.ttf"

SHEET_TIMES = [1.2, 3.4, 5.6, 7.6, 9.0, 14.6, 19.4, 26.0, 36.0, 47.0, 60.5, 71.0, 80.5, 95.5, 106.0, 118.0, 126.5, 137.5, 143.5, 145.2]


def grab(t: float, out: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(MP4),
         "-frames:v", "1", "-q:v", "2", str(out)], check=True)


def main() -> None:
    FRAMES.mkdir(parents=True, exist_ok=True)
    for old in FRAMES.glob("*.jpg"):
        old.unlink()
    # cover = title card frame from the final video
    grab(7.6, ROOT / "cover.jpg")
    grab(9.0, ROOT / "poster.jpg")
    shots = []
    for t in SHEET_TIMES:
        p = FRAMES / f"frame-{t:06.2f}.jpg"
        grab(t, p)
        shots.append((t, p))
    cols, tw, th = 5, 360, 640
    rows = (len(shots) + cols - 1) // cols
    pad, cap = 10, 34
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + cap + pad) + pad), (12, 12, 16))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(str(FONT), 24)
    for i, (t, p) in enumerate(shots):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        x = pad + (i % cols) * (tw + pad)
        y = pad + (i // cols) * (th + cap + pad)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 4), f"t = {t:.1f}s", font=f, fill=(225, 225, 232))
    sheet.save(CARDS / "final-contact-sheet.jpg", quality=88)
    print("wrote cover.jpg, poster.jpg, cards/final-contact-sheet.jpg with", len(shots), "frames")


if __name__ == "__main__":
    main()
