#!/usr/bin/env python3
"""Compose the countdown score locally and mix it with the voiceover and SFX."""
from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio"
SR = 48000
DUR = 58.8
N = int(SR * DUR)
rng = np.random.default_rng(2712)


def secs(duration: float) -> np.ndarray:
    return np.arange(int(round(duration * SR))) / SR


def filt(x: np.ndarray, lo: float | None = None, hi: float | None = None) -> np.ndarray:
    """Zero-phase smooth FFT filter."""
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


def midi(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def fade_edges(sig: np.ndarray, a: float = 0.004, r: float = 0.012) -> np.ndarray:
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


def kick(f0: float = 48.0, dur: float = 0.32, gain: float = 1.0) -> np.ndarray:
    t = secs(dur)
    f = f0 + 120.0 * np.exp(-t * 30.0)
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t * 13.0) * (1 - np.exp(-t * 420.0))
    sig = np.sin(phase) * env + 0.18 * np.sin(2 * phase) * env ** 2
    n0 = int(0.005 * SR)
    sig[:n0] += rng.normal(0, 0.22, n0) * np.linspace(1, 0, n0)
    return fade_edges(peak(sig, 0.98), 0.001, 0.02) * gain


def make_clap(seed: int) -> np.ndarray:
    r = np.random.default_rng(seed)
    t = secs(0.27)
    env = np.zeros_like(t)
    for d, a in ((0.0, 0.75), (0.013, 0.9), (0.028, 1.0)):
        m = t >= d
        env[m] += a * np.exp(-(t[m] - d) * 55.0)
    tail = t >= 0.035
    env[tail] += 0.9 * np.exp(-(t[tail] - 0.035) * 22.0)
    noise = filt(r.normal(0, 1, len(t)), 900, 6200)
    return fade_edges(peak(noise * env, 0.95), 0.001, 0.03)


def make_hat(decay: float, dur: float, seed: int, lo: float = 7000) -> np.ndarray:
    r = np.random.default_rng(seed)
    t = secs(dur)
    noise = filt(r.normal(0, 1, len(t)), lo, None)
    sig = noise * np.exp(-t * decay)
    return fade_edges(peak(sig, 0.9), 0.0005, 0.01)


def make_crash(seed: int, dur: float = 1.6) -> np.ndarray:
    r = np.random.default_rng(seed)
    t = secs(dur)
    l = filt(r.normal(0, 1, len(t)), 2800, 12500) * np.exp(-t * 3.0)
    rr = filt(r.normal(0, 1, len(t)), 2800, 12500) * np.exp(-t * 3.0)
    sig = np.stack([peak(l, 0.85), peak(rr, 0.85)], axis=1)
    return fade_edges(sig, 0.002, 0.2)


def make_tom(freq: float, dur: float = 0.24) -> np.ndarray:
    t = secs(dur)
    f = freq + 70.0 * np.exp(-t * 26.0)
    phase = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(phase) * np.exp(-t * 15.0) + 0.15 * np.sin(2 * phase) * np.exp(-t * 22.0)
    return fade_edges(peak(sig, 0.9), 0.001, 0.03)


def bass808(freq: float, dur: float, style: str = "808") -> np.ndarray:
    t = secs(dur)
    if style == "bouncy":
        f = freq * (1 + 0.35 * np.exp(-t * 38.0))
        phase = 2 * np.pi * np.cumsum(f) / SR
        raw = 0.72 * np.sin(phase) + 0.30 * np.sin(2 * phase) + 0.12 * np.sin(3 * phase)
        raw = filt(raw, None, 900)
        env = (1 - np.exp(-t * 260)) * np.exp(-t * (2.6 / max(dur, 0.2)))
        return fade_edges(peak(raw * env, 0.9), 0.002, 0.03)
    f = freq * (1 + 0.7 * np.exp(-t * 42.0))
    phase = 2 * np.pi * np.cumsum(f) / SR
    raw = 0.82 * np.sin(phase) + 0.22 * np.sin(2 * phase) + 0.08 * np.sin(3 * phase)
    env = (1 - np.exp(-t * 280)) * np.exp(-t * (1.15 / max(dur, 0.25)))
    sig = np.tanh(raw * env * 2.2) / 1.4
    return fade_edges(peak(sig, 0.9), 0.002, 0.04)


def saw_wave(freqs: list[float], dur: float, detune: float = 0.005, harmonics: int = 9, cutoff: float | None = 2600) -> np.ndarray:
    """Warm detuned stereo saw pad."""
    t = secs(dur)
    out = np.zeros((len(t), 2))
    for f in freqs:
        for ch, sign in ((0, -1), (1, 1)):
            ff = f * (1 + sign * detune)
            w = np.zeros_like(t)
            for h in range(1, harmonics + 1):
                if ff * h > 9000:
                    break
                w += np.sin(2 * np.pi * ff * h * t + 0.13 * h) / h
            out[:, ch] += w
    if cutoff:
        out[:, 0] = filt(out[:, 0], 90, cutoff)
        out[:, 1] = filt(out[:, 1], 90, cutoff)
    return out / max(1, len(freqs))


def pad(freqs: list[float], dur: float, attack: float = 0.25, release: float = 0.5, cutoff: float = 2400, level: float = 0.22) -> np.ndarray:
    sig = saw_wave(freqs, dur, cutoff=cutoff)
    t = secs(dur)
    env = np.ones_like(t)
    na, nr = min(len(t), int(attack * SR)), min(len(t), int(release * SR))
    if na:
        env[:na] = np.linspace(0, 1, na) ** 0.8
    if nr:
        env[-nr:] *= np.linspace(1, 0, nr) ** 1.4
    return sig * env[:, None] * level


def stab(freqs: list[float], dur: float = 0.26, cutoff: float = 2400, level: float = 0.25) -> np.ndarray:
    sig = saw_wave(freqs, dur, cutoff=cutoff, harmonics=8)
    t = secs(dur)
    env = (1 - np.exp(-t * 500)) * np.exp(-t * 10.5)
    return sig * env[:, None] * level


def pluck(freq: float, dur: float = 0.36, level: float = 0.25) -> np.ndarray:
    t = secs(dur)
    phase = 2 * np.pi * freq * t
    raw = 0.75 * np.sin(phase) + 0.28 * np.sin(2 * phase) + 0.10 * np.sin(3 * phase)
    raw = filt(raw, None, 3600)
    env = (1 - np.exp(-t * 700)) * np.exp(-t * 8.5)
    return fade_edges(peak(raw * env, 0.85), 0.002, 0.03) * level


def bell(freq: float, dur: float = 1.0, level: float = 0.3, decay: float = 3.2) -> np.ndarray:
    t = secs(dur)
    sig = np.zeros_like(t)
    for mult, amp, d in ((1.0, 1.0, 1.0), (2.01, 0.42, 1.4), (2.76, 0.24, 1.9), (5.4, 0.12, 2.6)):
        sig += amp * np.sin(2 * np.pi * freq * mult * t) * np.exp(-t * decay * d)
    sig *= (1 - np.exp(-t * 900))
    return fade_edges(peak(sig, 0.85), 0.001, 0.05) * level


def riser(dur: float = 0.8) -> np.ndarray:
    t = secs(dur)
    noise = rng.normal(0, 1, len(t))
    noise = filt(noise, 500, 9000)
    env = (t / dur) ** 2.4
    sig = noise * env
    return fade_edges(peak(sig, 0.75), 0.01, 0.01)


# ---------------------------------------------------------------------------
# Arrangement constants
# ---------------------------------------------------------------------------
BPM = 126.0
BEAT = 60.0 / BPM
BAR = 4.0 * BEAT
STEP = BEAT / 4.0

# section starts chosen to sit near the voiceover tier cuts
HARD_START = 3.81
BOUNCY_START = 32.38
FINALE_START = 46.36

PROG = {
    "intro": [([57, 60, 64], 33)],
    "hard": [([57, 60, 64], 33), ([53, 57, 60], 29), ([57, 60, 64], 33), ([55, 59, 62], 31)],
    "bouncy": [([53, 57, 60, 64], 29), ([55, 59, 62, 67], 31), ([57, 60, 64, 67], 33), ([48, 55, 60, 64], 36)],
    "finale": [([48, 55, 60, 64, 67], 36), ([47, 55, 59, 62, 67], 31), ([45, 52, 60, 64, 67], 33), ([41, 53, 57, 60, 64], 29)],
}

drums = np.zeros((N, 2))
melodic = np.zeros((N, 2))
kick_times: list[float] = []

hat_closed = [make_hat(80, 0.055, 11), make_hat(95, 0.05, 12), make_hat(70, 0.06, 13)]
hat_open = [make_hat(22, 0.18, 21), make_hat(26, 0.17, 22)]
claps = [make_clap(31), make_clap(32), make_clap(33)]
crash = make_crash(41)
toms = [make_tom(140), make_tom(110), make_tom(84)]
kick_main = kick(48, 0.33)
kick_light = kick(52, 0.26, 0.8)

nbars = int(math.ceil(DUR / BAR))
for b in range(nbars):
    bar_start = b * BAR
    if bar_start >= DUR:
        break
    section = "intro" if bar_start < HARD_START else "hard" if bar_start < BOUNCY_START else "bouncy" if bar_start < FINALE_START else "finale"
    loop = PROG[section]
    chord_notes, root_midi = loop[(b - (0 if section == "intro" else 0)) % len(loop)] if section != "intro" else loop[0]
    if section == "intro":
        chord_notes, root_midi = ([57, 60, 64], 33) if b == 0 else ([53, 57, 60], 29)
    root = midi(root_midi)

    # --- drums -----------------------------------------------------------
    kick_steps = [0, 6, 8, 11, 14] if section != "intro" else [0, 3, 8, 11, 14]
    if section == "finale":
        kick_steps = [0, 4, 6, 8, 12, 14]
    for s in kick_steps:
        ts = bar_start + s * STEP
        if ts < DUR:
            add(drums, kick_light if section == "intro" and s not in (0, 8) else kick_main, ts, 0.95, 0.0)
            kick_times.append(ts)
    for s in (4, 12):
        ts = bar_start + s * STEP
        if ts < DUR:
            add(drums, claps[(b + s) % len(claps)], ts, 0.78 if section != "finale" else 0.88, -0.06 if s == 4 else 0.06)
    for s in range(16):
        ts = bar_start + s * STEP
        if ts >= DUR:
            break
        if s in (2, 10) and section in ("hard", "bouncy", "finale"):
            add(drums, hat_open[(b + s) % len(hat_open)], ts, 0.34, 0.2 if s == 2 else -0.2)
        else:
            vel = 0.36 if s % 4 == 0 else 0.24 if s % 2 == 0 else 0.16
            if section in ("bouncy", "finale") and s % 4 == 2:
                vel += 0.10
            add(drums, hat_closed[(b + s) % len(hat_closed)], ts, vel, 0.28 if s % 2 else -0.28)
    # snare roll into every fourth bar
    if b % 4 == 3:
        for k, off in enumerate((0.25, 0.5, 0.75)):
            ts = bar_start + (14 + off) * STEP
            if ts < DUR:
                add(drums, claps[k % len(claps)], ts, 0.28 + 0.12 * k, 0.0)
        for k, off in enumerate((13.5, 14.5, 15.5)):
            ts = bar_start + off * STEP
            if ts < DUR:
                add(drums, toms[k], ts, 0.5, (-0.35, 0.0, 0.35)[k])
    if b in (2, 9, 17, 25):
        add(drums, crash, bar_start, 0.42, 0.0)

    # --- bass ------------------------------------------------------------
    if section == "intro":
        add(melodic, bass808(root, 1.55 * BEAT, "808"), bar_start, 0.62)
        add(melodic, bass808(root * 1.5, 0.45 * BEAT, "808"), bar_start + 6 * STEP, 0.45)
        add(melodic, bass808(root, 1.3 * BEAT, "808"), bar_start + 8 * STEP, 0.58)
    elif section == "hard":
        add(melodic, bass808(root, 1.55 * BEAT, "808"), bar_start, 0.66)
        add(melodic, bass808(root, 0.45 * BEAT, "808"), bar_start + 6 * STEP, 0.46)
        add(melodic, bass808(root, 1.0 * BEAT, "808"), bar_start + 8 * STEP, 0.62)
        add(melodic, bass808(root * 1.5, 0.42 * BEAT, "808"), bar_start + 11 * STEP, 0.48)
        add(melodic, bass808(root * 2.0, 0.42 * BEAT, "808"), bar_start + 14 * STEP, 0.46)
    elif section == "bouncy":
        for s, mult, dur in ((0, 1.0, 0.95), (2, 1.0, 0.5), (4, 2.0, 0.45), (6, 1.0, 0.6), (8, 1.5, 0.8), (10, 1.0, 0.5), (12, 2.0, 0.45), (14, 1.0, 0.6)):
            add(melodic, bass808(root * mult, dur * BEAT, "bouncy"), bar_start + s * STEP, 0.58 if mult == 1.0 else 0.46)
    else:  # finale
        for s, mult, dur in ((0, 1.0, 1.3), (4, 2.0, 0.5), (6, 1.0, 0.55), (8, 1.5, 0.95), (12, 2.0, 0.5), (14, 1.0, 0.55)):
            add(melodic, bass808(root * mult, dur * BEAT, "808"), bar_start + s * STEP, 0.6 if mult == 1.0 else 0.46)

    # --- harmony / texture ----------------------------------------------
    if section == "intro":
        if b == 0:
            add(melodic, pad([midi(m + 12) for m in chord_notes], BAR * 0.98, 0.4, 0.7, 1800, 0.18), bar_start, 0.9)
        add(melodic, stab([midi(m + 12) for m in chord_notes], 0.3, 2000, 0.21), bar_start + 12 * STEP, 0.8, 0.15)
    elif section == "hard":
        if b % 2 == 0:
            add(melodic, pad([midi(m + 12) for m in chord_notes], BAR * 2.0, 0.5, 0.9, 1700, 0.14), bar_start, 0.75)
        for s in (0, 6, 10, 14):
            add(melodic, stab([midi(m + 12) for m in chord_notes], 0.24, 1900, 0.20), bar_start + s * STEP, 0.72, -0.2 if s % 4 else 0.2)
        if b % 4 == 3:
            add(melodic, stab([midi(m + 24) for m in chord_notes], 0.16, 3200, 0.14), bar_start + 15 * STEP, 0.8, 0.3)
    elif section == "bouncy":
        add(melodic, pad([midi(m + 12) for m in chord_notes], BAR * 0.98, 0.18, 0.35, 3000, 0.17), bar_start, 0.95)
        for s in (2, 6, 10, 14):
            add(melodic, stab([midi(m + 12) for m in chord_notes], 0.22, 3200, 0.19), bar_start + s * STEP, 0.62, 0.25 if s % 4 else -0.25)
        arp = [chord_notes[0] + 24, chord_notes[1] + 24, chord_notes[2] + 24, chord_notes[1] + 24, chord_notes[-1] + 12, chord_notes[2] + 24, chord_notes[1] + 24, chord_notes[2] + 24]
        for i, note in enumerate(arp):
            add(melodic, pluck(midi(note), 0.34, 0.22), bar_start + i * 2 * STEP, 0.78, -0.35 if i % 2 == 0 else 0.35)
        add(melodic, bell(midi(chord_notes[-1] + 24), 0.9, 0.18, 4.0), bar_start, 0.7, 0.3)
    else:  # finale
        add(melodic, pad([midi(m + 12) for m in chord_notes], BAR * 0.99, 0.14, 0.45, 4200, 0.26), bar_start, 1.0)
        for s in (0, 4, 8, 12):
            add(melodic, stab([midi(m + 12) for m in chord_notes], 0.36, 4200, 0.16), bar_start + s * STEP, 0.55, 0.15 if s in (0, 8) else -0.15)
        arp_notes = [chord_notes[0] + 36, chord_notes[1] + 36, chord_notes[2] + 36, chord_notes[3] + 36,
                     chord_notes[2] + 36, chord_notes[1] + 36, chord_notes[3] + 36, chord_notes[2] + 36]
        for i, note in enumerate(arp_notes):
            add(melodic, bell(midi(note), 1.0, 0.30 if i % 4 == 0 else 0.22, 3.4), bar_start + i * 2 * STEP, 0.9, -0.38 if i % 2 == 0 else 0.38)
            if i in (0, 4):
                add(melodic, pluck(midi(note - 12), 0.5, 0.20), bar_start + i * 2 * STEP, 0.8, 0.25 if i == 0 else -0.25)
        if b % 2 == 1:
            add(melodic, bell(midi(chord_notes[0] + 48), 1.2, 0.15, 3.0), bar_start + 14 * STEP, 0.8, 0.25)

# risers into big moments
for start in (HARD_START, BOUNCY_START, FINALE_START):
    add(drums, riser(0.75), start - 0.75, 0.34, 0.0)

# sidechain ducking for melodic bus from kick times
duck = np.ones(N, dtype=np.float32)
for ts in kick_times:
    i0 = int(round(ts * SR))
    w = int(0.24 * SR)
    i1 = min(N, i0 + w)
    if i0 < N:
        t = np.arange(i1 - i0) / SR
        duck[i0:i1] = np.minimum(duck[i0:i1], 1.0 - 0.50 * np.exp(-t * 15.0))
melodic *= duck[:, None]

music = drums * 0.95 + melodic * 0.95
# master fade in and gentle fade out of the score
mi = int(0.03 * SR)
music[:mi] *= np.linspace(0.0, 1.0, mi)[:, None]
fo_start, fo_end = int((DUR - 2.2) * SR), N
music[fo_start:fo_end] *= np.linspace(1.0, 0.0, fo_end - fo_start)[:, None] ** 1.3
music = peak(music, 0.82).astype(np.float32)

# save music alone for reference
def write_wav(path: Path, arr: np.ndarray) -> None:
    arr = np.clip(arr, -0.999, 0.999)
    data = (arr * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data.tobytes())


write_wav(AUDIO / "music.wav", music)


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).astype(np.float32).copy()


def trim_len(x: np.ndarray) -> np.ndarray:
    if len(x) >= N:
        return x[:N]
    out = np.zeros((N, 2), dtype=np.float32)
    out[:len(x)] = x
    return out


voice = trim_len(decode(AUDIO / "voiceover-fast.wav"))
# clean low rumble, light compression to keep the voice forward
for ch in range(2):
    voice[:, ch] = filt(voice[:, ch].astype(np.float64), 75, None).astype(np.float32)
voice = peak(voice, 0.94).astype(np.float32)

# voice activity envelope at 100 Hz for music ducking
hop = SR // 100
vmono = np.abs(voice.mean(axis=1))
env = np.array([vmono[i:i + hop].mean() for i in range(0, N, hop)])
env = np.convolve(env, np.ones(7) / 7.0, mode="same")
activity = np.clip(env / 0.045, 0.0, 1.0)
activity = np.repeat(activity, hop)[:N]
activity = np.pad(activity, (0, N - len(activity)))
music_gain = 0.58 * (1.0 - 0.42 * activity)
mix = voice * 1.0 + music * music_gain[:, None]

# SFX helpers
SFX = {}
for name in ("whoosh", "impact", "buzzer", "winner-chime", "tick", "bunk-squeak", "air-hiss", "stone-grind", "sad-trombone"):
    SFX[name] = decode(AUDIO / f"{name}.mp3")


def sfx(name: str, at: float, gain: float = 0.3, pan: float = 0.0) -> None:
    add(mix, SFX[name], at, gain, pan)


# tier data: start time, score start, score end, extra hits
TIER_STARTS = [4.20, 8.61, 13.36, 18.08, 23.75, 27.82, 32.77, 37.88, 42.11, 46.36]
SCORE_HITS = [6.26, 10.05, 14.65, 19.50, 25.17, 29.18, 33.98, 39.27, 43.47, 48.09]
for i, (ts, sc) in enumerate(zip(TIER_STARTS, SCORE_HITS)):
    sfx("whoosh", ts - 0.26, 0.40 if i == 9 else 0.33, -0.2)
    sfx("impact", ts, 0.34 if i != 9 else 0.44, 0.0)
    sfx("tick", sc, 0.32, 0.15)
    sfx("impact", sc + 0.46, 0.29, 0.0)

# intro hits and cuts
sfx("impact", 0.0, 0.48, 0.0)
sfx("whoosh", 0.86, 0.34, 0.0)
sfx("impact", 1.08, 0.38, 0.0)
sfx("whoosh", 1.86, 0.36, 0.0)
sfx("impact", 2.09, 0.46, 0.0)
sfx("whoosh", 2.98, 0.34, 0.0)
sfx("impact", 3.22, 0.32, 0.0)

# tier-specific effects
sfx("stone-grind", 13.38, 0.26, -0.2)
sfx("buzzer", 23.22, 0.24, 0.15)          # "Comfortable? No."
sfx("buzzer", 27.16, 0.24, -0.15)         # "You will not."
sfx("bunk-squeak", 34.92, 0.36, 0.2)      # "It squeaks."
sfx("bunk-squeak", 36.58, 0.20, -0.25)    # someone steals the bottom bunk
sfx("air-hiss", 40.56, 0.34, -0.1)        # back on the floor
sfx("sad-trombone", 44.30, 0.22, 0.0)     # springs / crater
sfx("winner-chime", 46.36, 0.42, 0.0)     # winner reveal
sfx("whoosh", 53.34, 0.34, 0.0)
sfx("winner-chime", 53.60, 0.34, 0.0)
sfx("whoosh", 54.42, 0.25, 0.15)
sfx("tick", 56.35, 0.28, 0.0)

# master: soft limiter, peak normalise
mix = mix.astype(np.float32)
mix = np.tanh(mix * 1.12) / 1.12
mix = peak(mix, 0.94).astype(np.float32)
write_wav(AUDIO / "mix.wav", mix)

for label, arr in (("music", music), ("voice", voice), ("mix", mix)):
    rms = float(np.sqrt(np.mean(arr.astype(np.float64) ** 2)))
    print(f"{label}: peak={float(np.max(np.abs(arr))):.3f} rms={rms:.4f} rms_db={20 * math.log10(max(rms, 1e-9)):.1f}")
print("wrote", AUDIO / "music.wav", AUDIO / "mix.wav")
