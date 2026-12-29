#!/usr/bin/env python3
"""Encode the Spirulina advert from rendered frames + final mix, then make the review copy and cover.

  assemble.py --frames /tmp/spirulina/out/final_frames --out spirulina-9x16.mp4 [--cover-time 40.8]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FF = "/opt/freebuff/ffmpeg/bin/ffmpeg"
FP = "/opt/freebuff/ffmpeg/bin/ffprobe"


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stdout[-2000:]); print(r.stderr[-3000:])
        raise SystemExit(f"command failed ({r.returncode})")
    return r


def encode(frames: Path, audio: Path, out: Path, crf=15, preset="slow", scale=None, audio_bitrate="320k", h264_level="4.2"):
    vf = ["-vf", f"scale={scale}:flags=lanczos"] if scale else []
    run([FF, "-y", "-hide_banner", "-loglevel", "error", "-framerate", "30", "-start_number", "0",
         "-i", frames / "f_%05d.jpg", "-i", audio,
         *vf,
         "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", h264_level,
         "-x264-params", "keyint=60:min-keyint=30:scenecut=0:bframes=2:ref=4",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
         # look-ahead limiter keeps AAC inter-sample peaks below full scale; loudness stays at -14 LUFS
         "-af", "alimiter=limit=0.80:attack=5:release=60:level=false",
         "-c:a", "aac", "-b:a", audio_bitrate, "-ar", "48000", "-ac", "2",
         "-shortest", "-t", "63.4", "-movflags", "+faststart", "-metadata", "title=Spirulina - Grown by light, tended by hand.",
         "-metadata", "comment=Spirulina farm advert 9:16. Voice: Kokoro-82M (Apache-2.0), synthetic. Original score and Blender Cycles 3D renders made for this film. Photos: Peter Potrowl (CC BY-SA 4.0), IGV Biotech (CC BY-SA 3.0).",
         out])


def probe(path: Path) -> dict:
    r = subprocess.run([FP, "-v", "error", "-show_format", "-show_streams", "-count_frames", "-of", "json", str(path)], capture_output=True, text=True)
    d = json.loads(r.stdout)
    out = {"file": path.name, "bytes": int(d["format"]["size"]), "duration": float(d["format"]["duration"]), "bit_rate": int(d["format"]["bit_rate"]), "streams": []}
    for s in d["streams"]:
        if s["codec_type"] == "video":
            out["streams"].append(dict(type="video", codec=s["codec_name"], profile=s.get("profile"), w=s["width"], h=s["height"], fps=s["r_frame_rate"],
                                       pix_fmt=s["pix_fmt"], frames=int(s.get("nb_read_frames", 0)), sar=s.get("sample_aspect_ratio"), dar=s.get("display_aspect_ratio")))
        else:
            out["streams"].append(dict(type="audio", codec=s["codec_name"], sr=s["sample_rate"], ch=s["channels"], kb=int(s.get("bit_rate", 0)) // 1000))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default="/tmp/spirulina/out/final_frames")
    ap.add_argument("--audio", default=str(ROOT / "audio" / "mix.wav"))
    ap.add_argument("--out", default=str(ROOT / "spirulina-9x16.mp4"))
    ap.add_argument("--review-out", default=str(ROOT / "spirulina-9x16-review.mp4"))
    ap.add_argument("--cover-time", type=float, default=61.5)
    ap.add_argument("--crf", type=int, default=15)
    ap.add_argument("--max-mb", type=float, default=95.0, help="raise CRF step by step if the master would exceed this size (GitHub 100 MB file limit)")
    a = ap.parse_args()
    frames = Path(a.frames); out = Path(a.out)
    crf = a.crf
    for _ in range(5):
        encode(frames, Path(a.audio), out, crf=crf)
        mb = out.stat().st_size / 1e6
        print(f"master crf {crf}: {mb:.1f} MB")
        if mb <= a.max_mb:
            break
        crf += 2
    rep = probe(out)
    rep["crf"] = crf
    (ROOT / "shots" / "qa").mkdir(parents=True, exist_ok=True)
    # review copy: 720x1280, lighter bitrate
    rv = Path(a.review_out)
    encode(frames, Path(a.audio), rv, crf=25, preset="medium", scale="720:1280", audio_bitrate="160k", h264_level="3.1")
    rep["review"] = probe(rv)
    # cover from a rendered frame
    f_idx = int(round(a.cover_time * 30))
    src = frames / f"f_{f_idx:05d}.jpg"
    if src.exists():
        shutil.copyfile(src, ROOT / "cover.jpg")
        rep["cover"] = {"source_frame": f_idx, "time": a.cover_time}
    (ROOT / "shots" / "qa" / "encode_report.json").write_text(json.dumps(rep, indent=2))
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
