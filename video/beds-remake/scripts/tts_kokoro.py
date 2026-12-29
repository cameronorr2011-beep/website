#!/usr/bin/env python3
"""Generate every spoken line with Kokoro-82M (Apache-2.0) and save 24 kHz WAVs.

Usage: python3 tts_kokoro.py [voice[,voice...]] [speed]

The model files are read from $KOKORO_DIR (default /tmp/kokoro):
  kokoro-v1.0.onnx, voices-v1.0.bin
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from lines import LINES

KOK = Path(os.environ.get("KOKORO_DIR", "/tmp/kokoro"))
kok = Kokoro(str(KOK / "kokoro-v1.0.onnx"), str(KOK / "voices-v1.0.bin"))


def gen(voice, speed, text):
    samples, sr = kok.create(text, voice=voice, speed=speed, lang="en-us")
    return np.asarray(samples, dtype=np.float32), sr


if __name__ == "__main__":
    voices = sys.argv[1].split(",") if len(sys.argv) > 1 else ["bm_george"]
    speed = float(sys.argv[2]) if len(sys.argv) > 2 else 0.95
    for v in voices:
        d = ROOT / "audio" / "vo" / v
        d.mkdir(parents=True, exist_ok=True)
        tot = 0.0
        parts = []
        for key, text in LINES:
            t0 = time.time()
            x, sr = gen(v, speed, text)
            sf.write(d / f"{key}.wav", x, sr, subtype="PCM_16")
            dur = len(x) / sr
            tot += dur
            parts.append(f"{key}={dur:.1f}")
        print(f"{v:12s} speed={speed} total={tot:5.1f}s  " + " ".join(parts), flush=True)
