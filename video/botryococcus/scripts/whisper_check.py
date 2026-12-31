#!/usr/bin/env python3
"""Transcribe the finished mix with Whisper (base.en) as an intelligibility check."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parents[1]
wav = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "audio" / "mix.wav"
x, sr = sf.read(str(wav), dtype="float32")
if x.ndim > 1:
    x = x.mean(axis=1)
g = np.gcd(16000, int(sr))
y = np.ascontiguousarray(resample_poly(x, 16000 // g, int(sr) // g), dtype=np.float32)
model = WhisperModel("base.en", device="cpu", compute_type="int8")
segs, info = model.transcribe(y, word_timestamps=False, beam_size=5, language="en")
for s in segs:
    print(f"[{s.start:6.2f} - {s.end:6.2f}] {s.text.strip()}")
