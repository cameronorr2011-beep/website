#!/usr/bin/env python3
"""Spirulina advert 3D hero plates. Blender 4.5.3 + Cycles, built in code.

Shots (1080x1920):
  micro    macro spirulina filaments under water (hook)
  pond     sunrise raceway algae farm, aerial
  reactor  Algaephyte PBR-1 photobioreactor hero (existing concept model)
  powder   dark studio bowl of green spirulina powder with wooden spoon
  logo     extruded glossy SPIRULINA wordmark on a dark mirror floor

Usage:
  blender -b --factory-startup --python spirulina_scene.py -- --out /tmp/spirulina/out --mode probe --shots micro
  ... --mode frames --shots micro --samples 48
"""
from __future__ import annotations

import argparse
import importlib
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[0]              # video/spirulina
REPO = HERE.parents[2]              # repository root
HDRI = REPO / ".assets" / "hdri" / "polyhaven"
PBR_BLEND = REPO / "assets" / "algaephyte-pbr" / "algaephyte-pbr-1.blend"
FONTS = ROOT / "fonts"


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--mode", default="probe", choices=["probe", "frames", "info"])
    p.add_argument("--shots", default="micro,pond,reactor,powder,logo")
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--device", default="cpu", choices=["cpu", "gpu"])
    p.add_argument("--quality", type=int, default=95)
    return p.parse_args(argv)


def main():
    a = parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shots = [s.strip() for s in a.shots.split(",") if s.strip()]
    for shot in shots:
        t0 = time.time()
        mod = importlib.import_module(f"shot_{shot}")
        if shot == "reactor":
            bpy.ops.wm.open_mainfile(filepath=str(PBR_BLEND))
            scene = bpy.context.scene
        else:
            scene = mod.reset_scene() if hasattr(mod, "reset_scene") else bpy.ops.wm.read_factory_settings(use_empty=True) or bpy.context.scene
        w, h, samples = a.width, a.height, a.samples
        if a.mode == "probe":
            w, h, samples = 540, 960, min(a.samples, 12)
        ctx = dict(width=w, height=h, samples=samples, device=a.device, hdri=HDRI, pbr_blend=PBR_BLEND, fonts=FONTS, quality=a.quality, mode=a.mode)
        mod.build(scene, ctx)
        # final render settings common to every shot
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.color_mode = "RGB"
        scene.render.image_settings.quality = a.quality
        scene.cycles.samples = samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.03
        scene.cycles.use_denoising = True
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
            scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        except Exception:
            pass
        if a.mode == "probe":
            dst = out / f"{shot}.jpg"
        else:
            (out / shot).mkdir(parents=True, exist_ok=True)
            dst = out / shot / "0001.jpg"
        scene.render.filepath = str(dst)
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[sp3d] {shot}: render {time.time() - t1:.1f}s -> {dst}", flush=True)


if __name__ == "__main__":
    main()
