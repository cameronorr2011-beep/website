"""Studio lighting, cameras and render settings for the Algaephyte A-01."""
import bpy
from math import pi, radians, sin
from mathutils import Vector


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_area(name, loc, target, power, color, size, size_y=None, parent=None, spread=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.color = color
    ld.shape = "RECTANGLE" if size_y else "SQUARE"
    ld.size = size
    if size_y:
        ld.size_y = size_y
    if spread is not None:
        try:
            ld.spread = radians(spread)
        except Exception:
            pass
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    look_at(o, target)
    if parent is not None:
        o.parent = parent
    return o


def add_cove(b, M):
    """Seamless studio cyclorama: glossy floor curving up into a dark back wall."""
    import bmesh
    from math import sin as _sin, cos as _cos
    R, y0, xh = 1.25, 1.30, 5.0
    prof = [(-4.5, 0.0), (y0, 0.0)]
    for i in range(1, 17):
        t = (pi / 2) * i / 16
        prof.append((y0 + R * _sin(t), R - R * _cos(t)))
    prof.append((y0 + R, 4.2))
    prof.append((y0 + R, 5.5))
    bm = bmesh.new()
    cols = []
    for x in (-xh, -xh * 0.33, xh * 0.33, xh):
        cols.append([bm.verts.new((x, y, z)) for (y, z) in prof])
    bm.verts.ensure_lookup_table()
    for c in range(len(cols) - 1):
        for j in range(len(prof) - 1):
            f = bm.faces.new((cols[c][j], cols[c + 1][j], cols[c + 1][j + 1], cols[c][j + 1]))
            f.smooth = True
            f.material_index = 0 if j < 1 else 1
    mesh = bpy.data.meshes.new("StudioCove")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(M["floor"])
    mesh.materials.append(M["backdrop"])
    obj = bpy.data.objects.new("StudioCove", mesh)
    bpy.context.scene.collection.objects.link(obj)
    b.groups.setdefault("studio", []).append(obj)
    return obj


def build_studio(b, M):
    add_cove(b, M)

    world = bpy.context.scene.world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.005, 0.008, 0.007, 1.0)
    bg.inputs["Strength"].default_value = 0.18

    add_area("KeyLight", (-1.05, -1.25, 1.15), (0, 0, 0.25), 30, (1.0, 0.88, 0.75), 1.1, spread=72)
    add_area("FillLight", (1.25, -0.90, 0.55), (0, 0, 0.25), 8, (0.70, 0.83, 1.0), 1.4, spread=75)
    add_area("RimAmber", (0.78, 0.72, 0.98), (0, 0, 0.30), 26, (1.0, 0.55, 0.26), 0.5, 0.9, spread=70)
    add_area("RimCool", (-0.85, 0.80, 0.82), (0, 0, 0.30), 15, (0.50, 0.82, 0.72), 0.4, 0.8, spread=70)
    add_area("TopSoft", (0.0, -0.15, 1.55), (0, 0, 0.25), 4.2, (0.90, 0.95, 0.90), 1.2, spread=65)
    add_area("BackGlowEmerald", (-0.55, 0.90, 0.80), (-0.60, 2.2, 0.55), 22, (0.16, 0.50, 0.34), 0.9, spread=85)
    add_area("BackGlowAmber", (0.95, 0.95, 0.55), (1.0, 2.2, 0.35), 13, (1.0, 0.45, 0.16), 0.6, spread=85)

    # small warm fills right at the light columns, parented so they travel in the exploded view
    add_area("ColFillL", (-0.112, 0.0, 0.234), (0, 0, 0.24), 9, (1.0, 0.70, 0.40), 0.05, 0.26, parent=b.empties["LightLGroup"])
    add_area("ColFillR", (0.112, 0.0, 0.234), (0, 0, 0.24), 9, (1.0, 0.70, 0.40), 0.05, 0.28, parent=b.empties["LightRGroup"])
    add_area("PumpFill", (0.02, -0.34, 0.22), (0.10, -0.14, 0.115), 2.2, (1.0, 0.86, 0.70), 0.10, spread=70)

    pd = bpy.data.lights.new("CultureGlow", "POINT")
    pd.energy = 3.5
    pd.color = (0.30, 1.0, 0.50)
    pd.shadow_soft_size = 0.06
    po = bpy.data.objects.new("CultureGlow", pd)
    po.location = (0, 0, 0.235)
    bpy.context.scene.collection.objects.link(po)
    po.parent = b.empties["VesselGroup"] if "VesselGroup" in b.empties else None


def make_camera(name, loc, target, lens=55.0, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.02
    cd.clip_end = 60.0
    o = bpy.data.objects.new(name, cd)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    look_at(o, target)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        fp = focus if focus is not None else target
        cd.dof.focus_distance = (Vector(fp) - Vector(loc)).length
    return o


def build_cameras():
    cams = {}
    cams["hero"] = make_camera("CamHero", (-0.37, -1.21, 0.49), (0.005, 0.0, 0.228), lens=60, fstop=6.3, focus=(0, 0, 0.24))
    cams["anatomy"] = make_camera("CamAnatomy", (-0.155, -1.20, 0.45), (0.0, 0.0, 0.226), lens=60, fstop=9.0, focus=(0, 0, 0.24))
    cams["exploded"] = make_camera("CamExploded", (-0.56, -1.56, 0.86), (0.0, 0.0, 0.365), lens=55, fstop=11.0, focus=(0, 0, 0.365))
    cams["detail_lid"] = make_camera("CamDetailLid", (-0.27, -0.50, 0.565), (0.0, -0.004, 0.385), lens=78, fstop=3.2, focus=(0, 0, 0.39))
    cams["detail_panel"] = make_camera("CamDetailPanel", (-0.030, -0.58, 0.082), (0.002, -0.152, 0.046), lens=55, fstop=4.0, focus=(0, -0.152, 0.046))
    cams["detail_pump"] = make_camera("CamDetailPump", (0.255, -0.435, 0.235), (0.100, -0.125, 0.112), lens=68, fstop=3.5, focus=(0.100, -0.128, 0.115))
    cams["detail_rear"] = make_camera("CamDetailRear", (0.30, 0.56, 0.235), (0.0, 0.150, 0.050), lens=68, fstop=4.5, focus=(0, 0.150, 0.05))
    cams["detail_light"] = make_camera("CamDetailLight", (0.37, -0.46, 0.33), (0.070, 0.02, 0.215), lens=60, fstop=3.2, focus=(0.085, 0.02, 0.22))
    return cams


def configure_render(scene, width, height, samples, threshold=0.035, exposure=0.05):
    scene.render.engine = "CYCLES"
    cy = scene.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = threshold
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    for attr, val in (("denoising_input_passes", "RGB_ALBEDO_NORMAL"), ("denoising_prefilter", "FAST"), ("denoising_quality", "HIGH")):
        try:
            setattr(cy, attr, val)
        except Exception:
            pass
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 4
    cy.transmission_bounces = 8
    cy.transparent_max_bounces = 8
    cy.volume_bounces = 0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 6.0
    cy.sample_clamp_direct = 0.0
    scene.render.use_persistent_data = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Base Contrast", "None"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = exposure
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 25


def pulse_lights(phase):
    """Periodic light pulse; phase is in radians, 2*pi is one full loop."""
    k = 1.0 + 0.22 * sin(phase)
    for n in ("ColFillL", "ColFillR"):
        o = bpy.data.objects.get(n)
        if o:
            o.data.energy = 9.0 * k
    m = bpy.data.materials.get("FrostedDiffuser")
    if m:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Emission Strength"].default_value = 1.9 * k
