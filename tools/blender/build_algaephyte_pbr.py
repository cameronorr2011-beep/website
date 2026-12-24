"""Build, export and render the Algaephyte PBR-1 research-concept model.

Run with Blender 4.5 LTS:
  blender -b --python tools/blender/build_algaephyte_pbr.py -- --shot hero

All dimensions are metres. The model is a design concept, not a certified device.
"""
import argparse
import math
import os
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
ASSET = ROOT / "assets" / "algaephyte-pbr"
TEX_OLED = ASSET / "pbr1-oled-ui.png"
FONT_DIR = Path(os.environ.get("PBR_FONT_DIR", "/tmp/algaephyte-tools/fonts"))
FONT_MONO = FONT_DIR / "DejaVuSansMono.ttf"
FONT_BOLD = FONT_DIR / "DejaVuSansMono-Bold.ttf"

PRODUCT = None
STUDIO = None
ROOT_EMPTY = None
GRP = {}
M = {}
CUTAWAY_HIDE = []

# Z stack (mm): feet 0-8, base 8-108, deck 108-114, mount ring 114-126,
# bottom flange 126-138, glass 126-700, top flange 688-700, head 700-740,
# heat-sink hub to 860. Working volume 20.0 L, 484.7 mm annular fill.
Z_DECK = 0.114
Z_GLASS_BOT = 0.126
Z_GLASS_TOP = 0.700
Z_LIQ_TOP = 0.6122


def srgb(hex_or_rgb):
    if isinstance(hex_or_rgb, str):
        h = hex_or_rgb.lstrip("#")
        rgb = tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    else:
        rgb = hex_or_rgb
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in rgb) + (1.0,)


def move_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def register(obj, group=None, parent=None):
    move_to(obj, PRODUCT)
    if parent is not None:
        obj.parent = parent
        obj.matrix_parent_inverse = Matrix.Identity(4)
    elif group is not None and group in GRP:
        obj.parent = GRP[group]
    return obj


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.04
    PRODUCT.objects.link(e)
    e.location = loc
    e.rotation_euler = rot
    if parent is not None:
        e.parent = parent
    return e


def set_input(bsdf, name, value):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value


def principled(name, color="#808080", metallic=0.0, rough=0.4, transmission=0.0, ior=1.45,
               coat=0.0, coat_rough=0.05, emission=None, emit=0.0, alpha=1.0,
               anisotropic=0.0, spec=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes.get("Principled BSDF")
    c = srgb(color) if isinstance(color, str) else color
    set_input(b, "Base Color", c)
    set_input(b, "Metallic", metallic)
    set_input(b, "Roughness", rough)
    set_input(b, "IOR", ior)
    set_input(b, "Transmission Weight", transmission)
    set_input(b, "Coat Weight", coat)
    set_input(b, "Coat Roughness", coat_rough)
    set_input(b, "Alpha", alpha)
    set_input(b, "Anisotropic IOR Level", anisotropic)
    set_input(b, "Specular IOR Level", spec)
    if emission is not None:
        e = srgb(emission) if isinstance(emission, str) else (emission if len(emission) == 4 else emission + (1.0,))
        set_input(b, "Emission Color", e)
        set_input(b, "Emission Strength", emit)
    if alpha < 1.0:
        mat.surface_render_method = "BLENDED"
    return mat


def make_materials():
    M["green"] = principled("Anodized_Deep_Green", "#102A20", metallic=0.86, rough=0.31, coat=0.24, coat_rough=0.18)
    M["green_matte"] = principled("Matte_Forest_Polymer", "#0E2119", metallic=0.05, rough=0.52, coat=0.08)
    M["dock"] = principled("Dock_Dark_Anodized", "#101915", metallic=0.78, rough=0.36, coat=0.15)
    M["gunmetal"] = principled("Gunmetal_Black", "#121615", metallic=0.85, rough=0.32, coat=0.2)
    M["deck"] = principled("Brushed_Dark_Deck", "#3A4540", metallic=0.92, rough=0.34, anisotropic=0.35)
    M["steel"] = principled("Brushed_Stainless", "#C8CBC5", metallic=1.0, rough=0.20, anisotropic=0.45)
    M["aluminum"] = principled("Brushed_Aluminum", "#D5D8D2", metallic=1.0, rough=0.25, anisotropic=0.5)
    M["fin"] = principled("HeatSink_Aluminum", "#AEB4B1", metallic=1.0, rough=0.32)
    M["copper"] = principled("Copper", "#C07A4E", metallic=1.0, rough=0.22)
    M["rubber"] = principled("Rubber_Gasket", "#080B0A", metallic=0.0, rough=0.72)
    M["ptfe"] = principled("Porous_PTFE", "#D9D7CC", metallic=0.0, rough=0.86)
    M["ptfe_cap"] = principled("Filter_Polypropylene", "#D6D8D1", metallic=0.0, rough=0.38, coat=0.15)
    M["ivory"] = principled("Ivory_Ink", "#F1EDE1", metallic=0.0, rough=0.42, emission="#F1EDE1", emit=0.35)
    M["glass"] = principled("Borosilicate_Glass", "#E9F4EE", metallic=0.0, rough=0.012, transmission=1.0, ior=1.47)
    M["quartz"] = principled("Quartz_Sleeve", "#EFF7F3", metallic=0.0, rough=0.008, transmission=1.0, ior=1.46)
    M["polycarb"] = principled("Polycarbonate_Clear", "#DDE8E4", metallic=0.0, rough=0.03, transmission=0.95, ior=1.52)
    M["smoked_glass"] = principled("Smoked_Fascia_Glass", "#08100D", metallic=0.15, rough=0.06, coat=1.0, coat_rough=0.03)
    M["lens"] = principled("Camera_Lens_Glass", "#08131F", metallic=0.55, rough=0.04, coat=1.0, coat_rough=0.02)
    M["stone"] = principled("Honed_Basalt_Plinth", "#070C0A", metallic=0.0, rough=0.32, coat=0.22, coat_rough=0.22)
    M["floor"] = principled("Studio_Floor", "#020403", metallic=0.0, rough=0.55)
    M["wall"] = principled("Studio_Cyclorama", "#020504", metallic=0.0, rough=0.82)
    M["diffuser"] = principled("Core_Diffuser", "#FFDCA8", metallic=0.0, rough=0.38, transmission=0.0, ior=1.4, emission="#FFC27A", emit=2.3)
    # Porous PTFE micro-bump
    nt = M["ptfe"].node_tree
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 950.0
    noise.inputs["Detail"].default_value = 3.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.38
    bump.inputs["Distance"].default_value = 0.0007
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes.get("Principled BSDF").inputs["Normal"])
    # Silicone tubes
    for key, col in [("tube_amber", "#D9A84A"), ("tube_moss", "#A3C884"), ("tube_blue", "#74A9C4"), ("tube_clay", "#D98563"), ("tube_clear", "#CFE3DD")]:
        M[key] = principled(key.title(), col, metallic=0.0, rough=0.28, coat=0.5, coat_rough=0.1)
    # LEDs and emitters
    M["led_warm"] = principled("LED_WarmWhite", "#1A1208", emission="#FFD9A3", emit=9.0, rough=0.3)
    M["led_red"] = principled("LED_660nm", "#150402", emission="#FF4B24", emit=5.5, rough=0.3)
    M["led_blue"] = principled("LED_450nm", "#020614", emission="#3F78FF", emit=4.0, rough=0.3)
    M["led_moss"] = principled("Status_Moss", "#0A140D", emission="#9AD6A0", emit=5.0, rough=0.3)
    M["led_gold"] = principled("Camera_RingLight", "#1A1309", emission="#FFE4BA", emit=6.0, rough=0.3)
    M["led_red_od"] = principled("OD_680nm_Emitter", "#140302", emission="#FF5638", emit=9.0, rough=0.3)
    M["led_ir_od"] = principled("OD_850nm_Emitter", "#0A0512", emission="#B78BFF", emit=5.0, rough=0.3)
    # Culture liquid: surface transmission + green absorbing/scattering volume
    liquid = principled("Culture_Liquid", "#B7D79B", metallic=0.0, rough=0.035, transmission=1.0, ior=1.34)
    nt = liquid.node_tree
    out = nt.nodes.get("Material Output")
    absorb = nt.nodes.new("ShaderNodeVolumeAbsorption")
    absorb.inputs["Color"].default_value = srgb("#3F9235")
    absorb.inputs["Density"].default_value = 2.5
    scatter = nt.nodes.new("ShaderNodeVolumeScatter")
    scatter.inputs["Color"].default_value = srgb("#BDE27E")
    scatter.inputs["Density"].default_value = 1.55
    scatter.inputs["Anisotropy"].default_value = 0.28
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(absorb.outputs[0], add.inputs[0])
    nt.links.new(scatter.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Volume"])
    M["liquid"] = liquid
    # Bubbles and foam
    M["bubble"] = principled("Bubbles", "#E4F5DF", metallic=0.0, rough=0.10, coat=0.95, coat_rough=0.03,
                             emission="#D6F0C2", emit=0.65)
    M["foam"] = principled("Foam", "#E9F5E2", metallic=0.0, rough=0.50, coat=0.45, emission="#D2EDC0", emit=0.30)
    # OLED screen with image texture
    oled = bpy.data.materials.new("OLED_Screen")
    oled.use_nodes = True
    nt = oled.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 2.2
    tex = nt.nodes.new("ShaderNodeTexImage")
    if TEX_OLED.exists():
        img = bpy.data.images.load(str(TEX_OLED))
        img.pack()
        tex.image = img
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    M["oled"] = oled
    return M


# ------------------------------ geometry helpers ------------------------------

def smooth_weighted(obj):
    for p in obj.data.polygons:
        p.use_smooth = True
    mod = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    mod.keep_sharp = True
    mod.weight = 50
    return obj


def add_box(name, dims, loc, mat, bevel=0.0, rot=(0, 0, 0), group=None, parent=None, segments=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.name = name + "_mesh"
    obj.data.transform(Matrix.Diagonal((dims[0], dims[1], dims[2], 1.0)))
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = segments
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(35)
        smooth_weighted(obj)
    register(obj, group, parent)
    return obj


def add_cyl(name, r, h, loc, mat, axis="Z", verts=48, bevel=0.0, rot=None, group=None, parent=None, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, end_fill_type="NGON", location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.name = name + "_mesh"
    if rot is not None:
        obj.rotation_euler = rot
    elif axis == "X":
        obj.rotation_euler = (0.0, math.pi / 2, 0.0)
    elif axis == "Y":
        obj.rotation_euler = (math.pi / 2, 0.0, 0.0)
    obj.location = loc
    obj.data.materials.append(mat)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
        smooth_weighted(obj)
    elif smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    register(obj, group, parent)
    return obj


def add_torus(name, major, minor, loc, mat, axis="Z", rot=None, group=None, parent=None,
              major_seg=64, minor_seg=10):
    if rot is None:
        rot = (0, 0, 0)
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=major_seg,
                                     minor_segments=minor_seg, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    register(obj, group, parent)
    return obj


def add_sphere(name, r, loc, mat, group=None, parent=None, scale=(1, 1, 1), segs=24, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    register(obj, group, parent)
    return obj


def add_annulus(name, r_in, r_out, z0, z1, mat, loc=(0, 0, 0), rot=(0, 0, 0), segs=72,
                bevel=0.0, group=None, parent=None):
    bm = bmesh.new()
    rings = []
    for z in (z0, z1):
        for r in (r_out, r_in):
            ring = [bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)]
            rings.append(ring)
    ob, ot, ib, it = rings
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((it[i], it[j], ib[j], ib[i]))
        bm.faces.new((ib[i], ib[j], ob[j], ob[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    PRODUCT.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(35)
        smooth_weighted(obj)
    register(obj, group, parent)
    return obj


def convert_to_mesh(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    return bpy.context.view_layer.objects.active


def add_tube(name, pts, radius, mat, group=None, parent=None, cyclic=False, resolution=14):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = resolution
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = Vector(p)
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, cu)
    PRODUCT.objects.link(obj)
    obj.data.materials.append(mat)
    obj = convert_to_mesh(obj)
    obj.name = name
    register(obj, group, parent)
    return obj


def add_text(name, body, size, loc, rot, mat, font_path=None, group=None, parent=None, extrude=0.00012, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.resolution_u = 4
    if font_path and Path(font_path).exists():
        cu.font = bpy.data.fonts.load(str(font_path))
    obj = bpy.data.objects.new(name, cu)
    PRODUCT.objects.link(obj)
    obj.data.materials.append(mat)
    obj = convert_to_mesh(obj)
    obj.name = name
    obj.location = loc
    obj.rotation_euler = rot
    register(obj, group, parent)
    return obj


def add_bubbles_mesh(name, bubbles, mat, group=None):
    bm = bmesh.new()
    for (x, y, z, r) in bubbles:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation((x, y, z)))
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    PRODUCT.objects.link(obj)
    obj.data.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    register(obj, group)
    return obj


def reset_scene():
    global PRODUCT, STUDIO, ROOT_EMPTY, GRP
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    PRODUCT = bpy.data.collections.new("Product")
    STUDIO = bpy.data.collections.new("Studio")
    scene.collection.children.link(PRODUCT)
    scene.collection.children.link(STUDIO)
    ROOT_EMPTY = empty("Algaephyte_PBR1")
    GRP = {}
    for g in ("Base", "Pumps", "Radiator", "Vessel", "Core", "Top", "Tubes", "Camera", "OD"):
        GRP[g] = empty("GRP_" + g, parent=ROOT_EMPTY)
    CUTAWAY_HIDE.clear()


def build_base():
    g = "Base"
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_cyl("Foot", 0.016, 0.008, (sx * 0.112, sy * 0.100, 0.004), M["rubber"], verts=32, bevel=0.0015, group=g)
    add_box("Base_Body", (0.330, 0.300, 0.100), (0, 0, 0.058), M["green"], bevel=0.022, segments=5, group=g)
    add_box("Base_Deck", (0.306, 0.276, 0.006), (0, 0, 0.111), M["deck"], bevel=0.012, segments=4, group=g)
    add_cyl("Vessel_Dock", 0.132, 0.012, (0, 0, 0.120), M["dock"], verts=96, bevel=0.003, group=g)
    add_torus("Dock_Groove", 0.128, 0.0022, (0, 0, 0.124), M["green"], group=g, major_seg=96, minor_seg=6)
    add_cyl("Dock_Gasket", 0.124, 0.003, (0, 0, 0.125), M["rubber"], verts=96, group=g)

    # Front fascia
    add_box("Fascia", (0.264, 0.004, 0.048), (0, -0.151, 0.058), M["smoked_glass"], bevel=0.010, segments=4, group=g)
    add_box("OLED_Bezel", (0.064, 0.0026, 0.0355), (-0.096, -0.1533, 0.058), M["gunmetal"], bevel=0.0035, group=g)
    # Screen plane: normal toward -Y, upright +Z
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.096, -0.15475, 0.058), rotation=(math.pi / 2, 0, 0))
    screen = bpy.context.active_object
    screen.name = "OLED_Screen"
    screen.scale = (0.056, 0.02625, 1)
    screen.data.materials.append(M["oled"])
    register(screen, g)
    add_text("Fascia_Brand", "ALGAEPHYTE  ·  PBR-1", 0.0030, (-0.096, -0.15315, 0.0382), (math.pi / 2, 0, 0), M["ivory"], FONT_MONO, group=g)

    # Rotary encoder with moss halo
    add_cyl("Knob_Base", 0.017, 0.003, (-0.038, -0.1532, 0.058), M["gunmetal"], axis="Y", verts=48, bevel=0.001, group=g)
    add_torus("Knob_Halo", 0.0152, 0.0007, (-0.038, -0.1550, 0.058), M["led_moss"], axis="Y", group=g, major_seg=72, minor_seg=8)
    knob = add_cyl("Knob", 0.0112, 0.012, (-0.038, -0.1592, 0.058), M["aluminum"], axis="Y", verts=28, bevel=0.0007, group=g, smooth=False)
    add_box("Knob_Index", (0.0014, 0.0008, 0.0062), (-0.038, -0.1654, 0.0618), M["green_matte"], bevel=0.0004, group=g, segments=2)
    add_text("Knob_Label", "SELECT", 0.0020, (-0.038, -0.15315, 0.0382), (math.pi / 2, 0, 0), M["ivory"], FONT_MONO, group=g)

    # Four peristaltic pump modules: nutrient, acid, base, OD loop
    pump_specs = [("Nutrient", M["tube_amber"]), ("Acid", M["tube_clay"]), ("Base", M["tube_blue"]), ("Harvest", M["tube_moss"])]
    for i, (label, tube_mat) in enumerate(pump_specs):
        cx = 0.004 + i * 0.036
        add_box(f"Pump_{label}_Body", (0.031, 0.008, 0.042), (cx, -0.1528, 0.058), M["gunmetal"], bevel=0.0045, group="Pumps")
        add_box(f"Pump_{label}_Plate", (0.026, 0.002, 0.036), (cx, -0.1571, 0.058), M["dock"], bevel=0.003, group="Pumps")
        for k in range(3):
            a = math.radians(90 + k * 120)
            px, pz = cx + 0.0065 * math.cos(a), 0.058 + 0.0065 * math.sin(a)
            add_cyl(f"Pump_{label}_Roller{k}", 0.0031, 0.0052, (px, -0.1582, pz), M["steel"], axis="Y", verts=24, bevel=0.0005, group="Pumps")
        add_cyl(f"Pump_{label}_Hub", 0.0024, 0.0058, (cx, -0.1582, 0.058), M["gunmetal"], axis="Y", verts=24, group="Pumps")
        pts = [(cx - 0.0050, -0.1582, 0.0795), (cx - 0.0050, -0.1582, 0.0765)]
        for k in range(13):
            a = math.radians(105 + k * (150 / 12))
            pts.append((cx + 0.0133 * math.cos(a), -0.1582, 0.058 + 0.0133 * math.sin(a)))
        pts += [(cx - 0.0050, -0.1582, 0.0395), (cx - 0.0050, -0.1582, 0.0365)]
        add_tube(f"Pump_{label}_Tube", pts, 0.0021, tube_mat, group="Pumps")
        add_box(f"Pump_{label}_Cover", (0.0275, 0.004, 0.038), (cx, -0.1598, 0.058), M["polycarb"], bevel=0.005, group="Pumps", segments=4)
        add_text(f"Pump_{label}_Label", label.upper(), 0.0020, (cx, -0.15315, 0.0378), (math.pi / 2, 0, 0), M["ivory"], FONT_MONO, group="Pumps")

    # Rear power inlet and switch panel
    add_box("Power_Panel", (0.070, 0.005, 0.038), (-0.092, 0.151, 0.050), M["gunmetal"], bevel=0.004, group=g)
    add_box("Power_IEC_Recess", (0.030, 0.004, 0.024), (-0.108, 0.1538, 0.050), M["rubber"], bevel=0.002, group=g)
    add_box("Power_Switch", (0.014, 0.006, 0.020), (-0.079, 0.154, 0.050), M["green_matte"], bevel=0.002, group=g)
    add_sphere("Power_LED", 0.0022, (-0.062, 0.1538, 0.050), M["led_moss"], group=g, segs=12, rings=8)


def build_radiator():
    g = "Radiator"
    # Side-mounted liquid-to-air trim cooler on the right of the base
    cy, cz = 0.020, 0.064
    for k in range(14):
        z = 0.028 + k * 0.0054
        add_box("Radiator_Fin", (0.029, 0.088, 0.0014), (0.1815, cy, z), M["gunmetal"], bevel=0.0004, group=g, segments=1)
    for z in (0.024, 0.104):
        add_box("Radiator_Tank", (0.033, 0.094, 0.012), (0.1815, cy, z), M["green"], bevel=0.005, group=g)
    for y in (-0.026, 0.066):
        add_box("Radiator_SideRail", (0.033, 0.006, 0.086), (0.1815, y, cz), M["green"], bevel=0.002, group=g)
    add_annulus("Fan_Shroud", 0.039, 0.0455, -0.008, 0.008, M["green"], loc=(0.2055, cy, cz), rot=(0, math.pi / 2, 0), segs=72, bevel=0.0012, group=g)
    add_cyl("Fan_Hub", 0.0125, 0.012, (0.2055, cy, cz), M["gunmetal"], axis="X", verts=32, bevel=0.002, group=g)
    add_cyl("Fan_HubCap", 0.006, 0.0135, (0.2055, cy, cz), M["aluminum"], axis="X", verts=24, bevel=0.001, group=g)
    for k in range(7):
        a = k * 2 * math.pi / 7
        Mx = Matrix.Translation((0.2055, cy, cz)) @ Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(math.radians(30), 4, "Z") @ Matrix.Translation((0, 0, 0.0265))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
        blade = bpy.context.active_object
        blade.name = f"Fan_Blade_{k}"
        blade.data.transform(Matrix.Diagonal((0.0022, 0.0075, 0.031, 1.0)))
        blade.data.materials.append(M["green_matte"])
        blade.matrix_world = Mx
        mod = blade.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.0018
        mod.segments = 3
        smooth_weighted(blade)
        register(blade, g)
    for rr in (0.017, 0.029, 0.041):
        add_torus("Fan_Grille_Ring", rr, 0.00065, (0.2145, cy, cz), M["green_matte"], axis="X", group=g, major_seg=64, minor_seg=6)
    for k in range(4):
        a = k * math.pi / 4
        add_box("Fan_Grille_Spoke", (0.0014, 0.082, 0.0012), (0.2145, cy, cz), M["green_matte"], rot=(a, 0, 0), bevel=0.0004, group=g, segments=1)
    add_cyl("Fan_Grille_Cap", 0.008, 0.002, (0.2148, cy, cz), M["dock"], axis="X", verts=24, bevel=0.0005, group=g)


def build_vessel():
    g = "Vessel"
    add_cyl("Bottom_Flange", 0.132, 0.012, (0, 0, 0.132), M["steel"], verts=128, bevel=0.003, group=g)
    add_torus("Bottom_Flange_Seal", 0.1205, 0.0022, (0, 0, 0.1385), M["rubber"], group=g, major_seg=128, minor_seg=8)
    # Hollow borosilicate cylinder
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.120, depth=0.574, end_fill_type="NOTHING", location=(0, 0, 0.413))
    glass = bpy.context.active_object
    glass.name = "Glass_Vessel"
    glass.data.materials.append(M["glass"])
    sol = glass.modifiers.new("WallSolidify", "SOLIDIFY")
    sol.thickness = 0.0033
    sol.offset = -1.0
    sol.use_rim = True
    sol.use_even_offset = True
    for p in glass.data.polygons:
        p.use_smooth = True
    register(glass, g)
    CUTAWAY_HIDE.append(glass)
    # Culture volume: 20.0 L annular working volume with a central sleeve of radius 22 mm
    add_cyl("Liquid_Culture", 0.1164, 0.4847, (0, 0, 0.1275 + 0.4847 / 2), M["liquid"], verts=96, group=g)
    CUTAWAY_HIDE.append(bpy.data.objects["Liquid_Culture"])
    add_torus("Liquid_Meniscus", 0.1158, 0.0014, (0, 0, Z_LIQ_TOP), M["liquid"], group=g, major_seg=96, minor_seg=8)
    CUTAWAY_HIDE.append(bpy.data.objects["Liquid_Meniscus"])
    # Top flange
    add_cyl("Top_Flange", 0.132, 0.012, (0, 0, 0.694), M["steel"], verts=128, bevel=0.003, group=g)
    add_torus("Top_Flange_Seal", 0.1205, 0.0022, (0, 0, 0.700), M["rubber"], group=g, major_seg=128, minor_seg=8)
    # Three stainless tie rods with nuts
    for k, deg in enumerate((60, 180, 300)):
        a = math.radians(deg)
        x, y = 0.131 * math.cos(a), 0.131 * math.sin(a)
        add_cyl(f"TieRod_{k}", 0.0038, 0.598, (x, y, 0.412), M["steel"], verts=24, group=g)
        add_cyl(f"TieRod_{k}_NutBottom", 0.0085, 0.006, (x, y, 0.1175), M["steel"], verts=6, rot=(0, 0, a), bevel=0.0008, group=g, smooth=False)
        add_cyl(f"TieRod_{k}_WasherBottom", 0.0095, 0.0016, (x, y, 0.1148), M["steel"], verts=32, group=g)
        add_cyl(f"TieRod_{k}_NutTop", 0.0085, 0.006, (x, y, 0.7055), M["steel"], verts=6, rot=(0, 0, a), bevel=0.0008, group=g, smooth=False)
        add_cyl(f"TieRod_{k}_WasherTop", 0.0095, 0.0016, (x, y, 0.7012), M["steel"], verts=32, group=g)


def build_core():
    g = "Core"
    # Sealed quartz light sleeve
    add_cyl("Core_QuartzSleeve", 0.022, 0.525, (0, 0, 0.4275), M["quartz"], verts=64, group=g)
    nose = add_sphere("Core_Nose", 0.022, (0, 0, 0.165), M["quartz"], group=g, scale=(1, 1, 0.58), segs=32, rings=16)
    add_cyl("Core_Neck", 0.024, 0.030, (0, 0, 0.698), M["steel"], verts=48, bevel=0.003, group=g)
    add_torus("Core_Neck_Seal", 0.0238, 0.0018, (0, 0, 0.684), M["rubber"], group=g, major_seg=64, minor_seg=6)
    # Internal LED spine: four PCB strips, 12 emitters each = 48 emitters, 5 spectral channels by group
    add_cyl("Core_Spine", 0.0052, 0.495, (0, 0, 0.430), M["aluminum"], verts=24, group=g)
    strip_mats = [M["led_warm"], M["led_red"], M["led_warm"], M["led_warm"]]
    for s, deg in enumerate((0, 90, 180, 270)):
        a = math.radians(deg)
        rx, ry = math.cos(a), math.sin(a)
        add_box(f"Core_PCB_{s}", (0.0016, 0.014, 0.440), (0.010 * rx, 0.010 * ry, 0.435), M["green_matte"], rot=(0, 0, a), bevel=0.0005, group=g, segments=1)
        for k in range(12):
            z = 0.235 + k * 0.0368
            add_box(f"Core_LED_{s}_{k}", (0.0022, 0.0090, 0.0225), (0.0113 * rx, 0.0113 * ry, z), strip_mats[s], rot=(0, 0, a), bevel=0.0005, group=g, segments=1)
    # Frosted diffuser sleeve turns the discrete emitters into a smooth, warm column
    add_cyl("Core_Diffuser", 0.0148, 0.472, (0, 0, 0.430), M["diffuser"], verts=48, group=g)
    CUTAWAY_HIDE.append(bpy.data.objects["Core_Diffuser"])
    # Porous annular sintered-PTFE sparger around the light core, on a PEEK cradle.
    # Ring OD 114 mm; bubbles leave the outer porous face and form a curtain.
    add_annulus("Sparger_Cradle", 0.0222, 0.062, 0.137, 0.150, M["dock"], segs=72, bevel=0.002, group=g)
    add_annulus("Sparger_PorousRing", 0.0228, 0.057, 0.150, 0.182, M["ptfe"], segs=80, bevel=0.0025, group=g)
    for zb in (0.158, 0.175):
        add_torus("Sparger_Band", 0.0572, 0.0014, (0, 0, zb), M["steel"], group=g, major_seg=80, minor_seg=6)
    add_cyl("Sparger_FeedPipe", 0.0032, 0.022, (0.054, 0.0, 0.144), M["steel"], verts=20, group=g)
    add_tube("Sparger_FeedElbow", [(0.054, 0.0, 0.153), (0.050, 0.0, 0.162), (0.042, 0.0, 0.167)], 0.0027, M["steel"], group=g)
    # Bubble curtain around the sleeve, generated deterministically
    rng = random.Random(20261223)
    bubbles = []
    for _ in range(300):
        z = rng.uniform(0.185, 0.603)
        hfrac = (z - 0.185) / 0.418
        if rng.random() < 0.68:
            r = rng.uniform(0.042, 0.058) * (1.0 + 0.35 * hfrac * rng.random())
        else:
            r = rng.uniform(0.064, 0.100)
        a = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(0.0014, 0.0032) * (1.0 + 0.30 * hfrac)
        bubbles.append((r * math.cos(a), r * math.sin(a), z, rad))
    add_bubbles_mesh("Bubble_Curtain", bubbles, M["bubble"], group=g)
    # Foam at the surface, concentrated around the bubble plume and tank edge
    foam = []
    for _ in range(95):
        if rng.random() < 0.66:
            r = rng.uniform(0.022, 0.066)
        else:
            r = rng.uniform(0.072, 0.112)
        a = rng.uniform(0, 2 * math.pi)
        foam.append((r * math.cos(a), r * math.sin(a), Z_LIQ_TOP + rng.uniform(0.0005, 0.0030), rng.uniform(0.0012, 0.0030)))
    add_bubbles_mesh("Foam_Surface", foam, M["foam"], group=g)
    CUTAWAY_HIDE.append(bpy.data.objects["Foam_Surface"])


def build_top():
    g = "Top"
    add_cyl("Top_Head", 0.124, 0.040, (0, 0, 0.720), M["green"], verts=96, bevel=0.006, group=g)
    add_cyl("Top_Head_Plate", 0.099, 0.010, (0, 0, 0.744), M["dock"], verts=96, bevel=0.003, group=g)
    add_torus("Top_Head_Trim", 0.121, 0.0018, (0, 0, 0.702), M["copper"], group=g, major_seg=96, minor_seg=6)
    # Heat riser, copper heat pipes, radial fin stack, top fan
    add_cyl("Heat_Riser", 0.044, 0.022, (0, 0, 0.751), M["aluminum"], verts=64, bevel=0.004, group=g)
    add_torus("Heat_Riser_GoldRing", 0.0455, 0.0016, (0, 0, 0.762), M["copper"], group=g, major_seg=72, minor_seg=6)
    for k in range(6):
        a = k * math.pi / 3 + math.radians(30)
        add_cyl(f"HeatPipe_{k}", 0.0032, 0.112, (0.0252 * math.cos(a), 0.0252 * math.sin(a), 0.797), M["copper"], verts=20, group=g)
    for k in range(17):
        z = 0.762 + k * 0.0044
        add_annulus(f"HeatSink_Fin_{k:02d}", 0.032, 0.074, 0.0, 0.0013, M["fin"], loc=(0, 0, z), segs=72, group=g)
    for k in range(6):
        a = k * math.pi / 3 + math.radians(30)
        add_cyl(f"HeatSink_Post_{k}", 0.0032, 0.080, (0.0734 * math.cos(a), 0.0734 * math.sin(a), 0.801), M["green"], verts=20, group=g)
    add_torus("HeatSink_TopRing", 0.0734, 0.0034, (0, 0, 0.837), M["green"], group=g, major_seg=72, minor_seg=8)
    add_cyl("HeatSink_Hub", 0.0185, 0.112, (0, 0, 0.798), M["green"], verts=48, bevel=0.003, group=g)
    # Fan shroud, hub, seven blades, finger guard
    add_annulus("Fan_Shroud_Top", 0.0415, 0.0480, 0.846, 0.864, M["green"], segs=72, bevel=0.0015, group=g)
    add_cyl("Fan_Hub_Top", 0.013, 0.014, (0, 0, 0.855), M["gunmetal"], verts=40, bevel=0.0025, group=g)
    add_cyl("Fan_Hub_Cap", 0.007, 0.004, (0, 0, 0.8635), M["aluminum"], verts=32, bevel=0.001, group=g)
    for k in range(7):
        a = k * 2 * math.pi / 7
        Mx = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0.0285, 0, 0.8545)) @ Matrix.Rotation(math.radians(32), 4, "X")
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
        blade = bpy.context.active_object
        blade.name = f"Fan_TopBlade_{k}"
        blade.data.transform(Matrix.Diagonal((0.027, 0.0085, 0.0018, 1.0)))
        blade.data.materials.append(M["green_matte"])
        blade.matrix_world = Mx
        mod = blade.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.0018
        mod.segments = 3
        smooth_weighted(blade)
        register(blade, g)
    for rr in (0.016, 0.027, 0.038):
        add_torus("Fan_TopGuard_Ring", rr, 0.00065, (0, 0, 0.8665), M["green_matte"], group=g, major_seg=64, minor_seg=6)
    for k in range(2):
        add_box("Fan_TopGuard_Bar", (0.086, 0.0013, 0.0012), (0, 0, 0.8665), M["green_matte"], rot=(0, 0, k * math.pi / 2), bevel=0.0004, group=g, segments=1)
    # Twin 0.2 micron hydrophobic PTFE filter capsules on a rear manifold
    add_box("Filter_Manifold", (0.172, 0.040, 0.018), (0, 0.074, 0.748), M["green_matte"], bevel=0.008, group=g)
    for k, x in enumerate((-0.078, 0.078)):
        y = 0.074
        add_cyl(f"Filter_{k}_Barb", 0.0055, 0.016, (x, y, 0.744), M["steel"], verts=24, group=g)
        add_cyl(f"Filter_{k}_Body", 0.026, 0.064, (x, y, 0.791), M["ptfe_cap"], verts=64, group=g)
        add_cyl(f"Filter_{k}_CapBottom", 0.028, 0.009, (x, y, 0.7545), M["ptfe_cap"], verts=64, bevel=0.0015, group=g)
        add_cyl(f"Filter_{k}_CapTop", 0.028, 0.009, (x, y, 0.8275), M["ptfe_cap"], verts=64, bevel=0.0015, group=g)
        add_cyl(f"Filter_{k}_Band", 0.0264, 0.014, (x, y, 0.791), M["green"], verts=64, group=g)
        for z in (0.751, 0.7545, 0.758, 0.8245, 0.828, 0.8315):
            add_torus(f"Filter_{k}_Ridge", 0.0284, 0.0007, (x, y, z), M["ptfe_cap"], group=g, major_seg=64, minor_seg=5)
    # Air-line loop: inlet filter to head, and head vent to second filter
    add_tube("Filter_InletTube", [(-0.078, 0.074, 0.8365), (-0.078, 0.074, 0.846), (-0.047, 0.070, 0.846), (-0.036, 0.058, 0.746)], 0.0032, M["tube_clear"], group=g)
    add_tube("Filter_VentTube", [(0.078, 0.074, 0.755), (0.078, 0.074, 0.7445), (0.060, 0.070, 0.741), (0.052, 0.058, 0.742)], 0.0032, M["tube_clear"], group=g)
    # Top-head tube barbs (radial, right-rear cluster)
    for i in range(4):
        y = -0.030 + i * 0.013
        add_cyl(f"Top_Barb_{i}", 0.0058, 0.020, (0.128, y * 0.95, 0.721), M["steel"], rot=(0, math.pi / 2, 0), verts=24, bevel=0.001, group=g)
        add_cyl(f"Deck_Barb_{i}", 0.0065, 0.016, (0.155, y * 0.90, 0.119), M["steel"], rot=(0, math.pi / 2, 0), verts=24, bevel=0.001, group=g)


def build_tubes():
    g = "Tubes"
    mats = [M["tube_amber"], M["tube_clay"], M["tube_blue"], M["tube_moss"]]
    for i in range(4):
        y = -0.030 + i * 0.013
        pts = [
            (0.155, y * 0.90, 0.119),
            (0.160, y, 0.142),
            (0.160, y, 0.22),
            (0.160, y, 0.36),
            (0.160, y, 0.52),
            (0.157, y, 0.640),
            (0.142, y * 0.97, 0.708),
            (0.137, y * 0.95, 0.721),
        ]
        add_tube(f"Process_Tube_{i}", pts, 0.0024, mats[i], group=g)
    # Slim backing rail sits behind the four tubes; individual wire clips retain them
    add_box("Tube_Rail", (0.005, 0.070, 0.590), (0.1505, -0.0105, 0.412), M["green"], bevel=0.0015, group=g)
    add_box("Tube_Rail_Foot", (0.012, 0.026, 0.010), (0.150, -0.0105, 0.119), M["green"], bevel=0.002, group=g)
    add_box("Tube_Rail_BracketTop", (0.028, 0.010, 0.006), (0.139, -0.0105, 0.705), M["green"], bevel=0.002, group=g)
    for z in (0.250, 0.420, 0.590):
        add_box("Tube_ClipBar", (0.006, 0.070, 0.007), (0.1535, -0.0105, z), M["dock"], bevel=0.0015, group=g)
        for i in range(4):
            y = -0.030 + i * 0.013
            add_torus(f"Tube_ClipRing_{i}", 0.0030, 0.0007, (0.160, y, z), M["steel"], group=g, major_seg=24, minor_seg=6)


def build_camera():
    g = "Camera"
    mx, my = -0.154, 0.092
    add_cyl("Camera_Mast_Flange", 0.013, 0.008, (mx, my, 0.118), M["green"], verts=40, bevel=0.002, group=g)
    add_cyl("Camera_Mast", 0.0076, 0.470, (mx, my, 0.354), M["green"], verts=40, bevel=0.0012, group=g)
    for z in (0.300, 0.500):
        add_torus("Camera_Mast_Clamp", 0.0084, 0.0016, (mx, my, z), M["gunmetal"], group=g, major_seg=40, minor_seg=6)
    add_sphere("Camera_Mast_Elbow", 0.0105, (mx, my, 0.590), M["aluminum"], group=g, segs=28, rings=14)
    pod = empty("Camera_Pod_Aim", loc=(-0.198, 0.000, 0.592), parent=GRP[g])
    target = Vector((0.0, -0.028, 0.475))
    direction = target - Vector((-0.198, 0.000, 0.592))
    pod.rotation_euler = direction.to_track_quat("-Y", "Z").to_euler()
    bpy.context.view_layer.update()
    # Pod geometry in local coordinates: lens points along local -Y
    add_box("Camera_Pod_Body", (0.046, 0.040, 0.044), (0, 0.006, 0), M["green_matte"], rot=(0, 0, 0), bevel=0.006, parent=pod, segments=4)
    add_box("Camera_Pod_Face", (0.040, 0.003, 0.038), (0, -0.0148, 0), M["gunmetal"], rot=(0, 0, 0), bevel=0.006, parent=pod, segments=4)
    add_cyl("Camera_Lens_Barrel", 0.012, 0.022, (0, -0.025, 0), M["gunmetal"], axis="Y", verts=48, bevel=0.0016, parent=pod)
    add_cyl("Camera_Lens_Glass", 0.0095, 0.0016, (0, -0.0362, 0), M["lens"], axis="Y", verts=48, bevel=0.0004, parent=pod)
    add_torus("Camera_Lens_CopperRing", 0.0122, 0.0011, (0, -0.0347, 0), M["copper"], axis="Y", parent=pod, major_seg=48, minor_seg=8)
    for k in range(8):
        a = k * math.pi / 4
        add_cyl(f"Camera_RingLED_{k}", 0.0017, 0.0024, (0.0172 * math.cos(a), -0.0168, 0.0172 * math.sin(a)), M["led_gold"], axis="Y", verts=16, parent=pod)
    add_box("Camera_Pod_Status", (0.012, 0.0015, 0.0016), (0, -0.0148, 0.0228), M["led_moss"], bevel=0.0004, parent=pod, segments=1)
    add_box("Camera_Pod_TopRib", (0.036, 0.036, 0.004), (0, 0.006, 0.024), M["green"], bevel=0.0015, parent=pod, segments=2)
    rear = pod.matrix_world @ Vector((0, 0.030, -0.004))
    add_tube("Camera_Arm", [(mx, my, 0.590), (-0.166, 0.064, 0.598), (-0.182, 0.034, 0.597), tuple(rear)], 0.0046, M["green"], group=g)
    cable_a = pod.matrix_world @ Vector((0, 0.031, 0.008))
    add_tube("Camera_Cable", [tuple(cable_a), (-0.184, 0.032, 0.572), (-0.166, 0.058, 0.520), (-0.158, 0.086, 0.486)], 0.0025, M["rubber"], group=g)


def build_od():
    g = "OD"
    cell = empty("OD_FlowCell_Root", loc=(-0.128, -0.078, Z_DECK), rot=(0, 0, math.radians(38)), parent=GRP[g])
    bpy.context.view_layer.update()
    add_box("OD_Cell_Block", (0.062, 0.038, 0.028), (0, 0, 0.014), M["gunmetal"], bevel=0.008, parent=cell, segments=4)
    add_cyl("OD_Cuvette_Glass", 0.0062, 0.052, (0, 0, 0.035), M["glass"], axis="X", verts=40, parent=cell)
    add_cyl("OD_Cuvette_Sample", 0.0042, 0.047, (0, 0, 0.035), M["liquid"], axis="X", verts=32, parent=cell)
    for x in (-0.027, 0.027):
        add_cyl("OD_Cuvette_Fitting", 0.0074, 0.006, (x, 0, 0.035), M["steel"], axis="X", verts=32, bevel=0.001, parent=cell)
    for sy, mat in ((-1, M["led_ir_od"]), (1, M["led_red_od"])):
        add_box("OD_Optical_Tower", (0.018, 0.010, 0.032), (0, sy * 0.0215, 0.035), M["gunmetal"], bevel=0.003, parent=cell, segments=3)
        add_box("OD_Optical_Window", (0.0085, 0.0014, 0.0085), (0, sy * 0.0165, 0.035), mat, bevel=0.001, parent=cell, segments=2)
    add_box("OD_Status_Dot", (0.004, 0.0012, 0.0016), (0.018, -0.0191, 0.016), M["led_moss"], bevel=0.0004, parent=cell, segments=1)
    add_text("OD_Label", "OD", 0.0042, (-0.014, -0.012, 0.0284), (0, 0, 0), M["ivory"], FONT_MONO, parent=cell)
    a = cell.matrix_world @ Vector((0.032, 0, 0.035))
    b = cell.matrix_world @ Vector((-0.032, 0, 0.035))
    add_tube("OD_Loop_In", [tuple(a), (-0.100, -0.054, 0.153), (-0.112, -0.049, 0.140), (-0.113, -0.048, 0.131)], 0.0023, M["tube_clear"], group=g)
    add_tube("OD_Loop_Return", [tuple(b), (-0.157, -0.084, 0.156), (-0.146, -0.052, 0.142), (-0.128, -0.030, 0.132)], 0.0023, M["tube_clear"], group=g)


def studio_obj(obj):
    move_to(obj, STUDIO)
    return obj


def track(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def add_area(name, loc, target, energy, size, size_y=None, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    if size_y is not None:
        data.shape = "RECTANGLE"
        data.size = size
        data.size_y = size_y
    else:
        data.shape = "DISK"
        data.size = size
    obj = bpy.data.objects.new(name, data)
    STUDIO.objects.link(obj)
    obj.location = loc
    track(obj, target)
    return obj


def setup_studio(shot):
    scene = bpy.context.scene
    # World
    world = bpy.data.worlds.new("PBR1_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = srgb("#16352A")
    bg.inputs["Strength"].default_value = 0.58
    scene.world = world
    # Floor and honed basalt plinth
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, -0.020))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    floor.data.materials.append(M["floor"])
    floor.is_shadow_catcher = True
    studio_obj(floor)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.270, depth=0.020, location=(0, 0, -0.010))
    plinth = bpy.context.active_object
    plinth.name = "Basalt_Plinth"
    plinth.data.materials.append(M["stone"])
    mod = plinth.modifiers.new("Bevel", "BEVEL")
    mod.width = 0.004
    mod.segments = 4
    smooth_weighted(plinth)
    studio_obj(plinth)
    # Softboxes
    add_area("Key_Softbox", (-1.45, -1.90, 1.80), (0.0, 0.0, 0.46), 420.0, 1.40, 1.90, color=(1.0, 0.93, 0.84))
    add_area("Fill_Strip", (1.85, -1.10, 1.05), (0.0, 0.0, 0.44), 130.0, 0.55, 1.65, color=(1.0, 0.80, 0.62))
    add_area("Rim_Strip", (1.10, 1.70, 1.55), (0.0, 0.10, 0.52), 560.0, 0.55, 1.75, color=(0.72, 0.86, 1.0))
    add_area("Top_Softbox", (0.0, 0.10, 2.55), (0.0, 0.0, 0.60), 200.0, 1.15, 1.15, color=(0.92, 0.97, 1.0))
    add_area("Front_LowFill", (-0.35, -2.25, 0.32), (0.0, -0.05, 0.36), 40.0, 0.85, color=(1.0, 0.86, 0.72))
    add_area("Glass_Card", (0.90, -2.90, 1.15), (0.0, 0.0, 0.50), 68.0, 1.45, 2.50, color=(0.84, 0.94, 1.0))
    add_area("Back_Softbox", (-1.25, 1.25, 1.08), (0.0, 0.0, 0.55), 265.0, 0.95, 2.10, color=(0.80, 0.95, 0.92))
    # LEDs inside the core light the culture from within
    for k, z in enumerate((0.24, 0.36, 0.48, 0.585)):
        data = bpy.data.lights.new(f"Core_Glow_{k}", "POINT")
        data.energy = (10.0, 10.0, 8.0, 7.5)[k]
        data.color = (1.0, 0.62, 0.30)
        data.shadow_soft_size = 0.012
        obj = bpy.data.objects.new(f"Core_Glow_{k}", data)
        STUDIO.objects.link(obj)
        obj.location = (0.0, 0.0, z)
    # Camera
    cam_data = bpy.data.cameras.new("PBR1_Camera")
    cam_data.sensor_width = 36.0
    cam = bpy.data.objects.new("PBR1_Camera", cam_data)
    STUDIO.objects.link(cam)
    scene.camera = cam
    if shot == "cutaway":
        cam.location = (1.04, -2.02, 0.90)
        cam_data.lens = 66.0
        track(cam, (-0.005, 0.0, 0.455))
    elif shot == "rear":
        cam.location = (1.28, 1.88, 0.98)
        cam_data.lens = 67.0
        track(cam, (0.0, 0.0, 0.44))
    elif shot == "detail":
        cam.location = (0.62, -1.10, 0.52)
        cam_data.lens = 85.0
        track(cam, (0.0, -0.04, 0.31))
    else:
        cam.location = (0.98, -2.12, 1.30)
        cam_data.lens = 78.0
        track(cam, (-0.012, 0.0, 0.455))
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = None
    focus_pt = (0.0, -0.08, 0.31) if shot == "detail" else (0.0, 0.0, 0.50)
    cam_data.dof.focus_distance = (Vector(cam.location) - Vector(focus_pt)).length
    cam_data.dof.aperture_fstop = 11.0
    # Cycles settings
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 96
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception as exc:
        print("Denoiser setup note:", exc)
    scene.cycles.max_bounces = 12
    scene.cycles.transmission_bounces = 12
    scene.cycles.glossy_bounces = 6
    scene.cycles.diffuse_bounces = 4
    scene.cycles.volume_bounces = 2
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 10.0
    scene.cycles.filter_width = 1.5
    scene.render.use_persistent_data = True
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception as exc:
        print("View transform note:", exc)
    scene.view_settings.exposure = 0.25
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 25
    scene.render.film_transparent = True
    # Subtle glow in the compositor
    try:
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        comp = tree.nodes.new("CompositorNodeComposite")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        glare.threshold = 1.25
        glare.size = 7
        try:
            glare.mix = -0.88
        except Exception:
            pass
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception as exc:
        print("Compositor note:", exc)
        scene.use_nodes = False


def export_glb(path):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in PRODUCT.all_objects:
        if obj.type in {"MESH", "EMPTY", "CURVE"}:
            obj.select_set(True)
    bpy.context.view_layer.objects.active = ROOT_EMPTY
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_image_format="AUTO", export_materials="EXPORT")
    print("GLB written:", path)


def build_scene():
    reset_scene()
    make_materials()
    build_base()
    build_radiator()
    build_vessel()
    build_core()
    build_top()
    build_tubes()
    build_camera()
    build_od()
    print("Product objects:", len(PRODUCT.all_objects))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--shot", default="hero", choices=["hero", "cutaway", "rear", "detail"])
    p.add_argument("--width", type=int, default=0)
    p.add_argument("--height", type=int, default=0)
    p.add_argument("--samples", type=int, default=0)
    p.add_argument("--out", default="")
    p.add_argument("--save-blend", action="store_true")
    p.add_argument("--export-glb", action="store_true")
    return p.parse_args(argv)


def main():
    args = parse_args()
    t0 = time.time()
    build_scene()
    setup_studio(args.shot)
    scene = bpy.context.scene
    defaults = {"hero": (1400, 1750, 96), "cutaway": (1600, 1200, 96), "rear": (1500, 1125, 96), "detail": (1400, 1400, 96)}
    w, h, s = defaults[args.shot]
    scene.render.resolution_x = args.width or w
    scene.render.resolution_y = args.height or h
    scene.render.resolution_percentage = 100
    scene.cycles.samples = args.samples or s
    if args.shot == "cutaway":
        for obj in CUTAWAY_HIDE:
            obj.hide_render = True
        # A little extra front fill for the open core
        add_area("Cutaway_Fill", (-0.2, -1.6, 0.55), (0.0, 0.0, 0.42), 80.0, 0.8, color=(1.0, 0.88, 0.74))
    if args.save_blend:
        try:
            bpy.ops.file.pack_all()
        except Exception as exc:
            print("Pack note:", exc)
        bpy.ops.wm.save_as_mainfile(filepath=str(ASSET / "algaephyte-pbr-1.blend"))
        print("BLEND written")
    if args.export_glb:
        export_glb(ASSET / "algaephyte-pbr-1.glb")
    out = Path(args.out) if args.out else (ASSET / f"render-{args.shot}.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out)
    print(f"Rendering {args.shot}: {scene.render.resolution_x}x{scene.render.resolution_y} @ {scene.cycles.samples} samples -> {out}")
    bpy.ops.render.render(write_still=True)
    print(f"Done {args.shot} in {time.time() - t0:.1f}s -> {out}")


if __name__ == "__main__":
    main()
