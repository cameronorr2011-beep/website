"""Shared helpers for the Spirulina 3D hero plates (Blender 4.5, Cycles)."""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

FPS = 30
SHOT_FRAMES = {"micro": 126, "pond": 240, "reactor": 156, "powder": 96, "logo": 108}


def log(*a):
    print("[sp3d]", *a, flush=True)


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
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 4
    cy.transmission_bounces = 4
    cy.volume_bounces = 0
    cy.transparent_max_bounces = 8
    cy.sample_clamp_indirect = 4.0
    cy.sample_clamp_direct = 0.0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.device = "CPU"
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


def noise_material(name, c1, c2, scale=6.0, rough=0.6, bump=0.25, coat=0.0, metal=0.0, detail=5.0, emission=None, emission_strength=0.0):
    """Two-colour procedural material with noise bump (powder, earth, water, wood)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    if "Roughness" in nz.inputs:
        nz.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[0].color = (*c1, 1.0)
    ramp.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    set_input(b, "Roughness", rough)
    set_input(b, "Metallic", metal)
    if coat:
        set_input(b, "Coat Weight", coat)
        set_input(b, "Coat Roughness", 0.06)
    if bump > 0:
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        bn.inputs["Distance"].default_value = 0.04
        nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    if emission is not None:
        set_input(b, "Emission Color", (*emission, 1.0))
        set_input(b, "Emission Strength", emission_strength)
    return m


def make_world(scene, hdr=None, env_strength=1.0, rot_z=0.0, rot_x=0.0, cam_strength=None, cam_tint=(1, 1, 1),
               bg_color=(0.005, 0.01, 0.008), bg_strength=1.0):
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg_c = nt.nodes.new("ShaderNodeBackground")
    bg_c.inputs["Color"].default_value = (*bg_color, 1.0)
    bg_c.inputs["Strength"].default_value = env_strength if hdr is None else 1.0
    nt.links.new(bg_c.outputs["Background"], out.inputs["Surface"])
    if hdr is None:
        return world
    bg_l = nt.nodes.new("ShaderNodeBackground")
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
        bg_c.inputs["Color"].default_value = (*cam_tint, 1.0) if tuple(cam_tint) != (1, 1, 1) else bg_c.inputs["Color"].default_value
        if tuple(cam_tint) == (1, 1, 1):
            nt.links.new(env.outputs["Color"], bg_c.inputs["Color"])
        bg_c.inputs["Strength"].default_value = cam_strength
    else:
        bg_c.inputs["Strength"].default_value = bg_strength
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg_l.outputs["Background"], mix.inputs[1])
    nt.links.new(bg_c.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return world


def add_cube(name, dims, loc, mat=None, bevel=0.0, segs=3, rot=(0, 0, 0), parent=None):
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
    if bevel > 0:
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


def add_plane(name, size, loc, mat, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (size[0], size[1], 1.0)
    if mat:
        ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def add_cyl(name, radius, depth, loc, mat=None, rot=(0, 0, 0), verts=48, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    if mat:
        ob.data.materials.append(mat)
    if bevel > 0:
        b = ob.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent:
        ob.parent = parent
    return ob


def aim(ob, target):
    d = Vector(target) - Vector(ob.location)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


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


def add_point(name, loc, energy, color, radius=0.05):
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


def make_camera(scene, lens, fstop, focus_point, loc, target, sensor_fit="AUTO"):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_fit = sensor_fit
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.location = loc
    aim(cam, target)
    tgt = bpy.data.objects.new("CamFocus", None)
    bpy.context.collection.objects.link(tgt)
    tgt.location = focus_point
    cd.dof.focus_object = tgt
    return cam, tgt


def add_helix(name, loc, radius, length, turns, bevel, mat, rot=(0, 0, 0), phase=0.0, taper=1.0, tilt_wobble=0.0, n=160, parent=None):
    """Helical curve along local Z, centred at loc."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 3
    cu.bevel_depth = bevel
    cu.bevel_resolution = 6
    cu.fill_mode = "FULL"
    sp = cu.splines.new("POLY")
    sp.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1)
        ang = 2 * math.pi * turns * t + phase
        rr = radius * (0.35 + 0.65 * math.sin(math.pi * t) ** 0.55) ** taper
        wob = tilt_wobble * math.sin(t * math.pi * 3.0 + phase)
        x = rr * math.cos(ang) + wob
        y = rr * math.sin(ang)
        z = length * (t - 0.5)
        sp.points[i].co = (x, y, z, 1.0)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def add_volume(scene, name, dims, loc, density, color=(1, 1, 1), anisotropy=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = dims
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob
