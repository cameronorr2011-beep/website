"""Animated 3D shot: macro fly-through of an emerald spirulina helix world.

Shots: `helix` (hook, 0.00-4.30 s, 129 f) and `helix_q` (question, 45.40-47.63 s, 67 f).
Camera travels metres through the coil tunnel; helices writhe, bubbles rise and
hundreds of glowing motes drift in three dimensions. Cycles + DoF.
"""
from __future__ import annotations

import math
import random

import bpy
from a3d_common import *


def _tunnel_specs(take):
    rng = random.Random(41 if take == "helix" else 73)
    specs = []
    if take == "helix":
        # hero helices (x, y, z, radius, length, turns, bevel, rot_deg, mat, phase)
        specs += [
            (-0.325, 1.15, 0.94, 0.165, 1.95, 6.4, 0.034, (78, -16, -28), "b", 0.4),
            (0.365, 0.72, 1.02, 0.155, 1.80, 6.0, 0.032, (80, 16, 24), "b", 1.7),
            (0.02, 5.75, 0.96, 0.185, 1.45, 6.6, 0.034, (76, 6, 16), "b", 2.6),
        ]
        ys = [-0.55, 0.65, 1.75, 2.95, 4.05, 5.20]
        for i, y in enumerate(ys):
            for s in (-1, 1):
                if rng.random() < 0.25:
                    continue
                if 2.4 < y < 3.5 and s == 1 and take == "helix":
                    continue
                x = s * (rng.uniform(0.58, 0.80) if 2.4 < y < 3.5 else rng.uniform(0.43, 0.72))
                z = rng.uniform(0.40, 1.50)
                specs.append((x, y + rng.uniform(-0.28, 0.28), z, rng.uniform(0.10, 0.165),
                              rng.uniform(1.1, 1.8), rng.uniform(5.2, 7.2), rng.uniform(0.022, 0.034),
                              (rng.uniform(64, 86), rng.uniform(-30, 30), rng.uniform(-44, 44)),
                              "b" if rng.random() < 0.58 else "d", rng.uniform(0, 6.28)))
        docs = [
            (0.44, 0.95, 1.42, 0.100, 1.15, 4.8, 0.024, (86, 24, 30), "d", 0.9),
            (-0.66, 2.75, 0.46, 0.110, 1.35, 5.2, 0.024, (70, -22, 48), "d", 2.2),
            (0.10, 4.55, 0.42, 0.130, 1.35, 5.4, 0.026, (68, 12, -16), "b", 3.1),
        ]
    else:
        specs += [
            (0.02, 0.30, 0.94, 0.235, 2.05, 4.5, 0.062, (76, 10, 20), "b", 0.4),
            (-0.52, -0.15, 0.62, 0.160, 1.55, 4.0, 0.044, (72, -24, 42), "d", 1.9),
            (0.57, 0.55, 1.25, 0.155, 1.50, 3.7, 0.042, (82, 22, -32), "b", 2.7),
            (0.10, 1.65, 0.72, 0.170, 1.45, 4.2, 0.044, (70, 18, 8), "d", 3.5),
        ]
        for i in range(8):
            s = -1 if i % 2 else 1
            specs.append((s * rng.uniform(0.62, 0.95), rng.uniform(-0.8, 1.9), rng.uniform(0.25, 1.65),
                          rng.uniform(0.10, 0.18), rng.uniform(1.1, 1.9), rng.uniform(3.2, 5.0),
                          rng.uniform(0.028, 0.048), (rng.uniform(66, 88), rng.uniform(-30, 30), rng.uniform(-45, 45)),
                          "b" if rng.random() < 0.55 else "d", rng.uniform(0, 6.28)))
    return specs


def build(scene, ctx):
    shot = ctx["shot"]
    take = "helix" if shot == "helix" else "helix_q"
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.9, strength=0.38, size=8)
    scene.view_settings.exposure = -0.35
    make_world(scene, color=(0.0008, 0.004, 0.003), strength=0.12)

    deep = principled("SpiDeep", (0.002, 0.038, 0.020, 1), rough=0.20, metal=0.0,
                      **{"Coat Weight": 0.9, "Coat Roughness": 0.04, "Sheen Weight": 0.35,
                         "Subsurface Weight": 0.06, "Subsurface Radius": (0.08, 0.26, 0.14),
                         "Emission Color": (0.003, 0.040, 0.020, 1), "Emission Strength": 0.10,
                         "Specular IOR Level": 0.7})
    bright = principled("SpiBright", (0.007, 0.135, 0.050, 1), rough=0.16, metal=0.0,
                        **{"Coat Weight": 1.0, "Coat Roughness": 0.025, "Sheen Weight": 0.4,
                           "Subsurface Weight": 0.08, "Subsurface Radius": (0.10, 0.34, 0.18),
                           "Emission Color": (0.008, 0.125, 0.050, 1), "Emission Strength": 0.20,
                           "Specular IOR Level": 0.85})
    glass = bubble_mat("BubbleGlass")
    speck_l = emission_mat("MoteLime", (0.50, 1.0, 0.42), 7.0)
    speck_g = emission_mat("MoteGold", (1.0, 0.70, 0.30), 5.0)
    bokeh_l = emission_mat("BokehLime", (0.40, 1.0, 0.34), 5.0)
    bokeh_g = emission_mat("BokehGold", (1.0, 0.62, 0.26), 4.0)

    # deep-emerald radial backdrop, far behind the tunnel
    back_m = radial_emission_mat("Backdrop", (0.006, 0.048, 0.028), (0.0004, 0.0020, 0.0016),
                                 strength=0.55, cx=0.5, cy=0.52, radius=0.40)
    add_plane("Backdrop", 34, 34, (0, 9.0, 1.0), back_m, rot=(math.radians(90), 0, 0))

    # helices
    hel = []
    for i, (x, y, z, rad, ln, turns, bev, rot, mk, ph) in enumerate(_tunnel_specs(take)):
        ob = add_helix(f"Helix{i}", (x, y, z), rad, ln, turns, bev, bright if mk == "b" else deep,
                       rot=tuple(math.radians(a) for a in rot), phase=ph, taper=0.72, wobble=0.02, n=170)
        hel.append((ob, (x, y, z), tuple(rot), ph, mk))
    # a few hair-thin companion strands
    rng = random.Random(13 if take == "helix" else 14)
    for i in range(4 if take == "helix" else 3):
        ob = add_helix(f"Thin{i}", (rng.uniform(-0.62, 0.62), rng.uniform(0.8, 5.0 if take == "helix" else 2.0),
                                      rng.uniform(0.45, 1.45)), rng.uniform(0.08, 0.14), rng.uniform(0.8, 1.4),
                       rng.uniform(4.6, 6.2), rng.uniform(0.008, 0.014), deep,
                       rot=(math.radians(rng.uniform(66, 86)), math.radians(rng.uniform(-30, 30)),
                            math.radians(rng.uniform(-46, 46))), phase=rng.uniform(0, 6.28), n=110)
        hel.append((ob, tuple(ob.location), tuple(math.degrees(a) for a in ob.rotation_euler), rng.uniform(0, 6.28), "d"))

    # glass bubbles drifting up through the tunnel
    brng = random.Random(21)
    nb = 26 if take == "helix" else 16
    bubbles = Cloud("Bubble", nb, glass, seed=5, subdiv=2, kind="ico")
    bub = []
    for i in range(nb):
        if take == "helix":
            x = brng.uniform(-0.52, 0.52); y = brng.uniform(-1.6, 5.8); z = brng.uniform(0.25, 1.75)
        else:
            x = brng.uniform(-0.75, 0.75); y = brng.uniform(-0.5, 2.2); z = brng.uniform(0.25, 1.75)
        r = brng.uniform(0.014, 0.045) * (1.25 if i < 4 else 1.0)
        bub.append((x, y, z, r, brng.uniform(0.06, 0.16), brng.uniform(0, 6.28), brng.uniform(0.8, 1.5)))
    for i, (x, y, z, r, vz, ph, sf) in enumerate(bub):
        bubbles.objs[i].visible_shadow = False

    # glowing motes (lime + gold)
    nm = 120 if take == "helix" else 80
    motes = Cloud("Mote", nm, speck_l, seed=9, subdiv=1, kind="ico")
    gold_mote_mesh = ico_mesh("MoteGoldMesh", speck_g, 1)
    mdata = []
    mrng = random.Random(31)
    for i in range(nm):
        if take == "helix":
            x = mrng.uniform(-0.80, 0.80); y = mrng.uniform(-2.2, 6.6); z = mrng.uniform(0.15, 1.95)
        else:
            x = mrng.uniform(-1.05, 1.05); y = mrng.uniform(-0.9, 2.8); z = mrng.uniform(0.12, 1.95)
        r = mrng.uniform(0.0035, 0.0105) * (1.6 if i % 17 == 0 else 1.0)
        mdata.append((x, y, z, r, mrng.uniform(0.04, 0.14), mrng.uniform(0, 6.28), mrng.uniform(0.5, 1.4),
                      mrng.uniform(0.6, 1.8)))
        if i % 5 == 0:
            motes.objs[i].data = gold_mote_mesh

    # large out-of-focus bokeh orbs far behind
    bokeh = Cloud("Bokeh", 18 if take == "helix" else 12, bokeh_l, seed=6, subdiv=2, kind="ico")
    gold_bokeh_mesh = ico_mesh("BokehGoldMesh", bokeh_g, 2)
    kdata = []
    krng = random.Random(33)
    for i in range(len(bokeh.objs)):
        if take == "helix":
            x = krng.uniform(-1.4, 1.4); y = krng.uniform(5.8, 8.3); z = krng.uniform(0.4, 1.7)
        else:
            x = krng.uniform(-1.8, 1.8); y = krng.uniform(2.8, 6.5); z = krng.uniform(0.35, 1.75)
        r = krng.uniform(0.018, 0.060)
        if i % 4 == 0:
            bokeh.objs[i].data = gold_bokeh_mesh
        bokeh.objs[i].visible_shadow = False
        kdata.append((x, y, z, r, krng.uniform(0, 6.28)))

    # lighting
    key = add_area("Key", (-1.9, -2.2, 2.5), (-0.1, 1.2, 0.95), 150.0, (0.72, 1.0, 0.88), size=1.8)
    rim = add_area("RimBack", (1.5, 3.4, 2.3), (0.0, 1.2, 0.9), 360.0, (0.30, 1.0, 0.52), size=1.1)
    gold = add_area("GoldKick", (-1.5, 2.6, 0.25), (-0.2, 1.1, 0.8), 150.0, (1.0, 0.66, 0.30), size=0.8)
    fill = add_area("FillFront", (1.8, -2.6, 0.35), (0.0, 1.2, 0.85), 28.0, (0.20, 0.70, 0.58), size=1.8)

    cam = make_camera(scene, lens=68, fstop=2.0, focus=2.2)
    cam.data.dof.aperture_blades = 6

    if take == "helix":
        scene.frame_start, scene.frame_end = 1, SHOTS["helix"]
    else:
        scene.frame_start, scene.frame_end = 1, SHOTS["helix_q"]

    def update(f, t):
        u = clamp((f - 1) / max(1, (SHOTS[shot] - 1)))
        # helices writhe and drift
        for i, (ob, base, rot, ph, mk) in enumerate(hel):
            ob.rotation_euler = (math.radians(rot[0] + 2.6 * math.sin(t * 0.75 + ph)),
                                 math.radians(rot[1] + 4.5 * math.sin(t * 0.55 + ph * 1.3)),
                                 math.radians(rot[2] + 5.0 * math.cos(t * 0.48 + ph * 0.9)))
            ob.location = (base[0] + 0.022 * math.sin(t * 0.7 + ph), base[1],
                           base[2] + 0.028 * math.cos(t * 0.62 + ph * 1.4))
        # bubbles rise and wiggle
        for i, (x, y, z, r, vz, ph, sf) in enumerate(bub):
            zz = 0.12 + ((z - 0.12 + vz * t) % 1.85)
            xx = x + 0.035 * math.sin(t * sf + ph)
            yy = y - 0.045 * t + 0.02 * math.cos(t * 0.9 + ph)
            bubbles.set(i, (xx, yy, zz), r)
        # motes rise gently, wrap
        for i, (x, y, z, r, vz, ph, sf, amp) in enumerate(mdata):
            zz = 0.05 + ((z - 0.05 + vz * t) % 2.05)
            xx = x + amp * 0.05 * math.sin(t * sf + ph)
            yy = y + 0.05 * math.cos(t * 0.45 * sf + ph)
            motes.set(i, (xx, yy, zz), r)
        # bokeh shimmer
        for i, (x, y, z, r, ph) in enumerate(kdata):
            ob = bokeh.objs[i]
            ob.location = (x + 0.08 * math.sin(t * 0.4 + ph), y, z + 0.06 * math.cos(t * 0.33 + ph))
            s = r * (1.0 + 0.25 * math.sin(t * 1.2 + ph))
            ob.scale = (s, s, s)

        if take == "helix":
            # camera flies forward through the coil corridor
            y = lerp(-2.75, 2.15, smooth(u)) + 0.06 * math.sin(u * math.pi * 2.0)
            x = 0.04 + 0.10 * math.sin(u * math.pi * 1.35 + 0.15)
            z = 0.94 + 0.050 * math.sin(u * math.pi * 1.15 + 0.35)
            target = (x * 0.30 + 0.025 * math.sin(t * 1.1), y + 2.95, 0.95 + 0.03 * math.sin(t * 0.85))
            focus = (x * 0.22, y + 2.10 + 0.25 * math.sin(t * 1.05 + 0.4), 0.95)
            set_camera(cam, (x, y, z), target, focus=focus, lens=lerp(65, 62, smooth(u)),
                       fstop=2.0, roll=0.035 * math.sin(t * 0.8 + 0.4))
            # a punch of light + tiny camera kick when "farm" lands at 2.72 s
            hit = math.exp(-max(0.0, t - 2.72) * 5.5) if t >= 2.72 else 0.0
            cam.location.x += 0.018 * hit * math.sin(t * 42)
            cam.location.z += 0.022 * hit * math.cos(t * 37)
            rim.data.energy = 360.0 * (1.0 + 0.65 * hit)
            key.data.energy = 150.0 * (1.0 + 0.25 * hit)
        else:
            # 2.2 s orbit around the hero helix, pushing in with rack focus
            y = lerp(-2.9, -2.45, smooth(u))
            x = lerp(1.15, -0.85, smooth(u))
            z = 0.96 + 0.10 * math.sin(u * math.pi)
            target = (0.02 + 0.08 * lerp(0.7, -0.5, u), 0.38, 0.96)
            focus = (0.02, 0.34 + 0.10 * math.sin(u * math.pi), 0.95)
            set_camera(cam, (x, y, z), target, focus=focus, lens=lerp(60, 56, smooth(u)),
                       fstop=2.0, roll=0.055 * math.sin(u * math.pi * 1.3))

    # initial camera pose for frame 1
    update(1, 0.0)
    scene.frame_set(1)
    log(shot, "built")
    return update
