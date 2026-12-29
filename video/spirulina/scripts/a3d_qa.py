#!/usr/bin/env python3
"""QA for the animated 3D sequences: frame count, inter-frame motion, contact sheet.

  SP_3D_OUT=/tmp/sp3d/out python scripts/a3d_qa.py
Writes qa/3d_contact_sheet.jpg (6 frames from each sequence) and
qa/3d_motion_report.json (mean absolute pixel difference between samples).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("SP_3D_OUT", "/tmp/sp3d/out"))
QA = ROOT / "qa"
QA.mkdir(parents=True, exist_ok=True)

EXPECT = {"helix": 129, "lab": 224, "pond": 240, "tubes": 150, "dry": 194, "product": 279,
          "montage": 114, "helix_q": 67}
SHOTS = ["helix", "lab", "pond", "tubes", "montage", "helix_q", "dry", "product"]


def load(p):
    return np.asarray(Image.open(p).convert("RGB").resize((216, 384), Image.Resampling.BILINEAR), dtype=np.float32)


def main():
    report = {}
    tiles = []
    for shot in SHOTS:
        d = OUT / shot
        files = sorted(f for f in d.glob("*.jpg") if f.exists()) if d.exists() else []
        n = len(files)
        idxs = [int(round(i * (n - 1) / 5)) for i in range(6)] if n else []
        frames = [load(files[i]) for i in idxs]
        diffs = [float(np.abs(frames[i + 1] - frames[i]).mean()) for i in range(len(frames) - 1)]
        report[shot] = {
            "expected_frames": EXPECT[shot], "frames": n, "ok": n == EXPECT[shot],
            "sample_frames": [f.name for f in (files[i] for i in idxs)],
            "mean_abs_diff_between_samples": [round(x, 2) for x in diffs],
            "min_diff": round(min(diffs), 2) if diffs else 0.0,
            "moving": bool(diffs and min(diffs) > 1.0),
        }
        print(shot, n, "/", EXPECT[shot], "diffs", [round(x, 1) for x in diffs])
        for k, fr in enumerate(frames):
            im = Image.fromarray(fr.astype(np.uint8)).resize((270, 480), Image.Resampling.LANCZOS)
            dr = ImageDraw.Draw(im)
            dr.rectangle((0, 0, 150, 28), fill=(0, 0, 0))
            dr.text((6, 7), f"{shot} {files[idxs[k]].stem}", fill=(255, 255, 255))
            tiles.append(im)
    cols = 6
    w, h = 270, 480
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 6) + 6, rows * (h + 6) + 6), (18, 18, 18))
    for i, im in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(im, (6 + c * (w + 6), 6 + r * (h + 6)))
    sheet.save(QA / "3d_contact_sheet.jpg", quality=88)
    (QA / "3d_motion_report.json").write_text(json.dumps(report, indent=2))
    print("wrote", QA / "3d_contact_sheet.jpg", sheet.size,
          "all_ok", all(v["ok"] and v["moving"] for v in report.values()))


if __name__ == "__main__":
    main()
