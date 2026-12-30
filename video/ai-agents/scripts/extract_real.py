#!/usr/bin/env python3
"""Extract every real-footage item of the EDL to 9:16 540x960 @ 30 fps JPEG sequences.

Output: /tmp/aifilm/real/<edl_index>/f_0001.jpg ... (the compositor applies Ken Burns, grade and grain).
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import EDL, SRC, FPS, real_in

FFMPEG = "/opt/freebuff/ffmpeg/b6.1.1/ffmpeg"
OUT = Path("/tmp/aifilm/real")
XF = {"keys_macro": 0.5, "hands_day": 0.42, "programmer": 0.5, "terminal": 0.5, "robot": 0.45, "orex": 0.5, "racks": 0.5, "boards": 0.5, "cables": 0.5, "mcc": 0.5}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plan = []
    for idx, (kind, start, dur, payload) in enumerate(EDL):
        if kind != "real":
            continue
        clip = SRC[payload]
        t0 = real_in(idx, EDL[idx])
        d = OUT / str(idx)
        if d.exists():
            shutil.rmtree(d)
        d.mkdir()
        n = int(round(dur * FPS))
        xf = XF.get(payload, 0.5)
        vf = f"crop=ih*9/16:ih:(iw-ih*9/16)*{xf}:0,scale=540:960:flags=lanczos,fps={FPS}"
        cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t0:.3f}", "-i", clip["src"], "-t", f"{dur + 0.15:.3f}",
               "-vf", vf, "-q:v", "2", str(d / "f_%04d.jpg")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        files = sorted(d.glob("f_*.jpg"))
        plan.append((idx, payload, round(start, 2), round(dur, 2), round(t0, 2), len(files), n, r.returncode, r.stderr.strip()[:120]))
    for p in plan:
        flag = "OK " if p[5] >= p[6] else "SHORT"
        print(f"{flag} idx={p[0]:2d} {p[1]:11s} start={p[2]:5.2f} dur={p[3]:.2f} t0={p[4]:6.2f} frames={p[5]:3d}/{p[6]:3d} rc={p[7]} {p[8]}")


if __name__ == "__main__":
    main()
