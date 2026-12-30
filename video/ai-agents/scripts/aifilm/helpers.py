"""Shared Blender helpers for the AI-agents film: materials, meshes, text, lights."""
from __future__ import annotations

import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

TEX = Path("/tmp/assets/tex")
FONTS = Path("/tmp/fonts")
_FONT_CACHE = {}


def rad(a):
    return math.radians(a)


def font(name="BarlowCondensed-Bold.ttf"):
    if name not in _FONT_CACHE:
        _FONT_CACHE[name] = bpy.data.fonts.load(str(FONTS / name))
    return _FONT_CACHE[name]


def setmat(o, mat):
    if mat is not None:
        o.data.materials.append(mat)
    return o


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    m = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    m.keep_sharp = True
    return o


# ----------------------------------------------------------------------------- materials
def pbr_mat(name, prefix, reps=0.5, rough_mul=1.0, tint=(1, 1, 1)):
    """Image-based PBR material (Poly Haven 1k maps), box-projected in object space."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (reps, reps, reps)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(suffix, cs):
        p = TEX / f"{prefix}_{suffix}_1k.jpg"
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(p))
        n.projection = "BOX"
        n.projection_blend = 0.25
        n.image.colorspace_settings.name = cs
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    diff = img("diff", "sRGB")
    if tint != (1, 1, 1):
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs["Fac"].default_value = 1.0
        mix.inputs["Color1"].default_value = (*tint, 1)
        nt.links.new(diff.outputs["Color"], mix.inputs["Color2"])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])
    rough = img("rough", "Non-Color")
    if rough_mul != 1.0:
        mr = nt.nodes.new("ShaderNodeMath")
        mr.operation = "MULTIPLY"
        mr.inputs[1].default_value = rough_mul
        mr.use_clamp = True
        nt.links.new(rough.outputs["Color"], mr.inputs[0])
        nt.links.new(mr.outputs["Value"], bsdf.inputs["Roughness"])
    else:
        nt.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    nor = img("nor_gl", "Non-Color")
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 1.0
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def metal_mat(name, color, rough=0.4, metallic=1.0, noise_scale=7.0, var=0.16, bump=0.08, coat=0.0):
    """Procedural worn metal: noise-broken roughness and colour, no uniform shine."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.78
    mr.inputs["To Min"].default_value = max(0.02, rough - var)
    mr.inputs["To Max"].default_value = min(1.0, rough + var)
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MIX"
    c = color
    mix.inputs["Color1"].default_value = (c[0] * 0.62, c[1] * 0.62, c[2] * 0.62, 1)
    mix.inputs["Color2"].default_value = (min(1, c[0] * 1.18), min(1, c[1] * 1.18), min(1, c[2] * 1.18), 1)
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.3
    ramp.inputs["From Max"].default_value = 0.75
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = metallic
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.15
    return mat


def emit_mat(name, color, strength=5.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (color[0] * 0.35, color[1] * 0.35, color[2] * 0.35, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    return mat


def glass_mat(name, tint=(0.86, 0.95, 1.0), rough=0.03, ior=1.46, transmission=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["Metallic"].default_value = 0.0
    return mat


def flat_mat(name, color, rough=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    return mat


# ----------------------------------------------------------------------------- meshes
def _finish(o, mat, bevel, smooth_shade, name):
    o.name = name
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
        m.angle_limit = rad(40)
    if smooth_shade:
        smooth(o)
    setmat(o, mat)
    return o


def box(name, size, loc, rot=(0, 0, 0), mat=None, bevel=0.0, smooth_shade=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _finish(o, mat, bevel, smooth_shade, name)


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=32, bevel=0.0, smooth_shade=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    return _finish(bpy.context.object, mat, bevel, smooth_shade, name)


def cyl_seg(name, r, z0, z1, x, y, mat=None, verts=32, bevel=0.0, r_top=None):
    """Cylinder standing between z0 and z1 (optional taper)."""
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=(r if r_top is None else r_top),
                                    depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    return _finish(bpy.context.object, mat, bevel, True, name)


def sphere(name, r, loc, mat=None, seg=32, rings=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    return _finish(o, mat, 0.0, True, name)


def ico(name, r, loc, mat=None, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    return _finish(bpy.context.object, mat, 0.0, True, name)


def torus(name, R, r, loc, rot=(0, 0, 0), mat=None, major=48, minor=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor,
                                     location=loc, rotation=rot)
    return _finish(bpy.context.object, mat, 0.0, True, name)


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.1
    e.location = loc
    e.rotation_euler = rot
    bpy.context.scene.collection.objects.link(e)
    return e


def parent(child, par):
    child.parent = par
    return child


def txt(name, body, size, loc, rot=(rad(90), 0, 0), mat=None, extrude=0.004, align="CENTER", fnt="BarlowCondensed-Bold.ttf"):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.body = body
    o.data.size = size
    o.data.align_x = align
    o.data.align_y = "CENTER"
    o.data.extrude = extrude
    o.data.font = font(fnt)
    setmat(o, mat)
    return o


def tube(name, pts, radius, mat=None, cyclic=False, res=3):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    sp.use_cyclic_u = cyclic
    cu.bevel_depth = radius
    cu.bevel_resolution = res
    cu.fill_mode = "FULL"
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    if mat is not None:
        cu.materials.append(mat)
    return o


def ellipse_pts(cx, cy, rx, ry, z, n=128, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n), z) for i in range(n)]


# ----------------------------------------------------------------------------- lights / world / camera
def light(name, kind, loc, energy, color, rot=(0, 0, 0), size=1.0, spot_size=1.0, radius=0.1):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        if isinstance(size, (tuple, list)):
            ld.shape = "RECTANGLE"
            ld.size = float(size[0])
            ld.size_y = float(size[1])
        else:
            ld.size = float(size)
    elif kind == "SPOT":
        ld.spot_size = spot_size
        ld.spot_blend = 0.45
        ld.shadow_soft_size = radius
    elif kind == "POINT":
        ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


def aim_constraint(obj, target):
    c = obj.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return c
