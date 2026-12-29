#!/usr/bin/env python3
"""Mix the voiceover, the incompetech music bed (ducked) and Freesound SFX for the film."""
from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np

import film_data as fd

ROOT = fd.ROOT
AUDIO = ROOT / "audio"
ASSETS = ROOT.parents[1] / ".assets"
SR = 48000
DUR = fd.DUR
N = int(SR * DUR)
rng = np.random.default_rng(2912)


def decode(path: Path, ch: int = 2) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", str(ch), "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, ch).astype(np.float32).copy()


def filt(x: np.ndarray, lo: float | None = None, hi: float | None = None) -> np.ndarray:
    n = len(x)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = np.ones_like(f)
    if lo is not None:
        mask *= 1.0 / (1.0 + (lo / np.maximum(f, 1.0)) ** 4)
    if hi is not None:
        mask *= 1.0 / (1.0 + (f / hi) ** 4)
    return np.fft.irfft(spec * mask, n)


def peak(x: np.ndarray, level: float = 0.95) -> np.ndarray:
    m = float(np.max(np.abs(x))) if len(x) else 0.0
    return x * (level / m) if m > 1e-9 else x


def add(bus: np.ndarray, sig: np.ndarray, start: float, gain: float = 1.0, pan: float = 0.0) -> None:
    if len(sig) == 0:
        return
    i0 = int(round(start * SR))
    if i0 >= len(bus):
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), len(bus) - i0)
    if n <= 0:
        return
    ang = (pan + 1.0) * math.pi / 4.0
    gl, gr = gain * math.cos(ang) * math.sqrt(2.0), gain * math.sin(ang) * math.sqrt(2.0)
    if sig.ndim == 1:
        bus[i0:i0 + n, 0] += sig[:n] * gl
        bus[i0:i0 + n, 1] += sig[:n] * gr
    else:
        bus[i0:i0 + n] += sig[:n] * gain


def fade_edges(sig: np.ndarray, a: float = 0.004, r: float = 0.03) -> np.ndarray:
    na, nr = min(len(sig), int(a * SR)), min(len(sig), int(r * SR))
    if sig.ndim == 2:
        if na > 0:
            sig[:na] *= np.linspace(0, 1, na)[:, None]
        if nr > 0:
            sig[-nr:] *= np.linspace(1, 0, nr)[:, None]
    else:
        if na > 0:
            sig[:na] *= np.linspace(0, 1, na)
        if nr > 0:
            sig[-nr:] *= np.linspace(1, 0, nr)
    return sig


def write_wav(path: Path, arr: np.ndarray) -> None:
    arr = np.clip(arr, -0.999, 0.999)
    data = (arr * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data.tobytes())


def trim_len(x: np.ndarray) -> np.ndarray:
    if len(x) >= N:
        return x[:N]
    out = np.zeros((N, 2), dtype=np.float32)
    out[:len(x)] = x
    return out


# ---------------------------------------------------------------------------
# Music bed: "Carefree" by Kevin MacLeod (incompetech.com), CC BY 4.0
# ---------------------------------------------------------------------------
music_raw = decode(ASSETS / "music" / "incompetech" / "carefree.mp3")
music = trim_len(music_raw)
# Let the track breathe: fade in briefly and fade out over the last 3 seconds.
fi = int(0.30 * SR)
music[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
fo_start = int((DUR - 3.2) * SR)
music[fo_start:] *= np.linspace(1.0, 0.0, N - fo_start)[:, None] ** 1.4
music = peak(music, 0.84).astype(np.float32)

# ---------------------------------------------------------------------------
# Voice
# ---------------------------------------------------------------------------
voice_raw = decode(AUDIO / "voiceover-fast.wav")
delay = int(round(fd.VOICE_DELAY * SR))
voice = np.zeros((N, 2), dtype=np.float32)
n_v = min(len(voice_raw), N - delay)
voice[delay:delay + n_v] = voice_raw[:n_v]
for ch in range(2):
    voice[:, ch] = filt(voice[:, ch].astype(np.float64), 80, None).astype(np.float32)
voice = peak(voice, 0.95).astype(np.float32)

# voice activity envelope at 100 Hz for music ducking
hop = SR // 100
vmono = np.abs(voice.mean(axis=1))
env = np.array([vmono[i:i + hop].mean() for i in range(0, N, hop)])
env = np.convolve(env, np.ones(7) / 7.0, mode="same")
activity = np.clip(env / 0.045, 0.0, 1.0)
activity = np.repeat(activity, hop)[:N]
activity = np.pad(activity, (0, N - len(activity)))
music_gain = 0.62 * (1.0 - 0.44 * activity)
mix = voice * 1.0 + music * music_gain[:, None]

# ---------------------------------------------------------------------------
# SFX (Freesound CC0 items from the asset library)
# ---------------------------------------------------------------------------
SFX_DIR = ASSETS / "sfx" / "freesound"
RAW = {
    "whoosh_low": decode(SFX_DIR / "830856_whoosh-low.mp3"),
    "digital": decode(SFX_DIR / "222493_digital-data-whoosh.mp3"),
    "deep": decode(SFX_DIR / "754422_deep-cinematic-impact-3.mp3"),
    "hit": decode(SFX_DIR / "685732_long-hit-reverb.mp3"),
    "swish": decode(SFX_DIR / "393811_swish-single-4.mp3"),
    "button": decode(SFX_DIR / "553077_foley-camera-button.mp3"),
    "keys": decode(SFX_DIR / "432432_cherry-mx-brown-mechanical-keyboard.mp3"),
}


def fx(name: str, start: float, dur: float, gain: float, pan: float = 0.0, at: float = 0.0, fade_in: float = 0.004) -> None:
    i0 = int(at * SR)
    seg = RAW[name][i0:i0 + int(dur * SR)].copy()
    seg = fade_edges(peak(seg, 0.92), fade_in, min(0.12, dur * 0.4))
    add(mix, seg, start, gain, pan)


# Intro movement
fx("digital", 0.02, 0.9, 0.34, -0.2, at=1.2)
fx("deep", 0.0, 1.4, 0.34, 0.0, fade_in=0.002)
fx("whoosh_low", fd.INTRO["free"] - 0.22, 0.5, 0.34, -0.25)
fx("whoosh_low", fd.INTRO["now"] - 0.22, 0.5, 0.32, 0.25)
fx("digital", fd.INTRO["ten"] - 0.25, 0.9, 0.36, 0.0, at=1.2)
fx("deep", fd.INTRO["ten"], 1.4, 0.38, 0.0, fade_in=0.002)
fx("whoosh_low", fd.INTRO["title"] - 0.24, 0.5, 0.36, 0.0)
fx("digital", fd.INTRO["title"], 1.0, 0.34, 0.0, at=1.2)
fx("deep", fd.INTRO["title"], 1.5, 0.44, 0.0, fade_in=0.002)

# Segment hits, card pops, chips and tiles
for p in fd.PROVIDERS:
    s = p["start"]
    fx("whoosh_low", s - 0.22, 0.5, 0.36, -0.2)
    fx("deep", s, 1.3, 0.42 if p.get("winner") else 0.32, 0.0, fade_in=0.002)
    fx("button", s + 0.05, 0.42, 0.30, 0.25)
    for ct in p["chip_times"]:
        fx("swish", ct - 0.02, 0.2, 0.26, -0.3, at=0.02)
    for i, tt in enumerate(p["tile_times"]):
        at = max(tt, s + 0.30 + 0.15 * i)
        fx("keys", at - 0.02, 0.16, 0.22, (-0.25, 0.0, 0.25)[i % 3], at=0.55 + 0.07 * (i % 3))
        fx("swish", at + 0.02, 0.2, 0.22, (-0.2, 0.0, 0.2)[i % 3], at=0.02)
    fx("whoosh_low", p["bcut_time"] - 0.18, 0.45, 0.24, 0.15)
    fx("hit", p["catch_time"] - 0.01, 0.75, 0.42, 0.0, at=0.0, fade_in=0.002)
    fx("deep", p["catch_time"], 0.9, 0.26, 0.0, fade_in=0.002)

# Outro
o = fd.OUTRO
fx("whoosh_low", o["start"] - 0.24, 0.5, 0.38, 0.0)
fx("deep", o["start"], 1.5, 0.40, 0.0, fade_in=0.002)
for key, pan in (("q1", -0.2), ("q2", 0.2), ("q3", -0.2), ("q4", 0.2)):
    fx("swish", o[key] - 0.02, 0.2, 0.28, pan, at=0.02)
fx("deep", o["line"], 1.2, 0.34, 0.0, fade_in=0.002)
fx("whoosh_low", o["follow"] - 0.2, 0.5, 0.34, 0.0)
fx("deep", o["follow"], 1.4, 0.42, 0.0, fade_in=0.002)
fx("button", o["follow"] + 0.12, 0.5, 0.30, 0.0)

# Master: soft limiter, peak normalise
mix = mix.astype(np.float32)
mix = np.tanh(mix * 1.12) / 1.12
mix = peak(mix, 0.94).astype(np.float32)
write_wav(AUDIO / "music.wav", music)
write_wav(AUDIO / "mix.wav", mix)

for label, arr in (("music", music), ("voice", voice), ("mix", mix)):
    rms = float(np.sqrt(np.mean(arr.astype(np.float64) ** 2)))
    print(f"{label}: peak={float(np.max(np.abs(arr))):.3f} rms={rms:.4f} rms_db={20 * math.log10(max(rms, 1e-9)):.1f}")
print("wrote", AUDIO / "music.wav", AUDIO / "mix.wav", "DUR", DUR, "N", N)
