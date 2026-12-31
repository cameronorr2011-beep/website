#!/usr/bin/env python3
"""Build the real-music bed (167.0 s, 48 kHz stereo) from three Scott Buckley (CC BY 4.0) cues.

Edit plan (music arc):
  0.00 -  83.50   "Simulacra"   (source 0.00 - 83.70)   hard-hitting hybrid-orchestral hook, quiet tense break at
                                                         film 39.5-43 ("the economics were not"), rebuild through biology
 83.50 - 152.00   "Ignis"       (source 83.66 - 152.56, placed 83.30-152.20) drop at "05 REFINEMENT", driving through cracking, fuel, scale
152.00 - 167.00   "Starfire"   (source 100.00 - 115.20, placed 151.80-167.00) key lift (F -> F#) for the CTA, own fade-out 164.0-167.0

Cuts are aligned to the tracks' beat grids (beats at 83.66 / 152.14 in Ignis) with 0.40 s equal-power crossfades.
Each cue is level-matched (integrated LUFS) to a target music-bed loudness before the VO/SFX mix.

Run:  /tmp/fbvenv/bin/python build_music_trending.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "raw" / "music"
AUDIO = ROOT / "audio"
SR = 48000
DUR = 167.0
N = int(round(DUR * SR))

# (name, source start, source end, film placement start, target LUFS, fade-in s, fade-out s)
CUES = [
    ("simulacra", 0.00, 83.70, 0.00, -17.0, 0.00, 0.40),
    ("ignis", 83.66, 152.56, 83.30, -16.0, 0.40, 0.40),
    ("starfire", 100.00, 115.20, 151.80, -14.5, 0.40, 3.00),
]
XF = 0.40  # equal-power crossfade length around 83.50 and 152.00


def decode(path: Path) -> np.ndarray:
    """Decode any audio file to 48 kHz stereo float32 with ffmpeg."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def lufs(x: np.ndarray) -> float:
    import pyloudnorm as pyln
    return float(pyln.Meter(SR).integrated_loudness(x.astype(np.float64)))


def fade_curve(n: int, up: bool) -> np.ndarray:
    u = np.linspace(0.0, 1.0, max(1, n), endpoint=False)
    return (np.sin(u * np.pi / 2) if up else np.cos(u * np.pi / 2)).astype(np.float32)[:, None]


def main():
    meta = json.loads((SRC / "tracks.json").read_text())
    bed = np.zeros((N, 2), dtype=np.float32)
    report = []
    for name, s0, s1, t0, target_lufs, fin, fout in CUES:
        path = SRC / meta[name]["file"]
        src = decode(path)
        seg = src[int(round(s0 * SR)):int(round(s1 * SR))].copy()
        seg -= seg.mean(axis=0, keepdims=True)
        cur = lufs(seg)
        gain = 10 ** ((target_lufs - cur) / 20.0)
        seg *= gain
        # fades (crossfade at cue start / end, closing fade for the last cue)
        if fin > 0:
            n = int(round(fin * SR))
            seg[:n] *= fade_curve(n, True)
        if fout > 0:
            n = int(round(fout * SR))
            seg[-n:] *= fade_curve(n, False)
        i0 = int(round(t0 * SR))
        i1 = min(N, i0 + len(seg))
        bed[i0:i1] += seg[:i1 - i0]
        report.append(dict(cue=name, title=meta[name]["title"], src_in=s0, src_out=s1, film_in=t0,
                           film_out=round(t0 + len(seg) / SR, 2), raw_lufs=round(cur, 2), target_lufs=target_lufs,
                           gain_db=round(20 * np.log10(gain), 2), placed=round(len(seg) / SR, 2)))
    # final safety: 8 ms fade at very start/end, soft limit to -1.0 dBFS
    n = int(0.008 * SR)
    bed[:n] *= fade_curve(n, True)
    bed[-n:] *= fade_curve(n, False)
    peak = float(np.abs(bed).max())
    lim = 10 ** (-1.0 / 20.0)
    if peak > lim:
        bed = lim * np.tanh(bed / lim)
    sf.write(AUDIO / "music.wav", bed.astype(np.float32), SR, subtype="PCM_24")
    print(f"music.wav -> {DUR}s  LUFS {lufs(bed):.2f}  peak {20 * np.log10(float(np.abs(bed).max())):.2f} dBFS")
    for r in report:
        print("  ", r)
    (ROOT / "qa" / "music_trending_edit.json").write_text(json.dumps({"cues": report, "crossfade_s": XF,
                                                                       "bed_lufs": round(lufs(bed), 2)}, indent=1))


if __name__ == "__main__":
    main()
