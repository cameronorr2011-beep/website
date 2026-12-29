#!/usr/bin/env python3
"""Final audio mix: Kokoro voiceover + original score + ambience and SFX.

Writes audio/mix.wav (48 kHz stereo 24-bit, -14 LUFS, <= -1 dBTP) and stems in audio/stems/.
Ambience beds come from the CC0 Freesound files in the project asset library
(.assets/sfx/freesound) and from simple noise synthesis; no third-party music.
"""
from __future__ import annotations

import math
import sys
import wave
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import AUDIO, DUR, VO_START, SHOTS, line_words

REPO = AUDIO.parents[2]
SR = 48000
N = int(round(DUR * SR))
SFX_DIR = REPO / ".assets" / "sfx" / "freesound"
VO_DIR = AUDIO / "vo" / "bm_george"
SHOT = {s[0]: (s[1], s[2]) for s in SHOTS}
rng = np.random.default_rng(412)


def buf():
    return np.zeros((N, 2), dtype=np.float32)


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
        bus[i0:i0 + n] += s * gain


def to48(x, sr):
    x = np.asarray(x, dtype=np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        g = math.gcd(SR, sr)
        x = resample_poly(x, SR // g, sr // g).astype(np.float32)
    return x


def filt(x, kind, fc, order=2):
    if isinstance(fc, (list, tuple)):
        return sosfilt(butter(order, fc, btype=kind, fs=SR, output="sos"), x).astype(np.float32)
    return sosfilt(butter(order, fc, btype=kind, fs=SR, output="sos"), x).astype(np.float32)


def fade_edges(x, a=0.05, r=0.06):
    na, nr = min(len(x), int(a * SR)), min(len(x), int(r * SR))
    x = x.copy()
    if na:
        x[:na] *= np.linspace(0, 1, na) ** 1.4
    if nr:
        x[-nr:] *= np.linspace(1, 0, nr) ** 1.4
    return x


# --------------------------------------------------------------------------- VO
def build_vo():
    bus = buf()
    intervals = []
    for key in VO_START:
        x, sr = sf.read(VO_DIR / f"{key}.wav")
        x = filt(to48(x, sr), "high", 75)
        e = np.abs(x)
        idx = np.where(e > 10 ** (-50 / 20))[0]
        if len(idx):
            x = x[: min(len(x), idx[-1] + int(0.06 * SR))]
        rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        x = x * (10 ** (-20.5 / 20) / rms)
        x = x + 0.22 * filt(x, "high", 3000)
        # gentle warmth on the low end of the voice
        x = x + 0.12 * filt(x, "low", 180)
        x = fade_edges(x, 0.006, 0.04)
        g = {"hook": 10 ** (0.8 / 20), "close1": 10 ** (0.4 / 20)}.get(key, 1.0)
        add(bus, x, VO_START[key], g, 0.0)
        intervals.append((VO_START[key], VO_START[key] + len(x) / SR))
    return bus, intervals


def duck_envelope(intervals, depth=0.56, atk=0.07, rel=0.32):
    rate = 200
    M = int(DUR * rate)
    gate = np.zeros(M, dtype=np.float32)
    for a, b in intervals:
        i0 = int(max(0, (a - 0.14) * rate)); i1 = int(min(DUR, b + 0.2) * rate)
        gate[i0:i1] = 1.0
    ca = 1 - math.exp(-1 / (rate * atk)); cr = 1 - math.exp(-1 / (rate * rel))
    g = 0.0
    env = np.zeros(M, dtype=np.float32)
    for i in range(M):
        tgt = gate[i]
        g += (tgt - g) * (ca if tgt > g else cr)
        env[i] = g
    duck = 1 - depth * env
    return np.interp(np.arange(N) / SR, np.arange(M) / rate, duck).astype(np.float32)


# --------------------------------------------------------------------------- sources
_cache = {}


def fsfx(name):
    if name not in _cache:
        x, sr = sf.read(SFX_DIR / name)
        x = to48(x, sr)
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
        _cache[name] = x
    return _cache[name]


def noise(n, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    return r.normal(0, 1, n).astype(np.float32)


def slow_lfo(n, period, lo=0.0, hi=1.0, phase=0.0, seed=0):
    """Smooth slow oscillation in [lo, hi]."""
    r = np.random.default_rng(seed)
    t = np.arange(n) / SR
    out = np.zeros(n, dtype=np.float32)
    for k in range(1, 5):
        out += (r.uniform(0.4, 1.0) / k) * np.sin(2 * math.pi * (k / period) * t + r.uniform(0, 6.28) + phase * k)
    out = (out - out.min()) / (out.max() - out.min() + 1e-9)
    return (lo + (hi - lo) * out).astype(np.float32)


def wind(dur, band=(180, 900), period=6.0, seed=1, airy=0.25):
    n = int(dur * SR)
    base = filt(noise(n, seed), "band", list(band))
    lfo = slow_lfo(n, period, 0.25, 1.0, seed=seed)
    hi = filt(noise(n, seed + 7), "band", [max(band[1], 1800), 5200]) * airy
    return fade_edges((base * lfo + hi * lfo * lfo) * 0.5)


def clip_at(x, a, b):
    i0, i1 = int(a * SR), int(b * SR)
    seg = x[i0:i1]
    if len(seg) == 0:
        return seg
    return fade_edges(seg.copy(), 0.18, 0.3)


# --------------------------------------------------------------------------- ambience
def build_amb():
    bus = buf()
    lake = fsfx("700637_calm-lakeside-morning.mp3")
    rain = fsfx("584945_rain-loop-1.mp3")

    # cliff: sea wash, wind in the grass
    a, b = SHOT["cliff"]
    seg = fade_edges(filt(lake[: int((b - a + 0.6) * SR)], "low", 3200), 0.4, 0.6)
    add(bus, seg, a, 0.30)
    add(bus, clip_at(wind(b - a + 0.4, (220, 1100), 5.5, 11), a, b + 0.1), a, 0.16)

    # rain: steady rain on glass + low storm rumble
    a, b = SHOT["rain"]
    seg = fade_edges(filt(rain[int(4 * SR): int(4 * SR) + int((b - a + 0.5) * SR)], "low", 6500), 0.25, 0.5)
    add(bus, seg, a, 0.36)
    add(bus, clip_at(filt(wind(b - a + 0.4, (60, 320), 4.0, 21, airy=0.0), "low", 600), a, b + 0.1), a, 0.30)

    # aurora: cold hush, soft wind in the pines
    a, b = SHOT["aurora"]
    add(bus, clip_at(wind(b - a + 0.4, (260, 1400), 7.0, 31, airy=0.4), a, b + 0.1), a, 0.17)
    add(bus, clip_at(filt(wind(b - a + 0.4, (60, 300), 5.0, 33, airy=0.0), "low", 500), a, b + 0.1), a, 0.26)

    # neon: city hum + light rain on the terrace
    a, b = SHOT["neon"]
    n = int((b - a + 0.4) * SR)
    t = np.arange(n) / SR
    hum = (np.sin(2 * math.pi * 55 * t) * 0.5 + np.sin(2 * math.pi * 82.5 * t + 0.6) * 0.3 + np.sin(2 * math.pi * 110 * t + 1.1) * 0.2)
    hum *= 0.55 + 0.45 * slow_lfo(n, 3.1, 0, 1, seed=41)
    add(bus, clip_at((hum * 0.30).astype(np.float32) + wind(b - a + 0.4, (80, 500), 3.5, 43, airy=0.05) * 0.42, a, b + 0.1), a, 0.34)
    seg = fade_edges(filt(rain[int(30 * SR): int(30 * SR) + int((b - a + 0.4) * SR)], "band", [900, 6500]), 0.25, 0.4)
    add(bus, seg, a, 0.15)

    # desert: dry night wind, very wide
    a, b = SHOT["desert"]
    add(bus, clip_at(wind(b - a + 0.4, (140, 700), 8.0, 51, airy=0.12), a, b + 0.1), a, 0.20)
    add(bus, clip_at(filt(wind(b - a + 0.4, (50, 220), 6.0, 53, airy=0.0), "low", 400), a, b + 0.1), a, 0.24)

    # lagoon: water lapping, light breeze
    a, b = SHOT["lagoon"]
    seg = fade_edges(filt(lake[int(8 * SR): int(8 * SR) + int((b - a + 0.5) * SR)], "low", 4500), 0.35, 0.5)
    add(bus, seg, a, 0.36)
    add(bus, clip_at(wind(b - a + 0.4, (300, 1500), 4.5, 61, airy=0.3), a, b + 0.1), a, 0.10)

    # home: soft morning air and distant water, lighter
    a, b = SHOT["home"]
    seg = fade_edges(filt(lake[int(22 * SR): int(22 * SR) + int((b - a + 0.5) * SR)], "low", 2600), 0.6, 0.6)
    add(bus, seg, a, 0.22)
    add(bus, clip_at(wind(b - a + 0.4, (250, 1200), 5.0, 71, airy=0.35), a, b + 0.1), a, 0.12)

    # close: air fades away under the final chord
    a, b = SHOT["close"]
    add(bus, clip_at(wind(b - a + 0.2, (180, 800), 6.0, 81, airy=0.15), a, b), a, 0.12)
    return bus


# --------------------------------------------------------------------------- transitions and accents
def chime(freqs, dur=2.6, decay=0.9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n, dtype=np.float32)
    for i, f in enumerate(freqs):
        x += (np.sin(2 * math.pi * f * t) * np.exp(-t / (decay / (1 + 0.35 * i))) * (0.6 / (1 + 0.5 * i))).astype(np.float32)
        x += (np.sin(2 * math.pi * f * 2.01 * t) * np.exp(-t / (decay * 0.35)) * (0.22 / (1 + 0.5 * i))).astype(np.float32)
    x *= np.clip(t / 0.004, 0, 1)
    return fade_edges(x.astype(np.float32), 0.002, 0.3)


def build_sfx():
    bus = buf()
    imp = fade_edges(fsfx("754422_deep-cinematic-impact-3.mp3")[: int(4.2 * SR)], 0.002, 0.9)
    wash = fade_edges(fsfx("685732_long-hit-reverb.mp3"), 0.02, 1.6)
    # opening hit, the number-one lift, the final resolve
    add(bus, imp, 0.00, 0.30)
    add(bus, imp, SHOT["lagoon"][0], 0.40)
    add(bus, wash, SHOT["lagoon"][0], 0.42)
    add(bus, imp, 66.35, 0.26)
    add(bus, wash, 66.35, 0.44)
    # soft low whooshes on every cut
    wl = fade_edges(fsfx("830856_whoosh-low.mp3"), 0.01, 0.05)
    for key, (s, e) in SHOT.items():
        if key == "cliff":
            continue
        g = {"home": 0.16}.get(key, 0.2)
        add(bus, wl, s - 0.16, g, 0.15 if s % 2 else -0.15)
    # airy swishes: title words and closing list numbers
    sw = fade_edges(fsfx("393811_swish-single-4.mp3"), 0.004, 0.03)
    for key, word, nth, g, pan in [
        ("close2", "one:", 0, 0.16, -0.2), ("close2", "two:", 0, 0.16, 0.2), ("close2", "three:", 0, 0.16, -0.2),
        ("close2", "four:", 0, 0.16, 0.2), ("close2", "five:", 0, 0.16, -0.2), ("close2", "six:", 0, 0.18, 0.2),
    ]:
        ws = line_words(key)
        for w, s, e in ws:
            if w.lower() == word:
                add(bus, sw, s - 0.04, g, pan)
                break
    # bell chime on the final resolve and one soft sparkle on the title
    add(bus, chime([1174.7, 1480.0, 1760.0, 2349.3], 3.2, 1.1), 66.35, 0.13, 0.0)
    add(bus, chime([1174.7, 1760.0], 1.8, 0.6), 0.32, 0.05, 0.1)
    return bus


# --------------------------------------------------------------------------- master
def soft_limit(x, a=0.62, c=0.885):
    ab = np.abs(x)
    return np.where(ab > a, np.sign(x) * (a + (c - a) * np.tanh((ab - a) / (c - a))), x).astype(np.float32)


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
    music, sr = sf.read(AUDIO / "music.wav")
    assert sr == SR and len(music) >= N - 10
    music = music[:N].astype(np.float32)

    vo, intervals = build_vo()
    amb = build_amb()
    fx = build_sfx()
    duck_lo = duck_envelope(intervals, depth=0.56)
    duck_amb = duck_envelope(intervals, depth=0.30)
    duck_fx = duck_envelope(intervals, depth=0.25)
    music_d = music * duck_lo[:, None] * 0.98
    amb_d = amb * duck_amb[:, None] * 0.92
    fx_d = fx * duck_fx[:, None] * 0.92
    mix = music_d + vo + amb_d + fx_d
    for ch in range(2):
        mix[:, ch] = filt(mix[:, ch], "high", 28)

    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    for _ in range(5):
        l = meter.integrated_loudness(mix)
        mix = (mix * 10 ** ((-14.0 - l) / 20.0)).astype(np.float32)
        mix = soft_limit(mix)
    lufs = meter.integrated_loudness(mix)
    fo = int((DUR - 0.45) * SR)
    mix[fo:] *= np.linspace(1, 0, N - fo)[:, None] ** 1.3
    fi = int(0.008 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]

    write24(AUDIO / "mix.wav", mix)
    stems = AUDIO / "stems"; stems.mkdir(exist_ok=True)
    write24(stems / "vo.wav", np.clip(vo, -1, 1))
    write24(stems / "music_ducked.wav", np.clip(music_d, -1, 1))
    write24(stems / "ambience.wav", np.clip(amb_d, -1, 1))
    write24(stems / "sfx.wav", np.clip(fx_d, -1, 1))
    rms = float(np.sqrt(np.mean(mix ** 2)))
    peak = float(np.max(np.abs(mix)))
    print(f"mix.wav  LUFS {lufs:.2f}  rms {20 * math.log10(rms):.1f} dBFS  peak {peak:.3f} ({20 * math.log10(peak):.2f} dBFS)  dur {len(mix) / SR:.2f}s")
    for key, (a, b) in SHOT.items():
        segm = mix[int(a * SR):int(b * SR):]
        segv = vo[int(a * SR):int(b * SR):]
        print(f"  {key:7s} mix rms {20 * math.log10(float(np.sqrt(np.mean(segm ** 2))) + 1e-9):6.1f} dBFS | vo rms {20 * math.log10(float(np.sqrt(np.mean(segv ** 2))) + 1e-9):6.1f}")
    print("  vo bus rms %.1f, ducked music rms %.1f, amb %.1f, fx %.1f" % tuple(
        20 * math.log10(float(np.sqrt(np.mean(x ** 2))) + 1e-9) for x in (vo, music_d, amb_d, fx_d)))


if __name__ == "__main__":
    main()
