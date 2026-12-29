"""3D plate: sunrise raceway algae farm, aerial view (1080x1920)."""
from __future__ import annotations

import math
import random

import bpy
from s3d_common import *


def _make_pond(root, name, cx, cy, length, width, mats, rot=0.0, wheel=False, rim=True):
    rim_m, water_m, steel_m, dark_m = mats
    bpy.ops.object.empty_add(location=(cx, cy, 0))
    g = bpy.context.object
    g.name = name
    g.rotation_euler = (0, 0, rot)
    # water surface
    w = add_plane(name + "_water", (width, length), (0, 0, 0.27), water_m, parent=g)
    # central divider island with rounded ends
    add_cube(name + "_isl", (width * 0.085, length * 0.80, 0.24), (0, 0, 0.33), rim_m, bevel=0.05, parent=g)
    for sy in (-1, 1):
        add_cube(name + f"_islcap{sy}", (width * 0.085, width * 0.16, 0.24), (0, sy * length * 0.40, 0.33), rim_m, bevel=0.08, parent=g)
    # outer bund walls
    outer = rim_m
    for sx in (-1, 1):
        add_cube(name + f"_wall{sx}", (0.10, length + 0.22, 0.34), (sx * (width / 2 + 0.05), 0, 0.21), outer, bevel=0.025, parent=g)
    for sy in (-1, 1):
        add_cube(name + f"_end{sy}", (width + 0.20, 0.10, 0.34), (0, sy * (length / 2 + 0.05), 0.21), outer, bevel=0.025, parent=g)
    # dark inner liner rim
    for sx in (-1, 1):
        add_cube(name + f"_liner{sx}", (0.035, length - 0.02, 0.03), (sx * (width / 2 - 0.02), 0, 0.30), dark_m, parent=g)
    if wheel:
        # paddle wheel across the right-hand channel near the camera
        wx = width * 0.30
        wy = -length * 0.30
        bpy.ops.object.empty_add(location=(wx, wy, 0.34))
        wg = bpy.context.object
        wg.name = name + "_wheel"
        wg.parent = g
        add_cyl("hub", 0.065, width * 0.34, (0, 0, 0), steel_m, rot=(0, math.radians(90), 0), verts=32, bevel=0.01, parent=wg)
        add_cyl("drum", 0.30, width * 0.28, (0, 0, 0), steel_m, rot=(0, math.radians(90), 0), verts=32, parent=wg)
        for k in range(8):
            a = k * math.pi / 4
            blade = add_cube(f"blade{k}", (width * 0.33, 0.035, 0.24), (0, 0.37 * math.cos(a), 0.37 * math.sin(a)),
                             dark_m if k % 2 else steel_m, rot=(a, 0, 0), bevel=0.008, parent=wg)
            # support arms
            add_cube(f"arm{k}", (0.035, 0.34, 0.035), (width * 0.145, 0.20 * math.cos(a), 0.20 * math.sin(a)),
                     steel_m, rot=(a, 0, 0), parent=wg)
        # motor housing and pipe on the bund
        add_cube(name + "_motor", (0.42, 0.34, 0.30), (width / 2 + 0.34, wy, 0.48), dark_m, bevel=0.04, parent=g)
        add_cyl(name + "_pump", 0.10, 0.55, (width / 2 + 0.30, wy + 0.42, 0.42), steel_m, rot=(math.radians(90), 0, 0), verts=24, parent=g)
        # white foam / splash
        add_cyl(name + "_foamring", 0.45, 0.02, (wx, wy, 0.292), white_foam_mat(), verts=40, parent=g)
    return g


_foam = None


def white_foam_mat():
    global _foam
    if _foam is None:
        _foam = principled("Foam", (0.86, 0.93, 0.86, 1), rough=0.75, metal=0.0,
                           **{"Subsurface Weight": 0.3, "Subsurface Radius": (0.1, 0.1, 0.1)})
    return _foam


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    hdri = ctx["hdri"] / "belfast_sunset_puresky_8k.hdr"
    make_world(scene, hdr=hdri, env_strength=0.52, rot_z=3.55, cam_strength=0.60)
    scene.view_settings.exposure = -0.58
    scene.view_settings.look = "AgX - Medium High Contrast"

    # materials
    earth = noise_material("Earth", (0.014, 0.013, 0.011), (0.040, 0.036, 0.028), scale=1.6, rough=0.95, bump=0.55)
    rim = noise_material("Bund", (0.11, 0.105, 0.092), (0.24, 0.22, 0.185), scale=11.0, rough=0.86, bump=0.34)
    dark = principled("Liner", (0.012, 0.014, 0.013, 1), rough=0.4, metal=0.1)
    steel = principled("Steel", (0.48, 0.50, 0.50, 1), rough=0.26, metal=0.9,
                       **{"Coat Weight": 0.3, "Coat Roughness": 0.15})
    water = noise_material("CultureWater", (0.002, 0.070, 0.016), (0.008, 0.190, 0.036), scale=1.9, rough=0.22, bump=0.45,
                           coat=0.22, metal=0.0, detail=5.0, emission=(0.004, 0.105, 0.022), emission_strength=0.34)
    nt = water.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["IOR"].default_value = 1.22
    if "Coat Roughness" in b.inputs:
        b.inputs["Coat Roughness"].default_value = 0.10
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.30

    # distant hills silhouette for depth on the horizon
    hill = principled("Hill", (0.035, 0.040, 0.036, 1), rough=0.95, metal=0.0)
    for i, (hx, hy, hw, hh) in enumerate([(-22, 52, 26, 3.4), (-2, 56, 22, 2.4), (20, 53, 30, 4.0), (38, 55, 26, 3.0)]):
        add_sphere(f"Hill{i}", 1.0, (hx, hy, -0.4), hill, scale=(hw, 9.0, hh), segs=32, rings=16)
    # site ground
    add_plane("Ground", (90, 110), (0, 22, 0.0), earth)
    # service paths between ponds
    path_m = noise_material("Path", (0.26, 0.25, 0.23), (0.40, 0.38, 0.34), scale=14.0, rough=0.9, bump=0.3)
    for x in (-2.35, 2.35):
        add_cube(f"Path{x}", (0.34, 42, 0.03), (x, 12, 0.015), path_m)

    mats = (rim, water, steel, dark)
    _foam = None
    # main raceway + neighbours receding into the sunrise
    _make_pond(scene, "PondMain", 0.0, 3.6, 13.5, 2.75, mats, rot=math.radians(-4), wheel=True)
    _make_pond(scene, "PondLeft", -4.15, 6.2, 12.5, 2.5, mats, rot=math.radians(-4))
    _make_pond(scene, "PondRight", 4.25, 7.0, 13.0, 2.6, mats, rot=math.radians(-4))
    _make_pond(scene, "PondFarA", -2.2, 18.5, 12.0, 2.6, mats, rot=math.radians(-4))
    _make_pond(scene, "PondFarB", 2.1, 20.5, 12.5, 2.7, mats, rot=math.radians(-4))
    _make_pond(scene, "PondFarC", 6.7, 21.5, 11.0, 2.4, mats, rot=math.radians(-4))
    _make_pond(scene, "PondFarD", -6.5, 20.0, 11.0, 2.4, mats, rot=math.radians(-4))

    # control cabin on the left bank with warm glowing windows
    cab = noise_material("CabinWall", (0.42, 0.39, 0.33), (0.62, 0.58, 0.49), scale=9.0, rough=0.8, bump=0.2)
    roof = principled("CabinRoof", (0.05, 0.06, 0.055, 1), rough=0.55, metal=0.4)
    glow, _ = emission_mat("WindowGlow", (1.0, 0.66, 0.32), 4.0)
    bx, by = -2.25, 10.2
    add_cube("Cabin", (2.2, 1.7, 1.55), (bx, by, 0.775), cab, bevel=0.03)
    add_cube("CabinRoof", (2.42, 1.92, 0.12), (bx, by, 1.62), roof, bevel=0.03, rot=(0.10, 0, 0))
    add_cube("CabinWin1", (0.72, 0.03, 0.62), (bx - 0.48, by - 0.87, 0.95), glow)
    add_cube("CabinWin2", (0.72, 0.03, 0.62), (bx + 0.48, by - 0.87, 0.95), glow)
    add_cube("CabinDoor", (0.42, 0.04, 1.12), (bx + 0.02, by - 0.87, 0.60), roof)
    add_cube("CabinPipe", (0.16, 0.16, 1.35), (bx - 1.05, by + 0.2, 0.68), steel)
    add_cube("CabinTank", (0.75, 0.75, 0.75), (bx + 1.35, by + 0.15, 0.38), steel, bevel=0.06)
    add_point("CabinLight", (bx, by - 1.3, 1.2), 35.0, (1.0, 0.62, 0.30), radius=0.3)

    # vertical culture tanks and pipework in the right foreground
    tank_m = principled("Tank", (0.68, 0.72, 0.69, 1), rough=0.32, metal=0.35, **{"Coat Weight": 0.4})
    for i, (tx, ty) in enumerate([(2.25, -0.4), (2.95, -0.3), (3.65, -0.15)]):
        add_cyl(f"Tank{i}", 0.30, 1.15, (tx, ty, 0.58), tank_m, verts=32, bevel=0.04)
        add_cyl(f"TankCap{i}", 0.20, 0.10, (tx, ty, 1.19), steel, verts=24)
        add_cyl(f"TankPipe{i}", 0.055, 1.5, (tx, ty + 0.42, 0.55), steel, rot=(0, math.radians(90 - i * 8), 0), verts=16)
    # small hoop greenhouse frame over part of the left pond
    arc_m = principled("Hoop", (0.75, 0.78, 0.75, 1), rough=0.35, metal=0.7)
    film = principled("Film", (0.85, 0.88, 0.82, 1), rough=0.15, metal=0.0,
                      **{"Transmission Weight": 0.82, "IOR": 1.2, "Coat Weight": 0.2})
    for k in range(5):
        gy = 1.4 + k * 1.75
        bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.035, major_segments=48, minor_segments=8,
                                         location=(-4.15, gy, 0.30), rotation=(math.radians(90), 0, 0))
        arc = bpy.context.object
        arc.name = f"Hoop{k}"
        arc.scale = (1.0, 1.0, 0.62)
        arc.data.materials.append(arc_m)
        arc.rotation_euler = (math.radians(90), 0, 0)
        # scale along local axes so the arch is tall and elliptical: done via scale before? simple rotation keeps shape
    add_cube("HoopFilmTop", (2.3, 8.6, 0.03), (-4.15, 5.0, 1.15), film)
    for sx in (-1, 1):
        add_cube(f"HoopFilmSide{sx}", (0.03, 8.6, 0.86), (-4.15 + sx * 1.2, 5.0, 0.72), film)

    # foam blobs around the paddle wheel on the main pond (world position from pond rotation)
    ang = math.radians(-4)
    wx0, wy0 = 0.30 * 2.75, -0.30 * 13.5
    wx = 0.0 + wx0 * math.cos(ang) - wy0 * math.sin(ang)
    wy = 3.6 + wx0 * math.sin(ang) + wy0 * math.cos(ang)
    rng = random.Random(5)
    foam_m = white_foam_mat()
    for i in range(24):
        a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0.16, 0.52)
        ob = add_sphere(f"Splash{i}", rng.uniform(0.02, 0.065), (wx + rr * math.cos(a) * 0.8, wy + rr * math.sin(a) * 1.5, 0.30 + rng.uniform(0.0, 0.08)),
                        foam_m, scale=(1, 1, rng.uniform(0.6, 1.1)), segs=12, rings=8)
        ob.visible_shadow = False

    # low warm sun, golden haze, soft warm front key
    add_sun("Sun", (-7.0, 34.0, 4.0), (0.0, 4.0, 0.0), 4.0, (1.0, 0.52, 0.24), angle_deg=2.0)
    add_area("WarmKey", (-8.0, -4.0, 6.5), (0.2, 3.5, 0.0), 300.0, (1.0, 0.70, 0.46), size=5.0)
    add_area("GreenFill", (0.5, 0.5, 8.0), (0.0, 4.5, 0.3), 160.0, (0.55, 1.0, 0.72), size=7.0)
    # visible sun disc at the horizon
    sunm, _ = emission_mat("SunDisc", (1.0, 0.30, 0.06), 3.2)
    add_sphere("SunDisc", 1.25, (-8.4, 42.0, 3.0), sunm, segs=24, rings=12).visible_shadow = False
    add_volume(scene, "Haze", (40.0, 70.0, 14.0), (0, 24, 4.0), 0.0020, color=(1.0, 0.64, 0.34), anisotropy=0.55)
    add_point("CabinSpill", (-2.2, 8.9, 0.8), 30.0, (1.0, 0.62, 0.30), radius=0.3)

    # camera: elevated three-quarter view, sunrise above the horizon, main pond leading line
    make_camera(scene, lens=38, fstop=5.6, focus_point=(0.45, -0.8, 0.35),
                loc=(1.75, -6.6, 2.20), target=(0.10, 4.2, 0.50))

    scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["pond"]
    scene.frame_set(1)
    log("pond built")
