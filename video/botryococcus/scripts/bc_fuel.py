"""Animated 3D shot `fuel`: golden oil separates from green culture and drips in a beaker.

A glass beaker of deep green Botryococcus culture sits on a wet steel bench. A glass
pipette releases golden oil droplets; each falls, strikes the surface and sends out
ripples while a golden oil layer slowly spreads across the top. Bubbles climb the
culture, condensation beads the glass and dust drifts through warm light.
240 frames = 8.0 s.

5-detail checklist: bench stains and droplets, condensation on the beaker, pipette
with a hanging meniscus, uneven warm key + cool rim, bubbles and oil droplets inside
the liquid, ripple rings after each splash.
"""
from __future__ import annotations

import math
import random

import bpy
from bc_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.95, strength=0.34, size=8)
    scene.view_settings.exposure = -0.58
    make_world(scene, color=(0.008, 0.010, 0.008), strength=0.20)

    rng = random.Random(67)

    # ---------------------------------------------------------------- bench + backdrop
    bench = noise_mat("Bench", (0.014, 0.016, 0.015), (0.055, 0.055, 0.050), scale=5.0, rough=0.30,
                      bump=0.22, detail=6.0, bump_dist=0.006, metal=0.6, coat=0.45)
    add_plane("BenchTop", 8, 8, (0, 0, -0.004), bench)
    stain = principled("Stain", (0.010, 0.010, 0.009, 1), rough=0.08, metal=0.0, **{"Coat Weight": 0.7})
    for (sx, sy, sr) in [(0.30, 0.14, 0.12), (-0.30, 0.22, 0.08), (0.04, -0.27, 0.07)]:
        add_cyl(f"StainRing{sx}", sr, 0.0012, (sx, sy, 0.0002), stain, verts=40)
        add_cyl(f"StainHole{sx}", sr * 0.80, 0.0014, (sx, sy, 0.0003), bench, verts=40)

    back_m = radial_emission_mat("Backdrop", (0.12, 0.085, 0.025), (0.002, 0.003, 0.002),
                                 strength=0.50, cx=0.50, cy=0.55, radius=0.60)
    add_plane("Backdrop", 14, 10, (0, 3.6, 1.5), back_m, rot=(math.radians(90), 0, 0))

    # ---------------------------------------------------------------- materials
    glass = glass_mat("BeakerGlass", tint=(0.93, 0.99, 0.95), rough=0.035, ior=1.46, coat=0.4)
    liquid = liquid_mat("Culture", (0.010, 0.095, 0.026), rough=0.05, transmission=0.88,
                        emission=0.05, ior=1.33, coat=0.6)
    oil = principled("GoldenOil", (0.80, 0.40, 0.030, 1), rough=0.04, metal=0.0,
                     **{"Transmission Weight": 0.86, "IOR": 1.45, "Coat Weight": 0.8,
                        "Coat Roughness": 0.02, "Emission Color": (0.95, 0.50, 0.06, 1),
                        "Emission Strength": 0.22, "Subsurface Weight": 0.08})
    bead_m = principled("Condensation", (0.86, 0.96, 0.92, 1), rough=0.02, metal=0.0,
                        **{"Transmission Weight": 0.95, "IOR": 1.33, "Coat Weight": 0.8})

    # ---------------------------------------------------------------- beaker + culture
    R = 0.185
    add_cyl("BeakerWall", R, 0.34, (0, 0, 0.17), glass, verts=64, end_fill="NOTHING")
    add_cyl("BeakerBase", R, 0.012, (0, 0, 0.006), glass, verts=64, bevel=0.003)
    add_torus("BeakerLip", R, 0.007, (0, 0, 0.342), glass, major_segs=56, minor_segs=10)
    # white graduations
    marks = principled("FrostMark", (0.80, 0.86, 0.78, 1), rough=0.65, **{"Emission Strength": 0.05,
                                                                       "Emission Color": (0.6, 0.7, 0.6, 1)})
    for i, z in enumerate((0.10, 0.15, 0.20, 0.25)):
        add_cube(f"Grad{i}", (0.055 if i % 2 == 0 else 0.035, 0.004, 0.005), (0.105, -0.125, z), marks,
                 rot=(0, 0, math.radians(42)))
    # culture body and top surface
    add_cyl("CultureBody", R - 0.006, 0.225, (0, 0, 0.120), liquid, verts=64)
    add_cyl("CultureSurface", R - 0.007, 0.002, (0, 0, 0.2335), liquid, verts=64)

    # golden oil sheen growing across the surface (top of the culture)
    sheen = add_cyl("OilSheen", 1.0, 0.004, (0, 0, 0.2365), oil, verts=64)
    # a few thick oil lenses floating on the surface
    lenses = []
    for i in range(7):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.0, 0.11)
        s = rng.uniform(0.022, 0.050)
        ob = add_sphere(f"Lens{i}", 1.0, (rr * math.cos(a), rr * math.sin(a), 0.237), oil,
                        scale=(s, s, s * 0.28), segs=24, rings=12)
        lenses.append(dict(ob=ob, a=a, rr=rr, s=s, ph=rng.uniform(0, 6.28), t0=rng.uniform(0.6, 4.2)))

    # pipette: glass tube from above, with golden oil column and hanging meniscus
    PX, PY = 0.010, 0.000
    add_cyl("PipetteTube", 0.016, 0.62, (PX, PY, 0.99), glass, verts=32, end_fill="NOTHING")
    add_cyl("PipetteTip", 0.016, 0.085, (PX, PY, 0.66), glass, verts=32, radius2=0.006)
    add_cyl("PipetteOil", 0.011, 0.20, (PX, PY, 0.74), oil, verts=24, radius2=0.004)
    add_torus("PipetteBulb", 0.030, 0.012, (PX, PY, 1.32), principled("Rubber", (0.35, 0.10, 0.08, 1), rough=0.6),
              major_segs=32, minor_segs=10)
    # a brass stand arm holding the pipette
    add_cyl("StandRod", 0.013, 1.5, (-0.40, 0.22, 0.75), principled("StandSteel", (0.4, 0.42, 0.42, 1), rough=0.3, metal=0.9), verts=20)
    add_cyl("StandArm", 0.010, 0.48, (-0.165, 0.11, 1.18), principled("StandSteel2", (0.4, 0.42, 0.42, 1), rough=0.3, metal=0.9),
            rot=(0, math.radians(90), math.radians(24)), verts=16)
    add_cube("Clamp", (0.06, 0.05, 0.05), (0.0, 0.04, 1.18), principled("Clamp", (0.05, 0.05, 0.05, 1), rough=0.5, metal=0.7),
             bevel=0.006)
    add_cyl("StandBase", 0.15, 0.02, (-0.40, 0.22, 0.010), principled("StandBase", (0.05, 0.055, 0.055, 1), rough=0.4, metal=0.8), verts=40)

    # ---------------------------------------------------------------- animated: falling drops, ripples, bubbles, bead
    drops = []
    for i in range(3):
        ob = add_sphere(f"FallingDrop{i}", 1.0, (PX, PY, 0.60), oil, segs=28, rings=18)
        drops.append(dict(ob=ob, t0=1.55 + i * 1.95, r=0.021 + 0.004 * (i % 2)))
    ripples = []
    ring_m = principled("RippleRing", (0.95, 0.72, 0.30, 1), rough=0.05, metal=0.0,
                        **{"Transmission Weight": 0.5, "Emission Color": (1.0, 0.62, 0.18, 1),
                           "Emission Strength": 0.8, "Alpha": 0.55})
    for i in range(3):
        rp = add_torus(f"Ripple{i}", 1.0, 0.0022, (PX, PY, 0.2385), ring_m, major_segs=48, minor_segs=8)
        ripples.append(dict(ob=rp, t0=1.55 + i * 1.95 + 0.30))

    bub = Cloud("Bubble", 30, bubble_mat("BubbleMat"), seed=5, subdiv=2, kind="ico")
    bmeta = [dict(a=rng.uniform(0, 6.28), rr=rng.uniform(0.0, 0.13), sp=rng.uniform(0.05, 0.11),
                  ph=rng.random(), size=rng.uniform(0.004, 0.010), wob=rng.uniform(0, 6.28)) for _ in range(30)]

    beads = []
    for i in range(52):
        z = rng.uniform(0.06, 0.335)
        a = rng.uniform(math.radians(150), math.radians(390))
        s = rng.uniform(0.0035, 0.0085)
        ob = add_sphere(f"Bead{i}", s, ((R + 0.0015) * math.cos(a), (R + 0.0015) * math.sin(a), z), bead_m,
                        scale=(0.35, 1.0, rng.uniform(1.0, 1.6)), segs=12, rings=8)
        ob.rotation_euler = (0, 0, a)
        beads.append(dict(ob=ob, a=a, z0=z, slide=rng.random() < 0.3, sp=rng.uniform(0.02, 0.055), ph=rng.uniform(0, 6.28)))

    dust_m = principled("Dust", (0.95, 0.86, 0.66, 1), rough=0.9, **{"Emission Color": (1.0, 0.82, 0.55, 1),
                                                                  "Emission Strength": 0.8})
    dust = Cloud("Dust", 36, dust_m, seed=29, subdiv=1, kind="ico")
    dmeta = [dict(p=(rng.uniform(-0.7, 0.7), rng.uniform(-0.5, 0.8), rng.uniform(0.05, 0.95)),
                  ph=rng.uniform(0, 6.28), sp=rng.uniform(0.15, 0.5), size=rng.uniform(0.0007, 0.0017)) for _ in range(36)]

    # ---------------------------------------------------------------- lights + camera
    add_area("KeyWarm", (-1.65, -0.55, 1.45), (0.0, 0.0, 0.22), 120.0, (1.0, 0.72, 0.44), size=0.55)
    add_area("RimCool", (0.95, 1.00, 0.95), (0.0, 0.0, 0.24), 120.0, (0.42, 0.70, 1.0), size=0.55)
    add_spot("BackGlint", (0.3, 2.6, 1.7), (0, 0, 0.22), 90.0, (1.0, 0.62, 0.28), size_deg=36, blend=0.6, radius=0.4)
    add_point("OilGlow", (0.0, 0.0, 0.25), 0.05, (1.0, 0.60, 0.20), radius=0.05)
    add_point("CultureGlow", (0.0, 0.10, 0.12), 0.35, (0.35, 1.0, 0.45), radius=0.05)

    cam = make_camera(scene, lens=70.0, fstop=2.4, focus=1.3)

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["fuel"] - 1))
        su = smooth(u)
        # falling drops
        for d in drops:
            ph = (t - d["t0"]) / 0.86
            if 0.0 <= ph <= 1.0:
                z = lerp(0.60, 0.245, ph * ph * 0.6 + ph * 0.4)
                stretch = 1.0 + 0.35 * ph
                s = d["r"] * (0.85 + 0.25 * ph)
                d["ob"].location = (PX, PY, z)
                d["ob"].scale = (s / math.sqrt(stretch), s / math.sqrt(stretch), s * stretch)
            else:
                d["ob"].location = (PX, PY, 0.60)
                d["ob"].scale = (0.0001, 0.0001, 0.0001)
        # ripple rings expand after each impact
        for rp in ripples:
            ph = (t - rp["t0"]) / 1.35
            if 0.0 <= ph <= 1.0:
                r = 0.020 + 0.150 * ph
                rp["ob"].scale = (r, r, 1.0 + 0.6 * (1 - ph))
                rp["ob"].location = (PX, PY, 0.2372)
            else:
                rp["ob"].scale = (0.0001, 0.0001, 0.0001)
        # oil sheen spreads across the surface, and lenses appear and merge
        sp = smooth(clamp((t - 0.2) / 6.8))
        sr = (R - 0.012) * (0.08 + 0.92 * sp)
        sheen.scale = (sr, sr, 1.0)
        sheen.location = (0.0, 0.0, 0.2372 + 0.0008 * math.sin(t * 3.0))
        for l in lenses:
            ph = clamp((t - l["t0"]) / 2.2)
            s = l["s"] * smooth(ph)
            a = l["a"] + t * 0.25
            rr = l["rr"] + 0.012 * math.sin(t * 1.2 + l["ph"])
            l["ob"].location = (rr * math.cos(a), rr * math.sin(a), 0.2378)
            l["ob"].scale = (s, s, s * 0.30 + 0.001)
        for i, m in enumerate(bmeta):
            z = 0.03 + ((m["ph"] + t * m["sp"] * 1.3) % 1.0) * 0.195
            a = m["a"] + 0.5 * math.sin(t * 2.0 + m["wob"]) + t * 0.2
            rr = m["rr"] * (1 - 0.35 * z / 0.22)
            s = m["size"] * (0.6 + 0.4 * math.sin(z / 0.22 * math.pi))
            bub.set(i, (rr * math.cos(a), rr * math.sin(a), z), s)
        for b_ in beads:
            wob = 0.0006 * math.sin(t * 2.0 + b_["ph"])
            z = b_["z0"] - ((t * b_["sp"] + 0.08 * b_["ph"]) % 0.40 if b_["slide"] else 0.0)
            rr = R + 0.0015
            b_["ob"].location = (rr * math.cos(b_["a"]) + wob, rr * math.sin(b_["a"]), z)
        for i, d in enumerate(dmeta):
            x = d["p"][0] + 0.05 * math.sin(t * d["sp"] + d["ph"])
            y = d["p"][1] + 0.04 * math.cos(t * d["sp"] * 0.7 + d["ph"])
            z = d["p"][2] + 0.05 * t * d["sp"] * 0.4
            dust.set(i, (x, y, z), d["size"])
        # camera slow push and arc around the beaker, focus on the surface
        loc = catmull([(0.58, -1.82, 0.74), (0.48, -1.68, 0.64), (0.34, -1.52, 0.55),
                       (0.20, -1.36, 0.48)], su)
        tgt = catmull([(0.02, 0.0, 0.34), (0.01, 0.0, 0.32), (0.01, 0.0, 0.30), (0.01, 0.0, 0.28)], su)
        focus = (PX, PY, 0.24)
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(58, 66, su), fstop=2.6,
                   roll=0.012 * math.sin(su * math.pi * 1.2))

    update(1, 0.0)
    scene.frame_set(1)
    log("fuel built")
    return update
