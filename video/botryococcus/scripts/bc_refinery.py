"""Animated 3D shot `refinery`: a cracking unit at dusk, with live steam.

Three steel distillation / cracking columns with platforms, ladders, pipe racks and
a lit flare stack stand against a low dusk sky. Steam plumes billow from vent stacks
and drift with the wind, the flare flickers, sodium platform lights glow and the
camera cranes up along the main column. 200 frames = 6.67 s.

5-detail checklist: streaked, weathered steel (noise colour + roughness), rust
collars at flanges, uneven sodium lights against cool dusk, billowing steam with
soft edges, horizon haze and a thin smoke layer near the ground.
"""
from __future__ import annotations

import math
import random

import bpy
from bc_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.95, strength=0.42, size=9)
    scene.view_settings.exposure = -0.40
    make_sky_world(scene, sun_elev=1.2, sun_rot=200.0, strength=0.38, sun_intensity=1.0,
                   dust=6.0, air=1.8, ozone=1.0, altitude=15.0)
    scene.view_settings.look = "AgX - Medium High Contrast"

    rng = random.Random(1982)

    # ---------------------------------------------------------------- materials
    steel = noise_mat("TowerSteel", (0.10, 0.105, 0.105), (0.34, 0.34, 0.32), scale=2.2, rough=0.46,
                      bump=0.22, detail=7.0, bump_dist=0.03, metal=0.82, coat=0.10)
    steel_dark = noise_mat("PipeSteel", (0.045, 0.048, 0.050), (0.15, 0.155, 0.155), scale=3.5, rough=0.42,
                           bump=0.22, detail=6.0, bump_dist=0.02, metal=0.85)
    rust = noise_mat("Rust", (0.10, 0.040, 0.016), (0.26, 0.11, 0.045), scale=6.0, rough=0.82,
                     bump=0.35, detail=6.0, bump_dist=0.02, metal=0.2)
    concrete = noise_mat("Concrete", (0.085, 0.080, 0.072), (0.20, 0.19, 0.17), scale=1.6, rough=0.9,
                         bump=0.3, detail=6.0, bump_dist=0.05, coat=0.0)
    asphalt = noise_mat("Asphalt", (0.012, 0.013, 0.014), (0.040, 0.040, 0.038), scale=1.2, rough=0.62,
                        bump=0.25, detail=6.0, bump_dist=0.04, coat=0.25)
    sodium = emission_mat("SodiumLight", (1.0, 0.56, 0.20), 14.0)
    window = emission_mat("WindowLit", (1.0, 0.72, 0.40), 6.0)
    flame_m = emission_mat("FlareFlame", (1.0, 0.50, 0.14), 34.0)
    steam_m = principled("Steam", (0.74, 0.76, 0.80, 1), rough=1.0, metal=0.0,
                         **{"Alpha": 0.060, "Emission Color": (0.70, 0.72, 0.78, 1),
                            "Emission Strength": 0.42, "Specular IOR Level": 0.0})

    # ---------------------------------------------------------------- ground + horizon
    add_plane("Ground", 300, 300, (0, 40, 0.0), asphalt)
    hill_m = principled("Hills", (0.008, 0.007, 0.006, 1), rough=1.0, **{"Specular IOR Level": 0.05})
    for (hx, hy, hw, hh) in [(-70, 190, 220, 2.4), (60, 215, 240, 3.0), (0, 270, 320, 3.6)]:
        add_cyl(f"Hill{hx}", hw, hh, (hx, hy, hh * 0.40), hill_m, verts=48, radius2=hw * 0.55)

    # ---------------------------------------------------------------- column builder
    def column(name, x, y, rad, h, platforms, ladder_side=1.0):
        add_cyl(f"{name}Body", rad, h, (x, y, h / 2 + 0.2), steel, verts=48)
        add_cyl(f"{name}Base", rad * 1.08, 0.5, (x, y, 0.25), concrete, verts=40)
        add_cyl(f"{name}Skirt", rad * 1.02, 0.9, (x, y, 0.75), steel_dark, verts=40)
        add_cyl(f"{name}TopHead", rad * 0.98, rad * 0.9, (x, y, h + 0.2 + rad * 0.25), steel, verts=48, radius2=rad * 0.35)
        for pi, pz in enumerate(platforms):
            add_cyl(f"{name}Plat{pi}", rad * 1.62, 0.07, (x, y, pz), steel_dark, verts=40)
            add_torus(f"{name}Rail{pi}", rad * 1.60, 0.022, (x, y, pz + 0.95), steel_dark, major_segs=44, minor_segs=8)
            add_torus(f"{name}RailMid{pi}", rad * 1.60, 0.016, (x, y, pz + 0.50), steel_dark, major_segs=44, minor_segs=8)
            for k in range(16):
                a = 2 * math.pi * k / 16
                add_cyl(f"{name}Post{pi}_{k}", 0.020, 0.95, (x + rad * 1.60 * math.cos(a), y + rad * 1.60 * math.sin(a), pz + 0.48),
                        steel_dark, verts=8)
            # flange collar with rust streak under the platform
            add_cyl(f"{name}Flange{pi}", rad * 1.05, 0.12, (x, y, pz - 0.10), rust, verts=40)
            # sodium lamp on the platform edge
            lx = x + ladder_side * rad * 1.55
            add_sphere(f"{name}Lamp{pi}", 0.085, (lx, y - rad * 0.55, pz + 1.05), sodium, segs=12, rings=8)
            add_point(f"{name}LampL{pi}", (lx, y - rad * 0.75, pz + 1.05), 60.0 * (rad / 0.55), (1.0, 0.55, 0.22), radius=0.30)
        # ladder: two rails + rungs on the camera side
        lx = x + ladder_side * (rad + 0.10)
        add_cyl(f"{name}LadderR1", 0.022, h, (lx, y - 0.20, h / 2 + 0.2), steel_dark, verts=8)
        add_cyl(f"{name}LadderR2", 0.022, h, (lx, y + 0.20, h / 2 + 0.2), steel_dark, verts=8)
        nr = int(h / 0.32)
        for k in range(1, nr):
            add_cyl(f"{name}Rung{k}", 0.014, 0.40, (lx, y, 0.2 + k * 0.32), steel_dark,
                    rot=(math.radians(90), 0, 0), verts=8)

    column("ColA", -1.20, 3.2, 0.62, 10.5, [2.4, 4.6, 6.8, 8.8], ladder_side=1.0)
    column("ColB", 1.05, 4.4, 0.46, 8.2, [2.6, 4.8, 6.8], ladder_side=-1.0)
    column("ColC", 2.35, 5.6, 0.36, 6.2, [2.8, 4.6], ladder_side=1.0)
    column("ColD", -2.85, 6.0, 0.30, 5.0, [2.6], ladder_side=-1.0)

    # cross-over pipes between columns (with elbows)
    for i, (z, rad_p) in enumerate([(6.9, 0.075), (7.25, 0.060), (4.9, 0.090)]):
        add_cyl(f"Xover{i}", rad_p, 3.1, (-0.05, 3.8, z), steel_dark, rot=(math.radians(90), 0, math.radians(78)), verts=20)
    for i, (z, rad_p) in enumerate([(5.5, 0.07), (2.9, 0.085)]):
        add_cyl(f"Xover2_{i}", rad_p, 2.1, (1.75, 5.0, z), steel_dark, rot=(math.radians(90), 0, math.radians(66)), verts=20)

    # pipe rack in front of the columns
    for z in (1.15, 1.55, 1.95):
        add_cyl(f"RackPipe{z}", 0.075, 14.0, (0.0, 1.65, z), steel_dark, rot=(0, math.radians(90), 0), verts=20)
        add_cyl(f"RackPipeB{z}", 0.050, 14.0, (0.0, 2.05, z + 0.08), rust, rot=(0, math.radians(90), 0), verts=18)
    for xx in (-5.0, -2.5, 0.0, 2.5, 5.0):
        add_cube(f"RackPost{xx}", (0.12, 0.12, 2.5), (xx, 1.85, 1.25), steel_dark, bevel=0.01)
        add_cube(f"RackBeam{xx}", (0.10, 0.95, 0.10), (xx, 1.85, 2.10), steel_dark, bevel=0.01)
    for xx in (-3.6, 3.6):
        add_cyl(f"Riser{xx}", 0.07, 6.0, (xx, 2.4, 3.0), steel_dark, verts=18)

    # control cabin with lit windows on the left
    add_cube("Cabin", (4.2, 2.8, 2.6), (-6.2, 6.0, 1.3), concrete, bevel=0.04)
    add_cube("CabinRoof", (4.5, 3.1, 0.18), (-6.2, 6.0, 2.68), steel_dark, bevel=0.02)
    for k in range(4):
        add_cube(f"CabinWin{k}", (0.72, 0.06, 0.62), (-7.6 + k * 0.95, 4.56, 1.72), window)
    add_cube("CabinDoor", (0.06, 0.95, 1.9), (-4.08, 5.7, 1.0), steel_dark)

    # flare stack + flame
    FX, FY, FH = 3.3, 7.4, 11.5
    add_cyl("FlareStack", 0.085, FH, (FX, FY, FH / 2), steel_dark, verts=20, radius2=0.06)
    add_torus("FlareTip", 0.10, 0.03, (FX, FY, FH + 0.02), rust, major_segs=20, minor_segs=8)
    flame = add_sphere("Flame", 0.30, (FX, FY, FH + 0.55), flame_m, scale=(1.0, 1.0, 2.3), segs=20, rings=12)
    flame2 = add_sphere("FlameCore", 0.16, (FX, FY, FH + 0.40), emission_mat("FlameCore", (1.0, 0.86, 0.55), 60.0),
                        scale=(1.0, 1.0, 2.0), segs=16, rings=10)
    add_point("FlareLight", (FX, FY, FH + 0.9), 900.0, (1.0, 0.48, 0.15), radius=0.6)

    # small vent stacks where the steam comes out
    vents = [(-0.2, 3.0, 6.1), (1.45, 4.2, 4.9), (2.55, 5.5, 4.1)]
    for i, (vx, vy, vz) in enumerate(vents):
        add_cyl(f"Vent{i}", 0.055, 0.55, (vx, vy, vz), steel_dark, verts=16)

    # ---------------------------------------------------------------- steam plumes
    puffs = Cloud("SteamPuff", 120, steam_m, seed=42, subdiv=2, kind="ico")
    pmeta = []
    for i in range(120):
        em = i % 3
        vx, vy, vz = vents[em]
        sp = rng.uniform(0.15, 0.30)
        pmeta.append(dict(em=em, ph=rng.random(), sp=sp, ox=rng.uniform(-0.12, 0.12), oy=rng.uniform(-0.12, 0.12),
                          size=rng.uniform(0.24, 0.42), wob=rng.uniform(0, 6.28), drift=rng.uniform(0.6, 1.2)))
    # ground haze layer: wide soft puffs just above the ground, far away
    haze = Cloud("Haze", 26, principled("HazeMat", (0.62, 0.58, 0.58, 1), rough=1.0,
                                        **{"Alpha": 0.10, "Emission Color": (0.60, 0.52, 0.50, 1),
                                           "Emission Strength": 0.45, "Specular IOR Level": 0.0}),
                 seed=8, subdiv=1, kind="ico")
    hmeta = [dict(p=(rng.uniform(-16, 16), rng.uniform(8, 26), rng.uniform(0.3, 1.5)),
                  s=rng.uniform(1.8, 3.6), sp=rng.uniform(0.1, 0.25), ph=rng.uniform(0, 6.28)) for _ in range(26)]

    # dark floating smoke specks from the flare
    spark = Cloud("Spark", 24, emission_mat("SparkMat", (1.0, 0.55, 0.18), 30.0), seed=11, subdiv=1, kind="ico")
    spmeta = [dict(ph=rng.random(), sp=rng.uniform(0.25, 0.55), ox=rng.uniform(-0.12, 0.12), oy=rng.uniform(-0.12, 0.12),
                   size=rng.uniform(0.010, 0.022)) for _ in range(24)]

    # ---------------------------------------------------------------- lights
    add_area("DuskKey", (-7.0, -6.0, 6.0), (0.0, 3.5, 4.5), 2600.0, (1.0, 0.58, 0.34), size=6.0)
    add_area("CoolSky", (5.0, -2.0, 12.0), (0.0, 3.5, 5.0), 1700.0, (0.45, 0.60, 0.85), size=8.0)
    add_point("SteamBack", (-1.5, 5.2, 7.6), 260.0, (1.0, 0.62, 0.32), radius=0.8)

    cam = make_camera(scene, lens=30.0, fstop=4.0, focus=9.0)

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["refinery"] - 1))
        su = smooth(u)
        # steam puffs rise, swell and drift with the wind
        for i, m in enumerate(pmeta):
            vx, vy, vz = vents[m["em"]]
            ph = (m["ph"] + t * m["sp"] * 1.15) % 1.0
            z = vz + 0.20 + ph * 6.4
            x = vx + m["ox"] + ph * ph * 2.1 * m["drift"] * 0.55
            y = vy + m["oy"] + ph * ph * 1.3 * m["drift"] * 0.25
            s = m["size"] * (0.14 + 1.45 * math.sin(min(1.0, ph * 1.5) * math.pi * 0.5) + 0.75 * ph * ph)
            s *= (1.0 + 0.10 * math.sin(t * 2.4 + m["wob"]))
            # fade out at the end of life by shrinking the last 15 %
            if ph > 0.85:
                s *= (1.0 - (ph - 0.85) / 0.15) * 0.9 + 0.1
            puffs.set(i, (x, y, z), s)
        for i, m in enumerate(hmeta):
            p = m["p"]
            haze.set(i, (p[0] + ph_drift(t, m), p[1], p[2] + 0.1 * math.sin(t * 0.6 + m["ph"])), m["s"])
        for i, m in enumerate(spmeta):
            ph = (m["ph"] + t * m["sp"]) % 1.0
            spark.set(i, (FX + m["ox"] + ph * 0.8, FY + m["oy"] + ph * 0.3, FH + 0.8 + ph * 2.6), m["size"] * (1 - ph))
        # flame flicker
        fl = 1.0 + 0.22 * math.sin(t * 17.0) * math.sin(t * 5.3 + 0.7) + 0.10 * math.sin(t * 29.0)
        flame.scale = (0.95 * fl, 0.95 * fl, 2.2 * (1.0 + 0.18 * math.sin(t * 11.0)))
        flame2.scale = (0.9 + 0.2 * fl, 0.9 + 0.2 * fl, 1.9 * (1 + 0.15 * math.sin(t * 13.0 + 1.0)))
        flame.location.z = FH + 0.55 + 0.06 * math.sin(t * 9.0)
        flame2.location.z = FH + 0.40 + 0.05 * math.sin(t * 12.0)
        bpy.data.objects["FlareLight"].data.energy = 900.0 * (0.85 + 0.3 * fl)
        # camera crane up and in toward the columns
        loc = catmull([(-0.5, -9.0, 1.8), (-0.2, -8.4, 2.2), (0.5, -7.7, 3.1),
                       (1.2, -7.0, 4.1), (1.7, -6.5, 5.0)], su)
        tgt = catmull([(0.0, 3.4, 4.3), (0.2, 3.5, 4.6), (0.6, 3.7, 5.0),
                       (0.9, 3.9, 5.4), (1.1, 4.0, 5.7)], su)
        set_camera(cam, loc, tgt, focus=(-1.0, 3.2, 5.5), lens=lerp(31, 35, su), fstop=5.0,
                   roll=0.014 * math.sin(su * math.pi * 1.3))

    update(1, 0.0)
    scene.frame_set(1)
    log("refinery built")
    return update


def ph_drift(t, m):
    return m["sp"] * 1.5 * math.sin(t * 0.35 + m["ph"])
