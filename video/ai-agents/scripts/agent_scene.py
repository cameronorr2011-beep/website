#!/usr/bin/env python3
"""Blender scene for "How AI agents actually work" (Cameron Orr, 9:16 short).

Build every frame of the agent machine, animate it procedurally, render in Cycles.

  blender -b --factory-startup --python agent_scene.py -- --mode probe --shots D2,D4 --res 480x854 --samples 12
  blender -b --factory-startup --python agent_scene.py -- --mode frames --shots D2 --out /tmp/aifilm/seq --res 540x960 --samples 16
  blender -b --factory-startup --python agent_scene.py -- --mode still --shot D8 --at 0.92 --res 1080x1920 --samples 96 --png
"""
from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from aifilm import build_core, build_extra
from aifilm.const import *
from aifilm.helpers import *
from aifilm.rig import Rig
from aifilm import shots_a, shots_b

FPS = 30
SHOTS = {
    "D1": (2.0, shots_a.D1),
    "D2": (2.8, shots_a.D2),
    "D3a": (3.0, shots_a.D3a),
    "D3b": (2.0, shots_a.D3b),
    "D4": (2.8, shots_a.D4),
    "D4b": (2.8, shots_a.D4b),
    "D4c": (3.1, shots_a.D4c),
    "D5": (3.2, shots_b.D5),
    "D5b": (3.0, shots_b.D5b),
    "D6": (3.2, shots_b.D6),
    "D6b": (3.0, shots_b.D6b),
    "D7": (2.2, shots_b.D7),
    "D7b": (3.0, shots_b.D7b),
    "D8b": (3.2, shots_b.D8b),
    "D8": (4.0, shots_b.D8),
}


def log(*a):
    print("[ai]", *a, flush=True)


def args_parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", default="probe", choices=["probe", "frames", "still"])
    p.add_argument("--shots", default="D2")
    p.add_argument("--shot", default="D8")
    p.add_argument("--frames", default="")
    p.add_argument("--at", default="0.55")
    p.add_argument("--out", default="/tmp/aifilm/seq")
    p.add_argument("--res", default="540x960")
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--device", default="cpu", choices=["cpu", "gpu"])
    p.add_argument("--exposure", type=float, default=0.35)
    p.add_argument("--png", action="store_true")
    p.add_argument("--threshold", type=float, default=0.06)
    p.add_argument("--max-bounces", type=int, default=3)
    p.add_argument("--trans-bounces", type=int, default=3)
    p.add_argument("--diff-bounces", type=int, default=2)
    p.add_argument("--glossy-bounces", type=int, default=2)
    p.add_argument("--threads", type=int, default=0)
    return p.parse_args(argv)


def setup_cycles(sc, w, h, samples, device, threshold, exposure, max_b=4, trans_b=4, diff_b=2, glossy_b=2, threads=0):
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    if device == "gpu":
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for kind in ("OPTIX", "CUDA"):
                try:
                    prefs.compute_device_type = kind
                    prefs.get_devices()
                    gpus = [d for d in prefs.devices if d.type == kind]
                    if gpus:
                        for d in prefs.devices:
                            d.use = True
                        cy.device = "GPU"
                        log("cycles device GPU", kind, len(gpus))
                        break
                except Exception as e:
                    log("gpu setup", kind, e)
        except Exception as e:
            log("gpu setup failed, CPU", e)
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = threshold
    cy.adaptive_min_samples = max(4, samples // 4)
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        cy.denoising_prefilter = "FAST"
    except Exception as e:
        log("denoise setup", e)
    cy.max_bounces = max_b
    cy.diffuse_bounces = diff_b
    cy.glossy_bounces = glossy_b
    cy.transmission_bounces = trans_b
    cy.volume_bounces = 0
    if threads > 0:
        sc.render.threads_mode = "FIXED"
        sc.render.threads = threads
    cy.transparent_max_bounces = 6
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 3.0
    cy.blur_glossy = 1.0
    cy.use_fast_gi = False
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.render.film_transparent = False
    sc.render.use_persistent_data = True
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Base Contrast"):
        try:
            sc.view_settings.look = look
            break
        except Exception:
            pass
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def build_world(sc):
    world = bpy.data.worlds.new("chamber_world")
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load("/tmp/assets/hdri/studio_small_08_2k.hdr")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(135))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.16
    sc.world = world
    return world


def main():
    a = args_parse()
    w, h = (int(x) for x in a.res.lower().split("x"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    build_world(sc)
    M = build_core.build_materials()
    R = build_core.build_room(M)
    C = build_core.build_core(M)
    B = build_core.build_bench(M)
    A = build_core.build_arm(M)
    S = build_extra.build_shelf(M)
    T = build_extra.build_tank(M)
    K = build_extra.build_track(M)
    L = build_core.build_lights(M)
    # camera + look target
    cam_data = bpy.data.cameras.new("film_cam")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 36.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 80.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_blades = 7
    cam = bpy.data.objects.new("film_cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    target = empty("cam_target", (0.1, 3.1, 1.8))
    aim_constraint(cam, target)
    rig = Rig(M, R, C, B, A, S, T, K, L, cam, target, sc.world, None)
    setup_cycles(sc, w, h, a.samples, a.device, a.threshold, a.exposure, a.max_bounces, a.trans_bounces, a.diff_bounces, a.glossy_bounces, a.threads)
    log(f"built scene: {len(bpy.data.objects)} objects; res {w}x{h} samples {a.samples} device {a.device}")

    def render_frame(shot, fn, dur, t, path, png=False):
        sc.render.image_settings.file_format = "PNG" if png else "JPEG"
        if not png:
            sc.render.image_settings.quality = 94
        rig.reset(t)
        fn(rig, t, dur)
        sc.render.filepath = str(path)
        sc.render.use_file_extension = False
        bpy.ops.render.render(write_still=True)

    if a.mode == "probe":
        out = Path("/tmp/aifilm/probe"); out.mkdir(parents=True, exist_ok=True)
        for shot in a.shots.split(","):
            dur, fn = SHOTS[shot]
            for at in [float(x) for x in str(a.at).split(",")]:
                t = dur * at
                t0 = time.time()
                p = out / f"{shot}_{int(at * 100):02d}.jpg"
                render_frame(shot, fn, dur, t, p)
                log(f"PROBE {shot} t={t:.2f}s took {time.time() - t0:.1f}s -> {p}")
    elif a.mode == "still":
        dur, fn = SHOTS[a.shot]
        atv = float(a.at)
        t = dur * atv
        out = Path("/tmp/aifilm/stills"); out.mkdir(parents=True, exist_ok=True)
        p = out / (f"{a.shot}_still_{int(atv * 100):02d}." + ("png" if a.png else "jpg"))
        t0 = time.time()
        render_frame(a.shot, fn, dur, t, p, png=a.png)
        log(f"STILL {a.shot} t={t:.2f}s took {time.time() - t0:.1f}s -> {p}")
    else:
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        for shot in a.shots.split(","):
            dur, fn = SHOTS[shot]
            n = int(round(dur * FPS))
            f0, f1 = 1, n
            if a.frames:
                p0, _, p1 = a.frames.partition(":")
                f0 = int(p0) if p0 else 1
                f1 = int(p1) if p1 else n
            (out / shot).mkdir(parents=True, exist_ok=True)
            t_start = time.time(); n_done = 0
            for f in range(f0, f1 + 1):
                t = (f - 1) / FPS
                p = out / shot / f"{shot}_{f:04d}.jpg"
                if p.exists() and p.stat().st_size > 2000 and not a.png:
                    continue
                t0 = time.time()
                render_frame(shot, fn, dur, t, p)
                n_done += 1
                elapsed = time.time() - t_start
                log(f"FRAME {shot} {f}/{f1} {time.time() - t0:.1f}s avg {elapsed / n_done:.2f}s")
            log(f"DONE {shot} frames {f0}-{f1} in {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
