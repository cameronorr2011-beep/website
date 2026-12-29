"""Animated 3D shot `tubes`: glide along glass photobioreactor tubes.

36.60-41.60 s, 150 f. The camera dollies forward beside the main glass tube,
racks focus from streaming bubbles to the turning spirulina helix, while bubbles
rush toward the lens, helices rotate inside the culture, light bands slide along
the glass and glowing motes drift through the emerald studio.
"""
from __future__ import annotations

import math
import random

import bpy
from a3d_common import *


def _tube(prefix, cx, cy, cz, radius, length, mats, live=False, rng=None, n_helix=0):
    glass, liquid, steel, lime, gold, bright = mats
    xrot = (math.radians(90), 0, 0)
    if live:
        # hollow glass shell with culture inside
        shell = add_cyl(prefix + "_glass", radius, length, (cx, cy, cz), glass, rot=xrot, verts=48, end_fill="NOTHING")
        sol = shell.modifiers.new("Solid", "SOLIDIFY")
        sol.thickness = 0.022
        sol.offset = 0.0
        add_cyl(prefix + "_liq", radius - 0.032, length - 0.08, (cx, cy, cz), liquid, rot=xrot, verts=40, end_fill="NGON")
        add_sphere(prefix + "_capA", radius - 0.03, (cx, cy - length / 2 + 0.05, cz), liquid, scale=(1, 0.25, 1), segs=32, rings=16)
    else:
        # glowing culture-filled tubes (single glossy volume, fast and clean)
        add_cyl(prefix + "_liq", radius, length, (cx, cy, cz), liquid, rot=xrot, verts=40, end_fill="NGON")
    # steel collars along the tube
    for k, yy in enumerate((cy - length * 0.34, cy - length * 0.10, cy + length * 0.16, cy + length * 0.38)):
        add_torus(f"{prefix}_collar{k}", radius + 0.025, 0.034, (cx, yy, cz), steel, rot=xrot, major_segs=40, minor_segs=8)
    grp = None
    helices = []
    bands = []
    if live:
        grp = empty(prefix + "_spin", (cx, cy, cz), rot=xrot)
        # parent has local Z along the tube; children placed in local coords (z along tube)
        for i in range(n_helix):
            ang = i * 2 * math.pi / n_helix + rng.uniform(-0.3, 0.3)
            rr = rng.uniform(0.02, 0.085)
            ob = add_helix(f"{prefix}_helix{i}", (rr * math.cos(ang), rr * math.sin(ang), rng.uniform(-0.55, 0.55)),
                           rng.uniform(0.135, 0.175), rng.uniform(1.75, 2.35), rng.uniform(5.6, 7.4),
                           rng.uniform(0.028, 0.038), bright,
                           phase=rng.uniform(0, 6.28), taper=0.62, wobble=0.016, n=150, parent=grp, bevel_res=3)
            helices.append((ob, tuple(ob.location), rng.uniform(0, 6.28)))
        # light bands sliding along the tube
        bmats = (lime, gold)
        for k in range(6):
            mat = bmats[k % 2]
            t = add_torus(f"{prefix}_band{k}", radius + 0.012, 0.010, (cx, 0.0, cz), mat, rot=xrot,
                          major_segs=44, minor_segs=6)
            t.visible_shadow = False
            bands.append((t, cy - length * 0.42, cy + length * 0.42, k / 6.0, rng.uniform(0.19, 0.30), k % 2))
    return dict(grp=grp, helices=helices, bands=bands, cx=cx, cy=cy, cz=cz, r=radius, length=length, live=live)


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    setup_compositor(scene, glow=True, threshold=0.85, strength=0.42, size=8)
    scene.view_settings.exposure = -0.35
    make_world(scene, color=(0.0010, 0.006, 0.004), strength=0.22)

    # dark glossy studio + radial emerald halo wall
    back_m = radial_emission_mat("TubesBackdrop", (0.012, 0.105, 0.055), (0.0008, 0.003, 0.0025),
                                 strength=0.75, cx=0.5, cy=0.50, radius=0.40)
    add_plane("Backdrop", 30, 30, (0, 9.5, 2.0), back_m, rot=(math.radians(90), 0, 0))
    floor = principled("StudioFloor", (0.004, 0.018, 0.013, 1), rough=0.10, metal=0.55,
                       **{"Coat Weight": 0.7, "Coat Roughness": 0.04})
    add_plane("Floor", 40, 40, (0, 2, 0.0), floor)

    bright = principled("HelixJade", (0.008, 0.24, 0.082, 1), rough=0.15, metal=0.0,
                        **{"Coat Weight": 1.0, "Coat Roughness": 0.025, "Sheen Weight": 0.45,
                           "Emission Color": (0.012, 0.25, 0.085, 1), "Emission Strength": 0.55,
                           "Specular IOR Level": 0.85})
    glass = principled("TubeGlass", (0.82, 0.97, 0.89, 1), rough=0.010, metal=0.0,
                       **{"Transmission Weight": 1.0, "IOR": 1.16, "Coat Weight": 0.55, "Coat Roughness": 0.012})
    liquid_live = principled("LiveCulture", (0.010, 0.28, 0.105, 1), rough=0.045, metal=0.0,
                             **{"Transmission Weight": 0.90, "IOR": 1.12, "Coat Weight": 0.25,
                                "Coat Roughness": 0.03, "Emission Color": (0.008, 0.23, 0.085, 1),
                                "Emission Strength": 0.28, "Specular IOR Level": 0.65})
    liquid_bg = principled("BgCulture", (0.012, 0.24, 0.095, 1), rough=0.10, metal=0.0,
                           **{"Transmission Weight": 0.25, "IOR": 1.12, "Coat Weight": 0.3,
                              "Emission Color": (0.012, 0.30, 0.11, 1), "Emission Strength": 0.62})
    steel = principled("Steel", (0.46, 0.48, 0.46, 1), rough=0.25, metal=0.9,
                       **{"Coat Weight": 0.3, "Coat Roughness": 0.10})
    dark = principled("RackDark", (0.020, 0.028, 0.024, 1), rough=0.42, metal=0.6)
    lime = emission_mat("BandLime", (0.45, 1.0, 0.35), 4.5)
    gold = emission_mat("BandGold", (1.0, 0.66, 0.30), 4.0)
    bubble = bubble_mat("Bubble")
    mats = (glass, liquid_live, steel, lime, gold, bright)

    rng = random.Random(61)
    # support rack behind and around the tubes
    for iy, yy in enumerate((0.6, 2.4, 4.6, 6.6)):
        add_cube(f"PostR{iy}", (0.10, 0.10, 3.6), (1.95, yy, 1.8), dark, bevel=0.02)
        add_cube(f"Cross{iy}", (4.4, 0.08, 0.10), (-0.2, yy, 3.05), steel, bevel=0.02)
    # tubes: one live hero, one secondary live, glowing background tubes
    tubes = []
    hero = _tube("Hero", 0.05, 2.35, 1.43, 0.45, 8.3, mats, live=True, rng=rng, n_helix=4)
    tubes.append(hero)
    second = _tube("Second", -1.22, 2.8, 2.50, 0.29, 8.2, mats, live=True, rng=rng, n_helix=2)
    tubes.append(second)
    _tube("Right", 1.32, 2.5, 2.42, 0.34, 8.4, mats, live=False)
    _tube("LowRight", 1.36, 2.7, 0.58, 0.38, 8.6, mats, live=False)
    _tube("LowLeft", -1.35, 2.6, 0.50, 0.30, 8.0, mats, live=False)
    _tube("FarUp", 0.15, 5.8, 3.40, 0.27, 6.0, mats, live=False)
    _tube("FarMid", -0.55, 6.0, 1.62, 0.24, 6.4, mats, live=False)
    # pipe valve details on the right rack
    for i, yy in enumerate((0.2, 2.0, 3.9)):
        add_cube(f"Manifold{i}", (0.22, 0.30, 0.72), (1.93, yy + 0.2, 1.25), steel, bevel=0.03)
        add_torus(f"Valve{i}", 0.13, 0.028, (1.76, yy + 0.2, 1.42), gold, rot=(0, math.radians(90), 0),
                  major_segs=32, minor_segs=8)

    # streaming bubbles inside the hero tube (world coords, tube axis along Y)
    n_b = 84
    bub = Cloud("Bubbles", n_b, bubble, seed=9, subdiv=2, kind="ico")
    bdata = []
    brng = random.Random(93)
    for i in range(n_b):
        if i < 64:
            cx, cz, r0 = hero["cx"], hero["cz"], 0.385
        else:
            cx, cz, r0 = second["cx"], second["cz"], 0.235
        a = brng.uniform(0, 6.28); rad = brng.uniform(0.0, r0)
        bdata.append(dict(cx=cx, cz=cz, a=a, rad=rad, r=brng.uniform(0.014, 0.044) * (1.25 if i % 9 == 0 else 1.0),
                          vy=brng.uniform(0.55, 1.15), sw=brng.uniform(0.5, 1.3), ph=brng.uniform(0, 6.28),
                          y0=brng.uniform(-2.0, 7.2)))
        bub.objs[i].visible_shadow = False

    # glowing motes and foreground bokeh
    mote_l = emission_mat("MoteLime", (0.52, 1.0, 0.40), 7.0)
    mote_g = emission_mat("MoteGold", (1.0, 0.70, 0.30), 5.0)
    nm = 96
    motes = Cloud("Motes", nm, mote_l, seed=15, subdiv=1, kind="ico")
    gm = ico_mesh("MoteGoldMesh", mote_g, 1)
    mdata = []
    mrng = random.Random(121)
    for i in range(nm):
        if i % 5 == 0:
            motes.objs[i].data = gm
        motes.objs[i].visible_shadow = False
        mdata.append((mrng.uniform(-1.8, 1.8), mrng.uniform(-1.2, 6.8), mrng.uniform(0.25, 3.25),
                      mrng.uniform(0.004, 0.011), mrng.uniform(0, 6.28), mrng.uniform(0.05, 0.13),
                      mrng.uniform(0.5, 1.5)))
    bokeh = Cloud("Bokeh", 14, emission_mat("BokehGlow", (0.55, 1.0, 0.42), 4.5), seed=22, subdiv=2, kind="ico")
    kdata = []
    krng = random.Random(131)
    for i in range(14):
        bokeh.objs[i].visible_shadow = False
        kdata.append((krng.uniform(-1.7, 1.7), krng.uniform(2.2, 6.5), krng.uniform(0.5, 3.1),
                      krng.uniform(0.018, 0.055), krng.uniform(0, 6.28)))

    # lighting: teal key, lime back rim, gold kicker, strip highlights along glass
    add_area("Key", (-2.6, -1.8, 2.9), (0.05, 2.2, 1.5), 300.0, (0.72, 1.0, 0.88), size=2.4)
    rim = add_area("RimBack", (1.7, 4.8, 2.8), (0.05, 2.4, 1.5), 700.0, (0.28, 1.0, 0.50), size=1.8)
    goldk = add_area("GoldKick", (-2.2, 3.4, 1.0), (0.0, 2.3, 1.4), 260.0, (1.0, 0.66, 0.30), size=1.2)
    strip = add_area("TopStrip", (0.0, 1.0, 3.6), (0.05, 2.2, 1.6), 180.0, (0.85, 1.0, 0.90), size=3.2, size_y=0.25)
    low = add_area("LowFill", (0.0, -2.0, 0.25), (0.05, 2.0, 1.2), 90.0, (0.35, 0.90, 0.65), size=2.6)

    cam = make_camera(scene, lens=42, fstop=2.0, focus=2.0)
    cam.data.dof.aperture_blades = 6
    scene.frame_start, scene.frame_end = 1, SHOTS["tubes"]

    def update(f, t):
        u = clamp((f - 1) / (SHOTS["tubes"] - 1))
        # helices spin inside the two live tubes + writhe
        for tb in tubes:
            if tb["grp"] is not None:
                sp = 0.85 if tb is hero else -0.65
                tb["grp"].rotation_euler = (math.radians(90), 0.05 * math.sin(t * 0.7), t * sp)
                for ob, bl, ph in tb["helices"]:
                    ob.location = (bl[0] + 0.022 * math.sin(t * 1.1 + ph), bl[1] + 0.022 * math.cos(t * 0.8 + ph),
                                   bl[2] + 0.06 * math.sin(t * 0.6 + ph * 1.2))
            # light bands slide along the tube
            for (ob, y0, y1, off, sp, kind) in tb["bands"]:
                yy = y0 + ((off + t * sp) % 1.0) * (y1 - y0)
                ob.location = (tb["cx"], yy, tb["cz"])
        # bubbles stream toward the camera (-Y) while swirling around the tube axis
        for i, d in enumerate(bdata):
            yy = 7.2 - ((d["y0"] + 7.2) + d["vy"] * t) % 9.4
            ang = d["a"] + 0.8 * t * d["sw"]
            wob = 0.28 * t * d["sw"]
            x = d["cx"] + d["rad"] * math.cos(ang)
            z = d["cz"] + d["rad"] * math.sin(ang) + 0.02 * math.sin(t * 2.2 + d["ph"])
            bub.set(i, (x, yy, z), d["r"] * (1.0 + 0.10 * math.sin(t * 5.0 + d["ph"])))
        # motes drift and wrap
        for i, (x, y, z, r, ph, vz, sf) in enumerate(mdata):
            zz = 0.2 + ((z - 0.2 + vz * t) % 3.2)
            motes.set(i, (x + 0.10 * math.sin(t * sf + ph), y + 0.10 * math.cos(t * 0.6 * sf + ph), zz), r)
        for i, (x, y, z, r, ph) in enumerate(kdata):
            bokeh.set(i, (x + 0.10 * math.sin(t * 0.45 + ph), y, z + 0.08 * math.cos(t * 0.36 + ph)),
                      r * (1.0 + 0.22 * math.sin(t * 1.2 + ph)))

        # camera: drop hit, then a fast dolly forward alongside the hero tube with a rack focus
        hit = math.exp(-t * 5.5)
        loc = catmull([(-3.15, -2.55, 1.86), (-3.02, -1.35, 1.82), (-2.88, 0.05, 1.78),
                       (-2.72, 1.25, 1.76), (-2.62, 2.05, 1.76)], smooth(u))
        tgt = catmull([(0.15, 2.45, 1.52), (0.15, 3.15, 1.52), (0.12, 3.85, 1.54),
                       (0.10, 4.45, 1.56), (0.08, 5.05, 1.58)], smooth(u))
        near_focus = (-1.35, loc[1] + 1.55, 0.55)
        deep_focus = (0.05, loc[1] + 2.60, 1.45)
        # rack: near bubbles -> deep helix -> bubbles in the foreground again
        rk = smooth((t - 1.05) / 1.25) * (1.0 - smooth((t - 3.75) / 1.05))
        focus = vlerp(near_focus, deep_focus, rk)
        set_camera(cam, loc, tgt, focus=focus, lens=lerp(38, 41, smooth(u)), fstop=lerp(2.4, 2.8, smooth(u)),
                   roll=0.055 * math.sin(u * math.pi * 1.4 + 0.2) + 0.03 * hit * math.sin(t * 34))
        cam.location.x += 0.025 * hit * math.sin(t * 41)
        cam.location.z += 0.022 * hit * math.cos(t * 36)
        rim.data.energy = 700.0 * (1.0 + 0.5 * hit)
        strip.data.energy = 180.0 * (1.0 + 0.4 * smooth((t - 1.8) / 1.2) * (1.0 - smooth((t - 4.4) / 0.8)))

    update(1, 0.0)
    scene.frame_set(1)
    log("tubes built")
    return update
