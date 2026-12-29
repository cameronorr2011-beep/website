"""Animated 3D shot `dry`: cyclone spray dryer and swirling green powder.

47.62-54.09 s, 194 f. Inside the glass cyclone, hundreds of powder grains spiral in
a deep-green vortex; below the cone a second stream of grains swirls down into a
stone dish and builds the mound. The camera orbits from the vortex, up and around
to the dish, with rack focus. Cycles + DoF.
"""
from __future__ import annotations

import math
import random

import bpy
from a3d_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.95, strength=0.36, size=8)
    scene.view_settings.exposure = -0.30
    make_world(scene, color=(0.0012, 0.006, 0.004), strength=0.22)

    # studio
    back_m = radial_emission_mat("DryBackdrop", (0.016, 0.115, 0.060), (0.0008, 0.003, 0.0022),
                                 strength=0.75, cx=0.5, cy=0.50, radius=0.42)
    add_plane("Backdrop", 30, 30, (0, 8.5, 2.2), back_m, rot=(math.radians(90), 0, 0))
    floor = principled("Floor", (0.004, 0.018, 0.012, 1), rough=0.11, metal=0.55,
                       **{"Coat Weight": 0.65, "Coat Roughness": 0.04})
    add_plane("Floor", 40, 40, (0, 0, 0.0), floor)

    glass = principled("DryerGlass", (0.84, 0.98, 0.90, 1), rough=0.012, metal=0.0,
                       **{"Transmission Weight": 1.0, "IOR": 1.10, "Coat Weight": 0.55, "Coat Roughness": 0.015})
    steel = principled("Steel", (0.48, 0.50, 0.48, 1), rough=0.24, metal=0.92,
                       **{"Coat Weight": 0.35, "Coat Roughness": 0.10})
    gold = principled("BrushedGold", (0.78, 0.56, 0.22, 1), rough=0.24, metal=1.0,
                      **{"Coat Weight": 0.3, "Coat Roughness": 0.10})
    dark = principled("Basalt", (0.016, 0.022, 0.020, 1), rough=0.28, metal=0.10,
                      **{"Coat Weight": 0.45, "Coat Roughness": 0.10})
    dish_m = principled("StoneDish", (0.010, 0.014, 0.012, 1), rough=0.34, metal=0.0,
                        **{"Coat Weight": 0.45, "Coat Roughness": 0.10})
    powder_m = noise_mat("PowderMound", (0.0008, 0.012, 0.0032), (0.005, 0.070, 0.015), scale=7.0, rough=0.93,
                         bump=0.55, detail=8.0, emission=(0.002, 0.020, 0.005), emission_strength=0.15,
                         bump_dist=0.03)
    grain_dark = emission_mat("GrainDark", (0.010, 0.20, 0.045), 1.3)
    grain_lime = emission_mat("GrainLime", (0.30, 0.85, 0.16), 2.4)
    grain_gold = emission_mat("GrainGold", (1.0, 0.70, 0.28), 2.6)
    ribbon_m = emission_mat("SwirlRibbon", (0.25, 0.95, 0.22), 2.8)
    ribbon_m2 = emission_mat("SwirlRibbon2", (0.55, 1.0, 0.32), 2.0)
    speck = emission_mat("Specks", (0.60, 1.0, 0.42), 5.0)

    # pedestal and dish
    add_cyl("Pedestal", 1.28, 0.50, (0, 0.0, 0.25), dark, verts=64, bevel=0.06)
    add_torus("PedestalRing", 1.28, 0.022, (0, 0.0, 0.492), gold, major_segs=72, minor_segs=8)
    add_cyl("Dish", 1.05, 0.12, (0, 0.0, 0.545), dish_m, verts=72, bevel=0.045)
    add_torus("DishRim", 1.02, 0.050, (0, 0.0, 0.605), dish_m, major_segs=72, minor_segs=12)
    add_sphere("Mound", 0.84, (0.0, 0.0, 0.58), powder_m, scale=(1.0, 1.0, 0.44), segs=64, rings=32)

    # glass cyclone vessel + cone + steel cap and support
    vz0, vz1 = 2.35, 4.25
    vzc = (vz0 + vz1) / 2
    shell = add_cyl("Cyclone", 0.56, vz1 - vz0, (0, 0.42, vzc), glass, verts=64, end_fill="NOTHING")
    sol = shell.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.018
    sol.offset = 0.0
    cone = add_cyl("Cone", 0.10, 0.62, (0, 0.42, vz0 - 0.27), glass, verts=48, radius2=0.56, end_fill="NOTHING")
    sol2 = cone.modifiers.new("Solid", "SOLIDIFY")
    sol2.thickness = 0.018
    add_torus("CollarLow", 0.585, 0.035, (0, 0.42, vz0 + 0.01), steel, major_segs=64, minor_segs=10)
    add_torus("CollarMid", 0.585, 0.030, (0, 0.42, vz1 - 0.02), steel, major_segs=64, minor_segs=10)
    add_cyl("Outlet", 0.105, 0.14, (0, 0.42, vz0 - 0.64), steel, verts=32, bevel=0.02)
    add_torus("OutletRing", 0.12, 0.022, (0, 0.42, vz0 - 0.70), gold, major_segs=32, minor_segs=8)
    add_cyl("TopCap", 0.62, 0.13, (0, 0.42, vz1 + 0.05), steel, verts=64, bevel=0.03)
    add_cyl("TopNeck", 0.20, 0.16, (0, 0.42, vz1 + 0.17), steel, verts=40, bevel=0.025)
    add_cyl("InletPipe", 0.085, 1.55, (0.85, 0.42, vz1 + 0.24), steel, rot=(0, math.radians(90), 0), verts=24)
    add_cyl("InletElbow", 0.085, 0.38, (1.62, 0.42, vz1 + 0.08), steel, verts=24)
    # support column behind, with arm to the vessel
    add_cube("SupportPost", (0.16, 0.16, 4.55), (0, 1.35, 2.275), steel, bevel=0.035)
    add_cube("SupportFoot", (0.85, 0.85, 0.10), (0, 1.35, 0.05), dark, bevel=0.03)
    add_cube("SupportArm", (0.16, 0.95, 0.14), (0, 0.95, vz1 + 0.02), steel, bevel=0.03)
    add_cube("SupportArmLow", (0.12, 0.95, 0.10), (0, 0.95, vz0 - 0.10), steel, bevel=0.025)

    # small copper/wood scoop resting on the dish rim
    wood = noise_mat("ScoopWood", (0.08, 0.036, 0.014), (0.28, 0.15, 0.065), scale=5.0, rough=0.4, bump=0.15, coat=0.3)

    # swirling ribbons around the falling stream and inside the cyclone
    swirls = []
    for i, (cx, cy, cz, rad, ln, turns, bev, mat) in enumerate([
        (0.0, 0.42, 1.55, 0.24, 1.05, 2.2, 0.010, ribbon_m),
        (0.0, 0.42, 1.58, 0.32, 1.10, 1.8, 0.008, ribbon_m2),
        (0.0, 0.42, 3.25, 0.34, 1.45, 2.4, 0.010, ribbon_m),
        (0.0, 0.42, 3.30, 0.26, 1.30, 2.7, 0.008, ribbon_m2),
    ]):
        ob = add_helix(f"Swirl{i}", (cx, cy, cz), rad, ln, turns, bev, mat, phase=i * 1.4,
                       taper=0.65, wobble=0.01, n=130, bevel_res=2)
        ob.visible_shadow = False
        swirls.append((ob, cz, i))

    # powder grains: inside vortex + falling stream + dust
    n_in, n_fall, n_dust = 128, 116, 44
    n_all = n_in + n_fall
    grains = Cloud("Grains", n_all, grain_dark, seed=5, subdiv=1, kind="ico")
    lime_mesh = ico_mesh("GrainLimeMesh", grain_lime, 1)
    gold_mesh = ico_mesh("GrainGoldMesh", grain_gold, 1)
    gdata = []
    rng = random.Random(202)
    for i in range(n_all):
        ob = grains.objs[i]
        ob.visible_shadow = False
        if i % 11 == 0:
            ob.data = gold_mesh
        elif i % 4 == 0:
            ob.data = lime_mesh
        if i < n_in:
            # inside cyclone
            u = rng.random()
            z0 = rng.uniform(vz0 + 0.05, vz1 - 0.05)
            gdata.append(dict(kind="in", a=rng.uniform(0, 6.28), rad=rng.uniform(0.06, 0.46),
                              z0=z0, fall=rng.uniform(0.10, 0.26), omega=rng.uniform(2.4, 4.6),
                              size=rng.uniform(0.008, 0.022), ph=rng.uniform(0, 6.28), wob=rng.uniform(0, 1)))
        else:
            # falling stream from cone outlet to the dish
            gdata.append(dict(kind="fall", a=rng.uniform(0, 6.28), rad=rng.uniform(0.025, 0.075),
                              z0=rng.uniform(0.62, 1.72), fall=rng.uniform(0.72, 1.32), omega=rng.uniform(4.4, 7.5),
                              size=rng.uniform(0.009, 0.024), ph=rng.uniform(0, 6.28), wob=rng.uniform(0, 1)))

    dust = Cloud("Dust", n_dust, speck, seed=11, subdiv=1, kind="ico")
    ddata = []
    for i in range(n_dust):
        dust.objs[i].visible_shadow = False
        ddata.append((rng.uniform(-1.7, 1.7), rng.uniform(-1.2, 2.2), rng.uniform(0.35, 4.3),
                      rng.uniform(0.004, 0.010), rng.uniform(0, 6.28), rng.uniform(0.03, 0.10)))
    bokeh = Cloud("Bokeh", 12, speck, seed=15, subdiv=2, kind="ico")
    kdata = []
    for i in range(12):
        bokeh.objs[i].visible_shadow = False
        kdata.append((rng.uniform(-1.8, 1.8), rng.uniform(1.6, 5.0), rng.uniform(0.5, 4.0),
                      rng.uniform(0.02, 0.055), rng.uniform(0, 6.28)))

    # lighting
    key = add_area("Key", (2.6, -3.3, 4.4), (0.0, 0.15, 2.3), 360.0, (1.0, 0.88, 0.72), size=2.6)
    rim = add_area("RimLime", (2.4, 3.0, 2.5), (0.0, 0.3, 2.2), 680.0, (0.42, 1.0, 0.36), size=1.9)
    goldk = add_area("GoldKick", (-3.2, 1.6, 2.0), (0.0, 0.2, 2.0), 520.0, (1.0, 0.64, 0.28), size=1.5)
    front = add_area("FrontFill", (-1.0, -4.2, 1.7), (0.0, 0.2, 1.8), 140.0, (0.72, 0.90, 1.0), size=2.6)
    top = add_spot("TopSpot", (0.2, -0.6, 5.4), (0.0, 0.2, 2.1), 420.0, (1.0, 0.94, 0.84), size_deg=42, blend=0.6, radius=0.5)
    dish_glow = add_area("DishGlow", (0.0, -1.8, 0.85), (0.0, 0.0, 0.72), 70.0, (0.62, 1.0, 0.52), size=1.7)

    cam = make_camera(scene, lens=44, fstop=2.4, focus=4.0)
    cam.data.dof.aperture_blades = 6
    scene.frame_start, scene.frame_end = 1, SHOTS["dry"]

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["dry"] - 1))
        # ribbons spin
        for ob, cz, i in swirls:
            ob.rotation_euler = (0.06 * math.sin(t * 0.9 + i), 0.05 * math.cos(t * 0.7 + i),
                                 t * (2.1 if i < 2 else 1.3) * (1 if i % 2 == 0 else -1) + i)
        # grains
        for i, d in enumerate(gdata):
            if d["kind"] == "in":
                span = (vz1 - 0.10) - (vz0 + 0.08)
                z = (vz1 - 0.10) - ((vz1 - 0.10 - d["z0"] + d["fall"] * t) % span)
                frac = (z - vz0) / (vz1 - vz0)
                rad = d["rad"] * (0.42 + 0.62 * frac) * (1.0 + 0.10 * math.sin(t * 2.2 + d["ph"]))
                ang = d["a"] + d["omega"] * t * (1.15 - 0.35 * frac)
                x = 0.0 + rad * math.cos(ang)
                y = 0.42 + rad * math.sin(ang)
                grains.set(i, (x, y, z), d["size"])
            else:
                # falls from z=1.72 to the mound top ~0.92, spiralling outward a little
                top_z, bot_z = 1.74, 0.93
                prog_ = ((d["z0"] - bot_z) / 1.1 + d["fall"] * t * 1.1) % 1.0
                # prog 0 at top -> 1 at bottom
                z = lerp(top_z, bot_z, prog_)
                spiral_r = 0.035 + 0.26 * (prog_ ** 1.35) + 0.03 * math.sin(t * 3.0 + d["ph"])
                # swirl tightens near the outlet and opens near the dish; plus precession
                ang = d["a"] + d["omega"] * t * (0.5 + 0.7 * prog_) + 4.0 * prog_
                pre = 0.35 * math.sin(t * 0.8)
                x = spiral_r * math.cos(ang) * math.cos(pre) - 0.10 * prog_
                y = 0.42 * (1.0 - prog_) + 0.02 + spiral_r * math.sin(ang)
                grains.set(i, (x, y + 0.28 * prog_, z), d["size"])
        for i, (x, y, z, r, ph, vz) in enumerate(ddata):
            zz = 0.25 + ((z - 0.25 + vz * t) % 4.0)
            dust.set(i, (x + 0.12 * math.sin(t * 0.6 + ph), y + 0.10 * math.cos(t * 0.5 + ph), zz), r)
        for i, (x, y, z, r, ph) in enumerate(kdata):
            bokeh.set(i, (x + 0.10 * math.sin(t * 0.4 + ph), y, z + 0.08 * math.cos(t * 0.33 + ph)),
                      r * (1.0 + 0.20 * math.sin(t * 1.1 + ph)))

        # camera orbit: close on the vortex -> pull back and around to the dish and stream
        loc = catmull([(2.15, -3.70, 2.90), (2.72, -3.55, 2.62), (2.55, -3.90, 2.10),
                       (1.55, -4.70, 1.72), (0.15, -5.15, 1.58), (-0.95, -5.00, 1.62)], smooth(u))
        tgt = catmull([(0.05, 0.34, 2.95), (0.05, 0.32, 2.75), (0.02, 0.24, 2.18),
                       (0.0, 0.10, 1.62), (0.0, 0.04, 1.45), (0.0, 0.0, 1.50)], smooth(u))
        if t < 2.9:
            fv = smooth((t - 1.4) / 1.5)
            focus = vlerp((0.05, 0.20, 3.15), (0.0, 0.25, 1.35), fv)
        else:
            focus = (0.0, 0.05, 1.10)
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(42, 40, smooth(u)), fstop=lerp(2.2, 2.7, smooth(u)),
                   roll=0.035 * math.sin(u * math.pi * 1.3 + 0.2))
        # a push when POWDER lands (local 2.39 s) and at DRY (local 5.2 s)
        hit = max(math.exp(-max(0.0, t - 2.39) * 4.5) if t >= 2.39 else 0.0,
                  math.exp(-max(0.0, t - 5.20) * 4.0) if t >= 5.20 else 0.0)
        rim.data.energy = 680.0 * (1.0 + 0.30 * hit)
        key.data.energy = 360.0 * (1.0 + 0.12 * hit)
        cam.location.z += 0.03 * hit * math.sin(t * 34)

    update(1, 0.0)
    scene.frame_set(1)
    log("dry built")
    return update
