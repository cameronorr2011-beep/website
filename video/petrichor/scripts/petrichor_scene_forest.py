#!/usr/bin/env python3
"""Scene 04 - forest trail after the storm (mist, ferns, shafts of warm sun)."""
from __future__ import annotations

import math
import random
from pathlib import Path

import bpy
import numpy as np

import petrichor_lib as L

rad = math.radians
PI = math.pi


def A(*parts):
    return Path(L.ASSETS).joinpath(*parts)


def add_trunk(name, base, radius, height, mat, seed, lean=(0.0, 0.0), nth=20, nz=24):
    verts = []
    uvs = []
    for j in range(nz + 1):
        t = j / nz
        z = height * t
        for k in range(nth):
            th = 2 * PI * k / nth
            flare = math.exp(-z / max(0.28, radius * 1.8))
            r = radius * (1.0 - 0.55 * t) * (1.0 + 0.13 * math.sin(4 * th + seed) + 0.06 * math.sin(9 * th + seed * 2.0)
                                              + 0.50 * flare * (0.5 + 0.5 * math.sin(5 * th + seed * 1.7)))
            x = base[0] + lean[0] * (t ** 1.6) + r * math.cos(th)
            y = base[1] + lean[1] * (t ** 1.6) + r * math.sin(th)
            verts.append((x, y, base[2] - 0.25 + z))
            uvs.append((k / nth * 3.0 + seed * 0.37, z * 0.52))
    faces = []
    for j in range(nz):
        for k in range(nth):
            a = j * nth + k
            b = j * nth + (k + 1) % nth
            faces.append((a, b, b + nth, a + nth))
    return L.new_mesh_obj(name, verts, faces, mat=mat, smooth=True, uvs=uvs, edges=())


def build_forest(s, mode, args):
    L.setup_render(samples=72, exposure=0.22, gpu=L.RENDER_GPU)
    L.world_hdri(A("hdris", "misty_pines.hdr"), strength=0.78, rot_z=rad(-24), tint=(1.0, 0.94, 0.86))
    pz = -0.010

    def xc(y):
        return 0.24 * np.sin(y * 0.35) + 0.018 * y

    def raw(x, y):
        base = 0.052 + 0.034 * L.fbm_xy(x, y, seed=61, octaves=3, base=2.2) + 0.016 * L.fbm_xy(x, y, seed=62, octaves=2, base=8.0)
        # shallow worn trail down the middle
        base = base - 0.034 * np.exp(-((x - xc(y)) / 0.78) ** 2)
        base -= 0.098 * L.gauss2(x, y, 0.02, 1.05, 0.40, 0.52)
        base -= 0.095 * L.gauss2(x, y, -0.10, 2.95, 0.38, 0.58)
        base -= 0.098 * L.gauss2(x, y, 0.22, 4.80, 0.46, 0.66)
        base -= 0.095 * L.gauss2(x, y, -0.20, 7.60, 0.58, 0.90)
        base -= 0.090 * L.gauss2(x, y, 0.25, 11.0, 0.75, 1.1)
        return base

    xs = np.linspace(-7.0, 7.0, 140)
    tt = np.linspace(0.0, 1.0, 290)
    ys = -3.0 + 30.0 * (tt ** 1.45)
    trail = L.mat_pbr_ground("WetForestTrail", "mud_forest", scale=0.9, puddle_z=pz, soft=0.0012, wet=1.0,
                             darken=0.40, rough_mult=0.92, bump=0.80, bump_dist=0.045,
                             edge_noise=0.95, puddle_color=(0.008, 0.011, 0.010), puddle_rough=0.018,
                             tint=(0.88, 0.82, 0.72), mapping_scale=(0.62, 0.62, 1.0), rot_z=rad(18))
    L.make_ground("ForestFloor", xs, ys, raw, pz, trail)

    # ---------------------------------------------------------------- trunks
    bark = L.mat_pbr("PineBark", "pine_bark", scale=1.0, coord="UV", darken=0.56, rough_mult=0.95, bump=1.0,
                     bump_dist=0.07, wet=0.55, coat_rough=0.12, tint=(0.90, 0.72, 0.56), mapping_scale=(1.0, 1.0, 1.0),
                     add_noise_variation=0.16, normal_strength=1.4)
    bark2 = L.mat_pbr("PineBarkDark", "knotted_pine_bark", scale=1.0, coord="UV", darken=0.56, rough_mult=0.95, bump=1.0,
                      bump_dist=0.07, wet=0.55, coat_rough=0.12, tint=(0.86, 0.68, 0.52), mapping_scale=(1.0, 1.0, 1.0),
                      add_noise_variation=0.16, normal_strength=1.4)
    trunks = [
        ("TrunkL0", (-1.18, 0.72, 0.0), 0.29, 16.0, (0.25, 0.35), 1, bark),
        ("TrunkR0", (1.28, 2.25, 0.0), 0.25, 15.0, (-0.15, 0.20), 2, bark2),
        ("TrunkL1", (-1.78, 3.65, 0.0), 0.34, 17.0, (0.10, 0.55), 3, bark),
        ("TrunkR1", (1.95, 4.95, 0.0), 0.31, 17.0, (-0.25, 0.30), 4, bark2),
        ("TrunkL2", (-2.45, 7.10, 0.0), 0.38, 18.0, (0.22, 0.60), 5, bark),
        ("TrunkR2", (2.40, 8.30, 0.0), 0.34, 18.0, (-0.20, 0.50), 6, bark2),
        ("TrunkL3", (-1.70, 10.6, 0.0), 0.30, 17.0, (0.25, 0.40), 7, bark),
        ("TrunkR3", (1.90, 11.8, 0.0), 0.36, 18.0, (-0.30, 0.50), 8, bark2),
        ("TrunkL4", (-3.30, 5.40, 0.0), 0.30, 16.0, (0.10, 0.30), 9, bark2),
        ("TrunkR4", (3.65, 6.60, 0.0), 0.32, 16.0, (-0.10, 0.40), 10, bark),
        ("TrunkL5", (-3.10, 12.8, 0.0), 0.40, 19.0, (0.20, 0.60), 11, bark2),
        ("TrunkR5", (3.20, 15.5, 0.0), 0.36, 19.0, (-0.25, 0.50), 12, bark),
        ("TrunkL6", (-0.95, 14.2, 0.0), 0.24, 17.0, (0.10, 0.30), 13, bark),
        ("TrunkR6", (1.05, 16.2, 0.0), 0.29, 17.0, (-0.10, 0.30), 14, bark2),
        ("TrunkL7", (-4.80, 8.80, 0.0), 0.36, 18.0, (0.15, 0.40), 15, bark),
        ("TrunkR7", (5.00, 10.5, 0.0), 0.33, 18.0, (-0.15, 0.40), 16, bark2),
    ]
    for nm, base, rr, hh, lean, seed, mat in trunks:
        add_trunk(nm, base, rr, hh, mat, seed * 3.7, lean=lean, nth=20, nz=26)

    # a few broken side branches on the near trunks
    branch_mat = bark2
    for i, (pts, r0) in enumerate([
        ([(-1.32, 0.80, 2.55), (-1.75, 0.95, 2.95), (-2.10, 1.10, 3.05)], 0.055),
        ([(-1.26, 0.86, 3.35), (-0.85, 1.05, 3.70), (-0.55, 1.15, 3.78)], 0.048),
        ([(1.22, 2.28, 2.80), (1.60, 2.45, 3.15), (1.95, 2.55, 3.20)], 0.05),
    ]):
        L.add_tube(f"Branch_{i}", pts, r0, branch_mat, resolution=10, bevel_res=4, taper=[1.0, 0.6, 0.25])

    # ---------------------------------------------------------------- ferns, grass, dandelions, rocks, leaves
    rng = random.Random(404)
    ferns = []
    for i in range(42):
        side = -1 if i % 2 == 0 else 1
        yy = rng.uniform(0.25, 15.0)
        xx = xc(yy) + side * rng.uniform(0.82, 3.1)
        xx = max(-4.8, min(4.8, xx))
        if float(raw(xx, yy)) < pz + 0.006:
            continue
        zz = float(raw(xx, yy))
        ferns.append(((xx, yy, zz - 0.01), rng.uniform(0, 6.28), rng.uniform(0.55, 1.15)))
    fbase = L.import_gltf("fern_02/fern_02.gltf", loc=(0, 0, 0), height=0.52, name="FernBase", wet=0.72, coat_rough=0.04)
    L.duplicate_linked(fbase, ferns, name_prefix="TrailFern")
    bpy.data.objects.remove(fbase, do_unlink=True)

    grasses = []
    for i in range(26):
        side = -1 if i % 2 == 0 else 1
        yy = rng.uniform(0.2, 10.0)
        xx = xc(yy) + side * rng.uniform(0.62, 2.7)
        if float(raw(xx, yy)) < pz + 0.008:
            continue
        grasses.append(((xx, yy, float(raw(xx, yy)) - 0.005), rng.uniform(0, 6.28), rng.uniform(0.65, 1.25)))
    gbase = L.import_gltf("grass_medium_01/grass_medium_01.gltf", loc=(0, 0, 0), height=0.26, name="GrassBase", wet=0.65, coat_rough=0.045)
    L.duplicate_linked(gbase, grasses, name_prefix="TrailGrass")
    bpy.data.objects.remove(gbase, do_unlink=True)

    dand_places = []
    for i in range(10):
        side = -1 if i % 2 == 0 else 1
        yy = rng.uniform(0.5, 6.5)
        xx = xc(yy) + side * rng.uniform(0.72, 1.9)
        if float(raw(xx, yy)) < pz + 0.006:
            continue
        dand_places.append(((xx, yy, float(raw(xx, yy))), rng.uniform(0, 6.28), rng.uniform(0.75, 1.1)))
    dbase = L.import_gltf("dandelion_01/dandelion_01.gltf", loc=(0, 0, 0), height=0.27, name="DandelionBase", wet=0.6, coat_rough=0.05)
    L.duplicate_linked(dbase, dand_places, name_prefix="TrailDandelion")
    bpy.data.objects.remove(dbase, do_unlink=True)

    rock_places = []
    for i in range(9):
        side = -1 if i % 2 == 0 else 1
        yy = [1.55, 2.55, 4.1, 5.6, 6.3, 8.0, 3.3, 9.2, 0.9][i]
        xx = xc(yy) + side * [0.78, 0.68, 0.95, 0.82, 1.15, 0.85, 1.35, 1.25, 0.95][i]
        zz = float(raw(xx, yy)) - 0.03
        rock_places.append(((xx, yy, zz), rng.uniform(0, 6.28), rng.uniform(0.42, 0.72)))
    rbase = L.import_gltf("rock_moss_set_01/rock_moss_set_01.gltf", loc=(0, 0, 0), height=0.52, name="RockBase", wet=0.80, rough_mult=0.88, coat_rough=0.045)
    L.duplicate_linked(rbase, rock_places, name_prefix="MossRock")
    bpy.data.objects.remove(rbase, do_unlink=True)

    # wet fallen leaves scattered along the trail
    leaf_mats = [
        L.mat_leaf("FallenLeafOchre", base=(0.20, 0.085, 0.025), base2=(0.36, 0.19, 0.05), rough=0.24, coat=0.72, veins=0.9, translucency=0.04, bump=0.35),
        L.mat_leaf("FallenLeafRust", base=(0.17, 0.050, 0.020), base2=(0.30, 0.11, 0.035), rough=0.22, coat=0.75, veins=0.85, translucency=0.04, bump=0.35),
        L.mat_leaf("FallenLeafOlive", base=(0.08, 0.095, 0.025), base2=(0.16, 0.17, 0.045), rough=0.24, coat=0.70, veins=0.85, translucency=0.05, bump=0.35),
    ]
    for i in range(34):
        yy = rng.uniform(0.15, 6.5)
        xx = xc(yy) + rng.uniform(-0.85, 0.85)
        if float(raw(xx, yy)) < pz + 0.004:
            xx += 0.55
        L.make_leaf_sheet(f"FallenLeaf_{i}", rng.uniform(0.050, 0.085), rng.uniform(0.020, 0.034), leaf_mats[i % 3],
                          yaw=rng.uniform(0, 6.28), pitch=rng.uniform(0.03, 0.22), roll=rng.uniform(-0.35, 0.35),
                          loc=(xx, yy, float(raw(xx, yy)) + 0.006), curl=-0.04, waves=0.05, serration=0.005,
                          nu=7, nv=8, fold=0.10, seed=i)

    # ---------------------------------------------------------------- mist and light
    fog = L.mat_volume_scatter("ForestMist", density=0.0150, color=(0.78, 0.76, 0.70), anisotropy=0.60)
    L.add_volume_cube("ForestMistVol", (0.0, 11.5, 3.9), (19.0, 31.0, 8.8), fog)

    L.add_sun("ForestSun", (0.42, -0.64, -0.60), 4.6, (1.0, 0.62, 0.31), angle=0.035)
    L.add_spot("SunShaft", (-4.6, 8.6, 7.6), (0.35, 1.9, 0.35), 6200.0, (1.0, 0.68, 0.36), angle=rad(25), blend=0.60, radius=0.26)
    L.add_spot("SunShaft2", (-4.2, 6.2, 7.0), (0.9, 3.6, 0.2), 3200.0, (1.0, 0.68, 0.38), angle=rad(19), blend=0.65, radius=0.2)
    L.add_area("TrailFill", (-1.2, -1.0, 2.6), (0.1, 1.7, 0.45), 3.2, 30.0, (0.90, 0.72, 0.58))
    L.add_area("TrailWarmRim", (1.8, 5.2, 2.4), (-0.1, 1.2, 0.5), 1.6, 85.0, (1.0, 0.61, 0.31))

    # ---------------------------------------------------------------- water FX (light rain, puddles, drips)
    water = L.mat_water("ForestRainWater", emission=0.015)
    ripple_m = L.mat_ripple("ForestRippleWater")
    r_sites = L.find_low_sites(raw, pz, (-0.9, 0.9), (0.3, 6.4), 11, seed=451, min_sep=0.35, threshold=0.0005)
    s_sites = L.find_low_sites(raw, pz, (-0.9, 0.9), (0.25, 5.4), 11, seed=452, min_sep=0.28, threshold=0.0005)
    print(f"[forest] puddle sites r={len(r_sites)} s={len(s_sites)} ferns={len(ferns)} rocks={len(rock_places)}", flush=True)
    L.add_ripples("TrailRipples", r_sites, ripple_m, max_r=(0.10, 0.30), cycles=4, period=42, seed=453)
    L.add_splashes("TrailSplashes", s_sites, water, count_per_site=2, scale=(0.45, 0.9), seed=454)
    # leaf drips from above, sparse after the storm
    drip_sites = [(-0.72, 1.9, 0.55), (0.82, 2.7, 0.50), (-0.55, 4.2, 0.60), (0.70, 4.9, 0.55), (0.05, 3.5, 0.65)]
    L.add_splashes("DripSplashes", drip_sites, water, count_per_site=2, scale=(0.4, 0.75), seed=455, z_jitter=0.02)
    L.add_rain("ForestRain", (-1.35, 1.55), (-1.3, 6.8), 4.4, 0.0, count=115, speed=(5.2, 7.2),
               radius=(0.0022, 0.0038), aspect=(10.0, 15.0), wind=(0.12, 0.03), seed=456,
               mat=L.mat_water("ForestRainStreak", emission=0.022))

    L.add_camera((0.28, -1.68, 0.58), (0.0, 4.8, 0.96), lens=30.0, fstop=2.2,
                 pos1=(0.17, -0.72, 0.50), target1=(-0.02, 5.4, 0.92), focus=(0.05, 2.8, 0.36),
                 mid=((0.225, -1.20, 0.54), (-0.01, 5.1, 0.94), 80))
    return {"lens": 30, "puddle_sites": len(r_sites), "ferns": len(ferns), "rocks": len(rock_places)}
