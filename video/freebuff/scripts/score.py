#!/usr/bin/env python3
"""Original score for the Freebuff advert: piano + strings, 96 BPM, build and drop.

Everything is synthesised here (no samples, no third-party music, no licence
needed). Grid origin 1.60 s; bar = 2.5 s. Drop lands on bar 15 at 36.60 s;
final resolve lands on bar 23 at 56.60 s. Writes audio/music.wav (48 kHz stereo).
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
DUR = 63.40
N = int(round(SR * DUR))
BPM = 96.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
T0 = 1.60
DROP_T = 36.60
FINAL_T = 56.60
rng = np.random.default_rng(966)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(name: str) -> int:
    # e.g. "A3", "C#4"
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
    if sig.ndim == 1:
        ang = (pan + 1.0) * math.pi / 4.0
        bus[i0:i0 + n, 0] += sig[:n] * gain * math.cos(ang) * 1.4142
        bus[i0:i0 + n, 1] += sig[:n] * gain * math.sin(ang) * 1.4142
    else:
        bus[i0:i0 + n] += sig[:n] * gain


def adsr(n: int, a: float, d: float, s: float, r: float, hold: float) -> np.ndarray:
    """Simple envelope: attack a, decay d to sustain s, hold, release r (seconds)."""
    t = np.arange(n) / SR
    env = np.zeros(n, dtype=np.float32)
    env = np.where(t < a, t / max(a, 1e-4), env)
    env = np.where((t >= a) & (t < a + d), 1.0 - (1.0 - s) * (t - a) / max(d, 1e-4), env)
    env = np.where((t >= a + d) & (t < hold), s, env)
    rel_t = np.clip((t - hold) / max(r, 1e-4), 0, 1)
    env = np.where(t >= hold, s * (1 - rel_t) ** 2, env)
    return env.astype(np.float32)


# --------------------------------------------------------------------------- piano
def piano_note(m: float, dur: float, vel: float = 0.8) -> np.ndarray:
    f0 = hz(m)
    n = int((dur + 1.6) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    B = 0.00035 * (1 + (m - 60) * 0.01)
    bright = 0.55 + 0.45 * vel
    for k in range(1, 15):
        fk = k * f0 * math.sqrt(1 + B * k * k)
        if fk > 16000:
            break
        amp = (1.0 / k ** (1.38 - 0.30 * bright)) * (0.6 + 0.4 * math.sin(k * 1.7) ** 2) * math.exp(-fk / 12000.0)
        tau = (1.1 + 0.9 * (60.0 / f0) ** 0.25) / (1 + 0.22 * k)
        sig += amp * np.exp(-t / tau) * np.sin(2 * math.pi * fk * t + rng.uniform(0, 0.3))
    # hammer thump
    th = rng.normal(0, 1, int(0.012 * SR)) * np.exp(-np.arange(int(0.012 * SR)) / (0.0025 * SR))
    th = sosfilt(butter(2, [600, 4500], btype="band", fs=SR, output="sos"), th)
    sig[:len(th)] += 0.25 * th / (np.max(np.abs(th)) + 1e-9)
    # attack shaping
    att = int(0.004 * SR)
    sig[:att] *= np.linspace(0, 1, att) ** 0.7
    # release when dur ends
    cut = int(dur * SR)
    if cut < n:
        rel = int(0.45 * SR)
        env = np.ones(n)
        env[cut:] = np.exp(-np.arange(n - cut) / (rel * 0.28))
        sig *= env
    sig *= vel * 0.17
    return sig.astype(np.float32)


def pedaled_piano_phrase(bus, notes, t_start, vel_map=None, gain=1.0, pan_span=0.35):
    """notes: list of (time_offset, note_name, dur, vel)"""
    for (dt, nm, dur, vel) in notes:
        m = midi(nm) if isinstance(nm, str) else nm
        pan = np.clip((m - 66) / 40.0, -1, 1) * pan_span
        v = vel * (vel_map.get(round(dt, 2), 1.0) if vel_map else 1.0)
        add(bus, piano_note(m, dur, v), t_start + dt, gain, pan)


# --------------------------------------------------------------------------- strings
def string_note(m: float, dur: float, attack: float = 0.7, release: float = 0.9, bright: float = 1.0, voices: int = 5) -> np.ndarray:
    f0 = hz(m if isinstance(m, (int, float)) else midi(m))
    n = int((dur + release + 0.05) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)
    for v in range(voices):
        det = (v - (voices - 1) / 2) / ((voices - 1) / 2 + 1e-9) * 0.0065
        vib = 0.0032 * np.sin(2 * math.pi * (4.6 + 0.35 * v) * t + v * 1.7) * np.clip(t / 1.2, 0, 1)
        phase = 2 * math.pi * f0 * (1 + det) * np.cumsum(1 + vib) / SR + v * 2.1
        # band-limited-ish saw from harmonics up to 6 kHz
        maxk = int(min(44, 9500 / f0))
        for k in range(1, maxk + 1):
            out += np.sin(k * phase) / k
    env = np.ones(n)
    na = int(attack * SR)
    env[:na] = (np.arange(na) / na) ** 1.6
    nr = int(release * SR)
    env[-nr:] *= (1 - np.arange(nr) / nr) ** 1.5
    # soft saturation + lowpass
    out = np.tanh(out * 0.32) * env
    cutoff = min(10500, 2600 + 2200 * bright)
    out = sosfilt(butter(2, cutoff, btype="low", fs=SR, output="sos"), out)
    out = sosfilt(butter(2, 90, btype="high", fs=SR, output="sos"), out)
    return (out * 0.085).astype(np.float32)


def strings_chord(bus, chord, t, dur, gain=1.0, attack=0.7, release=0.9, bright=1.0, width=0.55):
    for i, nm in enumerate(chord):
        pan = (i / max(1, len(chord) - 1) - 0.5) * 2 * width
        add(bus, string_note(midi(nm), dur, attack, release, bright), t, gain, pan)
    # low octave body
    add(bus, string_note(midi(chord[0]) - 12, dur, attack * 1.2, release, bright * 0.6), t, gain * 0.7, 0.0)


# --------------------------------------------------------------------------- drums
def kick(vel: float = 1.0) -> np.ndarray:
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f = 46 + 95 * np.exp(-t / 0.032)
    ph = 2 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.16)
    click = rng.normal(0, 1, n) * np.exp(-t / 0.004) * 0.25
    click = sosfilt(butter(2, 2500, btype="low", fs=SR, output="sos"), click)
    return (np.tanh((body + click) * 1.6) * vel * 0.85).astype(np.float32)


def clap(vel: float = 1.0) -> np.ndarray:
    n = int(0.30 * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    noise = sosfilt(butter(2, [900, 4200], btype="band", fs=SR, output="sos"), noise)
    env = np.zeros(n)
    for d in (0.0, 0.011, 0.023):
        i = int(d * SR)
        seg = np.exp(-np.arange(n - i) / (0.012 * SR))
        env[i:] += seg[:n - i] * (0.7 if d < 0.02 else 1.0)
    env += np.exp(-t / 0.11) * 0.55
    body = np.sin(2 * math.pi * 185 * t) * np.exp(-t / 0.05) * 0.35
    return ((noise * env * 0.55 + body) * vel * 0.55).astype(np.float32)


def snare(vel: float = 1.0) -> np.ndarray:
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, [1400, 6000], btype="band", fs=SR, output="sos"), rng.normal(0, 1, n))
    tone = np.sin(2 * math.pi * (175 + 40 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.06)
    return ((noise * np.exp(-t / 0.07) * 0.55 + tone * 0.5) * vel * 0.5).astype(np.float32)


def hat(open_: bool = False, vel: float = 1.0) -> np.ndarray:
    dec = 0.11 if open_ else 0.028
    n = int((dec * 5) * SR)
    t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    x = sosfilt(butter(2, 6500, btype="high", fs=SR, output="sos"), x)
    env = np.exp(-t / dec) * np.clip(t / 0.002, 0, 1)
    return (x * env * vel * 0.42).astype(np.float32)


def sub_note(m: float, dur: float, gain: float = 1.0) -> np.ndarray:
    f = hz(m)
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.08)
    x = np.sin(2 * math.pi * f * t) + 0.22 * np.sin(2 * math.pi * 2 * f * t + 0.4)
    return (np.tanh(x * 0.9) * env * 0.40 * gain).astype(np.float32)


def riser(dur: float, gain: float = 1.0, f0: float = 180.0, f1: float = 5200.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    # sweep a resonant-ish band by mixing 3 static bands with rising weights
    lo = sosfilt(butter(2, [200, 1200], btype="band", fs=SR, output="sos"), noise)
    mid = sosfilt(butter(2, [1000, 3800], btype="band", fs=SR, output="sos"), noise)
    hi = sosfilt(butter(2, [3000, 11000], btype="band", fs=SR, output="sos"), noise)
    u = (t / dur) ** 1.5
    x = lo * (1 - u) * 0.9 + mid * np.sin(u * math.pi) * 0.8 + hi * u
    x = x * (t / dur) ** 2.2
    # pitched rise
    fr = f0 * (f1 / f0) ** (t / dur)
    tone = np.sin(2 * math.pi * np.cumsum(fr) / SR) * (t / dur) ** 2.5 * 0.22
    return ((x * 0.42 + tone) * gain).astype(np.float32)


def impact(gain: float = 1.0) -> np.ndarray:
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    f = 34 + 60 * np.exp(-t / 0.06)
    boom = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    nz = sosfilt(butter(2, 500, btype="low", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.25) * 0.6
    crash = sosfilt(butter(2, 3800, btype="high", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.75) * 0.16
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


# --------------------------------------------------------------------------- composition
CHORDS = {
    "Am": dict(pad=["A2", "E3", "A3", "C4", "E4"], arp=["A2", "E3", "A3", "C4", "E4", "C4", "A3", "E3"], bass="A1", top=["A4", "C5", "E5"]),
    "F":  dict(pad=["F2", "C3", "F3", "A3", "C4"], arp=["F2", "C3", "F3", "A3", "C4", "A3", "F3", "C3"], bass="F1", top=["A4", "C5", "F5"]),
    "C":  dict(pad=["C2", "G2", "C3", "E3", "G3"], arp=["C3", "G3", "C4", "E4", "G4", "E4", "C4", "G3"], bass="C2", top=["G4", "C5", "E5"]),
    "G":  dict(pad=["G2", "D3", "G3", "B3", "D4"], arp=["G2", "D3", "G3", "B3", "D4", "B3", "G3", "D3"], bass="G1", top=["G4", "B4", "D5"]),
}


def arp_bar(bus, chord, t, gain=1.0, pattern="8", vel=0.62, octave_up=0, dur=0.9):
    notes = CHORDS[chord]["arp"]
    if pattern == "8":
        offs = [i * BEAT / 2 for i in range(8)]
        seq = notes
    elif pattern == "16":
        offs = [i * BEAT / 4 for i in range(16)]
        seq = notes + notes[:8]
    elif pattern == "16up":
        offs = [i * BEAT / 4 for i in range(16)]
        up = [notes[0], notes[1], notes[2], notes[3], notes[4], notes[5], notes[6], notes[7]]
        seq = up + [notes[2], notes[3], notes[4], notes[5], notes[6], notes[7], "A5" if chord != "C" else "B5", notes[4]]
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


def compose():
    dry_piano = buf(); dry_strings = buf(); dry_bass = buf(); dry_drums = buf(); fx = buf(); send = buf()

    def p_add(sig, t, gain=1.0, pan=0.0, send_amt=0.55):
        add(dry_piano, sig, t, gain, pan); add(send, sig, t, gain * send_amt, pan)

    # ---------- 0.00-1.60: intro hit + first piano notes over a held A
    add(fx, impact(0.9), 0.02, 0.9, 0.0)
    add(dry_bass, sub_note(midi("A1"), 3.2, 0.75), 0.02, 1.0, 0.0)
    for dt, nm, v in [(0.10, "A2", 0.6), (0.42, "E3", 0.5), (0.78, "A3", 0.55), (1.12, "E4", 0.5), (1.42, "C5", 0.45), (1.55, "B4", 0.4)]:
        p_add(piano_note(midi(nm), 2.2, v), dt, 1.0, np.clip((midi(nm) - 64) / 40, -0.5, 0.5))
    add(dry_strings, string_note(midi("A2"), 4.0, 1.6, 1.2, 0.35), 0.4, 0.8, -0.2)
    add(dry_strings, string_note(midi("E3"), 4.0, 1.8, 1.2, 0.35), 0.5, 0.7, 0.2)

    # ---------- sections: (bar_start_index, chords, style)
    # bars 1-4 (1.60-11.60): Am F C G - piano arpeggio 8ths, pad grows
    prog1 = ["Am", "F", "C", "G"]
    for b, ch in enumerate(prog1):
        t = T0 + b * BAR
        arp_bar(dry_piano, ch, t, gain=0.95, pattern="8", vel=0.52 + 0.03 * b)
        # melody notes (slow) between arpeggio
        top = CHORDS[ch]["top"]
        p_add(piano_note(midi(top[2]) + 12, 1.6, 0.5), t + BEAT * 1.0, 0.85, 0.15)
        p_add(piano_note(midi(top[1]) + 12, 1.4, 0.42), t + BEAT * 2.5, 0.8, 0.1)
        strings_chord(dry_strings, CHORDS[ch]["pad"][:4], t, BAR, gain=0.30 + 0.07 * b, attack=0.9, release=1.0, bright=0.35 + 0.1 * b)
        if b >= 1:
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 2, 0.32), t, 1.0, 0.0)
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 2, 0.26), t + BEAT * 2, 1.0, 0.0)

    # ---------- bars 5-8 (11.60-21.60): pulse enters, strings richer, piano 8ths + octave
    for i, ch in enumerate(prog1):
        t = T0 + (4 + i) * BAR
        arp_bar(dry_piano, ch, t, gain=1.0, pattern="8", vel=0.60)
        arp_bar(dry_piano, ch, t, gain=0.55, pattern="8", vel=0.45, octave_up=1)
        strings_chord(dry_strings, CHORDS[ch]["pad"], t, BAR, gain=0.52, attack=0.55, release=0.8, bright=0.55)
        top = CHORDS[ch]["top"]
        # string melody: root-fifth-octave long tones (one octave up)
        mel = [midi(top[0]) + 12, midi(top[1]) + 12, midi(top[2]) + 12]
        add(dry_strings, string_note(mel[0], BEAT * 2, 0.25, 0.5, 0.6), t, 0.55, -0.15)
        add(dry_strings, string_note(mel[2], BEAT * 2, 0.3, 0.6, 0.65), t + BEAT * 2, 0.5, 0.15)
        for b in range(4):
            tb = t + b * BEAT
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 0.95, 0.42 if b % 2 == 0 else 0.34), tb, 1.0, 0.0)
            if b in (0, 2):
                add(dry_drums, kick(0.55), tb, 0.75, 0.0)
            for s in range(2):
                add(dry_drums, hat(False, 0.35 if s == 0 else 0.22), tb + s * BEAT / 2, 0.6, 0.25 if s else -0.2)

    # ---------- bars 9-12 (21.60-31.60): F C G Am, soaring strings, drums build in
    prog3 = ["F", "C", "G", "Am"]
    mel3 = {
        "F": [("A4", 0, 2.0), ("C5", 2.0, 2.0)], "C": [("E5", 0, 1.5), ("D5", 1.5, 2.5)],
        "G": [("D5", 0, 2.0), ("B4", 2.0, 2.0)], "Am": [("C5", 0, 1.0), ("E5", 1.0, 1.0), ("A5", 2.0, 2.0)],
    }
    for i, ch in enumerate(prog3):
        t = T0 + (8 + i) * BAR
        arp_bar(dry_piano, ch, t, gain=1.0, pattern="16" if i >= 2 else "8", vel=0.60)
        if i >= 2:
            arp_bar(dry_piano, ch, t, gain=0.5, pattern="8", vel=0.45, octave_up=1)
        strings_chord(dry_strings, CHORDS[ch]["pad"], t, BAR, gain=0.62 + 0.05 * i, attack=0.5, release=0.8, bright=0.65 + 0.08 * i)
        for nm, b0, nb in mel3[ch]:
            add(dry_strings, string_note(midi(nm) + 12, nb * BEAT, 0.16, 0.35, 0.8), t + b0 * BEAT, 0.62, 0.12)
            add(dry_strings, string_note(midi(nm), nb * BEAT, 0.16, 0.35, 0.75), t + b0 * BEAT, 0.45, -0.18)
        for b in range(4):
            tb = t + b * BEAT
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 0.95, 0.50), tb, 1.0, 0.0)
            add(dry_drums, kick(0.62 + 0.05 * i), tb, 0.82, 0.0)
            if b in (1, 3):
                add(dry_drums, clap(0.5 + 0.06 * i), tb, 0.65, 0.05)
            for s in range(2):
                add(dry_drums, hat(False, 0.42 if s else 0.28), tb + s * BEAT / 2, 0.7, 0.25 if s else -0.2)

    # ---------- bars 13-14 (31.60-36.60): BUILD -> F G with snare roll, riser, tremolo strings
    for i, ch in enumerate(["F", "G"]):
        t = T0 + (12 + i) * BAR
        arp_bar(dry_piano, ch, t, gain=1.05, pattern="16", vel=0.68)
        arp_bar(dry_piano, ch, t, gain=0.62, pattern="16", vel=0.58, octave_up=1)
        strings_chord(dry_strings, CHORDS[ch]["pad"], t, BAR, gain=0.72 + 0.1 * i, attack=0.35, release=0.5, bright=0.85 + 0.15 * i)
        # rising melody
        seq = [("A4", 0), ("C5", 1), ("E5", 2), ("F5", 3)] if ch == "F" else [("B4", 0), ("D5", 1), ("G5", 2), ("B5", 3)]
        for nm, b in seq:
            add(dry_strings, string_note(midi(nm) + 12, BEAT * 1.2, 0.08, 0.3, 1.0), t + b * BEAT, 0.5 + 0.06 * b, 0.1 * (-1) ** b)
        for b in range(4):
            tb = t + b * BEAT
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 0.95, 0.55), tb, 1.0, 0.0)
            add(dry_drums, kick(0.72), tb, 0.85, 0.0)
    # snare roll accelerates over the last 3.2 s of the build
    roll_start = 33.4
    tt = roll_start
    step = BEAT / 2
    k = 0
    while tt < 36.34:
        u = (tt - roll_start) / (36.34 - roll_start)
        add(dry_drums, snare(0.20 + 0.75 * u ** 1.4), tt, 0.75, 0.0)
        tt += max(0.055, step * (1 - 0.72 * u))
        k += 1
    add(fx, riser(5.0, 0.95), 31.60, 0.9, 0.0)
    add(fx, riser(2.4, 0.7, 400, 8000), 34.2, 0.7, 0.0)

    # ---------- bar 15-18 (36.60-46.60): DROP. Am F C G
    add(fx, impact(1.0), DROP_T, 0.95, 0.0)
    prog_drop = ["Am", "F", "C", "G"]
    mel_drop = {
        "Am": [("E5", 0, 1.5), ("A5", 1.5, 1.0), ("G5", 2.5, 0.5), ("E5", 3.0, 1.0)],
        "F":  [("F5", 0, 1.5), ("A5", 1.5, 1.0), ("C6", 2.5, 0.5), ("A5", 3.0, 1.0)],
        "C":  [("G5", 0, 1.5), ("C6", 1.5, 1.0), ("B5", 2.5, 0.5), ("G5", 3.0, 1.0)],
        "G":  [("D6", 0, 1.5), ("B5", 1.5, 1.0), ("A5", 2.5, 0.5), ("G5", 3.0, 1.0)],
    }
    for i, ch in enumerate(prog_drop):
        t = T0 + (14 + i) * BAR
        arp_bar(dry_piano, ch, t, gain=1.15, pattern="16up", vel=0.74)
        arp_bar(dry_piano, ch, t, gain=0.75, pattern="16", vel=0.62, octave_up=1)
        for b in range(4):
            if b in (0, 2):
                piano_chord_hit(dry_piano, ch, t + b * BEAT, gain=0.9, vel=0.8, octave=1, dur=1.3)
        strings_chord(dry_strings, CHORDS[ch]["pad"], t, BAR, gain=0.92, attack=0.18, release=0.5, bright=1.15, width=0.7)
        # bass: low octave strings too
        add(dry_strings, string_note(midi(CHORDS[ch]["pad"][0]) - 12, BAR, 0.15, 0.4, 0.6), t, 0.85, 0.0)
        for nm, b0, nb in mel_drop[ch]:
            add(dry_strings, string_note(midi(nm), nb * BEAT, 0.07, 0.28, 1.0), t + b0 * BEAT, 0.72, 0.14)
            add(dry_strings, string_note(midi(nm) - 12, nb * BEAT, 0.07, 0.28, 0.9), t + b0 * BEAT, 0.52, -0.14)
            add(dry_strings, string_note(midi(nm) + 12, nb * BEAT, 0.12, 0.35, 1.25, voices=3), t + b0 * BEAT, 0.30, -0.3 if b0 % 1 else 0.3)
        # high shimmer pad
        add(dry_strings, string_note(midi(CHORDS[ch]["top"][2]) + 12, BAR, 0.3, 0.5, 1.3, voices=3), t, 0.26, 0.35)
        add(dry_strings, string_note(midi(CHORDS[ch]["top"][0]) + 24, BAR, 0.3, 0.5, 1.3, voices=3), t, 0.20, -0.35)
        for b in range(4):
            tb = t + b * BEAT
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 0.48, 0.62), tb, 1.0, 0.0)
            add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BEAT * 0.48, 0.5), tb + BEAT * 0.5, 1.0, 0.0)
            add(dry_drums, kick(0.95), tb, 0.95, 0.0)
            if b in (1, 3):
                add(dry_drums, clap(0.9), tb, 0.85, 0.05)
                add(dry_drums, snare(0.7), tb, 0.55, -0.05)
            for s in range(4):
                off = s * BEAT / 4
                if s == 2:
                    add(dry_drums, hat(True, 0.5), tb + off, 0.65, 0.25)
                else:
                    add(dry_drums, hat(False, 0.4 if s in (1, 3) else 0.26), tb + off, 0.6, 0.2 if s % 2 else -0.2)

    # ---------- bars 19-22 (46.60-56.60): QUESTION - piano + pad, sparse, rebuild at the end
    prog_q = ["Am", "F", "C"]
    for i, ch in enumerate(prog_q):
        t = T0 + (18 + i) * BAR
        piano_chord_hit(dry_piano, ch, t, gain=0.95, vel=0.62, octave=0, dur=2.4)
        arp_bar(dry_piano, ch, t + BEAT * 2, gain=0.7, pattern="8", vel=0.42)
        strings_chord(dry_strings, CHORDS[ch]["pad"][:4], t, BAR, gain=0.5, attack=0.7, release=0.9, bright=0.45)
        add(dry_bass, sub_note(midi(CHORDS[ch]["bass"]), BAR * 0.95, 0.42), t, 1.0, 0.0)
        for b in range(4):
            if b in (0, 2):
                add(dry_drums, kick(0.45), t + b * BEAT, 0.6, 0.0)
            add(dry_drums, hat(False, 0.22), t + b * BEAT + BEAT / 2, 0.45, 0.2)
    # bar 22 (54.10-56.60): G swell + riser + roll
    tg = T0 + 21 * BAR
    strings_chord(dry_strings, CHORDS["G"]["pad"], tg, BAR, gain=0.85, attack=0.4, release=0.35, bright=0.9, width=0.7)
    add(dry_strings, string_note(midi("D5"), BEAT * 2, 0.2, 0.3, 1.0), tg, 0.65, 0.1)
    add(dry_strings, string_note(midi("G5"), BEAT * 2, 0.2, 0.3, 1.0), tg + BEAT * 2, 0.65, -0.1)
    add(dry_bass, sub_note(midi("G1"), BAR * 0.9, 0.5), tg, 1.0, 0.0)
    arp_bar(dry_piano, "G", tg, gain=0.95, pattern="16", vel=0.62)
    tt = tg
    while tt < 56.34:
        u = (tt - tg) / (56.34 - tg)
        add(dry_drums, snare(0.22 + 0.7 * u ** 1.5), tt, 0.7, 0.0)
        if (tt - tg) % BEAT < 0.07:
            add(dry_drums, kick(0.7), tt, 0.8, 0.0)
        tt += max(0.055, BEAT / 2 * (1 - 0.72 * u))
    add(fx, riser(2.4, 0.8), 54.2, 0.8, 0.0)

    # ---------- bar 23 (56.60): FINAL RESOLVE in C major, then gentle cadence F -> C
    tf = FINAL_T
    add(fx, impact(0.95), tf, 0.9, 0.0)
    add(dry_drums, kick(0.95), tf, 0.9, 0.0)
    strings_chord(dry_strings, ["C2", "G2", "C3", "E3", "G3", "C4", "E4"], tf, BAR, gain=1.0, attack=0.08, release=0.9, bright=1.1, width=0.75)
    for nm, v in [("C3", 0.85), ("G3", 0.8), ("C4", 0.85), ("E4", 0.8), ("G4", 0.85), ("C5", 0.9), ("E5", 0.85), ("G5", 0.8)]:
        p_add(piano_note(midi(nm), 2.4, v), tf + (0.0 if midi(nm) < 72 else 0.03), 1.0, np.clip((midi(nm) - 66) / 40, -0.5, 0.5), send_amt=0.7)
    add(dry_bass, sub_note(midi("C2"), BAR * 0.95, 0.62), tf, 1.0, 0.0)
    mel_f = [("E5", 0, 1.0), ("G5", 1, 1.0), ("C6", 2, 2.0)]
    for nm, b, nb in mel_f:
        add(dry_strings, string_note(midi(nm), nb * BEAT, 0.08, 0.4, 1.0), tf + b * BEAT, 0.7, 0.12)
        add(dry_strings, string_note(midi(nm) - 12, nb * BEAT, 0.08, 0.4, 0.9), tf + b * BEAT, 0.5, -0.12)
    for b in range(1, 4):
        add(dry_drums, hat(False, 0.25), tf + b * BEAT + BEAT / 2, 0.5, 0.2)

    # cadence: F (59.10) -> C (61.60)
    t24 = tf + BAR
    arp_bar(dry_piano, "F", t24, gain=0.8, pattern="8", vel=0.5)
    strings_chord(dry_strings, CHORDS["F"]["pad"][:4], t24, BAR, gain=0.5, attack=0.6, release=1.2, bright=0.5)
    add(dry_bass, sub_note(midi("F1"), BEAT * 3, 0.3), t24, 1.0, 0.0)
    t25 = tf + 2 * BAR
    arp_bar(dry_piano, "C", t25, gain=0.85, pattern="8", vel=0.5)
    p_add(piano_note(midi("C6"), 2.5, 0.45), t25 + BEAT * 2, 0.85, 0.2, send_amt=0.75)
    p_add(piano_note(midi("E6"), 2.0, 0.36), t25 + BEAT * 3, 0.8, 0.25, send_amt=0.75)
    p_add(piano_note(midi("C6"), 3.0, 0.5), t25 + BEAT * 4, 0.9, 0.1, send_amt=0.8)
    strings_chord(dry_strings, CHORDS["C"]["pad"][:4], t25, 2.6, gain=0.42, attack=0.7, release=2.2, bright=0.45)
    add(dry_bass, sub_note(midi("C2"), 2.6, 0.3), t25, 1.0, 0.0)

    # ---------- sidechain pump for the drop (36.6-46.6)
    pump = np.ones(N, dtype=np.float32)
    for i in range(int((46.6 - DROP_T) / BEAT) + 1):
        t_k = DROP_T + i * BEAT
        if t_k >= 46.5:
            break
        i0 = int(t_k * SR)
        m = int(0.34 * SR)
        if i0 + m > N:
            break
        tt = np.arange(m) / SR
        env = 1.0 - 0.42 * np.exp(-tt / 0.11) * np.minimum(1, tt / 0.012)
        pump[i0:i0 + m] = np.minimum(pump[i0:i0 + m], env.astype(np.float32))
    # same gentle pump on final bar
    for i in range(4):
        i0 = int((tf + i * BEAT) * SR)
        m = int(0.3 * SR)
        if i0 + m > N:
            break
        tt = np.arange(m) / SR
        pump[i0:i0 + m] = np.minimum(pump[i0:i0 + m], (1.0 - 0.32 * np.exp(-tt / 0.1)).astype(np.float32))

    # ---------- mix buses
    ir = make_ir(2.6, 0.024)
    wet = reverb(send + dry_strings * 0.35, ir, 0.95)
    # stereo widening on strings via tiny delay
    st = dry_strings.copy()
    d = int(0.012 * SR)
    st[d:, 0] = dry_strings[:-d, 0] * 0.35 + dry_strings[d:, 0] * 0.75
    st[d:, 1] = dry_strings[:-d, 1] * 0.35 + dry_strings[d:, 1] * 0.75
    mix = (dry_piano * 0.95 + st * 1.05 * pump[:, None] + dry_bass * 0.95 * (0.55 + 0.45 * pump[:, None]) +
           dry_drums * 0.9 + fx * 0.85 + wet)
    # master EQ: high-pass 30 Hz, gentle air shelf, small low tame
    sos_hp = butter(2, 30, btype="high", fs=SR, output="sos")
    sos_air = butter(2, 3800, btype="high", fs=SR, output="sos")
    sos_low = butter(2, 75, btype="low", fs=SR, output="sos")
    for ch in range(2):
        x = sosfilt(sos_hp, mix[:, ch])
        x = x + 0.55 * sosfilt(sos_air, x) - 0.22 * sosfilt(sos_low, x)
        mix[:, ch] = x.astype(np.float32)
    # fades
    fi = int(0.01 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo0 = int(62.2 * SR)
    mix[fo0:] *= np.linspace(1, 0, N - fo0)[:, None] ** 1.5
    # soft-knee limiter
    peak = np.max(np.abs(mix)) + 1e-9
    mix = mix / peak * 1.25
    mix = np.tanh(mix * 0.85) / 0.85
    # loudness target ~ -14 LUFS
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(SR)
        l = meter.integrated_loudness(mix)
        for _ in range(3):
            l = meter.integrated_loudness(mix)
            mix = mix * 10 ** ((-14.0 - l) / 20.0)
            # soft-knee limiter: linear below 0.62, tanh knee to a 0.875 ceiling (-1.16 dBFS)
            a, c = 0.62, 0.875
            ab = np.abs(mix)
            mix = np.where(ab > a, np.sign(mix) * (a + (c - a) * np.tanh((ab - a) / (c - a))), mix).astype(np.float32)
        print("music LUFS before:", round(l, 2), "after:", round(meter.integrated_loudness(mix), 2), "peak", round(float(np.max(np.abs(mix))), 3))
    except Exception as e:
        mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
        print("pyloudnorm unavailable, peak normalised:", e)
    return mix.astype(np.float32)


def write_wav(path: Path, x: np.ndarray) -> None:
    pcm = np.clip(x, -1, 1)
    # 24-bit PCM
    i = np.round(pcm * (2 ** 23 - 1)).astype(np.int32)
    b = np.zeros((len(x), 6), dtype=np.uint8)
    for ch in range(2):
        v = i[:, ch].astype(np.int32)
        b[:, ch * 3 + 0] = v & 0xFF
        b[:, ch * 3 + 1] = (v >> 8) & 0xFF
        b[:, ch * 3 + 2] = (v >> 16) & 0xFF
    import struct
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        w.writeframes(b.tobytes())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mix = compose()
    write_wav(OUT / "music.wav", mix)
    rms = np.sqrt(np.mean(mix ** 2))
    print("wrote", OUT / "music.wav", "dur", round(len(mix) / SR, 2), "rms dBFS", round(20 * math.log10(rms + 1e-9), 2), "peak", round(float(np.max(np.abs(mix))), 3))
