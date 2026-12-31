"""3D plate: extruded glossy SPIRULINA wordmark on a dark mirror floor (end card)."""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector
from s3d_common import *


def _wordmark(scene, text, font_path, mat, width_target=2.18, loc=(0.0, 0.0, 1.05), zrot=0.0):
    cu = bpy.data.curves.new("WordmarkCurve", "FONT")
    cu.body = text
    cu.font = bpy.data.fonts.load(str(font_path))
    cu.size = 1.0
    cu.fill_mode = "BOTH"
    cu.extrude = 0.0
    cu.bevel_depth = 0.0
    cu.resolution_u = 10
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    if hasattr(cu, "space_character"):
        cu.space_character = 1.06
    ob = bpy.data.objects.new("Wordmark", cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    # stand the text upright facing the camera (-Y)
    ob.rotation_euler = (math.radians(90), 0, zrot)
    bpy.context.view_layer.update()
    # normalise width to fit the portrait frame
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs = [p.x for p in bb]
    w = max(xs) - min(xs)
    s = width_target / max(w, 1e-6)
    ob.scale = (s, s, s)
    bpy.context.view_layer.update()
    # convert the filled 2D text to a mesh, then solidify + bevel for clean solid extrusion
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.15 * s * 2.2
    sol.offset = 0.0
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.020 * s * 2.2
    bev.segments = 4
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(40)
    bpy.context.view_layer.update()
    # re-centre after modifiers
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    cx = (min(p.x for p in bb) + max(p.x for p in bb)) / 2
    cz = (min(p.z for p in bb) + max(p.z for p in bb)) / 2
    ob.location.x += loc[0] - cx
    ob.location.z += loc[2] - cz
    ob.location.y = loc[1]
    return ob


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    make_world(scene, bg_color=(0.0015, 0.006, 0.0045), bg_strength=0.35)
    scene.view_settings.exposure = -0.15

    # gloss floor and dark matte backdrop
    floor = principled("MirrorFloor", (0.005, 0.022, 0.016, 1), rough=0.075, metal=0.55,
                       **{"Coat Weight": 0.6, "Coat Roughness": 0.04, "IOR": 1.5})
    wall = noise_material("BackWall", (0.0025, 0.008, 0.0055), (0.006, 0.020, 0.014), scale=1.2, rough=0.88, bump=0.0)
    add_plane("Floor", (40, 40), (0, 0, 0), floor)
    add_plane("BackWall", (30, 18), (0, 4.0, 3.0), wall, rot=(math.radians(90), 0, 0))

    # glossy green extruded wordmark
    green = principled("LogoGreen", (0.008, 0.22, 0.058, 1), rough=0.30, metal=0.10,
                       **{"Coat Weight": 0.45, "Coat Roughness": 0.09, "Specular IOR Level": 0.55,
                          "Emission Color": (0.008, 0.20, 0.052, 1), "Emission Strength": 0.20})
    logo = _wordmark(scene, "SPIRULINA", ctx["fonts"] / "Anton-Regular.ttf", green, width_target=2.24, loc=(0.0, 0.0, 1.06), zrot=math.radians(8))

    # glowing helix accent hovering above the wordmark (the organism's signature shape)
    lime, _ = emission_mat("HelixLime", (0.36, 1.0, 0.20), 2.8)
    # axis along X: build local-Z helix then rotate 90 deg about Y
    add_helix("LogoHelix", (-0.02, 0.12, 1.86), 0.070, 1.55, 3.4, 0.016, lime,
              rot=(0, math.radians(90), 0), phase=0.4, tilt_wobble=0.0, n=200)
    # a smaller secondary strand
    add_helix("LogoHelix2", (0.10, 0.22, 1.86), 0.050, 1.15, 2.7, 0.011, lime,
              rot=(0, math.radians(90), 0), phase=2.2, tilt_wobble=0.0, n=160)

    # floating dust for atmosphere
    rng = random.Random(31)
    dust, _ = emission_mat("DustLime", (0.55, 1.0, 0.42), 2.0)
    gold, _ = emission_mat("DustGold", (1.0, 0.70, 0.36), 1.8)
    for i in range(46):
        x = rng.uniform(-2.0, 2.0); z = rng.uniform(0.15, 3.3); y = rng.uniform(-1.2, 2.8)
        ob = add_sphere(f"Dust{i}", rng.uniform(0.006, 0.017), (x, y, z), gold if i % 5 == 0 else dust, segs=6, rings=4)
        ob.visible_shadow = False

    # lighting: focused key spot, lime rim, warm gold rim, green back halo
    add_spot("Key", (1.6, -4.4, 4.4), (0.0, 0.0, 1.05), 190.0, (0.97, 1.0, 0.94), size=math.radians(38), blend=0.65, radius=0.45)
    add_area("RimLime", (3.2, 1.1, 1.9), (0.35, 0.0, 1.1), 600.0, (0.45, 1.0, 0.38), size=1.3)
    add_area("RimGold", (-3.2, 1.1, 1.7), (-0.35, 0.0, 1.1), 540.0, (1.0, 0.64, 0.28), size=1.1)
    add_area("TopStrip", (0.0, 0.25, 3.3), (0.0, 0.0, 1.25), 85.0, (0.82, 1.0, 0.84), size=2.6, size_y=0.18)
    add_area("BackHalo", (0.0, 3.6, 1.28), (0.0, 4.05, 1.22), 70.0, (0.20, 1.0, 0.40), size=2.4)
    add_area("FloorKick", (0.0, -2.8, 0.3), (0.0, 0.0, 0.8), 70.0, (0.62, 1.0, 0.68), size=2.6)
    add_volume(scene, "Haze", (14, 12, 8), (0, 1.4, 1.8), 0.0022, color=(0.50, 0.95, 0.64), anisotropy=0.4)

    make_camera(scene, lens=58, fstop=4.0, focus_point=(0.0, 0.0, 1.06),
                loc=(0.55, -7.4, 1.28), target=(0.0, 0.0, 1.08))
    scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["logo"]
    scene.frame_set(1)
    log("logo built")
