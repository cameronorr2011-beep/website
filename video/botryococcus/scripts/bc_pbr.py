"""Animated 3D shot `pbr`: a glass photobioreactor column in a dark shed.

A tall glass column of dark green Botryococcus culture: a steel shaft carries two
impellers that turn continuously inside the liquid, a finned motor with coupling
guard sits on the top flange, bolted clamp collars and a red-handled sampling valve
hang off the side. Bubbles stream up from a sparger, condensation beads the glass
and creep down, and warm grow-light strips and an emerald rim light play on the
glass. The camera arcs and cranes up from the lower impeller to the motor.
420 frames = 14.0 s.

5-detail checklist: condensation beads + rivulets on glass, brushed-steel wear and
bolted flanges with rubber gaskets, red valve with brass body, algae film and
scratches on glass (noise bump), uneven warm/cool/emerald light with drifting dust.
"""
from __future__ import annotations

import math
import random

import bpy
from bc_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.9, strength=0.30, size=8)
    scene.view_settings.exposure = -0.05
    make_world(scene, color=(0.006, 0.014, 0.012), strength=0.30)

    rng = random.Random(77)
    R = 0.30
    Z0, Z1 = 0.35, 2.95

    # ---------------------------------------------------------------- materials
    glass = glass_mat("TubeGlass", tint=(0.90, 0.98, 0.93), rough=0.05, ior=1.46, coat=0.3)
    nt = glass.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 11.0
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.7
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.10
    bn.inputs["Distance"].default_value = 0.008
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])

    liquid = principled("Culture", (0.030, 0.230, 0.070, 1), rough=0.05, metal=0.0,
                        **{"Transmission Weight": 0.93, "IOR": 1.33,
                           "Emission Color": (0.018, 0.200, 0.055, 1), "Emission Strength": 0.10})
    nt = liquid.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.4
    nz.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.70
    ramp.color_ramp.elements[0].color = (0.012, 0.120, 0.035, 1.0)
    ramp.color_ramp.elements[1].color = (0.050, 0.330, 0.095, 1.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.25
    bn.inputs["Distance"].default_value = 0.02
    nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])

    steel = noise_mat("BrushedSteel", (0.48, 0.50, 0.49), (0.86, 0.88, 0.86), scale=18.0, rough=0.20,
                      bump=0.16, detail=6.0, bump_dist=0.004, metal=0.95, coat=0.3)
    darksteel = noise_mat("DarkSteel", (0.030, 0.036, 0.034), (0.085, 0.095, 0.090), scale=9.0, rough=0.42,
                          bump=0.2, detail=5.0, bump_dist=0.004, metal=0.7)
    paint = noise_mat("MotorPaint", (0.020, 0.095, 0.075), (0.055, 0.170, 0.130), scale=7.0, rough=0.34,
                      bump=0.14, detail=5.0, bump_dist=0.003, metal=0.35, coat=0.5)
    brass = principled("Brass", (0.62, 0.42, 0.14, 1), rough=0.28, metal=1.0)
    rubber = principled("Rubber", (0.012, 0.012, 0.013, 1), rough=0.72, metal=0.0)
    plate = principled("LabelPlate", (0.62, 0.63, 0.58, 1), rough=0.4, metal=0.8)
    red = principled("ValveRed", (0.42, 0.035, 0.025, 1), rough=0.38, metal=0.2, **{"Coat Weight": 0.4})

    # ---------------------------------------------------------------- backdrop + floor
    back_m = radial_emission_mat("Backdrop", (0.014, 0.095, 0.062), (0.001, 0.004, 0.004),
                                 strength=0.65, cx=0.50, cy=0.55, radius=0.52)
    add_plane("Backdrop", 20, 16, (0, 3.6, 2.1), back_m, rot=(math.radians(90), 0, 0))
    floor = noise_mat("WetFloor", (0.006, 0.012, 0.011), (0.030, 0.040, 0.036), scale=2.6, rough=0.24,
                      bump=0.10, detail=5.0, bump_dist=0.01, metal=0.35, coat=0.5)
    add_plane("Floor", 24, 24, (0, 0, 0.10), floor)
    for i, (yy, zz, rr) in enumerate([(2.0, 1.2, 0.085), (2.4, 1.7, 0.065), (2.2, 2.3, 0.10)]):
        add_cyl(f"BgPipe{i}", rr, 9.0, (0.0, yy, zz), darksteel, rot=(0, math.radians(90), 0), verts=24)
    for xx in (-1.9, 1.8):
        add_cyl(f"BgPost{xx}", 0.045, 3.6, (xx, 1.85, 1.8), darksteel, verts=20)

    # ---------------------------------------------------------------- glass column + liquid
    add_cyl("GlassTube", R, Z1 - Z0, (0, 0, (Z0 + Z1) / 2), glass, verts=64, end_fill="NOTHING")
    add_cyl("CultureBody", R - 0.016, Z1 - Z0 - 0.18, (0, 0, (Z0 + Z1) / 2), liquid, verts=64)
    add_cyl("CultureTop", R - 0.017, 0.004, (0, 0, Z1 - 0.093), liquid, verts=64)

    def flange(z, name):
        add_cyl(f"{name}Ring", R + 0.035, 0.055, (0, 0, z), steel, verts=64, bevel=0.006)
        add_cyl(f"{name}Gasket", R + 0.040, 0.014, (0, 0, z - 0.036), rubber, verts=64)
        add_cyl(f"{name}Cap", R + 0.022, 0.028, (0, 0, z + 0.036), darksteel, verts=64, bevel=0.004)
        for k in range(12):
            a = 2 * math.pi * k / 12
            add_cyl(f"{name}Bolt{k}", 0.0105, 0.035, ((R + 0.018) * math.cos(a), (R + 0.018) * math.sin(a), z + 0.055),
                    steel, verts=10, bevel=0.002)

    flange(Z1, "Top")
    flange(Z0, "Bottom")
    add_cyl("BottomReducer", R + 0.004, 0.22, (0, 0, Z0 - 0.11), steel, radius2=R - 0.10, verts=48, bevel=0.004)
    add_cyl("BottomPipe", 0.085, 0.32, (0, 0, Z0 - 0.38), steel, verts=32)
    add_cyl("BottomElbow", 0.095, 0.34, (0.17, 0, Z0 - 0.54), darksteel, rot=(0, math.radians(90), 0), verts=32)

    # sample valve on the right side
    VX, VY, VZ = R + 0.05, -0.10, 0.86
    add_cyl("ValveStub", 0.032, 0.10, (VX, VY, VZ), steel, rot=(0, math.radians(90), math.radians(-20)), verts=24)
    add_sphere("ValveBody", 0.048, (VX + 0.06, VY - 0.022, VZ), brass, segs=24, rings=14)
    add_cyl("ValveSpout", 0.020, 0.09, (VX + 0.085, VY - 0.032, VZ - 0.075), brass, rot=(math.radians(35), 0, 0), verts=20)
    add_cyl("ValveHandleBar", 0.012, 0.15, (VX + 0.06, VY - 0.022, VZ + 0.105), red, verts=16, bevel=0.003)
    add_sphere("ValveGrip", 0.024, (VX + 0.06, VY - 0.022, VZ + 0.175), red, segs=16, rings=10)

    # ---------------------------------------------------------------- motor, coupling, shaft, impellers
    MZ = Z1 + 0.42
    add_cyl("MotorBody", 0.24, 0.46, (0, 0, MZ), paint, verts=48, bevel=0.02)
    add_cyl("MotorTopCap", 0.20, 0.10, (0, 0, MZ + 0.27), darksteel, verts=48, radius2=0.12, bevel=0.01)
    add_cyl("MotorFanCover", 0.11, 0.12, (0, 0, MZ + 0.37), darksteel, verts=32, bevel=0.006)
    for k in range(14):
        a = 2 * math.pi * k / 14
        add_cube(f"Fin{k}", (0.018, 0.075, 0.40), (0.245 * math.cos(a), 0.245 * math.sin(a), MZ),
                 paint, bevel=0.004, rot=(0, 0, a))
    add_cube("MotorPlate", (0.16, 0.008, 0.10), (0.0, -0.246, MZ + 0.02), plate, bevel=0.003)
    for k in range(4):
        add_sphere(f"PlateRivet{k}", 0.008, ((-0.06 + 0.04 * k), -0.251, MZ + 0.06), darksteel, segs=10, rings=6)
    for k in range(4):
        add_cube(f"PlateLine{k}", (0.10 - 0.012 * k, 0.002, 0.006), (0.0, -0.252, MZ + 0.04 - k * 0.016),
                 principled(f"Ink{k}", (0.02, 0.02, 0.02, 1), rough=0.7))
    add_cyl("CableGland", 0.036, 0.08, (0.24, 0.0, MZ - 0.10), brass, rot=(0, math.radians(75), 0), verts=20)
    cu = bpy.data.curves.new("Cable", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.014
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    npts = 14
    sp.points.add(npts - 1)
    for i in range(npts):
        uu = i / (npts - 1)
        sp.points[i].co = (0.26 + 0.42 * uu, 0.06 * math.sin(uu * 5.0), MZ - 0.12 - 0.55 * uu + 0.12 * uu * uu, 1.0)
    cab = bpy.data.objects.new("Cable", cu)
    link(cab)
    cab.data.materials.append(rubber)
    add_cyl("CouplingGuard", 0.115, 0.20, (0, 0, Z1 + 0.135), darksteel, verts=32, bevel=0.006)
    for k in range(6):
        a = 2 * math.pi * k / 6
        add_sphere(f"GuardScrew{k}", 0.010, (0.115 * math.cos(a), 0.115 * math.sin(a), Z1 + 0.08), steel, segs=10, rings=6)
    add_cyl("Conduit", 0.026, 2.6, (-0.36, 0.30, 1.7), darksteel, verts=16)

    add_cyl("Shaft", 0.028, Z1 - 0.50, (0, 0, (Z1 + 0.55) / 2), steel, verts=24)
    imp1 = empty("Impeller1", loc=(0, 0, 1.05))
    imp2 = empty("Impeller2", loc=(0, 0, 2.05))
    for grp, tag, nb, blade_len, blade_w, tilt in ((imp1, "A", 6, 0.235, 0.085, 0.60), (imp2, "B", 5, 0.20, 0.075, 0.52)):
        add_cyl(f"Hub{tag}", 0.078, 0.18, (0, 0, 0.0), steel, verts=32, bevel=0.01, parent=grp)
        add_sphere(f"HubNut{tag}", 0.045, (0, 0, 0.10), brass, scale=(1, 1, 0.7), segs=16, rings=10, parent=grp)
        for k in range(nb):
            a = 2 * math.pi * k / nb
            bx = (0.085 + blade_len / 2) * math.cos(a)
            by = (0.085 + blade_len / 2) * math.sin(a)
            bl = add_cube(f"Blade{tag}_{k}", (blade_len, 0.075, blade_w), (bx, by, 0.0), steel, bevel=0.012,
                          parent=grp)
            bl.rotation_mode = "XYZ"
            bl.rotation_euler = (tilt * math.cos(a), tilt * math.sin(a), a)
        add_torus(f"HubRing{tag}", 0.080, 0.012, (0, 0, 0.062), darksteel, parent=grp, major_segs=32, minor_segs=8)
        add_torus(f"HubRingB{tag}", 0.080, 0.012, (0, 0, -0.062), darksteel, parent=grp, major_segs=32, minor_segs=8)
    add_torus("Sparger", 0.17, 0.022, (0, 0, 0.50), darksteel, major_segs=40, minor_segs=10)

    # ---------------------------------------------------------------- bubbles, condensation, dust
    bub_m = principled("BubbleMat", (0.92, 1.0, 0.96, 1), rough=0.01, metal=0.0,
                       **{"Transmission Weight": 1.0, "IOR": 1.12, "Coat Weight": 0.8,
                          "Emission Color": (0.70, 1.0, 0.80, 1), "Emission Strength": 0.30})
    bub = Cloud("Bubble", 70, bub_m, seed=3, subdiv=1, kind="ico")
    bmeta = []
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.16, 0.22) if i < 26 else rng.uniform(0.0, 0.21)
        bmeta.append(dict(a=a, rr=rr, asc=rng.uniform(0.22, 0.50), ph=rng.random(),
                          size=rng.uniform(0.006, 0.018), wob=rng.uniform(0, 6.28)))

    bead_m = principled("Condensation", (0.86, 0.96, 0.92, 1), rough=0.02, metal=0.0,
                        **{"Transmission Weight": 0.95, "IOR": 1.33, "Coat Weight": 0.8})
    beads = []
    for i in range(58):
        z = rng.uniform(0.85, 2.75)
        a = rng.uniform(math.radians(170), math.radians(370))
        s = rng.uniform(0.007, 0.017)
        ob = add_sphere(f"Bead{i}", s, ((R + 0.002) * math.cos(a), (R + 0.002) * math.sin(a), z), bead_m,
                        scale=(0.35, 1.0, rng.uniform(1.0, 1.7)), segs=12, rings=8)
        ob.rotation_euler = (0, 0, a)
        beads.append(dict(ob=ob, a=a, z0=z, slide=rng.random() < 0.32, sp=rng.uniform(0.02, 0.07),
                          ph=rng.uniform(0, 6.28)))

    dust_m = principled("Dust", (0.95, 0.90, 0.75, 1), rough=0.9, metal=0.0,
                        **{"Emission Color": (1.0, 0.86, 0.60, 1), "Emission Strength": 0.9})
    dust = Cloud("Dust", 44, dust_m, seed=23, subdiv=1, kind="ico")
    dmeta = [dict(p=(rng.uniform(-0.9, 0.9), rng.uniform(-1.6, 0.1), rng.uniform(0.5, 3.9)),
                  ph=rng.uniform(0, 6.28), sp=rng.uniform(0.15, 0.5), size=rng.uniform(0.0016, 0.0040))
             for _ in range(44)]

    # ---------------------------------------------------------------- lights
    key = add_area("GrowKey", (-2.15, -0.45, 3.05), (0, 0, 1.45), 340.0, (1.0, 0.84, 0.60), size=0.20, size_y=1.2)
    fill = add_area("CoolFill", (1.85, -1.9, 1.45), (0, 0, 1.35), 110.0, (0.50, 0.72, 1.0), size=1.3)
    rim = add_area("EmeraldRim", (0.75, 1.75, 2.35), (0, 0, 1.45), 420.0, (0.36, 1.0, 0.55), size=1.0)
    low = add_area("LowWarm", (-1.1, -1.2, 0.50), (0, 0, 0.9), 55.0, (1.0, 0.62, 0.30), size=0.7)
    add_point("ImpellerKey1", (0.16, -0.20, 1.08), 5.5, (0.85, 1.0, 0.90), radius=0.05)
    add_point("ImpellerKey2", (-0.16, -0.18, 2.08), 4.5, (0.85, 1.0, 0.90), radius=0.05)

    cam = make_camera(scene, lens=38.0, fstop=4.0, focus=2.5)

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["pbr"] - 1))
        su = smooth(u)
        imp1.rotation_euler = (0, 0, t * 2 * math.pi * 2.15)
        imp2.rotation_euler = (0, 0, -t * 2 * math.pi * 1.20 + 0.7)
        for i, m in enumerate(bmeta):
            z = 0.52 + ((m["ph"] + t * m["asc"]) % 1.0) * (Z1 - 0.64)
            swirl = 0.35 * math.sin(t * 1.6 + m["wob"] + z * 1.2) * (0.35 + 0.65 * (1 - z / Z1))
            a = m["a"] + swirl + t * 0.28
            rr = min(m["rr"] * (1.0 - 0.22 * (z / Z1)), 0.25)
            s = m["size"] * (0.7 + 0.3 * math.sin((z - 0.52) / (Z1 - 0.52) * math.pi))
            bub.set(i, (rr * math.cos(a), rr * math.sin(a), z), s)
        for b_ in beads:
            wob = 0.0009 * math.sin(t * 2.2 + b_["ph"])
            z = b_["z0"] - ((t * b_["sp"] + 0.13 * b_["ph"]) % 0.55 if b_["slide"] else 0.0)
            rr = R + 0.002
            b_["ob"].location = (rr * math.cos(b_["a"]) + wob, rr * math.sin(b_["a"]), z)
        for i, d in enumerate(dmeta):
            x = d["p"][0] + 0.10 * math.sin(t * d["sp"] + d["ph"])
            y = d["p"][1] + 0.06 * math.cos(t * d["sp"] * 0.7 + d["ph"])
            z = d["p"][2] + 0.06 * t * d["sp"] * 0.5
            dust.set(i, (x, y, z), d["size"])
        # arc right-to-left then crane up from the lower impeller to the motor
        loc = catmull([(0.98, -2.30, 1.02), (0.72, -2.46, 1.18), (0.18, -2.52, 1.55),
                       (-0.42, -2.42, 2.12), (-0.72, -2.28, 2.55)], su)
        tgt = catmull([(0.0, 0.0, 1.02), (0.0, 0.0, 1.10), (0.0, 0.0, 1.42),
                       (0.0, 0.0, 1.90), (0.0, 0.0, 2.28)], su)
        focus = (0.0, 0.0, lerp(1.05, 2.25, smooth(clamp((u - 0.20) / 0.65))))
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(37, 41, su), fstop=4.0,
                   roll=0.016 * math.sin(su * math.pi * 1.4))
        key.data.energy = 340.0 * (1.0 + 0.12 * math.sin(t * 1.3))
        rim.data.energy = 420.0 * (1.0 + 0.08 * math.sin(t * 0.9 + 1.0))

    update(1, 0.0)
    scene.frame_set(1)
    log("pbr built")
    return update
