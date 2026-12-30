"""Build the agent-machine chamber: room, core gyroscope, workbench, robot arm, lights."""
from __future__ import annotations

import math

import bpy

from .const import *
from .helpers import *


def build_materials():
    M = {}
    M["floor"] = pbr_mat("floor", "concrete_floor", reps=0.36, rough_mul=0.85, tint=(0.34, 0.36, 0.40))
    M["wall"] = pbr_mat("wall", "concrete_block_wall", reps=0.42, tint=(0.42, 0.45, 0.52))
    M["steel"] = pbr_mat("steel_plate", "metal_plate", reps=1.4, rough_mul=0.85)
    M["rust"] = pbr_mat("rust", "rusty_metal_02", reps=1.3, tint=(0.5, 0.48, 0.46))
    M["wood"] = pbr_mat("wood", "dark_wood", reps=1.1)
    M["brushed"] = pbr_mat("brushed", "brushed_concrete", reps=0.55)
    M["steel_dark"] = metal_mat("steel_dark", (0.075, 0.08, 0.09), rough=0.46, var=0.2)
    M["steel_mid"] = metal_mat("steel_mid", (0.30, 0.32, 0.34), rough=0.34, var=0.18)
    M["steel_bright"] = metal_mat("steel_bright", (0.58, 0.60, 0.62), rough=0.24, var=0.1)
    M["brass"] = metal_mat("brass", (0.66, 0.46, 0.18), rough=0.3, var=0.14)
    M["copper"] = metal_mat("copper", (0.68, 0.33, 0.17), rough=0.32, var=0.14)
    M["rubber"] = flat_mat("rubber", (0.022, 0.022, 0.025), rough=0.55)
    M["paint_orange"] = metal_mat("paint_orange", (0.58, 0.2, 0.035), rough=0.5, metallic=0.15, var=0.22, bump=0.16)
    M["paint_grey"] = metal_mat("paint_grey", (0.16, 0.17, 0.18), rough=0.5, metallic=0.2, var=0.2, bump=0.14)
    M["ceramic"] = flat_mat("ceramic", (0.78, 0.76, 0.7), rough=0.32)
    M["glass"] = glass_mat("glass", (0.84, 0.94, 0.96), 0.03)
    M["glass_shelf"] = cheap_glass_mat("glass_shelf", (0.62, 0.86, 0.82), 0.16)
    M["glass_cube"] = cheap_glass_mat("glass_cube", (0.86, 0.95, 1.0), 0.30)
    M["core_glass"] = glass_mat("core_glass", (0.86, 0.96, 1.0), 0.015)
    M["core_plasma"] = plasma_mat("core_plasma")
    M["core_hot"] = gain_emit_mat("core_hot", (0.85, 0.97, 1.0), 4.0, noise=False)
    M["liquid"] = gain_emit_mat("liquid", (1.0, 0.38, 0.06), 2.2, gradient=True)
    M["liquid_surface"] = emit_mat("liquid_surface", (1.0, 0.7, 0.3), 5.0)
    M["spill"] = emit_mat("spill", (1.0, 0.4, 0.07), 3.5)
    M["led_warm"] = emit_mat("led_warm", (1.0, 0.6, 0.3), 5.0)
    M["led_cyan"] = emit_mat("led_cyan", (0.3, 0.85, 1.0), 4.0)
    M["text_cyan"] = emit_mat("text_cyan", (0.55, 0.9, 1.0), 3.2)
    M["text_amber"] = emit_mat("text_amber", (1.0, 0.7, 0.32), 3.0)
    M["text_white"] = emit_mat("text_white", (1.0, 0.9, 0.78), 2.6)
    M["lamp_warm"] = emit_mat("lamp_warm", (1.0, 0.7, 0.4), 16.0)
    M["gauge_face"] = flat_mat("gauge_face", (0.84, 0.78, 0.62), rough=0.55)
    M["gauge_red"] = emit_mat("gauge_red", (1.0, 0.1, 0.05), 2.2)
    M["gauge_black"] = flat_mat("gauge_black", (0.02, 0.02, 0.02), rough=0.4)
    M["puddle"] = flat_mat("puddle", (0.05, 0.028, 0.01), rough=0.03, metallic=0.35)
    M["dust"] = emit_mat("dust", (1.0, 0.78, 0.5), 0.55)
    M["alarm"] = emit_mat("alarm", (1.0, 0.08, 0.04), 0.0)
    M["cubeglow_cyan"] = emit_mat("cubeglow_cyan", (0.35, 0.85, 1.0), 3.2)
    M["cubeglow_amber"] = emit_mat("cubeglow_amber", (1.0, 0.58, 0.22), 3.0)
    M["orb"] = emit_mat("orb", (1.0, 0.86, 0.55), 14.0)
    M["station"] = emit_mat("station", (0.3, 0.9, 1.0), 0.25)
    for mat in M.values():
        try:
            mat.cycles.emission_sampling = "NONE"
        except Exception:
            pass
    return M


def plasma_mat(name):
    """Turquoise plasma: noise drives both colour (deep blue -> cyan -> white hot) and gain."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.01, 0.03, 0.05, 1)
    b.inputs["Roughness"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 7.5
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.66
    nz.inputs["Distortion"].default_value = 3.2
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.name = "RAMP"
    el = ramp.color_ramp.elements
    el[0].position = 0.30; el[0].color = (0.004, 0.05, 0.22, 1)
    el[1].position = 0.78; el[1].color = (0.78, 0.96, 1.0, 1)
    mid = ramp.color_ramp.elements.new(0.52)
    mid.color = (0.05, 0.62, 1.0, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.30
    mr.inputs["From Max"].default_value = 0.80
    mr.inputs["To Min"].default_value = 0.25
    mr.inputs["To Max"].default_value = 1.45
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.0
    mul.label = "GAIN"
    mul.name = "GAIN"
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], b.inputs["Emission Strength"])
    return mat


def cheap_glass_mat(name, tint, gloss=0.25):
    """Fast glass: transparent shell with a glossy fresnel sheen (no refraction paths)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (tint[0] * 0.96, tint[1], tint[2], 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.06
    gl.inputs["Color"].default_value = (0.85, 0.92, 0.96, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY_ADD"
    mul.inputs[1].default_value = gloss
    mul.inputs[2].default_value = 0.06
    mul.use_clamp = True
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def gain_emit_mat(name, color, strength=4.0, noise=False, gradient=False):
    """Emission material whose strength is driven by a labelled GAIN math node."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (color[0] * 0.2, color[1] * 0.2, color[2] * 0.2, 1)
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Emission Color"].default_value = (*color, 1)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = strength
    mul.label = "GAIN"
    mul.name = "GAIN"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if noise:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 6.5
        nz.inputs["Detail"].default_value = 7.0
        nz.inputs["Roughness"].default_value = 0.62
        nz.inputs["Distortion"].default_value = 2.4
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.32
        mr.inputs["From Max"].default_value = 0.74
        mr.inputs["To Min"].default_value = 0.28
        mr.inputs["To Max"].default_value = 1.35
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mul.inputs[0])
    elif gradient:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 1.0
        mr.inputs["To Min"].default_value = 0.32
        mr.inputs["To Max"].default_value = 1.3
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mul.inputs[0])
    else:
        mul.inputs[0].default_value = 1.0
    nt.links.new(mul.outputs["Value"], b.inputs["Emission Strength"])
    return mat


def build_room(M):
    R = {}
    # floor, walls, ceiling (inside a closed 6.3 x 12 m chamber)
    R["floor"] = box("floor", (6.6, 12.4, 0.08), (0.15, -0.1, -0.04), mat=M["floor"])
    R["wall_back"] = box("wall_back", (6.6, 0.16, 5.6), (0.15, 5.86, 2.8), mat=M["wall"])
    R["wall_left"] = box("wall_left", (0.16, 12.2, 5.6), (-3.02, -0.1, 2.8), mat=M["wall"])
    R["wall_right"] = box("wall_right", (0.16, 12.2, 5.6), (3.32, -0.1, 2.8), mat=M["wall"])
    R["wall_front"] = box("wall_front", (6.6, 0.16, 5.6), (0.15, -6.2, 2.8), mat=M["wall"])
    R["ceiling"] = box("ceiling", (6.6, 12.4, 0.1), (0.15, -0.1, 5.55), mat=M["steel_dark"])
    # skirting cable tray / conduit along the back wall
    for i, z in enumerate((3.62, 3.86, 4.12)):
        cyl("pipe_back_%d" % i, 0.055, 6.3, (0.12, 5.62, z), rot=(0, rad(90), 0), mat=M["rust"], verts=20)
    cyl("pipe_v0", 0.07, 5.4, (-1.35, 5.6, 2.7), mat=M["rust"], verts=20)
    cyl("pipe_v1", 0.045, 5.4, (1.05, 5.58, 2.7), mat=M["rust"], verts=20)
    box("jbox0", (0.42, 0.16, 0.55), (-1.5, 5.6, 3.35), mat=M["paint_grey"], bevel=0.02)
    box("jbox1", (0.3, 0.14, 0.4), (1.35, 5.62, 3.95), mat=M["paint_grey"], bevel=0.02)
    # caged bulkhead lamps on the back wall
    for i, (x, z) in enumerate(((-2.05, 4.55), (1.95, 4.8))):
        cyl("bulk_base%d" % i, 0.16, 0.07, (x, 5.72, z), rot=(rad(90), 0, 0), mat=M["steel_dark"], verts=24)
        cyl("bulk_lamp%d" % i, 0.115, 0.05, (x, 5.66, z), rot=(rad(90), 0, 0), mat=M["lamp_warm"], verts=24)
        for k in range(-2, 3):
            cyl("bulk_bar%d_%d" % (i, k), 0.006, 0.32, (x + k * 0.05, 5.62, z), mat=M["steel_dark"], verts=8)
    # wet patch on the floor that catches the core light
    R["puddle_main"] = sphere("puddle_main", 1.0, (0.15, 2.0, 0.006), mat=M["puddle"], seg=48, rings=8, scale=(1.55, 1.05, 0.001))
    # hanging industrial pendants (cable + shade + bulb)
    for i, (x, y, z) in enumerate(((-1.55, 0.85, 3.55), (1.45, 0.25, 4.05))):
        cyl("pend_cable%d" % i, 0.012, 5.5 - z, (x, y, (5.5 + z) / 2), mat=M["rubber"], verts=8)
        cyl_seg("pend_shade%d" % i, 0.30, z, z + 0.2, x, y, mat=M["steel_dark"], verts=32, r_top=0.07)
        sphere("pend_bulb%d" % i, 0.075, (x, y, z + 0.02), mat=M["lamp_warm"], seg=16, rings=8)
    # floor cables
    tube("cable0", [(0.2, 2.6, 0.035), (0.6, 2.2, 0.03), (1.2, 2.1, 0.028), (1.8, 2.35, 0.03), (2.2, 2.6, 0.04)], 0.035, M["rubber"])
    tube("cable1", [(-0.6, 2.5, 0.03), (-1.1, 2.2, 0.028), (-1.7, 1.9, 0.03), (-2.2, 1.75, 0.035)], 0.03, M["rubber"])
    tube("cable2", [(0.8, 3.2, 0.03), (1.0, 2.6, 0.03), (1.5, 2.2, 0.028), (1.95, 2.5, 0.03)], 0.026, M["rubber"])
    return R


def build_core(M):
    C = {}
    cx, cy, cz = CORE
    # pedestal
    cyl_seg("ped_base", 0.52, 0.0, 0.14, cx, cy, mat=M["steel_dark"], verts=40, bevel=0.03)
    cyl_seg("ped_col", CORE_PED_R, 0.14, 1.42, cx, cy, mat=M["paint_grey"], verts=36, bevel=0.02)
    cyl_seg("ped_collar0", 0.46, 1.34, 1.44, cx, cy, mat=M["steel_mid"], verts=36, bevel=0.02)
    cyl_seg("ped_collar1", 0.44, 0.5, 0.58, cx, cy, mat=M["brass"], verts=36, bevel=0.015)
    for a in range(0, 360, 45):
        bx = cx + 0.415 * math.cos(rad(a))
        by = cy + 0.415 * math.sin(rad(a))
        sphere("ped_bolt_%d" % a, 0.022, (bx, by, 0.56), mat=M["steel_bright"], seg=10, rings=6)
    # yoke: base plate + two uprights with pivot caps
    box("yoke_base", (1.42, 0.52, 0.08), (cx, cy, 1.48), mat=M["steel_dark"], bevel=0.02)
    for s in (-1, 1):
        box("yoke_up%d" % s, (0.09, 0.26, 0.92), (cx + s * 0.66, cy, 1.94), mat=M["steel_mid"], bevel=0.02)
        cyl("yoke_pivot%d" % s, 0.10, 0.16, (cx + s * 0.58, cy, cz), rot=(0, rad(90), 0), mat=M["brass"], verts=24, bevel=0.01)
    # glass orb + plasma core
    C["glass"] = sphere("core_glass", 0.42, CORE, mat=M["core_glass"], seg=48, rings=24)
    C["plasma"] = ico("core_plasma", 0.175, CORE, mat=M["core_plasma"], sub=3)
    C["plasma"].name = "core_plasma"
    # two armillary rings with bolts so the spin reads on camera
    C["rings"] = []
    for i, (R, minor, tilt, tilt2) in enumerate(((0.56, 0.028, 66, 0), (0.66, 0.022, 52, 38))):
        e = empty("ring_pivot%d" % i, CORE)
        t = torus("core_ring%d" % i, R, minor, (0, 0, 0), mat=M["brass"] if i == 0 else M["steel_bright"], major=72, minor=10)
        parent(t, e)
        for k in range(4):
            b = sphere("ring_bolt%d_%d" % (i, k), 0.036, (R * math.cos(rad(k * 90 + 20)), R * math.sin(rad(k * 90 + 20)), 0), mat=M["steel_dark"], seg=12, rings=8)
            parent(b, e)
        e["tilt_x"] = rad(tilt)
        e["tilt_y"] = rad(tilt2)
        C["rings"].append(e)
    C["hot"] = ico("core_hot", 0.07, CORE, mat=M["core_hot"], sub=2)
    # tool input port: bracket + ring + glow ring
    px, py, pz = PORT
    from mathutils import Vector
    n = Vector(PORT_N).normalized()
    q = n.to_track_quat("Z", "Y").to_euler()
    box("port_bracket", (0.16, 0.34, 0.14), (cx + 0.28, cy - 0.28, 1.72), rot=(rad(10), 0, rad(-24)), mat=M["steel_dark"], bevel=0.02)
    C["port_ring"] = torus("port_ring", 0.155, 0.035, PORT, rot=q, mat=M["steel_mid"], major=36, minor=10)
    C["port_glow"] = torus("port_glow", 0.125, 0.014, (px + n.x * 0.035, py + n.y * 0.035, pz + n.z * 0.035), rot=q, mat=M["led_cyan"], major=36, minor=8)
    cyl("port_core", 0.10, 0.03, (px - n.x * 0.02, py - n.y * 0.02, pz - n.z * 0.02), rot=q, mat=M["steel_dark"], verts=24)
    # result orb (hidden until D3b)
    C["orb"] = sphere("result_orb", 0.06, (px + n.x * 0.12, py + n.y * 0.12, pz + n.z * 0.12), mat=M["orb"], seg=16, rings=8)
    # core practical light (inside the orb, low wattage)
    C["light"] = light("core_light", "POINT", CORE, 60.0, (0.3, 0.8, 1.0), radius=0.25)
    return C


def build_bench(M):
    B = {}
    bx, by = BENCH_C
    box("bench_top", (2.42, 0.88, 0.075), (bx, by, 0.925), mat=M["steel"], bevel=0.018)
    box("bench_apron", (2.3, 0.06, 0.16), (bx, by - 0.36, 0.8), mat=M["paint_grey"], bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("bench_leg_%d_%d" % (sx, sy), (0.075, 0.075, 0.9), (bx + sx * 1.08, by + sy * 0.34, 0.45), mat=M["paint_grey"], bevel=0.012)
    box("bench_low", (2.2, 0.66, 0.035), (bx, by, 0.28), mat=M["wood"], bevel=0.01)
    # vise at the far-left corner
    box("vise_body", (0.2, 0.16, 0.14), (bx - 0.92, by + 0.28, 1.03), mat=M["steel_dark"], bevel=0.02)
    box("vise_jaw", (0.2, 0.05, 0.16), (bx - 0.92, by + 0.2, 1.06), mat=M["steel_mid"], bevel=0.015)
    # scattered bolts + cable spool on the bench
    for i, (dx, dy, a) in enumerate(((0.55, -0.32, 20), (0.66, -0.27, 70), (0.72, -0.34, 45), (0.42, 0.3, 15), (-0.36, -0.3, 60))):
        cyl("bolt%d" % i, 0.022, 0.085, (bx + dx, by + dy, 0.985), rot=(rad(90), 0, rad(a)), mat=M["steel_bright"], verts=8)
    torus("coil", 0.13, 0.045, (bx + 0.78, by + 0.27, 1.02), rot=(rad(90), 0, rad(25)), mat=M["rubber"], major=28, minor=10)
    # tool plinths (little machined rests) + tools
    tools = {}
    for name, x in TOOL_X.items():
        y = TOOL_Y
        box("tool_rest_%s" % name, (0.30, 0.22, 0.03), (x, y, 0.975), mat=M["steel_dark"], bevel=0.008)
        root = empty("tool_%s" % name, (x, y, TOOL_TOP_Z))
        body = box("tool_body_%s" % name, (0.25, 0.18, 0.075), (0, 0, -0.025), mat=M["steel_mid"], bevel=0.014)
        parent(body, root)
        lab_mat = M["text_white"].copy()
        lab_mat.name = "tool_label_%s" % name
        if name == "SEARCH":
            parent(torus("tool_lens_%s" % name, 0.058, 0.02, (-0.03, 0.0, 0.035), mat=M["brass"], major=24, minor=8), root)
            parent(cyl("tool_lensglass_%s" % name, 0.048, 0.018, (-0.03, 0.0, 0.035), mat=M["glass"], verts=24), root)
            parent(box("tool_handle_%s" % name, (0.02, 0.13, 0.02), (0.035, 0.0, 0.035), rot=(0, 0, rad(-42)), mat=M["steel_dark"], bevel=0.006), root)
        elif name == "CODE":
            t = txt("tool_glyph_CODE", "</>", 0.10, (0, 0.0, 0.038), rot=(0, 0, 0), mat=M["text_amber"].copy(), extrude=0.004)
            parent(t, root)
        elif name == "READ":
            parent(box("tool_slab_READ", (0.16, 0.11, 0.022), (0, 0.0, 0.036), rot=(rad(8), 0, rad(12)), mat=M["glass"], bevel=0.004), root)
            parent(box("tool_slabline_READ", (0.12, 0.012, 0.006), (0, -0.025, 0.049), rot=(rad(8), 0, rad(12)), mat=M["text_cyan"].copy()), root)
        elif name == "API":
            parent(cyl("tool_plug_API", 0.045, 0.09, (0, 0.0, 0.045), mat=M["brass"], verts=20), root)
            for k in (-1, 0, 1):
                parent(cyl("tool_pin_API%d" % k, 0.008, 0.07, (k * 0.024, 0.0, 0.115), mat=M["steel_bright"], verts=8), root)
        # engraved label on the front face, facing the camera
        lab = txt("tool_label_%s" % name, name, 0.078, (0, -0.092, -0.027), rot=(rad(90), 0, 0), mat=lab_mat, extrude=0.003)
        parent(lab, root)
        tools[name] = {"root": root, "label_mat": lab_mat}
    B["tools"] = tools
    return B


def build_arm(M):
    """Articulated 2-link robot arm with gripper. Segments extend along local +Y."""
    A = {}
    ax, ay, _ = ARM_BASE
    cyl_seg("arm_ped", 0.27, 0.0, 0.16, ax, ay, mat=M["steel_dark"], verts=36, bevel=0.03)
    cyl_seg("arm_col", 0.17, 0.16, 0.98, ax, ay, mat=M["paint_orange"], verts=32, bevel=0.02)
    cyl_seg("arm_colar", 0.20, 0.92, 1.0, ax, ay, mat=M["steel_dark"], verts=32, bevel=0.02)
    yaw = empty("arm_yaw", (ax, ay, SH_Z))
    A["yaw"] = yaw
    parent(cyl("arm_shoulder_cap", 0.135, 0.26, (0, 0, 0), rot=(0, rad(90), 0), mat=M["steel_dark"], verts=28, bevel=0.015), yaw)
    parent(cyl("arm_shoulder_hub", 0.08, 0.30, (0, 0, 0), rot=(0, rad(90), 0), mat=M["brass"], verts=24), yaw)
    sh = empty("arm_shoulder", (0, 0, 0))
    parent(sh, yaw)
    A["sh"] = sh
    parent(box("arm_upper", (0.11, L1 + 0.06, 0.13), (0, L1 / 2, 0), mat=M["paint_orange"], bevel=0.022), sh)
    parent(box("arm_upper_rib", (0.14, L1 * 0.55, 0.045), (0, L1 * 0.5, 0.085), mat=M["steel_mid"], bevel=0.012), sh)
    parent(cyl("arm_elbow_cap", 0.115, 0.2, (0, L1, 0), rot=(0, rad(90), 0), mat=M["steel_dark"], verts=28, bevel=0.015), sh)
    el = empty("arm_elbow", (0, L1, 0))
    parent(el, sh)
    A["el"] = el
    parent(box("arm_fore", (0.085, L2 + 0.04, 0.095), (0, L2 / 2, 0), mat=M["steel_mid"], bevel=0.02), el)
    parent(cyl("arm_fore_ram", 0.028, 0.42, (0, L2 * 0.45, 0.075), mat=M["steel_bright"], verts=16), el)
    parent(cyl("arm_fore_ram2", 0.02, 0.34, (0, L2 * 0.5, -0.068), mat=M["steel_bright"], verts=16), el)
    parent(cyl("arm_wrist_cap", 0.075, 0.15, (0, L2, 0), rot=(0, rad(90), 0), mat=M["steel_dark"], verts=24, bevel=0.012), el)
    wr = empty("arm_wrist", (0, L2, 0))
    parent(wr, el)
    A["wr"] = wr
    parent(box("arm_palm", (0.17, 0.07, 0.085), (0, 0.045, 0), mat=M["steel_dark"], bevel=0.012), wr)
    fingers = []
    for s in (-1, 1):
        f = box("arm_finger%d" % s, (0.026, 0.19, 0.05), (s * 0.075, 0.135, 0), mat=M["steel_bright"], bevel=0.008)
        parent(f, wr)
        fingers.append(f)
    A["fingers"] = fingers
    parent(torus("arm_wrist_led", 0.072, 0.012, (0, 0.085, 0), rot=(rad(90), 0, 0), mat=M["led_cyan"], major=24, minor=8), wr)
    socket = empty("arm_socket", (0, GRIP, 0))
    parent(socket, wr)
    A["socket"] = socket
    return A


def build_lights(M):
    L = {}
    # soft key from upper front-left (warm tungsten)
    L["key"] = light("key_warm", "AREA", (-2.6, -0.6, 4.6), 130.0, (1.0, 0.6, 0.32), size=1.3, rot=(rad(52), 0, rad(-28)))
    # cool kicker from right to separate steel and glass
    L["kick"] = light("kick_cool", "AREA", (3.0, 0.4, 3.4), 95.0, (0.3, 0.52, 1.0), size=1.6, rot=(rad(58), 0, rad(58)))
    # broad low fill
    L["fill"] = light("fill_front", "AREA", (0.2, -3.6, 4.4), 34.0, (0.66, 0.78, 1.0), size=4.0, rot=(rad(48), 0, 0))
    # pendant lamps: spot pools on the bench and the front floor
    L["pend0"] = light("pend_spot0", "SPOT", (-1.55, 0.85, 3.5), 150.0, (1.0, 0.62, 0.34), spot_size=rad(78), radius=0.08)
    L["pend1"] = light("pend_spot1", "SPOT", (1.45, 0.25, 4.0), 95.0, (1.0, 0.66, 0.38), spot_size=rad(70), radius=0.08)
    # shelf wash (lights the glass cubes from the front)
    L["shelf"] = light("shelf_wash", "AREA", (-1.95, 3.8, 2.75), 42.0, (0.75, 0.9, 1.0), size=(0.3, 2.4), rot=(rad(90), 0, rad(-90)))
    # tall strip softbox: gives the glass tank and orb a long photographic highlight
    L["strip"] = light("strip_softbox", "AREA", (-0.75, 0.75, 2.35), 150.0, (0.78, 0.9, 1.0), size=(0.2, 2.6), rot=(rad(74), 0, rad(-40)))
    # tank internals
    L["tank"] = light("tank_glow", "POINT", (TANK[0], TANK[1], 1.1), 30.0, (1.0, 0.55, 0.2), radius=0.35)
    L["alarm"] = light("alarm_light", "POINT", (1.72, 2.55, 2.35), 0.0, (1.0, 0.12, 0.05), radius=0.2)
    return L
