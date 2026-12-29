"""Shared helpers for the animated Spirulina 3D sequences (Blender 4.5, Cycles).

Every sequence is built once and then updated frame by frame in Python: the
camera, geometry, lights, materials and particles are all deterministic
functions of time. No still plates are used anywhere.
"""
from __future__ import annotations

import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector

FPS = 30
SHOTS = {
    "helix":    129,   # 0.00-4.30   hook: fly-through
    "lab":      224,   # 4.30-11.77  bright sunlit lab
    "raceway":  206,   # 11.75-18.62 low skim past paddle wheel
    "pond":     240,   # 24.00-32.00 aerial fly-over
    "tubes":    150,   # 36.60-41.60 inside the tubes
    "helix_q":   67,   # 45.40-47.63 question orbit
    "dry":      194,   # 47.62-54.09 spray-dry vortex -> powder
    "product":  279,   # 54.10-63.40 jar turntable + 3D wordmark
}


def log(*a):
    print("[sp3d]", *a, flush=True)


# --------------------------------------------------------------------------- scene setup
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.unit_settings.system = "METRIC"
    return sc


def setup_cycles(sc, width, height, samples, device="gpu"):
    sc.render.engine = "CYCLES"
    sc.render.resolution_x = width
    sc.render.resolution_y = height
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.quality = 92
    sc.render.use_persistent_data = True
    sc.render.film_transparent = False
    sc.render.use_motion_blur = False
    cy = sc.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.035
    cy.adaptive_min_samples = max(4, samples // 3)
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        cy.denoising_prefilter = "FAST"
    except Exception as e:  # noqa
        log("denoise setup:", e)
    cy.max_bounces = 8
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 4
    cy.transmission_bounces = 8
    cy.transparent_max_bounces = 12
    cy.volume_bounces = 0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 3.0
    cy.sample_clamp_direct = 0.0
    cy.blur_glossy = 0.5
    cy.use_light_tree = True
    if device == "gpu":
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            chosen = None
            for dt in ("OPTIX", "CUDA"):
                try:
                    prefs.compute_device_type = dt
                    prefs.get_devices()
                    gpus = [d for d in prefs.devices if d.type in ("OPTIX", "CUDA")]
                    if gpus:
                        chosen = dt
                        for d in prefs.devices:
                            d.use = d.type in ("OPTIX", "CUDA")
                        break
                except Exception as e:  # noqa
                    log("gpu backend", dt, "failed:", e)
            cy.device = "GPU" if chosen else "CPU"
            log("cycles device:", cy.device, "backend:", chosen,
                "devices:", [d.name for d in prefs.devices if d.use])
        except Exception as e:  # noqa
            log("gpu setup failed, CPU fallback:", e)
            cy.device = "CPU"
    else:
        cy.device = "CPU"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    return cy


def set_exposure(sc, v):
    sc.view_settings.exposure = v


def setup_compositor(sc, glow=True, threshold=0.9, strength=0.35, size=7, sat=1.0):
    """Soft bloom on highlights through the compositor (fast, no extra passes)."""
    if not glow:
        return
    try:
        sc.use_nodes = True
        nt = sc.node_tree
        nt.nodes.clear()
        rl = nt.nodes.new("CompositorNodeRLayers")
        out = nt.nodes.new("CompositorNodeComposite")
        g = nt.nodes.new("CompositorNodeGlare")
        g.glare_type = "FOG_GLOW"
        g.quality = "MEDIUM"
        for k, v in (("Threshold", threshold), ("Strength", strength), ("Size", float(size)),
                     ("Saturation", sat), ("Smoothness", 0.2)):
            if k in g.inputs:
                try:
                    g.inputs[k].default_value = v
                except Exception:
                    pass
        try:
            g.threshold = threshold
            g.size = size
            g.mix = -0.25
        except Exception:
            pass
        nt.links.new(rl.outputs["Image"], g.inputs["Image"])
        nt.links.new(g.outputs["Image"], out.inputs["Image"])
    except Exception as e:  # noqa
        log("compositor glow skipped:", e)


# --------------------------------------------------------------------------- inputs / world
def set_in(node, name, value):
    if name in node.inputs:
        try:
            node.inputs[name].default_value = value
        except Exception as e:  # noqa
            log("set_in fail", node.bl_idname, name, e)
    else:
        log("missing input", node.bl_idname, name)


def make_world(sc, color=(0.004, 0.012, 0.009), strength=0.4, tint=None):
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.name = "BG"
    bg.inputs["Color"].default_value = (*(tint or color), 1.0)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return bg


def make_sky_world(sc, sun_elev=4.0, sun_rot=0.0, strength=0.35, sun_intensity=0.9,
                   dust=3.0, air=1.2, ozone=1.0, altitude=20.0):
    """Procedural sky world lighting."""
    w = bpy.data.worlds.new("SkyWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.name = "BG"
    bg.inputs["Strength"].default_value = strength
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
        try:
            sky.sky_type = "NISHITA"
        except Exception:
            try:
                sky.sky_type = "MULTIPLE_SCATTERING"
            except Exception:
                pass
        for k, v in (("sun_elevation", math.radians(sun_elev)), ("sun_rotation", math.radians(sun_rot)),
                     ("sun_disc", True), ("sun_size", math.radians(1.6)), ("sun_intensity", sun_intensity),
                     ("altitude", altitude), ("air_density", air), ("dust_density", dust), ("ozone_density", ozone)):
            if hasattr(sky, k):
                try:
                    setattr(sky, k, v)
                except Exception:
                    pass
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    except Exception as e:  # noqa
        log("sky failed, flat world:", e)
        bg.inputs["Color"].default_value = (0.55, 0.32, 0.18, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return bg


# --------------------------------------------------------------------------- materials
def principled(name, color=(0.8, 0.8, 0.8, 1.0), rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    set_in(b, "Base Color", color if len(color) == 4 else (*color, 1.0))
    set_in(b, "Roughness", rough)
    set_in(b, "Metallic", metal)
    for k, v in kw.items():
        set_in(b, k, v)
    return m


def set_emission(mat, strength=None, color=None):
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            if strength is not None:
                set_in(n, "Emission Strength", strength)
            if color is not None:
                set_in(n, "Emission Color", (*color, 1.0))
        if n.type == "EMISSION":
            if strength is not None:
                n.inputs["Strength"].default_value = strength
            if color is not None:
                n.inputs["Color"].default_value = (*color, 1.0)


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
    return m


def noise_mat(name, c1, c2, scale=5.0, rough=0.6, bump=0.2, detail=5.0, coat=0.0, metal=0.0,
              emission=None, emission_strength=0.0, bump_dist=0.03, coord="Object"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    if "Roughness" in nz.inputs:
        nz.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs[coord], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[0].color = (*c1[:3], 1.0)
    ramp.color_ramp.elements[1].color = (*c2[:3], 1.0)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    set_in(b, "Roughness", rough)
    set_in(b, "Metallic", metal)
    if coat:
        set_in(b, "Coat Weight", coat)
        set_in(b, "Coat Roughness", 0.05)
    if bump > 0:
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        bn.inputs["Distance"].default_value = bump_dist
        nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    if emission is not None:
        set_in(b, "Emission Color", (*emission[:3], 1.0))
        set_in(b, "Emission Strength", emission_strength)
    return m


def radial_emission_mat(name, center_col, edge_col, strength=1.0, cx=0.5, cy=0.5, radius=0.75, aspect=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (cx, cy, 0.0)
    nt.links.new(tc.outputs["Generated"], sub.inputs[0])
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = (aspect, 1.0, 0.0)
    nt.links.new(sub.outputs["Vector"], mul.inputs[0])
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(mul.outputs["Vector"], ln.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = radius
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    mr.clamp = True
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[0].color = (*edge_col[:3], 1.0)
    ramp.color_ramp.elements[1].color = (*center_col[:3], 1.0)
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def liquid_mat(name, color=(0.012, 0.42, 0.16), rough=0.06, transmission=0.55, emission=0.22,
               ior=1.33, coat=0.5):
    """Glowing emerald culture liquid that still takes glossy reflections."""
    m = principled(name, (*color, 1.0), rough=rough, metal=0.0,
                   **{"Transmission Weight": transmission, "IOR": ior,
                      "Coat Weight": coat, "Coat Roughness": 0.03,
                      "Emission Color": (*color, 1.0), "Emission Strength": emission})
    return m


def glass_mat(name, tint=(0.92, 1.0, 0.97), rough=0.015, ior=1.45, coat=0.35):
    return principled(name, (*tint, 1.0), rough=rough, metal=0.0,
                      **{"Transmission Weight": 1.0, "IOR": ior,
                         "Coat Weight": coat, "Coat Roughness": 0.02})


def bubble_mat(name="Bubble"):
    return principled(name, (0.9, 1.0, 0.96, 1.0), rough=0.005, metal=0.0,
                      **{"Transmission Weight": 1.0, "IOR": 1.18, "Coat Weight": 0.8,
                         "Coat Roughness": 0.01, "Emission Color": (0.55, 1.0, 0.72, 1.0),
                         "Emission Strength": 0.08})


# --------------------------------------------------------------------------- geometry
def link(ob, parent=None):
    bpy.context.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    link(ob, parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def add_cube(name, dims, loc, mat=None, bevel=0.0, segs=2, rot=(0, 0, 0), parent=None):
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
        for p in ob.data.polygons:
            p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    return ob


def add_plane(name, sx, sy, loc, mat, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (sx, sy, 1.0)
    if mat:
        ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


def add_cyl(name, radius, depth, loc, mat=None, rot=(0, 0, 0), verts=48, bevel=0.0,
            parent=None, end_fill="NGON", radius2=None, segs=2):
    if radius2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc,
                                            rotation=rot, end_fill_type=end_fill)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=radius, radius2=radius2, depth=depth,
                                        location=loc, rotation=rot, end_fill_type=end_fill)
    ob = bpy.context.object
    ob.name = name
    if mat:
        ob.data.materials.append(mat)
    if bevel > 0:
        b = ob.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = segs
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(45)
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    return ob


def add_sphere(name, radius, loc, mat=None, scale=(1, 1, 1), segs=32, rings=16, parent=None,
               smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=segs, ring_count=rings)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    if mat:
        ob.data.materials.append(mat)
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    return ob


def add_torus(name, major, minor, loc, mat=None, rot=(0, 0, 0), major_segs=64, minor_segs=12, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=major_segs,
                                     minor_segments=minor_segs, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    if mat:
        ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    return ob


def add_helix(name, loc, radius, length, turns, bevel, mat, rot=(0, 0, 0), phase=0.0,
              taper=0.75, wobble=0.0, n=150, parent=None, axis="Z", bevel_res=3):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 2
    cu.bevel_depth = bevel
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(n - 1)
    for i in range(n):
        u = i / (n - 1)
        ang = 2 * math.pi * turns * u + phase
        prof = (0.22 + 0.78 * math.sin(math.pi * u) ** 0.5) ** taper
        rr = radius * prof
        wob = wobble * math.sin(u * math.pi * 2.3 + phase)
        x = rr * math.cos(ang) + wob
        y = rr * math.sin(ang)
        z = length * (u - 0.5)
        sp.points[i].co = (x, y, z, 1.0)
    ob = bpy.data.objects.new(name, cu)
    link(ob, parent)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    return ob


def add_cyclorama(name, mat, wall_y=4.5, height=9.0, width=24.0, floor_y=-8.0, curve=1.6, n_curve=14, n_floor=6):
    prof = []
    for i in range(n_floor):
        prof.append((floor_y + (wall_y - curve - floor_y) * i / n_floor, 0.0))
    for i in range(n_curve + 1):
        a = -math.pi / 2 + (math.pi / 2) * i / n_curve
        prof.append((wall_y - curve + curve * math.cos(a), curve + curve * math.sin(a)))
    for i in range(1, 7):
        prof.append((wall_y, curve + (height - curve) * i / 6))
    verts, faces = [], []
    nx = 24
    for ix in range(nx + 1):
        x = -width / 2 + width * ix / nx
        for (y, z) in prof:
            verts.append((x, y, z))
    n = len(prof)
    for ix in range(nx):
        for j in range(n - 1):
            a = ix * n + j
            faces.append((a, a + 1, a + n + 1, a + n))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def make_grid_surface(name, cx, cy, sx, sy, z, mat, nx=18, ny=70, parent=None):
    xs = np.linspace(-sx / 2, sx / 2, nx + 1)
    ys = np.linspace(-sy / 2, sy / 2, ny + 1)
    verts = [(float(x), float(y), 0.0) for y in ys for x in xs]
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    link(ob, parent)
    ob.location = (cx, cy, z)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return ob


class WaveSurface:
    """Vertex-animated water: three crossing waves, evaluated per frame."""

    def __init__(self, ob, nx, ny, amp=0.028, phase=0.0, speed=1.0, freq=1.0):
        self.ob = ob
        me = ob.data
        self.base = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", self.base)
        self.base = self.base.reshape(-1, 3)
        self.amp = amp
        self.phase = phase
        self.speed = speed
        self.freq = freq

    def update(self, t):
        x = self.base[:, 0]
        y = self.base[:, 1]
        k = self.freq
        ph = self.phase
        z = self.amp * (
            0.52 * np.sin(k * 2.3 * x + k * 0.9 * y + ph + t * self.speed * 1.9)
            + 0.30 * np.sin(k * 3.9 * x - k * 2.1 * y + ph * 1.7 - t * self.speed * 2.7)
            + 0.18 * np.sin(k * 1.3 * x + k * 4.2 * y + ph * 2.3 + t * self.speed * 3.4)
        )
        co = self.base.copy()
        co[:, 2] = z
        me = self.ob.data
        me.vertices.foreach_set("co", co.ravel())
        me.update()


# --------------------------------------------------------------------------- lights / camera
def aim(ob, target, roll=0.0):
    d = Vector(target) - Vector(ob.location)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion(Vector((0, 0, 1)), roll)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = q


def add_area(name, loc, target, energy, color, size=1.0, size_y=None, parent=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE" if size_y else "SQUARE"
    ld.size = size
    if size_y:
        ld.size_y = size_y
    ob = bpy.data.objects.new(name, ld)
    link(ob, parent)
    ob.location = loc
    aim(ob, target)
    return ob


def add_spot(name, loc, target, energy, color, size_deg=40.0, blend=0.5, radius=0.5, parent=None):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy
    ld.color = color
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    link(ob, parent)
    ob.location = loc
    aim(ob, target)
    return ob


def add_point(name, loc, energy, color, radius=0.1, parent=None):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    link(ob, parent)
    ob.location = loc
    return ob


def add_sun(name, direction, energy, color=(1.0, 0.92, 0.82), angle_deg=1.5):
    """direction = vector the light travels FROM (sun position direction)."""
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new(name, ld)
    link(ob)
    ob.location = Vector(direction[:3]) * 10.0
    aim(ob, (0, 0, 0))
    return ob


def make_camera(sc, lens=50.0, fstop=2.8, focus=3.0):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 0
    cd.dof.focus_distance = focus
    cam = bpy.data.objects.new("Cam", cd)
    link(cam)
    sc.camera = cam
    cam.rotation_mode = "QUATERNION"
    return cam


def set_camera(cam, loc, target, focus=False, lens=None, fstop=None, roll=0.0):
    """focus=True -> focus on target; focus=point -> focus that point; False -> keep distance."""
    cam.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion(Vector((0, 0, 1)), roll)
    cam.rotation_quaternion = q
    if lens is not None:
        cam.data.lens = lens
    if fstop is not None:
        cam.data.dof.aperture_fstop = fstop
    if focus is True:
        cam.data.dof.focus_distance = (Vector(target) - Vector(loc)).length
    elif focus not in (False, None):
        cam.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length


# --------------------------------------------------------------------------- particles
def ico_mesh(name, mat, subdiv=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=1.0)
    ob = bpy.context.object
    me = ob.data
    me.name = name
    if mat:
        me.materials.append(mat)
    bpy.data.objects.remove(ob, do_unlink=True)
    return me


class Cloud:
    """A shared-mesh cloud of small objects, positioned by a callback each frame."""

    def __init__(self, name, n, mat, seed=1, subdiv=1, kind="ico", size=1.0, parent=None):
        if kind == "ico":
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=1.0)
            proto = bpy.context.object
            mesh = proto.data
            mat and mesh.materials.append(mat)
            bpy.data.objects.remove(proto, do_unlink=True)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=12, ring_count=8)
            proto = bpy.context.object
            mesh = proto.data
            mat and mesh.materials.append(mat)
            for p in mesh.polygons:
                p.use_smooth = True
            bpy.data.objects.remove(proto, do_unlink=True)
        self.mesh = mesh
        self.objs = []
        for i in range(n):
            ob = bpy.data.objects.new(f"{name}_{i}", mesh)
            link(ob, parent)
            self.objs.append(ob)
        self.rng = random.Random(seed)
        self.n = n
        self.size = size
        self.parent = parent

    def set(self, i, pos, scale=None):
        ob = self.objs[i]
        ob.location = pos
        if scale is not None:
            ob.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale


# --------------------------------------------------------------------------- text / labels
def text_mesh(name, text, font_path, width=None, size=1.0, extrude=0.0, bevel=0.0, mat=None,
              extrude_bevel=False, loc=(0, 0, 0), rot_z=0.0, parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    cu.font = bpy.data.fonts.load(str(font_path))
    cu.size = size
    cu.fill_mode = "BOTH"
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3 if bevel else 0
    cu.resolution_u = 8
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    if hasattr(cu, "space_character"):
        cu.space_character = 1.04
    ob = bpy.data.objects.new(name, cu)
    link(ob, parent)
    ob.data.materials.append(mat)
    ob.rotation_euler = (math.radians(90), 0, rot_z)
    bpy.context.view_layer.update()
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    w = max(p.x for p in bb) - min(p.x for p in bb)
    if width and w > 1e-6:
        s = width / w
        ob.scale = (s, s, s)
        bpy.context.view_layer.update()
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    cx = (min(p.x for p in bb) + max(p.x for p in bb)) / 2
    cz = (min(p.z for p in bb) + max(p.z for p in bb)) / 2
    ob.location.x += loc[0] - cx
    ob.location.z += loc[2] - cz
    ob.location.y = loc[1]
    return ob


# --------------------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def smoother(x):
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


def catmull(points, t):
    """Smooth Catmull-Rom interpolation through a list of 3-tuples, t in 0..1."""
    n = len(points) - 1
    x = clamp(t) * n
    i = min(int(x), n - 1)
    u = x - i
    p0 = points[max(i - 1, 0)]
    p1 = points[i]
    p2 = points[i + 1]
    p3 = points[min(i + 2, n)]
    out = []
    for k in range(len(p1)):
        a = p0[k]; b = p1[k]; c = p2[k]; d = p3[k]
        out.append(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u +
                          (-a + 3 * b - 3 * c + d) * u * u * u))
    return tuple(out)
