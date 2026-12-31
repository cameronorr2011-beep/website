#!/usr/bin/env python3
"""Generate every spoken line with Kokoro-82M (Apache-2.0) and save 24 kHz WAVs."""
import sys, json, re, time
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lines import LINES

ROOT = Path(__file__).resolve().parents[1]
KOK = Path("/tmp/kokoro")
kok = Kokoro(str(KOK / "kokoro-v1.0.onnx"), str(KOK / "voices-v1.0.bin"))

def gen(voice, speed, tag, outdir, text):
    samples, sr = kok.create(text, voice=voice, speed=speed, lang="en-us")
    return samples, sr

if __name__ == "__main__":
    voices = sys.argv[1].split(",") if len(sys.argv) > 1 else ["am_michael"]
    speed = float(sys.argv[2]) if len(sys.argv) > 2 else 0.95
    for v in voices:
        d = ROOT / "audio" / "kokoro" / v; d.mkdir(parents=True, exist_ok=True)
        tot = 0.0; parts = []
        for key, text in LINES:
            t0 = time.time()
            x, sr = gen(v, speed, key, d, text)
            sf.write(d / f"{key}.wav", x, sr, subtype="PCM_16")
            dur = len(x) / sr; tot += dur; parts.append(f"{key}={dur:.1f}")
        print(f"{v:12s} speed={speed} total={tot:5.1f}s  " + " ".join(parts), flush=True)
