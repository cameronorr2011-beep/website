"""Animated 3D shot `flask`: a glass flask of Botryococcus culture on a dark lab bench.

Golden oil droplets nucleate deep in the green culture and rise to form a sheen on
the surface, while bubbles climb the glass, condensation beads on the neck and dust
drifts through a warm key light and a cool rim light. The camera pushes in slowly
and racks focus onto the rising oil. 210 frames = 7.0 s.

Real-life details a camera would see (5-detail checklist): bench water rings and
stains, tape label with marker lines, condensation on the glass, dust motes in the
light, oil droplets and bubbles moving inside the liquid.
"""
from __future__ import annotations

import math
import random

import bpy
from bc_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=1.0, strength=0.30, size=7)
    scene.view_settings.exposure = -0.12
    make_world(scene, color=(0.010, 0.008, 0.006), strength=0.18)

    # ---------------------------------------------------------------- bench + backdrop
    bench = noise_mat("Bench", (0.018, 0.014, 0.011), (0.060, 0.046, 0.034), scale=7.0, rough=0.42,
                      bump=0.25, detail=6.0, bump_dist=0.006, coat=0.25)
    add_plane("BenchTop", 6, 6, (0, 0, -0.004), bench)
    # water rings / old stains on the bench
    stain = principled("Stain", (0.010, 0.010, 0.009, 1), rough=0.34, metal=0.0, **{"Coat Weight": 0.12})
    for (sx, sy, sr) in [(0.26, 0.10, 0.105), (-0.28, 0.18, 0.075), (0.05, -0.24, 0.060)]:
        add_cyl(f"StainRing{sx}", sr, 0.0012, (sx, sy, 0.0002), stain, verts=40)
        add_cyl(f"StainHole{sx}", sr * 0.82, 0.0014, (sx, sy, 0.0003), bench, verts=40)

    back_m = radial_emission_mat("Backdrop", (0.11, 0.065, 0.020), (0.002, 0.003, 0.002),
                                 strength=0.55, cx=0.42, cy=0.52, radius=0.60)
    add_plane("Backdrop", 14, 10, (0, 3.4, 1.4), back_m, rot=(math.radians(90), 0, 0))

    # blurred props in the background: petri dish + reagent bottle
    glass = glass_mat("FlasksGlass", tint=(0.94, 0.99, 0.95), rough=0.035, ior=1.46, coat=0.4)
    add_cyl("PetriDish", 0.17, 0.028, (-0.62, 0.78, 0.014), glass, verts=48)
    add_cyl("PetriCulture", 0.155, 0.012, (-0.62, 0.78, 0.022),
            liquid_mat("PetriGreen", (0.02, 0.16, 0.035), rough=0.10, transmission=0.2, emission=0.10))
    bottle = glass_mat("BottleGlass", tint=(0.55, 0.62, 0.50), rough=0.06, ior=1.48, coat=0.3)
    add_cyl("Bottle", 0.13, 0.42, (0.72, 1.15, 0.21), bottle, verts=40)
    add_cyl("BottleNeck", 0.055, 0.14, (0.72, 1.15, 0.48), bottle, verts=32)
    add_cyl("BottleLiquid", 0.118, 0.26, (0.72, 1.15, 0.15),
            principled("BottleAmber", (0.16, 0.07, 0.012, 1), rough=0.08,
                       **{"Transmission Weight": 0.6, "IOR": 1.36}))

    # ---------------------------------------------------------------- flask geometry
    # body cone: bottom radius 0.150 at z=0, shoulder radius 0.050 at z=0.34
    add_cyl("FlaskBody", 0.150, 0.34, (0, 0, 0.17), glass, verts=64, radius2=0.050, end_fill="NOTHING")
    add_cyl("FlaskBase", 0.150, 0.010, (0, 0, 0.005), glass, verts=64)
    add_cyl("FlaskNeck", 0.050, 0.105, (0, 0, 0.392), glass, verts=48, end_fill="NOTHING")
    add_torus("FlaskLip", 0.052, 0.007, (0, 0, 0.445), glass, major_segs=48, minor_segs=10)

    # liquid: fills to z = 0.205 (radius follows the inner cone)
    liq = liquid_mat("Culture", (0.020, 0.190, 0.040), rough=0.05, transmission=0.62,
                     emission=0.16, ior=1.34, coat=0.6)
    add_cyl("CultureBody", 0.143, 0.200, (0, 0, 0.104), liq, verts=64, radius2=0.086)
    add_cyl("CultureSurface", 0.085, 0.002, (0, 0, 0.2055), liq, verts=64)

    # frosted graduation marks (thin pale bands on the glass) + tape label
    marks = principled("FrostMark", (0.78, 0.84, 0.76, 1), rough=0.65, metal=0.0,
                       **{"Emission Color": (0.6, 0.7, 0.6, 1), "Emission Strength": 0.05})
    for i, z in enumerate((0.09, 0.13, 0.17)):
        r = 0.143 - (0.143 - 0.086) * (z - 0.004) / 0.200 + 0.0015
        add_cube(f"GradMark{i}", (0.055, 0.004, 0.0045), (r * 0.72, -r * 0.72, z), marks,
                 rot=(0, 0, math.radians(40)))
    tape = noise_mat("LabTape", (0.52, 0.46, 0.34), (0.70, 0.64, 0.50), scale=22.0, rough=0.78,
                     bump=0.15, detail=4.0, bump_dist=0.002)
    add_cube("TapeLabel", (0.105, 0.004, 0.052), (0.0, -0.118, 0.115), tape, bevel=0.002,
             rot=(0, 0, 0))
    ink = principled("MarkerInk", (0.015, 0.018, 0.020, 1), rough=0.7)
    add_cube("InkLine1", (0.070, 0.002, 0.007), (-0.008, -0.121, 0.128), ink)
    add_cube("InkLine2", (0.052, 0.002, 0.006), (-0.012, -0.121, 0.114), ink)
    add_cube("InkLine3", (0.060, 0.002, 0.006), (-0.004, -0.121, 0.101), ink)

    # ---------------------------------------------------------------- animated elements
    rng = random.Random(31)
    # golden oil droplets inside the culture
    oil = principled("GoldenOil", (0.86, 0.50, 0.060, 1), rough=0.035, metal=0.0,
                     **{"Transmission Weight": 0.82, "IOR": 1.45, "Coat Weight": 0.8,
                        "Coat Roughness": 0.02, "Emission Color": (0.95, 0.52, 0.06, 1),
                        "Emission Strength": 0.55, "Subsurface Weight": 0.15})
    drops = []
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.0, 0.060)
        r0 = rng.uniform(0.008, 0.020)
        t0 = rng.uniform(0.0, 4.6)
        dur = rng.uniform(2.6, 4.2)
        ob = add_sphere(f"OilDrop{i}", r0, (rr * math.cos(a), rr * math.sin(a), 0.02), oil, segs=20, rings=12)
        drops.append(dict(ob=ob, a=a, rr=rr, r0=r0, t0=t0, dur=dur, wob=rng.uniform(0, 6.28),
                          asc=rng.uniform(0.03, 0.07)))
    # one hero droplet rising through the middle
    hero = add_sphere("HeroOil", 1.0, (0.012, -0.01, 0.03), oil, segs=32, rings=20)

    # golden sheen layer growing on the surface
    sheen = add_cyl("OilSheen", 1.0, 0.0035, (0, 0, 0.2085), oil, verts=64)

    # rising bubbles (shared mesh)
    bub_m = bubble_mat("CultureBubble")
    bubs = Cloud("Bubble", 26, bub_m, seed=7, subdiv=2, kind="ico")
    bmeta = []
    for i in range(26):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.0, 0.062)
        bmeta.append(dict(a=a, rr=rr, sp=rng.uniform(0.030, 0.070), ph=rng.uniform(0, 1),
                          size=rng.uniform(0.0035, 0.0080), wob=rng.uniform(0, 6.28)))

    # condensation beads on the upper glass (stuck on the cone / neck)
    bead_m = principled("Condensation", (0.85, 0.95, 0.90, 1), rough=0.02, metal=0.0,
                        **{"Transmission Weight": 0.95, "IOR": 1.33, "Coat Weight": 0.8})
    beads = []
    for i in range(46):
        z = rng.uniform(0.24, 0.42)
        if z < 0.34:
            rr = (0.150 - (0.100) * z / 0.34) + 0.001
        else:
            rr = 0.051
        a = rng.uniform(math.radians(150), math.radians(390))
        s = rng.uniform(0.0022, 0.0052)
        ob = add_sphere(f"Bead{i}", s, (rr * math.cos(a), rr * math.sin(a), z), bead_m,
                        scale=(1.0, 1.0, rng.uniform(1.0, 1.5)), segs=12, rings=8)
        beads.append(dict(ob=ob, base=ob.location.copy(), ph=rng.uniform(0, 6.28), slide=rng.random() < 0.3,
                          z0=z, sp=rng.uniform(0.004, 0.012)))

    # dust motes catching the key light
    dust_m = principled("Dust", (0.95, 0.85, 0.65, 1), rough=0.9, metal=0.0,
                        **{"Emission Color": (1.0, 0.82, 0.55, 1), "Emission Strength": 0.85})
    dust = Cloud("Dust", 42, dust_m, seed=19, subdiv=1, kind="ico")
    dmeta = []
    for i in range(42):
        dmeta.append(dict(p=(rng.uniform(-0.7, 0.7), rng.uniform(-0.5, 0.9), rng.uniform(0.05, 0.85)),
                          ph=rng.uniform(0, 6.28), sp=rng.uniform(0.15, 0.55), size=rng.uniform(0.0007, 0.0017)))

    # ---------------------------------------------------------------- lights
    add_area("KeyWarm", (-1.25, -0.95, 1.35), (0, 0, 0.20), 270.0, (1.0, 0.72, 0.44), size=0.75)
    add_area("RimCool", (0.95, 1.05, 0.85), (0, 0, 0.22), 180.0, (0.42, 0.70, 1.0), size=0.55)
    add_spot("BackGlint", (0.4, 2.6, 1.8), (0, 0, 0.25), 140.0, (1.0, 0.62, 0.28), size_deg=38, blend=0.6, radius=0.4)
    # soft backlight through the liquid so the culture glows from inside
    add_point("CultureGlow", (0.02, 0.16, 0.11), 1.2, (0.35, 1.0, 0.45), radius=0.05)

    cam = make_camera(scene, lens=72.0, fstop=2.2, focus=1.3)

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["flask"] - 1))
        su = smooth(u)
        # oil droplets rise and grow
        for d in drops:
            ph = (t - d["t0"]) / d["dur"]
            if ph < 0:
                s = 0.0001
                z = 0.02
            elif ph > 1:
                s = d["r0"] * (1.0 + 0.25 * clamp((ph - 1) * 2.0))
                z = 0.203
            else:
                e = smooth(ph)
                z = lerp(0.018, 0.203, e)
                s = d["r0"] * (0.35 + 0.65 * smooth(ph * 2.2)) * (1.0 + 0.06 * math.sin(t * 6 + d["wob"]))
            maxr = max(0.012, 0.140 - 0.285 * z - 0.02)
            rr = min(d["rr"] + 0.015 * math.sin(t * 0.8 + d["wob"]), maxr)
            a = d["a"] + t * 0.12
            d["ob"].location = (rr * math.cos(a), rr * math.sin(a) + 0.0, z)
            d["ob"].scale = (s, s, s * 1.08)
        # hero droplet: starts at the bottom, swells, rises to the surface and flattens
        hp = clamp((t - 0.6) / 5.4)
        hz = lerp(0.030, 0.198, smooth(hp))
        hr = 0.011 + 0.019 * smooth(clamp(hp * 1.4)) * (1.0 - 0.35 * smooth(clamp((hp - 0.8) * 5)))
        hero.location = (0.012 + 0.020 * math.sin(t * 0.9), -0.012 + 0.016 * math.cos(t * 0.7), hz)
        hero.scale = (hr, hr, hr * (1.10 + 0.25 * math.sin(t * 1.7) * (1 - hp) + 0.9 * smooth(clamp((hp - 0.82) * 6))))
        # sheen grows from the centre outward
        sp = smooth(clamp((t - 1.2) / 5.6))
        sr = 0.086 * (0.05 + 0.95 * sp)
        sheen.scale = (sr, sr, 1.0)
        sheen.location = (0.0, 0.0, 0.2088 + 0.0012 * math.sin(t * 2.2))
        # bubbles
        for i, m in enumerate(bmeta):
            z = 0.012 + ((m["ph"] + t * m["sp"] * 1.25) % 1.0) * 0.188
            maxr = max(0.006, 0.138 - 0.285 * z - 0.02)
            rr = min(m["rr"] * (1.0 - 0.3 * (z / 0.20)), maxr)
            a = m["a"] + 0.35 * math.sin(t * 2.6 + m["wob"]) + t * 0.25
            s = m["size"] * (0.55 + 0.45 * math.sin((z / 0.20) * math.pi))
            bubs.set(i, (rr * math.cos(a), rr * math.sin(a), z), s)
        # condensation beads: slight shimmer; some slide down slowly
        for b in beads:
            wob = 0.0006 * math.sin(t * 1.8 + b["ph"])
            z = b["base"].z - ((t * b["sp"]) % 0.05 if b["slide"] else 0.0)
            if z < 0.235:
                z = b["base"].z
            b["ob"].location = (b["base"].x + wob, b["base"].y + wob * 0.7, z)
        # dust
        for i, d in enumerate(dmeta):
            x = d["p"][0] + 0.06 * math.sin(t * d["sp"] + d["ph"])
            y = d["p"][1] + 0.05 * math.cos(t * d["sp"] * 0.7 + d["ph"])
            z = d["p"][2] + 0.05 * t * d["sp"] * 0.45
            dust.set(i, (x, y, z), d["size"])
        # camera push + slight arc, focus pulls to the rising droplet
        loc = catmull([(0.52, -1.50, 0.44), (0.40, -1.34, 0.38), (0.29, -1.16, 0.33),
                       (0.21, -1.02, 0.30)], su)
        tgt = catmull([(0.00, 0.0, 0.215), (0.00, 0.0, 0.205), (0.004, 0.0, 0.200),
                       (0.01, 0.0, 0.200)], su)
        focus = (hero.location.x, hero.location.y, min(0.21, hero.location.z + 0.01))
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(68, 76, su), fstop=2.2,
                   roll=0.012 * math.sin(su * math.pi * 1.3))

    update(1, 0.0)
    scene.frame_set(1)
    log("flask built")
    return update
