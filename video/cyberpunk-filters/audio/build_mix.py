#!/usr/bin/env python3
"""Build audio/mix.wav from the official 'High Forever (Marlon Hoffstadt Remix)' WAV.

Usage: python audio/build_mix.py <source.wav> <out.wav>

Edit (see audio/edit.json, timeline.mjs):
  - 154.99 BPM, beat = 0.3871 s, kick grid phase 0.162 s -> fix boundaries on the grid.
  - cut in at source 23.57 s (film 0), so Fix 01 at film 1.74 s = source 25.31 s (drop downbeat).
  - at source 74.486 s the original falls into a quiet breakdown; loop the last 8 beats
    (source 71.3892 -> 74.4860, two bars) so the outro (film 50.916 -> 54.0 s) stays high energy.
  - 8 ms equal-power crossfade at the splice, 0.04 s fade-in, 1.1 s fade-out, gain -7.34 dB.
  - result: 54.0004 s, 48 kHz stereo, 16-bit PCM, about -13.9 LUFS integrated, -6.8 dBFS true peak.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000
TOTAL = 54.000396
CUT_IN = 23.57
BEAT = 0.3871
SPLICE_SRC = 74.486
LOOP_START = SPLICE_SRC - 8 * BEAT   # 71.3892
GAIN_DB = -7.34
FADE_IN = 0.04
FADE_OUT = 1.1
XFADE = 0.008


def build(src_path: str, out_path: str) -> None:
    y, sr = sf.read(src_path)
    assert sr == SR and y.ndim == 2 and y.shape[1] == 2, "expect 48 kHz stereo source"

    def at(t: float) -> int:
        return int(round(t * SR))

    ns = at(TOTAL)
    xf_n = at(XFADE)
    seg1 = y[at(CUT_IN):at(SPLICE_SRC)].copy()
    remain = ns - len(seg1)
    seg2 = y[at(LOOP_START):at(LOOP_START) + remain + xf_n].copy()
    assert len(seg2) == remain + xf_n

    t = np.linspace(0, 1, xf_n)[:, None]
    xfade = seg1[-xf_n:] * np.cos(t * np.pi / 2) + seg2[:xf_n] * np.sin(t * np.pi / 2)
    out = np.concatenate([seg1[:-xf_n], xfade, seg2[xf_n:]])
    assert len(out) == ns

    out *= 10 ** (GAIN_DB / 20)
    n_in = at(FADE_IN)
    out[:n_in] *= np.linspace(0, 1, n_in)[:, None] ** 0.5
    n_out = at(FADE_OUT)
    out[-n_out:] *= np.linspace(1, 0, n_out)[:, None] ** 1.6
    n_tail = at(0.005)
    out[-n_tail:] *= np.linspace(1, 0, n_tail)[:, None]

    sf.write(out_path, out, SR, subtype="PCM_16")
    meta = {
        "cutIn": CUT_IN,
        "spliceFilmSrc": SPLICE_SRC,
        "spliceFilmTime": round(SPLICE_SRC - CUT_IN, 4),
        "loopIn": round(LOOP_START, 4),
        "loopBeats": 8,
        "beat": BEAT,
        "bpm": round(60 / BEAT, 2),
        "gainDb": GAIN_DB,
        "fadeIn": FADE_IN,
        "fadeOutStart": round(TOTAL - FADE_OUT, 4),
        "fadeOutDur": FADE_OUT,
        "total": round(len(out) / SR, 4),
    }
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    build(sys.argv[1], sys.argv[2])
