#!/usr/bin/env python3
"""Encode the master MP4, lighter review copy and cover stills from rendered frames.

  python assemble.py --frames /tmp/bc/final_frames --audio audio/mix.wav \
      --out botryococcus-braunii-9x16.mp4 --review botryococcus-braunii-9x16-review.mp4 \
      --covers cover-9x16.jpg cover-16x9.jpg
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FFMPEG FAILED:", " ".join(cmd)[:300])
        print(r.stderr[-2500:])
        raise SystemExit(1)
    return r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default="/tmp/bc/final_frames")
    ap.add_argument("--audio", default=str(ROOT / "audio" / "mix.wav"))
    ap.add_argument("--out", default=str(ROOT / "botryococcus-braunii-9x16.mp4"))
    ap.add_argument("--review", default=str(ROOT / "botryococcus-braunii-9x16-review.mp4"))
    ap.add_argument("--max-mb", type=float, default=92.0)
    ap.add_argument("--covers", nargs="*", default=[])
    a = ap.parse_args()
    frames = Path(a.frames)
    n = len(list(frames.glob("*.jpg")))
    print("frames:", n, flush=True)

    # master: 1080x1920 30 fps H.264 High yuv420p + AAC 256k, faststart, capped bitrate
    vf = ("scale=1080:1920:flags=lanczos,format=yuv420p")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", "30", "-framerate", "30",
           "-i", str(frames / "%05d.jpg"), "-i", a.audio,
           "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-profile:v", "high", "-level", "4.2",
           "-maxrate", "4000k", "-bufsize", "8000k", "-g", "60", "-bf", "2",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
           "-af", "alimiter=limit=0.80:level=false", "-shortest", "-movflags", "+faststart",
           "-metadata", "title=Botryococcus braunii — the alga that makes oil (Orr Biologicals)",
           "-metadata", "comment=Hybrid film: real CC-licensed footage + illustrative Blender Cycles 3D. Synthetic narration (Kokoro-82M). Original score.",
           str(a.out)]
    run(cmd)
    mb = Path(a.out).stat().st_size / 1e6
    print(f"master: {mb:.1f} MB", flush=True)
    if mb > a.max_mb:
        rate = 3800
        crf = 22
        while mb > a.max_mb and rate >= 2400:
            cmd[cmd.index("-maxrate") + 1] = f"{rate}k"
            cmd[cmd.index("-bufsize") + 1] = f"{rate * 2}k"
            cmd[cmd.index("-crf") + 1] = str(crf)
            run(cmd)
            mb = Path(a.out).stat().st_size / 1e6
            print(f"  re-encoded at CRF {crf} / maxrate {rate}k: {mb:.1f} MB", flush=True)
            rate -= 400
            crf += 1

    # review copy: 720x1280 CRF 27
    rcmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", "30", "-i", str(frames / "%05d.jpg"),
            "-i", a.audio, "-vf", "scale=720:1280:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
            "-crf", "27", "-profile:v", "high", "-level", "3.1", "-g", "60", "-c:a", "aac", "-b:a", "160k",
            "-ar", "48000", "-ac", "2", "-af", "alimiter=limit=0.80:level=false", "-shortest", "-movflags", "+faststart", str(a.review)]
    run(rcmd)
    print(f"review: {Path(a.review).stat().st_size / 1e6:.1f} MB", flush=True)

    # covers from given source stills: cover-9x16.jpg (1080x1920), cover-16x9.jpg (1280x720)
    for spec in a.covers:
        src, dst = spec.split("=", 1)
        im = Image.open(src).convert("RGB")
        if "16x9" in dst:
            # 16:9 crop from the portrait frame (centre band), upscale to 1280x720
            w, h = im.size
            ch = int(w * 9 / 16)
            y0 = max(0, (h - ch) // 2 - 120)
            im2 = im.crop((0, y0, w, y0 + ch)).resize((1280, 720), Image.LANCZOS)
            im2.save(dst, quality=92)
        else:
            im.save(dst, quality=94)
        print("cover:", dst, Image.open(dst).size, flush=True)

    # probe report
    rep = run(["ffprobe", "-v", "error", "-show_entries",
               "format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels,bit_rate",
               "-of", "json", a.out])
    (ROOT / "qa" / "encode_report.json").write_text(rep, encoding="utf-8")
    print(rep[:600])


if __name__ == "__main__":
    main()
