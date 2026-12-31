#!/usr/bin/env python3
"""Render the animated Spirulina 3D sequences frame by frame.

  blender -b --factory-startup --python a3d_render.py -- --shots helix,lab --out /tmp/sp3d/out \
      --width 900 --height 1600 --samples 20 --device gpu
  blender ... --python a3d_render.py -- --shot helix --out /tmp/probe --probe --frames 1,65,129

Each <out>/<shot>/ holds 0001.jpg .. NNNN.jpg, one frame per 1/30 s.
"""
from __future__ import annotations

import argparse
import importlib
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from a3d_common import SHOTS, log, reset_scene, setup_cycles  # noqa: E402

MODULES = {
    "helix": "a3d_helix", "helix_q": "a3d_helix",
    "lab": "a3d_lab",
    "raceway": "a3d_pond",
    "pond": "a3d_pond",
    "tubes": "a3d_tubes",
    "dry": "a3d_dry",
    "product": "a3d_product",
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", "--shot", dest="shots", default="helix")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=900)
    ap.add_argument("--height", type=int, default=1600)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--device", choices=["gpu", "cpu"], default="gpu")
    ap.add_argument("--start", type=int, default=1, help="first local frame (1-based)")
    ap.add_argument("--end", type=int, default=0, help="last local frame (0 = full shot)")
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--probe", action="store_true", help="render a few frames at reduced size")
    ap.add_argument("--frames", default="", help="comma list of local frames for probe")
    ap.add_argument("--fonts", default=str(HERE.parent / "fonts"))
    ap.add_argument("--assets", default=str(HERE.parent / "assets"))
    ap.add_argument("--exposure", type=float, default=None)
    a = ap.parse_args(argv)

    out_root = Path(a.out)
    fonts = Path(a.fonts)
    assets = Path(a.assets)
    for shot in [s.strip() for s in a.shots.split(",") if s.strip()]:
        mod = importlib.import_module(MODULES[shot])
        sc = reset_scene()
        w, h, spp = a.width, a.height, a.samples
        if a.probe:
            w = a.width if a.width != 900 else 360
            h = a.height if a.height != 1600 else 640
            spp = a.samples if a.samples != 20 else 6
        ctx = dict(shot=shot, width=w, height=h, samples=spp, device=a.device,
                   fonts=fonts, assets=assets)
        t0 = time.time()
        update = mod.build(sc, ctx)
        if a.exposure is not None:
            sc.view_settings.exposure = a.exposure
        # build() sets render size; make sure the CLI override is respected
        sc.render.resolution_x = w
        sc.render.resolution_y = h
        sc.cycles.samples = spp
        n = SHOTS[shot]
        if a.probe:
            if a.frames:
                frames = [int(x) for x in a.frames.split(",") if x.strip()]
            else:
                frames = sorted(set([1, max(1, n // 2), n]))
            out_dir = out_root / shot
            out_dir.mkdir(parents=True, exist_ok=True)
            log(f"{shot}: probe {w}x{h} {spp}spp frames {frames}")
            for f in frames:
                f = max(1, min(n, f))
                sc.frame_set(f)
                update(f, (f - 1) / 30.0)
                sc.render.filepath = str(out_dir / f"{f:04d}.jpg")
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                log(f"{shot}: probe frame {f}/{n} in {time.time() - t1:.1f}s")
        else:
            start = max(1, a.start)
            end = min(n, a.end if a.end > 0 else n)
            out_dir = out_root / shot
            out_dir.mkdir(parents=True, exist_ok=True)
            log(f"{shot}: {w}x{h} {spp}spp device={a.device} frames {start}-{end} of {n}")
            for f in range(start, end + 1, a.step):
                fp = out_dir / f"{f:04d}.jpg"
                sc.frame_set(f)
                update(f, (f - 1) / 30.0)
                sc.render.filepath = str(fp)
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                log(f"{shot}: frame {f}/{n} {time.time() - t1:.1f}s")
        log(f"{shot}: done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
