#!/usr/bin/env python3
"""Write the SRT caption file from the display-token timeline used in the film."""
from __future__ import annotations

from pathlib import Path

import render as R


def ts(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    lines = []
    n = 0
    for i, c in enumerate(R.CHUNKS):
        text = "\n".join(" ".join(tok["text"] for tok in line) for line in c["lines"])
        start = c["start"]
        end = c["end"] - 0.02
        if end <= start + 0.05:
            continue
        n += 1
        lines.append(f"{n}\n{ts(start)} --> {ts(end)}\n{text}\n")
    out = Path(__file__).resolve().parents[1] / "best-free-ai-providers.srt"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", out, len(lines), "cues")


if __name__ == "__main__":
    main()
