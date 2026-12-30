"""Edit decision list for "How AI agents actually work" (88.2 s, 1080x1920, 30 fps).

Every entry: (kind, start, dur, payload)
  kind "3d"   -> payload = shot key in agent_scene.SHOTS (frames rendered to /tmp/aifilm/seq/<key>/)
  kind "real" -> payload = dict(src=..., t0=..., label=...) (footage file + source in-point seconds)
  kind "card" -> payload = "end"
Durations are in seconds and were set against the Kokoro narration timing (audio/vo_timing.json).
"""
from __future__ import annotations

FPS = 30
DUR = 88.2

# --- narration placement (s) -------------------------------------------------
VO_START = {
    "l01": 0.35, "l02": 2.37, "l03": 4.57, "l04": 7.06, "l05": 9.89, "l06": 13.29,
    "l07": 16.78, "l08": 20.79, "l09": 24.43, "l10": 26.54, "l11": 30.55, "l12": 35.13,
    "l13": 39.19, "l14": 43.60, "l15": 47.26, "l16": 51.90, "l17": 54.71, "l18": 59.40,
    "l19": 63.02, "l20": 67.22, "l21": 73.86, "l22": 80.40, "l23": 84.63,
}

F = "/tmp/footage/"
# Source in-points (seconds) chosen from the frame-strip previews.
SRC = {
    "keys_macro": dict(src=F + "dell_laptop.webm", t0=0.2, label="Macro keycaps, blue backlight (Wikimedia Commons, CC BY-SA 4.0)"),
    "hands_day": dict(src=F + "15406860_1920_1080_25fps.mp4", t0=1.2, label="Hands typing on a laptop, daylight (Pexels, Pexels License)"),
    "programmer": dict(src=F + "16598110_1920_1080_25fps.mp4", t0=2.0, label="Programmer typing on a laptop (Pexels, Pexels License)"),
    "terminal": dict(src=F + "6804117-uhd_4096_2160_25fps.mp4", t0=3.0, label="Terminal code running on screen (Pexels, Pexels License)"),
    "robot": dict(src=F + "staubli.webm", t0=1.0, label="Staubli TP80 robot pick-and-place (Wikimedia Commons, CC BY 3.0)"),
    "orex": dict(src=F + "nasa_orex.mp4", t0=48.0, label="OSIRIS-REx Science Operations Center (NASA, public domain)"),
    "racks": dict(src=F + "nasa_super.mp4", t0=72.0, label="Modular supercomputer rack aisle, NASA ARC (NASA, public domain)"),
    "boards": dict(src=F + "nasa_super.mp4", t0=182.0, label="Supercomputer circuit boards, NASA ARC (NASA, public domain)"),
    "cables": dict(src=F + "nasa_super.mp4", t0=110.0, label="Supercomputer cabling, NASA ARC (NASA, public domain)"),
    "mcc": dict(src=F + "nasa_mcc.mp4", t0=115.0, label="Mission control room (NASA, public domain)"),
}

# (kind, start, duration, payload)  -- ordered, contiguous
EDL = [
    ("real", 0.00, 0.80, "keys_macro"),
    ("3d", 0.80, 2.00, "D1"),
    ("3d", 2.80, 2.80, "D2"),
    ("real", 5.60, 1.60, "hands_day"),
    ("3d", 7.20, 3.00, "D3a"),
    ("real", 10.20, 1.60, "programmer"),
    ("real", 11.80, 1.60, "terminal"),
    ("real", 13.40, 2.60, "robot"),
    ("real", 16.00, 2.30, "orex"),
    ("real", 18.30, 2.30, "racks"),
    ("3d", 20.60, 2.00, "D3b"),
    ("real", 22.60, 1.60, "boards"),
    ("3d", 24.20, 2.80, "D4"),
    ("real", 27.00, 1.80, "programmer"),
    ("3d", 28.80, 2.80, "D4b"),
    ("real", 31.60, 1.80, "terminal"),
    ("real", 33.40, 1.90, "cables"),
    ("3d", 35.30, 3.10, "D4c"),
    ("real", 38.40, 1.20, "mcc"),
    ("3d", 39.60, 3.20, "D5"),
    ("real", 42.80, 1.50, "hands_day"),
    ("3d", 44.30, 3.00, "D5b"),
    ("real", 47.30, 1.70, "orex"),
    ("real", 49.00, 1.70, "orex"),
    ("real", 50.70, 1.60, "racks"),
    ("real", 52.30, 2.10, "racks"),
    ("3d", 54.40, 3.20, "D6"),
    ("3d", 57.60, 3.00, "D6b"),
    ("real", 60.60, 2.30, "terminal"),
    ("3d", 62.90, 3.20, "D8b"),
    ("real", 66.10, 1.30, "boards"),
    ("3d", 67.40, 2.20, "D7"),
    ("real", 69.60, 1.80, "orex"),
    ("real", 71.40, 1.80, "orex"),
    ("3d", 73.20, 3.00, "D7b"),
    ("real", 76.20, 1.40, "terminal"),
    ("real", 77.60, 1.40, "orex"),
    ("real", 79.00, 1.40, "robot"),
    ("3d", 80.40, 4.00, "D8"),
    ("card", 84.40, 3.80, "end"),
]

# Clip source-in overrides: later uses get their own source window (no repeated 2 s); idx 18/22/24/32
# were re-picked in QA round 3 for sharp, stable live-action frames (see README test-loop log).
SRC_IN = {
    6: 4.6, 7: 6.5, 13: 6.0, 15: 9.5, 18: 115.35, 20: 4.5, 22: 86.3, 23: 88.0, 24: 132.2, 25: 78.0,
    28: 14.0, 30: 190.0, 32: 100.3, 33: 103.0, 35: 19.0, 36: 56.0, 37: 8.6,
}


def real_in(idx: int, item) -> float:
    if idx in SRC_IN:
        return SRC_IN[idx]
    return SRC[item[3]]["t0"]


TOTAL_3D = sum(d for k, s, d, p in EDL if k == "3d")
TOTAL_REAL = sum(d for k, s, d, p in EDL if k == "real")
TOTAL_CARD = sum(d for k, s, d, p in EDL if k == "card")

if __name__ == "__main__":
    end = max(s + d for k, s, d, p in EDL)
    print("EDL items", len(EDL), "end", round(end, 2), "3D", round(TOTAL_3D, 2), "real", round(TOTAL_REAL, 2), "card", round(TOTAL_CARD, 2))
    prev = 0.0
    for k, s, d, p in EDL:
        if abs(s - prev) > 1e-6:
            print("GAP/OVERLAP at", s, "prev end", prev)
        prev = s + d
    print("3D frames", sum(int(round(d * FPS)) for k, s, d, p in EDL if k == "3d"))
