#!/usr/bin/env python3
"""Write the SRT caption file from the display-token timeline used in the film.

Covers every spoken cue, including the hook and outro (the outro is shown as
graphic text in the film, so its lines are in the SRT only).
"""
from __future__ import annotations

from pathlib import Path

import captions as cap


def ts(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    lines = []
    for n, c in enumerate(cap.CHUNKS, start=1):
        start = c["start"]
        end = max(start + 0.05, c["end"] - 0.02)
        lines.append(f"{n}\n{ts(start)} --> {ts(end)}\n{cap.cue_text(c)}\n")
    out = Path(__file__).resolve().parents[1] / "best-free-ai-providers.srt"
    out.write_text("\n".join(lines), encoding="utf-8")
    burned = sum(1 for c in cap.CHUNKS if c["start"] >= 8.1189 - 0.01 and c["start"] < 124.7616)
    print("wrote", out, len(lines), "cues;", burned, "of them burned into the ten ranked cards")


if __name__ == "__main__":
    main()
