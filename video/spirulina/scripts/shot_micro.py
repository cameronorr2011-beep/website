"""3D plate: macro spirulina filaments under water (hook, 1080x1920)."""
from __future__ import annotations

import math
import random

import bpy
from s3d_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    make_world(scene, bg_color=(0.001, 0.007, 0.007), bg_strength=0.22)
    scene.view_settings.exposure = -0.25

    deep = principled("SpiDeep", (0.004, 0.060, 0.032, 1), rough=0.24, metal=0.0,
                      **{"Coat Weight": 0.75, "Coat Roughness": 0.05, "Sheen Weight": 0.35,
                         "Subsurface Weight": 0.18, "Subsurface Radius": (0.10, 0.32, 0.16),
                         "Emission Color": (0.006, 0.085, 0.04, 1), "Emission Strength": 0.10,
                         "Specular IOR Level": 0.65})
    bright = principled("SpiBright", (0.012, 0.165, 0.068, 1), rough=0.20, metal=0.0,
                        **{"Coat Weight": 0.9, "Coat Roughness": 0.035, "Sheen Weight": 0.4,
                           "Subsurface Weight": 0.22, "Subsurface Radius": (0.12, 0.40, 0.20),
                           "Emission Color": (0.012, 0.16, 0.064, 1), "Emission Strength": 0.22,
                           "Specular IOR Level": 0.7})
    glass = principled("BubbleGlass", (0.88, 0.98, 0.96, 1), rough=0.01, metal=0.0,
                       **{"Transmission Weight": 1.0, "IOR": 1.33, "Coat Weight": 0.5, "Coat Roughness": 0.02})
    speck, _ = emission_mat("Speck", (0.55, 1.0, 0.45), 5.0)
    gold, _ = emission_mat("Spore", (1.0, 0.72, 0.35), 3.5)

    # Layered helical trichomes: foreground diagonal chains, midground curls, background bokeh
    rng = random.Random(11)
    specs = []
    # (radius, length, turns, bevel, pos, rot_deg, mat, phase)
    specs += [
        (0.115, 1.55, 2.6, 0.028, (-0.08, -0.10, 0.70), (74, 18, -26), "b", 0.2),
        (0.100, 1.80, 3.1, 0.026, (0.20, 0.05, 0.82), (78, -22, 12), "d", 1.1),
        (0.095, 1.45, 2.2, 0.024, (-0.30, 0.02, 0.42), (68, 30, 42), "b", 2.0),
        (0.090, 1.35, 2.8, 0.022, (0.30, 0.12, 1.08), (80, -18, -34), "d", 0.7),
        (0.085, 1.20, 2.0, 0.020, (0.02, 0.18, 1.24), (72, 28, 64), "b", 1.6),
        (0.075, 1.05, 2.4, 0.018, (-0.34, 0.20, 1.06), (75, -30, -8), "d", 2.6),
        (0.070, 1.10, 1.9, 0.016, (0.30, 0.26, 0.34), (66, 20, 20), "b", 0.4),
        (0.060, 0.95, 2.1, 0.014, (-0.22, 0.34, 0.10), (82, 35, -52), "d", 1.4),
        (0.058, 0.90, 2.6, 0.013, (0.08, 0.36, 0.40), (70, -25, 36), "b", 2.9),
        (0.050, 0.80, 1.8, 0.011, (0.36, 0.42, 1.32), (74, 15, 5), "d", 0.9),
        (0.045, 0.75, 2.2, 0.010, (-0.10, 0.50, 1.42), (68, 22, -22), "b", 1.9),
        (0.040, 0.65, 1.6, 0.009, (0.26, 0.58, 0.68), (76, -30, 48), "d", 2.3),
        (0.034, 0.55, 2.0, 0.008, (-0.38, 0.62, 0.72), (72, 26, 18), "b", 0.1),
        (0.030, 0.50, 1.5, 0.007, (0.02, 0.74, 0.98), (80, -20, -40), "d", 1.5),
        (0.026, 0.42, 1.8, 0.006, (0.38, 0.80, 0.20), (70, 30, 30), "b", 2.7),
        (0.022, 0.36, 1.4, 0.005, (-0.30, 0.90, 1.24), (74, -24, 60), "d", 0.6),
    ]
    for i, (rad, ln, turns, bev, pos, rot, matk, phase) in enumerate(specs):
        add_helix(f"Helix{i}", pos, rad, ln, turns, bev, bright if matk == "b" else deep,
                  rot=tuple(math.radians(a) for a in rot), phase=phase, taper=1.0, tilt_wobble=0.012, n=220)

    # floating gas bubbles (glass) and luminous particles for depth
    for i in range(11):
        x = rng.uniform(-0.36, 0.36); z = rng.uniform(0.02, 1.45); y = rng.uniform(-0.32, 0.30)
        r = rng.uniform(0.012, 0.042) * (1.25 if y < -0.1 else 0.85)
        b = add_sphere(f"Bubble{i}", r, (x, y, z), glass, segs=24, rings=14)
        b.visible_shadow = False
    for i in range(34):
        x = rng.uniform(-0.42, 0.42); z = rng.uniform(0.0, 1.5); y = rng.uniform(0.15, 0.95)
        r = rng.uniform(0.004, 0.011)
        ob = add_sphere(f"Speck{i}", r, (x, y, z), gold if i % 5 == 0 else speck, segs=8, rings=6)
        ob.visible_shadow = False

    # faint drifting motes in front too, very small
    dust, _ = emission_mat("Dust", (0.45, 0.9, 0.75), 1.4)
    for i in range(26):
        x = rng.uniform(-0.38, 0.38); z = rng.uniform(0.0, 1.5); y = rng.uniform(-0.9, -0.2)
        ob = add_sphere(f"Mote{i}", rng.uniform(0.0025, 0.006), (x, y, z), dust, segs=6, rings=4)
        ob.visible_shadow = False

    add_volume(scene, "Haze", (4.0, 3.2, 3.0), (0, 0.35, 0.75), 0.016, color=(0.28, 0.85, 0.66), anisotropy=0.45)

    # camera: portrait macro, top kept darker for the headline
    cam, tgt = make_camera(scene, lens=68, fstop=2.2, focus_point=(-0.04, -0.08, 0.70),
                           loc=(0.0, -3.05, 0.74), target=(0.0, 0.25, 0.86))
    cam.data.dof.aperture_blades = 0

    # lighting: cool-green soft key, strong lime-teal back rim, warm gold kicker
    add_area("Key", (-1.25, -1.9, 2.25), (0.0, 0.0, 0.72), 95.0, (0.70, 1.0, 0.84), size=1.2)
    add_area("RimBack", (1.15, 1.35, 1.75), (-0.05, 0.0, 0.75), 250.0, (0.32, 1.0, 0.58), size=0.7)
    add_area("FillLow", (1.3, -2.0, 0.15), (0.0, 0.0, 0.55), 10.0, (0.20, 0.68, 0.58), size=1.0)
    add_area("GoldKick", (-1.6, 0.35, 0.25), (-0.1, 0.0, 0.45), 70.0, (1.0, 0.70, 0.34), size=0.55)
    add_point("BokehGlow", (0.45, 0.95, 1.25), 5.0, (0.50, 1.0, 0.52), radius=0.12)

    scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["micro"]
    scene.frame_set(1)
    log("micro built")
