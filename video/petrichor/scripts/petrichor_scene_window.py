#!/usr/bin/env python3
"""Scene 05 - rain streaks on a window, warm lamp inside, blue dusk garden outside."""
from __future__ import annotations

import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

import petrichor_lib as L

rad = math.radians
PI = math.pi


def A(*parts):
    return Path(L.ASSETS).joinpath(*parts)


def _attach_baked(obj, mesh_fn, origin, rot_z):
    """Bake a locally-built mesh through a Z rotation + translation, object stays at origin."""
    mesh_fn(obj.data)
    m = Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Translation(origin)
    obj.data.transform(m)
    obj.location = (0, 0, 0)
    return obj


def build_window(s, mode, args):
    L.setup_render(samples=84, exposure=0.26, gpu=L.RENDER_GPU)
    L.world_hdri(A("hdris", "qwantani_dusk_2_puresky.hdr"), strength=0.50, rot_z=rad(-18))
    TF = L.RENDER_FRAMES
    table_z = 0.8025
    glass_y = 2.862
    wall_y = 2.93

    # ---------------------------------------------------------------- room shell
    plaster = L.mat_pbr("RoomPlaster", "beige_wall_001", scale=0.8, tint=(0.90, 0.82, 0.72), rough_mult=0.96,
                        wet=0.0, bump=0.25, bump_dist=0.01, mapping_scale=(0.55, 0.55, 0.55), add_noise_variation=0.10)
    floor_wood = L.mat_pbr("RoomFloorWood", "brown_planks_09", scale=0.9, darken=0.48, rough_mult=0.82, bump=0.5,
                           bump_dist=0.02, wet=0.12, tint=(0.80, 0.66, 0.52), mapping_scale=(1.0, 0.55, 1.0), add_noise_variation=0.1)
    trim_wood = L.mat_pbr("RoomTrimWood", "dark_wood", scale=1.0, darken=0.50, rough_mult=0.85, wet=0.20,
                          tint=(0.82, 0.70, 0.56), mapping_scale=(2.2, 2.2, 2.2))
    L.add_box("WallLeft", (1.15, 0.16, 2.95), (-1.425, wall_y, 1.475), mat=plaster)
    L.add_box("WallRight", (1.15, 0.16, 2.95), (1.825, wall_y, 1.475), mat=plaster)
    L.add_box("WallBelow", (2.10, 0.16, 0.78), (0.20, wall_y, 0.39), mat=plaster)
    L.add_box("WallAbove", (2.10, 0.16, 0.53), (0.20, wall_y, 2.685), mat=plaster)
    L.add_box("Baseboard", (4.6, 0.045, 0.12), (0.10, 2.84, 0.06), mat=trim_wood, bevel=0.01)
    L.add_plane("RoomFloor", 4.8, 6.2, (0.10, -0.25, 0.0), mat=floor_wood)
    L.add_plane("RoomCeiling", 4.8, 6.2, (0.10, -0.25, 2.95), rot=(rad(180), 0, 0), mat=plaster)
    L.add_box("SideWallL", (0.10, 6.2, 2.95), (-2.28, -0.25, 1.475), mat=plaster)

    # ---------------------------------------------------------------- window frame + glass
    fx0, fx1, fz0, fz1 = -0.85, 1.25, 0.78, 2.42
    fy = 2.815
    L.add_box("FrameL", (0.085, 0.11, fz1 - fz0 + 0.10), (fx0 - 0.02, fy, (fz0 + fz1) / 2), mat=trim_wood, bevel=0.008)
    L.add_box("FrameR", (0.085, 0.11, fz1 - fz0 + 0.10), (fx1 + 0.02, fy, (fz0 + fz1) / 2), mat=trim_wood, bevel=0.008)
    L.add_box("FrameT", (fx1 - fx0 + 0.12, 0.11, 0.085), (0.20, fy, fz1 + 0.02), mat=trim_wood, bevel=0.008)
    L.add_box("FrameB", (fx1 - fx0 + 0.12, 0.11, 0.085), (0.20, fy, fz0 - 0.02), mat=trim_wood, bevel=0.008)
    L.add_box("MullionV", (0.058, 0.075, fz1 - fz0), (0.20, fy, (fz0 + fz1) / 2), mat=trim_wood, bevel=0.006)
    mull_h = [1.33, 1.88]
    for i, zm in enumerate(mull_h):
        L.add_box(f"MullionH_{i}", (fx1 - fx0, 0.075, 0.052), (0.20, fy, zm), mat=trim_wood, bevel=0.006)
    L.add_box("WindowSill", (2.34, 0.20, 0.045), (0.20, 2.755, fz0 - 0.07), mat=trim_wood, bevel=0.014, segments=3)
    glass = L.mat_plastic_glass("WindowGlass")
    L.add_plane("WindowGlass", fx1 - fx0 - 0.02, fz1 - fz0 - 0.02, (0.20, glass_y, (fz0 + fz1) / 2), rot=(rad(90), 0, 0), mat=glass)

    # ---------------------------------------------------------------- curtains + rod
    linen = L.mat_cloth("LinenCurtain", "rough_linen", color=(0.84, 0.74, 0.60), scale=2.5, rough_mult=1.0,
                        wet=0.0, sheen=0.35, bump=0.55, mapping_scale=(5.0, 5.0, 5.0))

    def add_curtain(tag, x0, width, y0, z0, height, seed):
        us = np.linspace(0.0, 1.0, 30)
        vs = np.linspace(0.0, 1.0, 24)
        verts = []
        uvs = []
        for v in vs:
            for u in us:
                fold = 0.030 * math.sin(u * 17.0 + seed) * (0.35 + 0.65 * (1.0 - 0.3 * v))
                pinch = 0.06 * v
                xx = x0 + u * width * (1.0 - pinch * 0.25) + fold * 0.7
                yy = y0 + 0.030 * math.cos(u * 17.0 + seed + v * 1.5) + 0.012 * math.sin(v * 5.0 + u * 4.0)
                zz = z0 + v * height
                verts.append((xx, yy, zz))
                uvs.append((u * 2.2, v * 3.0))
        faces = []
        for j in range(len(vs) - 1):
            for i in range(len(us) - 1):
                a = j * len(us) + i
                faces.append((a, a + 1, a + len(us) + 1, a + len(us)))
        o = L.new_mesh_obj(tag, verts, faces, mat=linen, smooth=True, uvs=uvs)
        sol = o.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.0025
        return o

    add_curtain("CurtainL", -1.06, 0.45, 2.735, 0.70, 1.86, 0.6)
    add_curtain("CurtainR", 1.00, 0.50, 2.735, 0.70, 1.86, 2.1)
    rod = L.mat_principled("CurtainRod", color=(0.05, 0.045, 0.04), rough=0.32, metallic=0.85, coat=0.4)
    L.add_cylinder("CurtainRod", (-1.25, 2.73, 2.565), (1.70, 2.73, 2.565), 0.018, rod, segments=18)
    L.add_uv_sphere("CurtainFinialL", (-1.27, 2.73, 2.565), (0.035, 0.035, 0.035), rod, segments=16, rings=10)
    L.add_uv_sphere("CurtainFinialR", (1.72, 2.73, 2.565), (0.035, 0.035, 0.035), rod, segments=16, rings=10)

    # ---------------------------------------------------------------- water beads + runners on the glass
    water_glass = L.mat_water("WindowDropletWater", rough=0.01, emission=0.045)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for f in bm.faces:
        f.smooth = True
    bead_mesh = bpy.data.meshes.new("BeadUnitMesh")
    bm.to_mesh(bead_mesh); bm.free()
    bead_mesh.materials.append(water_glass)

    def add_bead(name, loc, scale, rot=(0, 0, 0)):
        o = bpy.data.objects.new(name, bead_mesh)
        bpy.context.collection.objects.link(o)
        o.location = loc; o.scale = scale; o.rotation_euler = rot
        return o

    rng = random.Random(505)
    n_static = 0
    tries = 0
    while n_static < 420 and tries < 6000:
        tries += 1
        xx = rng.uniform(fx0 + 0.03, fx1 - 0.03)
        zz = rng.uniform(fz0 + 0.03, fz1 - 0.03)
        if abs(xx - 0.20) < 0.05:
            continue
        if any(abs(zz - zm) < 0.045 for zm in mull_h):
            continue
        if n_static < 70:
            r = rng.uniform(0.0055, 0.0110)
        else:
            r = rng.uniform(0.0018, 0.0052) * (1.0 if rng.random() > 0.12 else 1.7)
        if xx < -0.64 or xx > 1.02:
            r *= 0.55
        # a few vertical clusters where beads gather
        add_bead(f"GlassBead_{n_static}", (xx, glass_y - 0.006, zz), (r, r * 0.34, r * rng.uniform(1.0, 1.35)),
                 rot=(0, rng.uniform(-0.25, 0.25), 0))
        n_static += 1

    z_bot, z_top = fz0 + 0.06, fz1 - 0.06
    for i in range(13):
        xx = rng.uniform(fx0 + 0.08, fx1 - 0.08)
        if abs(xx - 0.20) < 0.07:
            xx += 0.16
        r = rng.uniform(0.0060, 0.0105)
        speed = rng.uniform(0.30, 0.62)
        travel = speed * (TF / 30.0) * 0.75
        z0 = rng.uniform(z_bot + travel + 0.02, z_top)
        root = bpy.data.objects.new(f"RunnerRoot_{i}", None)
        bpy.context.collection.objects.link(root)
        root.location = (xx, glass_y - 0.013, z0)
        root.empty_display_size = 0.01
        add_bead(f"RunnerHead_{i}", (0, 0, 0), (r * 1.15, r * 0.5, r * 1.45)).parent = root
        phase = rng.uniform(0, 6.28)
        for k in range(1, 9):
            rr = r * (1.0 - 0.065 * k)
            off = 0.014 * k * (1.0 - 0.02 * k)
            wig = 0.0022 * math.sin(k * 1.1 + phase) * k * 0.4
            b = add_bead(f"RunnerTail_{i}_{k}", (wig, 0.002 * k, off), (rr, rr * 0.45, rr * 2.0))
            b.parent = root
        root.keyframe_insert("location", frame=1)
        root.location = (xx, glass_y - 0.013, z0 - travel)
        root.keyframe_insert("location", frame=TF)
        try:
            for fc in root.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except Exception:
            pass
    print(f"[window] static beads={n_static}", flush=True)

    # ---------------------------------------------------------------- exterior dusk garden
    yard = L.mat_pbr("NightGardenGround", "forrest_ground_01", scale=0.5, darken=0.30, wet=1.0, rough_mult=0.82,
                     bump=0.5, bump_dist=0.03, tint=(0.55, 0.62, 0.56), mapping_scale=(0.5, 0.5, 1.0))
    L.add_box("NightGarden", (16.0, 11.0, 0.10), (0.0, 8.6, -0.17), mat=yard)
    hedge = L.mat_foliage("NightHedge", c1=(0.010, 0.026, 0.016), c2=(0.040, 0.085, 0.036), rough=0.30, coat=0.48, scale=1.6)
    for i in range(10):
        hx = -3.0 + i * 0.66 + rng.uniform(-0.18, 0.18)
        L.add_foliage_blob(f"NightHedge_{i}", (hx, rng.uniform(4.9, 6.0), rng.uniform(0.25, 0.72)),
                           (rng.uniform(0.60, 0.95), rng.uniform(0.65, 1.0), rng.uniform(0.6, 0.95)), hedge, seed=520 + i, subdiv=2, bumps=0.4)
    trunk_m = L.mat_principled("NightTreeTrunk", color=(0.022, 0.020, 0.018), rough=0.62, coat=0.3)
    for i, (tx, ty, th, ts) in enumerate([(-1.55, 7.4, 5.6, 2.3), (0.35, 8.6, 6.2, 2.6), (1.95, 7.8, 5.8, 2.4)]):
        L.add_cylinder(f"NightTreeTrunk_{i}", (tx, ty, -0.2), (tx, ty, th), 0.20, trunk_m, radius2=0.11, segments=12)
        L.add_foliage_blob(f"NightCanopy_{i}", (tx + 0.2, ty, th - 0.6), (ts, ts * 0.85, ts * 1.05), hedge, seed=530 + i, subdiv=2, bumps=0.42)
    garden_lamp = L.mat_emission("GardenLampGlobe", (1.0, 0.62, 0.30), 45.0)
    L.add_uv_sphere("GardenLampGlobe", (1.25, 6.6, 1.42), (0.050, 0.050, 0.060), garden_lamp, segments=18, rings=12)
    L.add_cylinder("GardenLampPost", (1.25, 6.6, -0.1), (1.25, 6.6, 1.36), 0.022, rod, segments=12)
    L.add_point("GardenLampGlow", (1.25, 6.5, 1.40), 16.0, (1.0, 0.60, 0.30), radius=0.09)

    fog = L.mat_volume_scatter("NightGardenMist", density=0.016, color=(0.42, 0.50, 0.68), anisotropy=0.52)
    L.add_volume_cube("NightMistVol", (0.0, 6.9, 2.1), (12.0, 7.6, 4.7), fog)
    L.add_area("DuskSkyLight", (0.5, 6.2, 3.4), (0.2, 2.86, 1.5), 3.2, 360.0, (0.46, 0.60, 1.0))

    # ---------------------------------------------------------------- table, lamp, books, mug, plant
    wood = L.mat_pbr("TableWood", "dark_wood", scale=1.0, darken=0.46, rough_mult=0.78, bump=0.45, bump_dist=0.015,
                     wet=0.35, tint=(0.82, 0.68, 0.52), mapping_scale=(1.8, 1.8, 1.8), add_noise_variation=0.1)
    L.add_box("TableTop", (1.26, 0.56, 0.045), (0.20, 2.22, 0.78), mat=wood, bevel=0.012)
    for i, (lx, ly) in enumerate([(-0.36, 1.99), (0.76, 1.99), (-0.36, 2.45), (0.76, 2.45)]):
        L.add_box(f"TableLeg_{i}", (0.055, 0.055, 0.78), (lx, ly, 0.39), mat=wood, bevel=0.008)

    brass = L.mat_principled("LampBrass", color=(0.62, 0.43, 0.18), rough=0.26, metallic=1.0, coat=0.3, coat_rough=0.08)
    lx, ly = -0.27, 2.22
    L.add_cylinder("LampFoot", (lx, ly, table_z), (lx, ly, table_z + 0.035), 0.105, brass, radius2=0.095, segments=32)
    L.add_uv_sphere("LampUrn", (lx, ly, table_z + 0.135), (0.080, 0.080, 0.110), brass, segments=28, rings=18)
    L.add_cylinder("LampStem", (lx, ly, table_z + 0.21), (lx, ly, table_z + 0.30), 0.016, brass, segments=18)
    L.add_cylinder("LampSocket", (lx, ly, table_z + 0.29), (lx, ly, table_z + 0.33), 0.026, brass, segments=18)
    L.add_uv_sphere("LampBulb", (lx, ly, table_z + 0.345), (0.040, 0.040, 0.052), L.mat_emission("LampBulbGlow", (1.0, 0.62, 0.30), 32.0), segments=20, rings=12)
    shade_m = L.mat_principled("LampShade", color=(0.92, 0.74, 0.50), rough=0.72, emission=(1.0, 0.52, 0.25),
                               emission_strength=1.35, coat=0.05)
    n_th, n_tz = 44, 14
    verts = []; uvs = []
    for j in range(n_tz + 1):
        t = j / n_tz
        rr = 0.115 + 0.095 * ((1.0 - t) ** 0.85)
        for k in range(n_th):
            th = 2 * PI * k / n_th
            verts.append((lx + rr * math.cos(th), ly + rr * math.sin(th), table_z + 0.235 + 0.265 * t))
            uvs.append((k / n_th, t))
    faces = []
    for j in range(n_tz):
        for k in range(n_th):
            a = j * n_th + k
            b = j * n_th + (k + 1) % n_th
            faces.append((a, b, b + n_th, a + n_th))
    L.new_mesh_obj("LampShadeMesh", verts, faces, mat=shade_m, smooth=True, uvs=uvs)
    L.add_point("LampGlow", (lx, ly - 0.02, table_z + 0.34), 34.0, (1.0, 0.57, 0.29), radius=0.055)

    # stacked cloth-bound books
    book_specs = [("BookGreen", (0.33, 0.225, 0.046), (0.14, 2.27), 0.045, (0.10, 0.20, 0.13)),
                  ("BookWine", (0.30, 0.210, 0.040), (0.135, 2.255), 3.5, (0.28, 0.065, 0.055)),
                  ("BookOchre", (0.27, 0.195, 0.036), (0.15, 2.26), 8.0, (0.46, 0.31, 0.10))]
    bz = table_z
    for i, (nm, size, (bx, by), rz, col) in enumerate(book_specs):
        cm = L.mat_principled(nm + "Cloth", color=col, rough=0.78, sheen=0.3)
        L.add_box(nm, size, (bx, by, bz + size[2] / 2), rot=(0, 0, rad(rz)), mat=cm, bevel=0.007)
        pm = L.mat_principled(nm + "Pages", color=(0.80, 0.74, 0.62), rough=0.9)
        L.add_box(nm + "_pages", (size[0] - 0.018, size[1] - 0.022, size[2] - 0.014), (bx, by - 0.006, bz + size[2] / 2),
                  rot=(0, 0, rad(rz)), mat=pm)
        bz += size[2]

    # mug with steam
    cer = L.mat_principled("TeaMugCeramic", color=(0.42, 0.50, 0.48), rough=0.22, coat=0.75, coat_rough=0.04)
    mx, my = 0.56, 2.06
    bm2 = bmesh.new()
    bmesh.ops.create_cone(bm2, cap_ends=True, cap_tris=False, segments=28, radius1=0.043, radius2=0.048, depth=0.095)
    mug = L.bm_to_obj("TeaMug", bm2, mat=cer, smooth=True)
    mug.location = (mx, my, table_z + 0.048)
    L.add_disc("TeaSurface", 0.041, (mx, my, table_z + 0.090), L.mat_principled("TeaMat", (0.085, 0.038, 0.014), rough=0.10, coat=0.8), segments=28)
    hp = [(mx + 0.042 + 0.034 * math.cos(a), my, table_z + 0.055 + 0.034 * math.sin(a)) for a in np.linspace(-1.4, 1.4, 12)]
    L.add_tube("TeaMugHandle", hp, 0.0072, cer, resolution=8, bevel_res=3)
    steam_m = L.mat_volume_noise("TeaSteam", density=3.2, color=(0.98, 0.95, 0.90), scale=4.0, detail=3.5, rough=0.55,
                                 distortion=0.8, ramp_lo=0.44, ramp_hi=0.72, anisotropy=0.35,
                                 rise_amount=2.2, fade_edges=(0.02, 0.20, 0.62, 0.99), anim_frames=TF)
    L.add_volume_cube("TeaSteamVol", (mx, my, table_z + 0.095 + 0.17), (0.22, 0.22, 0.36), steam_m)

    plant = L.import_gltf("potted_plant_01/potted_plant_01.gltf", loc=(0.78, 2.39, table_z), rot=(0, 0, rad(205)),
                          height=0.37, name="TablePlant", wet=0.22, rough_mult=0.92, coat_rough=0.08)

    # ---------------------------------------------------------------- armchair, cushion, knitted throw, rug
    chair_loc = (0.80, 1.16, 0.0)
    chair_rot = rad(-138)
    chair = L.import_gltf("mid_century_lounge_chair/mid_century_lounge_chair.gltf", loc=chair_loc, rot=(0, 0, chair_rot),
                          height=0.96, name="LoungeChair", wet=0.18, rough_mult=0.86, coat_rough=0.10)
    throw_mat = L.mat_cloth("WineWoolThrow", "knitted_fleece", color=(0.62, 0.21, 0.13), scale=2.2, rough_mult=0.95,
                            wet=0.0, sheen=0.5, bump=0.75, mapping_scale=(6.0, 6.0, 6.0))
    cushion = L.add_box("ChairCushion", (0.40, 0.125, 0.36), (0.02, 0.27, 0.61), rot=(rad(-14), 0, 0), mat=throw_mat,
                        bevel=0.05, segments=4, smooth=True)
    _attach_baked(cushion, lambda me: None, chair_loc, chair_rot)

    # folds of a throw over the front of the seat
    us = np.linspace(-1.0, 1.0, 22)
    vs = np.linspace(0.0, 1.0, 24)
    verts = []
    for v in vs:
        for u in us:
            xx = 0.02 + u * 0.20 + 0.012 * math.sin(v * 12.0 + u * 4.0)
            if v < 0.45:
                t = v / 0.45
                yy = 0.08 - 0.40 * t
                zz = 0.455 - 0.005 * t + 0.012 * math.sin(u * 15.0) * (0.3 + 0.7 * t)
            else:
                t = (v - 0.45) / 0.55
                yy = -0.32 - 0.045 * math.sin(t * 2.4) - 0.015 * t
                zz = 0.450 - 0.34 * (t ** 0.92) + 0.016 * math.sin(u * 14.0 + 0.7) * (0.35 + 0.65 * t)
            verts.append((xx, yy, zz))
    faces = []
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            a = j * len(us) + i
            faces.append((a, a + 1, a + len(us) + 1, a + len(us)))
    throw = L.new_mesh_obj("ChairThrow", verts, faces, mat=throw_mat, smooth=True)
    sol = throw.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.010
    _attach_baked(throw, lambda me: None, chair_loc, chair_rot)

    rug_m = L.mat_cloth("WoolRug", "knitted_fleece", color=(0.46, 0.20, 0.13), scale=2.4, rough_mult=1.0,
                        wet=0.0, sheen=0.45, bump=0.6, mapping_scale=(2.6, 2.6, 2.6))
    L.add_box("FloorRug", (2.35, 2.0, 0.014), (0.38, 1.02, 0.008), rot=(0, 0, rad(2.5)), mat=rug_m, bevel=0.10, segments=4, smooth=True)

    # ---------------------------------------------------------------- lights
    L.add_area("RoomWarmFill", (0.15, -1.7, 2.55), (0.10, 1.7, 0.80), 1.6, 26.0, (1.0, 0.65, 0.42))
    L.add_area("LampBounce", (-0.35, 2.72, 1.35), (0.10, 1.25, 0.55), 1.0, 16.0, (1.0, 0.58, 0.32))
    L.add_area("WindowCoolKick", (0.9, 2.60, 2.25), (0.45, 1.6, 0.85), 0.9, 12.0, (0.52, 0.66, 1.0))

    # outside rain
    L.add_rain("GardenRain", (-1.6, 2.0), (3.15, 6.6), 3.1, 0.1, count=230, speed=(6.2, 8.4),
               radius=(0.0026, 0.0050), aspect=(11.0, 16.0), wind=(0.24, 0.02), seed=560,
               mat=L.mat_water("GardenRainStreak", emission=0.055))

    L.add_camera((0.68, -2.70, 1.40), (-0.08, 2.55, 1.24), lens=38.0, fstop=3.2,
                 pos1=(0.58, -2.18, 1.35), target1=(-0.08, 2.62, 1.22), focus=(0.05, 2.84, 1.55),
                 mid=((0.63, -2.44, 1.375), (-0.08, 2.585, 1.23), 80))
    return {"lens": 38, "beads": n_static, "runners": 13}
