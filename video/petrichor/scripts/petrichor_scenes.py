#!/usr/bin/env python3
"""Seven hyperreal 3D rain scenes for the Petrichor 9:16 short.

Each builder resets on a clean scene (petrichor_render.py does that), creates
geometry, PBR materials, lighting, rain/water FX and a slow camera move, then
returns a small config dict for the render report.
"""
from __future__ import annotations

import math
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

import petrichor_lib as L

PI = math.pi
rad = math.radians


def A(*parts):
    from pathlib import Path
    return Path(L.ASSETS).joinpath(*parts)


ORDER = ["asphalt", "soil", "porch", "forest", "window", "petals", "steam"]
PROBE_FRAMES = {
    "asphalt": [18, 78, 138],
    "soil": [22, 82, 138],
    "porch": [26, 82, 138],
    "forest": [24, 82, 138],
    "window": [24, 82, 138],
    "petals": [24, 82, 138],
    "steam": [24, 82, 138],
}


# =========================================================================== scene 01  asphalt
def build_asphalt(s, mode, args):
    L.setup_render(samples=72, exposure=-0.12, gpu=L.RENDER_GPU)
    L.world_hdri(A("hdris", "belfast_sunset_puresky.hdr"), strength=0.46, rot_z=rad(-138))
    pz = -0.011

    def raw(x, y):
        base = 0.014 * L.fbm_xy(x, y, seed=11, octaves=3, base=1.1) + 0.007 * L.fbm_xy(x, y, seed=12, octaves=2, base=4.5)
        base -= 0.040 * L.gauss2(x, y, 0.26, 0.92, 0.34, 0.44)
        base -= 0.054 * L.gauss2(x, y, -0.62, 2.55, 0.52, 0.95)
        base -= 0.056 * L.gauss2(x, y, 0.52, 4.10, 0.60, 1.20)
        base -= 0.054 * L.gauss2(x, y, -0.25, 8.20, 0.95, 1.95)
        base -= 0.052 * L.gauss2(x, y, 0.85, 12.5, 1.55, 2.70)
        return base

    xs = np.linspace(-5.0, 5.0, 200)
    tt = np.linspace(0.0, 1.0, 360)
    ys = -3.2 + 27.2 * (tt ** 1.65)
    asphalt = L.mat_pbr_ground("WetAsphalt", "asphalt_03", scale=0.7, puddle_z=pz, soft=0.0012, wet=1.0,
                               darken=0.40, rough_mult=0.90, bump=0.60, bump_dist=0.028,
                               edge_noise=0.55, puddle_color=(0.010, 0.010, 0.010), puddle_rough=0.016,
                               mapping_scale=(0.85, 0.50, 1.0))
    L.make_ground("Road", xs, ys, raw, pz, asphalt)

    # curbs and wet pavements
    concrete = L.mat_pbr("CurbConcrete", "worn_asphalt", scale=1.0, tint=(0.95, 0.93, 0.90), val=1.25,
                         rough_mult=0.92, darken=0.62, bump=0.5, bump_dist=0.02, wet=0.92,
                         mapping_scale=(1.2, 1.2, 1.2))
    for i, yy in enumerate(np.arange(-3.0, 24.0, 1.0)):
        L.add_box(f"CurbL_{i}", (0.28, 0.985, 0.15), (-1.84, float(yy) + 0.5, 0.045), mat=concrete, bevel=0.014, smooth=False)
        if yy > 0.0:
            L.add_box(f"CurbR_{i}", (0.26, 0.985, 0.14), (2.20, float(yy) + 0.5, 0.04), mat=concrete, bevel=0.014, smooth=False)
    L.add_box("WalkL", (3.1, 27.0, 0.06), (-3.42, 10.5, 0.12), mat=concrete)
    L.add_box("WalkR", (3.2, 27.0, 0.06), (3.90, 10.5, 0.105), mat=concrete)
    # gutter seam under the left curb: dark wet strip
    seam = L.mat_principled("GutterSeam", color=(0.012, 0.012, 0.010), rough=0.16, coat=0.6)
    L.add_box("GutterSeamL", (0.035, 27.0, 0.006), (-1.69, 10.5, 0.006), mat=seam)

    # grass tufts along the curb seam
    grass = L.mat_leaf("CurbGrass", base=(0.035, 0.085, 0.020), base2=(0.085, 0.170, 0.045),
                       rough=0.26, coat=0.6, veins=0.15, translucency=0.05, bump=0.2)
    rng = random.Random(101)
    for i in range(16):
        yy = rng.uniform(0.2, 9.0)
        xx = -1.65 + rng.uniform(-0.035, 0.05)
        tuft = L.make_blade_tuft(f"CurbGrass_{i}", grass, seed=200 + i, blades=rng.randint(10, 20),
                                 height=rng.uniform(0.13, 0.28), spread=0.035, width=0.0065, curve=0.6)
        tuft.location = (xx, yy, float(raw(xx, yy)) + 0.002)
        tuft.rotation_euler[2] = rng.uniform(0, 6.28)

    # street lamp on the right
    metal = L.mat_principled("LampMetal", color=(0.035, 0.042, 0.038), rough=0.36, metallic=0.75, coat=0.5, coat_rough=0.12)
    px, py = 1.58, 7.15
    L.add_cylinder("LampPole", (px, py, 0.10), (px, py, 3.28), 0.052, metal, segments=20)
    L.add_cylinder("LampBase", (px, py, 0.10), (px, py, 0.55), 0.10, metal, radius2=0.06, segments=20)
    L.add_curve_bezier("LampArm", [(px, py, 3.28), (px - 0.12, py, 3.44), (px - 0.36, py, 3.47), (px - 0.56, py, 3.42)],
                       0.038, metal, resolution=18, bevel_res=4)
    L.add_uv_sphere("LampShade", (px - 0.56, py, 3.36), (0.19, 0.19, 0.075), metal, segments=28, rings=14)
    L.add_cylinder("LampShadeRim", (px - 0.56, py, 3.275), (px - 0.56, py, 3.305), 0.17, metal, segments=28)
    bulb_mat = L.mat_emission("LampBulb", (1.0, 0.58, 0.26), 22.0)
    L.add_uv_sphere("LampBulb", (px - 0.56, py, 3.29), (0.085, 0.085, 0.07), bulb_mat, segments=20, rings=12)
    L.add_point("LampGlow", (px - 0.56, py - 0.06, 3.20), 220.0, (1.0, 0.56, 0.27), radius=0.18)

    # distant right-hand houses with warm windows
    wall = L.mat_pbr("HouseWall", "beige_wall_001", scale=0.8, tint=(0.55, 0.52, 0.50), rough_mult=0.95, wet=0.3)
    roofm = L.mat_principled("HouseRoof", color=(0.022, 0.024, 0.030), rough=0.42, coat=0.4)
    winm = L.mat_emission("HouseWindow", (1.0, 0.56, 0.25), 9.0)

    def add_house(tag, cx, cy, w, d, h, rot):
        L.add_box(f"{tag}_body", (w, d, h), (cx, cy, h / 2), rot=(0, 0, rot), mat=wall)
        # gable roof (ridge along local Y)
        hw = w / 2 + 0.18; hd = d / 2 + 0.22; rh = 1.25
        verts = [(-hw, -hd, h), (hw, -hd, h), (0, -hd, h + rh), (-hw, hd, h), (hw, hd, h), (0, hd, h + rh)]
        faces = [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]
        r = L.new_mesh_obj(f"{tag}_roof", verts, faces, mat=roofm, smooth=False)
        r.location = (cx, cy, 0); r.rotation_euler = (0, 0, rot)
        # windows on the side facing the camera (local -Y face)
        for k, (wx, wz) in enumerate(((-w * 0.24, h * 0.45), (w * 0.22, h * 0.45), (-w * 0.24, h * 0.78))):
            ox = wx * math.cos(rot) + (d / 2 + 0.012) * math.sin(rot)
            oy = wx * math.sin(rot) - (d / 2 + 0.012) * math.cos(rot)
            L.add_box(f"{tag}_win{k}", (w * 0.16, 0.02, h * 0.2), (cx + ox, cy + oy, wz), rot=(0, 0, rot), mat=winm)

    add_house("HouseA", 4.6, 16.0, 3.4, 3.8, 3.1, rad(-7))
    add_house("HouseB", 8.0, 21.5, 3.6, 4.0, 3.4, rad(-12))

    # far tree line, leaving the sunset gap open
    tree_mat = L.mat_foliage("FarTrees", c1=(0.007, 0.020, 0.009), c2=(0.026, 0.060, 0.022), rough=0.50, coat=0.08, bump=0.55, scale=2.2)
    rng = random.Random(55)
    for i, cx in enumerate([-10.5, -8.2, -6.1, -4.2, -2.5, 2.6, 4.4, 6.3, 8.4, 10.6, 12.8]):
        cy = rng.uniform(25.0, 30.0)
        sc = rng.uniform(1.9, 2.7)
        L.add_foliage_blob(f"FarTree_{i}", (cx, cy, rng.uniform(3.4, 4.6)), (sc * rng.uniform(1.0, 1.25), sc * rng.uniform(0.9, 1.1), sc * rng.uniform(1.15, 1.45)),
                           tree_mat, seed=60 + i, subdiv=2, bumps=0.35, lobes=22)
        L.add_cylinder(f"FarTrunk_{i}", (cx, cy, 0.0), (cx + rng.uniform(-0.2, 0.2), cy, rng.uniform(3.2, 4.0)), 0.15, L.mat_principled(f"BarkFar{i}", (0.02, 0.018, 0.015), 0.6), segments=10)

    # light warm haze behind the foreground only
    fog = L.mat_volume_scatter("DuskMist", density=0.0026, color=(0.98, 0.78, 0.60), anisotropy=0.55)
    L.add_volume_cube("DuskMistVol", (0.0, 17.0, 3.1), (22.0, 22.0, 7.0), fog)

    # lights
    L.add_sun("SettingSun", (0.13, -1.0, -0.22), 3.4, (1.0, 0.54, 0.27), angle=0.055)
    L.add_area("WarmFill", (1.4, -1.2, 1.6), (0.1, 1.2, 0.1), 2.0, 17.0, (1.0, 0.70, 0.46))
    L.add_area("SkyFill", (-2.6, 1.0, 2.2), (0.0, 1.5, 0.0), 3.0, 5.5, (0.92, 0.66, 0.55))

    # water FX
    water = L.mat_water("RainWater", emission=0.012)
    ripple_m = L.mat_ripple("RippleWater")
    r_sites = L.find_low_sites(raw, pz, (-1.0, 1.35), (0.05, 6.2), 12, seed=21, min_sep=0.42, threshold=0.0006)
    s_sites = L.find_low_sites(raw, pz, (-1.0, 1.35), (0.05, 5.8), 15, seed=22, min_sep=0.30, threshold=0.0006)
    print(f"[asphalt] puddle sites r={len(r_sites)} s={len(s_sites)}", flush=True)
    L.add_ripples("AsphaltRipples", r_sites, ripple_m, max_r=(0.10, 0.30), cycles=4, period=38, seed=41)
    L.add_splashes("AsphaltSplashes", s_sites, water, count_per_site=2, scale=(0.45, 0.95), seed=42)
    L.add_rain("AsphaltRain", (-1.25, 1.55), (-1.5, 5.2), 3.3, 0.0, count=210, speed=(6.0, 8.2),
               radius=(0.0022, 0.0042), aspect=(10.0, 16.0), wind=(0.17, 0.045), seed=43,
               mat=L.mat_water("RainWaterStreak", emission=0.018))

    L.add_camera((0.46, -2.30, 0.34), (0.04, 4.9, 0.70), lens=30.0, fstop=2.8,
                 pos1=(0.26, -1.62, 0.31), target1=(0.0, 5.35, 0.66), focus=(0.10, 1.25, 0.0),
                 mid=((0.36, -1.96, 0.325), (0.02, 5.12, 0.68), 80))
    return {"lens": 30, "puddle_sites": len(r_sites), "splash_sites": len(s_sites), "frames": L.RENDER_FRAMES}


# =========================================================================== scene 02  garden soil
def build_soil(s, mode, args):
    L.setup_render(samples=80, exposure=0.04, gpu=L.RENDER_GPU)
    L.world_hdri(A("hdris", "rosendal_park_sunset_puresky.hdr"), strength=0.54, rot_z=rad(-120), tint=(1.0, 0.88, 0.80))
    pz = -0.010

    def raw(x, y):
        base = 0.017 + 0.022 * L.fbm_xy(x, y, seed=41, octaves=3, base=2.1) + 0.008 * L.fbm_xy(x, y, seed=42, octaves=2, base=8.0)
        base -= 0.060 * L.gauss2(x, y, 0.38, 0.22, 0.28, 0.24)
        base -= 0.058 * L.gauss2(x, y, -0.50, 0.72, 0.30, 0.37)
        base -= 0.058 * L.gauss2(x, y, 0.04, 1.45, 0.34, 0.32)
        return base

    xs = np.linspace(-1.5, 1.5, 200)
    ys = np.linspace(-1.15, 3.1, 285)
    soil = L.mat_pbr_ground("WetGardenSoil", "brown_mud_03", scale=1.2, puddle_z=pz, soft=0.0010, wet=1.0,
                            darken=0.40, rough_mult=0.92, bump=0.95, bump_dist=0.045,
                            edge_noise=1.0, puddle_color=(0.018, 0.014, 0.010), puddle_rough=0.028,
                            tint=(0.92, 0.85, 0.78), mapping_scale=(1.25, 1.25, 1.0), rot_z=rad(22))
    L.make_ground("GardenSoil", xs, ys, raw, pz, soil)

    # clods (real geometry, wet soil material)
    clodm = L.mat_pbr("SoilClod", "brown_mud_03", scale=1.0, darken=0.66, rough_mult=1.0, bump=0.95, bump_dist=0.02,
                      wet=0.30, coat_rough=0.22, tint=(0.86, 0.70, 0.54), mapping_scale=(18, 18, 18), val=1.18)
    rng = random.Random(77)
    n_cl = 0
    for i in range(220):
        if n_cl >= 46:
            break
        cx = rng.uniform(-1.15, 1.25); cy = rng.uniform(-0.85, 2.2)
        if float(raw(cx, cy)) < pz + 0.005:
            continue
        r = rng.uniform(0.008, 0.026)
        zz = float(raw(cx, cy)) + r * 0.20
        o = L.add_ico(f"Clod_{i}", (cx, cy, zz), r, clodm, subdiv=2,
                      scale=(rng.uniform(0.95, 1.5), rng.uniform(0.85, 1.35), rng.uniform(0.34, 0.58)),
                      rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 6.28)))
        n_cl += 1
    pebble = L.mat_principled("WetPebble", color=(0.23, 0.21, 0.18), rough=0.34, coat=0.55, coat_rough=0.08)
    for i in range(26):
        cx = rng.uniform(-1.1, 1.2); cy = rng.uniform(-0.75, 1.9)
        r = rng.uniform(0.005, 0.014)
        L.add_ico(f"Pebble_{i}", (cx, cy, float(raw(cx, cy)) + r * 0.35), r, pebble, subdiv=1,
                  scale=(rng.uniform(0.9, 1.5), rng.uniform(0.8, 1.25), rng.uniform(0.45, 0.75)),
                  rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 6.28)))

    # seedlings with real leaves
    leafm = L.mat_leaf("SeedlingLeaf", base=(0.045, 0.16, 0.028), base2=(0.12, 0.27, 0.05),
                       rough=0.20, coat=0.7, veins=0.8, translucency=0.12, bump=0.26)
    stemm = L.mat_principled("SeedlingStem", color=(0.20, 0.28, 0.08), rough=0.35, coat=0.5)
    water_bead = L.mat_water("LeafBeads", rough=0.012)

    def add_seedling(tag, bx, by, height, yaw, seed):
        bz = float(raw(bx, by))
        pts = [(bx, by, bz), (bx + 0.004 * math.sin(seed), by, bz + height * 0.55), (bx + 0.008 * math.sin(seed * 2), by + 0.01, bz + height)]
        L.add_tube(f"{tag}_stem", pts, 0.0022, stemm, resolution=8, bevel_res=2, taper=[1.0, 0.85, 0.65])
        top = Vector(pts[-1])
        for k, (off, L_len, W_w, ya, pit) in enumerate([(0.0, 0.055, 0.025, 0.35, 0.42),
                                                        (0.0, 0.048, 0.022, 2.35, 0.18),
                                                        (0.0, 0.036, 0.018, 4.20, 0.55)]):
            ld = L.make_leaf_sheet(f"{tag}_leaf{k}", L_len, W_w, leafm, yaw=yaw + ya, pitch=pit, roll=0.1 * (k - 1),
                                   loc=(top.x, top.y, top.z - 0.005), curl=0.45, waves=0.12, serration=0.04,
                                   nu=9, nv=12, fold=0.28, seed=seed + k)
            # tiny bead near the leaf base
            if k < 2:
                wp = Vector((top.x, top.y, top.z)) + Vector((math.sin(yaw + ya) * 0.012, math.cos(yaw + ya) * 0.012, 0.008))
                L.add_uv_sphere(f"{tag}_bead{k}", wp, (0.0028, 0.0028, 0.0020), water_bead, segments=12, rings=8)

    add_seedling("SeedA", -0.20, 0.02, 0.115, 0.4, 3)
    add_seedling("SeedB", 0.12, 0.62, 0.135, 2.6, 8)
    add_seedling("SeedC", -0.18, 1.02, 0.10, 4.1, 11)

    # Poly Haven dandelions and ferns (wet)
    dand = L.import_gltf("dandelion_01/dandelion_01.gltf", loc=(0, 0, 0), height=0.33, name="DandelionBase", wet=0.55, coat_rough=0.05)
    dand_places = [
        ((-0.82, 1.05, float(raw(-0.82, 1.05))), 0.8, 1.0),
        ((0.62, 1.35, float(raw(0.62, 1.35))), 2.4, 0.82),
        ((-0.92, 2.15, 0.0), 4.0, 1.15),
        ((0.86, 2.15, 0.0), 1.2, 1.05),
        ((0.28, 2.55, 0.0), 5.2, 1.2),
        ((-0.35, 2.65, 0.0), 3.1, 1.25),
    ]
    L.duplicate_linked(dand, dand_places, name_prefix="Dandelion")
    bpy.data.objects.remove(dand, do_unlink=True)

    fern = L.import_gltf("fern_02/fern_02.gltf", loc=(0, 0, 0), height=0.40, name="FernBase", wet=0.65, coat_rough=0.045)
    fern_places = [
        ((-1.12, 0.70, float(raw(-1.12, 0.70))), 0.4, 1.2),
        ((-1.05, 1.55, 0.0), 2.3, 1.35),
        ((1.02, 0.82, float(raw(1.02, 0.82))), 3.7, 1.0),
        ((1.28, 1.85, 0.0), 1.1, 1.4),
        ((-0.42, 2.45, 0.0), 5.0, 1.3),
        ((0.55, 2.72, 0.0), 2.2, 1.45),
    ]
    L.duplicate_linked(fern, fern_places, name_prefix="GardenFern")
    bpy.data.objects.remove(fern, do_unlink=True)

    # wooden raised bed on the right and across the back
    wood = L.mat_pbr("WetBedWood", "weathered_planks", scale=1.0, darken=0.50, rough_mult=0.82, bump=0.55,
                     bump_dist=0.02, wet=0.95, tint=(0.86, 0.72, 0.58), add_noise_variation=0.12,
                     mapping_scale=(2.2, 0.55, 2.4), rot_z=rad(90))
    L.add_box("BedPlankA", (0.045, 4.15, 0.165), (1.10, 0.95, 0.045), rot=(0, 0, rad(-1.5)), mat=wood, bevel=0.008)
    L.add_box("BedPlankB", (0.045, 4.15, 0.165), (1.10, 0.95, 0.212), rot=(0, 0, rad(-1.5)), mat=wood, bevel=0.008)
    L.add_box("BedCap", (0.13, 4.20, 0.04), (1.085, 0.95, 0.312), rot=(0, 0, rad(-1.5)), mat=wood, bevel=0.012)
    L.add_box("BedBackA", (2.0, 0.045, 0.18), (0.05, 2.78, 0.04), mat=wood, bevel=0.008)
    L.add_box("BedBackB", (2.0, 0.045, 0.18), (0.05, 2.78, 0.22), mat=wood, bevel=0.008)
    # posts at the corner
    L.add_box("BedPost", (0.075, 0.075, 0.40), (1.10, 2.78, 0.14), mat=wood, bevel=0.01)

    # terracotta pot (Poly Haven, CC0), sitting in the bed
    pz_pot = float(raw(-0.74, 1.55))
    pot = L.import_gltf("planter_pot_clay/planter_pot_clay.gltf", loc=(-0.74, 1.55, pz_pot - 0.01), rot=(0, 0, rad(30)),
                        height=0.31, name="ClayPot", wet=0.7, rough_mult=0.86, coat_rough=0.055)
    # soil mound inside the pot and a small dandelion growing from it
    L.add_disc("PotSoil", 0.105, (-0.74, 1.55, pz_pot + 0.263), soil, segments=32)
    dand2 = L.import_gltf("dandelion_01/dandelion_01.gltf", loc=(-0.74, 1.55, pz_pot + 0.263), rot=(0, 0, rad(70)),
                          height=0.23, name="PotDandelion", wet=0.6, coat_rough=0.05)

    # background hedge blobs behind the bed (soft depth)
    hedge = L.mat_foliage("GardenHedge", c1=(0.010, 0.030, 0.010), c2=(0.040, 0.105, 0.026), rough=0.55, coat=0.06, scale=2.4, bump=0.65)
    rng = random.Random(88)
    for i in range(13):
        hx = -2.7 + i * 0.45 + rng.uniform(-0.14, 0.14)
        L.add_foliage_blob(f"Hedge_{i}", (hx, rng.uniform(4.3, 5.6), rng.uniform(0.30, 0.62)),
                           (rng.uniform(0.42, 0.62), rng.uniform(0.42, 0.62), rng.uniform(0.42, 0.66)), hedge, seed=90 + i, subdiv=2, bumps=0.32, lobes=18)

    # warm mist behind the bed
    fog = L.mat_volume_scatter("GardenMist", density=0.0055, color=(1.0, 0.82, 0.64), anisotropy=0.55)
    L.add_volume_cube("GardenMistVol", (0.0, 3.4, 1.35), (8.0, 4.4, 2.9), fog)

    # lights
    L.add_sun("WarmSun", (0.34, -0.82, -0.40), 3.8, (1.0, 0.60, 0.31), angle=0.045)
    L.add_area("GardenFill", (-1.1, -0.8, 1.5), (0.0, 0.5, 0.0), 1.8, 12.0, (1.0, 0.78, 0.58))
    L.add_area("GardenRim", (1.0, 1.9, 1.05), (-0.1, 0.45, 0.10), 1.2, 40.0, (1.0, 0.58, 0.28))

    # water FX
    water = L.mat_water("RainWater", emission=0.012)
    ripple_m = L.mat_ripple("RippleWater")
    r_sites = L.find_low_sites(raw, pz, (-0.95, 0.95), (-0.35, 2.0), 9, seed=51, min_sep=0.28, threshold=0.0005)
    s_sites = L.find_low_sites(raw, pz, (-0.95, 0.95), (-0.25, 1.6), 12, seed=52, min_sep=0.22, threshold=0.0005)
    print(f"[soil] puddle sites r={len(r_sites)} s={len(s_sites)}", flush=True)
    L.add_ripples("SoilRipples", r_sites, ripple_m, max_r=(0.06, 0.16), cycles=4, period=36, seed=53)
    L.add_splashes("SoilSplashes", s_sites, water, count_per_site=2, scale=(0.28, 0.62), seed=54)
    L.add_rain("SoilRain", (-0.8, 1.1), (-0.6, 2.3), 2.2, 0.0, count=130, speed=(5.2, 7.4),
               radius=(0.0015, 0.0030), aspect=(11.0, 17.0), wind=(0.10, 0.02), seed=55,
               mat=L.mat_water("RainWaterStreak", emission=0.010))

    L.add_camera((0.43, -1.66, 0.67), (-0.03, 0.43, 0.06), lens=40.0, fstop=2.4,
                 pos1=(0.35, -1.36, 0.57), target1=(-0.02, 0.38, 0.055), focus=(-0.14, 0.08, 0.10),
                 mid=((0.39, -1.51, 0.62), (-0.025, 0.405, 0.058), 80))
    return {"lens": 40, "puddle_sites": len(r_sites), "splash_sites": len(s_sites), "clods": n_cl}


# placeholder builders for scenes 3-7 (replaced below)
def _missing(name):
    def _b(s, mode, args):
        raise NotImplementedError(f"scene {name} not built yet")
    return _b


from petrichor_scene_porch import build_porch  # noqa: E402
from petrichor_scene_forest import build_forest  # noqa: E402
from petrichor_scene_window import build_window  # noqa: E402
from petrichor_scene_petals import build_petals  # noqa: E402
from petrichor_scene_steam import build_steam  # noqa: E402

BUILDERS = {
    "asphalt": build_asphalt,
    "soil": build_soil,
    "porch": build_porch,
    "forest": build_forest,
    "window": build_window,
    "petals": build_petals,
    "steam": build_steam,
}
