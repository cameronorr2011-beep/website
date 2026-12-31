#!/usr/bin/env python3
"""Transcribe each Kokoro line with faster-whisper to get word-level timings.

Writes audio/vo_timing.json:
  { "lines": { key: {text, wav, dur, words:[{w, start, end}]} }, "total": ... }
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from lines import LINES

VOICE = "am_michael"


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", s.lower())


def align(script: str, heard: list[dict], dur: float) -> list[dict]:
    """Map whisper word times onto the script words."""
    sw = script.split()
    # build char -> time mapping from the heard words, then match by character offset
    htext = ""
    hspans = []
    for h in heard:
        n = norm(h["word"])
        if not n:
            continue
        htext += n
        hspans.append((len(htext) - len(n), len(htext), h["start"], h["end"]))
    stext = "".join(norm(w) for w in sw)
    out = []
    pos_script = 0
    pos_heard = 0
    sm = difflib.SequenceMatcher(None, stext, htext, autojunk=False)
    # map: for each script char index, approximate heard char index
    cmap = [None] * (len(stext) + 1)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            cmap[a + k] = b + k
    # fill gaps by interpolation
    last = 0
    for i in range(len(cmap)):
        if cmap[i] is None:
            cmap[i] = last
        else:
            last = cmap[i]

    def t_at(hidx: float, is_end: bool) -> float:
        for a, b, s, e in hspans:
            if a <= hidx < b:
                frac = (hidx - a + (1 if is_end else 0)) / max(1, b - a)
                return s + (e - s) * min(1.0, frac)
            if hidx == b and is_end:
                return e
        return dur

    c = 0
    for w in sw:
        n = norm(w)
        c0, c1 = c, c + len(n)
        c = c1
        s = t_at(cmap[c0], False)
        e = t_at(cmap[max(c0, c1 - 1)], True)
        out.append({"w": w, "start": round(s, 3), "end": round(max(e, s + 0.05), 3)})
    # monotonic fix
    for i in range(1, len(out)):
        if out[i]["start"] < out[i - 1]["end"] - 0.02:
            out[i]["start"] = max(out[i]["start"], out[i - 1]["start"] + 0.05)
        out[i]["end"] = max(out[i]["end"], out[i]["start"] + 0.08)
    return out


def main():
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    d = ROOT / "audio" / "kokoro" / VOICE
    result = {"voice": VOICE, "lines": {}}
    total = 0.0
    for key, text in LINES:
        wav = d / f"{key}.wav"
        x, sr = sf.read(wav, dtype="float32")
        dur = len(x) / sr
        total += dur
        y = resample_poly(x, 16000, sr).astype(np.float32)
        segs, info = model.transcribe(y, word_timestamps=True, beam_size=5, language="en")
        heard = [{"word": w.word, "start": float(w.start), "end": float(w.end)} for s in segs for w in s.words]
        words = align(text, heard, dur)
        result["lines"][key] = {"text": text, "wav": str(wav.relative_to(ROOT)), "dur": round(dur, 3), "words": words, "heard": " ".join(h["word"].strip() for h in heard)}
        print(f"{key:8s} {dur:5.2f}s  " + " ".join(f"{w['w']}@{w['start']:.2f}" for w in words))
    result["total"] = round(total, 3)
    (ROOT / "audio" / "vo_timing.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print("total", round(total, 2))


if __name__ == "__main__":
    main()
