#!/usr/bin/env python3
"""Original synthesised score for "How AI agents actually work" (88.2 s, 100 BPM).

Everything is generated in this script (no samples, no third-party music, no
licence needed); the piece is an original composition written for this film.
Grid: bar = 2.4 s. Sections follow the cut:
  0.0-7.2    cold open + ignition
  7.2-24.0   machine groove (tools)
  24.0-38.4  memory (lighter)
  38.4-55.2  context build (tension)
  55.2-67.2  loop drop
  67.2-73.2  failure breakdown
  73.2-84.0  fix / rebuild
  84.0-88.2  final resolve + end card

Writes video/ai-agents/audio/music.wav (48 kHz stereo 24-bit).
"""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audio"
SR = 48000
DUR = 88.2
N = int(round(SR * DUR))
BPM = 100.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
DROP_T = 55.2
FINAL_T = 84.0
rng = np.random.default_rng(4127)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(name: str) -> int:
    i = 1
    while i < len(name) and name[i] in "#b":
        i += 1
    return 12 * (int(name[i:]) + 1) + NOTE[name[:i]]


def hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12.0)


def buf() -> np.ndarray:
    return np.zeros((N, 2), dtype=np.float32)


def add(bus: np.ndarray, sig: np.ndarray, t: float, gain: float = 1.0, pan: float = 0.0) -> None:
    if len(sig) == 0:
        return
    i0 = int(round(t * SR))
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    if n <= 0:
        return
    if sig.ndim == 1:
        ang = (pan + 1.0) * math.pi / 4.0
        bus[i0:i0 + n, 0] += sig[:n] * gain * math.cos(ang) * 1.4142
        bus[i0:i0 + n, 1] += sig[:n] * gain * math.sin(ang) * 1.4142
    else:
        bus[i0:i0 + n] += sig[:n] * gain


# --------------------------------------------------------------------------- piano
def piano_note(m: float, dur: float, vel: float = 0.8) -> np.ndarray:
    f0 = hz(m)
    n = int((dur + 1.5) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    B = 0.00035 * (1 + (m - 60) * 0.01)
    bright = 0.55 + 0.45 * vel
    for k in range(1, 13):
        fk = k * f0 * math.sqrt(1 + B * k * k)
        if fk > 15000:
            break
        amp = (1.0 / k ** (1.40 - 0.28 * bright)) * (0.6 + 0.4 * math.sin(k * 1.7) ** 2) * math.exp(-fk / 12000.0)
        tau = (1.05 + 0.85 * (60.0 / f0) ** 0.25) / (1 + 0.22 * k)
        sig += amp * np.exp(-t / tau) * np.sin(2 * math.pi * fk * t + rng.uniform(0, 0.3))
    nt = int(0.012 * SR)
    th = rng.normal(0, 1, nt) * np.exp(-np.arange(nt) / (0.0025 * SR))
    th = sosfilt(butter(2, [600, 4500], btype="band", fs=SR, output="sos"), th)
    sig[:nt] += 0.22 * th / (np.max(np.abs(th)) + 1e-9)
    att = int(0.004 * SR)
    sig[:att] *= np.linspace(0, 1, att) ** 0.7
    cut = int(dur * SR)
    if cut < n:
        env = np.ones(n)
        env[cut:] = np.exp(-np.arange(n - cut) / (0.12 * SR))
        sig *= env
    return (sig * vel * 0.17).astype(np.float32)


# --------------------------------------------------------------------------- strings
def string_note(m: float, dur: float, attack: float = 0.7, release: float = 0.9, bright: float = 1.0, voices: int = 4) -> np.ndarray:
    f0 = hz(m if isinstance(m, (int, float)) else midi(m))
    n = int((dur + release + 0.05) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)
    for v in range(voices):
        det = (v - (voices - 1) / 2) / ((voices - 1) / 2 + 1e-9) * 0.0062
        vib = 0.0030 * np.sin(2 * math.pi * (4.6 + 0.35 * v) * t + v * 1.7) * np.clip(t / 1.2, 0, 1)
        phase = 2 * math.pi * f0 * (1 + det) * np.cumsum(1 + vib) / SR + v * 2.1
        maxk = int(min(34, 9000 / f0))
        for k in range(1, maxk + 1):
            out += np.sin(k * phase) / k
    env = np.ones(n)
    na = max(1, int(attack * SR))
    env[:na] = (np.arange(na) / na) ** 1.6
    nr = max(1, int(release * SR))
    env[-nr:] *= (1 - np.arange(nr) / nr) ** 1.5
    out = np.tanh(out * 0.30) * env
    cutoff = min(10000, 2500 + 2100 * bright)
    out = sosfilt(butter(2, cutoff, btype="low", fs=SR, output="sos"), out)
    out = sosfilt(butter(2, 90, btype="high", fs=SR, output="sos"), out)
    return (out * 0.088).astype(np.float32)


def strings_chord(bus, chord, t, dur, gain=1.0, attack=0.7, release=0.9, bright=1.0, width=0.55):
    for i, nm in enumerate(chord):
        pan = (i / max(1, len(chord) - 1) - 0.5) * 2 * width
        add(bus, string_note(midi(nm), dur, attack, release, bright), t, gain, pan)
    add(bus, string_note(midi(chord[0]) - 12, dur, attack * 1.2, release, bright * 0.6), t, gain * 0.7, 0.0)


# --------------------------------------------------------------------------- drums + fx
def kick(vel: float = 1.0) -> np.ndarray:
    n = int(0.40 * SR)
    t = np.arange(n) / SR
    f = 46 + 95 * np.exp(-t / 0.032)
    body = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.15)
    click = rng.normal(0, 1, n) * np.exp(-t / 0.004) * 0.25
    click = sosfilt(butter(2, 2500, btype="low", fs=SR, output="sos"), click)
    return (np.tanh((body + click) * 1.6) * vel * 0.85).astype(np.float32)


def clap(vel: float = 1.0) -> np.ndarray:
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, [900, 4200], btype="band", fs=SR, output="sos"), rng.normal(0, 1, n))
    env = np.zeros(n)
    for d in (0.0, 0.011, 0.023):
        i = int(d * SR)
        seg = np.exp(-np.arange(n - i) / (0.012 * SR))
        env[i:] += seg[:n - i] * (0.7 if d < 0.02 else 1.0)
    env += np.exp(-t / 0.10) * 0.55
    body = np.sin(2 * math.pi * 185 * t) * np.exp(-t / 0.05) * 0.35
    return ((noise * env * 0.55 + body) * vel * 0.55).astype(np.float32)


def snare(vel: float = 1.0) -> np.ndarray:
    n = int(0.20 * SR)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, [1400, 6000], btype="band", fs=SR, output="sos"), rng.normal(0, 1, n))
    tone = np.sin(2 * math.pi * (175 + 40 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.06)
    return ((noise * np.exp(-t / 0.07) * 0.55 + tone * 0.5) * vel * 0.5).astype(np.float32)


def hat(open_: bool = False, vel: float = 1.0) -> np.ndarray:
    dec = 0.10 if open_ else 0.026
    n = int((dec * 5) * SR)
    t = np.arange(n) / SR
    x = sosfilt(butter(2, 6500, btype="high", fs=SR, output="sos"), rng.normal(0, 1, n))
    env = np.exp(-t / dec) * np.clip(t / 0.002, 0, 1)
    return (x * env * vel * 0.42).astype(np.float32)


def sub_note(m: float, dur: float, gain: float = 1.0) -> np.ndarray:
    f = hz(m)
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.02) * np.minimum(1, np.maximum(0, (dur - t)) / 0.08)
    x = np.sin(2 * math.pi * f * t) + 0.22 * np.sin(2 * math.pi * 2 * f * t + 0.4)
    return (np.tanh(x * 0.9) * env * 0.40 * gain).astype(np.float32)


def riser(dur: float, gain: float = 1.0, f0: float = 180.0, f1: float = 5200.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    lo = sosfilt(butter(2, [200, 1200], btype="band", fs=SR, output="sos"), noise)
    mid = sosfilt(butter(2, [1000, 3800], btype="band", fs=SR, output="sos"), noise)
    hi = sosfilt(butter(2, [3000, 11000], btype="band", fs=SR, output="sos"), noise)
    u = (t / dur) ** 1.5
    x = lo * (1 - u) * 0.9 + mid * np.sin(u * math.pi) * 0.8 + hi * u
    x = x * (t / dur) ** 2.2
    fr = f0 * (f1 / f0) ** (t / dur)
    tone = np.sin(2 * math.pi * np.cumsum(fr) / SR) * (t / dur) ** 2.5 * 0.20
    return ((x * 0.40 + tone) * gain).astype(np.float32)


def impact(gain: float = 1.0) -> np.ndarray:
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    f = 34 + 60 * np.exp(-t / 0.06)
    boom = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    nz = sosfilt(butter(2, 500, btype="low", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.25) * 0.6
    crash = sosfilt(butter(2, 3800, btype="high", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.75) * 0.15
    return (np.tanh((boom + nz + crash) * 1.3) * gain * 0.9).astype(np.float32)


def make_ir(t60: float = 2.4, pre: float = 0.022) -> np.ndarray:
    n = int((t60 * 1.25) * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2), dtype=np.float32)
    for ch in range(2):
        x = rng.normal(0, 1, n) * np.exp(-t * (6.9 / t60))
        x = sosfilt(butter(2, [180, 6500], btype="band", fs=SR, output="sos"), x)
        x[: int(pre * SR)] *= 0.05
        out[:, ch] = x.astype(np.float32)
    return out * 0.045


def reverb(bus: np.ndarray, ir: np.ndarray, wet: float = 0.3) -> np.ndarray:
    out = np.zeros_like(bus)
    for ch in range(2):
        out[:, ch] = fftconvolve(bus[:, ch], ir[:, ch])[:N] * wet
    return out


# --------------------------------------------------------------------------- harmony
CHORDS = {
    "Am": dict(pad=["A2", "E3", "A3", "C4", "E4"], arp=["A2", "E3", "A3", "C4", "E4", "C4", "A3", "E3"], bass="A1", top=["A4", "C5", "E5"]),
    "F":  dict(pad=["F2", "C3", "F3", "A3", "C4"], arp=["F2", "C3", "F3", "A3", "C4", "A3", "F3", "C3"], bass="F1", top=["A4", "C5", "F5"]),
    "C":  dict(pad=["C2", "G2", "C3", "E3", "G3"], arp=["C3", "G3", "C4", "E4", "G4", "E4", "C4", "G3"], bass="C2", top=["G4", "C5", "E5"]),
    "G":  dict(pad=["G2", "D3", "G3", "B3", "D4"], arp=["G2", "D3", "G3", "B3", "D4", "B3", "G3", "D3"], bass="G1", top=["G4", "B4", "D5"]),
}


def arp_bar(bus, chord, t, gain=1.0, pattern="8", vel=0.6, octave_up=0, dur=0.85):
    notes = CHORDS[chord]["arp"]
    if pattern == "8":
        offs = [i * BEAT / 2 for i in range(8)]
        seq = notes
    elif pattern == "16":
        offs = [i * BEAT / 4 for i in range(16)]
        seq = notes + notes[:8]
    elif pattern == "16up":
        offs = [i * BEAT / 4 for i in range(16)]
        seq = notes + [notes[2], notes[3], notes[4], notes[5], notes[6], notes[7], notes[4], notes[6]]
    else:
        raise ValueError(pattern)
    for i, (o, nm) in enumerate(zip(offs, seq)):
        m = midi(nm) + 12 * octave_up
        v = vel * (1.0 if i % 4 == 0 else 0.82 if i % 2 == 0 else 0.7)
        add(bus, piano_note(m, dur, v), t + o, gain, np.clip((m - 64) / 40.0, -0.6, 0.6) * 0.5)


def piano_chord_hit(bus, chord, t, gain=1.0, vel=0.9, octave=0, dur=2.0, pan=0.0):
    notes = CHORDS[chord]["arp"]
    for nm in [notes[0], notes[2], notes[3], notes[4], notes[5]]:
        m = midi(nm) + 12 * octave
        add(bus, piano_note(m, dur, vel), t, gain, pan + np.clip((m - 66) / 50.0, -0.3, 0.3))


MEL_DROP = {
    "Am": [("E5", 0, 1.5), ("A5", 1.5, 1.0), ("G5", 2.5, 0.5), ("E5", 3.0, 1.0)],
    "F":  [("F5", 0, 1.5), ("A5", 1.5, 1.0), ("C6", 2.5, 0.5), ("A5", 3.0, 1.0)],
    "C":  [("G5", 0, 1.5), ("C6", 1.5, 1.0), ("B5", 2.5, 0.5), ("G5", 3.0, 1.0)],
    "G":  [("D6", 0, 1.5), ("B5", 1.5, 1.0), ("A5", 2.5, 0.5), ("G5", 3.0, 1.0)],
}


def section_drums(bus_bass, bus_drums, ch, t, mode: str, level: float = 1.0):
    """mode: pulse (light), four (kicks every beat), drop (full), soft."""
    b_root = midi(CHORDS[ch]["bass"])
    if mode == "pulse":
        add(bus_bass, sub_note(b_root, BEAT * 1.9, 0.34 * level), t, 1.0)
        add(bus_bass, sub_note(b_root, BEAT * 1.9, 0.28 * level), t + BEAT * 2, 1.0)
        for b in (0, 2):
            add(bus_drums, kick(0.46 * level), t + b * BEAT, 0.75)
        for b in range(4):
            for s in range(2):
                add(bus_drums, hat(False, (0.30 if s == 0 else 0.20) * level), t + b * BEAT + s * BEAT / 2, 0.55, 0.22 if s else -0.2)
    elif mode == "soft":
        add(bus_bass, sub_note(b_root, BAR * 0.95, 0.36 * level), t, 1.0)
        for b in (0, 2):
            add(bus_drums, kick(0.42 * level), t + b * BEAT, 0.7)
        for b in range(4):
            add(bus_drums, hat(False, 0.22 * level), t + b * BEAT + BEAT / 2, 0.45, 0.2)
    elif mode == "four":
        for b in range(4):
            tb = t + b * BEAT
            add(bus_bass, sub_note(b_root, BEAT * 0.95, 0.44 * level), tb, 1.0)
            add(bus_drums, kick(0.64 * level), tb, 0.82)
            if b in (1, 3):
                add(bus_drums, clap(0.5 * level), tb, 0.62, 0.05)
            for s in range(2):
                add(bus_drums, hat(False, (0.40 if s else 0.27) * level), tb + s * BEAT / 2, 0.68, 0.24 if s else -0.2)
    elif mode == "drop":
        for b in range(4):
            tb = t + b * BEAT
            add(bus_bass, sub_note(b_root, BEAT * 0.48, 0.60 * level), tb, 1.0)
            add(bus_bass, sub_note(b_root, BEAT * 0.48, 0.48 * level), tb + BEAT * 0.5, 1.0)
            add(bus_drums, kick(0.95 * level), tb, 0.95)
            if b in (1, 3):
                add(bus_drums, clap(0.9 * level), tb, 0.85, 0.05)
                add(bus_drums, snare(0.68 * level), tb, 0.52, -0.05)
            for s in range(4):
                off = s * BEAT / 4
                if s == 2:
                    add(bus_drums, hat(True, 0.48 * level), tb + off, 0.62, 0.25)
                else:
                    add(bus_drums, hat(False, (0.40 if s in (1, 3) else 0.26) * level), tb + off, 0.58, 0.2 if s % 2 else -0.2)


def compose():
    dry_piano = buf(); dry_strings = buf(); dry_bass = buf(); dry_drums = buf(); fx = buf(); send = buf()

    def p_add(sig, t, gain=1.0, pan=0.0, send_amt=0.55):
        add(dry_piano, sig, t, gain, pan); add(send, sig, t, gain * send_amt, pan)

    # ============ 0.0-7.2 COLD OPEN + IGNITION
    add(fx, impact(0.85), 0.02, 0.85)
    add(dry_bass, sub_note(midi("A1"), 3.2, 0.70), 0.02, 1.0)
    for dt, nm, v in [(0.16, "A2", 0.58), (0.62, "E3", 0.50), (1.06, "A3", 0.52), (1.55, "C4", 0.46), (2.02, "E4", 0.44), (2.42, "C5", 0.40)]:
        p_add(piano_note(midi(nm), 2.2, v), dt, 1.0, np.clip((midi(nm) - 64) / 40, -0.5, 0.5))
    add(dry_strings, string_note(midi("A2"), 4.4, 1.5, 1.1, 0.32), 0.4, 0.8, -0.2)
    add(dry_strings, string_note(midi("E3"), 4.4, 1.6, 1.1, 0.32), 0.5, 0.7, 0.2)
    # ignition hit at 2.8 (D2 wide reveal)
    add(fx, impact(0.55), 2.80, 0.72)
    strings_chord(dry_strings, CHORDS["Am"]["pad"], 2.8, 4.3, gain=0.46, attack=0.5, release=1.0, bright=0.45)
    p_add(piano_note(midi("A4"), 2.0, 0.5), 2.95, 0.9, 0.12)
    p_add(piano_note(midi("E5"), 1.8, 0.42), 3.55, 0.85, 0.08)
    add(dry_bass, sub_note(midi("A1"), BEAT * 2, 0.34), 4.4, 1.0)

    # ============ 7.2-24.0 MACHINE GROOVE (tools)
    prog1 = ["Am", "F", "C", "G", "Am", "F", "C"]
    for i, ch in enumerate(prog1):
        t = 7.2 + i * BAR
        arp_bar(dry_piano, ch, t, gain=0.95, pattern="8", vel=0.54 + 0.02 * min(i, 3))
        top = CHORDS[ch]["top"]
        p_add(piano_note(midi(top[2]) + 12, 1.5, 0.46), t + BEAT * 1.0, 0.82, 0.15)
        p_add(piano_note(midi(top[1]) + 12, 1.3, 0.40), t + BEAT * 2.5, 0.78, 0.10)
        strings_chord(dry_strings, CHORDS[ch]["pad"][:4], t, BAR, gain=0.34 + 0.05 * min(i, 4), attack=0.7, release=0.9, bright=0.40 + 0.06 * min(i, 4))
        if i >= 2:
            section_drums(dry_bass, dry_drums, ch, t, "pulse", level=0.72 + 0.04 * (i - 2))
        elif i == 1:
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 2, 0.28), t, 1.0)

    # ============ 24.0-38.4 MEMORY (lighter, intimate)
    prog2 = ["F", "C", "G", "Am", "F", "G"]
    for i, ch in enumerate(prog2):
        t = 24.0 + i * BAR
        piano_chord_hit(dry_piano, ch, t, gain=0.82, vel=0.58, octave=0, dur=2.3)
        arp_bar(dry_piano, ch, t + BEAT * 2, gain=0.62, pattern="8", vel=0.40)
        strings_chord(dry_strings, CHORDS[ch]["pad"][:4], t, BAR, gain=0.44 + 0.03 * min(i, 3), attack=0.75, release=1.0, bright=0.42)
        section_drums(dry_bass, dry_drums, ch, t, "soft", level=0.85)
    # transition riser into context build
    add(fx, riser(2.4, 0.72), 36.0, 0.8)
    tt = 36.6
    while tt < 38.30:
        u = (tt - 36.6) / (38.30 - 36.6)
        add(dry_drums, snare(0.20 + 0.7 * u ** 1.4), tt, 0.72, 0.0)
        tt += max(0.06, BEAT / 2 * (1 - 0.70 * u))

    # ============ 38.4-55.2 CONTEXT BUILD (tension)
    prog3 = ["Am", "F", "C", "G", "Am", "F", "G"]
    for i, ch in enumerate(prog3):
        t = 38.4 + i * BAR
        arp_bar(dry_piano, ch, t, gain=1.0, pattern="16" if i >= 4 else "8", vel=0.58 + 0.02 * i)
        if i >= 3:
            arp_bar(dry_piano, ch, t, gain=0.5, pattern="8", vel=0.44, octave_up=1)
        strings_chord(dry_strings, CHORDS[ch]["pad"], t, BAR, gain=0.58 + 0.04 * i, attack=0.5, release=0.8, bright=0.62 + 0.07 * i)
        top = CHORDS[ch]["top"]
        add(dry_strings, string_note(midi(top[2]), BEAT * 2.2, 0.18, 0.35, 0.8), t + BEAT * 0.4, 0.58, 0.12)
        add(dry_strings, string_note(midi(top[1]), BEAT * 1.6, 0.18, 0.35, 0.75), t + BEAT * 2.4, 0.5, -0.14)
        if i >= 2:
            section_drums(dry_bass, dry_drums, ch, t, "four", level=0.80 + 0.05 * (i - 2))
        elif i < 2:
            section_drums(dry_bass, dry_drums, ch, t, "pulse", level=0.85)
    # final build bar (52.8-55.2)
    arp_bar(dry_piano, "G", 52.8, gain=0.62, pattern="16", vel=0.55, octave_up=1)
    tt = 53.2
    while tt < 55.14:
        u = (tt - 53.2) / (55.14 - 53.2)
        add(dry_drums, snare(0.20 + 0.78 * u ** 1.3), tt, 0.75, 0.0)
        tt += max(0.055, BEAT / 2 * (1 - 0.72 * u))
    add(fx, riser(2.6, 0.92), 52.6, 0.9)

    # ============ 55.2-67.2 LOOP DROP
    add(fx, impact(1.0), DROP_T, 0.95)
    prog_drop = ["Am", "F", "C", "G", "Am"]
    for i, ch in enumerate(prog_drop):
        t = DROP_T + i * BAR
        arp_bar(dry_piano, ch, t, gain=1.12, pattern="16up", vel=0.72)
        arp_bar(dry_piano, ch, t, gain=0.72, pattern="16", vel=0.60, octave_up=1)
        for b in (0, 2):
            piano_chord_hit(dry_piano, ch, t + b * BEAT, gain=0.9, vel=0.8, octave=1, dur=1.3)
        strings_chord(dry_strings, CHORDS[ch]["pad"], t, BAR, gain=0.90, attack=0.18, release=0.5, bright=1.12, width=0.7)
        add(dry_strings, string_note(midi(CHORDS[ch]["pad"][0]) - 12, BAR, 0.15, 0.4, 0.6), t, 0.8, 0.0)
        for nm, b0, nb in MEL_DROP[ch]:
            add(dry_strings, string_note(midi(nm), nb * BEAT, 0.07, 0.28, 1.0), t + b0 * BEAT, 0.70, 0.14)
            add(dry_strings, string_note(midi(nm) - 12, nb * BEAT, 0.07, 0.28, 0.9), t + b0 * BEAT, 0.50, -0.14)
            add(dry_strings, string_note(midi(nm) + 12, nb * BEAT, 0.12, 0.35, 1.2, voices=3), t + b0 * BEAT, 0.28, -0.3 if b0 % 1 else 0.3)
        add(dry_strings, string_note(midi(CHORDS[ch]["top"][2]) + 12, BAR, 0.3, 0.5, 1.25, voices=3), t, 0.24, 0.35)
        section_drums(dry_bass, dry_drums, ch, t, "drop", level=1.0)

    # ============ 67.2-73.2 FAILURE BREAKDOWN
    add(fx, impact(0.75), 67.4, 0.82)
    add(dry_bass, sub_note(midi("A1"), 5.8, 0.46), 67.2, 1.0)
    for nm, g, p in [("F2", 0.62, -0.25), ("A2", 0.58, 0.2), ("B3", 0.34, 0.15), ("E3", 0.42, -0.1)]:
        add(dry_strings, string_note(midi(nm), 5.6, 1.2, 0.9, 0.28), 67.2, g, p)
    for dt, nm, v in [(67.55, "A1", 0.75), (68.35, "E2", 0.6), (69.15, "F1", 0.72), (70.15, "A2", 0.52), (71.15, "E2", 0.55), (72.15, "C3", 0.5)]:
        p_add(piano_note(midi(nm), 2.2, v), dt, 0.95, np.clip((midi(nm) - 40) / 30, -0.3, 0.3), send_amt=0.7)
    for k in range(9):
        add(dry_drums, hat(False, 0.20), 67.8 + k * BEAT, 0.5, 0.25 if k % 2 else -0.25)
    for t_k in (68.4, 69.6, 70.8, 72.0):
        add(dry_drums, kick(0.36), t_k, 0.7)
    # alarm-ish tritone swell under the overflow line
    add(fx, string_note(midi("Eb3"), 2.2, 0.8, 0.5, 0.5), 69.2, 0.22, -0.2)
    add(fx, string_note(midi("D3"), 2.2, 0.8, 0.5, 0.5), 71.2, 0.22, 0.2)

    # ============ 73.2-84.0 FIX / REBUILD
    add(fx, impact(0.45), 73.2, 0.75)
    strings_chord(dry_strings, CHORDS["C"]["pad"], 73.2, 2.4, gain=0.55, attack=0.9, release=0.9, bright=0.55)
    add(dry_bass, sub_note(midi("C2"), 2.6, 0.36), 73.2, 1.0)
    for k, (dt, nm, v) in enumerate([(73.35, "C3", 0.6), (73.65, "G3", 0.55), (73.95, "C4", 0.55), (74.25, "E4", 0.52), (74.55, "G4", 0.5), (74.85, "C5", 0.5)]):
        p_add(piano_note(midi(nm), 1.8, v), dt, 0.95, np.clip((midi(nm) - 60) / 40, -0.3, 0.3))
    prog4 = ["C", "G", "Am", "F"]
    for i, ch in enumerate(prog4):
        t = 74.4 + i * BAR
        arp_bar(dry_piano, ch, t, gain=0.92, pattern="16" if i == 3 else "8", vel=0.54 + 0.04 * i)
        if i >= 2:
            arp_bar(dry_piano, ch, t, gain=0.46, pattern="8", vel=0.42, octave_up=1)
        strings_chord(dry_strings, CHORDS[ch]["pad"], t, BAR, gain=0.52 + 0.07 * i, attack=0.45, release=0.85, bright=0.55 + 0.08 * i)
        top = CHORDS[ch]["top"]
        add(dry_strings, string_note(midi(top[2]), BEAT * 2.2, 0.16, 0.35, 0.8), t + BEAT * 0.2, 0.58, 0.12)
        add(dry_strings, string_note(midi(top[1]), BEAT * 1.6, 0.16, 0.35, 0.78), t + BEAT * 2.4, 0.5, -0.12)
        section_drums(dry_bass, dry_drums, ch, t, "four", level=0.64 + 0.06 * i)
    tt = 83.0
    while tt < 83.94:
        u = (tt - 83.0) / (83.94 - 83.0)
        add(dry_drums, snare(0.22 + 0.72 * u ** 1.4), tt, 0.72, 0.0)
        tt += max(0.06, BEAT / 2 * (1 - 0.68 * u))
    add(fx, riser(2.2, 0.72), 81.8, 0.8)

    # ============ 84.0-88.2 FINAL RESOLVE + END CARD
    tf = FINAL_T
    add(fx, impact(0.95), tf, 0.9)
    add(dry_drums, kick(0.95), tf, 0.9)
    strings_chord(dry_strings, ["C2", "G2", "C3", "E3", "G3", "C4", "E4"], tf, BAR, gain=1.0, attack=0.08, release=0.9, bright=1.05, width=0.75)
    for nm, v in [("C3", 0.85), ("G3", 0.8), ("C4", 0.85), ("E4", 0.8), ("G4", 0.85), ("C5", 0.9), ("E5", 0.85), ("G5", 0.8)]:
        p_add(piano_note(midi(nm), 2.4, v), tf + (0.0 if midi(nm) < 72 else 0.03), 1.0, np.clip((midi(nm) - 66) / 40, -0.5, 0.5), send_amt=0.7)
    add(dry_bass, sub_note(midi("C2"), BAR * 0.95, 0.60), tf, 1.0)
    for nm, b, nb in [("E5", 0, 1.0), ("G5", 1, 1.0), ("C6", 2, 2.0)]:
        add(dry_strings, string_note(midi(nm), nb * BEAT, 0.08, 0.4, 1.0), tf + b * BEAT, 0.68, 0.12)
        add(dry_strings, string_note(midi(nm) - 12, nb * BEAT, 0.08, 0.4, 0.9), tf + b * BEAT, 0.48, -0.12)
    for b in range(4):
        add(dry_drums, hat(False, 0.26), tf + b * BEAT + BEAT / 2, 0.5, 0.2)
        if b in (1, 2, 3):
            add(dry_drums, kick(0.55), tf + b * BEAT, 0.8)
    # gentle closing cadence 86.4 -> end
    t6 = tf + BAR
    p_add(piano_note(midi("C6"), 2.6, 0.44), t6 + BEAT * 0.4, 0.85, 0.2, send_amt=0.78)
    p_add(piano_note(midi("G5"), 2.2, 0.40), t6 + BEAT * 1.2, 0.8, -0.1, send_amt=0.78)
    p_add(piano_note(midi("E6"), 2.4, 0.34), t6 + BEAT * 2.0, 0.8, 0.25, send_amt=0.78)
    strings_chord(dry_strings, CHORDS["C"]["pad"][:4], t6, 1.2, gain=0.44, attack=0.6, release=1.8, bright=0.45)
    add(dry_bass, sub_note(midi("C2"), 1.5, 0.30), t6, 1.0)

    # ---------- sidechain pump for the drop (55.2-67.2)
    pump = np.ones(N, dtype=np.float32)
    n_pump = int((67.2 - DROP_T) / BEAT) + 1
    for i in range(n_pump):
        t_k = DROP_T + i * BEAT
        if t_k >= 67.1:
            break
        i0 = int(t_k * SR)
        m = int(0.32 * SR)
        if i0 + m > N:
            break
        tt = np.arange(m) / SR
        env = 1.0 - 0.40 * np.exp(-tt / 0.11) * np.minimum(1, tt / 0.012)
        pump[i0:i0 + m] = np.minimum(pump[i0:i0 + m], env.astype(np.float32))
    for i in range(4):
        i0 = int((tf + i * BEAT) * SR)
        m = int(0.28 * SR)
        if i0 + m > N:
            break
        tt = np.arange(m) / SR
        pump[i0:i0 + m] = np.minimum(pump[i0:i0 + m], (1.0 - 0.30 * np.exp(-tt / 0.1)).astype(np.float32))

    # ---------- mix buses
    ir = make_ir(2.6, 0.024)
    wet = reverb(send + dry_strings * 0.35, ir, 0.95)
    st = dry_strings.copy()
    d = int(0.012 * SR)
    st[d:, 0] = dry_strings[:-d, 0] * 0.35 + dry_strings[d:, 0] * 0.75
    st[d:, 1] = dry_strings[:-d, 1] * 0.35 + dry_strings[d:, 1] * 0.75
    mix = (dry_piano * 0.95 + st * 1.02 * pump[:, None] + dry_bass * 0.95 * (0.55 + 0.45 * pump[:, None]) +
           dry_drums * 0.9 + fx * 0.85 + wet)
    sos_hp = butter(2, 30, btype="high", fs=SR, output="sos")
    sos_air = butter(2, 3800, btype="high", fs=SR, output="sos")
    sos_low = butter(2, 75, btype="low", fs=SR, output="sos")
    for ch in range(2):
        x = sosfilt(sos_hp, mix[:, ch])
        x = x + 0.52 * sosfilt(sos_air, x) - 0.22 * sosfilt(sos_low, x)
        mix[:, ch] = x.astype(np.float32)
    fi = int(0.01 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo0 = int(86.7 * SR)
    mix[fo0:] *= np.linspace(1, 0, N - fo0)[:, None] ** 1.4
    peak = np.max(np.abs(mix)) + 1e-9
    mix = mix / peak * 1.25
    mix = np.tanh(mix * 0.85) / 0.85
    # music stem sits ~ -17 LUFS so the narration stays clear; the final mix is mastered to -14 LUFS
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(SR)
        target = -17.0
        for _ in range(4):
            l = meter.integrated_loudness(mix)
            mix = mix * 10 ** ((target - l) / 20.0)
            a, c = 0.60, 0.875
            ab = np.abs(mix)
            mix = np.where(ab > a, np.sign(mix) * (a + (c - a) * np.tanh((ab - a) / (c - a))), mix).astype(np.float32)
        print("music LUFS:", round(meter.integrated_loudness(mix), 2), "peak", round(float(np.max(np.abs(mix))), 3))
    except Exception as e:
        mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.7
        print("pyloudnorm unavailable:", e)
    return mix.astype(np.float32)


def write_wav(path: Path, x: np.ndarray) -> None:
    pcm = np.clip(x, -1, 1)
    i = np.round(pcm * (2 ** 23 - 1)).astype(np.int32)
    b = np.zeros((len(x), 6), dtype=np.uint8)
    for ch in range(2):
        v = i[:, ch].astype(np.int32)
        b[:, ch * 3 + 0] = v & 0xFF
        b[:, ch * 3 + 1] = (v >> 8) & 0xFF
        b[:, ch * 3 + 2] = (v >> 16) & 0xFF
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        w.writeframes(b.tobytes())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mix = compose()
    write_wav(OUT / "music.wav", mix)
    rms = np.sqrt(np.mean(mix ** 2))
    print("wrote", OUT / "music.wav", "dur", round(len(mix) / SR, 2), "rms dBFS", round(20 * math.log10(rms + 1e-9), 2), "peak", round(float(np.max(np.abs(mix))), 3))
