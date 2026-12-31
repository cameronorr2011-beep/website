#!/usr/bin/env python3
"""Shared Blender helpers for the Petrichor 3D short (Blender 4.5, Cycles).

Only geometry, shaders, lights and animation live here. Rendering is done by
petrichor_render.py, always with a GPU device when one is attached.
"""
from __future__ import annotations

import math
import os
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

W, H, FPS, NFRAMES = 1080, 1920, 30, 150
HANDLE = 8                    # extra handle frames at the end of each scene
RENDER_FRAMES = NFRAMES + HANDLE  # 158 frames per scene
PI = math.pi

ASSETS: Path | None = None
RENDER_GPU = True
SAMPLE_OVERRIDE = None
NO_MBLUR = False
VOL_FAST = False
ADAPTIVE_OVERRIDE = None


# =========================================================================== scene
def reset_scene():
    global _DROP_MESH, _SPLASH_MESH, _TORUS_MESH
    _DROP_MESH = None
    _SPLASH_MESH = None
    _TORUS_MESH = None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = FPS
    s.frame_start = 1
    s.frame_end = RENDER_FRAMES
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0
    return s


def setup_render(samples=64, width=W, height=H, gpu=True, motion_blur=True, shutter=0.42,
                 samples_override=None, exposure=0.0, look="AgX - Medium High Contrast"):
    s = bpy.context.scene
    if SAMPLE_OVERRIDE:
        # global --samples override from petrichor_render.py applies to every scene
        samples_override = SAMPLE_OVERRIDE
    s.render.engine = "CYCLES"
    s.render.resolution_x = width
    s.render.resolution_y = height
    s.render.resolution_percentage = 100
    s.render.pixel_aspect_x = 1.0
    s.render.pixel_aspect_y = 1.0
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    s.render.image_settings.color_mode = "RGB"
    s.render.film_transparent = False
    s.render.use_file_extension = True
    s.render.use_motion_blur = bool(motion_blur and not NO_MBLUR)
    s.render.motion_blur_shutter = shutter
    s.render.threads_mode = "AUTO"
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = look
    except Exception:
        s.view_settings.look = "None"
    s.view_settings.exposure = exposure
    s.view_settings.gamma = 1.0

    cy = s.cycles
    cy.samples = int(samples_override or samples)
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = float(ADAPTIVE_OVERRIDE or 0.025)
    cy.adaptive_min_samples = max(12, int((samples_override or samples) // 4))
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        cy.denoising_prefilter = "FAST" if VOL_FAST else "ACCURATE"
    except Exception:
        pass
    if VOL_FAST:
        # FAST pass (--volume-fast): fewer light paths + coarse volume steps; OIDN covers the extra noise
        cy.max_bounces = 5
        cy.diffuse_bounces = 2
        cy.glossy_bounces = 3
        cy.transmission_bounces = 5
        cy.transparent_max_bounces = 8
    else:
        cy.max_bounces = 8
        cy.diffuse_bounces = 3
        cy.glossy_bounces = 4
        cy.transmission_bounces = 10
        cy.transparent_max_bounces = 16
    cy.volume_bounces = 1
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 8.0
    cy.sample_clamp_direct = 0.0
    cy.blur_glossy = 0.5
    cy.use_persistent_data = True
    try:
        cy.volume_max_steps = 48 if VOL_FAST else 128
        cy.volume_step_rate = 2.5 if VOL_FAST else 1.0
    except Exception:
        pass

    if gpu:
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            devs = []
            for backend in ("CUDA", "OPTIX"):
                try:
                    prefs.compute_device_type = backend
                    prefs.get_devices()
                    found = [d for d in prefs.devices if d.type == backend]
                    if found:
                        for d in prefs.devices:
                            d.use = (d.type == backend)
                        devs = [d.name for d in found]
                        print(f"[gpu] backend={backend} devices={devs}", flush=True)
                        break
                except Exception as e:  # noqa: BLE001
                    print(f"[gpu] {backend} unavailable: {e}", flush=True)
            cy.device = "GPU" if devs else "CPU"
            if not devs:
                print("[gpu] no GPU device found, falling back to CPU", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"[gpu] setup failed ({e}); falling back to CPU", flush=True)
            cy.device = "CPU"
    else:
        cy.device = "CPU"
    return s


def set_key_interp(kind="BEZIER"):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = kind
    try:
        bpy.context.preferences.edit.keyframe_new_handle_type = "AUTO_CLAMPED"
    except Exception:
        pass


# =========================================================================== world / lights
def world_hdri(path, strength=1.0, rot_z=0.0, tint=(1, 1, 1), ambient=None):
    s = bpy.context.scene
    w = bpy.data.worlds.new("World")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(path), check_existing=True)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = rot_z
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    if tint != (1, 1, 1):
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs["Fac"].default_value = 1.0
        mix.inputs["Color2"].default_value = (*tint, 1.0)
        nt.links.new(env.outputs["Color"], mix.inputs["Color1"])
        nt.links.new(mix.outputs["Color"], bg.inputs["Color"])
    else:
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def world_color(color=(0.02, 0.025, 0.02), strength=1.0):
    s = bpy.context.scene
    w = bpy.data.worlds.new("World")
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    return w


def _look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_area(name, loc, target, size, power, color=(1, 1, 1), shape="DISK", size_y=None):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = shape
    if shape == "RECTANGLE":
        data.size = size
        data.size_y = size_y or size
    else:
        data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    _look_at(obj, target)
    return obj


def add_point(name, loc, power, color=(1, 1, 1), radius=0.08):
    data = bpy.data.lights.new(name, "POINT")
    data.energy = power
    data.color = color
    data.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    return obj


def add_spot(name, loc, target, power, color=(1, 1, 1), angle=0.5, blend=0.6, radius=0.1):
    data = bpy.data.lights.new(name, "SPOT")
    data.energy = power
    data.color = color
    data.spot_size = angle
    data.spot_blend = blend
    data.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    _look_at(obj, target)
    return obj


def add_sun(name, direction, energy, color=(1, 0.9, 0.8), angle=0.03):
    """direction = the direction the light travels (from sun toward the scene)."""
    data = bpy.data.lights.new(name, "SUN")
    data.energy = energy
    data.color = color
    data.angle = angle
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    return obj


def add_camera(pos0, target0, lens=35.0, fstop=2.8, pos1=None, target1=None, focus=None,
               sensor_fit="VERTICAL", sensor_height=36.0, roll=0.0, mid=None, name="Camera"):
    s = bpy.context.scene
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = sensor_fit
    cd.sensor_height = sensor_height
    cd.sensor_width = 36.0
    cd.clip_start = 0.01
    cd.clip_end = 400.0
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    s.camera = cam
    cam.location = pos0
    _look_at(cam, target0)
    if roll:
        cam.rotation_euler.rotate_axis("Z", roll)

    tgt = bpy.data.objects.new("CamTarget", None)
    tgt.empty_display_size = 0.1
    bpy.context.collection.objects.link(tgt)
    tgt.location = target0
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.aperture_blades = 9

    if focus is not None:
        f = bpy.data.objects.new("Focus", None)
        bpy.context.collection.objects.link(f)
        f.location = focus
        cam.data.dof.focus_object = f
    else:
        cam.data.dof.focus_distance = (Vector(target0) - Vector(pos0)).length

    set_key_interp("BEZIER")
    frames = [1, RENDER_FRAMES]
    if pos1 is None:
        pos1 = pos0
    if target1 is None:
        target1 = target0
    cam.location = pos0
    cam.keyframe_insert("location", frame=1)
    cam.location = pos1
    cam.keyframe_insert("location", frame=RENDER_FRAMES)
    tgt.location = target0
    tgt.keyframe_insert("location", frame=1)
    tgt.location = target1
    tgt.keyframe_insert("location", frame=RENDER_FRAMES)
    if mid is not None:
        # mid = (pos_mid, target_mid, frame)
        pm, tm, fm = mid
        cam.location = pm
        cam.keyframe_insert("location", frame=fm)
        tgt.location = tm
        tgt.keyframe_insert("location", frame=fm)
    return cam, tgt


# =========================================================================== mesh helpers
def link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def new_mesh_obj(name, verts, faces, mat=None, smooth=True, uvs=None, edges=()):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(float(c) for c in v) for v in verts], list(edges), [tuple(f) for f in faces])
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uvs is not None:
        layer = me.uv_layers.new(name="UVMap")
        # uvs: list per vertex
        for poly in me.polygons:
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[me.loops[li].vertex_index]
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        me.materials.append(mat)
    return obj


def bm_to_obj(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        me.materials.append(mat)
    return obj


def add_box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.0, segments=2, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segments,
                        affect="EDGES", clamp_overlap=True, profile=0.5)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    obj = bm_to_obj(name, bm, mat=mat, smooth=smooth)
    obj.rotation_euler = rot
    return obj


def add_plane(name, sx, sy, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, nx=1, ny=1, smooth=False):
    xs = np.linspace(-sx / 2, sx / 2, nx + 1)
    ys = np.linspace(-sy / 2, sy / 2, ny + 1)
    X, Y = np.meshgrid(xs, ys)
    Z = np.zeros_like(X)
    verts = np.stack([X, Y, Z], -1).reshape(-1, 3)
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    obj = new_mesh_obj(name, verts, faces, mat=mat, smooth=smooth)
    obj.location = loc
    obj.rotation_euler = rot
    return obj


def add_uv_sphere(name, loc=(0, 0, 0), scale=1.0, mat=None, segments=24, rings=14, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0)
    if isinstance(scale, (int, float)):
        scale = (scale, scale, scale)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    obj = bm_to_obj(name, bm, mat=mat, smooth=True)
    obj.location = loc
    obj.rotation_euler = rot
    return obj


def add_ico(name, loc=(0, 0, 0), radius=1.0, mat=None, subdiv=2, scale=None, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    if scale is not None:
        bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    obj = bm_to_obj(name, bm, mat=mat, smooth=smooth)
    obj.location = loc
    obj.rotation_euler = rot
    return obj


def add_disc(name, radius, loc=(0, 0, 0), mat=None, segments=48, rot=(0, 0, 0)):
    verts = [(0, 0, 0)] + [(math.cos(2 * PI * i / segments) * radius, math.sin(2 * PI * i / segments) * radius, 0) for i in range(segments)]
    faces = [(0, 1 + i, 1 + (i + 1) % segments) for i in range(segments)]
    obj = new_mesh_obj(name, verts, faces, mat=mat, smooth=False)
    obj.location = loc
    obj.rotation_euler = rot
    return obj


def add_cylinder(name, p0, p1, radius, mat=None, radius2=None, segments=16, smooth=True, caps=True):
    p0 = Vector(p0)
    p1 = Vector(p1)
    d = p1 - p0
    length = d.length
    r2 = radius if radius2 is None else radius2
    verts = []
    for k, (r, z) in enumerate(((radius, 0.0), (r2, length))):
        for i in range(segments):
            a = 2 * PI * i / segments
            verts.append((math.cos(a) * r, math.sin(a) * r, z))
    faces = []
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((i, j, segments + j, segments + i))
    if caps:
        faces.append(tuple(reversed(range(segments))))
        faces.append(tuple(range(segments, 2 * segments)))
    obj = new_mesh_obj(name, verts, faces, mat=mat, smooth=smooth)
    obj.location = p0
    if length > 1e-9:
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = d.to_track_quat("Z", "Y")
    return obj


def add_tube(name, pts, radius, mat=None, resolution=10, bevel_res=2, cyclic=False, taper=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = resolution
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, (p, co) in enumerate(zip(sp.points, pts)):
        p.co = (co[0], co[1], co[2], 1.0)
        if taper is not None:
            p.radius = taper[i]
    sp.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        cu.materials.append(mat)
    return obj


def add_curve_bezier(name, pts, radius, mat=None, resolution=16, bevel_res=3, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = resolution
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, co in zip(sp.bezier_points, pts):
        p.co = co
        p.handle_left_type = "AUTO"
        p.handle_right_type = "AUTO"
    sp.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        cu.materials.append(mat)
    return obj


def make_torus_mesh(name, major_radius=1.0, minor_radius=0.02, major_seg=64, minor_seg=6, mat=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major_radius, minor_radius=minor_radius,
                                     major_segments=major_seg, minor_segments=minor_seg)
    obj = bpy.context.object
    obj.name = name
    me = obj.data
    me.name = name
    if mat is not None:
        me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return obj


# =========================================================================== materials
def set_in(node, name, value):
    if name in node.inputs:
        node.inputs[name].default_value = value
        return True
    return False


def mat_principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metallic=0.0, transmission=0.0,
                   ior=1.45, coat=0.0, coat_rough=0.05, emission=None, emission_strength=0.0,
                   alpha=1.0, subsurface=0.0, subsurface_radius=(1.0, 1.0, 1.0), subsurface_scale=0.01,
                   sheen=0.0, specular=0.5, coat_tint=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color[:3], 1.0)
    set_in(p, "Roughness", rough)
    set_in(p, "Metallic", metallic)
    set_in(p, "Transmission Weight", transmission)
    set_in(p, "IOR", ior)
    set_in(p, "Alpha", alpha)
    set_in(p, "Coat Weight", coat)
    set_in(p, "Coat Roughness", coat_rough)
    set_in(p, "Specular IOR Level", specular)
    if coat_tint is not None:
        set_in(p, "Coat Tint", (*coat_tint[:3], 1.0))
    if subsurface > 0:
        set_in(p, "Subsurface Weight", subsurface)
        set_in(p, "Subsurface Radius", subsurface_radius)
        set_in(p, "Subsurface Scale", subsurface_scale)
    if sheen > 0:
        set_in(p, "Sheen Weight", sheen)
        set_in(p, "Sheen Roughness", 0.5)
    if emission is not None:
        set_in(p, "Emission Color", (*emission[:3], 1.0))
        set_in(p, "Emission Strength", emission_strength)
    return m


def mat_water(name="Water", rough=0.015, tint=(0.90, 0.96, 1.0), emission=0.0):
    m = mat_principled(name, color=tint, rough=rough, transmission=1.0, ior=1.333,
                       coat=0.0, emission=tint, emission_strength=emission)
    return m


def mat_ripple(name="RippleWater"):
    return mat_principled(name, color=(0.90, 0.96, 1.0), rough=0.02, transmission=1.0, ior=1.333,
                          coat=0.15, coat_rough=0.02, specular=0.5)


def mat_emission(name, color=(1.0, 0.6, 0.3), strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    out = nt.nodes.get("Material Output")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def mat_glass(name="Glass", rough=0.02, ior=1.45, tint=(0.97, 0.99, 1.0)):
    return mat_principled(name, color=tint, rough=rough, transmission=1.0, ior=ior)


def mat_plastic_glass(name="GlassDroplet"):
    """Window glass: mostly transparent with a little fresnel reflection, no refraction blur."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.97, 0.99, 1.0, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    gl.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1.0)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.12
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], nt.nodes.get("Material Output").inputs["Surface"])
    return m


def mat_volume_scatter(name, density=0.01, color=(0.7, 0.78, 0.85), anisotropy=0.5, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    out = nt.nodes.get("Material Output")
    sc = nt.nodes.new("ShaderNodeVolumeScatter")
    sc.inputs["Color"].default_value = (*color, 1.0)
    sc.inputs["Density"].default_value = density
    sc.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(sc.outputs["Volume"], out.inputs["Volume"])
    return m


def mat_volume_noise(name, density=2.0, color=(0.95, 0.94, 0.92), scale=2.2, detail=4.0, rough=0.6,
                     distortion=0.6, ramp_lo=0.46, ramp_hi=0.72, anisotropy=0.45,
                     rise_amount=2.6, fade_edges=(0.05, 0.30, 0.70, 0.97), anim_frames=RENDER_FRAMES,
                     noise_w=0.0, y_stretch=1.0, emission_strength=0.0):
    """Wispy volumetric steam: 4D noise drifting upward, soft top/bottom fade."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    out = nt.nodes.get("Material Output")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = rough
    noise.inputs["Distortion"].default_value = distortion
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    # vertical fade: 0 at very bottom, 1 in the core, 0 at top
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMapRange")
    m1.clamp = True
    m1.inputs["From Min"].default_value = fade_edges[0]
    m1.inputs["From Max"].default_value = fade_edges[1]
    m1.inputs["To Min"].default_value = 0.0
    m1.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], m1.inputs["Value"])
    m2 = nt.nodes.new("ShaderNodeMapRange")
    m2.clamp = True
    m2.inputs["From Min"].default_value = fade_edges[2]
    m2.inputs["From Max"].default_value = fade_edges[3]
    m2.inputs["To Min"].default_value = 1.0
    m2.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], m2.inputs["Value"])
    mul_grad = nt.nodes.new("ShaderNodeMath")
    mul_grad.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Result"], mul_grad.inputs[0])
    nt.links.new(m2.outputs["Result"], mul_grad.inputs[1])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = ramp_lo
    cr.color_ramp.elements[1].position = ramp_hi
    nt.links.new(noise.outputs["Fac"], cr.inputs["Fac"])
    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    nt.links.new(cr.outputs["Color"], mul1.inputs[0])
    nt.links.new(mul_grad.outputs[0], mul1.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = density
    nt.links.new(mul1.outputs[0], mul2.inputs[0])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*color, 1.0)
    pv.inputs["Anisotropy"].default_value = anisotropy
    if emission_strength > 0:
        pv.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(mul2.outputs[0], pv.inputs["Density"])
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    # animate the wisp drift: move noise vector upward + evolve 4D W
    if anim_frames > 1:
        set_key_interp("LINEAR")
        mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=1)
        mp.inputs["Location"].default_value = (0.0, 0.0, -rise_amount)
        mp.inputs["Location"].keyframe_insert("default_value", frame=anim_frames)
        noise.inputs["W"].default_value = noise_w
        noise.inputs["W"].keyframe_insert("default_value", frame=1)
        noise.inputs["W"].default_value = noise_w + 1.6
        noise.inputs["W"].keyframe_insert("default_value", frame=anim_frames)
        set_key_interp("BEZIER")
    return m


def add_volume_cube(name, center, size, mat, bevel=0.0):
    obj = add_box(name, size, loc=center, mat=mat, bevel=0.0, smooth=False)
    return obj


def _tex_path(tex_id, suffix_candidates):
    base = Path(ASSETS) / "textures" / tex_id
    for ext in (".jpg", ".png"):
        for suf in suffix_candidates:
            p = base / f"{tex_id}_{suf}{ext}"
            if p.exists():
                return p
    return None


def _load_img(path, non_color=False):
    img = bpy.data.images.load(str(path), check_existing=True)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    return img


def _pbr_nodes(nt, tex_id, scale=1.0, rot_z=0.0, tint=(1, 1, 1), sat=1.0, val=1.0,
               rough_mult=0.8, darken=1.0, bump=0.35, bump_dist=0.02, normal_strength=1.0,
               wet=0.0, ao_mix=0.0, coord="Object", mapping_scale=None):
    """Build PBR texture nodes inside nt. Returns (bsdf, base_color_socket, normal_socket)."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    ms = mapping_scale or (scale, scale, scale)
    if isinstance(ms, (int, float)):
        ms = (ms, ms, ms)
    mp.inputs["Scale"].default_value = ms
    mp.inputs["Rotation"].default_value[2] = rot_z
    nt.links.new(tc.outputs[coord], mp.inputs["Vector"])

    def tex(suffixes, non_color=False, linear=True):
        p = _tex_path(tex_id, suffixes)
        if p is None:
            return None
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = _load_img(p, non_color=non_color)
        if linear:
            n.interpolation = "Linear"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    diff = tex(["diff", "Diffuse"])
    nor = tex(["nor", "nor_gl"], non_color=True)
    rough = tex(["rough", "Rough"], non_color=True)
    disp = tex(["disp", "Displacement"], non_color=True)
    ao = tex(["ao", "AO"], non_color=True)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.name = "PBR"
    set_in(bsdf, "Specular IOR Level", 0.5)
    set_in(bsdf, "IOR", 1.45)
    set_in(bsdf, "Coat Weight", wet)
    set_in(bsdf, "Coat Roughness", 0.06)

    base_socket = None
    if diff is not None:
        col = diff.outputs["Color"]
        if sat != 1.0 or val != 1.0:
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Saturation"].default_value = sat
            hs.inputs["Value"].default_value = val
            nt.links.new(col, hs.inputs["Color"])
            col = hs.outputs["Color"]
        if tint != (1, 1, 1):
            mx = nt.nodes.new("ShaderNodeMixRGB")
            mx.blend_type = "MULTIPLY"
            mx.inputs["Fac"].default_value = 1.0
            mx.inputs["Color2"].default_value = (*tint, 1.0)
            nt.links.new(col, mx.inputs["Color1"])
            col = mx.outputs["Color"]
        if ao_mix > 0 and ao is not None:
            mx = nt.nodes.new("ShaderNodeMixRGB")
            mx.blend_type = "MULTIPLY"
            mx.inputs["Fac"].default_value = 1.0
            nt.links.new(col, mx.inputs["Color1"])
            nt.links.new(ao.outputs["Color"], mx.inputs["Color2"])
            col = mx.outputs["Color"]
        if darken != 1.0:
            mx = nt.nodes.new("ShaderNodeMixRGB")
            mx.blend_type = "MULTIPLY"
            mx.inputs["Fac"].default_value = 1.0
            mx.inputs["Color2"].default_value = (darken, darken * 0.98, darken * 0.95, 1.0)
            nt.links.new(col, mx.inputs["Color1"])
            col = mx.outputs["Color"]
        nt.links.new(col, bsdf.inputs["Base Color"])
        base_socket = col
    else:
        bsdf.inputs["Base Color"].default_value = (0.25, 0.22, 0.2, 1.0)

    if rough is not None:
        rm = nt.nodes.new("ShaderNodeMath")
        rm.operation = "MULTIPLY"
        rm.use_clamp = True
        rm.inputs[1].default_value = rough_mult
        nt.links.new(rough.outputs["Color"], rm.inputs[0])
        nt.links.new(rm.outputs[0], bsdf.inputs["Roughness"])
    else:
        set_in(bsdf, "Roughness", 0.5 * rough_mult)

    # tangent-space normal first, then a bump layer from displacement on top
    last_normal = None
    if nor is not None:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
        last_normal = nm.outputs["Normal"]
    if disp is not None and bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = bump_dist
        nt.links.new(disp.outputs["Color"], bp.inputs["Height"])
        if last_normal is not None:
            nt.links.new(last_normal, bp.inputs["Normal"])
        last_normal = bp.outputs["Normal"]
    if last_normal is not None:
        nt.links.new(last_normal, bsdf.inputs["Normal"])
    return bsdf, base_socket, last_normal


def mat_pbr(name, tex_id, scale=1.0, rot_z=0.0, tint=(1, 1, 1), sat=1.0, val=1.0,
            rough_mult=0.8, darken=1.0, bump=0.35, bump_dist=0.02, normal_strength=1.0,
            wet=0.0, ao_mix=0.0, coat_rough=0.06, metallic=0.0, add_noise_variation=0.0,
            coord="Object", mapping_scale=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    bsdf, base, _ = _pbr_nodes(nt, tex_id, scale=scale, rot_z=rot_z, tint=tint, sat=sat, val=val,
                               rough_mult=rough_mult, darken=darken, bump=bump, bump_dist=bump_dist,
                               normal_strength=normal_strength, wet=wet, ao_mix=ao_mix, coord=coord,
                               mapping_scale=mapping_scale)
    set_in(bsdf, "Coat Roughness", coat_rough)
    set_in(bsdf, "Metallic", metallic)
    if add_noise_variation > 0:
        # subtle large-scale noise variation so no surface is one flat tone
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 1.6
        ns.inputs["Detail"].default_value = 3.0
        ns.inputs["Roughness"].default_value = 0.55
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMixRGB")
        mx.blend_type = "OVERLAY"
        mx.inputs["Fac"].default_value = add_noise_variation
        if base is not None:
            nt.links.new(base, mx.inputs["Color1"])
        else:
            mx.inputs["Color1"].default_value = (0.25, 0.22, 0.2, 1.0)
        nt.links.new(ns.outputs["Color"], mx.inputs["Color2"])
        nt.links.new(mx.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], nt.nodes.get("Material Output").inputs["Surface"])
    return m


def mat_pbr_ground(name, tex_id, scale=1.0, puddle_z=-0.01, soft=0.0012, wet=1.0, darken=0.48,
                   rough_mult=0.82, bump=0.55, bump_dist=0.03, tint=(1, 1, 1), rot_z=0.0,
                   puddle_color=(0.012, 0.012, 0.011), puddle_rough=0.022, edge_noise=0.5,
                   mapping_scale=None):
    """Wet PBR ground with a flat mirror-water material in low areas (world Z <= puddle_z)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    out = nt.nodes.get("Material Output")
    bsdf, _, normal = _pbr_nodes(nt, tex_id, scale=scale, rot_z=rot_z, tint=tint, val=1.0,
                                 rough_mult=rough_mult, darken=darken, bump=bump, bump_dist=bump_dist,
                                 wet=wet, coord="Object", mapping_scale=mapping_scale)
    set_in(bsdf, "Coat Roughness", 0.05)
    # puddle water
    pw = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pw.inputs["Base Color"].default_value = (*puddle_color, 1.0)
    set_in(pw, "Roughness", puddle_rough)
    set_in(pw, "IOR", 1.333)
    set_in(pw, "Specular IOR Level", 0.5)
    set_in(pw, "Coat Weight", 0.0)
    # tiny ripple breakup on the puddle normal
    if normal is not None:
        # do not reuse the asphalt normal for the water; puddle stays flat
        pass
    # mask from world Z: below puddle_z -> 1 (water), above -> 0 (asphalt)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    # break the edge with object-space noise
    tco = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 5.5
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(tco.outputs["Object"], nz.inputs["Vector"])
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], sub.inputs[0])
    amp = nt.nodes.new("ShaderNodeMath")
    amp.operation = "MULTIPLY"
    amp.inputs[1].default_value = edge_noise * 0.02
    nt.links.new(sub.outputs[0], amp.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs["Z"], add.inputs[0])
    nt.links.new(amp.outputs[0], add.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = puddle_z - soft
    mr.inputs["From Max"].default_value = puddle_z + soft
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(add.outputs[0], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(pw.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def mat_cloth(name, tex_id="knitted_fleece", color=(1, 1, 1), scale=2.0, rough_mult=1.0, wet=0.0,
              sheen=0.5, bump=0.5, coord="Object", mapping_scale=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    bsdf, base, _ = _pbr_nodes(nt, tex_id, scale=scale, tint=color, rough_mult=rough_mult, wet=wet,
                               bump=bump, bump_dist=0.02, coord=coord, mapping_scale=mapping_scale, val=1.0)
    set_in(bsdf, "Sheen Weight", sheen)
    set_in(bsdf, "Sheen Roughness", 0.5)
    set_in(bsdf, "Subsurface Weight", 0.05)
    nt.links.new(bsdf.outputs["BSDF"], nt.nodes.get("Material Output").inputs["Surface"])
    return m


def wet_materials(mats, coat=0.55, rough_mult=0.7, clear_if_alpha=True):
    """Make imported Poly Haven materials look rain-wet. Safe to call repeatedly."""
    for m in mats:
        if m is None or m.get("_wet_done"):
            continue
        m["_wet_done"] = 1
        if not m.use_nodes:
            continue
        nt = m.node_tree
        for n in nt.nodes:
            if n.type != "BSDF_PRINCIPLED":
                continue
            set_in(n, "Coat Weight", coat)
            set_in(n, "Coat Roughness", 0.055)
            # roughness multiply
            inp = n.inputs.get("Roughness")
            if inp is not None:
                if inp.is_linked:
                    src = inp.links[0].from_socket
                    mth = nt.nodes.new("ShaderNodeMath")
                    mth.operation = "MULTIPLY"
                    mth.use_clamp = True
                    mth.inputs[1].default_value = rough_mult
                    nt.links.new(src, mth.inputs[0])
                    nt.links.new(mth.outputs[0], inp)
                else:
                    inp.default_value = max(0.02, inp.default_value * rough_mult)


def mat_leaf(name, base=(0.06, 0.20, 0.035), base2=(0.13, 0.30, 0.06), rough=0.22, coat=0.6,
             veins=1.0, translucency=0.0, bump=0.28):
    """Wet leaf material with procedural colour variation, veins and bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    # broad mottling
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.6
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*base, 1.0)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = (*base2, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    # vein pattern: two families of diagonal lines + midrib
    def vein_wave(scale_x, scale_y, phase):
        mulx = nt.nodes.new("ShaderNodeMath"); mulx.operation = "MULTIPLY"; mulx.inputs[1].default_value = scale_x
        muly = nt.nodes.new("ShaderNodeMath"); muly.operation = "MULTIPLY"; muly.inputs[1].default_value = scale_y
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
        nt.links.new(sep.outputs["X"], mulx.inputs[0]); nt.links.new(sep.outputs["Y"], muly.inputs[0])
        nt.links.new(mulx.outputs[0], add.inputs[0]); nt.links.new(muly.outputs[0], add.inputs[1])
        if phase:
            ph = nt.nodes.new("ShaderNodeMath"); ph.operation = "ADD"; ph.inputs[1].default_value = phase
            nt.links.new(add.outputs[0], ph.inputs[0]); add = ph
        sine = nt.nodes.new("ShaderNodeMath"); sine.operation = "SINE"
        nt.links.new(add.outputs[0], sine.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        nt.links.new(sine.outputs[0], ab.inputs[0])
        rampv = nt.nodes.new("ShaderNodeValToRGB")
        rampv.color_ramp.elements[0].position = 0.0
        rampv.color_ramp.elements[0].color = (1, 1, 1, 1)
        rampv.color_ramp.elements[1].position = 0.13
        rampv.color_ramp.elements[1].color = (0, 0, 0, 1)
        nt.links.new(ab.outputs[0], rampv.inputs["Fac"])
        return rampv.outputs["Color"]
    v1 = vein_wave(38.0, 16.0, 0.0)
    v2 = vein_wave(38.0, -16.0, 0.0)
    mxv = nt.nodes.new("ShaderNodeMath"); mxv.operation = "MAXIMUM"
    nt.links.new(v1, mxv.inputs[0]); nt.links.new(v2, mxv.inputs[1])
    # color veins lighter
    cvein = nt.nodes.new("ShaderNodeMixRGB"); cvein.blend_type = "MIX"
    cvein.inputs["Color2"].default_value = (base2[0] * 1.55, base2[1] * 1.35, base2[2] * 1.4, 1.0)
    nt.links.new(ramp.outputs["Color"], cvein.inputs["Color1"])
    vfac = nt.nodes.new("ShaderNodeMath"); vfac.operation = "MULTIPLY"; vfac.inputs[1].default_value = 0.35 * veins
    nt.links.new(mxv.outputs[0], vfac.inputs[0]); nt.links.new(vfac.outputs[0], cvein.inputs["Fac"])
    nt.links.new(cvein.outputs["Color"], p.inputs["Base Color"])
    # bump: veins + fine noise
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.004
    nt.links.new(mxv.outputs[0], bp.inputs["Height"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 45.0; n2.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["UV"], n2.inputs["Vector"])
    bp2 = nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = bump * 0.5; bp2.inputs["Distance"].default_value = 0.002
    nt.links.new(n2.outputs["Fac"], bp2.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bp2.inputs["Normal"])
    nt.links.new(bp2.outputs["Normal"], p.inputs["Normal"])
    set_in(p, "Roughness", rough)
    set_in(p, "Coat Weight", coat)
    set_in(p, "Coat Roughness", 0.035)
    set_in(p, "Subsurface Weight", translucency)
    if translucency > 0:
        set_in(p, "Subsurface Radius", (0.02, 0.04, 0.008))
        set_in(p, "Subsurface Scale", 0.01)
    set_in(p, "Sheen Weight", 0.15)
    return m


def mat_petal(name, c_base=(0.92, 0.55, 0.55), c_edge=(0.99, 0.90, 0.86), c_tip=(0.98, 0.78, 0.76),
              rough=0.34, coat=0.30, sss=0.40, variation=0.12, vein=0.18, sheen=0.42):
    """Peony petal: cream/rose gradient along V, radial veins, wet coat and subsurface."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    # gradient V: base -> middle -> tip
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.02; e[0].color = (*c_base, 1.0)
    e[1].position = 0.55; e[1].color = (*c_edge, 1.0)
    mid = e.new(0.88); mid.color = (*c_tip, 1.0)
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    # fine length-wise streaks (veins) from noise stretched along V
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (38.0, 3.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.55
    nz.inputs["Distortion"].default_value = 0.8
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position = 0.42; vr.color_ramp.elements[0].color = (0, 0, 0, 1)
    vr.color_ramp.elements[1].position = 0.70; vr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs["Fac"], vr.inputs["Fac"])
    vmix = nt.nodes.new("ShaderNodeMixRGB"); vmix.blend_type = "MIX"
    vmix.inputs["Color2"].default_value = (c_base[0] * 0.82, c_base[1] * 0.62, c_base[2] * 0.66, 1.0)
    nt.links.new(ramp.outputs["Color"], vmix.inputs["Color1"])
    vf = nt.nodes.new("ShaderNodeMath"); vf.operation = "MULTIPLY"; vf.inputs[1].default_value = vein
    nt.links.new(vr.outputs["Color"], vf.inputs[0]); nt.links.new(vf.outputs[0], vmix.inputs["Fac"])
    # per-object random tone variation
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = 0.0; rng.inputs["From Max"].default_value = 1.0
    rng.inputs["To Min"].default_value = 1.0 - variation; rng.inputs["To Max"].default_value = 1.0 + variation * 0.4
    nt.links.new(oi.outputs["Random"], rng.inputs["Value"])
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    nt.links.new(vmix.outputs["Color"], hs.inputs["Color"])
    nt.links.new(rng.outputs["Result"], hs.inputs["Value"])
    hs.inputs["Saturation"].default_value = 0.95
    nt.links.new(hs.outputs["Color"], p.inputs["Base Color"])
    # bump from vein noise + fine cellular bump
    bp1 = nt.nodes.new("ShaderNodeBump"); bp1.inputs["Strength"].default_value = 0.18; bp1.inputs["Distance"].default_value = 0.003
    nt.links.new(vr.outputs["Color"], bp1.inputs["Height"])
    nf = nt.nodes.new("ShaderNodeTexNoise"); nf.inputs["Scale"].default_value = 70.0; nf.inputs["Detail"].default_value = 2.5
    nt.links.new(tc.outputs["UV"], nf.inputs["Vector"])
    bp2 = nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = 0.12; bp2.inputs["Distance"].default_value = 0.001
    nt.links.new(nf.outputs["Fac"], bp2.inputs["Height"]); nt.links.new(bp1.outputs["Normal"], bp2.inputs["Normal"])
    nt.links.new(bp2.outputs["Normal"], p.inputs["Normal"])
    set_in(p, "Roughness", rough)
    set_in(p, "Coat Weight", coat)
    set_in(p, "Coat Roughness", 0.04)
    set_in(p, "Subsurface Weight", sss)
    set_in(p, "Subsurface Radius", (0.012, 0.006, 0.004))
    set_in(p, "Subsurface Scale", 0.012)
    set_in(p, "Sheen Weight", sheen)
    set_in(p, "Sheen Roughness", 0.45)
    set_in(p, "IOR", 1.42)
    return m


# =========================================================================== ground / geometry
def make_ground(name, xs, ys, raw_fn, puddle_z, mat):
    X, Y = np.meshgrid(xs, ys)
    Z = raw_fn(X, Y)
    Z = np.maximum(Z, puddle_z)
    verts = np.stack([X, Y, Z], axis=-1).reshape(-1, 3)
    nx = len(xs); ny = len(ys)
    faces = []
    for j in range(ny - 1):
        row = j * nx
        nxt = row + nx
        for i in range(nx - 1):
            faces.append((row + i, row + i + 1, nxt + i + 1, nxt + i))
    obj = new_mesh_obj(name, verts, faces, mat=mat, smooth=True)
    return obj


def fbm_xy(X, Y, seed=0.0, octaves=3, base=1.0):
    """Cheap smooth pseudo-fbm in [-1, 1] built from rotated sine waves."""
    rng = np.random.default_rng(int(seed * 1000) % 100000 + 7)
    out = np.zeros_like(np.asarray(X, dtype=float))
    amp = 1.0
    tot = 0.0
    freq = base
    for o in range(octaves):
        for k in range(3):
            ang = rng.uniform(0, 2 * PI)
            ph = rng.uniform(0, 2 * PI)
            out += amp * np.sin((np.asarray(X) * math.cos(ang) + np.asarray(Y) * math.sin(ang)) * freq + ph)
            tot += abs(amp)
        amp *= 0.55
        freq *= 2.07
    return out / max(tot, 1e-6)


def gauss2(X, Y, cx, cy, sx, sy):
    return np.exp(-(((np.asarray(X) - cx) / sx) ** 2 + ((np.asarray(Y) - cy) / sy) ** 2))


def find_low_sites(raw_fn, pz, xr, yr, n, seed=1, min_sep=0.35, z=None, tries=4000, threshold=0.0025):
    rng = random.Random(seed)
    pts = []
    for _ in range(tries):
        if len(pts) >= n:
            break
        x = rng.uniform(*xr); y = rng.uniform(*yr)
        if float(raw_fn(x, y)) < pz - threshold:
            if all((x - px) ** 2 + (y - py) ** 2 > min_sep ** 2 for px, py, _ in pts):
                pts.append((x, y, pz if z is None else z))
    return pts


# =========================================================================== rain / water FX
_DROP_MESH = None
_SPLASH_MESH = None
_TORUS_MESH = None


def _drop_mesh():
    global _DROP_MESH
    if _DROP_MESH is None or _DROP_MESH.name not in bpy.data.meshes:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        # subtle taper toward the top
        for v in bm.verts:
            if v.co.z > 0:
                f = max(0.28, 1.0 - 0.55 * v.co.z)
                v.co.x *= f; v.co.y *= f
        me = bpy.data.meshes.new("RainDropMesh")
        bm.to_mesh(me); bm.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        _DROP_MESH = me
    return _DROP_MESH


def add_rain(name, area_x, area_y, z_top, z_bot, count=180, speed=(5.5, 7.5), radius=(0.0025, 0.0045),
             aspect=(11.0, 18.0), wind=(0.12, 0.03), seed=1, mat=None, f0=1, f1=RENDER_FRAMES, emission=0.0):
    """Real falling drops. area_x/area_y are (min,max). Drops loop from z_top to z_bot."""
    rng = random.Random(seed)
    mesh = _drop_mesh()
    if mat is None:
        mat = mat_water(f"RainWater_{name}", emission=emission)
    me = mesh.copy()
    me.name = f"{name}_mesh"
    me.materials.clear()
    me.materials.append(mat)
    vel = Vector((wind[0], wind[1], -1.0)).normalized()
    rot = vel.to_track_quat("Z", "Y").to_euler()
    set_key_interp("LINEAR")
    Hspan = z_top - z_bot
    eps = 0.0015
    objs = []
    for i in range(count):
        r = rng.uniform(*radius)
        asp = rng.uniform(*aspect)
        x = rng.uniform(*area_x)
        y = rng.uniform(*area_y)
        v = rng.uniform(*speed)
        period = Hspan / v
        tau0 = rng.random() * period
        o = bpy.data.objects.new(f"{name}_{i:03d}", me)
        bpy.context.collection.objects.link(o)
        o.rotation_euler = rot
        o.scale = (r, r, r * asp)
        z0 = z_top - tau0 * v
        o.location = (x, y, z0)
        o.keyframe_insert("location", frame=f0)
        # wraps
        t = period - tau0
        while f0 + t * FPS < f1:
            fw = f0 + t * FPS
            o.location = (x, y, z_bot + v * eps)
            o.keyframe_insert("location", frame=fw - eps * FPS)
            o.location = (x, y, z_top - v * eps)
            o.keyframe_insert("location", frame=fw + eps * FPS)
            t += period
        t_end = (f1 - f0) / FPS
        z_end = z_top - (((tau0 + t_end) % period) * v)
        o.location = (x, y, z_end)
        o.keyframe_insert("location", frame=f1)
        objs.append(o)
    set_key_interp("BEZIER")
    return objs


def _splash_mesh(mat):
    global _SPLASH_MESH
    if _SPLASH_MESH is not None and _SPLASH_MESH.name in bpy.data.meshes:
        return _SPLASH_MESH
    bm = bmesh.new()
    # slim centre jet
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0,
                               matrix=Matrix.Translation((0, 0, 0.050)) @ Matrix.Diagonal((0.0085, 0.0085, 0.048, 1.0)))
    # a few fine corona droplets thrown outward
    for k in range(7):
        rng_s = random.Random(17 + k)
        a = 2 * PI * k / 7 + rng_s.uniform(-0.25, 0.25)
        rr = rng_s.uniform(0.022, 0.045)
        zz = rng_s.uniform(0.016, 0.046)
        tilt = rng_s.uniform(0.35, 0.85)
        M = (Matrix.Translation((math.cos(a) * rr, math.sin(a) * rr, zz))
             @ Euler((math.cos(a) * tilt, math.sin(a) * tilt, 0)).to_matrix().to_4x4()
             @ Matrix.Diagonal((0.0042, 0.0042, rng_s.uniform(0.010, 0.020), 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=M)
    me = bpy.data.meshes.new("SplashMesh")
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    _SPLASH_MESH = me
    return me


def add_splashes(name, sites, mat, count_per_site=2, scale=(0.55, 1.15), seed=3, z_jitter=0.004):
    rng = random.Random(seed)
    mesh = _splash_mesh(mat)
    set_key_interp("LINEAR")
    objs = []
    Hf = RENDER_FRAMES
    for si, (x, y, z) in enumerate(sites):
        for k in range(count_per_site):
            sc = rng.uniform(*scale)
            period = rng.randint(46, 78)
            phase = rng.randint(0, period - 1) + (RENDER_FRAMES // count_per_site) * k
            o = bpy.data.objects.new(f"{name}_{si}_{k}", mesh)
            bpy.context.collection.objects.link(o)
            o.rotation_euler = (0, 0, rng.uniform(0, 2 * PI))
            bpy.context.view_layer.update()
            zz = z + z_jitter
            # repeat cycle with offset so splashes appear throughout the clip
            t0 = phase - period
            while t0 < Hf + 12:
                f0 = 1 + t0
                dur = rng.randint(8, 12)
                for fr, s in ((f0 - 1, 0.0001), (f0 + 0.5, 0.07 * sc), (f0 + dur * 0.45, sc), (f0 + dur, 0.0001)):
                    if fr < 0:
                        continue
                    o.location = (x, y, zz + 0.001)
                    o.scale = (s, s, s)
                    o.keyframe_insert("location", frame=fr)
                    o.keyframe_insert("scale", frame=fr)
                t0 += period
            objs.append(o)
    set_key_interp("BEZIER")
    return objs


def add_ripples(name, sites, mat, max_r=(0.10, 0.30), cycles=4, period=38, z_off=0.002, seed=4, thickness=0.0065):
    global _TORUS_MESH
    if _TORUS_MESH is None or _TORUS_MESH.name not in bpy.data.meshes:
        tmp = make_torus_mesh("RippleTorusBase", major_radius=1.0, minor_radius=thickness, major_seg=56, minor_seg=6, mat=mat)
        _TORUS_MESH = tmp.data
        _TORUS_MESH.name = "RippleTorusMesh"
        bpy.data.objects.remove(tmp, do_unlink=True)
    rng = random.Random(seed)
    set_key_interp("LINEAR")
    objs = []
    Hf = RENDER_FRAMES
    for si, (x, y, z) in enumerate(sites):
        for c in range(cycles):
            rmax = rng.uniform(*max_r)
            per = period + rng.randint(-4, 8)
            start = 1 + int((c + rng.random() * 0.35) * per)
            o = bpy.data.objects.new(f"{name}_{si}_{c}", _TORUS_MESH)
            bpy.context.collection.objects.link(o)
            o.location = (x, y, z + z_off)
            # one ripple expands from start to start+per, then disappears
            keys = [(start - 1.0, 0.0001), (start + 0.4, 0.020), (start + per * 0.55, rmax * 0.55), (start + per * 0.98, rmax), (start + per + 0.5, 0.0001)]
            for fr, sr in keys:
                o.scale = (sr, sr, 0.085)
                o.keyframe_insert("scale", frame=fr)
            objs.append(o)
    set_key_interp("BEZIER")
    return objs


def add_glints(name, sites, z_off=0.003, emission=(1.0, 0.8, 0.55), strength=14.0):
    """Tiny rain-impact glints/points on water (bokeh highlights, not flat paint)."""
    m = mat_emission(name + "_mat", emission, strength)
    out = []
    for i, (x, y, z) in enumerate(sites):
        o = add_uv_sphere(f"{name}_{i}", (x, y, z + z_off), (0.006, 0.006, 0.003), m, segments=8, rings=6)
        out.append(o)
    return out


def add_drip_streams(name, edge_y, z_top, z_bot, xs, mat, seed=7, width=(0.003, 0.007), gap=0.0, drops_per=3):
    """Roof-edge drips: individual elongated drops that detach, fall and repeat."""
    rng = random.Random(seed)
    out = []
    set_key_interp("LINEAR")
    Hf = RENDER_FRAMES
    for i, x in enumerate(xs):
        w = rng.uniform(*width)
        for k in range(drops_per):
            r = w * rng.uniform(0.85, 1.35)
            period = rng.uniform(16.0, 38.0)        # frames between drops
            dur = rng.uniform(7.0, 10.5)            # fall frames
            phase = rng.uniform(0.0, period)
            yoff = rng.uniform(-0.012, 0.028)
            xoff = rng.uniform(-0.018, 0.018)
            o = add_uv_sphere(f"{name}_{i}_{k}", (x + xoff, edge_y + yoff, z_top),
                              (r, r, r * rng.uniform(2.4, 3.6)), mat, segments=10, rings=8)
            f0 = 1.0 + phase - period
            while f0 < Hf + 2:
                o.location = (x + xoff, edge_y + yoff, z_top)
                o.keyframe_insert("location", frame=f0)
                o.location = (x + xoff, edge_y + yoff, z_bot)
                o.keyframe_insert("location", frame=f0 + dur)
                o.location = (x + xoff, edge_y + yoff, z_bot - 0.004)
                o.keyframe_insert("location", frame=f0 + dur + 0.4)
                o.location = (x + xoff, edge_y + yoff, z_top - 0.004)
                o.keyframe_insert("location", frame=f0 + dur + 0.8)
                f0 += period
            out.append(o)
    set_key_interp("BEZIER")
    return out


# =========================================================================== Poly Haven models
def _clear_parent_keep(o):
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw


def import_gltf(rel_path, loc=(0, 0, 0), rot=(0, 0, 0), height=None, size=None, name=None, wet=0.0,
                rough_mult=0.72, coat_rough=0.06):
    path = Path(ASSETS) / "models" / rel_path
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"no meshes imported from {path}")
    for o in meshes:
        _clear_parent_keep(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(new):
        try:
            if o == obj:
                continue
            bpy.data.objects.remove(o, do_unlink=True)
        except ReferenceError:
            pass
        except Exception:
            pass
    # bake bottom-centre anchor and scale into mesh data
    cs = [Vector(c) for c in obj.bound_box]
    mn = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs)))
    mx = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))
    dim = mx - mn
    s = 1.0
    if height is not None:
        s = height / max(dim.z, 1e-6)
    elif size is not None:
        s = size / max(dim.x, dim.y, dim.z, 1e-6)
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    M = Matrix.Diagonal((s, s, s, 1.0)) @ Matrix.Translation((-cx, -cy, -mn.z))
    obj.data.transform(M)
    obj.data.update()
    obj.name = name or rel_path.split("/")[0]
    obj.location = loc
    obj.rotation_euler = rot
    if wet > 0:
        wet_materials(list(obj.data.materials), coat=wet, rough_mult=rough_mult)
        for m in obj.data.materials:
            if m:
                for n in m.node_tree.nodes if m.use_nodes else []:
                    if n.type == "BSDF_PRINCIPLED":
                        set_in(n, "Coat Roughness", coat_rough)
    return obj


def duplicate_linked(obj, placements, name_prefix=None, collection=None):
    """placements: list of (loc, rot_z_or_euler_tuple, scale). Returns copies."""
    out = []
    for i, pl in enumerate(placements):
        loc, rot, sc = pl
        c = obj.copy()
        (collection or bpy.context.collection).objects.link(c)
        c.location = loc
        if isinstance(rot, (int, float)):
            c.rotation_euler = (0, 0, rot)
        else:
            c.rotation_euler = rot
        if isinstance(sc, (int, float)):
            c.scale = (sc, sc, sc)
        else:
            c.scale = sc
        if name_prefix:
            c.name = f"{name_prefix}_{i:02d}"
        out.append(c)
    return out


# =========================================================================== foliage helpers
def make_blade_tuft(name, mat, seed=0, blades=14, height=0.22, spread=0.05, width=0.008, curve=0.5):
    """Procedural curved grass blades as one mesh (for curb/garden edges)."""
    rng = random.Random(seed)
    verts = []
    faces = []
    uvs = []
    for b in range(blades):
        bx = rng.uniform(-spread, spread)
        by = rng.uniform(-spread, spread)
        ang = rng.uniform(0, 2 * PI)
        h = height * rng.uniform(0.55, 1.15)
        w = width * rng.uniform(0.7, 1.3)
        bend = curve * rng.uniform(0.4, 1.0) * h
        dx, dy = math.cos(ang), math.sin(ang)
        nseg = 5
        base = len(verts)
        for k in range(nseg + 1):
            t = k / nseg
            ww = w * (1.0 - t) ** 0.7 + 0.0005
            hz = h * t
            rr = bend * t * t
            cx = bx + dx * rr
            cy = by + dy * rr
            px, py = -dy, dx
            z = hz
            # ribbon perpendicular to bend direction
            verts.append((cx - px * ww, cy - py * ww, z)); uvs.append((0.0, t))
            verts.append((cx + px * ww, cy + py * ww, z)); uvs.append((1.0, t))
        for k in range(nseg):
            a = base + k * 2
            faces.append((a, a + 1, a + 3, a + 2))
    return new_mesh_obj(name, verts, faces, mat=mat, smooth=True, uvs=uvs)


def make_uniform_grid_mesh(us, vs, fn, name, mat, uv=True):
    """Generic parametric sheet: fn(u,v)->(x,y,z), uvs are (u,v)."""
    nu, nv = len(us), len(vs)
    verts = []; uvl = []
    for j in range(nv):
        v = vs[j]
        for i in range(nu):
            u = us[i]
            verts.append(fn(u, v))
            uvl.append((u, v))
    faces = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i
            faces.append((a, a + 1, a + nu + 1, a + nu))
    return new_mesh_obj(name, verts, faces, mat=mat, smooth=True, uvs=uvl if uv else None)


def add_steam_curve_wisps(name, origin, mat, n=3, height=0.3, seed=0):
    """Thin alpha wisps; used only as a tiny garnish (volumes do the main steam)."""
    rng = random.Random(seed)
    out = []
    ox, oy, oz = origin
    for k in range(n):
        pts = []
        for i in range(14):
            t = i / 13
            a = t * 5.5 + k * 2.1 + rng.uniform(-0.2, 0.2)
            rad = 0.012 + 0.035 * t
            pts.append((ox + math.cos(a) * rad + 0.02 * t, oy + math.sin(a) * rad * 0.7, oz + height * t))
        out.append(add_tube(f"{name}_{k}", pts, 0.006, mat, resolution=6, bevel_res=2,
                            taper=[1.0 - 0.8 * (i / 13) for i in range(14)]))
    return out


def mat_wisp(name="SteamWisp", alpha=0.10):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0.95, 0.94, 0.92, 1.0)
    set_in(p, "Roughness", 1.0)
    set_in(p, "Alpha", alpha)
    set_in(p, "Emission Color", (0.9, 0.9, 0.9, 1.0))
    set_in(p, "Emission Strength", 0.25)
    return m


def mat_foliage(name, c1=(0.025, 0.055, 0.02), c2=(0.07, 0.14, 0.035), rough=0.46, coat=0.18,
                scale=3.0, bump=0.45, emission=None):
    """Wet foliage clumps / hedges driven by object-space noise (no UV needed)."""
    m = mat_principled(name, color=c2, rough=rough, coat=coat, coat_rough=0.16, sheen=0.1, specular=0.35)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * 0.6, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.2
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.62
    nz.inputs["Distortion"].default_value = 0.9
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.36; cr.color_ramp.elements[0].color = (*c1, 1.0)
    cr.color_ramp.elements[1].position = 0.68; cr.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    if emission is not None:
        set_in(p, "Emission Color", (*emission[:3], 1.0))
        set_in(p, "Emission Strength", 0.02)
    return m


def add_foliage_blob(name, loc, scale, mat, seed=0, subdiv=2, bumps=0.3, lobes=20):
    """Leafy bush / tree crown: a cluster of many small displaced lobes (no giant flat facets).
    `lobes` is the caller's density hint; the builder adds 50% more, smaller lobes so crowns
    read as fine leaf masses instead of big rounded bubbles."""
    rng = random.Random(seed * 7919 + 13)
    if isinstance(scale, (int, float)):
        scale = (scale, scale, scale)
    sx, sy, sz = scale
    bm = bmesh.new()

    def add_lobe(cx, cy, cz, rx, ry, rz, sub, jitter):
        ret = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        ph = rng.uniform(0, 6.28)
        ph2 = rng.uniform(0, 6.28)
        for v in ret["verts"]:
            n = v.co.normalized()
            f = 1.0 + jitter * (0.50 * math.sin(n.x * 5.7 + ph) * math.cos(n.y * 4.9 + ph2)
                                + 0.40 * math.sin(n.z * 6.8 + ph * 1.3) + 0.5 * (rng.random() - 0.5))
            v.co.x = cx + n.x * rx * f
            v.co.y = cy + n.y * ry * f
            v.co.z = cz + n.z * rz * f

    # inner mass so the crown is not see-through
    add_lobe(0.0, 0.0, -0.05 * sz, sx * 0.58, sy * 0.58, sz * 0.55, 2, bumps)
    # outer lobes on a lumpy ellipsoid shell (denser at the top/outside)
    n_lobes = int(lobes * 1.55)
    lr_comp = math.sqrt(20.0 / max(4.0, float(n_lobes)))
    for i in range(n_lobes):
        u = rng.uniform(-0.60, 1.0)
        th = rng.uniform(0.0, 2 * PI)
        shell = math.sqrt(max(0.05, 1.0 - min(0.96, abs(u)) ** 2))
        rad_f = rng.uniform(0.46, 0.90)
        cx = math.cos(th) * shell * rad_f * sx
        cy = math.sin(th) * shell * rad_f * sy
        cz = u * sz * 0.62 * rad_f
        lr = rng.uniform(0.16, 0.28) * lr_comp * (1.0 - 0.18 * max(0.0, u))
        add_lobe(cx, cy, cz, sx * lr * rng.uniform(0.9, 1.2), sy * lr * rng.uniform(0.9, 1.2),
                 sz * lr * rng.uniform(0.78, 1.05), 2, bumps * 1.15)
    obj = bm_to_obj(name, bm, mat=mat, smooth=True)
    obj.location = loc
    obj.rotation_euler = (0, 0, rng.uniform(0, 6.28))
    return obj


def make_leaf_sheet(name, length, width, mat, yaw=0.0, pitch=0.0, roll=0.0, loc=(0, 0, 0), curl=0.35,
                    waves=0.08, serration=0.0, nu=11, nv=15, fold=0.22, seed=0):
    """Ovate leaf as a parametric sheet. Grows along +Y, UVs (0..1, 0..1)."""
    us = np.linspace(-1.0, 1.0, nu)
    vs = np.linspace(0.0, 1.0, nv)

    def fn(u, v):
        shape = (math.sin(PI * (0.06 + 0.94 * v)) ** 0.62)
        if serration > 0:
            shape *= 1.0 + serration * math.sin(v * 26.0) * (0.3 + 0.7 * v)
        w = width * shape
        x = u * w
        y = length * v
        z = -fold * abs(u) * w + curl * length * (v ** 1.7) + waves * length * math.sin(u * 5.0 + seed) * math.sin(v * PI) * 0.25
        z += 0.10 * length * math.sin(u * PI * 0.5) * math.sin(v * PI)
        return (x, y, z)

    verts = []; uvl = []
    for v in vs:
        for u in us:
            verts.append(fn(u, v)); uvl.append(((u + 1.0) * 0.5, v))
    faces = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i
            faces.append((a, a + 1, a + nu + 1, a + nu))
    obj = new_mesh_obj(name, verts, faces, mat=mat, smooth=True, uvs=uvl)
    obj.location = loc
    obj.rotation_euler = (pitch, roll, yaw)
    return obj
