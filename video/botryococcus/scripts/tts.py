#!/usr/bin/env python3
"""Generate the narration lines with Kokoro-82M (Apache-2.0) on CPU.

  python tts.py [voice] [speed]
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from lines import LINES  # noqa: E402
from kokoro_onnx import Kokoro  # noqa: E402

KOK = Path("/tmp/kokoro")

if __name__ == "__main__":
    voice = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
    speed = float(sys.argv[2]) if len(sys.argv) > 2 else 0.97
    d = ROOT / "audio" / "kokoro" / voice
    d.mkdir(parents=True, exist_ok=True)
    kok = Kokoro(str(KOK / "kokoro-v1.0.onnx"), str(KOK / "voices-v1.0.bin"))
    tot = 0.0
    parts = []
    for key, text in LINES:
        t0 = time.time()
        x, sr = kok.create(text, voice=voice, speed=speed, lang="en-us")
        sf.write(d / f"{key}.wav", x, sr, subtype="PCM_16")
        dur = len(x) / sr
        tot += dur
        parts.append(f"{key}={dur:.1f}")
        print(f"  {key:6s} {dur:5.2f}s  ({time.time()-t0:.1f}s gen)", flush=True)
    print(f"{voice} speed={speed} total={tot:.1f}s  " + " ".join(parts), flush=True)
