#!/usr/bin/env python3
"""QA helpers for the test loop.

  qa_motion.py --mode sheets --dir /tmp/aifilm/grabs --out qa/contact_round1.jpg [--cols 6 --every 1]
  qa_motion.py --mode motion --out qa/motion.json     (per-shot frame-difference metric)

Motion metric: for each 3D shot sequence and each real clip, compare the first frame with the
mid frame and the last frame (downscaled to 90x160 luminance). A shot is flagged STATIC when the
mean absolute difference is below 1.2 grey levels (out of 255) or fewer than 1.5 % of pixels move.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import EDL

SEQ = Path("/tmp/aifilm/seq")
REAL = Path("/tmp/aifilm/real")


def gray(im):
    return np.asarray(im.convert("L").resize((90, 160)), dtype=np.float32)


def pair_metric(a, b):
    d = np.abs(a - b)
    return round(float(d.mean()), 2), round(float((d > 6).mean() * 100), 2)


def motion():
    out = {"3d": {}, "real": {}}
    for idx, (kind, start, dur, payload) in enumerate(EDL):
        if kind == "3d":
            files = sorted((SEQ / payload).glob("*.jpg"))
            if len(files) < 5:
                out["3d"][payload] = {"status": "MISSING", "n": len(files)}
                continue
            f0 = gray(Image.open(files[0])); fm = gray(Image.open(files[len(files) // 2])); f1 = gray(Image.open(files[-1]))
            m1 = pair_metric(f0, fm); m2 = pair_metric(fm, f1); m3 = pair_metric(f0, f1)
            best = max(m1[0], m2[0], m3[0])
            pct = max(m1[1], m2[1], m3[1])
            status = "STATIC" if (best < 1.2 or pct < 1.5) else "MOVES"
            out["3d"][payload] = {"n": len(files), "diff_start_mid": m1, "diff_mid_end": m2, "diff_start_end": m3, "status": status}
        elif kind == "real":
            files = sorted((REAL / str(idx)).glob("f_*.jpg"))
            if len(files) < 5:
                out["real"][f"{idx}:{payload}"] = {"status": "MISSING", "n": len(files)}
                continue
            f0 = gray(Image.open(files[0])); fm = gray(Image.open(files[len(files) // 2])); f1 = gray(Image.open(files[-1]))
            m1 = pair_metric(f0, fm); m2 = pair_metric(fm, f1); m3 = pair_metric(f0, f1)
            best = max(m1[0], m2[0], m3[0]); pct = max(m1[1], m2[1], m3[1])
            status = "STATIC" if (best < 1.2 or pct < 1.5) else "MOVES"
            out["real"][f"{idx}:{payload}"] = {"n": len(files), "diff_start_mid": m1, "diff_mid_end": m2, "diff_start_end": m3, "status": status}
    return out


def sheets(d, out, cols=6, every=1, thumb_w=300):
    files = sorted(Path(d).glob("grab_*.jpg"))[::every]
    ims = []
    for f in files:
        im = Image.open(f).convert("RGB")
        th = int(im.height * thumb_w / im.width)
        im = im.resize((thumb_w, th), Image.Resampling.LANCZOS)
        dr = ImageDraw.Draw(im)
        label = f.stem.replace("grab_", "")
        dr.rectangle((0, 0, 78, 20), fill=(0, 0, 0)); dr.text((4, 4), label, fill=(255, 230, 80))
        ims.append(im)
    th = ims[0].height
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (thumb_w * cols, th * rows), (8, 8, 10))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * thumb_w, (i // cols) * th))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=86)
    print("sheet", out, sheet.size, "frames", len(ims))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="motion", choices=["motion", "sheets"])
    ap.add_argument("--dir", default="/tmp/aifilm/grabs")
    ap.add_argument("--out", default="qa/motion.json")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--every", type=int, default=1)
    a = ap.parse_args()
    if a.mode == "motion":
        res = motion()
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, indent=1))
        bad3 = [k for k, v in res["3d"].items() if v.get("status") != "MOVES"]
        badr = [k for k, v in res["real"].items() if v.get("status") != "MOVES"]
        for k, v in res["3d"].items():
            print(f"3D {k:4s} n={v.get('n')} start-mid={v.get('diff_start_mid')} mid-end={v.get('diff_mid_end')} {v.get('status')}")
        print("real flagged:", badr)
        print("3D flagged:", bad3)
    else:
        sheets(a.dir, a.out, a.cols, a.every)
