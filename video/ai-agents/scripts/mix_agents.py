#!/usr/bin/env python3
"""Final audio mix for "How AI agents actually work": VO (Kokoro am_fenrir) + music bed ("Rising Game", Kevin MacLeod, CC BY 4.0, via prep_music.py) + CC0/synth SFX.

Writes audio/mix.wav (48 kHz stereo 24-bit, -14 LUFS, <= -1 dBTP) and stems + audio/mix_info.json.
"""
from __future__ import annotations

import json
import math
import sys
import wave
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import DUR, VO_START

ROOT = HERE.parent
AUDIO = ROOT / "audio"
VO_DIR = AUDIO / "kokoro" / "am_fenrir"
SFX_DIR = Path("/tmp/assets/sfx")
SR = 48000
N = int(round(DUR * SR))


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
        e = np.abs(x); idx = np.where(e > 10 ** (-50 / 20))[0]
        if len(idx):
            x = x[: min(len(x), idx[-1] + int(0.05 * SR))]
        rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        x = x * (10 ** (-20.0 / 20) / rms)
        lead = {"l01": 1.5, "l02": 1.0, "l17": 1.0, "l20": 1.0}.get(key, 0.0)
        x = x * 10 ** (lead / 20)
        x = x + 0.22 * hp(x, 3200, 2)
        add(bus, x, VO_START[key], 1.0, 0.0)
        intervals.append((VO_START[key], VO_START[key] + len(x) / SR))
    return bus, intervals


def duck_envelope(intervals, depth=0.68, atk=0.05, rel=0.30):
    rate = 200
    M = int(DUR * rate)
    gate = np.zeros(M, dtype=np.float32)
    for a, b in intervals:
        i0 = int(max(0, (a - 0.10) * rate)); i1 = int(min(DUR, b + 0.16) * rate)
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


def synth_ding(f=1568.0, dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * t) * np.exp(-t / 0.16) + 0.45 * np.sin(2 * math.pi * f * 2.01 * t) * np.exp(-t / 0.09)
         + 0.2 * np.sin(2 * math.pi * f * 3.0 * t) * np.exp(-t / 0.05))
    x *= np.clip(t / 0.002, 0, 1)
    return x.astype(np.float32)


def synth_blip(f0, f1, dur=0.16):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(math.pi * t / dur) ** 0.8
    return (x * 0.5).astype(np.float32)


def synth_tick():
    n = int(0.09 * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(5)
    nz = sosfilt(butter(2, [1800, 6500], btype="band", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.012)
    th = np.sin(2 * math.pi * (160 * np.exp(-t / 0.03) + 55) * t) * np.exp(-t / 0.035)
    return ((nz * 0.5 + th * 0.6) * 0.6).astype(np.float32)


def build_sfx():
    bus = buf()
    # cinematic impacts (CC0 Freesound 754422) + long reverb hits (685732)
    imp = sfx_raw("754422_deep-cinematic-impact-3.mp3")[: int(3.2 * SR)]
    for t, g in [(0.80, 0.30), (24.20, 0.18), (44.30, 0.16), (67.40, 0.30), (73.20, 0.22), (84.40, 0.32)]:
        add(bus, fade_edges(imp, 0.002, 0.6), t, g)
    wash = sfx_raw("685732_long-hit-reverb.mp3")
    for t, g in [(54.40, 0.26), (67.40, 0.28), (84.40, 0.38)]:
        add(bus, fade_edges(wash, 0.02, 1.2), t, g)
    # digital data whoosh (222493) arriving on the big 3D cuts
    dw = fade_edges(sfx_raw("222493_digital-data-whoosh.mp3")[: int(1.15 * SR)], 0.01, 0.2)
    for t, g in [(2.80, 0.26), (7.20, 0.22), (20.60, 0.20), (24.20, 0.24), (28.80, 0.16), (39.60, 0.24), (44.30, 0.24),
                 (54.40, 0.32), (57.60, 0.18), (62.90, 0.26), (73.20, 0.22), (80.40, 0.30)]:
        add(bus, dw, t - 0.42, g, -0.15 if int(t * 10) % 2 else 0.15)
    # swishes on real-footage cuts (393811)
    sw = fade_edges(sfx_raw("393811_swish-single-4.mp3")[: int(0.5 * SR)], 0.003, 0.1)
    for t, g in [(5.60, 0.13), (10.20, 0.12), (11.80, 0.12), (13.40, 0.14), (16.00, 0.12), (18.30, 0.12), (22.60, 0.12),
                 (27.00, 0.11), (31.60, 0.11), (33.40, 0.12), (38.40, 0.12), (42.80, 0.11), (47.30, 0.12), (49.00, 0.12),
                 (50.70, 0.12), (52.30, 0.13), (60.60, 0.13), (66.10, 0.12), (69.60, 0.12), (71.40, 0.12), (76.20, 0.11),
                 (77.60, 0.11), (79.00, 0.12), (84.40, 0.16)]:
        add(bus, sw, t - 0.03, g, 0.25 if int(t * 3) % 2 else -0.25)
    # CC0 mechanical keyboard typing (432432) under the real typing shots
    kb = sfx_raw("432432_cherry-mx-brown-mechanical-keyboard.mp3")
    for t0, t1, g, pan in [(0.0, 0.80, 0.20, 0.0), (5.60, 7.20, 0.13, -0.1), (10.20, 13.40, 0.12, 0.1), (27.00, 28.80, 0.12, -0.1),
                           (31.60, 33.40, 0.11, 0.1), (42.80, 44.30, 0.12, 0.0), (60.60, 62.90, 0.13, 0.05), (76.20, 77.60, 0.11, -0.05)]:
        n = int((t1 - t0) * SR)
        seg = np.tile(kb, n // len(kb) + 1)[:n]
        seg = fade_edges(seg, 0.02, 0.05)
        add(bus, seg, t0, g, pan)
    # gentle robot servo whir under the real robot shots (synth: band-noise + slow chirp)
    rng = np.random.default_rng(11)
    def servo(dur):
        n = int(dur * SR); t = np.arange(n) / SR
        f = 240 + 60 * np.sin(2 * math.pi * 0.7 * t)
        tone = np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.25
        wh = sosfilt(butter(2, [300, 1400], btype="band", fs=SR, output="sos"), rng.normal(0, 1, n)) * 0.18
        env = np.sin(math.pi * t / dur) ** 0.5
        return ((tone + wh) * env * 0.5).astype(np.float32)
    for t0, d, g in [(13.40, 2.6, 0.16), (79.00, 1.4, 0.16)]:
        add(bus, servo(d), t0, g, 0.1)
    # loop-station ticks (PLAN / ACT / OBSERVE / REPEAT at 56.59, 57.15, 57.65, 57.89) + D6b scan
    for i, (t, f) in enumerate([(56.59, 1568), (57.15, 1318), (57.65, 1760), (57.89, 2093)]):
        add(bus, synth_ding(f), t, 0.17, 0.25 if i % 2 else -0.25)
        add(bus, synth_tick(), t, 0.14)
    add(bus, synth_blip(700, 1400, 0.14), 59.50, 0.16, 0.15)
    # context tank: rising ticks while it fills (39.6-42.8), alarm bleeps while it overflows (45.1-46.5)
    tk = synth_tick()
    for k in range(8):
        add(bus, tk, 39.75 + k * 0.37, 0.10, -0.2 + 0.05 * k)
    for k, t in enumerate([45.05, 45.45, 45.85, 46.25]):
        add(bus, synth_blip(880, 660, 0.20), t, 0.16, 0.25)
    add(bus, synth_blip(520, 70, 0.24), 46.95, 0.24, 0.0)          # core browns out (D5b t=2.65)
    add(bus, synth_blip(180, 60, 0.30), 67.45, 0.26, 0.0)          # failure slam
    add(bus, synth_blip(300, 1200, 0.26), 75.25, 0.20, 0.05)       # core re-ignites in D7b
    add(bus, synth_tick(), 77.05, 0.14)                            # brake release / restart
    return bus


# --------------------------------------------------------------------------- master
def soft_limit(x, a=0.62, c=0.885):
    ab = np.abs(x)
    return np.where(ab > a, np.sign(x) * (a + (c - a) * np.tanh((ab - a) / (c - a))), x).astype(np.float32)


def master(mix, target=-14.0):
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    for _ in range(5):
        l = meter.integrated_loudness(mix)
        mix = (mix * 10 ** ((target - l) / 20.0)).astype(np.float32)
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
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        w.writeframes(b.tobytes())


def true_peak_db(x):
    """4x oversampled peak estimate (dBFS)."""
    out = 0.0
    for ch in range(x.shape[1]):
        y = resample_poly(x[:, ch], 4, 1)
        out = max(out, float(np.max(np.abs(y))))
    return 20 * math.log10(out + 1e-12)


def main():
    AUDIO.mkdir(parents=True, exist_ok=True)
    stems = AUDIO / "stems"; stems.mkdir(exist_ok=True)
    music, sr = sf.read(AUDIO / "music.wav")
    assert sr == SR and len(music) >= N - 10, (sr, len(music))
    music = music[:N].astype(np.float32)
    if len(music) < N:
        music = np.vstack([music, np.zeros((N - len(music), 2), dtype=np.float32)])
    vo, intervals = build_vo()
    sfx = build_sfx()
    duck = duck_envelope(intervals)
    music_d = music * duck[:, None] * 0.98
    mix = music_d + vo + sfx * 0.92
    for ch in range(2):
        mix[:, ch] = sosfilt(butter(2, 28, btype="high", fs=SR, output="sos"), mix[:, ch]).astype(np.float32)
    mix, lufs = master(mix)
    # end fade (last 0.35 s) and start fade (10 ms)
    fi = int(0.01 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(0.35 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.2
    tp = true_peak_db(mix)
    write24(AUDIO / "mix.wav", mix)
    write24(stems / "music_ducked.wav", music_d)
    write24(stems / "vo.wav", vo)
    write24(stems / "sfx.wav", sfx * 0.92)
    info = {
        "duration_s": round(len(mix) / SR, 3),
        "integrated_lufs": round(float(lufs), 2),
        "sample_peak_dbfs": round(20 * math.log10(float(np.max(np.abs(mix))) + 1e-12), 2),
        "true_peak_dbtp_estimate": round(tp, 2),
        "vo_intervals": [(round(a, 2), round(b, 2)) for a, b in intervals],
        "vo_text_count": len(VO_START),
        "music_stem_lufs": round(float(__import__("pyloudnorm").Meter(SR).integrated_loudness(music)), 2),
        "sfx": "CC0 Freesound clips 754422, 685732, 222493, 393811, 432432 + original synth blips/ticks/servo",
    }
    (AUDIO / "mix_info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
