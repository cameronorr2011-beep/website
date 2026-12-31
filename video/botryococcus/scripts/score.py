#!/usr/bin/env python3
"""Original cinematic-tension score for the Botryococcus braunii Short.

Everything is synthesised here (no samples, no third-party music, no licence
needed). 90 BPM, A minor with a C-major resolve at the end. Structure follows
the film: cold drone hook -> ostinato strings -> heavy history -> airy habitat
-> wonder (biology) -> driving refinement -> sparse tense outlook -> resolve.

Writes audio/music.wav (48 kHz stereo, 24-bit).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audio"
SR = 48000
DUR = 167.0
N = int(round(SR * DUR))
BPM = 90.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(1849)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(name: str) -> int:
    i = 1
    while i < len(name) and name[i] in "#b":
        i += 1
    return 12 * (int(name[i:]) + 1) + NOTE[name[:i]]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def buf():
    return np.zeros((N, 2), dtype=np.float32)


def add(bus, sig, t, gain=1.0, pan=0.0):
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
    s = sig[:n]
    if s.ndim == 1:
        ang = (pan + 1.0) * math.pi / 4.0
        bus[i0:i0 + n, 0] += s * gain * math.cos(ang) * 1.4142
        bus[i0:i0 + n, 1] += s * gain * math.sin(ang) * 1.4142
    else:
        bus[i0:i0 + n] += s[:n] * gain


def filt(x, kind, fc, order=2):
    sos = butter(order, fc, btype=kind, fs=SR, output="sos")
    return sosfilt(sos, x).astype(np.float32)


# --------------------------------------------------------------------------- instruments
def saw_voice(f0, dur, att=0.25, rel=0.6, detune=0.006, voices=5, cutoff=1800.0, vib=0.0):
    n = int((dur + rel) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n)
    for v in range(voices):
        d = (v - (voices - 1) / 2) / max(1, (voices - 1) / 2) * detune
        ph = rng.uniform(0, 1)
        f = f0 * (1 + d) * (1 + vib * 0.003 * np.sin(2 * np.pi * 5.1 * t + v))
        phase = np.cumsum(f) / SR + ph
        out += 2.0 * (phase % 1.0) - 1.0
    out /= voices
    env = np.ones(n)
    na = int(att * SR)
    nr = int(rel * SR)
    na = min(na, n)
    env[:na] = np.linspace(0, 1, na) ** 1.5
    env[-nr:] *= np.linspace(1, 0, nr) ** 1.6
    y = filt(out * env, "low", min(cutoff, 9000), 2)
    return y.astype(np.float32)


def pad_chord(notes, dur, att=0.8, rel=1.2, cutoff=1300.0, gain=1.0, bright=0.0):
    """Stereo detuned string/synth pad. notes: list of (name, octave)."""
    L = np.zeros(int((dur + rel) * SR), dtype=np.float32)
    R = np.zeros_like(L)
    for i, nm in enumerate(notes):
        f = hz(midi(f"{nm[0]}{nm[1]}"))
        a = saw_voice(f, dur, att=att, rel=rel, cutoff=cutoff + bright * 900, detune=0.0055, voices=5, vib=0.8)
        pan = (i / max(1, len(notes) - 1) - 0.5) * 1.1
        ang = (pan + 1) * math.pi / 4
        n = min(len(a), len(L))
        L[:n] += a[:n] * math.cos(ang) * gain
        R[:n] += a[:n] * math.sin(ang) * gain
    return np.stack([L, R], axis=1)


def piano(m, dur=2.2, vel=0.8):
    f0 = hz(m)
    n = int((dur + 1.4) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n)
    B = 0.00035 * (1 + (m - 60) * 0.01)
    for k in range(1, 13):
        fk = k * f0 * math.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        amp = (1.0 / k ** (1.45 - 0.3 * vel)) * (0.6 + 0.4 * math.sin(k * 1.7) ** 2)
        sig += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 0.4)) * np.exp(-t * (1.1 + 0.25 * k))
    # hammer noise
    hn = rng.normal(0, 1, n) * np.exp(-t * 180) * 0.08
    sig = (sig + filt(hn, "high", 1200)) * (1 - np.exp(-t * 900)) * vel
    return sig.astype(np.float32)


def sub_bass(m, dur, gain=1.0, drive=0.0):
    f = hz(m)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * (1 + drive)
    env = np.minimum(1, t / 0.04) * np.minimum(1, (dur - t) / 0.12)
    return (np.tanh(x * (1 + drive)) * env * gain).astype(np.float32)


def kick(strength=1.0):
    n = int(0.42 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = 44 + 95 * np.exp(-t * 34)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 8.5)
    x += filt(rng.normal(0, 1, n), "low", 180) * np.exp(-t * 60) * 0.25
    return (np.tanh(x * 1.6) * strength).astype(np.float32)


def taiko(strength=1.0, pitch=1.0):
    n = int(1.3 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = 52 * pitch + 45 * pitch * np.exp(-t * 10)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 3.4)
    nz = filt(rng.normal(0, 1, n), "low", 420) * np.exp(-t * 16) * 0.8
    x = np.tanh((x + nz) * 1.8)
    return (x * strength).astype(np.float32)


def snare(strength=1.0):
    n = int(0.28 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    nz = filt(rng.normal(0, 1, n), "high", 900) * np.exp(-t * 22)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28) * 0.5
    return (np.tanh((nz + tone) * 1.3) * strength).astype(np.float32)


def hat(open_=False):
    n = int((0.22 if open_ else 0.06) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    nz = filt(rng.normal(0, 1, n), "high", 6500, 2)
    return (nz * np.exp(-t * (12 if open_ else 75)) * 0.7).astype(np.float32)


def shaker():
    n = int(0.09 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    nz = filt(rng.normal(0, 1, n), "high", 4200, 2)
    env = np.sin(np.minimum(1, t / 0.02) * np.pi * 0.5) * np.exp(-t * 34)
    return (nz * env).astype(np.float32)


def impact(strength=1.0, tone=38.0):
    n = int(2.8 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sub = np.sin(2 * np.pi * (tone + 40 * np.exp(-t * 14)) * t) * np.exp(-t * 1.7)
    nz = filt(rng.normal(0, 1, n), "low", 900) * np.exp(-t * 5.5) * 0.5
    metal = filt(rng.normal(0, 1, n), "high", 2500) * np.exp(-t * 2.2) * 0.12
    x = np.tanh((sub + nz + metal) * 1.5)
    return (x * strength).astype(np.float32)


def riser(dur, strength=1.0, f0=180.0, f1=1600.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    nz = rng.normal(0, 1, n)
    # sweeping band via time-varying blend of filtered layers
    lo = filt(nz, "low", 900)
    hi = filt(nz, "high", 2500)
    sweep = (lo * (1 - u) + hi * u) * (u ** 2.2)
    tone = np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (u ** 1.6)) / SR) * 0.20 * (u ** 2.0)
    return ((sweep * 0.55 + tone) * strength).astype(np.float32)


def tick(freq=1800.0):
    n = int(0.07 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    return (np.sin(2 * np.pi * freq * t) * np.exp(-t * 70) * 0.6).astype(np.float32)


def reverb(sig, decay=3.2, wet=0.28, seed=7):
    r = np.random.default_rng(seed)
    n_ir = int(decay * SR)
    t = np.arange(n_ir, dtype=np.float64) / SR
    ir = r.normal(0, 1, (n_ir, 2)) * np.exp(-t * (6.9 / decay))[:, None]
    ir = np.stack([filt(ir[:, 0], "low", 5200), filt(ir[:, 1], "low", 5200)], axis=1)
    ir /= np.sqrt((ir ** 2).sum(axis=0, keepdims=True)) + 1e-9
    wet_sig = np.stack([fftconvolve(sig[:, 0], ir[:, 0])[:N], fftconvolve(sig[:, 1], ir[:, 1])[:N]], axis=1)
    return (sig * (1 - wet) + wet_sig.astype(np.float32) * wet).astype(np.float32)


# --------------------------------------------------------------------------- arrangement
def build():
    pad_bus = buf()
    strings_bus = buf()
    piano_bus = buf()
    bass_bus = buf()
    drum_bus = buf()
    fx_bus = buf()

    # ---- sections & harmony (chords as note-name lists) --------------------------------
    # bars: 0 at t=0, bar = 2.6667 s
    def bar_t(b):
        return b * BAR

    # chord progression per 2-bar block (A minor family, with C major resolve at 152.0)
    Am = [("A", 2), ("E", 3), ("A", 3), ("C", 4), ("E", 4)]
    Fm = [("F", 2), ("C", 3), ("F", 3), ("A", 3), ("C", 4)]
    Cm = [("C", 2), ("G", 2), ("E", 3), ("G", 3), ("C", 4)]
    Em = [("E", 2), ("B", 2), ("E", 3), ("G", 3), ("B", 3)]
    Dm = [("D", 2), ("A", 2), ("D", 3), ("F", 3), ("A", 3)]
    Gm = [("G", 2), ("D", 3), ("G", 3), ("B", 3), ("D", 4)]
    prog = []
    # 0-7 hook: Am
    prog.append((0.0, 7.0, Am, 0.55, 700))
    # 7-23 what: Am F C G (2-bar each ~ 4 s)
    for i, ch in enumerate([Am, Fm, Cm, Gm]):
        prog.append((7.0 + i * 4.0, 11.0 + i * 4.0, ch, 0.50 + 0.03 * i, 900 + 80 * i))
    # 23-43 history: Am F Dm Em
    for i, ch in enumerate([Am, Fm, Dm, Em]):
        prog.append((23.0 + i * 5.0, 28.0 + i * 5.0, ch, 0.58 + 0.04 * i, 1000 + 100 * i))
    # 43-54 habitat: F C G Am
    for i, ch in enumerate([Fm, Cm, Gm, Am]):
        prog.append((43.0 + i * 2.75, 45.75 + i * 2.75, ch, 0.44, 1200))
    # 54-83.5 biology: Am F C Em, slower wonder
    for i, ch in enumerate([Am, Fm, Cm, Em, Am, Fm, Cm, Em, Am]):
        s0 = 54.0 + i * 3.3
        if s0 < 83.0:
            prog.append((s0, min(83.5, s0 + 3.3), ch, 0.50 + 0.02 * i, 1300 + 100 * i))
    # 83.5-121.5 refinement: Am Am F G / Am F C G / Am F Dm Em (driving)
    ref_ch = [Am, Am, Fm, Gm, Am, Fm, Cm, Gm, Am, Fm, Dm, Em, Am, Fm]
    for i, ch in enumerate(ref_ch):
        s0 = 83.5 + i * (38.0 / len(ref_ch))
        prog.append((s0, s0 + 38.0 / len(ref_ch), ch, 0.56 + 0.02 * (i % 3), 1000 + 140 * (i % 4)))
    # 121.5-152 outlook: Am F C G / Am F Dm Em / Am F
    out_ch = [Am, Fm, Cm, Gm, Am, Fm, Dm, Em, Am, Fm, Em, Am]
    for i, ch in enumerate(out_ch):
        s0 = 121.5 + i * (30.5 / len(out_ch))
        prog.append((s0, s0 + 30.5 / len(out_ch), ch, 0.45 + 0.02 * (i // 3), 950))
    # 152-167 resolve: F C G C C (C major)
    for i, (ch, g, c) in enumerate([(Fm, 0.58, 1300), (Cm, 0.60, 1500), (Gm, 0.62, 1500), (Cm, 0.66, 1700)]):
        s0 = 152.0 + i * 3.0
        prog.append((s0, min(167.0, s0 + 3.2), ch, g, c))

    for (s0, s1, notes, g, cutoff) in prog:
        d = max(0.4, (s1 - s0) - 0.15)
        ch = pad_chord(notes, d, att=0.55, rel=1.0, cutoff=cutoff, gain=g * 0.30, bright=cutoff / 3000)
        add(pad_bus, ch, s0, 1.0)
        # cello-ish low root an octave below
        low = pad_chord([(notes[0][0], int(notes[0][1]) - 1)], d, att=0.35, rel=0.8, cutoff=520, gain=g * 0.34)
        add(pad_bus, low, s0, 1.0)

    # ---- ostinato strings (eighths) from 7.0 to 121.0 and again 152-164 -------------------
    def ostinato(t0, t1, pattern_midis, gain=0.16, cutoff=2100.0, step=BEAT / 2, octave_shift=0):
        t = t0
        k = 0
        while t < t1 - 0.05:
            m = pattern_midis[k % len(pattern_midis)] + octave_shift
            f = hz(m)
            v = saw_voice(f, 0.16, att=0.012, rel=0.10, cutoff=cutoff, detune=0.004, voices=3)
            acc = 1.0 if k % 4 == 0 else 0.72
            add(strings_bus, v, t, gain * acc, pan=(-0.35 if k % 2 == 0 else 0.35))
            t += step
            k += 1

    Am_pat = [midi("A3"), midi("A3"), midi("C4"), midi("B3"), midi("A3"), midi("E4"), midi("D4"), midi("C4")]
    F_pat = [midi("F3"), midi("F3"), midi("A3"), midi("G3"), midi("F3"), midi("C4"), midi("B3"), midi("A3")]
    C_pat = [midi("C4"), midi("C4"), midi("E4"), midi("D4"), midi("C4"), midi("G4"), midi("F4"), midi("E4")]
    G_pat = [midi("G3"), midi("G3"), midi("B3"), midi("A3"), midi("G3"), midi("D4"), midi("C4"), midi("B3")]
    pats = [Am_pat, F_pat, C_pat, G_pat]

    # 7-23: gentle ostinato, 1 bar per chord (4 s = 1.5 bars; simply rotate every 3.0 s)
    for i in range(16):
        ostinato(7.0 + i * 1.0, 8.0, pats[i % 4], gain=0.10 + 0.004 * i, cutoff=1500 + 40 * i)
    # 23-43: stronger, octave doubling
    for i in range(40):
        ostinato(23.0 + i * 0.5, 23.5, pats[(i // 2) % 4], gain=0.13, cutoff=1900, octave_shift=(12 if i % 2 else 0))
    # 43-54: light arpeggio
    for i in range(22):
        ostinato(43.0 + i * 0.5, 43.5, pats[(i // 2) % 4], gain=0.085, cutoff=1600)
    # 54-83.5: sparse highs
    for i in range(2):
        pass
    for i in range(30):
        ostinato(54.0 + i * 1.0, 55.0, pats[(i // 2) % 4], gain=0.07, cutoff=2100, octave_shift=12)
    # 83.5-121.5: driving 16th feel (eighth at 90 BPM is 0.333 s; add second layer)
    for i in range(114):
        ostinato(83.5 + i * (BEAT / 2), 83.5 + (i + 1) * (BEAT / 2), pats[(i // 8) % 4], gain=0.155, cutoff=2300,
                 octave_shift=(12 if i % 8 in (2, 5, 7) else 0))
    for i in range(114):
        ostinato(83.5 + i * (BEAT / 4), 83.5 + (i + 1) * (BEAT / 4), pats[(i // 16) % 4], gain=0.05, cutoff=2600, octave_shift=12)
    # 121.5-152: sparse, low ostinato
    for i in range(46):
        ostinato(121.5 + i * 0.667, 122.2, pats[(i // 4) % 4], gain=0.08, cutoff=1500, octave_shift=-12)
    # 152-164: warm arpeggio
    for i in range(24):
        ostinato(152.0 + i * 0.5, 152.5, [C_pat, F_pat, C_pat, F_pat][(i // 8) % 4], gain=0.11, cutoff=2200, octave_shift=12)

    # ---- piano motifs -------------------------------------------------------------------
    # hook: single low notes
    for tt, nm, v in [(0.10, "A2", 0.9), (1.35, "E3", 0.75), (2.85, "A3", 1.0), (4.60, "C4", 0.7), (5.80, "B3", 0.65)]:
        add(piano_bus, piano(midi(nm), 2.6, v), tt, 0.55)
    # what: gentle melody over the chords
    mel = [(7.3, "E4"), (8.6, "A4"), (9.9, "C5"), (11.2, "B4"), (12.6, "A4"), (14.0, "F4"),
           (15.3, "A4"), (16.6, "C5"), (18.0, "D5"), (19.3, "C5"), (20.3, "B4"), (21.6, "G4")]
    for tt, nm in mel:
        add(piano_bus, piano(midi(nm), 2.0, 0.62), tt, 0.40, pan=rng.uniform(-0.25, 0.25))
    # biology wonder melody
    mel2 = [(54.5, "E5"), (55.8, "A5"), (57.1, "G5"), (58.4, "E5"), (59.8, "C5"), (61.1, "F5"),
            (62.4, "E5"), (63.7, "A4"), (65.5, "C5"), (66.8, "E5"), (68.2, "D5"), (69.5, "C5"),
            (71.0, "A4"), (72.6, "E5"), (74.0, "G5"), (75.5, "E5"), (77.0, "D5"), (78.5, "B4"),
            (80.0, "C5"), (81.5, "E5")]
    for tt, nm in mel2:
        add(piano_bus, piano(midi(nm), 2.4, 0.60), tt, 0.34, pan=rng.uniform(-0.3, 0.3))
    # outlook sparse low motif
    for tt, nm in [(121.8, "A3"), (123.6, "E4"), (125.5, "C4"), (128.4, "B3"), (130.2, "D4"), (132.0, "A3"),
                   (133.3, "E4"), (136.0, "C4"), (137.8, "A3"), (140.9, "F3"), (142.6, "E3"), (144.4, "D3"),
                   (146.0, "A3"), (148.0, "C4"), (149.8, "B3")]:
        add(piano_bus, piano(midi(nm), 3.0, 0.58), tt, 0.42, pan=rng.uniform(-0.25, 0.25))
    # end: warm resolve arpeggio C major
    for i, (tt, nm) in enumerate([(152.5, "C4"), (153.2, "E4"), (153.9, "G4"), (154.6, "C5"), (155.3, "E5"),
                                   (156.0, "G5"), (156.9, "E5"), (157.8, "C5"), (158.7, "G4"), (159.6, "C4"),
                                   (160.5, "E4"), (161.4, "G4"), (162.6, "C5")]):
        add(piano_bus, piano(midi(nm), 3.2, 0.66), tt, 0.46, pan=(-0.2 if i % 2 else 0.2))

    # ---- bass, drums, hits ---------------------------------------------------------------
    # sub bass roots per 2-beat
    def bass_line(t0, t1, root_name="A1", gain=0.55, drive=0.2, step=BEAT * 2):
        t = t0
        while t < t1 - 0.1:
            add(bass_bus, sub_bass(midi(root_name), min(step, t1 - t + 0.1), gain, drive), t, 1.0)
            t += step

    bass_line(0.0, 7.0, "A1", 0.50, 0.1, 2 * BAR)
    bass_line(7.0, 23.0, "A1", 0.34, 0.1, BAR)
    bass_line(23.0, 43.0, "A1", 0.45, 0.25, BAR)
    bass_line(43.0, 54.0, "F1", 0.34, 0.1, BAR)
    bass_line(54.0, 83.5, "A1", 0.38, 0.1, BAR)
    bass_line(83.5, 121.5, "A1", 0.56, 0.35, BEAT)
    bass_line(121.5, 152.0, "A1", 0.44, 0.15, 2 * BEAT)
    bass_line(152.0, 166.0, "C2", 0.46, 0.1, BAR)

    # drums: build from 23 s, full drive 83.5-121.5, lighter before/after
    def drum_loop(t0, t1, kick_g=0.8, taiko_every=2, snare_g=0.0, hat_g=0.0, shaker_g=0.0, sixteenths=False):
        t = t0
        k = 0
        while t < t1 - 0.05:
            if k % 4 == 0:
                add(drum_bus, kick(kick_g), t, 1.0)
            if taiko_every and k % (4 * taiko_every) == 2 * taiko_every:
                add(drum_bus, taiko(0.55, 0.9 if (k // 8) % 2 else 1.0), t, 1.0)
            if snare_g and k % 4 == 2:
                add(drum_bus, snare(snare_g), t, 1.0, pan=0.08)
            if hat_g:
                add(drum_bus, hat(k % 8 == 7), t, hat_g, pan=-0.18)
            if shaker_g and sixteenths:
                add(drum_bus, shaker(), t + BEAT / 4, shaker_g, pan=0.25)
            t += BEAT / 2
            k += 1

    drum_loop(7.0, 23.0, kick_g=0.42, taiko_every=0, snare_g=0.0, hat_g=0.0, shaker_g=0.10, sixteenths=True)
    drum_loop(23.0, 43.0, kick_g=0.62, taiko_every=2, snare_g=0.0, hat_g=0.05, shaker_g=0.13, sixteenths=True)
    drum_loop(43.0, 54.0, kick_g=0.34, taiko_every=0, snare_g=0.0, hat_g=0.0, shaker_g=0.14, sixteenths=True)
    drum_loop(54.0, 83.5, kick_g=0.40, taiko_every=4, snare_g=0.0, hat_g=0.0, shaker_g=0.0)
    drum_loop(83.5, 121.5, kick_g=0.86, taiko_every=2, snare_g=0.42, hat_g=0.16, shaker_g=0.20, sixteenths=True)
    drum_loop(121.5, 140.5, kick_g=0.56, taiko_every=2, snare_g=0.0, hat_g=0.04, shaker_g=0.10, sixteenths=True)
    drum_loop(140.5, 152.0, kick_g=0.40, taiko_every=4, snare_g=0.0, hat_g=0.0, shaker_g=0.0)
    drum_loop(152.0, 162.0, kick_g=0.52, taiko_every=2, snare_g=0.0, hat_g=0.05, shaker_g=0.14, sixteenths=True)

    # snare rolls into the big section changes
    for (t_end, dur, g) in [(54.0, 1.6, 0.30), (101.3, 1.2, 0.34), (121.5, 2.2, 0.36), (152.0, 2.2, 0.40)]:
        n = int(dur / (BEAT / 4))
        for i in range(n):
            tt = t_end - dur + i * (BEAT / 4)
            gg = g * (0.25 + 0.75 * (i / max(1, n - 1)) ** 1.5)
            add(drum_bus, snare(gg * 0.7), tt, 1.0, pan=rng.uniform(-0.2, 0.2))

    # risers and impacts
    add(fx_bus, riser(2.8, 0.55), 7.0 - 2.8, 1.0)
    add(fx_bus, riser(3.0, 0.60), 23.0 - 3.0, 1.0)
    add(fx_bus, riser(2.0, 0.45), 43.0 - 2.0, 1.0)
    add(fx_bus, riser(3.4, 0.75), 54.0 - 3.4, 1.0)
    add(fx_bus, riser(2.4, 0.55), 83.5 - 2.4, 1.0)
    add(fx_bus, riser(2.8, 0.70), 101.3 - 2.8, 1.0)
    add(fx_bus, riser(3.6, 0.90), 121.5 - 3.6, 1.0)
    add(fx_bus, riser(3.2, 0.60), 140.5 - 3.2, 1.0)
    add(fx_bus, riser(4.0, 1.00), 152.0 - 1.6, 1.0)
    for (tt, g, tn) in [(0.05, 0.95, 36), (2.85, 0.75, 40), (7.0, 0.55, 40), (23.0, 0.75, 36), (39.65, 0.65, 38),
                        (43.0, 0.45, 44), (54.0, 0.90, 36), (83.5, 0.75, 36), (101.45, 0.80, 38),
                        (105.9, 0.70, 40), (116.0, 0.55, 38), (121.6, 0.85, 36), (133.25, 0.70, 40),
                        (140.85, 0.80, 34), (152.2, 1.00, 36), (158.0, 0.6, 40), (162.0, 0.8, 40)]:
        add(fx_bus, impact(g, tn), tt, 1.0)
    # ticks / pulses for kinetic moments
    for tt in (wt_tick := [3.05, 8.0, 14.6, 20.35, 54.6, 66.75, 79.2, 85.6, 101.5, 116.0, 121.7, 133.3, 145.8, 152.4, 158.0]):
        add(fx_bus, tick(1500 + 200 * (int(tt * 10) % 3)), tt, 0.16, pan=0.15)

    # simple sidechain pump on the pad/strings/bass from the kick schedule
    pump = np.ones(N, dtype=np.float32)
    for (t0, t1, depth) in [(83.5, 121.5, 0.38), (23.0, 43.0, 0.20), (121.5, 140.5, 0.20)]:
        t = t0
        while t < t1:
            i0 = int(t * SR)
            n = int(0.30 * SR)
            if i0 + n < N:
                pump[i0:i0 + n] *= 1.0 - depth * np.exp(-np.arange(n) / (0.085 * SR))
            t += BEAT / 2
    pad_bus *= pump[:, None]
    strings_bus *= (1.0 - (1.0 - pump[:, None]) * 0.5)
    bass_bus *= pump[:, None]

    # ---- reverb + mix -------------------------------------------------------------------
    wet_in = (pad_bus * 0.9 + strings_bus * 0.55 + piano_bus * 0.7 + drum_bus * 0.10 + fx_bus * 0.35)
    wet = reverb(wet_in, decay=3.4, wet=0.30, seed=1849)
    dry = pad_bus * 1.0 + strings_bus * 0.85 + piano_bus * 0.9 + bass_bus * 0.9 + drum_bus * 0.8 + fx_bus * 0.85
    # dry signal is fully contained in wet_in mix; combine as dry + reverb tail only
    tail = wet - wet_in * 0.70
    mix = dry + tail * 1.0
    # gentle master EQ: high-pass 28 Hz, air shelf
    mix[:, 0] = filt(mix[:, 0], "high", 28, 2)
    mix[:, 1] = filt(mix[:, 1], "high", 28, 2)
    peak = np.abs(mix).max()
    mix = mix / peak * 0.89
    # soft clip
    mix = np.tanh(mix * 1.15) / np.tanh(1.15) * 0.89
    # final fade out
    fi = int(1.6 * SR)
    mix[-fi:] *= np.linspace(1, 0, fi)[:, None] ** 1.4
    return mix.astype(np.float32)


if __name__ == "__main__":
    m = build()
    sf.write(OUT / "music.wav", m, SR, subtype="PCM_24")
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    print("music.wav written, LUFS:", round(meter.integrated_loudness(m.astype(np.float64)), 2), "peak:", round(float(np.abs(m).max()), 3))
