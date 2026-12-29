#!/usr/bin/env python3
"""Freebuff advert 3D hero shots. Blender 4.5 + Cycles, built entirely in code.

Shots (1080x1920, 30 fps):
  night   4.2 s  dark living room, laptop screen dies, phone lights up
  dawn    7.5 s  same room at sunrise, closed laptop, 3D Buffy + phone, dust in the light
  buffy   5.2 s  close-up hero of the 3D Buffy character beside the phone (he waves)
  logo    3.6 s  extruded Freebuff wordmark, glossy green on an ink studio floor

Run:
  blender -b --factory-startup --python freebuff_scene.py -- \
     --assets /path/to/assets --out /tmp/out --mode probe --shots night,dawn,buffy,logo
  ... --mode frames --shots dawn --frames 1:225 --samples 48 --device gpu
"""
from __future__ import annotations

import argparse
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

FPS = 30
SHOT_FRAMES = {"night": 126, "dawn": 225, "buffy": 156, "logo": 108}


# --------------------------------------------------------------------------- utils
def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--assets", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--mode", default="probe", choices=["probe", "frames", "info", "track"])
    p.add_argument("--shots", default="night,dawn,buffy,logo")
    p.add_argument("--frames", default="")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--device", default="cpu", choices=["cpu", "gpu"])
    p.add_argument("--quality", type=int, default=95)
    p.add_argument("--timing", type=int, default=0)
    return p.parse_args(argv)


def log(*a):
    print("[fb]", *a, flush=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.unit_settings.system = "METRIC"
    return scene


def setup_cycles(scene, width, height, samples, device):
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.quality = 95
    scene.render.use_persistent_data = True
    scene.render.film_transparent = False
    cy = scene.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    cy.adaptive_min_samples = max(8, samples // 4)
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        cy.denoising_prefilter = "ACCURATE"
    except Exception as e:  # noqa
        log("denoise setup:", e)
    cy.max_bounces = 5
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 3
    cy.transmission_bounces = 2
    cy.volume_bounces = 0
    cy.transparent_max_bounces = 6
    cy.sample_clamp_indirect = 4.0
    cy.sample_clamp_direct = 0.0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.device = "CPU"
    if device == "gpu":
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for kind in ("OPTIX", "CUDA"):
                try:
                    prefs.compute_device_type = kind
                    prefs.get_devices()
                    gpus = [d for d in prefs.devices if d.type == kind]
                    if gpus:
                        for d in prefs.devices:
                            d.use = d.type == kind
                        cy.device = "GPU"
                        log("GPU enabled:", kind, [d.name for d in gpus])
                        break
                except Exception as e:  # noqa
                    log("gpu try", kind, e)
        except Exception as e:  # noqa
            log("gpu setup failed, CPU:", e)
    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Base Contrast"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            pass
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0


def set_input(node, name, value):
    if name in node.inputs:
        node.inputs[name].default_value = value
    else:
        log("missing input", node.bl_idname, name)


def principled(name, color=(0.8, 0.8, 0.8, 1.0), rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    set_input(b, "Base Color", color)
    set_input(b, "Roughness", rough)
    set_input(b, "Metallic", metal)
    for k, v in kw.items():
        set_input(b, k, v)
    return m


def emission_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "EM"
    em.inputs["Color"].default_value = (*color[:3], 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m, em


def img_tex(nt, path, colorspace="sRGB", loc=(-500, 0)):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(path))
    try:
        n.image.colorspace_settings.name = colorspace
    except Exception:
        pass
    n.location = loc
    return n


def pbr_material(name, diff, nor=None, rough=None, tint=(1, 1, 1), tile=1.0, rough_mul=1.0, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tile, tile, tile)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    d = img_tex(nt, diff, "sRGB", (-600, 250))
    nt.links.new(mp.outputs["Vector"], d.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(d.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (*tint, 1.0)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    if nor:
        n = img_tex(nt, nor, "Non-Color", (-600, -50))
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 1.0
        nt.links.new(n.outputs["Color"], nm.inputs["Color"])
        if bump > 0:
            bn = nt.nodes.new("ShaderNodeBump")
            bn.inputs["Strength"].default_value = bump
            bn.inputs["Distance"].default_value = 0.02
            nt.links.new(nm.outputs["Normal"], bn.inputs["Normal"])
            nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
        else:
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if rough:
        r = img_tex(nt, rough, "Non-Color", (-600, -350))
        nt.links.new(mp.outputs["Vector"], r.inputs["Vector"])
        if rough_mul != 1.0:
            mth = nt.nodes.new("ShaderNodeMath")
            mth.operation = "MULTIPLY"
            mth.inputs[1].default_value = rough_mul
            nt.links.new(r.outputs["Color"], mth.inputs[0])
            nt.links.new(mth.outputs["Value"], b.inputs["Roughness"])
        else:
            nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    return m


def make_world(scene, hdr, env_strength=1.0, rot_z=0.0, rot_x=0.0, cam_strength=None, cam_color=(0.005, 0.008, 0.007), cam_tint=(1, 1, 1)):
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg_l = nt.nodes.new("ShaderNodeBackground")
    bg_c = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (rot_x, 0, rot_z)
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(hdr))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg_l.inputs["Color"])
    bg_l.inputs["Strength"].default_value = env_strength
    if cam_strength is not None:
        if tuple(cam_tint) != (1, 1, 1):
            tmix = nt.nodes.new("ShaderNodeMix")
            tmix.data_type = "RGBA"
            tmix.blend_type = "MULTIPLY"
            tmix.inputs[0].default_value = 1.0
            nt.links.new(env.outputs["Color"], tmix.inputs[6])
            tmix.inputs[7].default_value = (*cam_tint, 1.0)
            nt.links.new(tmix.outputs[2], bg_c.inputs["Color"])
        else:
            nt.links.new(env.outputs["Color"], bg_c.inputs["Color"])
        bg_c.inputs["Strength"].default_value = cam_strength
    else:
        bg_c.inputs["Color"].default_value = (*cam_color, 1.0)
        bg_c.inputs["Strength"].default_value = 1.0
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg_l.outputs["Background"], mix.inputs[1])
    nt.links.new(bg_c.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return world


def add_cube(name, dims, loc, mat=None, bevel=0.0, segs=3, rot=(0, 0, 0), subsurf=0, smooth=False, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    if bevel > 0:
        b = ob.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = segs
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(40)
    if subsurf:
        s = ob.modifiers.new("Subsurf", "SUBSURF")
        s.levels = subsurf
        s.render_levels = subsurf
    if smooth or bevel > 0:
        for p in ob.data.polygons:
            p.use_smooth = True
    if parent:
        ob.parent = parent
    return ob


def add_sphere(name, radius, loc, mat=None, scale=(1, 1, 1), parent=None, segs=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=segs, ring_count=rings)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    if mat:
        ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent:
        ob.parent = parent
    return ob


def add_plane(name, size, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (size[0], size[1], 1.0)
    if mat:
        ob.data.materials.append(mat)
    return ob


def add_area(name, loc, target, energy, color, size=1.0, size_y=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE" if size_y else "SQUARE"
    ld.size = size
    if size_y:
        ld.size_y = size_y
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    aim(ob, target)
    return ob


def add_spot(name, loc, target, energy, color, size=0.5, blend=0.6, radius=0.25):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy
    ld.color = color
    ld.spot_size = size
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    aim(ob, target)
    return ob


def add_point(name, loc, energy, color, radius=0.03):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    return ob


def add_sun(name, loc, target, energy, color, angle_deg=3.0):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    aim(ob, target)
    return ob


def aim(ob, target):
    d = Vector(target) - Vector(ob.location)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def world_bbox(objs):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        if ob.type != "MESH":
            continue
        eo = ob.evaluated_get(dg)
        for c in eo.bound_box:
            w = eo.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    return mn, mx


def import_model(gltf, target_width, loc, rot_z=0.0, name=None, only=None):
    """Import a glTF and place it so its footprint width == target_width and its base sits at loc.
    only= keeps just the objects whose name starts with that prefix (asset-sheet glTFs hold several variants)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltf))
    new = [o for o in bpy.data.objects if o not in before]
    if only:
        keep = [o for o in new if o.name.startswith(only)]
        drop = [o for o in new if o not in keep]
        # keep children of kept objects
        for d in drop:
            par = d.parent
            while par is not None:
                if par in keep:
                    keep.append(d); break
                par = par.parent
        for o in [o for o in new if o not in keep]:
            bpy.data.objects.remove(o, do_unlink=True)
        new = keep
    roots = [o for o in new if o.parent is None]
    empty = bpy.data.objects.new((name or "M") + "_root", None)
    bpy.context.collection.objects.link(empty)
    for r in roots:
        r.parent = empty
    bpy.context.view_layer.update()
    mn, mx = world_bbox(new)
    size = mx - mn
    s = target_width / max(size.x, 1e-6)
    empty.scale = (s, s, s)
    bpy.context.view_layer.update()
    mn, mx = world_bbox(new)
    cx = (mn.x + mx.x) / 2
    cy = (mn.y + mx.y) / 2
    empty.location = Vector(loc) - Vector((cx, cy, mn.z))
    empty.rotation_euler = (0, 0, rot_z)
    bpy.context.view_layer.update()
    mn, mx = world_bbox(new)
    log(f"model {name or gltf.stem}: size={tuple(round(v, 2) for v in (mx - mn))} at z0={mn.z:.3f}")
    return empty, new


def make_character(scene, loc, rot_z=0.0, name="Buffy", wave=False):
    """A glossy vinyl-toy Buffy: rounded green body, dark headband, big eyes, 'w' smile, arms, feet."""
    green = principled("BuffyGreen", (0.175, 0.44, 0.135, 1), rough=0.24,
                       **{"Subsurface Weight": 0.10, "Subsurface Radius": (0.08, 0.06, 0.03),
                          "Coat Weight": 0.35, "Coat Roughness": 0.08, "Specular IOR Level": 0.55})
    green_d = principled("BuffyDark", (0.020, 0.085, 0.012, 1), rough=0.32,
                         **{"Coat Weight": 0.25, "Coat Roughness": 0.12})
    white = principled("BuffyWhite", (0.92, 0.92, 0.92, 1), rough=0.12, **{"Coat Weight": 0.6, "Coat Roughness": 0.04})
    black = principled("BuffyBlack", (0.008, 0.008, 0.008, 1), rough=0.08, **{"Coat Weight": 0.8, "Coat Roughness": 0.03})
    mouth_m = principled("BuffyMouth", (0.02, 0.02, 0.02, 1), rough=0.35)

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)

    add_cube(name + "_body", (0.245, 0.170, 0.255), (0, 0, 0.132), green, bevel=0.062, segs=10, parent=root)

    # headband: horizontal torus hugging the upper body
    bpy.ops.mesh.primitive_torus_add(major_radius=0.132, minor_radius=0.020, major_segments=64, minor_segments=20,
                                     location=(0, 0, 0.212))
    hb = bpy.context.object
    hb.name = name + "_band"
    hb.scale = (1.0, 0.70, 1.35)
    hb.data.materials.append(green_d)
    for p in hb.data.polygons:
        p.use_smooth = True
    hb.parent = root

    # eyes
    for sx in (-1, 1):
        add_sphere(f"{name}_eye{sx}", 0.0365, (sx * 0.050, -0.085, 0.152), white, scale=(1.0, 0.42, 1.18), parent=root)
        add_sphere(f"{name}_pupil{sx}", 0.0205, (sx * 0.050 - 0.004, -0.0975, 0.150), black,
                   scale=(1.0, 0.42, 1.16), parent=root)
        add_sphere(f"{name}_glint{sx}", 0.0062, (sx * 0.050 - 0.012, -0.1045, 0.160), white,
                   scale=(1.0, 0.6, 1.0), parent=root)

    # 'w' smile as a bevelled curve
    cu = bpy.data.curves.new(name + "_smile", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0058
    cu.bevel_resolution = 4
    cu.resolution_u = 12
    sp = cu.splines.new("NURBS")
    pts = [(-0.040, 0.0), (-0.021, -0.014), (0.0, 0.002), (0.021, -0.014), (0.040, 0.0)]
    sp.points.add(len(pts) - 1)
    for i, (x, dz) in enumerate(pts):
        sp.points[i].co = (x, 0.0, dz, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = 3
    smile = bpy.data.objects.new(name + "_smileOb", cu)
    bpy.context.collection.objects.link(smile)
    smile.location = (0, -0.0895, 0.098)
    smile.data.materials.append(mouth_m)
    smile.parent = root

    # arms / feet
    arm_l = add_sphere(name + "_armL", 0.044, (-0.146, -0.012, 0.108), green, scale=(1.0, 0.95, 1.0), parent=root)
    arm_r = add_sphere(name + "_armR", 0.044, (0.146, -0.012, 0.108), green, scale=(1.0, 0.95, 1.0), parent=root)
    for sx in (-1, 1):
        add_sphere(f"{name}_foot{sx}", 0.036, (sx * 0.058, -0.062, 0.022), green_d,
                   scale=(0.95, 1.15, 0.62), parent=root)

    if wave:
        # right arm lifts and waves hello
        arm_r.location = (0.168, -0.03, 0.205)
        arm_r.scale = (1.0, 0.95, 1.0)
        arm_r.keyframe_insert("location", frame=1)
        arm_r.keyframe_insert("rotation_euler", frame=1)
        keys = [(1, 0.10), (18, 0.30), (30, 0.05), (42, 0.30), (54, 0.05), (66, 0.30), (80, 0.16), (156, 0.16)]
        for f, ang in keys:
            arm_r.rotation_euler = (0, ang, 0)
            arm_r.keyframe_insert("rotation_euler", frame=f)
        # gentle body bob
        root.keyframe_insert("location", frame=1)
        for f, dz in [(1, 0.0), (22, 0.012), (44, 0.0), (66, 0.010), (88, 0.0), (156, 0.0)]:
            root.location = (loc[0], loc[1], loc[2] + dz)
            root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=1)
        for f, rz in [(1, rot_z), (50, rot_z + 0.05), (100, rot_z - 0.03), (156, rot_z)]:
            root.rotation_euler = (0, 0, rz)
            root.keyframe_insert("rotation_euler", frame=f)
    return root


def make_laptop(scene, loc, top_z, closed=False, screen_strength=5.0, death_frame=None):
    """Procedural aluminium laptop. Returns (screen_emission_node if open else None)."""
    alu = principled("Alu", (0.42, 0.43, 0.45, 1), rough=0.28, metal=0.85)
    dark = principled("LaptopDark", (0.01, 0.01, 0.012, 1), rough=0.2)
    lx, ly = loc
    base = add_cube("LaptopBase", (0.345, 0.230, 0.012), (lx, ly, top_z + 0.006), alu, bevel=0.004, segs=2)
    add_cube("LaptopKeys", (0.30, 0.15, 0.0015), (lx, ly - 0.018, top_z + 0.0126), dark, bevel=0.0005, segs=1)
    hinge = bpy.data.objects.new("LaptopHinge", None)
    bpy.context.collection.objects.link(hinge)
    hinge.location = (lx, ly + 0.112, top_z + 0.013)
    lid = add_cube("LaptopLid", (0.345, 0.008, 0.225), (0, 0, 0.1125), alu, bevel=0.003, segs=2, parent=hinge)
    em_node = None
    if closed:
        hinge.rotation_euler = (math.radians(88.5), 0, 0)
    else:
        hinge.rotation_euler = (math.radians(-16), 0, 0)
        mat, em_node = emission_mat("LaptopScreen", (0.72, 0.84, 1.0), screen_strength)
        scr = add_plane("LaptopScreenPlane", (0.305, 0.185), (0, -0.0052, 0.113), mat, rot=(math.radians(90), 0, 0))
        scr.parent = hinge
        if death_frame is not None:
            s = em_node.inputs["Strength"]
            for f, v in [(1, screen_strength), (death_frame - 8, screen_strength), (death_frame - 5, screen_strength * 0.45),
                         (death_frame - 2, screen_strength * 0.8), (death_frame, 0.0), (SHOT_FRAMES["night"], 0.0)]:
                s.default_value = v
                s.keyframe_insert("default_value", frame=f)
    return em_node


def make_phone(scene, loc, top_z, rot_z=-0.22, tilt=-0.20, on_frame=None, strength=4.5, scale=1.0):
    """Procedural phone standing at a slight tilt. Returns emission node."""
    body_m = principled("PhoneBody", (0.012, 0.012, 0.014, 1), rough=0.18, metal=0.4)
    root = bpy.data.objects.new("PhoneRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (loc[0], loc[1], top_z + 0.004)
    root.rotation_euler = (tilt, 0, rot_z)
    root.scale = (scale, scale, scale)
    add_cube("PhoneBody", (0.082, 0.009, 0.166), (0, 0, 0.083), body_m, bevel=0.009, segs=4, parent=root)
    mat, em = emission_mat("PhoneScreen", (0.80, 1.0, 0.86), strength)
    scr = add_plane("PhoneScreenPlane", (0.073, 0.155), (0, -0.0054, 0.083), mat, rot=(math.radians(90), 0, 0))
    scr.parent = root
    # little stand wedge
    add_cube("PhoneStand", (0.05, 0.028, 0.05), (0, 0.032, 0.020), body_m, bevel=0.004, segs=2, parent=root, rot=(0.35, 0, 0))
    if on_frame is not None:
        s = em.inputs["Strength"]
        for f, v in [(1, 0.0), (on_frame - 2, 0.0), (on_frame + 1, strength * 1.8), (on_frame + 6, strength * 0.9),
                     (on_frame + 10, strength * 1.25), (on_frame + 20, strength), (SHOT_FRAMES["night"], strength)]:
            s.default_value = v
            s.keyframe_insert("default_value", frame=f)
    return em


def make_curtain(scene, x_center, width, y, height, mat, name):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=6, size=1.0)
    ob = bpy.context.object
    ob.name = name
    for v in ob.data.vertices:
        u, w = v.co.x, v.co.y
        fold = 0.045 * math.sin(u * 26.0) + 0.02 * math.sin(u * 53.0 + 1.3)
        v.co.x = x_center + u * width
        v.co.y = y + fold
        v.co.z = height * (w + 0.5)
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.004
    return ob


def add_dust(scene, n, bounds, seed, frame_end, color=(1.0, 0.72, 0.42), strength=5.0):
    rng = random.Random(seed)
    mat, _ = emission_mat("Dust", color, strength)
    x0, x1, y0, y1, z0, z1 = bounds
    for i in range(n):
        p = (rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1))
        r = rng.uniform(0.0016, 0.0044)
        ob = add_sphere(f"dust{i}", r, p, mat, segs=8, rings=6)
        ob.visible_shadow = False
        d = (rng.uniform(-0.25, 0.25), rng.uniform(-0.15, 0.35), rng.uniform(-0.18, 0.10))
        ob.keyframe_insert("location", frame=1)
        ob.location = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
        ob.keyframe_insert("location", frame=frame_end)


def add_haze(scene, density=0.012, color=(1.0, 0.86, 0.72)):
    m = bpy.data.materials.new("Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = 0.55
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.3, 1.45))
    ob = bpy.context.object
    ob.name = "HazeVolume"
    ob.scale = (6.0, 5.4, 2.95)
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def make_camera(scene, lens, fstop, focus_point):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    tgt = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(tgt)
    tgt.location = focus_point
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    cd.dof.focus_object = tgt
    return cam, tgt


def key_cam(cam, tgt, keys, frame_end):
    for f, cpos, tpos in keys:
        cam.location = cpos
        cam.keyframe_insert("location", frame=f)
        tgt.location = tpos
        tgt.keyframe_insert("location", frame=f)


def build_room(scene, A: Path, variant="night"):
    """Walls, window, floor, rug, curtains, sofa, armchair, coffee table, plants, lantern."""
    cream = principled("WallCream", (0.74, 0.71, 0.66, 1), rough=0.88)
    wood = pbr_material("FloorWood", A / "textures/floor/diff.jpg", A / "textures/floor/nor.jpg",
                        A / "textures/floor/rough.jpg", tint=(0.85, 0.80, 0.74), tile=1.35, rough_mul=0.75)
    rug_m = pbr_material("Rug", A / "textures/rug/diff.jpg", A / "textures/rug/nor.jpg",
                         A / "textures/rug/rough.jpg", tint=(0.98, 0.93, 0.83), tile=2.6, bump=0.6)
    add_plane("Floor", (7.0, 6.2), (0, -0.5, 0), wood)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.12, -0.22, 0.012))
    rug = bpy.context.object
    rug.name = "Rug"
    rug.scale = (3.35, 2.55, 0.022)
    bpy.ops.object.transform_apply(scale=True)
    rug.data.materials.append(rug_m)
    bv = rug.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.035
    bv.segments = 4
    # walls around a window opening x[-1.1,1.1], z[0.8,2.45] at y=2.2
    Y, T, H = 2.2, 0.14, 2.95
    add_cube("WallL", (1.9, T, H), (-2.05, Y + T / 2, H / 2), cream)
    add_cube("WallR", (1.9, T, H), (2.05, Y + T / 2, H / 2), cream)
    add_cube("WallB", (2.2, T, 0.80), (0, Y + T / 2, 0.40), cream)
    add_cube("WallT", (2.2, T, H - 2.45), (0, Y + T / 2, (H + 2.45) / 2), cream)
    add_cube("WallSideL", (0.12, 5.6, H), (-3.15, -0.5, H / 2), cream)
    add_cube("WallSideR", (0.12, 5.6, H), (3.15, -0.5, H / 2), cream)
    add_cube("Ceil", (6.4, 5.8, 0.10), (0, -0.45, H + 0.05), principled("Ceil", (0.24, 0.22, 0.20, 1), rough=0.9))
    add_cube("Skirt", (6.2, 0.03, 0.11), (0, Y - 0.015, 0.055), principled("Skirt", (0.62, 0.59, 0.54, 1), rough=0.6))
    # window frame (dark bronze) + mullions
    bronze = principled("Bronze", (0.035, 0.032, 0.028, 1), rough=0.38, metal=0.7)
    fy = Y - 0.02
    for nm, dims, loc in [
        ("FrL", (0.05, 0.10, 1.72), (-1.10, fy, 1.625)),
        ("FrR", (0.05, 0.10, 1.72), (1.10, fy, 1.625)),
        ("FrB", (2.25, 0.10, 0.05), (0, fy, 0.80)),
        ("FrT", (2.25, 0.10, 0.05), (0, fy, 2.45)),
        ("MullV1", (0.028, 0.05, 1.65), (-0.37, fy, 1.625)),
        ("MullV2", (0.028, 0.05, 1.65), (0.37, fy, 1.625)),
        ("MullH", (2.2, 0.05, 0.028), (0, fy, 1.78)),
        ("Sill", (2.35, 0.22, 0.035), (0, Y - 0.03, 0.775)),
    ]:
        add_cube(nm, dims, loc, bronze, bevel=0.006, segs=2)
    # curtains
    cm = principled("Curtain", (0.80, 0.75, 0.66, 1), rough=0.92,
                    **{"Sheen Weight": 0.3, "Transmission Weight": 0.18})
    make_curtain(scene, -1.50, 0.56, Y - 0.12, 2.80, cm, "CurtainL")
    make_curtain(scene, 1.50, 0.56, Y - 0.12, 2.80, cm, "CurtainR")

    # furniture
    import_model(A / "models/Sofa_01/Sofa_01_4k.gltf", 1.98, (-0.22, 0.92, 0.0), 0.0, "Sofa")
    import_model(A / "models/ArmChair_01/ArmChair_01_4k.gltf", 0.92, (1.28, 0.42, 0.0), math.radians(-32), "ArmChair")
    table, _ = import_model(A / "models/CoffeeTable_01/CoffeeTable_01_4k.gltf", 1.46, (-0.10, -0.34, 0.0), 0.0, "CoffeeTable")
    tmn, tmx = world_bbox([o for o in bpy.data.objects if o.name.startswith("CoffeeTable") and o.type == "MESH"])
    tz = round(float(tmx.z), 3)
    log("table top z:", tz)
    pot_m = principled("Pot", (0.62, 0.57, 0.49, 1), rough=0.5)
    soil_m = principled("Soil", (0.03, 0.022, 0.015, 1), rough=0.95)
    for nm, loc, rad, hgt in (("PotL", (-1.62, 1.25), 0.25, 0.46), ("PotR", (1.72, 1.36), 0.22, 0.38)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=rad, depth=hgt, location=(loc[0], loc[1], hgt / 2))
        pot = bpy.context.object; pot.name = nm
        pot.data.materials.append(pot_m)
        for p in pot.data.polygons: p.use_smooth = True
        bv = pot.modifiers.new("Bevel", "BEVEL"); bv.width = 0.018; bv.segments = 3
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=rad - 0.02, depth=0.02, location=(loc[0], loc[1], hgt - 0.015))
        so = bpy.context.object; so.name = nm + "Soil"; so.data.materials.append(soil_m)
    import_model(A / "models/anthurium_botany_01/anthurium_botany_01_4k.gltf", 0.98, (-1.62, 1.25, 0.45), 0.25, "PlantL", only="anthurium_botany_01_a")
    import_model(A / "models/calathea_orbifolia_01/calathea_orbifolia_01_4k.gltf", 0.80, (1.72, 1.36, 0.37), 0.6, "PlantR", only="calathea_orbifolia_01_a")
    lantern, _ = import_model(A / "models/Lantern_01/Lantern_01_4k.gltf", 0.17, (-0.58, -0.44, tz), 0.4, "Lantern")
    lantern.scale = tuple(v * 1.20 for v in lantern.scale)
    glow_m, _ = emission_mat("LanternGlow", (1.0, 0.50, 0.20), 22.0 if variant == "night" else 8.0)
    add_sphere("LanternGlowSphere", 0.022, (-0.58, -0.44, tz + 0.165), glow_m, segs=12, rings=8)
    add_point("LanternLight", (-0.56, -0.52, tz + 0.24), 75.0 if variant == "night" else 12.0,
              (1.0, 0.50, 0.20), radius=0.04)
    return {"table_z": tz}


def build_night(scene, A: Path):
    setup_cycles(scene, W, H, SAMPLES, DEVICE)
    make_world(scene, A / "hdri/night.hdr", env_strength=0.20, rot_x=0.95, rot_z=-0.55, cam_strength=0.50, cam_tint=(0.50, 0.68, 1.0))
    scene.view_settings.exposure = 0.35
    tz = build_room(scene, A, "night")["table_z"]
    make_laptop(scene, (-0.08, -0.30), tz, closed=False, screen_strength=2.3, death_frame=34)
    make_phone(scene, (0.46, -0.56), tz, rot_z=-0.30, tilt=-0.22, on_frame=62, strength=1.25, scale=1.18)
    # cool screen spill that dies with the laptop
    spill = add_area("ScreenSpill", (-0.08, -0.62, tz + 0.28), (0.0, 0.1, 0.9), 3.0, (0.62, 0.78, 1.0), size=0.35)
    for f, v in [(1, 2.4), (26, 2.4), (34, 0.0), (126, 0.0)]:
        spill.data.energy = v
        spill.data.keyframe_insert("energy", frame=f)
    # phone glow
    pglow = add_point("PhoneGlow", (0.45, -0.64, tz + 0.20), 0.0, (0.72, 1.0, 0.80), radius=0.05)
    for f, v in [(1, 0.0), (60, 0.0), (65, 2.4), (72, 1.4), (126, 1.4)]:
        pglow.data.energy = v
        pglow.data.keyframe_insert("energy", frame=f)
    # moonlight through the window + soft warm fill
    add_area("Moon", (0.7, 3.55, 2.25), (0.0, 0.2, 0.85), 140.0, (0.42, 0.58, 1.0), size=1.9)
    add_area("WarmFill", (-2.5, -2.7, 2.0), (-0.1, 0.2, 0.8), 13.0, (1.0, 0.66, 0.40), size=1.6)
    add_area("CoolRim", (2.6, -2.2, 2.0), (0.2, 0.3, 0.9), 14.0, (0.40, 0.62, 1.0), size=1.0)
    add_haze(scene, density=0.006, color=(0.7, 0.8, 1.0))

    cam, tgt = make_camera(scene, lens=31, fstop=2.2, focus_point=(-0.06, -0.34, 0.62))
    key_cam(cam, tgt, [
        (1, (-0.42, -3.50, 1.24), (0.02, 0.38, 1.00)),
        (126, (-0.16, -2.92, 1.12), (0.05, 0.26, 0.92)),
    ], 126)
    scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["night"]


def build_dawn(scene, A: Path, shot="dawn"):
    setup_cycles(scene, W, H, SAMPLES, DEVICE)
    make_world(scene, A / "hdri/sunrise.hdr", env_strength=0.85, rot_x=0.20, rot_z=-0.95, cam_strength=0.62)
    tz = build_room(scene, A, "dawn")["table_z"]
    make_laptop(scene, (-0.52, -0.27), tz, closed=True)
    make_phone(scene, (0.50, -0.50), tz, rot_z=-0.38, tilt=-0.22, on_frame=None, strength=1.5, scale=1.10)
    make_character(scene, (0.16, -0.21, tz), rot_z=-0.28, name="Buffy", wave=False)
    add_point("PhoneGlow", (0.48, -0.60, tz + 0.20), 1.2, (0.72, 1.0, 0.80), radius=0.05)
    # sunrise: low warm sun through the window + warm front key + cool fill
    add_sun("Sun", (2.3, 4.8, 1.78), (-0.6, -1.3, 0.10), 9.0, (1.0, 0.52, 0.24), angle_deg=2.0)
    add_area("KeyWarm", (-1.9, -2.8, 1.95), (0.10, -0.15, 0.72), 34.0, (1.0, 0.74, 0.48), size=1.7)
    add_area("FillCool", (2.4, -2.1, 1.9), (0.15, 0.0, 0.8), 9.0, (0.62, 0.78, 1.0), size=1.2)
    add_area("RimWarm", (-0.7, 1.9, 2.2), (0.18, -0.25, 0.62), 30.0, (1.0, 0.62, 0.32), size=0.8)
    add_haze(scene, density=0.013, color=(1.0, 0.86, 0.70))
    add_dust(scene, 70, (-1.5, 1.6, -1.9, 1.15, 0.55, 2.3), 77, SHOT_FRAMES[shot], strength=3.0)

    if shot == "dawn":
        cam, tgt = make_camera(scene, lens=30, fstop=2.8, focus_point=(0.20, -0.25, tz + 0.15))
        key_cam(cam, tgt, [
            (1, (-1.18, -3.85, 1.46), (0.10, 0.20, 0.95)),
            (225, (-0.34, -2.30, 1.06), (0.24, -0.22, tz + 0.18)),
        ], 225)
        scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["dawn"]
    else:  # buffy close-up, animated wave
        for ob in list(bpy.data.objects):
            if ob.name.startswith("Buffy"):
                bpy.data.objects.remove(ob, do_unlink=True)
        make_character(scene, (0.16, -0.21, tz), rot_z=-0.34, name="Buffy", wave=True)
        # hero framing: Buffy left, the phone (with its tracked chat screen) fully in frame at right
        cam, tgt = make_camera(scene, lens=48, fstop=4.0, focus_point=(0.24, -0.29, tz + 0.16))
        key_cam(cam, tgt, [
            (1, (0.060, -2.120, 0.990), (0.325, -0.330, tz + 0.272)),
            (156, (0.085, -1.840, 0.890), (0.325, -0.320, tz + 0.262)),
        ], 156)
        scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["buffy"]


def add_cyc(scene, mat):
    prof = [(-12.0, 0.0), (2.4, 0.0)]
    R = 2.0
    for i in range(1, 15):
        a = (math.pi / 2) * i / 14
        prof.append((2.4 + R * math.sin(a), R * (1 - math.cos(a))))
    prof.append((2.4 + R, 9.0))
    verts = []; faces = []
    for (y, z) in prof:
        verts.append((-16, y, z)); verts.append((16, y, z))
    for i in range(len(prof) - 1):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new("Cyc"); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new("Cyc", me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob


def build_logo(scene, A: Path):
    """End-card studio: the Freebuff wordmark, extruded and hovering over a dark mirror floor."""
    setup_cycles(scene, W, H, SAMPLES, DEVICE)
    make_world(scene, A / "hdri/studio.hdr", env_strength=0.10, rot_x=0.0, rot_z=0.5, cam_strength=None,
               cam_color=(0.0022, 0.0052, 0.0036))
    # studio: glossy dark floor (soft mirror) + matte dark backdrop that catches the halo light
    floor_m = principled("CycFloor", (0.0055, 0.0110, 0.0085, 1), rough=0.20,
                         **{"Coat Weight": 0.55, "Coat Roughness": 0.06, "Specular IOR Level": 0.55})
    wall_m = principled("CycWall", (0.0022, 0.0048, 0.0036, 1), rough=0.88,
                        **{"Specular IOR Level": 0.25})
    R = 2.0
    prof_w = [(2.4 + R * math.sin((math.pi / 2) * i / 16), R * (1 - math.cos((math.pi / 2) * i / 16))) for i in range(17)]
    prof_w.append((2.4 + R, 12.0))
    for nm, prof, mat in (("CycFloor", [(-14.0, 0.0), (2.4, 0.0)], floor_m), ("CycWall", prof_w, wall_m)):
        verts = []; faces = []
        for (y, z) in prof:
            verts.append((-18, y, z)); verts.append((18, y, z))
        for i in range(len(prof) - 1):
            a = 2 * i
            faces.append((a, a + 1, a + 3, a + 2))
        me = bpy.data.meshes.new(nm); me.from_pydata(verts, [], faces); me.update()
        ob = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)
        for pg in me.polygons:
            pg.use_smooth = True
    # import the Freebuff wordmark SVG -> extruded, bevelled curves standing on the floor
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=str(A / "brand/freebuff-logo.svg"))
    new = [o for o in bpy.data.objects if o not in before]
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in new:
        if o.type != "CURVE":
            continue
        for sp in o.data.splines:
            pts = [bp.co for bp in sp.bezier_points] if sp.type == "BEZIER" else [Vector(p.co[:3]) for p in sp.points]
            for p in pts:
                w = o.matrix_world @ p
                for i in range(3):
                    mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    size = mx - mn
    target_w = 0.94
    s = target_w / max(size.x, 1e-6)
    cx = (mn.x + mx.x) / 2; cy = (mn.y + mx.y) / 2
    log("svg size", tuple(round(v, 4) for v in size), "scale", round(s, 2))
    root = bpy.data.objects.new("LogoRoot", None)
    bpy.context.collection.objects.link(root)
    logo_m = principled("LogoGreen", (0.045, 0.310, 0.030, 1), rough=0.13, metal=0.30,
                        **{"Coat Weight": 1.0, "Coat Roughness": 0.02, "Specular IOR Level": 0.65})
    for o in new:
        o.parent = root
        if o.type == "CURVE":
            cu = o.data
            cu.fill_mode = "BOTH"
            cu.extrude = 0.052 / s
            cu.bevel_depth = 0.0038 / s
            cu.bevel_resolution = 4
            cu.resolution_u = 10
            o.data.materials.clear()
            o.data.materials.append(logo_m)
        elif o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(logo_m)
    root.scale = (s, s, s)
    root.rotation_euler = (math.radians(90), 0, 0)
    GAP = 0.045
    root.location = (-cx * s, 0.0, GAP - mn.y * s)
    # lighting: soft top-front key, lime fill, warm + lime back rims, glowing halo on the cyclorama
    add_spot("KeySpot", (-1.50, -2.60, 1.90), (0.0, 0.0, 0.13), 520.0, (1.0, 0.97, 0.92), size=0.56, blend=0.55, radius=0.35)
    add_spot("FillLime", (1.80, -2.30, 0.55), (0.0, 0.0, 0.12), 70.0, (0.70, 1.0, 0.75), size=0.60, blend=0.6, radius=0.25)
    rim_w = add_area("RimWarm", (-2.9, 0.90, 0.65), (0.0, 0.0, 0.14), 700.0, (1.0, 0.58, 0.24), size=1.0)
    add_area("RimLime", (2.5, 0.95, 0.60), (0.0, 0.0, 0.13), 520.0, (0.52, 1.0, 0.58), size=1.0)
    add_area("TopStrip", (0.0, -0.85, 2.05), (0.0, 0.0, 0.14), 140.0, (0.98, 1.0, 0.95), size=2.6, size_y=0.30)
    add_spot("BackHalo", (0.0, 1.00, 0.80), (0.0, 4.40, 0.30), 2600.0, (0.36, 1.0, 0.50), size=0.60, blend=0.95, radius=0.30)
    # the warm rim drifts behind the wordmark so highlights creep across the gloss (stays out of frame)
    for f, x in [(1, -2.9), (108, -2.2)]:
        rim_w.location = (x, 0.90 + 0.10 * (f / 108.0), 0.65)
        rim_w.keyframe_insert("location", frame=f)
    cam, tgt = make_camera(scene, lens=58, fstop=4.0, focus_point=(0.0, 0.0, 0.13))
    key_cam(cam, tgt, [
        (1, (-0.14, -3.42, 0.60), (0.0, 0.05, 0.058)),
        (108, (0.12, -3.08, 0.50), (0.0, 0.05, 0.064)),
    ], 108)
    scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["logo"]


def screen_quad_px(ob, scene, cam, W, H):
    from bpy_extras.object_utils import world_to_camera_view
    xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
    x0, x1 = min(xs), max(xs); y0, y1 = min(ys), max(ys)
    pts = [Vector((x0, y1, 0)), Vector((x1, y1, 0)), Vector((x1, y0, 0)), Vector((x0, y0, 0))]
    out = []
    for p in pts:
        w = ob.matrix_world @ p
        c = world_to_camera_view(scene, cam, w)
        out.append([round(c.x * W, 2), round((1.0 - c.y) * H, 2), round(c.z, 3)])
    return out


def point_px(world_co, scene, cam, W, H):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(scene, cam, Vector(world_co))
    return [round(c.x * W, 2), round((1.0 - c.y) * H, 2), round(c.z, 3)]


def write_track(scene, shot, out: Path):
    import json
    cam = scene.camera
    frames = {}
    targets = {}
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name in ("LaptopScreenPlane", "PhoneScreenPlane"):
            targets[ob.name] = ob
    buffy = bpy.data.objects.get("Buffy")
    for f in range(1, SHOT_FRAMES[shot] + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        rec = {}
        for nm, ob in targets.items():
            rec["laptop" if nm.startswith("Laptop") else "phone"] = screen_quad_px(ob, scene, cam, W, H)
        if buffy is not None:
            mw = buffy.matrix_world
            rec["buffy_center"] = point_px(mw @ Vector((0, 0, 0.132)), scene, cam, W, H)
            rec["buffy_top"] = point_px(mw @ Vector((0, 0, 0.32)), scene, cam, W, H)
        frames[f] = rec
    (out / f"{shot}_track.json").write_text(json.dumps({"shot": shot, "W": W, "H": H, "frames": frames}))
    log("track", shot, "frames", len(frames), "targets", list(targets))


# --------------------------------------------------------------------------- main
def main():
    global W, H, SAMPLES, DEVICE
    args = parse_args()
    A = Path(args.assets)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    W, H, SAMPLES, DEVICE = args.width, args.height, args.samples, args.device
    shots = [s.strip() for s in args.shots.split(",") if s.strip()]
    for shot in shots:
        scene = reset_scene()
        t0 = time.time()
        if shot == "night":
            build_night(scene, A)
        elif shot in ("dawn", "buffy"):
            build_dawn(scene, A, shot)
        elif shot == "logo":
            build_logo(scene, A)
        else:
            raise SystemExit("unknown shot " + shot)
        log(f"built {shot} in {time.time() - t0:.1f}s")

        if args.mode == "track":
            write_track(scene, shot, out)
            continue
        if args.mode == "probe":
            scene.render.resolution_x = 540
            scene.render.resolution_y = 960
            scene.cycles.samples = min(SAMPLES, 20)
            scene.cycles.adaptive_min_samples = 6
            n = SHOT_FRAMES[shot]
            frames = sorted(set([1, n // 2, n])) if args.timing else [1, n]
            for f in frames:
                scene.frame_set(f)
                scene.render.filepath = str(out / f"probe_{shot}_{f:04d}.jpg")
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                log(f"probe {shot} f{f} {time.time() - t1:.1f}s")
            if not args.timing:
                continue
            # one full-resolution timing frame at final samples
            scene.render.resolution_x = W
            scene.render.resolution_y = H
            scene.cycles.samples = SAMPLES
            scene.cycles.adaptive_min_samples = max(8, SAMPLES // 4)
            scene.frame_set(n // 2)
            scene.render.filepath = str(out / f"full_{shot}_{n // 2:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            log(f"FULLRES {shot} f{n // 2} samples={SAMPLES} took {time.time() - t1:.1f}s device={scene.cycles.device}")
        else:
            if args.frames:
                a, b = args.frames.split(":")
                f0, f1 = int(a), int(b)
            else:
                f0, f1 = 1, SHOT_FRAMES[shot]
            scene.frame_start, scene.frame_end = 1, SHOT_FRAMES[shot]
            scene.render.image_settings.quality = args.quality
            for f in range(f0, f1 + 1):
                path = out / shot / f"{f:04d}.jpg"
                if path.exists() and path.stat().st_size > 1000:
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                scene.frame_set(f)
                scene.render.filepath = str(path)
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                log(f"frame {shot} {f}/{f1} {time.time() - t1:.1f}s device={scene.cycles.device}")
    log("DONE")


if __name__ == "__main__":
    main()
