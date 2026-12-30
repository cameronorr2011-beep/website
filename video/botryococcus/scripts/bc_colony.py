"""Animated 3D shot `colony`: darkfield microscope view of a Botryococcus braunii colony.

A grape-like cluster of green cells sits around the periphery of a clear, oily
matrix; golden oil droplets hang inside the matrix; smaller satellite colonies,
bacteria-like specks and detritus drift in the water. The colony turns slowly, the
camera pushes in and racks focus, and oil droplets circulate. 585 frames = 19.5 s.
Used twice in the film: the "what it is" reveal and the biology section.

Scale: 1 Blender unit = 100 µm. Colony ~300 µm across, cells ~10-14 µm.

5-detail checklist: translucent wrinkled matrix (bump + slight yellowing in old
lobes), chloroplast mottling inside the cells, uneven darkfield light with a warm
side fill, suspended detritus, shallow focus with drifting out-of-focus neighbours.
"""
from __future__ import annotations

import math
import random

import bpy
from bc_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.85, strength=0.32, size=8)
    scene.view_settings.exposure = -0.35
    make_world(scene, color=(0.006, 0.022, 0.026), strength=0.35)

    rng = random.Random(1849)

    # deep blue-green darkfield backdrop with a soft glow behind the colony
    back_m = radial_emission_mat("Darkfield", (0.012, 0.060, 0.058), (0.0004, 0.002, 0.003),
                                 strength=0.62, cx=0.5, cy=0.48, radius=0.46, aspect=1.35)
    add_plane("Backdrop", 30, 30, (0, 6.0, 0.0), back_m, rot=(math.radians(90), 0, 0))

    # ---------------------------------------------------------------- materials
    matrix = principled("OilyMatrix", (0.50, 0.60, 0.38, 1), rough=0.09, metal=0.0,
                        **{"Transmission Weight": 0.95, "IOR": 1.33, "Coat Weight": 0.7,
                           "Coat Roughness": 0.05, "Subsurface Weight": 0.04,
                           "Emission Color": (0.22, 0.32, 0.16, 1), "Emission Strength": 0.015})
    # bumpy organic surface on the matrix
    nt = matrix.node_tree
    b = nt.nodes.get("Principled BSDF")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.2
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.65
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.22
    bn.inputs["Distance"].default_value = 0.18
    nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])

    cell = principled("GreenCell", (0.035, 0.360, 0.050, 1), rough=0.36, metal=0.0,
                      **{"Subsurface Weight": 0.35, "Subsurface Radius": (0.4, 1.0, 0.3),
                         "Coat Weight": 0.35, "Coat Roughness": 0.12,
                         "Emission Color": (0.05, 0.55, 0.10, 1), "Emission Strength": 0.11})
    nt = cell.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 5.5
    nz.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[0].color = (0.012, 0.115, 0.022, 1.0)
    ramp.color_ramp.elements[1].color = (0.16, 0.50, 0.060, 1.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.25
    bn.inputs["Distance"].default_value = 0.08
    nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])

    oil = principled("MatrixOil", (0.90, 0.58, 0.070, 1), rough=0.03, metal=0.0,
                     **{"Transmission Weight": 0.88, "IOR": 1.46, "Coat Weight": 0.8,
                        "Emission Color": (0.95, 0.55, 0.08, 1), "Emission Strength": 0.45})
    old_matrix = principled("OldMatrix", (0.42, 0.40, 0.22, 1), rough=0.12, metal=0.0,
                            **{"Transmission Weight": 0.90, "IOR": 1.35, "Coat Weight": 0.6,
                               "Emission Color": (0.26, 0.22, 0.10, 1), "Emission Strength": 0.015})

    # ---------------------------------------------------------------- colony builder
    colony = empty("Colony")
    big = add_sphere("CoreMatrix", 1.0, (0, 0, 0), matrix, segs=32, rings=20, parent=colony)
    big.scale = (0.92, 0.66, 0.84)

    # lobes: cups of clear matrix around the periphery, each carrying 1-2 cells
    N = 26
    lobes = []
    cells = []
    for i in range(N):
        # Fibonacci-ish distribution over the upper hemisphere-ish dome (facing camera -Y)
        phi = math.acos(1 - 2 * (i + 0.5) / N)          # 0..pi
        theta = i * 2.399963 + rng.uniform(-0.15, 0.15)
        # dome: x = r sin(phi) cos(theta), z = r sin(phi) sin(theta), y = -r cos(phi) (toward camera)
        rr = 0.98
        ux = math.sin(phi) * math.cos(theta)
        uz = math.sin(phi) * math.sin(theta) * 0.92
        uy = -0.42 * math.cos(phi) - 0.18
        d = math.sqrt(ux * ux + uy * uy + uz * uz) or 1.0
        ux, uy, uz = ux / d, uy / d, uz / d
        # lobe centre
        lc = (ux * rr * 0.80, uy * rr * 0.80 - 0.06, uz * rr * 0.80)
        lob = add_sphere(f"Lobe{i}", 1.0, lc, matrix if rng.random() > 0.22 else old_matrix,
                         segs=24, rings=14, parent=colony)
        ls = rng.uniform(0.17, 0.25)
        lob.scale = (ls * rng.uniform(0.9, 1.2), ls * 0.95, ls * rng.uniform(0.95, 1.25))
        lob.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), theta)
        lobes.append((lob, ls, lob.scale.copy()))
        # 1-2 green cells sitting in the cup, pointing outward
        ncell = 2 if rng.random() < 0.45 else 1
        for k in range(ncell):
            off = (rng.uniform(-0.1, 0.1), rng.uniform(-0.06, 0.02), rng.uniform(-0.1, 0.1))
            cc = (ux * rr * 1.08 + off[0] - (0.12 * k * uz), uy * rr * 1.08 + off[1],
                  uz * rr * 1.08 + off[2] + (0.12 * k * ux))
            ob = add_sphere(f"Cell{i}_{k}", 1.0, cc, cell, segs=20, rings=12, parent=colony)
            s = rng.uniform(0.082, 0.112)
            ob.scale = (s * 0.82, s * 0.82, s * 1.32)
            # orient the long axis along the outward direction
            q = Vector((ux, uy, uz)).to_track_quat("Z", "Y")
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = q
            cells.append(dict(ob=ob, base=Vector(cc), ph=rng.uniform(0, 6.28), amp=rng.uniform(0.004, 0.010)))

    # golden oil droplets hanging inside the matrix
    odrops = []
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)
        el = rng.uniform(-0.9, 0.9)
        rad = rng.uniform(0.18, 0.72)
        p = Vector((math.cos(a) * math.cos(el) * rad * 1.0, math.sin(el) * rad * 0.55 - 0.10,
                    math.sin(a) * math.cos(el) * rad))
        s = rng.uniform(0.055, 0.125)
        ob = add_sphere(f"OilDrop{i}", s, p, oil, segs=20, rings=12, parent=colony)
        odrops.append(dict(ob=ob, p=p, s=s, ph=rng.uniform(0, 6.28), wob=rng.uniform(0.3, 1.0)))

    # satellite colonies (out of focus, behind and to the sides)
    sats = []
    for (sx, sy, sz, ss, mat) in [(-2.35, 0.9, 1.30, 0.46, matrix), (2.55, 1.4, -1.15, 0.40, old_matrix),
                                  (-1.7, 2.2, -1.75, 0.30, matrix)]:
        g = empty(f"Sat{ss}")
        g.location = (sx, sy, sz)
        g.scale = (ss, ss, ss)
        add_sphere(f"SatCore{ss}", 1.0, (0, 0, 0), mat, segs=24, rings=14, parent=g)
        for j in range(10):
            ph = math.acos(1 - 2 * (j + 0.5) / 10)
            th = j * 2.399963
            u = (math.sin(ph) * math.cos(th), -0.45 * math.cos(ph) - 0.1, math.sin(ph) * math.sin(th))
            add_sphere(f"SatLobe{ss}_{j}", 0.30, (u[0] * 0.85, u[1] * 0.85, u[2] * 0.85), mat,
                       segs=16, rings=10, parent=g)
            add_sphere(f"SatCell{ss}_{j}", 1.0, (u[0] * 1.12, u[1] * 1.12, u[2] * 1.12), cell,
                       scale=(0.075, 0.075, 0.12), segs=12, rings=8, parent=g)
        sats.append(dict(g=g, p=Vector((sx, sy, sz)), ph=rng.uniform(0, 6.28)))

    # mucilage strands linking colony to the nearest satellite (thin beads)
    strand_m = principled("Mucilage", (0.70, 0.78, 0.55, 1), rough=0.15, metal=0.0,
                          **{"Transmission Weight": 0.9, "IOR": 1.35, "Coat Weight": 0.6,
                             "Emission Color": (0.5, 0.62, 0.35, 1), "Emission Strength": 0.10})

    # ambient specks: bacteria-like rods, detritus, tiny droplets
    specks = Cloud("Speck", 80, principled("SpeckMat", (0.45, 0.62, 0.52, 1), rough=0.6,
                                            **{"Emission Color": (0.40, 0.62, 0.52, 1),
                                               "Emission Strength": 0.12}), seed=5, subdiv=1, kind="ico")
    smeta = []
    for i in range(80):
        smeta.append(dict(p=(rng.uniform(-2.8, 2.8), rng.uniform(-2.6, 2.6), rng.uniform(-2.8, 2.8)),
                          ph=rng.uniform(0, 6.28), sp=rng.uniform(0.05, 0.22),
                          size=rng.uniform(0.005, 0.016)))
    # a few bigger drifting dark detritus flakes
    det = Cloud("Detritus", 8, principled("DetritusMat", (0.10, 0.13, 0.08, 1), rough=0.75),
                seed=9, subdiv=1, kind="ico")
    detmeta = [dict(p=(rng.uniform(-3.0, 3.0), rng.uniform(-2.4, 2.6), rng.uniform(-3.0, 3.0)),
                     ph=rng.uniform(0, 6.28), sp=rng.uniform(0.04, 0.12), size=rng.uniform(0.03, 0.075))
               for _ in range(8)]

    # ---------------------------------------------------------------- lights
    add_area("KeyCool", (-3.0, -4.2, 3.2), (0, 0, 0), 330.0, (0.78, 0.94, 1.0), size=3.0)
    add_area("WarmFill", (3.6, -2.8, -1.0), (0, 0, 0), 130.0, (1.0, 0.66, 0.32), size=2.4)
    add_area("RimBack", (0.6, 2.6, 2.2), (0, 0, 0), 300.0, (0.35, 1.0, 0.72), size=2.2)
    add_point("MatrixGlow", (0.0, 0.2, 0.0), 2.0, (0.55, 1.0, 0.55), radius=0.5)

    cam = make_camera(scene, lens=56.0, fstop=2.6, focus=7.0)

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["colony"] - 1))
        su = smooth(u)
        # colony slow turn and drift
        ang = math.radians(-22 + 46 * su)
        colony.rotation_euler = (0.05 * math.sin(t * 0.4), 0.11 * math.sin(t * 0.33 + 0.4), ang)
        colony.location = (0.05 * math.sin(t * 0.45), 0.0, 0.04 * math.cos(t * 0.38))
        for (lob, ls, base_s) in lobes:
            # breathing lobes
            k = 1.0 + 0.035 * math.sin(t * 1.1 + ls * 31.0)
            lob.scale = (base_s[0] * k, base_s[1] * k, base_s[2] * k)
        for c in cells:
            c["ob"].location = c["base"] + Vector((0.0, 0.0, c["amp"] * math.sin(t * 1.7 + c["ph"])))
        for d in odrops:
            p = d["p"]
            d["ob"].location = (p.x + 0.035 * math.sin(t * 0.9 * d["wob"] + d["ph"]),
                                p.y + 0.020 * math.cos(t * 0.7 + d["ph"]),
                                p.z + 0.035 * math.cos(t * 0.8 * d["wob"] + d["ph"] * 1.3))
            s = d["s"] * (1.0 + 0.08 * math.sin(t * 2.1 + d["ph"]))
            d["ob"].scale = (s, s, s)
        for s_ in sats:
            s_["g"].location = s_["p"] + Vector((0.08 * math.sin(t * 0.3 + s_["ph"]),
                                                  0.0, 0.08 * math.cos(t * 0.27 + s_["ph"])))
            s_["g"].rotation_euler = (0.0, 0.25 * t * 0.25, 0.18 * t * 0.4 + s_["ph"])
        for i, m in enumerate(smeta):
            x = m["p"][0] + 0.20 * math.sin(t * m["sp"] + m["ph"])
            y = m["p"][1] + 0.12 * math.cos(t * m["sp"] * 0.6 + m["ph"])
            z = m["p"][2] + 0.22 * math.sin(t * m["sp"] * 0.8 + m["ph"] * 1.7) + 0.01 * t * m["sp"] * 2
            specks.set(i, (x, y, z), m["size"])
        for i, m in enumerate(detmeta):
            x = m["p"][0] + 0.30 * math.sin(t * m["sp"] + m["ph"])
            y = m["p"][1]
            z = m["p"][2] + 0.25 * math.cos(t * m["sp"] * 0.9 + m["ph"])
            det.set(i, (x, y, z), m["size"])
        # camera push and drift; rack focus from the front lobes to the matrix core
        loc = catmull([(-0.45, -7.70, 0.26), (-0.15, -7.20, 0.19), (0.20, -6.70, 0.13),
                       (0.38, -6.30, 0.09)], su)
        tgt = (0.02 * math.sin(t * 0.4), 0.0, 0.02 * math.cos(t * 0.35))
        rack = smooth(clamp((u - 0.30) / 0.22))
        focus = (0.0, lerp(-0.95, 0.0, rack), 0.0)
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(52, 56, su), fstop=2.8,
                   roll=0.018 * math.sin(su * math.pi * 1.2 + 0.2))

    update(1, 0.0)
    scene.frame_set(1)
    log("colony built")
    return update
