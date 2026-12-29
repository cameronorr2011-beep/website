#!/usr/bin/env python3
"""Build the timeline, mix voice + music bed + SFX, and normalise to about -14 LUFS."""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "source"
AUDIO = SRC / "audio"
REPO = ROOT.parents[1]
ASSETS = REPO / ".assets"
SR = 48000

ORDER = ["00-intro", "10-fire-hd-10", "09-galaxy-tab-a11-plus", "08-galaxy-tab-s10-fe", "07-ipad-a16",
         "06-legion-tab-gen-5", "05-ipad-mini", "04-galaxy-tab-s11", "03-ipad-air-m4", "02-surface-pro-13",
         "01-ipad-pro-m5", "11-checklist", "12-outro"]
MUSIC = ASSETS / "music" / "incompetech" / "carefree.mp3"
SFX_FILES = {
    "whoosh": ASSETS / "sfx" / "freesound" / "830856_whoosh-low.mp3",
    "swish": ASSETS / "sfx" / "freesound" / "393811_swish-single-4.mp3",
    "data": ASSETS / "sfx" / "freesound" / "222493_digital-data-whoosh.mp3",
    "impact": ASSETS / "sfx" / "freesound" / "754422_deep-cinematic-impact-3.mp3",
    "hit": ASSETS / "sfx" / "freesound" / "685732_long-hit-reverb.mp3",
    "click": ASSETS / "sfx" / "freesound" / "553077_foley-camera-button.mp3",
    "keys": ASSETS / "sfx" / "freesound" / "432432_cherry-mx-brown-mechanical-keyboard.mp3",
}


def decode(path: Path, ch: int = 2) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", str(ch), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, ch).astype(np.float32).copy()


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout.strip()
    return float(out)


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


def write_wav(path: Path, arr: np.ndarray) -> None:
    arr = np.clip(arr, -0.999, 0.999)
    data = (arr * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data.tobytes())


def find_word(words: list[dict], pattern: str, start_after: float = 0.0, case_sensitive: bool = False) -> float:
    rx = re.compile(pattern, 0 if case_sensitive else re.I)
    for w in words:
        if w["start"] >= start_after and rx.search(w["text"]):
            return w["start"]
    return start_after


def main() -> None:
    # --- Timeline -----------------------------------------------------------
    sections = []
    cursor = 0.35
    clips = {}
    for name in ORDER:
        mp3 = AUDIO / f"{name}.mp3"
        words = json.loads((AUDIO / f"{name}-words.json").read_text())
        # trim trailing silence using last word end
        dur = max(w["end"] for w in words) + 0.35
        clips[name] = decode(mp3)
        sections.append({"name": name, "start": round(cursor, 3), "end": round(cursor + dur, 3), "dur": round(dur, 3)})
        cursor += dur + (0.55 if name == "11-checklist" else 0.32)
    total = round(cursor + 1.6, 3)
    N = int(round(total * SR))

    for s in sections:
        words = json.loads((AUDIO / f"{s['name']}-words.json").read_text())
        s["words"] = [{"text": w["text"], "start": round(s["start"] + w["start"], 3), "end": round(s["start"] + w["end"], 3)} for w in words]

    sec = {s["name"]: s for s in sections}
    cues = {}
    intro = sec["00-intro"]
    cues["hook"] = intro["start"]
    cues["question"] = find_word(intro["words"], r"^which$", intro["start"] + 1.0) - 0.25
    cues["date"] = find_word(intro["words"], r"^every$") - 0.3
    cues["range"] = find_word(intro["words"], r"^ten$", cues["date"] + 1.5) - 0.25
    cues["tiers"] = find_word(intro["words"], r"^budget", cues["range"]) - 0.1
    cues["title"] = find_word(intro["words"], r"^this$") - 0.15
    cues["title"] = min(cues["title"], intro["end"] - 3.2)
    chk = sec["11-checklist"]
    cues["checklist"] = chk["start"]
    ordinals = [r"^One$", r"^Two$", r"^Three$", r"^Four$", r"^Five$"]
    cues["check"] = []
    after = chk["start"] + 0.5
    for pat in ordinals:
        t_found = find_word(chk["words"], pat, after, case_sensitive=True) - 0.12
        cues["check"].append(t_found)
        after = t_found + 0.3
    cues["kaggle"] = find_word(chk["words"], r"^kaggle", chk["start"]) - 0.1
    cues["pick"] = find_word(chk["words"], r"^pick$", chk["start"] + 10) - 0.1
    cues["slides"] = [{"start": s["start"]} for s in sections if re.match(r"^(0[1-9]|10)-", s["name"])]

    # --- Voice bus ----------------------------------------------------------
    voice = np.zeros((N, 2), dtype=np.float32)
    for s in sections:
        clip = clips[s["name"]]
        n = min(len(clip), int(s["dur"] * SR))
        i0 = int(round(s["start"] * SR))
        i1 = min(N, i0 + n)
        voice[i0:i1] += clip[: i1 - i0]
    for ch in range(2):
        voice[:, ch] = filt(voice[:, ch].astype(np.float64), 80, None).astype(np.float32)
    voice = peak(voice, 0.92).astype(np.float32)

    # --- Music bed (incompetech, CC BY 4.0) ---------------------------------
    music_raw = decode(MUSIC)
    if len(music_raw) < N:
        music_raw = np.tile(music_raw, (int(np.ceil(N / len(music_raw))), 1))
    # start 6 s in to skip the quiet intro of the track
    off = int(6.0 * SR)
    music = music_raw[off:off + N].copy()
    if len(music) < N:
        music = np.tile(music_raw, (int(np.ceil(N / len(music_raw))), 1))[:N].copy()
    rms = float(np.sqrt(np.mean(music.astype(np.float64) ** 2)))
    music *= (0.085 / max(rms, 1e-9))
    # fades
    fi, fo = int(0.6 * SR), int(2.6 * SR)
    music[:fi] *= np.linspace(0, 1, fi)[:, None]
    music[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.2
    # duck under speech
    hop = SR // 100
    vmono = np.abs(voice.mean(axis=1))
    env = np.array([vmono[i:i + hop].mean() for i in range(0, N, hop)])
    env = np.convolve(env, np.ones(9) / 9.0, mode="same")
    activity = np.clip(env / 0.03, 0.0, 1.0)
    activity = np.repeat(activity, hop)[:N]
    activity = np.pad(activity, (0, N - len(activity)))
    music_gain = 0.95 - 0.62 * activity
    music *= music_gain[:, None].astype(np.float32)

    # --- SFX ----------------------------------------------------------------
    sfx = {k: decode(p) for k, p in SFX_FILES.items()}
    sfx_bus = np.zeros((N, 2), dtype=np.float32)

    def hit(name: str, at: float, gain: float, pan: float = 0.0) -> None:
        add(sfx_bus, sfx[name], at, gain, pan)

    hit("impact", 0.0, 0.55)
    hit("whoosh", cues["question"] - 0.05, 0.42, -0.15)
    hit("whoosh", cues["date"] - 0.1, 0.40, 0.15)
    hit("hit", cues["date"], 0.38)
    hit("data", cues["range"], 0.42, -0.2)
    hit("click", cues["tiers"], 0.50, 0.1)
    hit("whoosh", cues["title"] - 0.1, 0.46, 0.0)
    hit("hit", cues["title"], 0.46, 0.0)
    card_secs = [s for s in sections if re.match(r"^(0[1-9]|10)-", s["name"])]
    for i, s in enumerate(card_secs, start=1):
        hit("whoosh", s["start"] - 0.24, 0.44, -0.2 if i % 2 else 0.2)
        hit("impact", s["start"], 0.50)
        hit("click", s["start"] + 0.85, 0.36, 0.15)
        hit("click", s["start"] + 2.0, 0.30, -0.1)
        hit("swish", s["start"] + s["dur"] * 0.62, 0.30, 0.2)
    hit("whoosh", chk["start"] - 0.28, 0.44)
    hit("impact", chk["start"], 0.48)
    for i, t in enumerate(cues["check"]):
        hit("click", t, 0.42, (-0.2, 0.2)[i % 2])
    hit("data", cues["kaggle"], 0.36)
    hit("hit", cues["pick"], 0.40)
    hit("whoosh", sec["12-outro"]["start"] - 0.25, 0.42)
    hit("hit", sec["12-outro"]["start"], 0.46)

    mix = voice + music.astype(np.float32) + sfx_bus
    mix = np.tanh(mix * 1.05) / 1.05
    pre = AUDIO / "mix-pre.wav"
    write_wav(pre, mix.astype(np.float32))

    # --- Loudness: two-pass ffmpeg loudnorm to -14 LUFS ---------------------
    ln = "loudnorm=I=-14:TP=-1.0:LRA=11"
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", ln + ":print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1, re.S)
    stats = json.loads(m.group(0))
    ln2 = (f"{ln}:measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:measured_TP={stats['input_tp']}"
           f":measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true")
    out = AUDIO / "mix.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", str(pre), "-af", ln2, "-ar", str(SR), "-ac", "2", str(out)], check=True)
    pre.unlink(missing_ok=True)

    timeline = {"total": total, "fps": 30, "sections": sections, "cues": cues}
    (SRC / "data" / "timeline.json").write_text(json.dumps(timeline, indent=1))
    print(f"total {total:.2f}s, music {MUSIC.name}, sections {len(sections)}")
    for s in sections:
        print(f"  {s['name']:24s} {s['start']:6.2f} -> {s['end']:6.2f}  ({s['dur']:.2f}s)")
    print("cues", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in cues.items() if k not in ("slides",)})


if __name__ == "__main__":
    main()
