#!/usr/bin/env python3
"""Build the 35 s soft slowed + reverb edit of Ark Patrol - Let Go.

Source recording: Ark Patrol feat. Veronika Redd, "Let Go" (Heroic Music Group).
The source MP3 is fetched from the Internet Archive item used for this edit and
is never committed. The recording is a copyrighted commercial release: it is
used here because Cameron asked for this track. For posting, add the same
licensed sound in YouTube Shorts if available, or keep the credit below.

Run:
  python3 scripts/audio_build.py --source /tmp/letgo-original.mp3 --out audio
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
import wave
from pathlib import Path

import numpy as np
from scipy import signal

SR = 48000
DUR = 35.0
SLOW = 0.82            # ~18 % slower and ~3.4 semitones down, classic slowed + reverb
SOURCE_OFFSET = 0.45   # seconds into the original before slowing
SOURCE_URL = (
    "https://archive.org/download/ark-patrol-let-go-feat.-veronika-redd-256k/"
    "Ark%20Patrol%20-%20Let%20Go%20(feat.%20Veronika%20Redd)_256k.mp3"
)


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, check=True, **kw)


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == SR and w.getnchannels() == 2 and w.getsampwidth() == 2
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        return x.reshape(-1, 2)


def write_wav(path: Path, x: np.ndarray, bits: int = 16):
    x = np.clip(x, -1.0, 1.0)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(bits // 8)
        w.setframerate(SR)
        if bits == 16:
            w.writeframes((x * 32767.0).astype("<i2").tobytes())
        else:
            # 24-bit little-endian
            v = (x * 8388607.0).astype(np.int32)
            b = np.empty(v.size * 3, dtype=np.uint8)
            b[0::3] = v.reshape(-1) & 0xFF
            b[1::3] = (v.reshape(-1) >> 8) & 0xFF
            b[2::3] = (v.reshape(-1) >> 16) & 0xFF
            w.writeframes(b.tobytes())


def highpass_soft(x: np.ndarray, hz: float = 28.0) -> np.ndarray:
    sos = signal.butter(2, hz, btype="highpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0).astype(np.float32)


def lowpass_soft(x: np.ndarray, hz: float = 10500.0) -> np.ndarray:
    sos = signal.butter(2, hz, btype="lowpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0).astype(np.float32)


def make_ir(seconds: float = 3.4, seed: int = 1995) -> np.ndarray:
    """Warm, dark hall impulse: decaying filtered stereo noise + early taps."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.exp(-t * 1.75) * (1.0 - np.exp(-t * 90.0))
    ir = rng.standard_normal((n, 2)).astype(np.float32) * env[:, None]
    sos = signal.butter(2, 4200.0, btype="lowpass", fs=SR, output="sos")
    ir = signal.sosfilt(sos, ir, axis=0).astype(np.float32)
    sos = signal.butter(2, 180.0, btype="highpass", fs=SR, output="sos")
    ir = signal.sosfilt(sos, ir, axis=0).astype(np.float32)
    # sparse early reflections, slightly different in each channel
    for k, (dt, g) in enumerate([(0.023, 0.50), (0.041, 0.38), (0.067, 0.30), (0.099, 0.22), (0.143, 0.16)]):
        i = int((dt + 0.004 * (k % 2)) * SR)
        ir[i, 0] += g
        ir[int((dt + 0.007) * SR), 1] += g * 0.9
    ir /= np.sqrt(np.sum(ir ** 2, axis=0, keepdims=True))
    return ir


def slow_down(x: np.ndarray, factor: float) -> np.ndarray:
    """Play slower with lower pitch: resample by 1/factor in time."""
    n_out = int(round(len(x) / factor))
    old = np.arange(len(x), dtype=np.float64)
    new = np.linspace(0, len(x) - 1, n_out)
    out = np.empty((n_out, 2), dtype=np.float32)
    for c in range(2):
        out[:, c] = np.interp(new, old, x[:, c]).astype(np.float32)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="/tmp/petrichor/audio/letgo-original.mp3")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "audio"))
    ap.add_argument("--duration", type=float, default=DUR)
    ap.add_argument("--slow", type=float, default=SLOW)
    args = ap.parse_args()
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    src = Path(args.source)
    if not src.exists():
        src.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading source recording...", flush=True)
        req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "petrichor-short/1.0"})
        src.write_bytes(urllib.request.urlopen(req, timeout=120).read())

    td = tempfile.mkdtemp(prefix="petrichor_audio_")
    tmp_wav = Path(td) / "src.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", str(SR), "-ac", "2",
         "-c:a", "pcm_s16le", str(tmp_wav)])
    x = read_wav(tmp_wav)

    # 1. Start a touch in, then slow the whole source (pitch + tempo drop).
    start = int(SOURCE_OFFSET * SR)
    x = x[start:]
    slow = slow_down(x, args.slow)
    # Need enough tail so the reverb does not cut off abruptly.
    need = int((args.duration + 4.0) * SR)
    if len(slow) < need:
        slow = np.pad(slow, ((0, need - len(slow)), (0, 0)))
    slow = slow[:need]

    # 2. Soft tone shaping.
    dry = highpass_soft(lowpass_soft(slow, 11000.0), 28.0)

    # 3. Convolution reverb, pre-delayed by 38 ms.
    pre = int(0.038 * SR)
    ir = make_ir(3.4)
    wet = np.zeros_like(dry)
    mono_for_verb = dry * 0.5
    # True stereo-ish: feed the dry stereo into stereo IR.
    wl = signal.fftconvolve(dry[:, 0], ir[:, 0])[: len(dry) + pre]
    wr = signal.fftconvolve(dry[:, 1], ir[:, 1])[: len(dry) + pre]
    wl = np.concatenate([np.zeros(pre, np.float32), wl])[: len(dry)]
    wr = np.concatenate([np.zeros(pre, np.float32), wr])[: len(dry)]
    # Add a little cross-feed so the tail is wide and smooth.
    wet[:, 0] = 0.78 * wl + 0.22 * wr
    wet[:, 1] = 0.78 * wr + 0.22 * wl
    wet = signal.sosfilt(signal.butter(2, 5200.0, btype="lowpass", fs=SR, output="sos"),
                         wet, axis=0).astype(np.float32)
    wet = highpass_soft(wet, 140.0)
    wet /= max(1e-6, np.sqrt(np.mean(wet[: int(args.duration * SR)] ** 2)))

    # 4. Mix dry + reverb, take exactly the short's length.
    n = int(args.duration * SR)
    dry_rms = np.sqrt(np.mean(dry[:n] ** 2)) + 1e-9
    wet_gain = 0.36 * dry_rms
    mix = 0.82 * dry[:n] + wet_gain * wet[:n]
    # gentle fades
    t = np.arange(n, dtype=np.float32) / SR
    fade_in = np.clip(t / 1.1, 0, 1) ** 1.5
    fade_out = np.clip((args.duration - t) / 2.4, 0, 1) ** 1.7
    mix *= (fade_in * fade_out)[:, None]

    # 5. Loudness normalise to -14 LUFS / -1.5 dBTP (two-pass FFmpeg loudnorm).
    pre_wav = Path(td) / "pre.wav"
    write_wav(pre_wav, mix, 16)
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(pre_wav), "-af",
         "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    txt = p.stderr
    j0 = txt.rfind("{")
    j1 = txt.rfind("}")
    meas = json.loads(txt[j0:j1 + 1])
    print("pass1:", {k: meas[k] for k in ("input_i", "input_tp", "input_lra", "input_thresh")}, flush=True)
    norm_wav = Path(td) / "norm.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(pre_wav), "-af",
         (f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
          f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:"
          "linear=true:print_format=summary"), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(norm_wav)])
    # ffmpeg output is 24-bit; keep it as the final 24-bit WAV.
    run(["ffmpeg", "-v", "error", "-y", "-i", str(norm_wav), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le",
         str(outdir / "letgo-slowed-reverb-35s.wav")])
    run(["ffmpeg", "-v", "error", "-y", "-i", str(outdir / "letgo-slowed-reverb-35s.wav"),
         "-codec:a", "libmp3lame", "-b:a", "256k", str(outdir / "letgo-slowed-reverb-35s.mp3")])
    # QA graphics
    run(["ffmpeg", "-v", "error", "-y", "-i", str(outdir / "letgo-slowed-reverb-35s.wav"),
         "-lavfi", "showwavespic=s=1400x300:colors=white", str(outdir / "waveform.png")])
    run(["ffmpeg", "-v", "error", "-y", "-i", str(outdir / "letgo-slowed-reverb-35s.wav"),
         "-lavfi", "showspectrumpic=s=1400x400:legend=1", str(outdir / "spectrogram.png")])
    info = {
        "track": "Let Go (feat. Veronika Redd)",
        "artist": "Ark Patrol",
        "edit": "slowed + warm hall reverb",
        "slow_factor": args.slow,
        "source_offset_s": SOURCE_OFFSET,
        "duration_s": args.duration,
        "sample_rate": SR,
        "loudness_target": "-14 LUFS, TP -1.5 dBTP",
        "pass1": {k: meas[k] for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")},
        "source_url": SOURCE_URL,
        "rights": "Third-party commercial recording. Requested by Cameron. Not claimed as cleared.",
    }
    (outdir / "music_edit_report.json").write_text(json.dumps(info, indent=2))
    print("wrote audio to", outdir, flush=True)


if __name__ == "__main__":
    main()
