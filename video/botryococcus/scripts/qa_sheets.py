#!/usr/bin/env python3
"""QA: contact sheets every 3 s from the final composite + motion report per segment.

  python qa_sheets.py --frames /tmp/bc/final_frames --out qa
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import SEGMENTS, FPS, NFRAMES, ROOT, DUR  # noqa: E402

FONT = ROOT / "fonts" / "IBMPlexMono-Medium.ttf"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default="/tmp/bc/final_frames")
    ap.add_argument("--out", default=str(ROOT / "qa"))
    ap.add_argument("--step", type=float, default=3.0)
    ap.add_argument("--per-sheet", type=int, default=24)
    ap.add_argument("--prefix", default="sheet")
    a = ap.parse_args()
    frames = Path(a.frames)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f = ImageFont.truetype(str(FONT), 24)
    times = []
    t = 1.0
    while t < DUR - 0.5:
        times.append(round(t, 2))
        t += a.step
    cols, rows = 6, 4
    tw, th = 240, 427
    sheet_i = 0
    for s0 in range(0, len(times), a.per_sheet):
        chunk = times[s0:s0 + a.per_sheet]
        sheet = Image.new("RGB", (cols * tw, rows * th), (10, 10, 10))
        d = ImageDraw.Draw(sheet)
        for i, tt in enumerate(chunk):
            fi = min(NFRAMES - 1, int(round(tt * FPS)))
            p = frames / f"{fi:05d}.jpg"
            if not p.exists():
                continue
            im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
            x, y = (i % cols) * tw, (i // cols) * th
            sheet.paste(im, (x, y))
            d.rectangle((x, y, x + 92, y + 30), fill=(0, 0, 0))
            d.text((x + 6, y + 3), f"{tt:5.1f}s", font=f, fill=(255, 230, 80))
        sheet_i += 1
        sheet.save(out / f"{a.prefix}_{sheet_i}.jpg", quality=85)
        print("sheet", sheet_i, len(chunk))

    # motion report: mean absolute pixel difference between successive sampled frames
    rep = {}
    for i, (t0, t1, kind, name, kw) in enumerate(SEGMENTS):
        fa, fb = int(round((t0 + 0.15) * FPS)), int(round((t0 + 0.45) * FPS))
        pa, pb = frames / f"{fa:05d}.jpg", frames / f"{fb:05d}.jpg"
        if not (pa.exists() and pb.exists()):
            continue
        xa = np.asarray(Image.open(pa).convert("L").resize((270, 480)), dtype=np.float32)
        xb = np.asarray(Image.open(pb).convert("L").resize((270, 480)), dtype=np.float32)
        rep[f"{i:02d}_{name}"] = dict(t0=t0, t1=t1, kind=kind, mean_abs_diff=round(float(np.abs(xa - xb).mean()), 2),
                                      mean_luma=round(float(xa.mean()), 1))
    (out / "motion_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    for k, v in rep.items():
        print(f"{k:34s} {v['kind']:4s} diff={v['mean_abs_diff']:5.2f} luma={v['mean_luma']:5.1f}")


if __name__ == "__main__":
    main()
