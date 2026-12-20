"""Run the Algaephyte A-01 Blender renders on a CUDA/OptiX GPU (Kaggle, Colab, workstation).

Usage (from the repo root):
  blender -b -P tools/algaephyte/gpu/render_gpu.py -- hero anatomy exploded \
      detail_lid detail_panel detail_pump detail_light detail_rear loop \
      --frames 72 --res 1024x768 --samples 7 --out assets/algaephyte

It reuses ../blender/render_shots.py unchanged and only switches the Cycles
device from CPU to GPU after each shot is configured. Falls back to CPU when
no OptiX or CUDA device is available.
"""
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
BLENDER_DIR = HERE.parent / "blender"
if str(BLENDER_DIR) not in sys.path:
    sys.path.insert(0, str(BLENDER_DIR))

import a01_studio  # noqa: E402
import render_shots  # noqa: E402


def enable_gpu(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    chosen = None
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            devices = [d for d in prefs.devices if d.type == backend]
            if devices:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                chosen = backend
                break
        except Exception as exc:  # backend not built or no driver
            print(f"GPU backend {backend} unavailable: {exc}", flush=True)
    if not chosen:
        print("No OptiX/CUDA device found; staying on CPU.", flush=True)
        return
    scene.cycles.device = "GPU"
    print("Cycles GPU:", chosen, [(d.name, d.type, d.use) for d in prefs.devices], flush=True)


_orig_configure = a01_studio.configure_render


def _configure_with_gpu(scene, width, height, samples, threshold=0.035, exposure=0.05):
    _orig_configure(scene, width, height, samples, threshold, exposure)
    enable_gpu(scene)


a01_studio.configure_render = _configure_with_gpu

if __name__ == "__main__":
    render_shots.main()
