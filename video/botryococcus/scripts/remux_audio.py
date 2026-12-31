#!/usr/bin/env python3
"""Swap the audio of the existing master for audio/mix.wav (video stream copied bit-exact) and
re-encode the 720x1280 review copy from the new master, with the same encode settings as assemble.py.

Use after building music.wav (build_music_trending.py) and mix.wav (mix_trending.py) when the composited
frames are not on disk. The master video stream is not re-encoded (same CRF 21 / capped 4 Mbps stream).

Run:  /tmp/fbvenv/bin/python remux_audio.py
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "botryococcus-braunii-9x16.mp4"
REVIEW = ROOT / "botryococcus-braunii-9x16-review.mp4"
MIX = ROOT / "audio" / "mix.wav"
TITLE = "Botryococcus braunii — the alga that makes oil (Orr Biologicals)"
COMMENT = ("Hybrid film: real CC-licensed footage + illustrative Blender Cycles 3D. Synthetic narration (Kokoro-82M). "
           "Music: 'Simulacra', 'Ignis', 'Starfire' by Scott Buckley (CC BY 4.0).")


def video_md5(path: Path) -> str:
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-c", "copy", "-f", "md5", "-"],
                         capture_output=True, text=True, check=True).stdout.strip()
    return out.split("=", 1)[-1]


def main():
    old_md5 = video_md5(MASTER)
    tmp = MASTER.with_name("_master_new.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MASTER), "-i", str(MIX), "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                    "-af", "alimiter=limit=0.80:level=false", "-shortest", "-movflags", "+faststart",
                    "-metadata", f"title={TITLE}", "-metadata", f"comment={COMMENT}", str(tmp)], check=True)
    new_md5 = video_md5(tmp)
    if new_md5 != old_md5:
        raise SystemExit(f"video stream changed: {old_md5} -> {new_md5}")
    tmp.replace(MASTER)
    mb = MASTER.stat().st_size / 1e6
    print(f"master: {mb:.2f} MB, video stream md5 unchanged ({new_md5})", flush=True)
    if mb >= 92:
        raise SystemExit("master is over the 92 MB limit - re-run assemble.py with the downgrade loop")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MASTER), "-i", str(MIX), "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", "scale=720:1280:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "27", "-profile:v", "high", "-level", "3.1", "-g", "60", "-c:a", "aac", "-b:a", "160k",
                    "-ar", "48000", "-ac", "2", "-af", "alimiter=limit=0.80:level=false", "-shortest",
                    "-movflags", "+faststart", str(REVIEW)], check=True)
    print(f"review: {REVIEW.stat().st_size / 1e6:.1f} MB", flush=True)
    rep = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                     "stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,bit_rate,sample_rate,channels:"
                                     "format=duration,size,bit_rate:format_tags=title,comment", "-of", "json", str(MASTER)],
                                    capture_output=True, text=True, check=True).stdout)
    (ROOT / "qa" / "encode_report.json").write_text(json.dumps(rep, indent=4))


if __name__ == "__main__":
    main()
