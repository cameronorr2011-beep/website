#!/usr/bin/env python3
"""Extract vertical (9:16) 12 fps JPEG frames from the Pexels b-roll clips in the asset library."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT.parents[1] / ".assets" / "video" / "pexels"
OUT = ROOT / "broll"
CLIPS = [
    "6804117_code-on-screen",
    "9847377_city-night-drone",
    "36328529_developer-multiple-monitors",
    "39006644_programmer-laptop",
    "28291384_forest-sunset",
    "15028198_golden-beach-waves",
    "856973_forest-stream",
]
W, H, FPS = 432, 768, 12


def main() -> None:
    meta = {}
    for clip in CLIPS:
        src = next(ASSETS.glob(f"{clip}.mp4"), None) or next(ASSETS.glob(f"{clip.split('_')[0]}_*.mp4"))
        dst = OUT / clip
        dst.mkdir(parents=True, exist_ok=True)
        for old in dst.glob("*.jpg"):
            old.unlink()
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src),
            "-vf", f"fps={FPS},scale=-2:{H},crop={W}:{H}",
            "-q:v", "4", str(dst / "f%04d.jpg"),
        ]
        subprocess.run(cmd, check=True)
        n = len(list(dst.glob("*.jpg")))
        meta[clip] = {"frames": n, "fps": FPS, "w": W, "h": H, "source": src.name}
        print(clip, n, "frames", flush=True)
    (OUT / "meta.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
