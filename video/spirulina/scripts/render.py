#!/usr/bin/env python3
"""Render the Spirulina advert frames (1080x1920 @ 30 fps, 1902 frames).

  render.py stills --times 0.1,2.6,... --out shots/qa/stills [--sheet shots/qa/sheet.jpg --cols 4]
  render.py frames --start 0 --end 1902 --workers 4 --out /tmp/spirulina/out/final_frames
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image

import timeline as TL
from gfx import FPS, H, W, finish_frame, prog
from scenes_part1 import scene_care, scene_hook, scene_meet, scene_pond, scene_systems
from scenes_part2 import scene_ask, scene_build, scene_drop, scene_logo

SCENES = dict(hook=scene_hook, meet=scene_meet, care=scene_care, systems=scene_systems, pond=scene_pond,
              build=scene_build, drop=scene_drop, ask=scene_ask, logo=scene_logo)


def render_frame(f: int) -> Image.Image:
    t = f / FPS
    sec = TL.section_at(t)
    im, grain, vig = SCENES[sec](t, f)
    rgb = im.convert("RGB")
    fade = 1.0 - prog(t, 62.95, 63.38)
    return finish_frame(rgb, f, grain=grain, vig=vig, fade=fade)


def render_frame_to(args):
    f, out = args
    img = render_frame(f)
    p = Path(out) / f"f_{f:05d}.jpg"
    img.save(p, quality=94, subsampling=1)
    return f


def make_still(t: float, scale: float = 0.5) -> Image.Image:
    f = int(round(t * FPS))
    img = render_frame(f)
    if scale != 1.0:
        img = img.resize((int(W * scale), int(H * scale)), Image.Resampling.LANCZOS)
    return img


def contact_sheet(times, out, cols=4, scale=0.34):
    from PIL import ImageDraw
    tiles = []
    for t in times:
        t0 = time.time()
        im = make_still(t, scale)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 150, 30), fill=(0, 0, 0))
        d.text((6, 6), f"{t:6.2f}s", fill=(255, 255, 255))
        tiles.append(im)
        print(f"still {t:6.2f}s  {time.time() - t0:.2f}s", flush=True)
    tw, th = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + 8) + 8), (24, 24, 24))
    for i, im in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(im, (8 + c * (tw + 8), 8 + r * (th + 8)))
    sheet.save(out, quality=90)
    print("sheet", out, sheet.size)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("stills")
    s1.add_argument("--times", required=True)
    s1.add_argument("--out", required=True)
    s1.add_argument("--sheet", default=None)
    s1.add_argument("--cols", type=int, default=4)
    s1.add_argument("--scale", type=float, default=0.34)
    s2 = sub.add_parser("frames")
    s2.add_argument("--start", type=int, default=0)
    s2.add_argument("--end", type=int, default=TL.NFRAMES)
    s2.add_argument("--workers", type=int, default=4)
    s2.add_argument("--out", required=True)
    a = ap.parse_args()

    if a.cmd == "stills":
        times = [float(x) for x in a.times.split(",")]
        Path(a.out).mkdir(parents=True, exist_ok=True)
        if a.sheet:
            Path(a.sheet).parent.mkdir(parents=True, exist_ok=True)
            contact_sheet(times, a.sheet, a.cols, a.scale)
        else:
            for t in times:
                t0 = time.time()
                make_still(t, a.scale).save(Path(a.out) / f"t_{t:06.2f}.jpg", quality=92)
                print(f"still {t:6.2f}s {time.time() - t0:.2f}s", flush=True)
        return

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(f, str(out)) for f in range(a.start, a.end)]
    t0 = time.time()
    done = 0
    with mp.Pool(a.workers) as pool:
        for f in pool.imap_unordered(render_frame_to, jobs, chunksize=4):
            done += 1
            if done % 60 == 0 or done == len(jobs):
                el = time.time() - t0
                print(f"{done}/{len(jobs)} frames  {el:.0f}s  ({el / done:.2f}s/frame)", flush=True)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
