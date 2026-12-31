#!/usr/bin/env python3
"""Single source of timing for "What Bed Are You Sleeping In?" (remake): shots, voice lines, captions."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lines import LINES

W, H, FPS = 1080, 1920, 30
DUR = 68.30
NFRAMES = int(round(DUR * FPS))

# Shots (start, end) in seconds. Each cut lands 0.3 s before the first line of the new shot.
SHOTS = [
    # key,    start,  end,    number, place title,        micro tags
    ("cliff",  0.00, 11.55, "06", "The Cliff",   "OCEAN  ·  SUNRISE  ·  NO WALLS"),
    ("rain",  11.55, 18.95, "05", "The Glass Room", "STORM  ·  WARM LAMP  ·  DRY"),
    ("aurora", 18.95, 27.10, "04", "The Forest", "SNOW  ·  PINES  ·  GREEN LIGHT"),
    ("neon",  27.10, 33.35, "03", "The Rooftop", "RAIN  ·  NEON  ·  CITY BELOW"),
    ("desert", 33.35, 41.00, "02", "The Desert", "SAND  ·  STILL AIR  ·  STARS"),
    ("lagoon", 41.00, 48.85, "01", "The Lagoon", "TURQUOISE  ·  TEAK  ·  ONE SMALL WAVE"),
    ("home",  48.85, 58.45, "07", "Your Own Bed", "MORNING  ·  WINDOW  ·  HOME"),
    ("close", 58.45, DUR,   "",   "",            ""),
]

# Voice line start times (seconds)
VO_START = {
    "hook": 0.35,
    "cliff1": 3.05, "cliff2": 7.60,
    "rain1": 11.85, "rain2": 14.85,
    "aurora1": 19.25, "aurora2": 23.15,
    "neon1": 27.40, "neon2": 31.25,
    "desert1": 33.65, "desert2": 36.95,
    "lagoon1": 41.30, "lagoon2": 45.22,
    "home1": 49.15, "home2": 53.10, "home3": 56.10,
    "close1": 58.80, "close2": 62.00,
}

_vo = json.loads((AUDIO / "vo_timing.json").read_text(encoding="utf-8"))


def line_words(key: str):
    """Absolute (word, start, end) for a spoken line."""
    t0 = VO_START[key]
    return [(w["w"], t0 + w["start"], t0 + w["end"]) for w in _vo["lines"][key]["words"]]


def all_words():
    out = []
    for key, _ in LINES:
        out.extend((w, s, e, key) for w, s, e in line_words(key))
    return out


def shot_at(t: float):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]:
            return sh
    return SHOTS[-1]


def cut_times():
    return [sh[1] for sh in SHOTS[1:]]


if __name__ == "__main__":
    tot = _vo["total"]
    last = max(e for _, _, e, _ in all_words())
    print("vo total", tot, "last word ends", round(last, 2), "duration", DUR, "frames", NFRAMES)
    for sh in SHOTS:
        print(f"{sh[0]:7s} {sh[1]:6.2f} - {sh[2]:6.2f}  ({sh[2] - sh[1]:.2f}s)")
