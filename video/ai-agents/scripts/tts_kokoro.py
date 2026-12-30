#!/usr/bin/env python3
"""Generate every spoken line with Kokoro-82M (Apache-2.0) and save 24 kHz WAVs.

Usage: tts_kokoro.py [voices comma list] [speed]
Default voice: am_fenrir (see README for the audition note).
"""
import sys, time
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from lines import LINES

KOK = Path("/tmp/kokoro")
kok = Kokoro(str(KOK / "kokoro-v1.0.onnx"), str(KOK / "voices-v1.0.bin"))


def gen(voice, speed, text):
    return kok.create(text, voice=voice, speed=speed, lang="en-us")


if __name__ == "__main__":
    voices = sys.argv[1].split(",") if len(sys.argv) > 1 else ["am_fenrir"]
    speed = float(sys.argv[2]) if len(sys.argv) > 2 else 0.95
    for v in voices:
        d = ROOT / "audio" / "kokoro" / v
        d.mkdir(parents=True, exist_ok=True)
        tot = 0.0; parts = []
        for key, text in LINES:
            t0 = time.time()
            x, sr = gen(v, speed, text)
            sf.write(d / f"{key}.wav", x, sr, subtype="PCM_16")
            dur = len(x) / sr; tot += dur; parts.append(f"{key}={dur:.1f}")
        print(f"{v:12s} speed={speed} total={tot:5.1f}s  " + " ".join(parts), flush=True)
