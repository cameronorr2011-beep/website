#!/usr/bin/env python3
"""Single source of timing for the Freebuff advert: sections, voice lines, captions."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio"

W, H, FPS = 1080, 1920, 30
DUR = 63.40
NFRAMES = int(round(DUR * FPS))

# Section boundaries (seconds)
SECTIONS = [
    ("hook",   0.00, 4.30),
    ("meet",   4.30, 11.75),
    ("tasks", 11.75, 18.60),
    ("suite", 18.60, 24.00),
    ("dawn",  24.00, 32.00),
    ("build", 32.00, 36.60),
    ("drop",  36.60, 45.40),
    ("ask",   45.40, 56.00),
    ("logo",  56.00, 63.40),
]

# Voice line start times (seconds)
VO_START = {
    "hook1": 0.45, "hook2": 2.15,
    "meet": 4.65, "free": 8.45,
    "tasks": 12.10,
    "suite": 19.00,
    "cloud": 24.20, "life": 26.90, "work": 30.40,
    "list": 36.95,
    "howfree": 45.75, "ads": 47.85, "whyfree": 50.50,
    "logo": 57.10,
}

# 3D plate placement: shot -> (start, end) on the final timeline
PLATES = {
    "night": (0.00, 4.20),
    "dawn":  (24.00, 32.00),
    "buffy": (36.60, 41.80),
    "logo":  (56.60, 60.20),
}
BPM = 96.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
GRID_T0 = 1.60
DROP_T = 36.60
FINAL_T = 56.60

# Build burst before the drop: six flash words of 0.09 s (35.90-36.44), then blackout to 36.60.
# Freebuff_scene.SHOT_FRAMES holds the frame counts of the optional 3D sequences (night 126, dawn 225, buffy 156, logo 108).
BURST_START = 35.90
BURST_SLICE = 0.09
BLACKOUT_START = BURST_START + 6 * BURST_SLICE   # 36.44
BLACKOUT_END = 36.585

_vo = json.loads((AUDIO / "vo_timing.json").read_text(encoding="utf-8"))


def line_words(key: str):
    """Absolute (word, start, end) for a spoken line."""
    t0 = VO_START[key]
    return [(w["w"], t0 + w["start"], t0 + w["end"]) for w in _vo["lines"][key]["words"]]


def word_time(key: str, word: str, nth: int = 0) -> float:
    """Absolute start time of the nth occurrence of `word` (case/punctuation-insensitive)."""
    want = re.sub(r"[^a-z0-9]+", "", word.lower())
    ws = line_words(key)
    norm = [re.sub(r"[^a-z0-9]+", "", w.lower()) for w, _, _ in ws]
    hits = [i for i, n in enumerate(norm) if n == want]
    if not hits:
        hits = [i for i, n in enumerate(norm) if n.startswith(want) and want]
    if len(hits) > nth:
        return ws[hits[nth]][1]
    raise KeyError(f"{word!r} not in {key}")


def line_end(key: str) -> float:
    return line_words(key)[-1][2]


def section_at(t: float) -> str:
    for name, a, b in SECTIONS:
        if a <= t < b:
            return name
    return SECTIONS[-1][0]


# --------------------------------------------------------------------------- captions
CAPTION_KEYS = ["hook1", "hook2", "meet", "free", "tasks", "suite", "cloud", "life", "work",
                "list", "howfree", "ads", "whyfree", "logo"]


def caption_cues(max_words: int = 3):
    """Word-by-word cues: [{start, end, words:[(text, start, end)]}] grouped into short lines."""
    cues = []
    for key in CAPTION_KEYS:
        ws = line_words(key)
        groups = []
        cur = []
        for i, w in enumerate(ws):
            cur.append(i)
            txt = re.sub(r"[^a-zA-Z0-9']+", "", w[0])
            brk = w[0][-1] in ".,?!" and len(cur) >= 2
            if len(cur) >= max_words or brk or i == len(ws) - 1:
                groups.append(cur)
                cur = []
        # avoid orphan single word at the end of a long line when possible
        if len(groups) >= 2 and len(groups[-1]) == 1 and len(groups[-2]) < max_words and ws[groups[-1][0]][0][-1] not in ".?!":
            groups[-2].append(groups[-1][0]); groups.pop()
        for gi, g in enumerate(groups):
            start = ws[g[0]][1]
            end = ws[g[-1]][2] + 0.22
            if gi + 1 < len(groups):
                end = min(end, ws[groups[gi + 1][0]][1] - 0.02)
            cues.append({"key": key, "start": round(start, 3), "end": round(end, 3),
                         "words": [(ws[i][0], ws[i][1], ws[i][2]) for i in g]})
    return cues


def srt_timestamp(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt() -> str:
    out = []
    for i, c in enumerate(caption_cues(3), 1):
        text = " ".join(w[0] for w in c["words"]).upper()
        out.append(f"{i}\n{srt_timestamp(c['start'])} --> {srt_timestamp(c['end'])}\n{text}\n")
    return "\n".join(out)


if __name__ == "__main__":
    (ROOT / "captions.srt").write_text(build_srt(), encoding="utf-8")
    cues = caption_cues(3)
    print("srt cues:", len(cues))
    for k in VO_START:
        print(f"{k:8s} {VO_START[k]:5.2f} -> {line_end(k):5.2f}")
