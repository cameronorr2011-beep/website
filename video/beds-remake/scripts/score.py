#!/usr/bin/env python3
"""Original score for "What Bed Are You Sleeping In?" (remake): calm felt piano + strings that swell.

Everything is synthesised here (no samples, no third-party music, no licence
needed). Chord changes follow the shot boundaries in timeline.py. Writes
audio/music.wav (48 kHz stereo 24-bit).
"""
from __future__ import annotations

import math
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import DUR, SHOTS

ROOT = HERE.parent
OUT = ROOT / "audio"
SR = 48000
N = int(round(SR * DUR))
BPM = 76.0
BEAT = 60.0 / BPM
rng = np.random.default_rng(20261229)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(name: str) -> int:
    i = 1
    while i < len(name) and name[i] in "#b":
        i += 1
    return 12 * (int(name[i:]) + 1) + NOTE[name[:i]]


def hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12.0)


def buf() -> np.ndarray:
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
    if sig.ndim == 1:
        ang = (pan + 1.0) * math.pi / 4.0
        bus[i0:i0 + n, 0] += sig[:n] * gain * math.cos(ang) * 1.4142
        bus[i0:i0 + n, 1] += sig[:n] * gain * math.sin(ang) * 1.4142
    else:
        bus[i0:i0 + n] += sig[:n] * gain


# --------------------------------------------------------------------------- felt piano
def piano_note(m: float, dur: float, vel: float = 0.8) -> np.ndarray:
    f0 = hz(m)
    n = int((dur + 1.8) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    B = 0.00035 * (1 + (m - 60) * 0.01)
    bright = 0.40 + 0.40 * vel           # felt piano: softer upper partials
    for k in range(1, 15):
        fk = k * f0 * math.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        amp = (1.0 / k ** (1.55 - 0.30 * bright)) * (0.6 + 0.4 * math.sin(k * 1.7) ** 2) * math.exp(-fk / 5200.0)
        tau = (1.2 + 0.9 * (60.0 / f0) ** 0.25) / (1 + 0.22 * k)
        sig += amp * np.exp(-t / tau) * np.sin(2 * math.pi * fk * t + rng.uniform(0, 0.3))
    # soft felt hammer thump
    nt = int(0.014 * SR)
    th = rng.normal(0, 1, nt) * np.exp(-np.arange(nt) / (0.003 * SR))
    th = sosfilt(butter(2, [250, 2200], btype="band", fs=SR, output="sos"), th)
    sig[:nt] += 0.18 * th / (np.max(np.abs(th)) + 1e-9)
    att = int(0.006 * SR)
    sig[:att] *= np.linspace(0, 1, att) ** 0.8
    cut = int(dur * SR)
    if cut < n:
        rel = int(0.5 * SR)
        env = np.ones(n)
        env[cut:] = np.exp(-np.arange(n - cut) / (rel * 0.28))
        sig *= env
    sig *= vel * 0.17
    return sig.astype(np.float32)


# --------------------------------------------------------------------------- strings
def string_note(m: float, dur: float, attack: float = 0.7, release: float = 0.9, bright: float = 1.0, voices: int = 5) -> np.ndarray:
    f0 = hz(m)
    n = int((dur + release + 0.05) * SR)
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)
    for v in range(voices):
        det = (v - (voices - 1) / 2) / ((voices - 1) / 2 + 1e-9) * 0.0065
        vib = 0.0030 * np.sin(2 * math.pi * (4.6 + 0.35 * v) * t + v * 1.7) * np.clip(t / 1.2, 0, 1)
        phase = 2 * math.pi * f0 * (1 + det) * np.cumsum(1 + vib) / SR + v * 2.1
        maxk = int(min(40, 8500 / f0))
        for k in range(1, maxk + 1):
            out += np.sin(k * phase) / k
    env = np.ones(n)
    na = int(attack * SR)
    env[:na] = (np.arange(na) / na) ** 1.6
    nr = int(release * SR)
    env[-nr:] *= (1 - np.arange(nr) / nr) ** 1.5
    out = np.tanh(out * 0.30) * env
    cutoff = min(10000, 2200 + 2300 * bright)
    out = sosfilt(butter(2, cutoff, btype="low", fs=SR, output="sos"), out)
    out = sosfilt(butter(2, 85, btype="high", fs=SR, output="sos"), out)
    return (out * 0.085).astype(np.float32)


def strings_chord(bus, chord, t, dur, gain=1.0, attack=0.7, release=0.9, bright=1.0, width=0.55):
    for i, nm in enumerate(chord):
        pan = (i / max(1, len(chord) - 1) - 0.5) * 2 * width
        add(bus, string_note(midi(nm), dur, attack, release, bright), t, gain, pan)
    add(bus, string_note(midi(chord[0]) - 12, dur, attack * 1.2, release, bright * 0.6), t, gain * 0.6, 0.0)


# --------------------------------------------------------------------------- percussion / fx
def felt_kick(vel: float = 1.0) -> np.ndarray:
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 44 + 70 * np.exp(-t / 0.035)
    ph = 2 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.20)
    click = sosfilt(butter(2, 900, btype="low", fs=SR, output="sos"), rng.normal(0, 1, n) * np.exp(-t / 0.006)) * 0.2
    return (np.tanh((body + click) * 1.3) * vel * 0.7).astype(np.float32)


def sub_note(m: float, dur: float, gain: float = 1.0) -> np.ndarray:
    f = hz(m)
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.12)
    x = np.sin(2 * math.pi * f * t) + 0.18 * np.sin(2 * math.pi * 2 * f * t + 0.4)
    return (np.tanh(x * 0.85) * env * 0.36 * gain).astype(np.float32)


def swell(dur: float, gain: float = 1.0) -> np.ndarray:
    """Soft airy swell (filtered noise rising), used before the lagoon and the resolve."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    lo = sosfilt(butter(2, [300, 1400], btype="band", fs=SR, output="sos"), nz)
    mid = sosfilt(butter(2, [1200, 4200], btype="band", fs=SR, output="sos"), nz)
    hi = sosfilt(butter(2, [3500, 9000], btype="band", fs=SR, output="sos"), nz)
    u = (t / dur) ** 1.6
    x = lo * (1 - u) * 0.8 + mid * np.sin(u * math.pi) * 0.8 + hi * u * 0.7
    x = x * (t / dur) ** 2.0
    return (x * 0.34 * gain).astype(np.float32)


def impact(gain: float = 1.0) -> np.ndarray:
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    f = 32 + 55 * np.exp(-t / 0.07)
    boom = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.65)
    nz = sosfilt(butter(2, 420, btype="low", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.3) * 0.5
    return (np.tanh((boom + nz) * 1.2) * gain * 0.8).astype(np.float32)


def make_ir(t60: float = 2.9, pre: float = 0.024) -> np.ndarray:
    n = int((t60 * 1.25) * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2), dtype=np.float32)
    for ch in range(2):
        x = rng.normal(0, 1, n) * np.exp(-t * (6.9 / t60))
        x = sosfilt(butter(2, [160, 6200], btype="band", fs=SR, output="sos"), x)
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
    "D":  dict(pad=["D2", "A2", "D3", "F#3", "A3", "D4"], arp=["D3", "A3", "D4", "F#4", "A4", "F#4", "D4", "A3"], bass="D2", top=["A4", "D5", "F#5"]),
    "Bm": dict(pad=["B2", "F#3", "B3", "D4", "F#4", "B4"], arp=["B2", "F#3", "B3", "D4", "F#4", "D4", "B3", "F#3"], bass="B1", top=["F#4", "B4", "D5"]),
    "G":  dict(pad=["G2", "D3", "G3", "B3", "D4", "G4"], arp=["G2", "D3", "G3", "B3", "D4", "B3", "G3", "D3"], bass="G1", top=["G4", "B4", "D5"]),
    "A":  dict(pad=["A2", "E3", "A3", "C#4", "E4", "A4"], arp=["A2", "E3", "A3", "C#4", "E4", "C#4", "A3", "E3"], bass="A1", top=["A4", "C#5", "E5"]),
    "Em": dict(pad=["E2", "B2", "E3", "G3", "B3", "E4"], arp=["E3", "B3", "E4", "G4", "B4", "G4", "E4", "B3"], bass="E1", top=["G4", "B4", "E5"]),
    "F#m": dict(pad=["F#2", "C#3", "F#3", "A3", "C#4", "F#4"], arp=["F#2", "C#3", "F#3", "A3", "C#4", "A3", "F#3", "C#3"], bass="F#1", top=["A4", "C#5", "F#5"]),
}

# per-shot plan: (chords, style dict)
PLAN = {
    "cliff":  (["D", "Bm", "G", "A"],  dict(arp=0.46, arp8=0.5, pad=0.0, pad_grow=0.42, bright=0.35, mel=0.42, mel8=0.34, pulse=0.0, sub=0.0, oct=0.0, shim=0.0)),
    "rain":   (["Bm", "G", "D", "A"],  dict(arp=0.48, arp8=0.52, pad=0.42, pad_grow=0.52, bright=0.45, mel=0.44, mel8=0.38, pulse=0.0, sub=0.22, oct=0.0, shim=0.18)),
    "aurora": (["G", "Em", "D", "A"],  dict(arp=0.46, arp8=0.50, pad=0.50, pad_grow=0.58, bright=0.55, mel=0.46, mel8=0.42, pulse=0.0, sub=0.24, oct=0.0, shim=0.36)),
    "neon":   (["F#m", "D", "A", "Bm"], dict(arp=0.50, arp8=0.54, pad=0.52, pad_grow=0.60, bright=0.58, mel=0.44, mel8=0.40, pulse=0.26, sub=0.30, oct=0.0, shim=0.22)),
    "desert": (["Bm", "G", "D", "A"],  dict(arp=0.42, arp8=0.46, pad=0.50, pad_grow=0.58, bright=0.50, mel=0.44, mel8=0.38, pulse=0.0, sub=0.24, oct=0.0, shim=0.34)),
    "lagoon": (["D", "A", "Bm", "G"],  dict(arp=0.62, arp8=0.66, pad=0.66, pad_grow=0.86, bright=0.80, mel=0.62, mel8=0.56, pulse=0.42, sub=0.40, oct=0.44, shim=0.50)),
    "home":   (["G", "D", "Em", "A"],  dict(arp=0.40, arp8=0.36, pad=0.40, pad_grow=0.62, bright=0.42, mel=0.46, mel8=0.40, pulse=0.0, sub=0.22, oct=0.0, shim=0.26)),
}
SHOT = {s[0]: (s[1], s[2]) for s in SHOTS}


def compose():
    dry_piano = buf(); dry_strings = buf(); dry_bass = buf(); dry_perc = buf(); fx = buf(); send = buf()

    def p_add(sig, t, gain=1.0, pan=0.0, send_amt=0.6):
        add(dry_piano, sig, t, gain, pan)
        add(send, sig, t, gain * send_amt, pan)

    # ---------------- opening: soft impact + low D and a single felt note
    add(fx, impact(0.55), 0.00, 1.0, 0.0)
    add(dry_bass, sub_note(midi("D2"), 3.4, 0.42), 0.00, 1.0, 0.0)
    p_add(piano_note(midi("D3"), 2.6, 0.52), 0.06, 1.0, -0.1)
    p_add(piano_note(midi("A4"), 2.0, 0.40), 0.62, 0.9, 0.2)

    for name, (chords, st) in PLAN.items():
        t0, t1 = SHOT[name]
        n = len(chords)
        sd = (t1 - t0) / n
        for i, ch in enumerate(chords):
            t = t0 + i * sd
            c = CHORDS[ch]
            last = i == n - 1
            # pad / strings
            g_pad = st["pad"] + (st["pad_grow"] - st["pad"]) * (i / max(1, n - 1))
            if g_pad > 0.01:
                strings_chord(dry_strings, c["pad"][:5], t, sd + 0.35, gain=g_pad, attack=min(0.9, sd * 0.45), release=min(1.1, sd * 0.6), bright=st["bright"] + 0.06 * i)
            # shimmer: high string an octave above top notes
            if st["shim"] > 0.01:
                add(dry_strings, string_note(midi(c["top"][2]) + 12, sd, 0.9, 1.0, 1.2, voices=3), t, st["shim"] * 0.22, 0.35)
                add(dry_strings, string_note(midi(c["top"][0]) + 12, sd, 0.9, 1.0, 1.15, voices=3), t, st["shim"] * 0.16, -0.35)
            # piano arpeggio in 8ths across the chord span
            k = max(1, int(round(sd / (BEAT / 2))))
            for j in range(k):
                tt = t + j * (sd / k)
                nm = c["arp"][j % 8]
                m = midi(nm)
                v = st["arp"] * (1.0 if j % 4 == 0 else 0.82 if j % 2 == 0 else 0.70)
                p_add(piano_note(m, min(1.6, sd / k * 2.2 + 0.4), v), tt, 0.95, np.clip((m - 64) / 40.0, -0.5, 0.5) * 0.5)
                if st["oct"] > 0.01 and j % 2 == 0:
                    p_add(piano_note(m + 12, 1.4, st["oct"] * 0.8), tt, 0.75, 0.25 if j % 4 == 0 else -0.2)
            # melody notes (octave up), two per chord
            p_add(piano_note(midi(c["top"][2]) + 12, 1.8, st["mel"]), t + 0.04, 0.9, 0.15)
            p_add(piano_note(midi(c["top"][1]) + 12, 1.6, st["mel8"]), t + sd * 0.5, 0.85, -0.1)
            if st["oct"] > 0.01:
                add(dry_strings, string_note(midi(c["top"][0]) + 12, sd * 0.96, 0.14, 0.35, 1.0), t, st["mel"] * 0.85, 0.12)
                add(dry_strings, string_note(midi(c["top"][2]) + 12, sd * 0.7, 0.2, 0.4, 1.05), t + sd * 0.35, st["mel"] * 0.7, -0.12)
            # sub bass
            if st["sub"] > 0.01:
                add(dry_bass, sub_note(midi(c["bass"]), sd * 0.92, st["sub"]), t, 1.0, 0.0)
            # felt pulse
            if st["pulse"] > 0.01:
                nb = max(1, int(round(sd / BEAT)))
                for b in range(nb):
                    add(dry_perc, felt_kick(st["pulse"] * (1.0 if b % 2 == 0 else 0.72)), t + b * (sd / nb), 0.85, 0.0)

    # ---------------- lagoon lift: swell + impact into shot 01
    lag_t = SHOT["lagoon"][0]
    add(fx, swell(2.6, 0.9), lag_t - 2.6, 0.9, 0.0)
    add(fx, impact(0.8), lag_t, 0.8, 0.0)
    for nm, v in [("D2", 0.6), ("A2", 0.55), ("D3", 0.62), ("F#3", 0.55), ("A3", 0.6), ("D4", 0.62), ("F#4", 0.58), ("A4", 0.62), ("D5", 0.66)]:
        p_add(piano_note(midi(nm), 2.8, v), lag_t + (0.0 if midi(nm) < 72 else 0.025), 1.0, np.clip((midi(nm) - 66) / 40, -0.5, 0.5), send_amt=0.7)

    # ---------------- closing resolution on D (66.35 s): final chord, high sparkles, fade
    res_t = 66.35
    add(fx, impact(0.6), res_t, 0.8, 0.0)
    strings_chord(dry_strings, ["D2", "A2", "D3", "F#3", "A3", "D4", "F#4"], res_t, 1.7, gain=0.80, attack=0.4, release=1.4, bright=0.7, width=0.7)
    for nm, v in [("D3", 0.62), ("A3", 0.58), ("D4", 0.64), ("F#4", 0.58), ("A4", 0.64), ("D5", 0.68), ("F#5", 0.60), ("A5", 0.55), ("D6", 0.6)]:
        p_add(piano_note(midi(nm), 2.6, v), res_t + (0.0 if midi(nm) < 74 else 0.035), 1.0, np.clip((midi(nm) - 68) / 38, -0.55, 0.55), send_amt=0.75)
    p_add(piano_note(midi("F#6"), 2.2, 0.34), res_t + 0.92, 0.8, 0.3, send_amt=0.85)
    p_add(piano_note(midi("A6"), 2.2, 0.30), res_t + 1.38, 0.8, -0.25, send_amt=0.85)
    add(dry_bass, sub_note(midi("D2"), 1.9, 0.42), res_t, 1.0, 0.0)
    # soft swell into the resolve
    add(fx, swell(2.2, 0.55), res_t - 2.2, 0.7, 0.0)

    # ---------------- buses
    ir = make_ir(2.9, 0.024)
    wet = reverb(send + dry_strings * 0.32, ir, 0.95)
    st = dry_strings.copy()
    d = int(0.013 * SR)
    st[d:, 0] = dry_strings[:-d, 0] * 0.35 + dry_strings[d:, 0] * 0.75
    st[d:, 1] = dry_strings[:-d, 1] * 0.35 + dry_strings[d:, 1] * 0.75
    mix = dry_piano * 0.95 + st * 1.0 + dry_bass * 0.95 + dry_perc * 0.85 + fx * 0.80 + wet

    sos_hp = butter(2, 28, btype="high", fs=SR, output="sos")
    sos_air = butter(2, 4200, btype="high", fs=SR, output="sos")
    sos_low = butter(2, 75, btype="low", fs=SR, output="sos")
    for ch in range(2):
        x = sosfilt(sos_hp, mix[:, ch])
        x = x + 0.42 * sosfilt(sos_air, x) - 0.20 * sosfilt(sos_low, x)
        mix[:, ch] = x.astype(np.float32)
    fi = int(0.01 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo0 = int((DUR - 1.05) * SR)
    mix[fo0:] *= np.linspace(1, 0, N - fo0)[:, None] ** 1.4

    # master: gentle soft-knee to about -15.5 LUFS for the bed (mix.py lifts to -14 overall)
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(SR)
        a, c = 0.60, 0.875
        for _ in range(4):
            l = meter.integrated_loudness(mix)
            mix = mix * 10 ** ((-15.5 - l) / 20.0)
            ab = np.abs(mix)
            mix = np.where(ab > a, np.sign(mix) * (a + (c - a) * np.tanh((ab - a) / (c - a))), mix).astype(np.float32)
        print("music LUFS:", round(meter.integrated_loudness(mix), 2), "peak", round(float(np.max(np.abs(mix))), 3))
    except Exception as e:
        mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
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
