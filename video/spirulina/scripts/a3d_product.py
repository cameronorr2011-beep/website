"""Animated 3D shot `product`: illustrative jar, extruded 3D wordmark and helix.

54.10-63.40 s, 279 f. Dark teaser: the jar turns slowly on a cream stone pedestal,
only rim light on the glass. At 56.60 s (FINAL_T) the studio lights snap on, the
jade helix rises behind the jar and the extruded SPIRULINA wordmark pops in. The
camera pulls back and arcs while the jar spins two full turns and settles with the
label facing the lens. Cycles + DoF + glossy mirror floor.
"""
from __future__ import annotations

import math
import random

import bpy
from a3d_common import *

ROOT = Path(__file__).resolve().parents[1]
FONT_ANTON = ROOT / "fonts" / "Anton-Regular.ttf"
LABEL = ROOT / "assets" / "jar_label.png"
FINAL_T = 56.60
FINAL_LOCAL = FINAL_T - 54.10      # 2.50 s


def curved_label(name, radius, z0, z1, a0, a1, mat, u0, u1, nseg=44, parent=None):
    """Cylindrical label patch with U mapped across the arc, facing outward."""
    verts, uvs, faces = [], [], []
    for i in range(nseg + 1):
        s = i / nseg
        a = lerp(a0, a1, s)
        x, y = radius * math.cos(a), radius * math.sin(a)
        u = lerp(u0, u1, s)
        verts.append((x, y, z0)); uvs.append((u, 0.0))
        verts.append((x, y, z1)); uvs.append((u, 1.0))
    for i in range(nseg):
        b = i * 2
        faces.append((b, b + 2, b + 3, b + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    uv = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(mat)
    ob = bpy.data.objects.new(name, mesh)
    link(ob, parent=parent)
    return ob


def image_label_mat(name, img_path):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path))
    tex.interpolation = "Cubic"
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    set_in(b, "Roughness", 0.46)
    set_in(b, "Coat Weight", 0.35)
    set_in(b, "Coat Roughness", 0.08)
    set_in(b, "Specular IOR Level", 0.55)
    return m


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.90, strength=0.42, size=8)
    scene.view_settings.exposure = -0.25
    make_world(scene, color=(0.0010, 0.005, 0.004), strength=0.20)

    # studio backdrop + mirror floor
    back_m = radial_emission_mat("ProdBackdrop", (0.020, 0.130, 0.068), (0.0008, 0.003, 0.0022),
                                 strength=0.85, cx=0.5, cy=0.50, radius=0.44)
    add_plane("Backdrop", 34, 34, (0, 8.0, 2.8), back_m, rot=(math.radians(90), 0, 0))
    floor = principled("ProdFloor", (0.0035, 0.014, 0.010, 1), rough=0.055, metal=0.72,
                       **{"Coat Weight": 0.9, "Coat Roughness": 0.03})
    add_plane("Floor", 60, 60, (0, 0, 0.0), floor)
    # soft radial light pool on the floor
    pool = add_plane("FloorGlow", 30, 30, (0, 2.0, 0.002),
                     radial_emission_mat("FloorPool", (0.012, 0.060, 0.038), (0.0, 0.0, 0.0),
                                         strength=0.55, cx=0.5, cy=0.52, radius=0.30, aspect=0.65))

    # materials
    stone = noise_mat("PedestalCream", (0.52, 0.44, 0.32), (0.86, 0.76, 0.60), scale=3.2, rough=0.46, bump=0.10,
                      detail=6.0, coat=0.35, bump_dist=0.015)
    stone_dark = noise_mat("PedestalSide", (0.30, 0.25, 0.18), (0.58, 0.49, 0.36), scale=3.0, rough=0.42, bump=0.08,
                           detail=5.0, coat=0.4, bump_dist=0.012)
    gold = principled("Gold", (0.86, 0.62, 0.24, 1), rough=0.20, metal=1.0,
                      **{"Coat Weight": 0.35, "Coat Roughness": 0.08})
    gold_soft = principled("GoldSatin", (0.80, 0.58, 0.24, 1), rough=0.32, metal=1.0,
                           **{"Coat Weight": 0.25, "Coat Roughness": 0.12})
    glass = principled("JarGlass", (0.88, 0.99, 0.92, 1), rough=0.012, metal=0.0,
                       **{"Transmission Weight": 1.0, "IOR": 1.46, "Coat Weight": 0.6, "Coat Roughness": 0.015})
    powder_m = noise_mat("JarPowder", (0.0012, 0.016, 0.0040), (0.007, 0.105, 0.024), scale=9.0, rough=0.90,
                         bump=0.65, detail=8.0, emission=(0.003, 0.035, 0.009), emission_strength=0.14,
                         bump_dist=0.02)
    jade = principled("HeroJade", (0.006, 0.22, 0.078, 1), rough=0.13, metal=0.0,
                      **{"Coat Weight": 1.0, "Coat Roughness": 0.020, "Sheen Weight": 0.45,
                         "Emission Color": (0.010, 0.24, 0.080, 1), "Emission Strength": 0.55,
                         "Specular IOR Level": 0.85})
    jade_gold = principled("HeroGold", (0.85, 0.60, 0.24, 1), rough=0.16, metal=1.0,
                           **{"Coat Weight": 0.4, "Coat Roughness": 0.05,
                              "Emission Color": (0.85, 0.58, 0.22, 1), "Emission Strength": 0.30})
    word_m = principled("Wordmark", (0.93, 0.86, 0.69, 1), rough=0.20, metal=0.55,
                        **{"Coat Weight": 0.6, "Coat Roughness": 0.04,
                           "Emission Color": (0.95, 0.80, 0.50, 1), "Emission Strength": 0.16})
    bar_m = principled("WordBar", (0.90, 0.66, 0.28, 1), rough=0.16, metal=1.0,
                       **{"Coat Weight": 0.4, "Coat Roughness": 0.05,
                          "Emission Color": (0.90, 0.62, 0.24, 1), "Emission Strength": 0.35})
    label_m = image_label_mat("JarLabel", LABEL)
    mote_l = emission_mat("MoteLime", (0.55, 1.0, 0.42), 6.5)
    mote_g = emission_mat("MoteGold", (1.0, 0.74, 0.32), 6.0)
    land_m = principled("LidInner", (0.012, 0.03, 0.022, 1), rough=0.5, metal=0.2)

    # pedestal (static)
    add_cyl("PedestalLower", 1.46, 0.11, (0, 0, 0.055), stone_dark, verts=96, bevel=0.025)
    add_cyl("PedestalTop", 1.32, 0.13, (0, 0, 0.165), stone, verts=96, bevel=0.035)
    add_torus("PedGoldRing", 1.31, 0.022, (0, 0, 0.232), gold, major_segs=96, minor_segs=8)
    add_torus("PedFloorRing", 1.50, 0.018, (0, 0, 0.016), gold_soft, major_segs=96, minor_segs=8)

    # rotating turntable + jar assembly
    jar = empty("JarGroup", (0, 0, 0))
    add_cyl("Turntable", 1.02, 0.050, (0, 0, 0.250), gold_soft, verts=96, bevel=0.015, parent=jar)
    add_torus("TurntableRing", 1.00, 0.020, (0, 0, 0.278), gold, major_segs=96, minor_segs=8, parent=jar)
    bz = 0.275                      # jar base plane
    body_r, body_h = 0.78, 1.36
    body_c = bz + body_h / 2        # 0.955
    shell = add_cyl("JarBody", body_r, body_h, (0, 0, body_c), glass, verts=96, end_fill="NGON", parent=jar)
    so = shell.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.022; so.offset = 0.0
    shoulder = add_cyl("JarShoulder", 0.55, 0.34, (0, 0, bz + body_h + 0.16), glass, verts=96,
                       radius2=body_r, end_fill="NGON", parent=jar)
    so2 = shoulder.modifiers.new("Solid", "SOLIDIFY"); so2.thickness = 0.022; so2.offset = 0.0
    add_cyl("JarNeck", 0.55, 0.16, (0, 0, bz + body_h + 0.40), glass, verts=64, end_fill="NGON", parent=jar)
    # powder fill inside the glass
    add_cyl("JarPowder", 0.725, 1.13, (0, 0, bz + 0.07 + 0.565), powder_m, verts=72, end_fill="NGON", parent=jar)
    add_sphere("JarPowderTop", 0.725, (0, 0, bz + 0.07 + 1.13), powder_m, scale=(1.0, 1.0, 0.26), segs=72, rings=24,
               parent=jar)
    # glass base and label panels
    add_torus("JarBaseRing", 0.79, 0.035, (0, 0, bz + 0.02), glass, major_segs=96, minor_segs=10, parent=jar)
    lz0, lz1, lr = 0.52, 1.46, 0.802
    curved_label("LabelFront", lr, lz0, lz1, -math.radians(90 + 80), -math.radians(90 - 80), label_m, 0.0, 0.5,
                 nseg=56, parent=jar)
    curved_label("LabelBack", lr, lz0, lz1, math.radians(90 - 56), math.radians(90 + 56), label_m, 0.5, 1.0,
                 nseg=44, parent=jar)
    # thin gold trim above and below the labels
    for zz in (lz0 - 0.015, lz1 + 0.015):
        add_torus(f"JarTrim{zz:.2f}", 0.806, 0.010, (0, 0, zz), gold, major_segs=96, minor_segs=6, parent=jar)
    # gold screw lid
    lid_z = bz + body_h + 0.40 + 0.16
    add_cyl("LidBand", 0.61, 0.10, (0, 0, lid_z), gold, verts=96, bevel=0.02, parent=jar)
    add_cyl("Lid", 0.625, 0.30, (0, 0, lid_z + 0.16), gold_soft, verts=96, bevel=0.035, parent=jar)
    for k in range(44):
        a = 2 * math.pi * k / 44
        add_cube(f"LidRib{k}", (0.024, 0.036, 0.20), (0.626 * math.cos(a), 0.626 * math.sin(a), lid_z + 0.16),
                 gold, rot=(0, 0, a), bevel=0.008, parent=jar)
    add_torus("LidTopRing", 0.60, 0.026, (0, 0, lid_z + 0.315), gold, major_segs=96, minor_segs=8, parent=jar)
    add_sphere("LidDome", 0.58, (0, 0, lid_z + 0.315), gold_soft, scale=(1, 1, 0.14), segs=64, rings=20, parent=jar)
    lid_top = lid_z + 0.40

    # giant twin helix behind the jar
    helix_grp = empty("HelixGroup", (0, 1.05, 2.35), rot=(0, 0, 0))
    h1 = add_helix("HeroHelix", (0, 0, 0), 0.66, 4.10, 3.15, 0.048, jade, phase=0.0, taper=0.72, wobble=0.02,
                   n=220, parent=helix_grp, bevel_res=4)
    h2 = add_helix("HeroHelixB", (0, 0, 0), 0.66, 4.10, 3.15, 0.022, jade_gold, phase=math.pi * 0.5, taper=0.72,
                   wobble=0.02, n=220, parent=helix_grp, bevel_res=3)

    # extruded 3D wordmark + gold underline
    word = text_mesh("Wordmark3D", "SPIRULINA", FONT_ANTON, width=2.52, size=1.0, extrude=0.14, bevel=0.022,
                     mat=word_m, loc=(0.0, 0.18, 3.66))
    word_base = word.scale.copy()
    bar = add_cube("WordBar", (2.52, 0.06, 0.030), (0.0, 0.18, 3.235), bar_m, bevel=0.012)
    bar.scale = (0.001, 1, 1)
    # small 3D subtitle over the wordmark
    sub3d = text_mesh("WordSub", "DIETARY SUPPLEMENT", FONT_ANTON, width=0.86, size=1.0, extrude=0.030, bevel=0.006,
                      mat=bar_m, loc=(0.0, 0.14, 4.16))
    sub_base = sub3d.scale.copy()

    # floating motes (lime + gold) and bokeh
    nm = 84
    motes = Cloud("Motes", nm, mote_l, seed=7, subdiv=1, kind="ico")
    gm = ico_mesh("MoteGoldMesh", mote_g, 1)
    mdata = []
    mr = random.Random(41)
    for i in range(nm):
        if i % 3 == 0:
            motes.objs[i].data = gm
        motes.objs[i].visible_shadow = False
        mdata.append(dict(r=mr.uniform(1.25, 2.65), a=mr.uniform(0, 6.28), z=mr.uniform(0.35, 4.15),
                          w=mr.uniform(0.14, 0.42) * mr.choice((-1, 1)), ph=mr.uniform(0, 6.28),
                          size=mr.uniform(0.007, 0.020), bob=mr.uniform(0.05, 0.20), bs=mr.uniform(0.5, 1.3)))
    bokeh = Cloud("Bokeh", 12, mote_g, seed=17, subdiv=2, kind="ico")
    kdata = []
    for i in range(12):
        bokeh.objs[i].visible_shadow = False
        kdata.append((mr.uniform(-2.0, 2.0), mr.uniform(2.4, 6.0), mr.uniform(0.6, 4.2), mr.uniform(0.025, 0.060),
                      mr.uniform(0, 6.28)))

    # lighting rig
    key = add_area("Key", (2.9, -4.6, 4.6), (0.0, 0.0, 1.9), 520.0, (1.0, 0.86, 0.68), size=2.8)
    fill = add_area("Fill", (-3.2, -3.8, 2.8), (0.0, 0.0, 1.8), 260.0, (0.70, 0.88, 1.0), size=3.0)
    rim = add_area("RimLime", (2.4, 3.2, 3.6), (0.0, 0.2, 2.2), 900.0, (0.42, 1.0, 0.38), size=2.0)
    kick = add_area("GoldKick", (-3.3, 2.0, 1.7), (0.0, 0.0, 1.5), 650.0, (1.0, 0.63, 0.27), size=1.5)
    top = add_spot("TopSpot", (0.4, -1.6, 6.4), (0.0, 0.1, 1.8), 700.0, (1.0, 0.94, 0.84), size_deg=40, blend=0.65,
                   radius=0.6)
    wordspot = add_spot("WordSpot", (0.0, -2.4, 5.4), (0.0, 0.18, 3.65), 420.0, (1.0, 0.86, 0.62), size_deg=36,
                        blend=0.6, radius=0.4)
    lowfill = add_area("LowFill", (0.0, -3.8, 0.35), (0.0, 0.0, 1.2), 120.0, (0.95, 0.80, 0.58), size=2.6)

    cam = make_camera(scene, lens=58, fstop=2.1, focus=2.6)
    cam.data.dof.aperture_blades = 7
    scene.frame_start, scene.frame_end = 1, SHOTS["product"]

    def cam_pre(t):
        s = smooth(clamp(t / FINAL_LOCAL))
        loc = vlerp((1.42, -4.70, 2.52), (1.02, -4.90, 2.40), s)
        tgt = vlerp((0.0, 0.0, 1.90), (0.0, 0.0, 1.86), s)
        return loc, tgt

    def cam_post(e):
        loc = catmull([(1.02, -4.90, 2.40), (1.18, -5.45, 2.62), (0.62, -6.20, 2.60),
                       (-0.42, -6.95, 2.44), (-0.30, -7.00, 2.37)], e)
        tgt = catmull([(0.0, 0.0, 1.86), (0.0, 0.0, 1.94), (0.0, 0.0, 2.00),
                       (0.0, 0.0, 2.02), (0.0, 0.0, 1.99)], e)
        return loc, tgt

    T_JOIN = FINAL_LOCAL + 2.80  # scene frame 161: fast pull-back ends exactly on the slow path's value

    def update(f, t):
        # blend pre / post camera
        b = smooth(clamp((t - (FINAL_LOCAL - 0.06)) / 0.20))
        pl, pt = cam_pre(t)
        if t < T_JOIN:
            # fast pull-back: final framing (e = 0.5084, the slow path's value at T_JOIN) reached 1.2 s after the hit
            p = 0.7703 * smooth(clamp((t - FINAL_LOCAL) / 1.20))
            d = 0.0
            rk = smooth(clamp((t - (FINAL_LOCAL + 0.35)) / 0.95))
        else:
            p = smooth(clamp((t - FINAL_LOCAL) / 4.15))
            d = smooth(clamp((t - (FINAL_LOCAL + 4.15)) / 2.60))
            rk = smooth(clamp((t - (FINAL_LOCAL + 0.5)) / 1.9))
        e = 0.66 * p + 0.34 * d
        ql, qt = cam_post(e)
        loc = vlerp(pl, ql, b) if b > 0 else pl
        tgt = vlerp(pt, qt, b) if b > 0 else pt
        # rack focus: during the pull-back, shift from glass front to jar/label, then hold
        focus = vlerp((0.0, -0.82, 1.85), (0.0, 0.0, 2.35), rk)
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(48, 46, b * (0.75 + 0.25 * p)),
                   fstop=lerp(2.0, 4.2, b * (0.7 + 0.3 * p)), roll=0.020 * math.sin(math.pi * e * 1.3) * b)
        # camera tension bursts at the final hit
        hit = math.exp(-max(0.0, t - FINAL_LOCAL) * 4.5) if t >= FINAL_LOCAL else 0.0
        cam.location.x += 0.030 * hit * math.sin(t * 44.0)
        cam.location.z += 0.022 * hit * math.cos(t * 37.0)

        # light state: dark teaser -> snap on at FINAL
        ramp = smooth(clamp((t - FINAL_LOCAL) / 0.22))
        teaser = 0.018 + 0.035 * smooth(clamp(t / FINAL_LOCAL))
        lm = teaser + (1.0 - teaser) * ramp
        flare = 1.0 + 0.55 * hit
        key.data.energy = 520.0 * lm * flare
        fill.data.energy = 260.0 * (teaser * 0.8 + (1.0 - teaser * 0.8) * ramp) * flare
        rim.data.energy = 900.0 * (0.075 + (0.925) * ramp) * (1.0 + 0.45 * hit)
        kick.data.energy = 650.0 * (0.085 + 0.915 * ramp) * (1.0 + 0.35 * hit)
        top.data.energy = 700.0 * lm * flare
        lowfill.data.energy = 120.0 * (0.15 + 0.85 * ramp) * flare
        wordspot.data.energy = 420.0 * ramp * (1.0 + 0.6 * hit)
        set_emission(jade, strength=0.42 + 0.55 * ramp + 0.5 * hit)
        set_emission(word_m, strength=0.05 + 0.22 * ramp + 0.30 * hit)
        set_emission(bar_m, strength=0.10 + 0.35 * ramp + 0.35 * hit)
        for n in back_m.node_tree.nodes:
            if n.type == "EMISSION":
                n.inputs["Strength"].default_value = 0.85 * (0.16 + 0.84 * ramp)
        for n in pool.data.materials[0].node_tree.nodes:
            if n.type == "EMISSION":
                n.inputs["Strength"].default_value = 0.55 * (0.10 + 0.90 * ramp)

        # wordmark pop / rise / settle
        wp = clamp((t - (FINAL_LOCAL + 0.05)) / 0.62)
        if wp <= 0:
            word.scale = (0.001, 0.001, 0.001)
            bar.scale = (0.001, 1, 1)
            sub3d.scale = (0.001, 0.001, 0.001)
        else:
            wps = smooth(wp)
            sc = (0.55 + 0.45 * wps) * (1.0 + 0.085 * math.sin(wps * math.pi) + 0.020 * math.sin(t * 3.4) * wps)
            word.scale = (word_base.x * sc, word_base.y * sc, word_base.z * sc)
            word.location.z = 3.66 + 0.42 * (1.0 - wps) + 0.012 * math.sin(t * 1.7)
            bs = smooth(clamp((wp - 0.25) / 0.6))
            bar.scale = (max(0.001, bs), 1, 1)
            ss = smooth(clamp((wp - 0.35) / 0.55))
            sub3d.scale = (sub_base.x * max(0.001, ss), sub_base.y * max(0.001, ss), sub_base.z * max(0.001, ss))
            sub3d.location.z = 4.16 + 0.10 * (1.0 - ss)

        # jar turntable: label faces the camera, with two full spins during the pull-back
        phi = math.atan2(loc[1], loc[0])
        spin = 4 * math.pi * smooth(clamp((t - (FINAL_LOCAL + 0.65)) / 2.15))
        jar.rotation_euler = (0.0, 0.0, phi + math.pi / 2 + spin + 0.035 * math.sin(t * 1.3))
        # helix: turns slowly, lifts in at the final hit
        hp = smooth(clamp((t - FINAL_LOCAL) / 0.9))
        helix_grp.rotation_euler = (0.05 * math.sin(t * 0.5), 0.04 * math.cos(t * 0.4), t * 0.55)
        hs = 0.001 if t < FINAL_LOCAL else (0.35 + 0.65 * hp) * (1.0 + 0.03 * math.sin(t * 1.6))
        helix_grp.scale = (hs, hs, hs)
        helix_grp.location = (0.0, 1.05, 2.35 - 0.45 * (1.0 - hp))

        # motes orbit the jar
        ms = (0.30 + 0.70 * ramp) * (1.0 + 0.25 * hit)
        for i, d in enumerate(mdata):
            a = d["a"] + d["w"] * t
            r = d["r"] + 0.08 * math.sin(t * 0.7 + d["ph"])
            z = d["z"] + d["bob"] * math.sin(t * d["bs"] + d["ph"]) + 0.06 * t * (0.3 + 0.7 * ramp)
            z = 0.3 + ((z - 0.3) % 4.2)
            motes.set(i, (r * math.cos(a), r * math.sin(a), z), d["size"] * ms)
        for i, (x, y, z, r, ph) in enumerate(kdata):
            bokeh.set(i, (x + 0.12 * math.sin(t * 0.4 + ph), y, z + 0.08 * math.cos(t * 0.33 + ph)),
                      r * (0.35 + 0.65 * ramp) * (1.0 + 0.18 * math.sin(t * 1.2 + ph)))

    update(1, 0.0)
    scene.frame_set(1)
    log("product built")
    return update
