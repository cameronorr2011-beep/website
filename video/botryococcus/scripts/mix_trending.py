#!/usr/bin/env python3
"""Final audio mix with the real CC BY 4.0 music bed: Kokoro narration + Scott Buckley cues
(built by build_music_trending.py into audio/music.wav) + synthesised transition SFX.

Writes audio/mix.wav (48 kHz stereo 24-bit, -14 LUFS target) and stems in audio/stems_trending/.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from timeline import VO, VO_START, CUTS, DUR, VOICE, wt  # noqa: E402

SR = 48000
N = int(round(DUR * SR))
AUDIO = ROOT / "audio"
STEMS = AUDIO / "stems_trending"
STEMS.mkdir(exist_ok=True)
rng = np.random.default_rng(77)


def filt(x, kind, fc, order=2):
    return sosfilt(butter(order, fc, btype=kind, fs=SR, output="sos"), x).astype(np.float32)


def to48(x, sr):
    x = np.asarray(x, dtype=np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly
        g = math.gcd(SR, int(sr))
        x = resample_poly(x, SR // g, int(sr) // g).astype(np.float32)
    return x


def add(bus, sig, t, gain=1.0, pan=0.0):
    i0 = int(round(t * SR))
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    if n <= 0:
        return
    s = sig[:n]
    if s.ndim == 1:
        ang = (pan + 1.0) * math.pi / 4.0
        bus[i0:i0 + n, 0] += s * gain * math.cos(ang) * 1.4142
        bus[i0:i0 + n, 1] += s * gain * math.sin(ang) * 1.4142
    else:
        bus[i0:i0 + n] += s[:n] * gain


# --------------------------------------------------------------------------- VO
def build_vo():
    bus = np.zeros((N, 2), dtype=np.float32)
    intervals = []
    for key in VO_START:
        x, sr = sf.read(AUDIO / "kokoro" / VOICE / f"{key}.wav", dtype="float32")
        x = to48(x, sr)
        x = filt(x, "high", 78, 2)
        # gentle presence lift without harshness
        x = x + 0.22 * filt(x, "high", 3200, 1)
        # soft-knee level per line
        rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        x = x * (0.085 / rms)
        x = np.tanh(x * 1.6) / 1.6
        t0 = VO_START[key]
        add(bus, x, t0, 1.0)
        intervals.append((t0, t0 + len(x) / SR))
    return bus, intervals


# --------------------------------------------------------------------------- SFX (synth only)
def whoosh(dur=0.65, strength=1.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    nz = rng.normal(0, 1, n)
    lo = filt(nz, "low", 500, 2)
    hi = filt(nz, "high", 1600, 2)
    env = np.sin(np.clip(u, 0, 1) * np.pi) ** 1.6
    sweep = (lo * (1 - u) + hi * u)
    return (sweep * env * 0.45 * strength).astype(np.float32)


def chime(freq=1320.0, dur=0.9, strength=1.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = (np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2.01 * t) + 0.25 * np.sin(2 * np.pi * freq * 2.99 * t))
    return (x * np.exp(-t * 5.5) * 0.20 * strength).astype(np.float32)


def build_sfx():
    bus = np.zeros((N, 2), dtype=np.float32)
    for c in CUTS:
        add(bus, whoosh(0.55, 0.85), c - 0.30, 0.42, pan=rng.uniform(-0.25, 0.25))
    # kinetic accents on key on-screen words
    for tt, fq in [(wt("what2", "thirty") - 0.1, 880), (wt("what3", "long-chain"), 990), (20.35, 740),
                   (39.65, 660), (wt("bio3", "Type"), 880), (wt("bio3", "Type", 1), 990), (wt("bio3", "Type", 2), 880),
                   (wt("ref3", "Harvest"), 740), (101.45, 880), (wt("ref5", "sixty-seven"), 1046), (wt("ref5", "fifteen"), 1174),
                   (wt("ref5", "fifteen", 1), 1318), (wt("ref6", "The"), 660), (wt("app3", "Algal"), 880), (wt("app4", "In"), 740),
                   (wt("end", "Follow"), 1046), (162.0, 1318)]:
        add(bus, chime(fq, 0.85, 0.9), tt, 0.55, pan=0.1)
    return bus


# --------------------------------------------------------------------------- mix
def lufs(x):
    import pyloudnorm as pyln
    return pyln.Meter(SR).integrated_loudness(x.astype(np.float64))


def main():
    vo, intervals = build_vo()
    music, msr = sf.read(AUDIO / "music.wav", dtype="float32")
    if msr != SR:
        raise SystemExit("music.wav must be 48 kHz")
    if len(music) < N:
        music = np.vstack([music, np.zeros((N - len(music), 2), dtype=np.float32)])
    music = music[:N]
    sfx = build_sfx()

    # duck the real music under speech: about -5.7 dB (0.52) with faster attack than release
    duck = np.ones(N, dtype=np.float32)
    target = np.ones(N, dtype=np.float32)
    for (a, b) in intervals:
        i0, i1 = max(0, int((a - 0.08) * SR)), min(N, int((b + 0.12) * SR))
        target[i0:i1] = 0.52
    # smooth one-pole (attack/release asymmetric)
    cur = 1.0
    for i in range(N):
        tg = target[i]
        coeff = 0.0024 if tg < cur else 0.0008
        cur += (tg - cur) * coeff
        duck[i] = cur
    music_duck = music * duck[:, None]

    vo_gain = 1.0
    sfx_gain = 0.80
    mix = vo * vo_gain + music_duck * 1.0 + sfx * sfx_gain
    # master loudness to -14.0 LUFS with a soft ceiling at about -1 dBTP
    l0 = lufs(mix)
    CEIL = 0.70
    for _ in range(4):
        mix *= 10 ** ((-14.0 - lufs(mix)) / 20.0)
        peak = float(np.abs(mix).max())
        if peak > CEIL:
            mix = CEIL * np.tanh(mix / CEIL)
        else:
            break
    l1 = lufs(mix)
    sf.write(AUDIO / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
    sf.write(STEMS / "vo.wav", (vo * vo_gain).astype(np.float32), SR, subtype="PCM_24")
    sf.write(STEMS / "music_duck.wav", (music_duck).astype(np.float32), SR, subtype="PCM_24")
    sf.write(STEMS / "sfx.wav", (sfx * sfx_gain).astype(np.float32), SR, subtype="PCM_24")
    print(f"mix.wav LUFS {l1:.2f} (pre {l0:.2f}) peak {float(np.abs(mix).max()):.3f}")
    # stems loudness for the report
    for name, sig in (("vo", vo * vo_gain), ("music", music), ("music_duck", music_duck), ("sfx", sfx * sfx_gain)):
        print(f"  stem {name:11s} LUFS {lufs(sig):6.2f} peak {float(np.abs(sig).max()):.3f}")


if __name__ == "__main__":
    main()
