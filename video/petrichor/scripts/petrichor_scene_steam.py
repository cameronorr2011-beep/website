#!/usr/bin/env python3
"""Scene 07 - steam rising off sunlit wet pavement (after the rain, golden light)."""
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


def build_steam(s, mode, args):
    L.setup_render(samples=84, exposure=-0.06, gpu=L.RENDER_GPU)
    L.world_hdri(A("hdris", "belfast_sunset_puresky.hdr"), strength=0.50, rot_z=rad(-136))
    pz = -0.011

    def raw(x, y):
        base = 0.012 * L.fbm_xy(x, y, seed=71, octaves=3, base=1.15) + 0.006 * L.fbm_xy(x, y, seed=72, octaves=2, base=4.5)
        base -= 0.062 * L.gauss2(x, y, 0.10, 0.05, 0.80, 1.20)
        base -= 0.060 * L.gauss2(x, y, -0.55, 3.70, 1.00, 1.80)
        base -= 0.060 * L.gauss2(x, y, 0.70, 6.60, 1.20, 2.20)
        base -= 0.060 * L.gauss2(x, y, -0.20, 11.6, 2.00, 3.20)
        return base

    xs = np.linspace(-6.5, 6.5, 210)
    tt = np.linspace(0.0, 1.0, 370)
    ys = -3.3 + 34.0 * (tt ** 1.62)
    lot = L.mat_pbr_ground("WetSunlitLot", "worn_asphalt", scale=0.7, puddle_z=pz, soft=0.0012, wet=1.0,
                           darken=0.40, rough_mult=0.88, bump=0.55, bump_dist=0.028,
                           edge_noise=0.55, puddle_color=(0.010, 0.010, 0.011), puddle_rough=0.015,
                           tint=(0.96, 0.91, 0.84), mapping_scale=(0.80, 0.50, 1.0))
    L.make_ground("SunlitLot", xs, ys, raw, pz, lot)

    # low curb along the left edge of the lot
    concrete = L.mat_pbr("LotCurb", "worn_asphalt", scale=1.0, tint=(0.94, 0.90, 0.84), val=1.22, rough_mult=0.9,
                         darken=0.62, bump=0.5, bump_dist=0.02, wet=0.95, mapping_scale=(1.2, 1.2, 1.2))
    for i, yy in enumerate(np.arange(-2.5, 22.0, 1.5)):
        L.add_box(f"LotCurb_{i}", (0.26, 1.48, 0.15), (-2.25, float(yy) + 0.7, 0.045), mat=concrete, bevel=0.014, smooth=False)
        if i:
            L.add_box(f"LotCurbR_{i}", (0.26, 1.48, 0.13), (2.65, float(yy) + 0.7, 0.038), mat=concrete, bevel=0.014, smooth=False)

    # ---------------------------------------------------------------- wooden park bench on the right
    bench_wood = L.mat_pbr("BenchWood", "weathered_planks", scale=1.0, darken=0.44, rough_mult=0.80, bump=0.55,
                           bump_dist=0.02, wet=0.95, tint=(0.82, 0.66, 0.50), add_noise_variation=0.12,
                           mapping_scale=(1.2, 0.55, 1.5))
    metal = L.mat_principled("BenchIron", color=(0.035, 0.038, 0.038), rough=0.36, metallic=0.82, coat=0.4)
    root = bpy.data.objects.new("BenchRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (1.06, 4.20, 0.018)
    root.rotation_euler = (0, 0, rad(-24))
    rng = random.Random(707)

    def bpart(o):
        o.parent = root
        return o

    for i, yy in enumerate([-0.195, -0.065, 0.065, 0.195]):
        bpart(L.add_box(f"BenchSeat_{i}", (1.60, 0.102, 0.036), (rng.uniform(-0.01, 0.01), yy, 0.455), mat=bench_wood, bevel=0.009))
    for i, zz in enumerate([0.62, 0.725, 0.83, 0.935]):
        bpart(L.add_box(f"BenchBack_{i}", (1.60, 0.032, 0.082), (rng.uniform(-0.01, 0.01), 0.292 + 0.014 * i, zz),
                        rot=(rad(-12), 0, 0), mat=bench_wood, bevel=0.008))
    for sx in (-0.68, 0.68):
        bpart(L.add_box(f"BenchLegF_{sx}", (0.055, 0.055, 0.46), (sx, -0.16, 0.23), mat=bench_wood, bevel=0.008))
        bpart(L.add_box(f"BenchLegB_{sx}", (0.055, 0.055, 1.00), (sx, 0.30, 0.50), mat=bench_wood, bevel=0.008))
        bpart(L.add_box(f"BenchArm_{sx}", (0.075, 0.62, 0.036), (sx, 0.045, 0.665), mat=bench_wood, bevel=0.010))
        bpart(L.add_box(f"BenchArmSup_{sx}", (0.050, 0.050, 0.21), (sx, -0.22, 0.555), mat=bench_wood, bevel=0.008))
        bpart(L.add_box(f"BenchBracket_{sx}", (0.030, 0.038, 0.55), (sx, 0.335, 0.70), rot=(rad(-12), 0, 0), mat=metal, bevel=0.004))
    bpart(L.add_box("BenchStretchB", (1.36, 0.04, 0.055), (0, 0.30, 0.22), mat=bench_wood, bevel=0.008))
    bpart(L.add_box("BenchStretchF", (1.36, 0.04, 0.055), (0, -0.16, 0.13), mat=bench_wood, bevel=0.008))

    # ---------------------------------------------------------------- trees + treeline
    tree_mat = L.mat_foliage("GoldenTrees", c1=(0.010, 0.024, 0.010), c2=(0.036, 0.075, 0.026), rough=0.56, coat=0.06, scale=2.0, bump=0.65)
    far_mat = L.mat_foliage("FarTreeLine", c1=(0.012, 0.022, 0.016), c2=(0.030, 0.050, 0.030), rough=0.60, coat=0.04, scale=1.6, bump=0.55)
    trunk_m = L.mat_principled("ParkTrunk", color=(0.022, 0.018, 0.014), rough=0.62, coat=0.15)
    for i, (tx, ty, th, tr, ts) in enumerate([(-3.35, 8.9, 7.3, 0.24, 1.78), (3.85, 11.6, 7.9, 0.27, 1.86), (-4.80, 12.0, 7.6, 0.29, 2.0)]):
        L.add_cylinder(f"ParkTrunk_{i}", (tx, ty, -0.2), (tx + 0.25, ty, th), tr, trunk_m, radius2=tr * 0.55, segments=14)
        L.add_foliage_blob(f"ParkCanopy_{i}", (tx + 0.3, ty, th - 0.2), (ts * 1.15, ts, ts * 1.20), tree_mat, seed=720 + i, subdiv=2, bumps=0.30, lobes=30)
        L.add_foliage_blob(f"ParkCanopyB_{i}", (tx - 1.0, ty + 0.6, th - 3.0), (ts * 0.66, ts * 0.60, ts * 0.70), tree_mat, seed=725 + i, subdiv=2, bumps=0.30, lobes=22)
    for i, cx in enumerate([-12.5, -9.5, -7.0, -4.9, 4.6, 6.8, 9.2, 12.0, -15.0, 15.0]):
        fsc = rng.uniform(1.8, 2.5)
        L.add_foliage_blob(f"FarTree_{i}", (cx, rng.uniform(26.0, 30.0), rng.uniform(3.6, 4.8)),
                           (fsc * 1.1, fsc * 0.95, fsc * 1.25), far_mat, seed=730 + i, subdiv=2, bumps=0.34, lobes=20)
        if i % 2 == 0:
            L.add_cylinder(f"FarTrunk_{i}", (cx, 28.0, -0.2), (cx, 28.0, 3.4), 0.16, trunk_m, segments=10)

    # a few grass tufts at the curb / bench legs
    grass = L.mat_leaf("SunGrass", base=(0.05, 0.075, 0.020), base2=(0.12, 0.15, 0.04), rough=0.30, coat=0.35, veins=0.15, translucency=0.10, bump=0.25)
    for i, (gx, gy) in enumerate([(-2.06, 1.8), (-2.05, 2.9), (-2.07, 4.7), (2.46, 2.2), (2.45, 5.1), (1.42, 4.42), (0.62, 4.02)]):
        tuft = L.make_blade_tuft(f"SunGrass_{i}", grass, seed=740 + i, blades=rng.randint(10, 20),
                                 height=rng.uniform(0.14, 0.30), spread=0.04, width=0.007, curve=0.55)
        tuft.location = (gx, gy, float(raw(gx, gy)) + 0.003)
        tuft.rotation_euler[2] = rng.uniform(0, 6.28)

    # ---------------------------------------------------------------- steam plumes + warm haze
    plumes = [
        ("SteamNear", (0.44, 2.25, 1.18), (1.30, 1.50, 2.50), 1.55, 2.2, 2.4, 0.48, 0.74, 0.95, 0.93, 0.90),
        ("SteamLeft", (-0.72, 4.05, 1.50), (1.50, 1.60, 3.10), 1.35, 2.0, 2.2, 0.47, 0.73, 0.96, 0.93, 0.90),
        ("SteamMid", (0.55, 6.90, 1.95), (2.00, 1.80, 4.00), 1.15, 2.4, 2.6, 0.46, 0.72, 0.97, 0.94, 0.90),
        ("SteamFar", (-0.15, 10.6, 2.45), (3.00, 2.20, 5.00), 0.90, 2.6, 2.8, 0.46, 0.72, 0.97, 0.94, 0.90),
    ]
    for i, (nm, cen, size, dens, sc, rise, lo, hi, cr, cg, cb) in enumerate(plumes):
        m = L.mat_volume_noise(nm + "Mat", density=dens, color=(cr, cg, cb), scale=sc, detail=4.5, rough=0.60,
                               distortion=0.85, ramp_lo=lo, ramp_hi=hi, anisotropy=0.45, rise_amount=rise,
                               fade_edges=(0.0, 0.20, 0.60, 1.0), anim_frames=L.RENDER_FRAMES, noise_w=i * 0.35,
                               emission_strength=0.015)
        L.add_volume_cube(nm + "Vol", cen, size, m)
    haze = L.mat_volume_scatter("GoldenHaze", density=0.0026, color=(1.0, 0.78, 0.56), anisotropy=0.60)
    L.add_volume_cube("GoldenHazeVol", (0.0, 16.5, 4.5), (26.0, 29.0, 10.5), haze)

    # ---------------------------------------------------------------- lights
    L.add_sun("LowGoldSun", (0.10, -0.96, -0.255), 3.2, (1.0, 0.56, 0.28), angle=0.04)
    L.add_spot("SteamBackSpot", (0.30, 9.6, 4.2), (0.20, 2.1, 1.15), 3600.0, (1.0, 0.62, 0.32), angle=rad(34), blend=0.72, radius=0.30)
    L.add_area("LotFill", (-2.0, -1.5, 2.2), (0.0, 1.5, 0.2), 3.0, 22.0, (1.0, 0.70, 0.46))
    L.add_area("LotCoolFill", (2.4, -1.0, 2.0), (0.2, 2.0, 0.3), 2.5, 9.0, (0.92, 0.68, 0.55))
    L.add_spot("BenchKiss", (-1.6, 1.4, 2.6), (1.05, 4.2, 0.55), 110.0, (1.0, 0.68, 0.40), angle=rad(34), blend=0.65, radius=0.15)

    # ---------------------------------------------------------------- water FX: last drops + ripples
    water = L.mat_water("LotRainWater", emission=0.012)
    ripple_m = L.mat_ripple("LotRippleWater")
    r_sites = L.find_low_sites(raw, pz, (-1.3, 1.7), (-1.5, 4.2), 10, seed=751, min_sep=0.48, threshold=0.0005)
    s_sites = L.find_low_sites(raw, pz, (-1.2, 1.6), (-1.2, 3.6), 8, seed=752, min_sep=0.40, threshold=0.0005)
    print(f"[steam] puddle sites r={len(r_sites)} s={len(s_sites)}", flush=True)
    L.add_ripples("LotRipples", r_sites, ripple_m, max_r=(0.12, 0.36), cycles=3, period=50, seed=753)
    L.add_splashes("LotSplashes", s_sites, water, count_per_site=1, scale=(0.45, 0.80), seed=754)
    L.add_rain("LastDrops", (-1.3, 1.9), (-1.6, 3.6), 4.1, 0.0, count=34, speed=(6.0, 8.0),
               radius=(0.0022, 0.0042), aspect=(10.0, 16.0), wind=(0.14, 0.03), seed=755,
               mat=L.mat_water("LotRainStreak", emission=0.02))

    L.add_camera((0.04, -2.65, 0.52), (0.10, 5.4, 0.84), lens=32.0, fstop=2.5,
                 pos1=(0.14, -1.95, 0.48), target1=(0.12, 5.8, 0.80), focus=(0.25, 3.0, 0.45),
                 mid=((0.09, -2.30, 0.50), (0.11, 5.6, 0.82), 80))
    return {"lens": 32, "puddle_sites": len(r_sites), "splash_sites": len(s_sites), "plumes": len(plumes)}
