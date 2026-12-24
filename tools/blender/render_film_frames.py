"""Render frames of the PBR-1 film scene, locally (CPU) or on a GPU host such as Kaggle.

Usage:
  blender -b assets/algaephyte-pbr/algaephyte-pbr-1-film.blend --python tools/blender/render_film_frames.py -- \
      --out /path/frames --range 1 576 [--width 1920 --height 1080 --samples 40] [--device gpu|cpu] [--frames 1,193,300]

Frames are written as frame-0001.png ... in RGBA PNG. Existing files are skipped unless --force.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--range", nargs=2, type=int, default=None, help="first and last frame (inclusive)")
    p.add_argument("--frames", default="", help="comma-separated explicit frame numbers")
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--height", type=int, default=1080)
    p.add_argument("--samples", type=int, default=40)
    p.add_argument("--adaptive", type=float, default=0.035)
    p.add_argument("--device", choices=["cpu", "gpu"], default="cpu")
    p.add_argument("--force", action="store_true")
    p.add_argument("--exposure", type=float, default=None)
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--require-gpu", action="store_true", help="exit non-zero if no GPU device can be enabled")
    return p.parse_args(argv)


def enable_gpu(scene):
    """Try OptiX then CUDA. Returns a description string, or None when no GPU device is usable."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dtype in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dtype
            prefs.get_devices()
            devices = list(prefs.devices)
            gpus = [d for d in devices if d.type == dtype]
            if not gpus:
                continue
            for d in devices:
                d.use = d.type == dtype
            scene.cycles.device = "GPU"
            names = ", ".join(f"{d.name} [{d.type}]" for d in gpus)
            print(f"GPU ENABLED ({dtype}): {names}", flush=True)
            return f"{dtype}: {names}"
        except Exception as exc:
            print(f"GPU {dtype} setup failed: {exc}", flush=True)
    scene.cycles.device = "CPU"
    print("GPU unavailable; falling back to CPU.", flush=True)
    return None


def main():
    args = parse_args()
    scene = bpy.context.scene
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.cycles.samples = args.samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = args.adaptive
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    if args.exposure is not None:
        scene.view_settings.exposure = args.exposure
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 20
    scene.render.use_file_extension = True
    scene.render.film_transparent = True

    if args.device == "gpu":
        print("Blender:", bpy.app.version_string, "| Cycles device request: GPU", flush=True)
        desc = enable_gpu(scene)
        if args.require_gpu and not desc:
            print("ERROR: no usable GPU device; aborting because --require-gpu was set.", flush=True)
            raise SystemExit(3)
    else:
        scene.cycles.device = "CPU"

    if args.frames:
        frame_list = [int(x) for x in args.frames.split(",") if x.strip()]
    else:
        a, b = args.range if args.range else (scene.frame_start, scene.frame_end)
        frame_list = list(range(a, b + 1, max(1, args.step)))

    print(f"Rendering {len(frame_list)} frame(s) {frame_list[0]}..{frame_list[-1]} at {args.width}x{args.height}, "
          f"{args.samples} samples, adaptive {args.adaptive}, device {scene.cycles.device}, -> {out}", flush=True)
    t_all = time.time()
    done = 0
    for f in frame_list:
        dst = out / f"frame-{f:04d}.png"
        if dst.exists() and not args.force:
            print(f"skip frame {f} (exists)", flush=True)
            continue
        t0 = time.time()
        scene.frame_set(f)
        scene.render.filepath = str(dst)
        bpy.ops.render.render(write_still=True)
        done += 1
        print(f"frame {f:04d} done in {time.time() - t0:.1f}s | total {time.time() - t_all:.0f}s | {done} rendered", flush=True)
    print(f"RENDER_COMPLETE {done} frames in {time.time() - t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
