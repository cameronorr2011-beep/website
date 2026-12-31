#!/usr/bin/env python3
"""Scene 03 - rain on a tin porch roof (cozy wooden porch, warm lantern)."""
from __future__ import annotations

import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import petrichor_lib as L

rad = math.radians
PI = math.pi


def A(*parts):
    return Path(L.ASSETS).joinpath(*parts)


def build_porch(s, mode, args):
    L.setup_render(samples=72, exposure=0.12, gpu=L.RENDER_GPU)
    L.world_hdri(A("hdris", "qwantani_dusk_2_puresky.hdr"), strength=0.40, rot_z=rad(-130), tint=(1.0, 0.92, 0.88))

    # ---------------------------------------------------------------- porch floor
    floor_wood = L.mat_pbr("PorchFloorWood", "brown_planks_09", scale=0.9, darken=0.42, rough_mult=1.0,
                           bump=0.55, bump_dist=0.03, wet=0.64, tint=(0.84, 0.72, 0.60),
                           add_noise_variation=0.10, mapping_scale=(1.05, 0.42, 2.2))
    rng = random.Random(301)
    n_boards = 12
    for i in range(n_boards):
        x = -1.625 + i * 0.295 + rng.uniform(-0.004, 0.004)
        L.add_box(f"PorchBoard_{i}", (0.289, 5.55, 0.048), (x, 0.50 + rng.uniform(-0.02, 0.02), -0.024 + rng.uniform(-0.002, 0.002)),
                  rot=(0, 0, rng.uniform(-0.004, 0.004)), mat=floor_wood, bevel=0.007, smooth=False)
    L.add_box("PorchJoist", (3.65, 0.16, 0.18), (0.0, 3.34, -0.10), mat=floor_wood, bevel=0.01)

    # ---------------------------------------------------------------- house wall (left) + siding
    siding = L.mat_pbr("HouseSiding", "brown_planks_09", scale=0.9, darken=0.50, rough_mult=0.88,
                       bump=0.5, bump_dist=0.025, wet=0.18, tint=(0.72, 0.60, 0.48),
                       mapping_scale=(2.8, 0.52, 2.4), add_noise_variation=0.10)
    L.add_box("HouseWall", (0.14, 5.8, 2.95), (-1.80, 0.50, 1.475), mat=siding)
    L.add_box("HouseBaseboard", (0.07, 5.8, 0.16), (-1.70, 0.50, 0.08), mat=L.mat_pbr("TrimWood", "dark_wood", scale=1.0, darken=0.55, wet=0.3, rough_mult=0.85))
    # window on the house wall with a warm glow behind thin linen curtain
    L.add_box("WallWindowFrame", (0.06, 1.05, 1.10), (-1.71, 1.55, 1.62), mat=L.mat_pbr("WindowFrameWood", "dark_wood", scale=1.0, darken=0.46, wet=0.35, rough_mult=0.8))
    warm_pane = L.mat_principled("WarmWallWindow", color=(1.0, 0.68, 0.38), rough=0.6,
                                 emission=(1.0, 0.58, 0.28), emission_strength=2.2)
    L.add_box("WallWindowPane", (0.025, 0.86, 0.90), (-1.672, 1.55, 1.62), mat=warm_pane)
    L.add_box("WallWindowMullionV", (0.045, 0.035, 0.92), (-1.665, 1.55, 1.62), mat=L.mat_pbr("WindowFrameWood2", "dark_wood", scale=1.0, darken=0.46, wet=0.35, rough_mult=0.8))
    L.add_box("WallWindowMullionH", (0.045, 0.88, 0.035), (-1.665, 1.55, 1.62), mat=L.mat_pbr("WindowFrameWood3", "dark_wood", scale=1.0, darken=0.46, wet=0.35, rough_mult=0.8))

    # ---------------------------------------------------------------- posts, beams, tin roof
    post_wood = L.mat_pbr("PorchPostWood", "weathered_planks", scale=1.0, darken=0.50, rough_mult=0.86,
                          bump=0.55, bump_dist=0.02, wet=0.80, tint=(0.78, 0.66, 0.54),
                          mapping_scale=(2.6, 0.7, 2.6), add_noise_variation=0.10)
    for i, (px, py) in enumerate([(-1.64, 3.28), (1.64, 3.28), (-1.64, -1.25), (1.64, -1.25)]):
        L.add_box(f"PorchPost_{i}", (0.13, 0.13, 2.46), (px, py, 1.23), mat=post_wood, bevel=0.012)
        L.add_box(f"PostBase_{i}", (0.18, 0.18, 0.16), (px, py, 0.08), mat=post_wood, bevel=0.012)
    L.add_box("FrontBeam", (3.75, 0.16, 0.18), (0.0, 3.28, 2.44), mat=post_wood, bevel=0.012)
    for i, yy in enumerate(np.linspace(-1.9, 3.35, 10)):
        L.add_box(f"Rafter_{i}", (0.065, 5.8, 0.13), (-1.5 + i * 0.333, 0.55, 2.57 + (3.35 - yy) * 0.012), mat=post_wood, bevel=0.008)

    # corrugated tin roof sheet, subtle slope toward the yard
    roof_iron = L.mat_pbr("WetTinRoof", "rusty_corrugated_iron", scale=1.0, darken=0.48, rough_mult=0.72,
                          bump=0.55, bump_dist=0.02, wet=0.92, tint=(0.86, 0.86, 0.86), metallic=0.35,
                          mapping_scale=(1.4, 0.45, 1.2), add_noise_variation=0.10)
    nxs, nys = 180, 14
    xs = np.linspace(-2.05, 2.05, nxs)
    ys = np.linspace(-2.45, 3.62, nys)
    verts = []
    for y in ys:
        for xx in xs:
            zz = 2.79 - 0.105 * (y + 2.45) + 0.020 * math.sin(2 * PI * xx / 0.088) * (0.9 + 0.1 * math.sin(xx * 3.0))
            verts.append((xx, y, zz))
    faces = []
    for j in range(nys - 1):
        for i in range(nxs - 1):
            a = j * nxs + i
            faces.append((a, a + 1, a + nxs + 1, a + nxs))
    L.new_mesh_obj("TinRoof", verts, faces, mat=roof_iron, smooth=True)
    L.add_box("RoofFascia", (3.95, 0.04, 0.14), (0.0, 3.56, 2.43), mat=post_wood, bevel=0.008)
    # gutter + downspout
    gutter = L.mat_principled("GutterMetal", color=(0.16, 0.17, 0.17), rough=0.34, metallic=0.8, coat=0.6)
    L.add_cylinder("Gutter", (-1.95, 3.55, 2.355), (1.95, 3.55, 2.355), 0.062, gutter, segments=20)
    L.add_cylinder("Downspout", (1.70, 3.37, 0.02), (1.70, 3.37, 2.33), 0.042, gutter, segments=16)

    # right-hand railing
    for i, yy in enumerate(np.linspace(0.05, 3.25, 19)):
        L.add_box(f"Baluster_{i}", (0.032, 0.032, 0.78), (1.64, float(yy), 0.55), mat=post_wood, bevel=0.005)
    L.add_box("TopRail", (0.075, 3.24, 0.065), (1.64, 1.65, 0.965), mat=post_wood, bevel=0.01)
    L.add_box("BottomRail", (0.065, 3.24, 0.055), (1.64, 1.65, 0.18), mat=post_wood, bevel=0.008)

    # ---------------------------------------------------------------- rocking chair + rust wool throw
    chair_rot = rad(24)
    chair = L.import_gltf("Rockingchair_01/Rockingchair_01.gltf", loc=(-0.58, 0.64, 0.0), rot=(0, 0, chair_rot),
                          height=1.06, name="RockingChair", wet=0.32, rough_mult=0.80, coat_rough=0.08)
    # knitted throw draped over the front half of the seat and hanging off the front
    # knitted_fleece albedo is dark grey-brown (linear ~0.09,0.07,0.05): tint >1 gives a real rust terracotta
    throw_mat = L.mat_cloth("RustWoolThrow", "knitted_fleece", color=(4.4, 1.45, 0.62), scale=2.0, rough_mult=0.98,
                            wet=0.0, sheen=0.12, bump=1.0, mapping_scale=(8.0, 8.0, 8.0))
    us = np.linspace(-1.0, 1.0, 45)
    vs = np.linspace(0.0, 1.0, 56)

    def cloth_fn(u, v):
        xx = u * 0.265 + 0.016 * math.sin(v * 15.0 + u * 3.0) + 0.004 * math.sin(v * 41.0 + u * 2.0)
        if v < 0.44:
            t = v / 0.44
            yy = 0.03 - 0.38 * t + 0.008 * math.sin(u * 9.0 + t * 5.0)
            zz = (0.478 - 0.006 * t + 0.016 * math.sin(u * 26.0) * (0.3 + 0.7 * t)
                  + 0.007 * math.sin(u * 53.0 + v * 7.0) + 0.010 * math.sin(v * 11.0 + u * 17.0))
        else:
            t = (v - 0.44) / 0.56
            yy = -0.35 - 0.048 * math.sin(t * 2.2) - 0.02 * t
            zz = (0.472 - 0.405 * (t ** 0.92) + 0.022 * math.sin(u * 23.0 + 0.8) * (0.35 + 0.65 * t)
                  + 0.008 * math.sin(u * 47.0 + t * 12.0) + 0.012 * math.sin(u * 7.0 + t * 4.0))
            xx += 0.022 * math.sin(t * 3.0) * u + 0.005 * math.sin(t * 14.0 + u * 6.0)
        return (xx, yy, zz)

    verts = []
    for v in vs:
        for u in us:
            verts.append(cloth_fn(float(u), float(v)))
    faces = []
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            a = j * len(us) + i
            faces.append((a, a + 1, a + len(us) + 1, a + len(us)))
    throw = L.new_mesh_obj("WoolThrow", verts, faces, mat=throw_mat, smooth=True)
    sol = throw.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.011; sol.offset = 0.0
    throw.location = (-0.58, 0.64, 0.0)
    throw.rotation_euler = (0, 0, chair_rot)
    # cushion on the chair back
    cushion = L.add_box("ChairCushion", (0.36, 0.105, 0.34), (0.05, 0.32, 0.63), rot=(rad(12), 0, 0), mat=throw_mat, bevel=0.045, segments=3, smooth=True)
    cushion.location = (-0.58, 0.64, 0.0)
    cushion.rotation_euler = (rad(12), 0, chair_rot)
    # keep baked local coords: move cushion mesh under rotated empty
    cushion.rotation_euler = (0, 0, 0)
    rot_m = __import__("mathutils").Matrix.Rotation(chair_rot, 4, "Z")
    cushion.data.transform(rot_m @ __import__("mathutils").Matrix.Translation((-0.58, 0.64, 0.0)))
    cushion.location = (0, 0, 0)

    # ---------------------------------------------------------------- side table, lantern, mug, steam
    table_wood = L.mat_pbr("SideTableWood", "dark_wood", scale=1.0, darken=0.52, rough_mult=0.80, bump=0.4,
                           wet=0.4, tint=(0.8, 0.68, 0.55), mapping_scale=(2.0, 2.0, 2.0), add_noise_variation=0.1)
    tx, ty, tz = 0.58, 1.06, 0.60
    L.add_cylinder("SideTableTop", (tx, ty, tz - 0.035), (tx, ty, tz), 0.305, table_wood, segments=36)
    L.add_cylinder("SideTableStem", (tx, ty, 0.0), (tx, ty, tz - 0.035), 0.045, table_wood, radius2=0.06, segments=20)
    L.add_disc("SideTableFoot", 0.23, (tx, ty, 0.012), table_wood, segments=32)
    for k in range(3):
        ang = k * 2.094 + 0.4
        L.add_cylinder(f"SideTableLeg{k}", (tx + 0.04 * math.cos(ang), ty + 0.04 * math.sin(ang), 0.26),
                       (tx + 0.22 * math.cos(ang), ty + 0.22 * math.sin(ang), 0.02), 0.022, table_wood, radius2=0.028, segments=12)

    lantern = L.import_gltf("Lantern_01/Lantern_01.gltf", loc=(tx - 0.15, ty + 0.02, tz), rot=(0, 0, rad(24)),
                            height=0.36, name="PorchLantern", wet=0.25, rough_mult=0.82, coat_rough=0.1)
    # small emissive core + warm light inside the lantern
    flame_m = L.mat_emission("LanternFlame", (1.0, 0.52, 0.22), 14.0)
    L.add_uv_sphere("LanternGlowCore", (tx - 0.15, ty - 0.005, tz + 0.19), (0.032, 0.032, 0.055), flame_m, segments=16, rings=10)
    L.add_point("LanternLight", (tx - 0.14, ty - 0.06, tz + 0.22), 58.0, (1.0, 0.56, 0.27), radius=0.055)
    L.add_point("WallSconceGlow", (-1.52, 1.35, 2.04), 22.0, (1.0, 0.57, 0.29), radius=0.06)

    # ceramic mug
    cer = L.mat_principled("MugCeramic", color=(0.72, 0.66, 0.56), rough=0.22, coat=0.75, coat_rough=0.04)
    mx, my, mz = tx + 0.145, ty - 0.07, tz
    bm = __import__("bmesh").new()
    __import__("bmesh").ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=0.044, radius2=0.048, depth=0.095)
    mug = L.bm_to_obj("MugBody", bm, mat=cer, smooth=True)
    mug.location = (mx, my, mz + 0.0475)
    L.add_disc("MugTea", 0.041, (mx, my, mz + 0.090), L.mat_principled("MugTeaMat", (0.075, 0.032, 0.012), rough=0.10, coat=0.8), segments=28)
    handle_pts = [(mx + 0.043 + 0.036 * math.cos(a), my + 0.006 * math.sin(a * 0.5), mz + 0.055 + 0.036 * math.sin(a)) for a in np.linspace(-1.35, 1.35, 12)]
    L.add_tube("MugHandle", handle_pts, 0.0075, cer, resolution=8, bevel_res=3)
    # steam above mug (small animated volumetric plume)
    steam_m = L.mat_volume_noise("MugSteam", density=3.4, color=(0.98, 0.95, 0.90), scale=4.2, detail=3.5, rough=0.55,
                                 distortion=0.8, ramp_lo=0.44, ramp_hi=0.72, anisotropy=0.35,
                                 rise_amount=2.2, fade_edges=(0.02, 0.20, 0.62, 0.99), anim_frames=L.RENDER_FRAMES)
    L.add_volume_cube("MugSteamVol", (mx, my, mz + 0.095 + 0.17), (0.22, 0.22, 0.36), steam_m)

    # ---------------------------------------------------------------- yard, puddles, foliage
    yard_pz = -0.405

    def yard_raw(x, y):
        base = -0.375 + 0.035 * L.fbm_xy(x, y, seed=311, octaves=3, base=0.8) + 0.015 * L.fbm_xy(x, y, seed=312, octaves=2, base=3.0)
        base -= 0.085 * L.gauss2(x, y, 0.25, 4.9, 0.85, 0.85)
        base -= 0.080 * L.gauss2(x, y, -0.65, 6.4, 1.0, 1.1)
        base -= 0.085 * L.gauss2(x, y, 0.95, 7.3, 1.1, 1.2)
        return base

    ys_x = np.linspace(-6.5, 6.5, 80)
    yy_y = np.linspace(3.30, 14.5, 92)
    yard_mat = L.mat_pbr_ground("WetYard", "forrest_ground_01", scale=0.6, puddle_z=yard_pz, soft=0.002, wet=1.0,
                                darken=0.36, rough_mult=0.86, bump=0.55, bump_dist=0.03, edge_noise=0.8,
                                puddle_color=(0.010, 0.012, 0.011), puddle_rough=0.02,
                                tint=(0.72, 0.82, 0.68), mapping_scale=(0.55, 0.55, 1.0))
    L.make_ground("YardGround", ys_x, yy_y, yard_raw, yard_pz, yard_mat)

    hedge = L.mat_foliage("YardHedge", c1=(0.010, 0.028, 0.012), c2=(0.040, 0.090, 0.028), rough=0.48, coat=0.10, scale=1.8, bump=0.6)
    rng = random.Random(322)
    for i in range(14):
        hx = -4.0 + i * 0.62 + rng.uniform(-0.18, 0.18)
        L.add_foliage_blob(f"YardHedge_{i}", (hx, rng.uniform(6.9, 8.6), rng.uniform(0.10, 0.52)),
                           (rng.uniform(0.60, 0.95), rng.uniform(0.55, 0.85), rng.uniform(0.55, 0.88)), hedge, seed=330 + i, subdiv=2, bumps=0.34, lobes=20)
    # low second row of shrubs behind the hedge (depth, no bare trunks or giant crowns in the sky)
    for i, (hx, hy, hz, hs) in enumerate([(-3.4, 10.4, 0.55, 1.15), (-1.6, 11.0, 0.75, 1.25), (0.9, 11.4, 0.65, 1.10),
                                          (2.8, 10.6, 0.80, 1.30), (4.3, 9.9, 0.50, 1.05)]):
        L.add_foliage_blob(f"YardBackShrub_{i}", (hx, hy, hz), (hs * 1.15, hs * 0.95, hs * 0.90), hedge, seed=360 + i, subdiv=2, bumps=0.34, lobes=22)

    # warm dusk mist outside, starting at the porch edge
    fog = L.mat_volume_scatter("StormMist", density=0.007, color=(0.82, 0.68, 0.68), anisotropy=0.55)
    L.add_volume_cube("StormMistVol", (0.0, 7.2, 1.65), (10.0, 7.2, 4.8), fog)

    # ---------------------------------------------------------------- lights
    L.add_area("StormSkyL", (0.5, 9.0, 4.5), (0.2, 4.0, 0.3), 5.0, 300.0, (0.62, 0.60, 0.84))
    L.add_area("PorchWarmFill", (0.2, -1.3, 2.15), (0.0, 0.9, 0.55), 1.4, 46.0, (1.0, 0.64, 0.38))
    L.add_area("YardCoolRim", (-2.6, 4.4, 2.0), (0.0, 0.6, 0.6), 2.0, 40.0, (0.58, 0.60, 0.88))

    # ---------------------------------------------------------------- rain, drips, splashes, ripples
    water = L.mat_water("PorchRainWater", emission=0.022)
    ripple_m = L.mat_ripple("PorchRippleWater")
    r_sites = L.find_low_sites(yard_raw, yard_pz, (-1.7, 1.9), (4.1, 8.6), 9, seed=351, min_sep=0.48, threshold=0.0005)
    s_sites = L.find_low_sites(yard_raw, yard_pz, (-1.5, 1.8), (4.0, 7.4), 12, seed=352, min_sep=0.36, threshold=0.0005)
    print(f"[porch] yard sites r={len(r_sites)} s={len(s_sites)}", flush=True)
    L.add_ripples("YardRipples", r_sites, ripple_m, max_r=(0.10, 0.30), cycles=4, period=38, seed=353, thickness=0.016)
    L.add_splashes("YardSplashes", s_sites, water, count_per_site=2, scale=(0.65, 1.2), seed=354)
    # heavy curtain of rain beyond the roof edge
    L.add_rain("PorchRain", (-2.25, 2.35), (3.48, 8.6), 2.38, -0.36, count=420, speed=(6.3, 8.7),
               radius=(0.0030, 0.0062), aspect=(10.0, 16.0), wind=(0.24, 0.02), seed=355,
               mat=L.mat_water("PorchRainStreak", emission=0.015))
    # roof edge drips
    drip_xs = [-1.55 + i * 0.205 + rng.uniform(-0.04, 0.04) for i in range(16)]
    L.add_drip_streams("RoofDrips", 3.54, 2.36, -0.37, drip_xs, L.mat_water("RoofDripWater", emission=0.03),
                       seed=356, width=(0.0032, 0.0062), drops_per=2)
    # small cold splashes on the wet porch edge
    edge_sites = [(-1.25, 3.16, 0.0), (-0.65, 3.05, 0.0), (0.25, 3.18, 0.0), (0.95, 3.08, 0.0), (1.42, 3.12, 0.0)]
    L.add_splashes("PorchEdgeSplashes", edge_sites, water, count_per_site=2, scale=(0.35, 0.75), seed=357, z_jitter=0.012)

    L.add_camera((-0.54, -1.46, 1.24), (0.03, 2.48, 0.76), lens=34.0, fstop=2.8,
                 pos1=(-0.43, -1.00, 1.19), target1=(0.04, 2.68, 0.74), focus=(-0.18, 0.72, 0.62),
                 mid=((-0.485, -1.23, 1.215), (0.035, 2.58, 0.75), 80))
    return {"lens": 34, "puddle_sites": len(r_sites), "splash_sites": len(s_sites), "chair": "Rockingchair_01 (CC0 Poly Haven)",
            "lantern": "Lantern_01 (CC0 Poly Haven)"}
