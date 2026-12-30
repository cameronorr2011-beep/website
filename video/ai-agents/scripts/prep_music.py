#!/usr/bin/env python3
"""Prepare the music bed for the film from the licensed track.

Track: "Rising Game" by Kevin MacLeod (incompetech.com), CC BY 4.0
  https://incompetech.com/music/royalty-free/mp3-royaltyfree/Rising%20Game.mp3
  Source page: https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1100766
Credit: "Rising Game" Kevin MacLeod (incompetech.com) / Licensed under Creative Commons: By Attribution 4.0 License / http://creativecommons.org/licenses/by/4.0/

Edit: start at 18.0 s of the track (skips the sparse intro), run 88.2 s to the track's own outro,
fade in 0.30 s, fade out 1.6 s, 35 Hz high-pass, loudness-normalised to the stem level (-17.0 LUFS).
Writes audio/music.wav (48 kHz stereo 24-bit) used by mix_agents.py.
"""
from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import DUR

ROOT = HERE.parent
AUDIO = ROOT / "audio"
SRC = Path("/tmp/music/Rising_Game.wav")
SR = 48000
OFFSET = 18.0
TARGET_LUFS = -17.0


def write24(path, x):
    pcm = np.clip(x, -1, 1)
    i = np.round(pcm * (2 ** 23 - 1)).astype(np.int32)
    b = np.zeros((len(x), 6), dtype=np.uint8)
    for ch in range(2):
        v = i[:, ch]
        b[:, ch * 3 + 0] = v & 0xFF
        b[:, ch * 3 + 1] = (v >> 8) & 0xFF
        b[:, ch * 3 + 2] = (v >> 16) & 0xFF
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        w.writeframes(b.tobytes())


def main():
    import pyloudnorm as pyln
    x, sr = sf.read(SRC)
    assert x.ndim == 2 and sr == 44100, (x.shape, sr)
    g = np.gcd(SR, sr)
    x = resample_poly(x, SR // g, sr // g, axis=0).astype(np.float32)
    i0 = int(round(OFFSET * SR)); n = int(round(DUR * SR))
    seg = x[i0:i0 + n].copy()
    assert len(seg) == n, (len(seg), n)
    for ch in range(2):
        seg[:, ch] = sosfilt(butter(2, 35, btype="high", fs=SR, output="sos"), seg[:, ch]).astype(np.float32)
    fi = int(0.30 * SR); fo = int(1.60 * SR)
    seg[:fi] *= (np.linspace(0, 1, fi) ** 1.5)[:, None]
    seg[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
    meter = pyln.Meter(SR)
    l0 = meter.integrated_loudness(seg)
    seg = seg * 10 ** ((TARGET_LUFS - l0) / 20.0)
    l1 = meter.integrated_loudness(seg)
    AUDIO.mkdir(exist_ok=True)
    write24(AUDIO / "music.wav", seg.astype(np.float32))
    print(f"music.wav: track 'Rising Game' offset {OFFSET}s len {len(seg)/SR:.2f}s, source LUFS {l0:.1f} -> {l1:.1f}, peak {20*np.log10(np.max(np.abs(seg))):.2f} dBFS")


if __name__ == "__main__":
    main()
