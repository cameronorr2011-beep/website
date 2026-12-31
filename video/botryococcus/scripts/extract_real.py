#!/usr/bin/env python3
"""Extract and crop real footage clips into 1080x1920 JPEG frame sequences.

For each real segment in timeline.SEGMENTS, ffmpeg reads the licensed clip from
raw/real/, crops the 9:16 window, applies a gentle grade and writes
/tmp/bc/real/<segment-index>/NNNN.jpg at 30 fps.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from timeline import SEGMENTS, ROOT

RAW = ROOT / "raw" / "real"
OUT = Path("/tmp/bc/real")
VERTICAL = {"pond_reflection", "water_drops_pond"}


def main():
    only = set(sys.argv[1:])
    for i, (t0, t1, kind, name, kw) in enumerate(SEGMENTS):
        if kind != "real":
            continue
        if only and name not in only:
            continue
        dur = round(t1 - t0, 3)
        n = int(round(dur * 30))
        src = RAW / f"{name}.mp4"
        assert src.exists(), src
        d = OUT / f"{i:02d}"
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.jpg"):
            f.unlink()
        cx = kw.get("cx", 0.5)
        if name in VERTICAL:
            vf = ("fps=30,scale=1080:1920:flags=lanczos,"
                  "eq=contrast=1.05:saturation=1.06:gamma=0.97,unsharp=5:5:0.35")
        else:
            vf = ("fps=30,scale=-2:1920:flags=lanczos,"
                  f"crop=1080:1920:(iw-1080)*{cx:.4f}:0,"
                  "eq=contrast=1.07:saturation=1.05:gamma=0.96,unsharp=5:5:0.4")
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{kw.get('src', 0):.3f}",
               "-t", f"{dur + 0.2:.3f}", "-i", str(src), "-vf", vf, "-frames:v", str(n),
               "-q:v", "2", "-start_number", "1", str(d / "%04d.jpg")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        got = len(list(d.glob("*.jpg")))
        print(f"{i:02d} {name:26s} {t0:6.2f}-{t1:6.2f} frames={got}/{n} {r.stderr.strip()[:120]}", flush=True)


if __name__ == "__main__":
    main()
