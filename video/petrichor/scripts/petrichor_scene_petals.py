#!/usr/bin/env python3
"""Scene 06 - water beads on peony petals and leaves (macro, warm bokeh)."""
from __future__ import annotations

import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import petrichor_lib as L

rad = math.radians
PI = math.pi


def A(*parts):
    return Path(L.ASSETS).joinpath(*parts)


def _lerp(a, b, t):
    return a + (b - a) * t


def _petal(tag, center, radius, length, width, phi, az, z0, cup, ruffle, droop, seed, mat, nu=27, nv=31, curl_in=0.0):
    """One cupped, softly frilled peony petal (smooth face, ruffle only near the rim).
    curl_in bends inner petals inward over the centre so the bloom closes into a soft dome. Returns (object, sample_fn)."""
    rng = random.Random(seed)
    ph1, ph2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    ca, sa = math.cos(az), math.sin(az)
    cx, cy, cz = center

    def fn(u, v, with_normal=False):
        # peony petal: broad, rounded tip (no pointed leaf tip) with softly rounded tip corners
        shape = max(0.0, math.sin(PI * (0.070 + 0.720 * v))) ** 0.50
        tip_round = 1.0 - 0.52 * (abs(u) ** 2.4) * (v ** 5.0)
        ew = u * u                       # rim weight: the face stays smooth, only the margin frills
        lx = u * width * shape * tip_round * (1.0 + 0.05 * ew * math.sin(v * 21.0 + ph2))
        radial = 0.004 + length * math.sin(phi) * (v ** 0.92)
        dz = length * math.cos(phi) * (v ** 1.06)
        dz += cup * width * (u * u) * (v ** 0.75) * 0.90
        radial += 0.24 * cup * width * u * u * v
        dz += ruffle * width * ew * math.sin(u * 4.4 + ph1) * (v ** 1.7)
        dz += 0.22 * ruffle * width * ew * math.sin(u * 9.4 + ph2) * (v ** 2.0)
        radial += 0.16 * ruffle * width * ew * math.sin(u * 3.8 + ph1) * (v ** 1.5)
        dz += 0.045 * length * math.sin(v * 3.1 + ph1) * ew * v
        dz -= droop * length * (v ** 2.2)
        radial -= curl_in * length * (v ** 2.3)
        x = cx + ca * radial - sa * lx
        y = cy + sa * radial + ca * lx
        z = cz + z0 + dz
        if not with_normal:
            return (x, y, z)
        e = 1e-3
        p0 = Vector(fn(u - e, v)); p1 = Vector(fn(u + e, v))
        p2 = Vector(fn(u, v - e)); p3 = Vector(fn(u, v + e))
        n = (p1 - p0).cross(p3 - p2)
        if n.length < 1e-9:
            n = Vector((0, 0, 1))
        n.normalize()
        if n.z < 0:
            n = -n
        return Vector((x, y, z)), n

    us = np.linspace(-1.0, 1.0, nu)
    vs = np.linspace(0.0, 1.0, nv)
    verts = []
    uvs = []
    for v in vs:
        for u in us:
            verts.append(fn(float(u), float(v)))
            uvs.append(((u + 1.0) * 0.5, v))
    faces = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i
            faces.append((a, a + 1, a + nu + 1, a + nu))
    obj = L.new_mesh_obj(tag, verts, faces, mat=mat, smooth=True, uvs=uvs)
    return obj, fn


def _smear(surf, r):
    n = r.random()
    if n < 0.45:
        return (-65.0, -15.0, -62.0, -8.0, 10.0)
    if n < 0.82:
        return (-18.0, 42.0, -40.0, 35.0, 6.0)
    return (38.0, 86.0, 5.0, 58.0, 2.5)


def add_peony(tag, center, radius, mats, seed=1, layers=6, petals_outer=8, bud=False, bead_count=60,
              bead_r=(0.0020, 0.0048), bead_mesh=None, bead_mat=None, stamens=True):
    """Build a layered peony bloom from individual petal meshes + stamens + beads."""
    rng = random.Random(seed)
    cx, cy, cz = center
    surf = []
    for l in range(layers):
        frac = l / max(1, layers - 1)
        n = max(3, int(round(petals_outer * (1.0 - 0.40 * frac))))
        phi0 = _lerp(rad(86.0), rad(40.0), frac ** 0.85)
        if bud:
            phi0 *= 0.62
        length0 = radius * (1.0 - 0.48 * frac) * (0.80 if bud else 1.0)
        width_f = _lerp(0.80, 0.62, frac)
        cup = _lerp(0.40, 0.58, frac)
        ruffle = _lerp(0.18, 0.12, frac)
        droop = _lerp(0.30, 0.0, frac) if not bud else 0.0
        curl_in = _lerp(0.05, 0.62, frac ** 0.8) if not bud else _lerp(0.05, 0.20, frac)
        base_az = l * 2.399 + rng.uniform(0, 6.28)
        for k in range(n):
            az = base_az + 2 * PI * k / n + rng.uniform(-0.16, 0.16)
            phi = phi0 + rng.uniform(-0.10, 0.10)
            length = length0 * rng.uniform(0.88, 1.08)
            width = length * width_f * rng.uniform(0.9, 1.1)
            z0 = radius * (0.015 + 0.085 * frac) + rng.uniform(-0.002, 0.002)
            mi = min(len(mats) - 1, int(frac * len(mats) + rng.uniform(-0.35, 0.35)))
            mi = max(0, mi)
            obj, fn = _petal(f"{tag}_P{l}_{k}", center, radius, length, width, phi, az, z0, cup, ruffle, droop,
                             seed * 131 + l * 17 + k, mats[mi], curl_in=curl_in)
            for _ in range(9):
                u = rng.uniform(-0.74, 0.74)
                v = rng.uniform(0.22, 0.93)
                p, nrm = fn(u, v, with_normal=True)
                surf.append((p, nrm))
    if stamens and not bud:
        gold = L.mat_principled(tag + "Anther", color=(0.80, 0.50, 0.07), rough=0.45, coat=0.4)
        fil = L.mat_principled(tag + "Filament", color=(0.42, 0.42, 0.10), rough=0.5, coat=0.3)
        for k in range(30):
            th = rng.uniform(0, 6.28); rr = radius * rng.uniform(0.03, 0.17)
            tip = (cx + rr * math.cos(th), cy + rr * math.sin(th), cz + radius * rng.uniform(0.20, 0.36))
            base = (cx + rr * 0.25 * math.cos(th), cy + rr * 0.25 * math.sin(th), cz + radius * 0.10)
            L.add_tube(f"{tag}_Stamen{k}", [base, ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2, tip[2] - radius * 0.06), tip],
                       0.00055, fil, resolution=5, bevel_res=1, taper=[1.0, 0.8, 0.55])
            L.add_ico(f"{tag}_Anther{k}", tip, 0.0017, gold, subdiv=1)
    # beads, greedily spaced, sitting on top-facing petal surfaces
    beads = []
    if bead_mesh is not None and bead_mat is not None:
        cand = [(p, nrm) for (p, nrm) in surf if nrm.z > 0.12]
        rng.shuffle(cand)
        for p, nrm in cand:
            if len(beads) >= bead_count:
                break
            r = rng.uniform(*bead_r)
            ok = True
            for bp, br in beads:
                if (bp - p).length < (br + r) * 1.20:
                    ok = False
                    break
            if not ok:
                continue
            beads.append((p, r))
            rr = rng.uniform(0.78, 1.0)
            ob = bpy.data.objects.new(f"{tag}_Bead{len(beads)}", bead_mesh)
            bpy.context.collection.objects.link(ob)
            ob.location = p + nrm * (r * 0.18)
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = nrm.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), rng.uniform(0, 6.28))
            ob.scale = (r, r, r * rr * 0.72)
    return surf, beads


def build_petals(s, mode, args):
    L.setup_render(samples=88, exposure=0.20, gpu=L.RENDER_GPU)
    L.world_hdri(A("hdris", "rosendal_park_sunset_puresky.hdr"), strength=0.26, rot_z=rad(-135))
    TF = L.RENDER_FRAMES
    rng = random.Random(606)

    # ---------------------------------------------------------------- wet dark table + puddles
    table_m = L.mat_pbr("WetDarkTable", "dark_wood", scale=1.0, darken=0.32, rough_mult=0.56, bump=0.40, bump_dist=0.008,
                        wet=1.0, tint=(0.74, 0.58, 0.44), mapping_scale=(1.7, 1.7, 1.7), add_noise_variation=0.12)
    L.add_plane("PetalTable", 1.5, 1.7, (0.0, 0.35, 0.0), mat=table_m)

    # ---------------------------------------------------------------- petal materials + bead mesh
    mats_rose = [
        L.mat_petal("PetalRoseOuter", c_base=(0.84, 0.50, 0.53), c_edge=(0.93, 0.66, 0.68), c_tip=(0.90, 0.42, 0.50)),
        L.mat_petal("PetalRoseMid", c_base=(0.80, 0.36, 0.44), c_edge=(0.89, 0.52, 0.57), c_tip=(0.72, 0.20, 0.32)),
        L.mat_petal("PetalRoseDeep", c_base=(0.64, 0.16, 0.27), c_edge=(0.80, 0.32, 0.40), c_tip=(0.50, 0.10, 0.20)),
    ]
    mats_blush = [
        L.mat_petal("PetalBlushOuter", c_base=(0.90, 0.68, 0.64), c_edge=(0.95, 0.78, 0.74), c_tip=(0.90, 0.54, 0.54)),
        L.mat_petal("PetalBlushMid", c_base=(0.84, 0.52, 0.55), c_edge=(0.92, 0.64, 0.65), c_tip=(0.76, 0.36, 0.44)),
        L.mat_petal("PetalBlushDeep", c_base=(0.70, 0.28, 0.36), c_edge=(0.83, 0.42, 0.48), c_tip=(0.56, 0.17, 0.28)),
    ]
    mats_peach = [
        L.mat_petal("PetalPeachOuter", c_base=(0.92, 0.72, 0.58), c_edge=(0.96, 0.82, 0.72), c_tip=(0.90, 0.58, 0.46)),
        L.mat_petal("PetalPeachMid", c_base=(0.86, 0.52, 0.42), c_edge=(0.92, 0.68, 0.58), c_tip=(0.74, 0.34, 0.30)),
    ]
    water_bead = L.mat_water("PetalBeadWater", rough=0.008, emission=0.015)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for f in bm.faces:
        f.smooth = True
    bead_mesh = bpy.data.meshes.new("PetalBeadMesh")
    bm.to_mesh(bead_mesh); bm.free()
    bead_mesh.materials.append(water_bead)

    # ---------------------------------------------------------------- three peonies
    main_c = (0.005, 0.060, 0.074)
    surf_main, beads_main = add_peony("RoseMain", main_c, 0.068, mats_rose, seed=611, layers=7, petals_outer=11,
                                      bead_count=64, bead_r=(0.0021, 0.0048), bead_mesh=bead_mesh, bead_mat=water_bead)
    surf_rose2, beads_rose2 = add_peony("RoseBack", (-0.082, 0.225, 0.070), 0.052, mats_rose, seed=622, layers=6, petals_outer=9,
                                        bead_count=34, bead_r=(0.0017, 0.0038), bead_mesh=bead_mesh, bead_mat=water_bead)
    surf_bud, beads_bud = add_peony("PeachBud", (0.086, 0.275, 0.072), 0.040, mats_peach, seed=633, layers=5, petals_outer=7,
                                    bud=True, bead_count=18, bead_r=(0.0014, 0.0030), bead_mesh=bead_mesh, bead_mat=water_bead)
    print(f"[petals] beads main={len(beads_main)} back={len(beads_rose2)} bud={len(beads_bud)}", flush=True)

    # ---------------------------------------------------------------- stems + sepals
    stem_m = L.mat_leaf("PeonyStem", base=(0.055, 0.105, 0.025), base2=(0.13, 0.20, 0.045), rough=0.28, coat=0.65, veins=0.2, bump=0.25)
    sep_m = L.mat_leaf("PeonySepal", base=(0.045, 0.10, 0.025), base2=(0.10, 0.18, 0.04), rough=0.25, coat=0.68, veins=0.8, bump=0.3)
    for tag, c, hr in (("Main", main_c, 0.068), ("Back", (-0.082, 0.225, 0.070), 0.052), ("Bud", (0.086, 0.275, 0.072), 0.040)):
        for k in range(5):
            az = k * 1.256 + (0.4 if tag == "Main" else 0.0)
            L.make_leaf_sheet(f"Sepal{tag}_{k}", hr * 0.80, hr * 0.30, sep_m, yaw=az, pitch=rad(28), loc=(c[0], c[1], c[2] - hr * 0.02),
                              curl=0.30, waves=0.08, serration=0.0, nu=7, nv=9, fold=0.22, seed=k)
    L.add_tube("MainStem", [(0.005, 0.075, 0.070), (0.010, 0.17, 0.035), (0.060, 0.30, 0.035), (0.150, 0.47, 0.008)],
               0.0052, stem_m, resolution=10, bevel_res=3, taper=[1.0, 0.95, 0.85, 0.7])
    L.add_tube("BackStem", [(-0.082, 0.235, 0.068), (-0.105, 0.34, 0.030), (-0.155, 0.46, 0.030), (-0.225, 0.58, 0.008)],
               0.0045, stem_m, resolution=10, bevel_res=3, taper=[1.0, 0.95, 0.85, 0.7])
    L.add_tube("BudStem", [(0.086, 0.285, 0.070), (0.110, 0.38, 0.028), (0.170, 0.49, 0.028), (0.240, 0.62, 0.008)],
               0.0040, stem_m, resolution=10, bevel_res=3, taper=[1.0, 0.95, 0.85, 0.7])

    # ---------------------------------------------------------------- rose leaves + beads on them
    leaf_m = L.mat_leaf("WetRoseLeaf", base=(0.024, 0.075, 0.020), base2=(0.065, 0.145, 0.038),
                        rough=0.30, coat=0.45, veins=1.0, translucency=0.08, bump=0.32)
    leaf_dark = L.mat_leaf("WetRoseLeafDark", base=(0.014, 0.042, 0.014), base2=(0.038, 0.085, 0.026),
                           rough=0.32, coat=0.42, veins=0.9, translucency=0.05, bump=0.34)
    leaves = []
    leaf_specs = [
        # (base loc, length, width, yaw, pitch, roll, curl, serr, mat, seed)
        ((0.055, 0.055, 0.036), 0.104, 0.044, rad(-58), rad(7), 0.10, -0.08, 0.060, leaf_m, 1),
        ((-0.045, 0.075, 0.030), 0.108, 0.046, rad(-122), rad(10), -0.10, -0.06, 0.060, leaf_m, 2),
        ((0.030, 0.115, 0.022), 0.092, 0.039, rad(-28), rad(3), 0.16, -0.05, 0.055, leaf_m, 3),
        ((-0.020, 0.140, 0.020), 0.086, 0.036, rad(-162), rad(2), 0.12, 0.02, 0.050, leaf_dark, 4),
        ((0.095, 0.180, 0.022), 0.098, 0.040, rad(18), rad(6), -0.14, -0.04, 0.055, leaf_m, 5),
        ((0.115, 0.325, 0.032), 0.082, 0.033, rad(38), rad(16), 0.12, 0.10, 0.050, leaf_dark, 6),
        ((-0.125, 0.135, 0.030), 0.080, 0.032, rad(-148), rad(18), -0.12, 0.12, 0.050, leaf_dark, 7),
        ((-0.185, 0.395, 0.030), 0.074, 0.030, rad(-140), rad(20), 0.10, 0.10, 0.050, leaf_dark, 8),
    ]
    for i, (bl, ln, wd, yaw, pit, roll, curl, serr, mat, seed) in enumerate(leaf_specs):
        o = L.make_leaf_sheet(f"RoseLeaf_{i}", ln, wd, mat, yaw=yaw, pitch=pit, roll=roll, loc=bl, curl=curl, waves=0.10,
                              serration=serr, nu=13, nv=17, fold=0.30, seed=seed)
        leaves.append(o)
    bpy.context.view_layer.update()
    n_leaf_beads = 0
    placed = []
    for o in leaves:
        me = o.data
        mw = o.matrix_world
        nmat = mw.to_3x3()
        cand = []
        for v in me.vertices:
            p = mw @ v.co
            nrm = (nmat @ v.normal).normalized()
            if nrm.z > 0.15:
                cand.append((p, nrm))
        rng.shuffle(cand)
        for p, nrm in cand[:150]:
            if n_leaf_beads >= 44:
                break
            r = rng.uniform(0.0018, 0.0046)
            if any((p - q).length < (r + rq) * 1.2 for q, rq in placed):
                continue
            if any((p - bp).length < (r + br) * 1.2 for bp, br in beads_main + beads_rose2 + beads_bud):
                continue
            placed.append((p, r))
            ob = bpy.data.objects.new(f"LeafBead_{n_leaf_beads}", bead_mesh)
            bpy.context.collection.objects.link(ob)
            ob.location = p + nrm * (r * 0.2)
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = nrm.to_track_quat("Z", "Y")
            ob.scale = (r, r, r * 0.72)
            n_leaf_beads += 1
    print(f"[petals] leaf beads={n_leaf_beads}", flush=True)

    # fallen petals on the table
    for i, (px, py, yaw, matidx) in enumerate([(-0.13, 0.03, 0.7, 0), (0.155, 0.04, 2.5, 0), (0.035, -0.045, 1.6, 0),
                                                (-0.045, 0.18, 4.0, 1), (0.185, 0.235, 5.2, 0)]):
        obj, fn = _petal(f"FallenPetal_{i}", (px, py, 0.0025 + i * 0.0005), 0.020, 0.044, 0.036, rad(86), yaw,
                         0.0, 0.12, 0.10, 0.03, 700 + i, mats_blush[matidx + 1] if i % 2 else mats_rose[matidx], nu=23, nv=27)

    # ---------------------------------------------------------------- dark garden backdrop + bokeh
    bg_m = L.mat_principled("MacroBackdrop", color=(0.010, 0.022, 0.012), rough=1.0)
    L.add_plane("MacroBackdrop", 3.0, 2.4, (0.0, 1.55, 0.30), rot=(rad(90), 0, 0), mat=bg_m)
    for i, (bx, by, yaw, ln) in enumerate([(-0.20, 1.18, 0.4, 0.19), (0.19, 1.24, -0.5, 0.20), (0.0, 1.36, 0.1, 0.21),
                                           (-0.33, 1.38, 0.8, 0.18), (0.34, 1.42, -0.8, 0.19), (0.10, 1.46, 2.6, 0.17)]):
        L.make_leaf_sheet(f"BackLeaf_{i}", ln, ln * 0.42, leaf_dark, yaw=yaw, pitch=rad(48), roll=0.1, loc=(bx, by, 0.01),
                          curl=0.25, waves=0.12, serration=0.04, nu=9, nv=11, fold=0.3, seed=800 + i)
    bokeh_mats = [L.mat_emission("BokehWarm", (1.0, 0.58, 0.28), 70.0), L.mat_emission("BokehGold", (1.0, 0.72, 0.40), 52.0),
                  L.mat_emission("BokehPale", (0.95, 0.86, 0.72), 36.0)]
    for i in range(16):
        bx = rng.uniform(-0.22, 0.22); by = rng.uniform(0.80, 1.30); bz = rng.uniform(0.14, 0.40)
        br = rng.uniform(0.0013, 0.0026)
        L.add_uv_sphere(f"Bokeh_{i}", (bx, by, bz), (br, br, br), bokeh_mats[i % 3], segments=12, rings=8)

    # ---------------------------------------------------------------- lights
    L.add_spot("PetalKey", (-0.34, 0.44, 0.55), (0.005, 0.065, 0.115), 30.0, (1.0, 0.74, 0.48), angle=rad(34), blend=0.65, radius=0.028)
    L.add_area("PetalRim", (0.32, 0.34, 0.31), (0.005, 0.07, 0.115), 0.28, 9.0, (1.0, 0.60, 0.48))
    L.add_area("PetalFill", (-0.26, -0.32, 0.36), (0.005, 0.07, 0.11), 0.48, 4.2, (0.72, 0.82, 1.0))
    L.add_area("PetalBackGlow", (0.02, 0.62, 0.42), (0.0, 0.20, 0.12), 0.5, 12.0, (1.0, 0.62, 0.34))
    L.add_point("FlowerFill", (0.030, -0.045, 0.255), 1.5, (1.0, 0.70, 0.60), radius=0.06)

    # ---------------------------------------------------------------- rain, splash crowns on petals
    surf_splash = [(p.x, p.y, p.z) for (p, n) in surf_main if 0.022 < p.x < 0.060 and 0.0 < p.y < 0.075 and p.z > 0.096 and p.z < 0.125]
    splash_sites = surf_splash[:4]
    print(f"[petals] splash sites={len(splash_sites)}", flush=True)
    water = L.mat_water("MacroRainWater", emission=0.06)
    if splash_sites:
        L.add_splashes("PetalSplashes", splash_sites, water, count_per_site=1, scale=(0.10, 0.20), seed=911, z_jitter=0.0)
    L.add_rain("MacroRain", (-0.11, 0.13), (-0.16, 0.30), 0.52, 0.12, count=16, speed=(1.7, 2.5),
               radius=(0.00042, 0.00085), aspect=(6.0, 9.0), wind=(0.035, 0.012), seed=912,
               mat=L.mat_water("MacroRainStreak", emission=0.05))

    L.add_camera((0.015, -0.545, 0.270), (0.006, 0.085, 0.108), lens=55.0, fstop=2.8,
                 pos1=(0.002, -0.487, 0.254), target1=(0.006, 0.085, 0.106), focus=(0.005, 0.08, 0.115),
                 mid=((0.008, -0.516, 0.262), (0.006, 0.085, 0.107), 80))
    return {"lens": 55, "beads_main": len(beads_main), "beads_back": len(beads_rose2), "beads_bud": len(beads_bud),
            "leaf_beads": n_leaf_beads, "splash_sites": len(splash_sites)}
