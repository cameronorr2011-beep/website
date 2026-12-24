"""Assemble the 24 fps raw frame sequence for the PBR-1 film from every-third-frame Cycles renders.

When the full 576-frame GPU render is unavailable, the film is rendered locally with Blender Cycles
at 960x540 every third frame (8 fps: frames 1, 4, 7, ... 574 -> 192 frames). This script uses
ffmpeg's motion-compensated interpolator (minterpolate, mci/aobmc/bidir) to synthesise the two
missing frames between each rendered pair, producing raw frames frame-0001.png ... frame-0576.png
at 24 fps. finish_film.py then upscales each raw frame to a 1920x1080 canvas and draws all
typography, HUD and grain natively at 1080p, so the final film is a true 24 fps, 1920x1080 output.

Usage:
  python tools/algaephyte-pbr/interpolate_film.py --raw /tmp/algaephyte-tools/final_raw --out /tmp/algaephyte-tools/final_interp
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

TOTAL_OUT = 576


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg") or "ffmpeg"


def link_or_copy(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    try:
        dst.symlink_to(src.resolve())
    except OSError:
        shutil.copy2(src, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="folder with step-3 raw frames: frame-0001, frame-0004, ...")
    ap.add_argument("--out", required=True, help="folder for the 576 interpolated raw frames")
    ap.add_argument("--work", default="/tmp/algaephyte-film-interp", help="scratch folder for ffmpeg input/output")
    ap.add_argument("--keep", action="store_true", help="keep ffmpeg scratch files")
    args = ap.parse_args()

    raw = Path(args.raw)
    out = Path(args.out)
    work = Path(args.work)
    rendered = sorted(raw.glob("frame-*.png"))
    if len(rendered) < 192:
        raise SystemExit(f"expected 192 rendered frames (every third frame), found {len(rendered)} in {raw}")
    nums = [int(p.stem.split("-")[-1]) for p in rendered[:192]]
    expected = list(range(1, 575, 3))
    if nums != expected:
        raise SystemExit(f"unexpected frame numbering: first {nums[:5]} ... last {nums[-3:]}")
    if work.exists():
        shutil.rmtree(work)
    (work / "in").mkdir(parents=True)
    (work / "out").mkdir(parents=True)
    for i, p in enumerate(rendered[:192], 1):
        link_or_copy(p, work / "in" / f"in-{i:04d}.png")
    # minterpolate emits frames only up to the second-to-last input anchor, so append two looped
    # anchors (frame 1 at t=24.0 s and frame 4 at t=24.125 s) to cover the last two film frames.
    link_or_copy(raw / "frame-0001.png", work / "in" / "in-0193.png")
    link_or_copy(raw / "frame-0004.png", work / "in" / "in-0194.png")

    ff = ffmpeg_exe()
    cmd = [
        ff, "-y", "-hide_banner", "-loglevel", "warning",
        "-framerate", "8", "-i", str(work / "in" / "in-%04d.png"),
        "-vf", "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
        "-pix_fmt", "rgba", "-start_number", "1", str(work / "out" / "out-%04d.png"),
    ]
    print("running:", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    produced = sorted((work / "out").glob("out-*.png"))
    print("ffmpeg produced", len(produced), "frames", flush=True)
    if len(produced) < TOTAL_OUT:
        raise SystemExit(f"minterpolate produced only {len(produced)} frames; expected at least {TOTAL_OUT}")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for i in range(1, TOTAL_OUT + 1):
        src = work / "out" / f"out-{i:04d}.png"
        dst = out / f"frame-{i:04d}.png"
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        try:
            os.link(src, dst)  # hard link: survives the scratch cleanup below
        except OSError:
            shutil.copy2(src, dst)
    extra = len(produced) - TOTAL_OUT
    print(f"INTERPOLATE_COMPLETE {TOTAL_OUT} frames (trimmed {extra} loop-pad frames) -> {out}", flush=True)
    if not args.keep:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
