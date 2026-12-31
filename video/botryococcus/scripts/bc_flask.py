"""Animated 3D shot `flask` (v2, rebuilt 2026-12-30): a real glass Erlenmeyer of Botryococcus culture on a lab bench.

What changed vs v1 (soft / plastic look): true solid glass shell with 2.8 mm wall and IOR 1.5,
closed liquid volume with a meniscus and a turbid green suspension full of visible cells,
enamel graduation scale + printed paper label, wood lab bench and props with CC0 PBR textures
(Poly Haven), HDRI studio world + area/spot lights with shadow caustics, f/18 depth of field,
high samples with OpenImageDenoise. Rendered on a GPU (Kaggle T4) at 1080x1920.

210 frames = 7.0 s. Golden oil droplets nucleate deep in the culture and rise to a growing
sheen; a few bubbles climb; condensation beads sit on the glass above the liquid line.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

from bc_common import *  # noqa: F401,F403

# --------------------------------------------------------------------------- flask shape (metres, real 250 mL Erlenmeyer)
WALL = 0.0028          # glass wall thickness
Z_BOT_IN = 0.0056      # inner floor
Z_CONE_TOP = 0.097     # cone meets neck
Z_NECK_TOP = 0.136     # neck meets rim
Z_FILL = 0.050         # liquid surface (about 154 mL)
Z_TOP = 0.146


def r_out(z: float) -> float:
    if z < 0.004:
        return 0.036 + (0.0425 - 0.036) * math.sqrt(max(0.0, z) / 0.004)
    if z < Z_CONE_TOP:
        t = (z - 0.004) / (Z_CONE_TOP - 0.004)
        return 0.0425 + (0.0162 - 0.0425) * t
    if z < Z_NECK_TOP:
        return 0.0162 - 0.0006 * min(1.0, (z - Z_CONE_TOP) / 0.012)
    return 0.0162 + 0.0014 * min(1.0, (z - Z_NECK_TOP) / 0.006)


def r_in(z: float) -> float:
    if z <= Z_BOT_IN:
        return 0.0395
    return r_out(z) - WALL


# --------------------------------------------------------------------------- mesh helpers
def lathe(name, profile, mat, segs=160):
    """Revolve a closed (r, z) profile around Z. Points with r ~ 0 collapse to the axis."""
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        if r < 1e-7:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            ring = []
            for k in range(segs):
                a = 2 * math.pi * k / segs
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            rings.append(ring)
    n = len(profile)
    for i in range(n):
        a = rings[i]
        b = rings[(i + 1) % n]
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(segs):
            k2 = (k + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[k2]))
            elif len(b) == 1:
                bm.faces.new((a[k], b[0], a[k2]))
            else:
                bm.faces.new((a[k], b[k], b[k2], a[k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def cone_patch(name, z0, z1, a_c, a_w, mat, offset=0.00022, nz=36, na=48, mirror=False):
    """Curved quad patch that hugs the outer cone surface, UV 0..1 (u across angle, v bottom->top)."""
    verts, uvs, faces = [], [], []
    for j in range(nz + 1):
        v = j / nz
        z = z0 + (z1 - z0) * v
        r = r_out(z) + offset
        for i in range(na + 1):
            u = i / na
            a = a_c + (u - 0.5) * a_w
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((1.0 - u if mirror else u, v))
    for j in range(nz):
        for i in range(na):
            a = j * (na + 1) + i
            faces.append((a, a + 1, a + na + 2, a + na + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for li, l in enumerate(me.loops):
        uv.data[li].uv = uvs[l.vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    link(ob)
    me.materials.append(mat)
    return ob


# --------------------------------------------------------------------------- materials
def image_material(name, path, alpha=False, rough=0.5, bump=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path), check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    set_in(b, "Roughness", rough)
    set_in(b, "Specular IOR Level", spec)
    if coat:
        set_in(b, "Coat Weight", coat)
        set_in(b, "Coat Roughness", 0.15)
    if bump > 0:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 260.0
        nz.inputs["Detail"].default_value = 2.0
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        bn.inputs["Distance"].default_value = 0.0004
        nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def pbr_wood(name, assets):
    """Poly Haven wood_table_001 (CC0): 2k diffuse / roughness / normal / displacement."""
    t = Path(assets) / "textures"
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.6, 2.6, 2.6)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(14))
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    def img(fname, colorspace):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(t / fname), check_existing=True)
        n.image.colorspace_settings.name = colorspace
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    diff = img("wood_table_001_diff_2k.jpg", "sRGB")
    nt.links.new(diff.outputs["Color"], b.inputs["Base Color"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.80
    hsv.inputs["Value"].default_value = 0.42
    nt.links.new(diff.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
    rgh = img("wood_table_001_rough_2k.jpg", "Non-Color")
    nt.links.new(rgh.outputs["Color"], b.inputs["Roughness"])
    nor = img("wood_table_001_nor_gl_2k.jpg", "Non-Color")
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.9
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    disp = img("wood_table_001_disp_2k.jpg", "Non-Color")
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.12
    bn.inputs["Distance"].default_value = 0.002
    nt.links.new(disp.outputs["Color"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def glass_real(name="BorosilicateGlass"):
    """Clear borosilicate: IOR 1.5, transmission 1, almost no roughness + faint dirt/smear variation."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    set_in(b, "Base Color", (0.985, 0.995, 0.990, 1.0))
    set_in(b, "Transmission Weight", 1.0)
    set_in(b, "IOR", 1.5)
    set_in(b, "Roughness", 0.004)
    # smear / fingerprint roughness variation and a whisper of surface waviness
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 26.0
    nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.46
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[0].color = (0.003, 0.003, 0.003, 1)
    ramp.color_ramp.elements[1].color = (0.045, 0.045, 0.045, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Roughness"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 9.0
    nz2.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.035
    bn.inputs["Distance"].default_value = 0.0015
    nt.links.new(nz2.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def culture_material():
    """Turbid green Botryococcus suspension: green volume absorption + slight scatter + wet top coat."""
    m = bpy.data.materials.new("CultureSuspension")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.name = "Culture"
    set_in(b, "Base Color", (0.10, 0.36, 0.08, 1.0))
    set_in(b, "Roughness", 0.035)
    set_in(b, "IOR", 1.34)
    set_in(b, "Transmission Weight", 0.72)
    set_in(b, "Coat Weight", 0.35)
    set_in(b, "Coat Roughness", 0.02)
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    # volume: green absorption (dense culture) plus soft scatter for turbidity
    va = nt.nodes.new("ShaderNodeVolumeAbsorption")
    va.inputs["Color"].default_value = (0.06, 0.80, 0.12, 1.0)
    va.inputs["Density"].default_value = 46.0
    vs = nt.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Color"].default_value = (0.10, 0.42, 0.08, 1.0)
    vs.inputs["Density"].default_value = 7.0
    vs.inputs["Anisotropy"].default_value = 0.45
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(va.outputs["Volume"], add.inputs[0])
    nt.links.new(vs.outputs["Volume"], add.inputs[1])
    nt.links.new(add.outputs["Shader"], out.inputs["Volume"])
    return m


def oil_material():
    return principled("GoldenOil", (0.93, 0.63, 0.10, 1), rough=0.012, metal=0.0,
                      **{"Transmission Weight": 0.96, "IOR": 1.47, "Coat Weight": 0.5, "Coat Roughness": 0.01,
                         "Emission Color": (1.0, 0.56, 0.10, 1), "Emission Strength": 0.04})


def cell_material(name, color=(0.10, 0.42, 0.06)):
    return principled(name, (*color, 1), rough=0.22, metal=0.0,
                      **{"Subsurface Weight": 0.35, "Subsurface Radius": (0.001, 0.003, 0.0008),
                         "Transmission Weight": 0.10, "Emission Color": (0.30, 0.80, 0.20, 1),
                         "Emission Strength": 0.18})


def make_cell_cluster(name, rng, mat):
    """Botryococcus-like colony: a few green cells held in a clear oily matrix (tiny lobed blob)."""
    bm = bmesh.new()
    lobes = []
    for _ in range(rng.randint(5, 8)):
        c = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if c.length < 1e-3:
            c = Vector((0.2, 0.1, 0.0))
        c = c.normalized() * rng.uniform(0.0, 0.00045)
        lobes.append((c, rng.uniform(0.00032, 0.00058)))
    for c, rad in lobes:
        geom = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad)
        for v in geom["verts"]:
            v.co += c
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return me


def make_sphere_mesh(name, mat, segs=12, rings=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return me


def instance(name, mesh, n):
    obs = []
    for i in range(n):
        ob = bpy.data.objects.new(f"{name}_{i}", mesh)
        link(ob)
        obs.append(ob)
    return obs


# --------------------------------------------------------------------------- build
def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    assets = Path(ctx["assets"])
    rng = random.Random(41)

    # high-quality path tracing: caustics on, more bounces, careful adaptive sampling
    cy = scene.cycles
    cy.max_bounces = 16
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 6
    cy.transmission_bounces = 14
    cy.transparent_max_bounces = 16
    cy.volume_bounces = 2
    cy.caustics_reflective = True
    cy.caustics_refractive = True
    cy.sample_clamp_indirect = 8.0
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.adaptive_min_samples = max(32, int(ctx["samples"] * 0.35))
    cy.use_denoising = True
    try:
        cy.denoising_prefilter = "ACCURATE"
        cy.denoising_quality = "HIGH"
    except Exception:
        pass
    cy.use_light_tree = True

    # ---------------------------------------------------------------- HDRI world (Poly Haven, CC0)
    w = bpy.data.worlds.new("StudioHDRI")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    wout = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.24
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(assets / "hdri" / "studio_small_08_2k.hdr"), check_existing=True)
    tcw = nt.nodes.new("ShaderNodeTexCoord")
    mapw = nt.nodes.new("ShaderNodeMapping")
    mapw.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(105))
    nt.links.new(tcw.outputs["Generated"], mapw.inputs["Vector"])
    nt.links.new(mapw.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    # ---------------------------------------------------------------- bench (real wood PBR) + wall
    wood = pbr_wood("LabBenchWood", assets)
    bench = add_plane("BenchTop", 3.4, 2.8, (0, 0.25, 0.0), wood)
    bench.cycles.is_caustics_receiver = True
    # dark painted lab wall behind, with fine plaster bump
    wall_m = noise_mat("LabWall", (0.006, 0.011, 0.010), (0.016, 0.026, 0.022), scale=2.4, rough=0.82,
                       bump=0.12, detail=6.0, bump_dist=0.02, coord="Object")
    wall = add_plane("BackWall", 7.0, 3.0, (0, 1.7, 1.3), wall_m, rot=(math.radians(90), 0, 0))
    wall.cycles.is_caustics_receiver = True
    # faint warm practical lamp far back-left and a cool one back-right for bokeh + depth
    lamp1 = emission_mat("LampWarm", (1.0, 0.62, 0.30), 5.0)
    add_cube("BackLampWarm", (0.055, 0.02, 0.22), (-0.19, 1.50, 0.52), lamp1, rot=(0, 0, 0))
    lamp2 = emission_mat("LampCool", (0.35, 0.62, 1.0), 2.5)
    add_cube("BackLampCool", (0.035, 0.02, 0.16), (0.24, 1.50, 0.66), lamp2)

    # ---------------------------------------------------------------- main flask: real glass shell
    glass = glass_real()
    outer = [(0.0, 0.0), (0.028, 0.0), (0.036, 0.0004), (0.0402, 0.0014), (0.0420, 0.0028), (0.0425, 0.0040)]
    for i in range(1, 46):
        z = 0.004 + (Z_CONE_TOP - 0.004) * i / 45
        outer.append((r_out(z), z))
    for i in range(1, 15):
        z = Z_CONE_TOP + (Z_NECK_TOP - Z_CONE_TOP) * i / 14
        outer.append((r_out(z), z))
    # rolled rim / lip and top of the opening
    outer += [(0.0170, 0.1372), (0.0181, 0.1388), (0.0187, 0.1408), (0.0185, 0.1430),
              (0.0177, 0.1450), (0.0163, 0.1460), (0.0150, 0.1460), (0.0140, 0.1444), (0.0139, 0.1412)]
    inner = []
    for i in range(0, 20):
        z = Z_NECK_TOP - (Z_NECK_TOP - 0.010) * i / 19
        inner.append((r_in(z) - 0.0012 if z > Z_CONE_TOP else r_in(z), z))
    inner += [(0.0355, 0.0086), (0.0300, 0.0072), (0.0200, 0.0063), (0.0090, 0.0058), (0.0, Z_BOT_IN)]
    flask = lathe("FlaskGlass", outer + inner, glass, segs=192)
    flask.cycles.is_caustics_caster = True

    # ---------------------------------------------------------------- culture liquid: closed volume + meniscus
    liq_prof = [(0.0, Z_BOT_IN + 0.0004)]
    for z in (0.0062, 0.0072, 0.0086, 0.011):
        liq_prof.append((r_in(z) - 0.0003, z))
    for i in range(1, 26):
        z = 0.011 + (Z_FILL - 0.011) * i / 25
        liq_prof.append((r_in(z) - 0.0003, z))
    rw = r_in(Z_FILL) - 0.0003
    men_w = 0.0048
    men_h = 0.0024
    for i in range(1, 13):
        u = i / 12
        z = Z_FILL + men_h * (u ** 2.1)
        rr = (r_in(z) - 0.0003) - men_w * (1 - u) ** 1.6
        liq_prof.append((rr, z))
    liq_prof += [(rw - men_w, Z_FILL), (rw * 0.55, Z_FILL - 0.00015), (0.0, Z_FILL - 0.0002)]
    culture = lathe("CultureLiquid", liq_prof, culture_material(), segs=192)
    culture.cycles.is_caustics_caster = True

    # ---------------------------------------------------------------- print: graduation scale + paper label
    grad_mat = image_material("EnamelPrint", assets / "flask" / "grad_print.png", alpha=True, rough=0.28, spec=0.6, coat=0.35)
    label_mat = image_material("PaperLabel", assets / "flask" / "label.png", alpha=True, rough=0.62, spec=0.25, bump=0.25)
    grad = cone_patch("GraduationPrint", 0.008, 0.096, math.radians(-55), math.radians(80), grad_mat, offset=0.00018)
    label = cone_patch("StrainLabel", 0.023, 0.051, math.radians(-103), math.radians(78), label_mat, offset=0.00030)
    for o in (grad, label):
        o.cycles.is_caustics_receiver = True

    # ---------------------------------------------------------------- visible cells (Botryococcus clusters) in the culture
    clus_mesh = make_cell_cluster("CellCluster", rng, cell_material("CellGreen"))
    cell_mesh = make_sphere_mesh("SingleCell", cell_material("CellGreenLight", (0.16, 0.50, 0.09)), segs=10, rings=6)
    n_clus = 150
    clusters = instance("Cluster", clus_mesh, n_clus)
    cmeta = []

    def in_liquid(zmax=Z_FILL - 0.004, rmargin=0.0035):
        for _ in range(50):
            z = rng.uniform(0.008, zmax)
            rmax = max(0.002, r_in(z) - rmargin)
            rr = rmax * math.sqrt(rng.random())
            return rr, z
        return 0.01, 0.02

    for ob in clusters:
        rr, z = in_liquid()
        a = rng.uniform(0, 2 * math.pi)
        ob.location = (rr * math.cos(a), rr * math.sin(a), z)
        s = rng.uniform(0.85, 1.45)
        ob.scale = (s, s, s)
        ob.rotation_euler = (rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))
        cmeta.append(dict(base=Vector(ob.location), ph=rng.uniform(0, 6.28), sp=rng.uniform(0.15, 0.5),
                          amp=rng.uniform(0.0006, 0.0018), rs=rng.uniform(-0.25, 0.25)))
    n_cells = 380
    cells = instance("Cell", cell_mesh, n_cells)
    smeta = []
    for ob in cells:
        rr, z = in_liquid()
        a = rng.uniform(0, 2 * math.pi)
        ob.location = (rr * math.cos(a), rr * math.sin(a), z)
        s = rng.uniform(0.00035, 0.00072)
        ob.scale = (s, s, s)
        smeta.append(dict(base=Vector(ob.location), ph=rng.uniform(0, 6.28), sp=rng.uniform(0.2, 0.7),
                          amp=rng.uniform(0.0004, 0.0012)))

    # ---------------------------------------------------------------- oil droplets + growing sheen
    oil = oil_material()
    drop_mesh = make_sphere_mesh("OilDropMesh", oil, segs=24, rings=14)
    drops = instance("OilDrop", drop_mesh, 14)
    dmeta = []
    for ob in drops:
        rr, z = in_liquid(zmax=0.045)
        dmeta.append(dict(ob=ob, a=rng.uniform(0, 6.28), rr=min(rr, 0.024), r0=rng.uniform(0.0007, 0.0020),
                          t0=rng.uniform(0.0, 4.4), dur=rng.uniform(2.6, 4.2), wob=rng.uniform(0, 6.28),
                          z0=rng.uniform(0.008, 0.028)))
    hero = bpy.data.objects.new("HeroOil", drop_mesh)
    link(hero)
    # sheen lens on the surface (flattened golden disc that grows)
    sheen_prof = [(0.0, 0.0000), (0.35, 0.00002), (0.7, 0.0002), (0.93, 0.00075), (1.0, 0.0000), (0.93, -0.0004), (0.5, -0.00055), (0.0, -0.0006)]
    sheen = lathe("OilSheen", sheen_prof, oil, segs=96)

    # ---------------------------------------------------------------- a few rising bubbles
    bub_m = principled("AirBubble", (0.85, 0.97, 0.9, 1), rough=0.004, metal=0.0,
                       **{"Transmission Weight": 1.0, "IOR": 1.0, "Coat Weight": 0.9, "Coat Roughness": 0.01})
    bub_mesh = make_sphere_mesh("BubbleMesh", bub_m, segs=16, rings=10)
    bubbles = instance("Bubble", bub_mesh, 22)
    bmeta = []
    for ob in bubbles:
        rr, z = in_liquid(zmax=0.046)
        bmeta.append(dict(ob=ob, a=rng.uniform(0, 6.28), rr=min(rr, 0.022), ph=rng.uniform(0, 1),
                          size=rng.uniform(0.0005, 0.0015), wob=rng.uniform(0, 6.28), sp=rng.uniform(0.05, 0.10)))

    # ---------------------------------------------------------------- condensation on the glass above the liquid line
    cond_m = principled("Condensate", (0.96, 1.0, 0.98, 1), rough=0.004, metal=0.0,
                        **{"Transmission Weight": 1.0, "IOR": 1.33, "Coat Weight": 0.6, "Coat Roughness": 0.01})
    drop_water_mesh = make_sphere_mesh("WaterBeadMesh", cond_m, segs=12, rings=8)
    n_beads = 400
    beads = instance("Bead", drop_water_mesh, n_beads)
    bead_meta = []
    for ob in beads:
        # dense mist just above the meniscus, thinning up the cone and neck
        u = rng.random() ** 2.8
        z = Z_FILL + 0.002 + u * 0.070
        if z < 0.11:
            rr = r_in(z) - 0.0002
        else:
            rr = r_in(min(z, Z_NECK_TOP)) - 0.0002
        a = rng.uniform(0, 2 * math.pi)
        s = rng.uniform(0.00016, 0.00058) * (1.0 - 0.30 * u)
        n = Vector((math.cos(a), math.sin(a), 0.18 if z < Z_CONE_TOP else 0.0)).normalized()
        ob.location = Vector((rr * math.cos(a), rr * math.sin(a), z)) - n * s * 0.45
        ob.scale = (s, s, s)
        ob.rotation_euler = (0, 0, a)
        bead_meta.append(dict(ob=ob, base=ob.location.copy(), ph=rng.uniform(0, 6.28), slide=rng.random() < 0.08,
                              sp=rng.uniform(0.002, 0.006), s=s))

    # ---------------------------------------------------------------- lab props
    # 1) petri dishes with green agar and colonies (left back)
    petri_glass = glass_real("PetriGlass")
    agar_m = principled("Agar", (0.20, 0.30, 0.10, 1), rough=0.22, **{"Subsurface Weight": 0.6,
                         "Subsurface Radius": (0.004, 0.012, 0.004), "Transmission Weight": 0.2})
    colony_m = cell_material("AgarColonies", (0.09, 0.36, 0.05))
    for (px, py, pz, rot) in [(-0.088, 0.150, 0.0, 0.2), (-0.062, 0.196, 0.0, 1.1)]:
        base = add_cyl(f"PetriBase{px}", 0.047, 0.010, (px, py, pz + 0.005), petri_glass, verts=64)
        add_cyl(f"PetriAgar{px}", 0.0435, 0.0042, (px, py, pz + 0.0105), agar_m, verts=64)
        # lid (slightly larger, sitting on the rim)
        add_cyl(f"PetriLid{px}", 0.050, 0.0115, (px, py, pz + 0.0155), petri_glass, verts=64)
        add_cyl(f"PetriLidTop{px}", 0.0495, 0.0012, (px, py, pz + 0.0215), petri_glass, verts=64)
        for _ in range(26):
            ra = rng.uniform(0, 2 * math.pi)
            rd = 0.036 * math.sqrt(rng.random())
            add_sphere(f"PetriCol{px}", rng.uniform(0.0008, 0.0020),
                       (px + rd * math.cos(ra), py + rd * math.sin(ra), pz + 0.0128), colony_m, segs=10, rings=6)

    # 2) test tube rack with four tubes (right back), brushed steel rack
    steel = principled("BrushedSteel", (0.62, 0.63, 0.64, 1), rough=0.28, metal=1.0)
    rx, ry = 0.083, 0.222
    add_cube("RackBase", (0.165, 0.052, 0.007), (rx, ry, 0.0035), steel, bevel=0.0015)
    add_cube("RackTop", (0.165, 0.052, 0.005), (rx, ry, 0.070), steel, bevel=0.0015)
    add_cube("RackSideL", (0.006, 0.052, 0.066), (rx - 0.0795, ry, 0.038), steel, bevel=0.0015)
    add_cube("RackSideR", (0.006, 0.052, 0.066), (rx + 0.0795, ry, 0.038), steel, bevel=0.0015)
    tube_glass = glass_real("TubeGlass")
    tube_prof = [(0.0, 0.0), (0.0065, 0.0006), (0.0085, 0.0025), (0.0092, 0.006), (0.0092, 0.105),
                 (0.0092, 0.1055), (0.0078, 0.1055), (0.0078, 0.007), (0.0068, 0.0033), (0.0, 0.0028)]
    liq_cols = [(0.05, 0.30, 0.07), (0.10, 0.38, 0.08), (0.42, 0.24, 0.06), (0.06, 0.34, 0.08)]
    for ti, dx in enumerate((-0.054, -0.018, 0.018, 0.054)):
        tx, ty = rx + dx, ry
        tz = 0.052
        lathe(f"Tube{ti}", [(r_, z_) for (r_, z_) in tube_prof], tube_glass, segs=48).location = (tx, ty, tz)
        hgt = (0.074, 0.060, 0.050, 0.080)[ti]
        liq = principled(f"TubeLiquid{ti}", (*liq_cols[ti], 1), rough=0.05,
                         **{"Transmission Weight": 0.75, "IOR": 1.34, "Emission Color": (*liq_cols[ti], 1),
                            "Emission Strength": 0.06})
        add_cyl(f"TubeLiquidMesh{ti}", 0.0076, hgt, (tx, ty, tz + 0.004 + hgt / 2), liq, verts=40)

    # 3) amber reagent bottle back right
    amb_m = principled("AmberGlass", (0.42, 0.16, 0.03, 1), rough=0.04, **{"Transmission Weight": 0.92,
                        "IOR": 1.46, "Coat Weight": 0.4, "Coat Roughness": 0.02})
    bx, by = 0.118, 0.375
    add_cyl("BottleBody", 0.040, 0.125, (bx, by, 0.0625), amb_m, verts=64)
    add_cyl("BottleShoulder", 0.040, 0.020, (bx, by, 0.135), amb_m, verts=64, radius2=0.016)
    add_cyl("BottleNeck", 0.016, 0.022, (bx, by, 0.156), amb_m, verts=48, end_fill="NOTHING")
    add_cyl("BottleCap", 0.0185, 0.018, (bx, by, 0.172), principled("CapBlack", (0.02, 0.02, 0.022, 1), rough=0.42), verts=48, bevel=0.0015)
    add_cyl("BottleLabel", 0.0405, 0.055, (bx, by, 0.070), principled("BottleLabelPaper", (0.80, 0.78, 0.70, 1), rough=0.7), verts=64, end_fill="NOTHING")

    # 4) micropipette lying on the bench (right front)
    pip_blue = principled("PipetteBlue", (0.05, 0.18, 0.36, 1), rough=0.32, metal=0.0,
                          **{"Coat Weight": 0.25, "Coat Roughness": 0.15})
    pip_grey = principled("PipetteGrey", (0.42, 0.44, 0.46, 1), rough=0.38)
    px0, py0, pz0 = 0.108, 0.008, 0.0105
    ang = math.radians(-22)
    def rot_xy(x, y):
        return (px0 + x * math.cos(ang) - y * math.sin(ang), py0 + x * math.sin(ang) + y * math.cos(ang))
    # body along local X
    b = add_cyl("PipetteBody", 0.0092, 0.105, (0, 0, 0), pip_blue, verts=40, rot=(0, math.radians(90), ang), bevel=0.001)
    b.location = (*rot_xy(0.0, 0.0), pz0)
    t = add_cyl("PipetteTip", 0.0045, 0.060, (0, 0, 0), pip_grey, verts=32, rot=(0, math.radians(90), ang), radius2=0.0008)
    t.location = (*rot_xy(0.080, 0.0), pz0)
    p = add_cyl("PipettePlunger", 0.0055, 0.022, (0, 0, 0), pip_grey, verts=32, rot=(0, math.radians(90), ang))
    p.location = (*rot_xy(-0.062, 0.0), pz0)
    cap = add_sphere("PipetteButton", 0.0085, (*rot_xy(-0.078, 0.0), pz0), pip_blue, segs=20, rings=12)

    # 5) glass stirring rod + marker on the left
    add_cyl("StirRod", 0.0028, 0.19, (-0.105, 0.075, 0.0028), glass_real("RodGlass"), verts=24, rot=(math.radians(90), 0, math.radians(72)))
    add_cyl("MarkerBody", 0.0062, 0.115, (-0.092, 0.028, 0.0062), principled("MarkerBlack", (0.03, 0.035, 0.04, 1), rough=0.35), verts=32, rot=(math.radians(90), 0, math.radians(62)))
    add_cyl("MarkerCap", 0.0068, 0.032, (-0.068, 0.010, 0.0068), principled("MarkerCapBlue", (0.06, 0.12, 0.30, 1), rough=0.3), verts=32, rot=(math.radians(90), 0, math.radians(62)))

    # ---------------------------------------------------------------- lights
    key = add_area("KeyWarm", (-0.62, -0.44, 0.46), (0, 0, 0.075), 23.0, (1.0, 0.78, 0.56), size=0.42, size_y=0.62)
    key.cycles.is_caustics_light = True
    rim = add_area("RimCool", (0.40, 0.34, 0.30), (0, 0, 0.085), 28.0, (0.50, 0.72, 1.0), size=0.20, size_y=0.48)
    rim.cycles.is_caustics_light = True
    back = add_spot("BackGlint", (0.16, 0.62, 0.40), (0.0, 0.0, 0.058), 60.0, (1.0, 0.68, 0.38), size_deg=34, blend=0.5, radius=0.03)
    back.cycles.is_caustics_light = True
    fill = add_area("FrontFill", (0.25, -0.72, 0.16), (0, 0, 0.08), 3.2, (0.82, 0.88, 1.0), size=0.5)
    fill.cycles.is_caustics_light = False
    # low soft underlight to bring out the cells and the meniscus in the culture
    add_point("CultureKick", (0.0, -0.16, 0.028), 0.45, (0.65, 1.0, 0.55), radius=0.06)

    cam = make_camera(scene, lens=95.0, fstop=18.0, focus=0.55)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36.0
    cam.data.dof.aperture_blades = 9
    cam.data.dof.aperture_rotation = math.radians(12)
    # good distance for the small format
    scene.cycles.film_filter_width = 1.35

    # ---------------------------------------------------------------- animation
    def update(f, t):
        u = clamp((f - 1) / (SHOTS["flask"] - 1))
        su = smooth(u)
        # cells drift gently (Brownian-ish)
        for ob, m in zip(clusters, cmeta):
            b = m["base"]
            dx = m["amp"] * math.sin(t * m["sp"] + m["ph"])
            dy = m["amp"] * math.cos(t * m["sp"] * 0.83 + m["ph"] * 1.7)
            dz = m["amp"] * 0.6 * math.sin(t * m["sp"] * 0.61 + m["ph"] * 0.6)
            ob.location = (b.x + dx, b.y + dy, b.z + dz)
            ob.rotation_euler[2] += 0.0  # keep orientation deterministic
        for ob, m in zip(cells, smeta):
            b = m["base"]
            ob.location = (b.x + m["amp"] * math.sin(t * m["sp"] + m["ph"]),
                           b.y + m["amp"] * math.cos(t * m["sp"] * 0.9 + m["ph"] * 1.3),
                           b.z + m["amp"] * 0.7 * math.sin(t * m["sp"] * 0.7 + m["ph"]))

        # oil droplets: nucleate low in the culture, swell slowly, rise and pop into the sheen
        for m in dmeta:
            ob = m["ob"]
            ph = (t - m["t0"]) / m["dur"]
            if ph < 0:
                pos = (0.0, 0.0, 0.001)
                s = 0.00001
            elif ph > 1:
                # droplet has joined the surface sheen: hide it inside the sheen lens
                pos = (0.002, -0.002, Z_FILL + 0.0002)
                s = 0.00002
            else:
                e = smooth(ph)
                z = lerp(m["z0"], Z_FILL - 0.0016, e)
                rmax = max(0.004, r_in(z) - 0.006)
                rr = min(m["rr"] + 0.002 * math.sin(t * 0.8 + m["wob"]), rmax)
                a = m["a"] + t * 0.20
                pos = (rr * math.cos(a), rr * math.sin(a), z)
                s = m["r0"] * (0.4 + 0.6 * smooth(ph * 2.4)) * (1.0 + 0.05 * math.sin(t * 5.0 + m["wob"]))
            ob.location = pos
            ob.scale = (max(1e-5, s), max(1e-5, s), max(1e-5, s * 1.06))

        # hero droplet: starts near the bottom, swells, climbs the centre and flattens into the sheen
        hp = clamp((t - 0.5) / 5.6)
        hz = lerp(0.012, Z_FILL - 0.0032, smooth(hp))
        hr = 0.0014 + 0.0044 * smooth(clamp(hp * 1.25)) * (1.0 - 0.45 * smooth(clamp((hp - 0.82) * 5)))
        hero.location = (0.008 + 0.0045 * math.sin(t * 0.8), -0.004 + 0.004 * math.cos(t * 0.6), hz)
        hero.scale = (hr, hr, hr * (1.05 + 0.10 * math.sin(t * 1.6) * (1 - hp) + 1.1 * smooth(clamp((hp - 0.84) * 6))))

        # sheen lens grows from the middle of the surface
        sp = smooth(clamp((t - 1.6) / 5.2))
        sr = 0.0155 * (0.04 + 0.96 * sp)
        sheen.location = (0.002 + 0.0015 * math.sin(t * 0.7), -0.002, Z_FILL + 0.0004 + 0.00025 * math.sin(t * 1.9))
        sheen.scale = (sr, sr, 1.0)

        # bubbles: rise, wobble, shrink away just under the surface
        for m in bmeta:
            ob = m["ob"]
            q = (m["ph"] + t * m["sp"] * 1.5) % 1.0
            z = 0.010 + q * (Z_FILL - 0.016)
            rmax = max(0.003, r_in(z) - 0.006)
            rr = min(m["rr"] * (1.0 - 0.25 * q), rmax)
            a = m["a"] + 0.5 * math.sin(t * 2.2 + m["wob"]) + t * 0.3
            s = m["size"] * (0.55 + 0.45 * math.sin(q * math.pi)) * (1.0 - smooth(clamp((q - 0.9) * 10)))
            ob.location = (rr * math.cos(a), rr * math.sin(a), z)
            ob.scale = (max(1e-5, s), max(1e-5, s), max(1e-5, s))

        # condensation: shimmer; a few beads slide down and reset
        for m in bead_meta:
            ob = m["ob"]
            z = m["base"].z
            if m["slide"]:
                z = m["base"].z - ((t * m["sp"]) % 0.028)
                if z < Z_FILL + 0.0035:
                    z = m["base"].z
            wob = 0.00012 * math.sin(t * 1.4 + m["ph"])
            ob.location = (m["base"].x + wob, m["base"].y + wob * 0.6, z)

        # camera: slow push-in with a slight arc; focus on the front of the flask (label + hero line)
        loc = catmull([(0.165, -0.610, 0.118), (0.140, -0.575, 0.110), (0.112, -0.535, 0.101),
                       (0.088, -0.500, 0.094)], su)
        tgt = catmull([(0.000, 0.0, 0.079), (0.000, 0.0, 0.077), (0.002, 0.0, 0.075),
                       (0.004, 0.0, 0.073)], su)
        focus = Vector((0.004, -0.020, 0.060))
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(92, 98, su), fstop=18.0,
                   roll=0.010 * math.sin(su * math.pi * 1.2))

    update(1, 0.0)
    scene.frame_set(1)
    log("flask v2 built")
    return update
