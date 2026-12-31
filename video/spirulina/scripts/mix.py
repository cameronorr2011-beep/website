#!/usr/bin/env python3
"""Final audio mix for the Spirulina advert: VO (Kokoro) + original score + CC0/synth SFX.

Writes audio/mix.wav (48 kHz stereo 24-bit, -14 LUFS, <= -1 dBTP) and audio/mix_stems/*.
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter, resample_poly, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timeline import AUDIO, DUR, VO_START, line_end, BURST_START, BURST_SLICE

REPO = AUDIO.parents[2]
SR = 48000
N = int(round(DUR * SR))
SFX_DIR = REPO / ".assets" / "sfx" / "freesound"
VO_DIR = AUDIO / "kokoro" / "am_michael"


def buf():
    return np.zeros((N, 2), dtype=np.float32)


def add(bus, sig, t, gain=1.0, pan=0.0):
    i0 = int(round(t * SR))
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]; i0 = 0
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


def hp(x, fc=70, order=2):
    return sosfilt(butter(order, fc, btype="high", fs=SR, output="sos"), x).astype(np.float32)


# --------------------------------------------------------------------------- VO
def build_vo():
    bus = buf()
    intervals = []
    for key in VO_START:
        x, sr = sf.read(VO_DIR / f"{key}.wav")
        x = hp(to48(x, sr), 75)
        # trim tail below -50 dB
        e = np.abs(x); idx = np.where(e > 10 ** (-50 / 20))[0]
        if len(idx):
            x = x[: min(len(x), idx[-1] + int(0.05 * SR))]
        rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        target = 10 ** (-20.0 / 20)
        x = x * (target / rms)
        g = {"list": 10 ** (2.5 / 20), "hook1": 10 ** (1.0 / 20), "hook2": 10 ** (1.0 / 20), "logo": 10 ** (0.8 / 20)}.get(key, 1.0)
        # gentle presence EQ for voice
        x = x + 0.25 * hp(x, 3200, 2)
        add(bus, x, VO_START[key], g, 0.0)
        intervals.append((VO_START[key], VO_START[key] + len(x) / SR))
    return bus, intervals


def duck_envelope(intervals, depth=0.58, atk=0.06, rel=0.30):
    rate = 200
    M = int(DUR * rate)
    gate = np.zeros(M, dtype=np.float32)
    for a, b in intervals:
        i0 = int(max(0, (a - 0.12) * rate)); i1 = int(min(DUR, b + 0.18) * rate)
        gate[i0:i1] = 1.0
    ca = 1 - math.exp(-1 / (rate * atk)); cr = 1 - math.exp(-1 / (rate * rel))
    g = 0.0; env = np.zeros(M, dtype=np.float32)
    for i in range(M):
        tgt = gate[i]
        g += (tgt - g) * (ca if tgt > g else cr)
        env[i] = g
    duck = 1 - depth * env
    return np.interp(np.arange(N) / SR, np.arange(M) / rate, duck).astype(np.float32)


# --------------------------------------------------------------------------- SFX
_cache = {}


def sfx_raw(name):
    if name not in _cache:
        x, sr = sf.read(SFX_DIR / name)
        x = to48(x, sr)
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
        _cache[name] = x
    return _cache[name]


def fade_edges(x, a=0.004, r=0.05):
    na, nr = int(a * SR), int(r * SR)
    x = x.copy()
    if na < len(x):
        x[:na] *= np.linspace(0, 1, na) ** 1.5
    if nr < len(x):
        x[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return x


def synth_ding(f=1568.0, dur=0.55):
    n = int(dur * SR); t = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * t) * np.exp(-t / 0.16) + 0.45 * np.sin(2 * math.pi * f * 2.01 * t) * np.exp(-t / 0.09)
         + 0.2 * np.sin(2 * math.pi * f * 3.0 * t) * np.exp(-t / 0.05))
    x *= np.clip(t / 0.002, 0, 1)
    return x.astype(np.float32)


def synth_tick():
    n = int(0.09 * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(5)
    nz = sosfilt(butter(2, [1800, 6500], btype="band", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.012)
    th = np.sin(2 * math.pi * (160 * np.exp(-t / 0.03) + 55) * t) * np.exp(-t / 0.035)
    return ((nz * 0.5 + th * 0.6) * 0.6).astype(np.float32)


def synth_blip(f0, f1, dur=0.16):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(math.pi * t / dur) ** 0.8
    return (x * 0.5).astype(np.float32)


def build_sfx():
    bus = buf()
    # deep impacts + reverb wash
    imp = sfx_raw("754422_deep-cinematic-impact-3.mp3")[: int(3.2 * SR)]
    for t, g in [(0.02, 0.34), (36.60, 0.50), (56.60, 0.40)]:
        add(bus, fade_edges(imp, 0.002, 0.6), t, g)
    wash = sfx_raw("685732_long-hit-reverb.mp3")
    for t, g in [(36.60, 0.55), (56.60, 0.5)]:
        add(bus, fade_edges(wash, 0.02, 1.2), t, g)
    # digital whoosh: slice 0..1.15 s, loudest around +0.45 s -> align peak to cut
    dw = sfx_raw("222493_digital-data-whoosh.mp3")[: int(1.15 * SR)]
    dw = fade_edges(dw, 0.01, 0.2)
    for t, g in [(4.00, 0.34), (8.12, 0.22), (11.50, 0.30), (18.30, 0.32), (23.66, 0.36), (31.88, 0.28), (41.42, 0.30),
                 (45.28, 0.24), (47.38, 0.26), (50.38, 0.28), (53.86, 0.32), (55.60, 0.30), (60.16, 0.20)]:
        add(bus, dw, t - 0.42, g, -0.15 if int(t * 10) % 2 else 0.15)
    # low whooshes (fast) aligned peak at start -> tiny pre-roll
    wl = sfx_raw("830856_whoosh-low.mp3")
    for t, g in [(32.85, 0.30), (33.475, 0.30), (34.10, 0.30), (34.725, 0.30), (35.35, 0.32), (35.90, 0.38),
                 (42.225, 0.30), (42.85, 0.30), (43.475, 0.30), (44.10, 0.30), (44.725, 0.30),
                 (47.16, 0.26), (47.34, 0.28), (45.30, 0.22)]:
        add(bus, wl, t - 0.10, g, 0.2 if int(t * 7) % 2 else -0.2)
    # swishes
    sw = sfx_raw("393811_swish-single-4.mp3")
    burst_gains = [0.26, 0.26, 0.26, 0.28, 0.30, 0.32]   # six flash words before the drop (timeline.py)
    for t, g in [(BURST_START + i * BURST_SLICE, burst_gains[i]) for i in range(6)] + [
                 (4.52, 0.12), (9.66, 0.16), (12.66, 0.12), (13.34, 0.12), (14.08, 0.12), (15.44, 0.12), (16.66, 0.12), (21.08, 0.14), (30.76, 0.12),
                 (36.93, 0.22), (41.60, 0.28), (46.49, 0.18), (48.68, 0.14), (49.99, 0.24), (51.80, 0.16), (52.51, 0.16), (52.97, 0.16),
                 (54.50, 0.16), (60.24, 0.16), (2.74, 0.2), (46.98, 0.16)]:
        add(bus, sw, t - 0.02, g, 0.25 if int(t * 3) % 2 else -0.25)
    # UI clicks
    ck = sfx_raw("553077_foley-camera-button.mp3")[: int(0.24 * SR)]
    ck = fade_edges(ck, 0.002, 0.05)
    for t, g in [(4.55, 0.20), (21.12, 0.22), (50.03, 0.20), (60.32, 0.26)]:
        add(bus, ck, t, g, 0.1)
    # dings for notifications / cards
    for t, f, g in [(2.78, 1568, 0.14), (9.12, 1318, 0.13), (13.38, 1568, 0.13), (14.12, 1760, 0.13), (15.48, 1568, 0.13), (16.70, 2093, 0.13),
                    (30.88, 1568, 0.14), (50.05, 1760, 0.16), (51.83, 1568, 0.12)]:
        add(bus, synth_ding(f), t, g, 0.2 if f > 1700 else -0.15)
    # ticks on kinetic words
    tk = synth_tick()
    for t, g in [(36.95, 0.16), (37.21, 0.16), (37.51, 0.16), (38.37, 0.16), (38.83, 0.16), (39.45, 0.16), (40.11, 0.22),
                 (46.51, 0.18), (51.79, 0.16), (52.51, 0.16), (52.97, 0.18)]:
        add(bus, tk, t, g, 0.0)
    # tiny blips
    add(bus, synth_blip(520, 90, 0.22), 0.55, 0.16, 0.0)
    add(bus, synth_blip(700, 1400, 0.14), 2.74, 0.2, 0.2)
    return bus


# --------------------------------------------------------------------------- master
def soft_limit(x, a=0.62, c=0.885):
    ab = np.abs(x)
    return np.where(ab > a, np.sign(x) * (a + (c - a) * np.tanh((ab - a) / (c - a))), x).astype(np.float32)


def master(mix):
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    for _ in range(4):
        l = meter.integrated_loudness(mix)
        mix = (mix * 10 ** ((-14.0 - l) / 20.0)).astype(np.float32)
        mix = soft_limit(mix)
    return mix, meter.integrated_loudness(mix)


def write24(path, x):
    pcm = np.clip(x, -1, 1)
    i = np.round(pcm * (2 ** 23 - 1)).astype(np.int32)
    b = np.zeros((len(x), 6), dtype=np.uint8)
    for ch in range(2):
        v = i[:, ch]
        b[:, ch * 3 + 0] = v & 0xFF
        b[:, ch * 3 + 1] = (v >> 8) & 0xFF
        b[:, ch * 3 + 2] = (v >> 16) & 0xFF
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        w.writeframes(b.tobytes())


def main():
    music, sr = sf.read(AUDIO / "music.wav")
    assert sr == SR and len(music) >= N - 10
    music = music[:N].astype(np.float32)
    if len(music) < N:
        music = np.vstack([music, np.zeros((N - len(music), 2), dtype=np.float32)])

    vo, intervals = build_vo()
    sfx = build_sfx()
    duck = duck_envelope(intervals)
    # extra: hold music slightly lower in the opening hook line and the question
    music_d = music * duck[:, None] * 0.96
    mix = music_d + vo + sfx * 0.9
    # high-pass at 28 Hz to remove DC/rumble
    for ch in range(2):
        mix[:, ch] = sosfilt(butter(2, 28, btype="high", fs=SR, output="sos"), mix[:, ch]).astype(np.float32)
    mix, lufs = master(mix)
    # ending fade tail (already faded in score, keep safety fade 62.9-63.4)
    fo = int(62.9 * SR)
    mix[fo:] *= np.linspace(1, 0, N - fo)[:, None] ** 1.3
    fi = int(0.008 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]

    write24(AUDIO / "mix.wav", mix)
    stems = AUDIO / "stems"; stems.mkdir(exist_ok=True)
    write24(stems / "vo.wav", np.clip(vo, -1, 1))
    write24(stems / "music_ducked.wav", np.clip(music_d, -1, 1))
    write24(stems / "sfx.wav", np.clip(sfx * 0.9, -1, 1))
    rms = float(np.sqrt(np.mean(mix ** 2)))
    print(f"mix.wav  LUFS {lufs:.2f}  rms {20 * math.log10(rms):.1f} dBFS  peak {np.abs(mix).max():.3f}  dur {len(mix) / SR:.2f}s")
    # section loudness
    for name, a, b in [("hook", 0, 4.3), ("meet", 4.3, 11.75), ("care", 11.75, 18.6), ("systems", 18.6, 24), ("pond", 24, 32),
                       ("build", 32, 36.6), ("drop", 36.6, 45.4), ("ask", 45.4, 56), ("logo", 56, 63.4)]:
        seg = mix[int(a * SR):int(b * SR)]
        print(f"  {name:6s} rms {20 * math.log10(float(np.sqrt(np.mean(seg ** 2))) + 1e-9):6.1f} dBFS")
    # voice audibility: VO rms vs ducked music rms during VO lines
    v_r = 20 * math.log10(float(np.sqrt(np.mean(vo ** 2))) + 1e-9)
    m_r = 20 * math.log10(float(np.sqrt(np.mean(music_d ** 2))) + 1e-9)
    print(f"  vo bus rms {v_r:.1f} dBFS, ducked music rms {m_r:.1f} dBFS")


if __name__ == "__main__":
    main()
