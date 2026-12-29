"""Animated 3D shot: bright cream sunlit gallery with live spirulina culture columns.

Shot `lab` (4.30-11.77 s, 224 f). The camera arcs and dollies across a cream
stone bench, racks focus from the small left column to the tall main glass
column, then pushes in as the light warms. Helices turn, bubbles rise, dust
drifts and window light bands slide across the wall.
"""
from __future__ import annotations

import math
import random

import bpy
from a3d_common import *


def _culture_column(prefix, cx, cy, base_z, radius, height, mats, helix_mat, rng, n_helix=3):
    glass, liquid, gold, bubble = mats
    r = radius
    z0, z1 = base_z, base_z + height
    shell = add_cyl(prefix + "_glass", r, height, (cx, cy, (z0 + z1) / 2), glass, verts=64, end_fill="NOTHING")
    sol = shell.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.020
    sol.offset = 0.0
    add_cyl(prefix + "_liquid", r - 0.030, height - 0.14, (cx, cy, (z0 + z1) / 2), liquid, verts=48, end_fill="NGON")
    add_cyl(prefix + "_capB", r + 0.040, 0.085, (cx, cy, z0 + 0.035), gold, verts=64, bevel=0.020)
    add_cyl(prefix + "_capT", r + 0.040, 0.060, (cx, cy, z1 - 0.012), gold, verts=64, bevel=0.016)
    add_torus(prefix + "_ring", r + 0.040, 0.012, (cx, cy, z0 + 0.082), gold, major_segs=64, minor_segs=8)
    grp = empty(prefix + "_helixgrp", (cx, cy, (z0 + z1) / 2 + 0.02))
    hel = []
    for i in range(n_helix):
        ang = i * 2 * math.pi / n_helix + rng.uniform(-0.35, 0.35)
        rr = rng.uniform(0.03, 0.07)
        ob = add_helix(f"{prefix}_helix{i}", (rr * math.cos(ang), rr * math.sin(ang), rng.uniform(-0.16, 0.16)),
                       rng.uniform(0.105, 0.150) * r / 0.47, rng.uniform(0.70, 0.84) * height,
                       rng.uniform(5.4, 7.2), rng.uniform(0.031, 0.044) * r / 0.47, helix_mat,
                       rot=(math.radians(rng.uniform(-11, 11)), math.radians(rng.uniform(-11, 11)),
                            math.radians(rng.uniform(0, 360))),
                       phase=rng.uniform(0, 6.28), taper=0.65, wobble=0.012, n=140, parent=grp, bevel_res=3)
        hel.append((ob, tuple(ob.location), tuple(ob.rotation_euler), rng.uniform(0, 6.28)))
    # embedded glowing specks
    speck = emission_mat(prefix + "_speck", (1.0, 0.72, 0.32), 3.0)
    for i in range(10):
        a = rng.uniform(0, 6.28); rr = rng.uniform(0.02, r * 0.72)
        ob = add_sphere(f"{prefix}_spark{i}", rng.uniform(0.003, 0.007),
                        (cx + rr * math.cos(a), cy + rr * math.sin(a), rng.uniform(z0 + 0.15, z1 - 0.15)),
                        speck, segs=8, rings=6)
        ob.visible_shadow = False
    return grp, hel


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=1.1, strength=0.18, size=7)
    scene.view_settings.exposure = -0.40
    make_world(scene, color=(0.69, 0.61, 0.45), strength=0.52)

    # cream gallery: curved wall, polished stone floor, long bench
    plaster = principled("CreamPlaster", (0.68, 0.61, 0.46, 1), rough=0.78, metal=0.0,
                         **{"Specular IOR Level": 0.30})
    floor_m = noise_mat("CreamStone", (0.60, 0.55, 0.43), (0.78, 0.73, 0.60), scale=0.9, rough=0.20,
                        bump=0.05, detail=3.0, coat=0.55, bump_dist=0.012)
    bench_m = noise_mat("BenchStone", (0.64, 0.58, 0.46), (0.84, 0.79, 0.65), scale=3.2, rough=0.30,
                        bump=0.10, detail=4.0, coat=0.35, bump_dist=0.012)
    add_cyclorama("Gallery", plaster, wall_y=6.5, height=9.5, width=28.0, floor_y=-8.0, curve=2.2)
    add_plane("PolishedFloor", 28, 18, (0, -3.0, 0.012), floor_m)
    seam_m = principled("Seam", (0.54, 0.50, 0.40, 1), rough=0.85, metal=0.0)
    for x in (-4.6, -2.3, 0.0, 2.3, 4.6):
        add_cube(f"WallSeam{x}", (0.016, 0.02, 6.0), (x, 6.48, 3.0), seam_m)

    gold = principled("BrushedGold", (0.80, 0.58, 0.24, 1), rough=0.22, metal=1.0,
                      **{"Coat Weight": 0.3, "Coat Roughness": 0.10})
    bench = add_cube("Bench", (4.9, 0.95, 0.34), (0.35, 0.42, 0.17), bench_m, bevel=0.045, segs=3)
    add_cube("BenchGoldLine", (4.92, 0.012, 0.018), (0.35, -0.062, 0.118), gold)

    glass = principled("LabGlass", (0.80, 0.96, 0.87, 1), rough=0.012, metal=0.0,
                       **{"Transmission Weight": 1.0, "IOR": 1.16, "Coat Weight": 0.5, "Coat Roughness": 0.015})
    liquid = principled("CultureLiquid", (0.020, 0.34, 0.130, 1), rough=0.05, metal=0.0,
                        **{"Transmission Weight": 0.93, "IOR": 1.12, "Coat Weight": 0.20,
                           "Coat Roughness": 0.04, "Emission Color": (0.020, 0.30, 0.115, 1),
                           "Emission Strength": 0.16, "Specular IOR Level": 0.6})
    helix_b = principled("HelixJade", (0.006, 0.21, 0.072, 1), rough=0.15, metal=0.0,
                         **{"Coat Weight": 1.0, "Coat Roughness": 0.03, "Sheen Weight": 0.4,
                            "Emission Color": (0.012, 0.26, 0.085, 1), "Emission Strength": 0.50,
                            "Specular IOR Level": 0.85})
    bubble = bubble_mat("Bubble")
    mats = (glass, liquid, gold, bubble)

    rng = random.Random(53)
    cols = [
        ("Main", 0.62, 0.28, 0.34, 0.47, 2.26, 3),
        ("Left", -1.18, 0.48, 0.34, 0.285, 1.55, 2),
        ("Right", 2.02, 0.60, 0.34, 0.315, 1.72, 2),
    ]
    groups = []
    for name, cx, cy, bz, r, h, nh in cols:
        grp, hel = _culture_column(name, cx, cy, bz, r, h, mats, helix_b, rng, n_helix=nh)
        groups.append((name, cx, cy, bz, r, h, grp, hel))

    # bubbles rising through all three columns
    bub = Cloud("Bubbles", 66, bubble, seed=7, subdiv=2, kind="ico")
    bdata = []
    brng = random.Random(77)
    for i in range(66):
        name, cx, cy, bz, r, h, *_ = cols[i % 3] if i >= 46 else cols[0]
        if i < 46:
            name, cx, cy, bz, r, h, *_ = cols[0]
        z0, z1 = bz + 0.08, bz + h - 0.08
        bdata.append(dict(cx=cx, cy=cy, z0=z0, z1=z1, a=brng.uniform(0, 6.28),
                          rad=brng.uniform(0.0, r * 0.72), r=brng.uniform(0.010, 0.033) * (1.3 if i % 8 == 0 else 1.0),
                          vz=brng.uniform(0.10, 0.22) * (1.0 if name == "Main" else 0.8),
                          ph=brng.uniform(0, 6.28), sw=brng.uniform(0.6, 1.4), z=brng.uniform(z0, z1)))
        bub.objs[i].visible_shadow = False

    # floating gold + lime dust
    dust_m = emission_mat("DustGold", (1.0, 0.74, 0.36), 2.0)
    lime_m = emission_mat("DustLime", (0.58, 1.0, 0.42), 1.8)
    dust = Cloud("Dust", 64, dust_m, seed=12, subdiv=1, kind="ico")
    lime_mesh = ico_mesh("DustLimeMesh", lime_m, 1)
    ddata = []
    drng = random.Random(81)
    for i in range(64):
        if i % 5 == 0:
            dust.objs[i].data = lime_mesh
        dust.objs[i].visible_shadow = False
        ddata.append((drng.uniform(-2.6, 2.8), drng.uniform(-1.4, 2.4), drng.uniform(0.35, 3.2),
                      drng.uniform(0.004, 0.010), drng.uniform(0, 6.28), drng.uniform(0.5, 1.4)))

    # window light bars on the wall + directional sun
    strips = []
    for i, x in enumerate((-3.3, -1.95, -0.6, 0.75, 2.1, 3.45)):
        st = add_area(f"WindowStrip{i}", (x + 2.2, 2.4 - i * 0.12, 4.3), (x, 6.46, 2.7), 135.0,
                      (1.0, 0.80, 0.50), size=0.48, size_y=3.4)
        strips.append((st, x))
    sun = add_sun("Sun", (3.6, -4.0, 5.4), 2.0, (1.0, 0.80, 0.54), angle_deg=5.0)
    key = add_area("Key", (-2.6, -4.2, 4.4), (0.2, 0.2, 1.35), 210.0, (1.0, 0.92, 0.78), size=4.5)
    rim = add_area("LimeRim", (1.5, 3.1, 2.9), (0.62, 0.28, 1.5), 420.0, (0.50, 1.0, 0.42), size=1.8)
    goldk = add_area("GoldKick", (-2.8, 1.4, 2.3), (-1.18, 0.48, 1.2), 150.0, (1.0, 0.72, 0.40), size=1.3)
    fill = add_area("Fill", (3.8, -3.6, 2.0), (0.4, 0.0, 1.4), 55.0, (0.86, 0.94, 1.0), size=3.2)

    cam = make_camera(scene, lens=48, fstop=2.8, focus=5.5)
    cam.data.dof.aperture_blades = 0
    scene.frame_start, scene.frame_end = 1, SHOTS["lab"]

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["lab"] - 1))
        for k, (name, cx, cy, bz, r, h, grp, hel) in enumerate(groups):
            grp.rotation_euler = (0.05 * math.sin(t * 0.4 + k), 0.04 * math.cos(t * 0.33 + k),
                                  t * (0.52 if k == 0 else -0.6 if k == 1 else 0.45) + k * 1.1)
            for ob, bl, br, ph in hel:
                ob.location = (bl[0] + 0.026 * math.sin(t * 0.9 + ph), bl[1] + 0.024 * math.cos(t * 0.75 + ph),
                               bl[2] + 0.045 * math.sin(t * 0.55 + ph * 1.4))
        for i, d in enumerate(bdata):
            span = d["z1"] - d["z0"]
            z = d["z0"] + ((d["z"] - d["z0"] + d["vz"] * t) % span)
            ang = d["a"] + 0.30 * t * d["sw"]
            bub.set(i, (d["cx"] + d["rad"] * math.cos(ang), d["cy"] + d["rad"] * math.sin(ang), z),
                    d["r"] * (1.0 + 0.10 * math.sin(t * 3.0 + d["ph"])))
        for i, (x, y, z, r, ph, sf) in enumerate(ddata):
            dust.set(i, (x + 0.14 * math.sin(t * 0.3 * sf + ph), y + 0.10 * math.cos(t * 0.24 * sf + ph),
                         z + 0.10 * math.sin(t * 0.22 * sf + ph * 1.7)), r)
        for i, (st, x) in enumerate(strips):
            st.location.x = x + 2.2 + 0.16 * math.sin(t * 0.5 + i * 0.7)
            st.location.y = 2.4 - i * 0.12 + 0.14 * math.cos(t * 0.42 + i * 0.6)
        # light warms on LIGHT (local 4.80 s) and GROWS (local 6.64 s)
        lit = smooth((t - 4.65) / 1.6)
        rim.data.energy = 340.0 + 210.0 * lit
        key.data.energy = 195.0 + 55.0 * lit
        sun.data.energy = 1.8 + 0.7 * lit
        liquid.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.13 + 0.10 * lit

        # camera arc: left small column -> main column, rack focus, then push in
        if t < 4.35:
            v = smooth(t / 4.35)
            loc = catmull([(-1.85, -6.05, 1.60), (-0.95, -6.35, 1.56), (0.15, -6.35, 1.60), (0.65, -6.05, 1.64)], v)
            tgt = catmull([(-0.70, 0.25, 1.28), (-0.25, 0.22, 1.38), (0.34, 0.22, 1.48), (0.52, 0.24, 1.50)], v)
            f_left = 1.0 - smooth((t - 2.1) / 1.6)
            focus = vlerp((0.62, 0.10, 1.50), (-1.18, 0.40, 1.20), f_left)
            set_camera(cam, loc, tgt, focus=focus, lens=lerp(50, 48, v), fstop=2.6, roll=0.012 * math.sin(t * 0.7))
        else:
            v = smooth((t - 4.35) / (7.43 - 4.35))
            loc = catmull([(0.65, -6.05, 1.64), (0.88, -5.80, 1.66), (0.95, -5.45, 1.68), (0.82, -5.15, 1.66)], v)
            tgt = catmull([(0.52, 0.24, 1.50), (0.56, 0.24, 1.53), (0.58, 0.24, 1.58), (0.56, 0.24, 1.60)], v)
            focus = vlerp((0.62, 0.08, 1.62), (0.62, 0.02, 1.76), smooth((t - 5.5) / 1.8))
            set_camera(cam, loc, tgt, focus=focus, lens=lerp(48, 51, v), fstop=2.4, roll=0.016 * math.sin(t * 0.8 + 0.5))
        hit = max(math.exp(-max(0.0, t - 4.80) * 4.5) if t >= 4.80 else 0.0,
                  math.exp(-max(0.0, t - 6.64) * 4.5) if t >= 6.64 else 0.0)
        rim.data.energy *= 1.0 + 0.5 * hit
        cam.location.z += 0.012 * hit * math.sin(t * 36)

    update(1, 0.0)
    scene.frame_set(1)
    log("lab built")
    return update
