"""Builder helpers and materials for the Algaephyte A-01 Blender scene."""
import bpy
import bmesh
from math import pi, radians
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / "studio" / "assets" / "fonts"
TEX = HERE / "textures"

F_HEAD = "BebasNeue-Regular.ttf"
F_BOLD = "BarlowCondensed-Bold.ttf"
F_MED = "BarlowCondensed-Medium.ttf"
F_MONO = "ShareTechMono-Regular.ttf"


def set_in(node, name, value):
    if name in node.inputs:
        node.inputs[name].default_value = value


def make_mat(name, base=(0.5, 0.5, 0.5), metallic=0.0, rough=0.5, emission=None, estr=0.0,
             transmission=0.0, ior=1.45, coat=0.0, coat_rough=0.06, bump=0.0, bump_scale=80.0,
             subsurface=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    set_in(bsdf, "Base Color", (*base, 1.0))
    set_in(bsdf, "Metallic", metallic)
    set_in(bsdf, "Roughness", rough)
    set_in(bsdf, "IOR", ior)
    set_in(bsdf, "Transmission Weight", transmission)
    set_in(bsdf, "Coat Weight", coat)
    set_in(bsdf, "Coat Roughness", coat_rough)
    if emission is not None:
        set_in(bsdf, "Emission Color", (*emission, 1.0))
        set_in(bsdf, "Emission Strength", estr)
    if subsurface > 0:
        set_in(bsdf, "Subsurface Weight", subsurface)
    if alpha < 1.0:
        set_in(bsdf, "Alpha", alpha)
    if bump > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 4.0
        noise.inputs["Roughness"].default_value = 0.6
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.0015
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def build_materials():
    M = {}
    M["anodized"] = make_mat("AnodizedCharcoal", (0.035, 0.046, 0.039), metallic=0.85, rough=0.37, bump=0.12, bump_scale=120)
    M["anodized_deck"] = make_mat("AnodizedDeck", (0.050, 0.062, 0.053), metallic=0.85, rough=0.33, bump=0.10, bump_scale=140)
    M["anodized_dark"] = make_mat("AnodizedDark", (0.016, 0.020, 0.018), metallic=0.80, rough=0.36, bump=0.08, bump_scale=160)
    M["steel"] = make_mat("Stainless316L", (0.60, 0.62, 0.60), metallic=1.0, rough=0.22, bump=0.05, bump_scale=260)
    M["steel_brushed"] = make_mat("BrushedAlu", (0.68, 0.70, 0.67), metallic=1.0, rough=0.28, bump=0.14, bump_scale=300)
    M["brass"] = make_mat("Brass", (0.72, 0.52, 0.22), metallic=1.0, rough=0.26)
    M["black_plastic"] = make_mat("BlackPlastic", (0.013, 0.014, 0.014), metallic=0.0, rough=0.42)
    M["blue_plastic"] = make_mat("BluePlastic", (0.030, 0.085, 0.24), metallic=0.0, rough=0.22, coat=0.5)
    M["amber_plastic"] = make_mat("AmberPlastic", (0.45, 0.20, 0.035), metallic=0.0, rough=0.22, coat=0.5)
    M["white_plastic"] = make_mat("WhitePlastic", (0.82, 0.83, 0.79), metallic=0.0, rough=0.38)
    M["pom_white"] = make_mat("POMWhite", (0.86, 0.86, 0.82), metallic=0.0, rough=0.28, emission=(0.86, 0.86, 0.80), estr=0.12)
    M["rubber"] = make_mat("Rubber", (0.010, 0.011, 0.010), metallic=0.0, rough=0.72, bump=0.2, bump_scale=200)
    M["silicone"] = make_mat("SiliconeGasket", (0.80, 0.78, 0.70), metallic=0.0, rough=0.45, subsurface=0.1)
    M["tube"] = make_mat("SiliconeTube", (0.80, 0.78, 0.68), metallic=0.0, rough=0.26, transmission=0.30, ior=1.41, subsurface=0.12)
    M["glass"] = make_mat("Borosilicate", (0.90, 0.97, 0.93), metallic=0.0, rough=0.008, transmission=1.0, ior=1.47)
    M["glass_lip"] = make_mat("GlassLip", (0.70, 0.86, 0.76), metallic=0.0, rough=0.03, transmission=0.92, ior=1.47)
    M["clear_pc"] = make_mat("ClearPolycarbonate", (0.96, 0.98, 0.96), metallic=0.0, rough=0.008, transmission=1.0, ior=1.585)
    M["fascia"] = make_mat("SmokedPolycarbonate", (0.010, 0.016, 0.013), metallic=0.15, rough=0.10, coat=0.8, coat_rough=0.03)
    M["screen_glass"] = make_mat("ScreenGlass", (0.004, 0.006, 0.005), metallic=0.0, rough=0.05, coat=1.0)
    M["liquid"] = make_mat("CultureLiquid", (0.018, 0.100, 0.030), metallic=0.0, rough=0.10, transmission=0.52,
                           ior=1.33, emission=(0.040, 0.30, 0.085), estr=0.06, subsurface=0.05)
    M["liquid_edge"] = make_mat("CultureMeniscus", (0.22, 0.62, 0.22), metallic=0.0, rough=0.08, transmission=0.25,
                                emission=(0.28, 0.85, 0.30), estr=1.4)
    M["bubble"] = make_mat("Bubble", (0.42, 0.86, 0.36), metallic=0.0, rough=0.06, transmission=0.30,
                           emission=(0.50, 0.92, 0.36), estr=1.8, ior=1.2)
    M["particle"] = make_mat("AlgaeParticle", (0.30, 0.80, 0.28), metallic=0.0, rough=0.2,
                             emission=(0.35, 0.85, 0.28), estr=1.1)
    M["diffuser"] = make_mat("FrostedDiffuser", (0.95, 0.82, 0.64), metallic=0.0, rough=0.55, transmission=0.24,
                             emission=(1.0, 0.45, 0.14), estr=1.9)
    M["warm_led"] = make_mat("WarmLED", (1.0, 0.8, 0.55), emission=(1.0, 0.72, 0.40), estr=26.0)
    M["emerald_led"] = make_mat("EmeraldLED", (0.05, 0.5, 0.28), emission=(0.05, 1.0, 0.45), estr=16.0)
    M["amber_led"] = make_mat("AmberLED", (0.8, 0.4, 0.1), emission=(1.0, 0.50, 0.10), estr=10.0)
    M["red_led"] = make_mat("RedLED", (0.8, 0.1, 0.05), emission=(1.0, 0.10, 0.04), estr=9.0)
    M["lens"] = make_mat("LensGlass", (0.010, 0.030, 0.060), metallic=0.3, rough=0.03, coat=1.0, emission=(0.02, 0.08, 0.16), estr=0.4)
    M["etched"] = make_mat("EtchedIvory", (0.72, 0.74, 0.69), metallic=0.35, rough=0.42, emission=(0.72, 0.74, 0.69), estr=0.22)
    M["etched_dim"] = make_mat("EtchedDim", (0.40, 0.45, 0.40), metallic=0.25, rough=0.48, emission=(0.40, 0.45, 0.40), estr=0.10)
    M["etch_glass"] = make_mat("EtchedGlassMark", (0.82, 0.88, 0.82), metallic=0.1, rough=0.5, emission=(0.82, 0.88, 0.82), estr=0.45)
    M["pcb_green"] = make_mat("PCBDarkGreen", (0.008, 0.065, 0.038), metallic=0.1, rough=0.32, coat=0.5)
    M["pcb_blue"] = make_mat("PCBBlue", (0.012, 0.070, 0.26), metallic=0.1, rough=0.32, coat=0.5)
    M["chip"] = make_mat("ChipBlack", (0.012, 0.013, 0.015), metallic=0.0, rough=0.38)
    M["chip_text"] = make_mat("Silkscreen", (0.82, 0.84, 0.80), rough=0.55, emission=(0.82, 0.84, 0.80), estr=0.25)
    M["terminal_blue"] = make_mat("TerminalBlue", (0.025, 0.11, 0.42), rough=0.35)
    M["terminal_green"] = make_mat("TerminalGreen", (0.03, 0.26, 0.11), rough=0.35)
    M["wire_red"] = make_mat("WireRed", (0.55, 0.03, 0.02), rough=0.4)
    M["wire_black"] = make_mat("WireBlack", (0.015, 0.015, 0.015), rough=0.45)
    M["wire_yellow"] = make_mat("WireYellow", (0.62, 0.45, 0.03), rough=0.4)
    M["wire_emerald"] = make_mat("WireEmerald", (0.04, 0.42, 0.22), rough=0.4)
    M["ribbon"] = make_mat("RibbonGrey", (0.42, 0.44, 0.43), rough=0.5)
    M["floor"] = make_mat("StudioFloor", (0.009, 0.013, 0.011), metallic=0.0, rough=0.20, coat=0.35, coat_rough=0.12, bump=0.02, bump_scale=8)
    M["backdrop"] = make_mat("StudioBackdrop", (0.006, 0.009, 0.007), metallic=0.0, rough=0.92)
    return M


class Builder:
    def __init__(self):
        self.groups = {}
        self.empties = {}
        self.fonts = {}

    def _track(self, obj, group=None, parent=None):
        if group:
            self.groups.setdefault(group, []).append(obj)
        if parent:
            obj.parent = self.empties[parent] if isinstance(parent, str) else parent
        return obj

    def empty(self, name, loc=(0, 0, 0)):
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = 0.04
        e.location = loc
        bpy.context.scene.collection.objects.link(e)
        self.empties[name] = e
        return e

    def box(self, name, size, loc, mat, bevel=0.0, segs=3, rot=(0, 0, 0), group=None, parent=None, raw=False):
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        obj.rotation_euler = rot
        bpy.context.scene.collection.objects.link(obj)
        self._track(obj, group, parent)
        if bevel > 0 and not raw:
            md = obj.modifiers.new("Bevel", "BEVEL")
            md.width = bevel
            md.segments = segs
            md.limit_method = "ANGLE"
            md.angle_limit = radians(35)
            md.harden_normals = True
            md.miter_outer = "MITER_ARC"
            for p in mesh.polygons:
                p.use_smooth = True
        return obj

    def cyl(self, name, r, depth, loc, mat, axis="Z", vertices=48, bevel=0.0, r2=None, rot=None,
            group=None, parent=None, segs=3):
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices,
                              radius1=r, radius2=(r if r2 is None else r2), depth=depth)
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        for p in mesh.polygons:
            p.use_smooth = len(p.vertices) <= 4
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        if rot is not None:
            obj.rotation_euler = rot
        elif axis == "Y":
            obj.rotation_euler = (pi / 2, 0, 0)
        elif axis == "X":
            obj.rotation_euler = (0, pi / 2, 0)
        bpy.context.scene.collection.objects.link(obj)
        self._track(obj, group, parent)
        if bevel > 0:
            md = obj.modifiers.new("Bevel", "BEVEL")
            md.width = bevel
            md.segments = segs
            md.limit_method = "ANGLE"
            md.angle_limit = radians(40)
            md.harden_normals = True
        return obj

    def sphere(self, name, r, loc, mat, group=None, parent=None, subdiv=2, scale=(1, 1, 1)):
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
        if scale != (1, 1, 1):
            bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        for p in mesh.polygons:
            p.use_smooth = True
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        bpy.context.scene.collection.objects.link(obj)
        return self._track(obj, group, parent)

    def torus(self, name, major, minor, loc, mat, rot=(0, 0, 0), group=None, parent=None, mseg=64, sseg=12):
        bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=mseg,
                                         minor_segments=sseg, location=loc, rotation=rot)
        obj = bpy.context.active_object
        obj.name = name
        obj.data.materials.append(mat)
        for p in obj.data.polygons:
            p.use_smooth = True
        return self._track(obj, group, parent)

    def tube(self, name, pts, radius, mat, group=None, parent=None, cyclic=False, bevel_res=6):
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = radius
        cu.bevel_resolution = bevel_res
        cu.resolution_u = 20
        cu.use_fill_caps = True
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = Vector(p)
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
        sp.use_cyclic_u = cyclic
        cu.materials.append(mat)
        obj = bpy.data.objects.new(name, cu)
        bpy.context.scene.collection.objects.link(obj)
        return self._track(obj, group, parent)

    def text(self, name, body, font, size, loc, mat, rot=(pi / 2, 0, 0), align="LEFT", spacing=1.0,
             extrude=0.0004, group=None, parent=None):
        cu = bpy.data.curves.new(name, "FONT")
        cu.body = body
        if font not in self.fonts:
            self.fonts[font] = bpy.data.fonts.load(str(FONTS / font), check_existing=True)
        cu.font = self.fonts[font]
        cu.size = size
        cu.extrude = extrude
        cu.align_x = align
        cu.align_y = "BOTTOM_BASELINE"
        cu.space_character = spacing
        cu.materials.append(mat)
        obj = bpy.data.objects.new(name, cu)
        obj.location = loc
        obj.rotation_euler = rot
        bpy.context.scene.collection.objects.link(obj)
        return self._track(obj, group, parent)

    def plane_uv(self, name, w, h, loc, mat, rot=(pi / 2, 0, 0), group=None, parent=None):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = (w, h, 1)
        obj.data.materials.append(mat)
        return self._track(obj, group, parent)

    def hide_group(self, group, hide=True):
        for o in self.groups.get(group, []):
            o.hide_render = hide

    def move_group(self, parent_name, delta):
        e = self.empties[parent_name]
        e.location = Vector(e.location) + Vector(delta)
