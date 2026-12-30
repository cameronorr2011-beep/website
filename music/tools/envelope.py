#!/usr/bin/env python3
"""Print a coarse loudness envelope (RMS dB per window) of a WAV file.

Usage: python3 music/tools/envelope.py file.wav [window_seconds]
Uses numpy + scipy (present in ~/ACE-Step-1.5/.venv).
"""
import sys
import wave
import numpy as np

path = sys.argv[1]
win = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
with wave.open(path, "rb") as w:
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    raw = w.readframes(n)
    sw = w.getsampwidth()
    if sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        v = np.where(v >= 1 << 23, v - (1 << 24), v)
        x = v.astype(np.float32) / float(1 << 23)
    else:
        dtype = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
        x = np.frombuffer(raw, dtype=dtype).astype(np.float32)
        if sw == 1:
            x = (x - 128) / 128
        else:
            x = x / float(np.iinfo(dtype).max)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
dur = len(x) / sr
step = int(win * sr)
vals = []
for i in range(0, len(x), step):
    seg = x[i:i + step]
    rms = np.sqrt(np.mean(seg ** 2) + 1e-12)
    vals.append(20 * np.log10(rms))
print(f"{path}: {dur:.1f}s, RMS dB per {win:g}s window")
print(" ".join(f"{v:.1f}" for v in vals))
# spectral centroid of the whole track (simple FFT)
X = np.abs(np.fft.rfft(x[: min(len(x), sr * 60)]))
f = np.fft.rfftfreq(min(len(x), sr * 60), 1 / sr)
print(f"spectral centroid (first 60s): {(X * f).sum() / X.sum():.0f} Hz")
# crest factor
peak = np.max(np.abs(x))
clip = int(np.sum(np.abs(x) >= 0.999))
print(f"peak {20*np.log10(peak+1e-12):.2f} dBFS, clipped samples>={0.999}: {clip}")
