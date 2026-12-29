"""Build labelled 4x4 contact sheets from a rendered frame sequence (the QA sheets in shots/qa/).

usage: make_contact_sheets.py FRAMES_DIR OUT_PATTERN [STEP] [START]
       make_contact_sheets.py /tmp/fbfilm/final_frames 'shots/qa/contact_sheet_%d.jpg' 1.0 0.5
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CW, CH, GAP, COLS, ROWS = 270, 480, 5, 4, 4


def _font():
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, 15)
    return ImageFont.load_default(15)


def main():
    frames_dir = Path(sys.argv[1])
    out_pattern = sys.argv[2]
    step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    start = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    files = sorted(frames_dir.glob("f_*.jpg"))
    n = len(files)
    fps = 30.0
    dur = n / fps
    per = COLS * ROWS
    n_tiles = int((dur - 1e-6 - start) / step) + 1
    n_sheets = (n_tiles + per - 1) // per
    f = _font()
    for s in range(n_sheets):
        sheet = Image.new("RGB", (COLS * CW + (COLS + 1) * GAP, ROWS * CH + (ROWS + 1) * GAP), (0, 0, 0))
        d = ImageDraw.Draw(sheet)
        for c in range(per):
            k = s * per + c
            t = start + k * step
            if t >= dur:
                break
            idx = min(n - 1, int(round(t * fps)))
            im = Image.open(files[idx]).convert("RGB").resize((CW, CH), Image.Resampling.LANCZOS)
            x = GAP + (c % COLS) * (CW + GAP)
            y = GAP + (c // COLS) * (CH + GAP)
            sheet.paste(im, (x, y))
            lab = f"{t:.1f}s"
            tw = int(d.textlength(lab, font=f))
            d.rectangle([x, y, x + tw + 16, y + 24], fill=(0, 0, 0))
            d.text((x + 8, y + 3), lab, font=f, fill=(255, 255, 255))
        out = Path(out_pattern % (s + 1))
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out, quality=88)
        print("sheet", s + 1, sheet.size, out)


if __name__ == "__main__":
    main()
