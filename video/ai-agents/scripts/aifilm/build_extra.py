"""Build memory shelf, context tank, loop track, stations, gauge, brake, sensor, dust."""
from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Vector

from .const import *
from .helpers import *


def unit_cyl(name, r, mat, verts=48, depth=1.0):
    """Cylinder whose base sits at the object origin (for scale-Z level animation)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=depth)
    for v in bm.verts:
        v.co.z += depth / 2
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    smooth(o)
    setmat(o, mat)
    return o


def open_cyl(name, r, z0, z1, x, y, mat, verts=64, thick=0.016):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2),
                                        end_fill_type="NOTHING")
    o = bpy.context.object
    o.name = name
    m = o.modifiers.new("solid", "SOLIDIFY")
    m.thickness = thick
    m.offset = -1
    smooth(o)
    setmat(o, mat)
    return o


def build_shelf(M):
    S = {"cubes": [], "leds": []}
    x = SH_X
    box("shelf_back_rail", (0.05, 2.62, 0.08), (x - 0.16, 3.8, 3.86), mat=M["steel_dark"], bevel=0.01)
    for yy in (2.48, 5.12):
        box("shelf_upright_%s" % yy, (0.40, 0.06, 2.62), (x - 0.02, yy, 2.63), mat=M["steel_dark"], bevel=0.012)
        for zz in (1.55, 2.59, 3.63):
            box("shelf_bracket_%s_%s" % (yy, zz), (0.10, 0.05, 0.22), (x - 0.20, yy, zz - 0.11), mat=M["steel_mid"], bevel=0.008)
    led_mat = M["led_warm"].copy()
    led_mat.name = "shelf_led_mat"
    S["led_mat"] = led_mat
    for i, z in enumerate(SHELF_Z):
        box("shelf_glass_%d" % i, (0.36, 2.56, 0.026), (x, 3.8, z - 0.013), mat=M["glass_shelf"])
        box("shelf_led_%d" % i, (0.018, 2.5, 0.012), (x + 0.185, 3.8, z - 0.035), mat=led_mat)
        box("shelf_rail_%d" % i, (0.03, 2.58, 0.045), (x + 0.19, 3.8, z - 0.04), mat=M["steel_mid"], bevel=0.006)
    rng = random.Random(11)
    for si in range(4):
        z = SHELF_Z[si]
        for j, y in enumerate(SLOT_Y):
            # free slots: the three intake slots on shelf 1, two purge slots on shelf 2
            if (si == 1 and j in (2, 3, 4)) or (si == 2 and j in (0, 1)) or ((si * 7 + j * 3) % 8 == 0):
                continue
            kind = "amber" if (si + j) % 3 == 0 else "cyan"
            if (si * 7 + j) % 11 == 0:
                kind = "dim"
            base_mat = M["cubeglow_amber"] if kind == "amber" else (M["cube_dim"] if kind == "dim" else M["cubeglow_cyan"])
            cm = base_mat.copy()
            cm.name = "cube_core_%d_%d" % (si, j)
            root = empty("cube_%d_%d" % (si, j), (x, y, z + 0.014 + CUBE / 2))
            shell = box("cube_shell_%d_%d" % (si, j), (CUBE, CUBE, CUBE), (0, 0, 0), mat=M["glass_cube"], bevel=0.012)
            parent(shell, root)
            inner = ico("cube_core_%d_%d" % (si, j), 0.044, (0, 0, 0), mat=cm, sub=1)
            parent(inner, root)
            cap = box("cube_cap_%d_%d" % (si, j), (0.085, 0.085, 0.012), (0, 0, CUBE / 2 + 0.006), mat=M["brass"], bevel=0.004)
            parent(cap, root)
            S["cubes"].append({"root": root, "mat": cm, "inner": inner, "shelf": si, "slot": j,
                               "base": Vector((x, y, z + 0.014 + CUBE / 2)), "kind": kind, "seed": rng.random()})
    # three fresh memory cubes that glide onto the shelf in D4
    S["new"] = []
    for i, slot in enumerate((2, 3, 4)):
        target = Vector((x, SLOT_Y[slot], SHELF_Z[1] + 0.014 + CUBE / 2))
        nm = (M["cubeglow_amber"] if i == 0 else M["cubeglow_cyan"]).copy()
        nm.name = "newcube_mat_%d" % i
        root = empty("newcube_%d" % i, target)
        parent(box("newcube_shell_%d" % i, (CUBE, CUBE, CUBE), (0, 0, 0), mat=M["glass_cube"], bevel=0.012), root)
        parent(ico("newcube_core_%d" % i, 0.046, (0, 0, 0), mat=nm, sub=1), root)
        parent(box("newcube_cap_%d" % i, (0.085, 0.085, 0.012), (0, 0, CUBE / 2 + 0.006), mat=M["brass"], bevel=0.004), root)
        S["new"].append({"root": root, "mat": nm, "target": target})
    return S


def overflow_points():
    cx, cy = TANK
    a = rad(OVERFLOW_ANG)
    dx, dy = math.cos(a), math.sin(a)
    pts = []
    for rr, zz in ((0.36, RIM_Z + 0.02), (0.50, RIM_Z + 0.025), (0.565, RIM_Z - 0.01), (0.585, RIM_Z - 0.18),
                   (0.60, 1.55), (0.61, 0.95), (0.64, 0.45), (0.76, 0.08)):
        pts.append((cx + rr * dx, cy + rr * dy, zz))
    return pts


def build_tank(M):
    T = {}
    cx, cy = TANK
    cyl_seg("tank_base", 0.60, 0.0, 0.22, cx, cy, mat=M["steel_dark"], verts=48, bevel=0.03)
    cyl_seg("tank_base_ring", 0.55, 0.2, 0.26, cx, cy, mat=M["brass"], verts=48, bevel=0.012)
    torus("tank_cap", TANK_R + 0.01, 0.065, (cx, cy, RIM_Z + 0.06), mat=M["steel_dark"], major=64, minor=12)
    for k in range(3):
        a = rad(30 + k * 120)
        cyl("tank_rod%d" % k, 0.022, 1.98, (cx + 0.575 * math.cos(a), cy + 0.575 * math.sin(a), 1.2), mat=M["steel_mid"], verts=12)
    T["glass"] = open_cyl("tank_glass", TANK_R, 0.24, RIM_Z, cx, cy, M["glass"], verts=72)
    # liquid body (unit cylinder scaled in Z by the rig)
    T["liquid"] = unit_cyl("tank_liquid", LIQ_R, M["liquid"], verts=56)
    T["liquid"].location = (cx, cy, LIQ_Z0)
    T["liquid"].scale = (1, 1, LIQ_H * 0.4)
    # surface ring parented to an empty that rides the liquid level
    top = empty("liquid_top", (cx, cy, LIQ_Z0 + LIQ_H * 0.4))
    T["top"] = top
    parent(torus("liquid_surface", LIQ_R - 0.008, 0.016, (0, 0, 0), mat=M["liquid_surface"], major=56, minor=8), top)
    parent(torus("liquid_surface2", LIQ_R - 0.10, 0.009, (0, 0, 0.002), mat=M["liquid_surface"], major=48, minor=8), top)
    # feed pipe + elbow to the wall
    cyl("tank_pipe", 0.095, 1.1, (cx, cy, 2.78), mat=M["steel_mid"], verts=24, bevel=0.01)
    torus("tank_pipe_flange", 0.13, 0.03, (cx, cy, 3.26), mat=M["steel_dark"], major=28, minor=8)
    cyl("tank_pipe_side", 0.095, 1.0, (cx + 0.42, cy, 3.26), rot=(0, rad(90), 0), mat=M["steel_mid"], verts=24)
    torus("tank_pipe_elbow", 0.14, 0.07, (cx, cy, 3.26), mat=M["steel_dark"], major=24, minor=10)
    # bubbles
    T["bubbles"] = []
    rng = random.Random(5)
    for i in range(16):
        b = sphere("bubble_%d" % i, rng.uniform(0.016, 0.034), (cx + rng.uniform(-0.36, 0.36), cy + rng.uniform(-0.36, 0.36), 0.4),
                   mat=M["liquid_surface"], seg=10, rings=6)
        T["bubbles"].append({"o": b, "ph": rng.random(), "dx": b.location.x - cx, "dy": b.location.y - cy, "r": b.dimensions.x / 2})
    # falling tokens
    T["tokens"] = []
    tok_mat = M["orb"].copy()
    tok_mat.name = "token_mat"
    T["token_mat"] = tok_mat
    for i in range(8):
        o = box("token_%d" % i, (0.048, 0.048, 0.048), (cx + rng.uniform(-0.32, 0.32), cy + rng.uniform(-0.32, 0.32), 2.1),
                rot=(rng.random(), rng.random(), rng.random()), mat=tok_mat, bevel=0.006)
        T["tokens"].append({"o": o, "ph": i / 8.0, "dx": o.location.x - cx, "dy": o.location.y - cy, "rot": rng.random() * 6})
    # overflow ribbon, droplets, puddle
    pts = overflow_points()
    T["overflow"] = tube("overflow_ribbon", pts, 0.062, M["spill"], res=4)
    T["overflow"].data.bevel_factor_mapping_end = "SPLINE"
    T["overflow"].data.bevel_factor_end = 0.0
    T["drops"] = []
    for i in range(8):
        d = sphere("spill_drop_%d" % i, 0.028, (pts[2][0], pts[2][1], RIM_Z - 0.1), mat=M["spill"], seg=10, rings=6)
        T["drops"].append({"o": d, "ph": i / 8.0})
    pcx, pcy = cx + 0.88 * math.cos(rad(OVERFLOW_ANG)), cy + 0.88 * math.sin(rad(OVERFLOW_ANG))
    T["puddle"] = sphere("spill_puddle", 1.0, (pcx, pcy, 0.012), mat=M["puddle"], seg=40, rings=8, scale=(0.001, 0.001, 0.001))
    T["puddle_glow"] = sphere("spill_puddle_glow", 1.0, (pcx, pcy, 0.018), mat=M["spill"], seg=32, rings=8, scale=(0.001, 0.001, 0.001))
    # gauge on its own post, right-front of the tank, facing the camera
    gx, gy, gz = 3.05, 2.45, 1.45
    cyl_seg("gauge_post", 0.05, 0.0, 1.26, gx, gy, mat=M["steel_dark"], verts=20, bevel=0.01)
    box("gauge_foot", (0.26, 0.26, 0.05), (gx, gy, 0.025), mat=M["steel_dark"], bevel=0.012)
    gn = Vector((-0.55, -0.83, 0.06)).normalized()
    gq = gn.to_track_quat("Z", "Y").to_euler()
    ge = empty("gauge_root", (gx, gy - 0.06, gz))
    ge.rotation_euler = gq
    T["gauge"] = ge
    parent(cyl("gauge_body", 0.185, 0.075, (0, 0, 0), mat=M["steel_dark"], verts=36, bevel=0.012), ge)
    parent(cyl("gauge_face", 0.155, 0.012, (0, 0, 0.042), mat=M["gauge_face"], verts=36), ge)
    parent(box("gauge_redzone", (0.10, 0.022, 0.006), (0.085, 0.085, 0.05), rot=(0, 0, rad(40)), mat=M["gauge_red"]), ge)
    for k in range(9):
        a = rad(-120 + k * 30)
        parent(box("gauge_tick%d" % k, (0.01, 0.03, 0.005), (0.125 * math.sin(a), 0.125 * math.cos(a), 0.05), rot=(0, 0, -a), mat=M["gauge_black"]), ge)
    nv = empty("gauge_needle", (0, 0, 0.058))
    parent(nv, ge)
    T["needle"] = nv
    parent(box("gauge_needle_arm", (0.014, 0.13, 0.007), (0, 0.055, 0.0), mat=M["gauge_red"]), nv)
    parent(cyl("gauge_needle_hub", 0.022, 0.02, (0, 0, 0), mat=M["gauge_black"], verts=16), nv)
    # steam puffs that rise from the spill during overflow
    T["steam"] = []
    for i in range(7):
        s = sphere("steam_%d" % i, 0.05, (pcx + rng.uniform(-0.3, 0.3), pcy + rng.uniform(-0.25, 0.2), 0.4), mat=M["spill"].copy(), seg=12, rings=8)
        T["steam"].append({"o": s, "ph": i / 7.0, "dx": rng.uniform(-0.22, 0.22), "dy": rng.uniform(-0.2, 0.1)})
    return T


STATION_SIGN = {  # post foot (x, y), plate centre z
    "ACT": (-2.32, 3.62, 1.52),
    "OBSERVE": (-0.66, 2.02, 1.52),
    "REPEAT": (2.02, 4.22, 1.62),
    "PLAN": (1.05, 4.62, 2.62),
}


def build_track(M):
    K = {}
    cx, cy = TRACK_C
    rx, ry, z = TRACK_RX, TRACK_RY, TRACK_Z
    tube("rail_outer", ellipse_pts(cx, cy, rx + 0.075, ry + 0.075, z), 0.022, M["steel_bright"], cyclic=True, res=3)
    tube("rail_inner", ellipse_pts(cx, cy, rx - 0.075, ry - 0.075, z), 0.022, M["steel_bright"], cyclic=True, res=3)
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        tx, ty = -rx * math.sin(a), ry * math.cos(a)
        rot = math.atan2(ty, tx)
        box("sleeper_%d" % i, (0.06, 0.34, 0.034), (px, py, z - 0.048), rot=(0, 0, rot), mat=M["steel_dark"], bevel=0.008)
    for i in range(8):
        a = rad(22 + i * 45)
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        cyl_seg("track_post_%d" % i, 0.028, 0.0, z - 0.06, px, py, mat=M["steel_dark"], verts=12)
        cyl_seg("track_foot_%d" % i, 0.10, 0.0, 0.035, px, py, mat=M["steel_dark"], verts=16)
        box("track_gusset_%d" % i, (0.02, 0.14, 0.14), (px, py - 0.07, z - 0.13), rot=(rad(35), 0, 0), mat=M["steel_dark"], bevel=0.006)
    # trolley
    tr = empty("trolley", (cx, cy + ry, z + 0.085))
    K["trolley"] = tr
    parent(box("trolley_chassis", (0.20, 0.30, 0.05), (0, 0, 0), mat=M["steel_dark"], bevel=0.012), tr)
    for sx in (-1, 1):
        for sy in (-1, 1):
            parent(cyl("trolley_wheel_%d_%d" % (sx, sy), 0.045, 0.03, (sx * 0.09, sy * 0.10, -0.055), rot=(0, rad(90), 0), mat=M["brass"], verts=18), tr)
    parent(torus("trolley_clamp", 0.105, 0.02, (0, 0, 0.07), rot=(rad(90), 0, 0), mat=M["steel_mid"], major=28, minor=8), tr)
    parent(cyl("trolley_capsule", 0.095, 0.34, (0, 0, 0.085), rot=(rad(90), 0, 0), mat=M["glass"], verts=32), tr)
    for sy in (-1, 1):
        parent(cyl("trolley_cap_%d" % sy, 0.062, 0.05, (0, sy * 0.17, 0.085), rot=(rad(90), 0, 0), mat=M["brass"], verts=24, bevel=0.008), tr)
    tc_mat = M["orb"].copy()
    tc_mat.name = "trolley_core_mat"
    K["core_mat"] = tc_mat
    parent(ico("trolley_core", 0.055, (0, 0, 0.085), mat=tc_mat, sub=2), tr)
    # station signs + indicator lamps
    K["stations"] = {}
    for name, (sx, sy, sz) in STATION_SIGN.items():
        post_top = sz - 0.10 if name != "PLAN" else sz - 0.12
        cyl_seg("st_post_%s" % name, 0.028, 0.0, post_top, sx, sy, mat=M["steel_dark"], verts=12)
        cyl_seg("st_foot_%s" % name, 0.10, 0.0, 0.035, sx, sy, mat=M["steel_dark"], verts=16)
        box("st_plate_%s" % name, (0.56, 0.035, 0.19), (sx, sy, sz), mat=M["steel_dark"], bevel=0.012)
        sm = M["station"].copy()
        sm.name = "station_mat_%s" % name
        t = txt("st_text_%s" % name, name, 0.135, (sx, sy - 0.022, sz), rot=(rad(90), 0, 0), mat=sm, extrude=0.003)
        lamp = sphere("st_lamp_%s" % name, 0.042, (sx, sy - 0.03, sz + 0.155), mat=sm, seg=16, rings=8)
        K["stations"][name] = {"mat": sm, "text": t, "lamp": lamp, "pos": (sx, sy, sz)}
    # brake gate at the front, just before OBSERVE
    a = rad(258)
    gx, gy = cx + rx * math.cos(a), cy + ry * math.sin(a)
    tx, ty = -rx * math.sin(a), ry * math.cos(a)
    tang = math.atan2(ty, tx)
    gate = empty("brake_gate", (gx, gy, z + 0.16))
    gate.rotation_euler = (0, 0, tang)
    K["brake"] = gate
    # local +Y points outward from track; hinge at outer end, arm reaches inward (local -Y)
    parent(cyl("brake_post", 0.03, 0.34, (0, 0.17, -0.06), mat=M["steel_dark"], verts=12), gate)
    arm = empty("brake_arm", (0, 0.19, 0))
    parent(arm, gate)
    K["brake_arm"] = arm
    box("brake_bar", (0.05, 0.52, 0.05), (0, -0.24, 0), mat=M["paint_orange"], bevel=0.01).parent = arm
    torus("brake_led", 0.028, 0.008, (0, 0.19, 0), rot=(rad(90), 0, 0), mat=M["gauge_red"], major=16, minor=6).parent = gate
    # observe sensor on a post, aimed at the front of the track
    sp = Vector((0.82, 1.92, 1.12))
    cyl_seg("sensor_post", 0.03, 0.0, 1.02, sp.x, sp.y, mat=M["steel_dark"], verts=12)
    cyl_seg("sensor_foot", 0.11, 0.0, 0.035, sp.x, sp.y, mat=M["steel_dark"], verts=16)
    tgt = Vector((cx, cy - ry, z + 0.16))
    d = (tgt - sp).normalized()
    q = d.to_track_quat("-Y", "Z").to_euler()
    head = empty("sensor_head", sp)
    head.rotation_euler = q
    box("sensor_box", (0.13, 0.22, 0.11), (0, 0.02, 0), mat=M["paint_grey"], bevel=0.014).parent = head
    cyl("sensor_lens", 0.05, 0.07, (0, -0.10, 0), rot=(rad(90), 0, 0), mat=M["steel_dark"], verts=20).parent = head
    cyl("sensor_glass", 0.04, 0.02, (0, -0.135, 0), rot=(rad(90), 0, 0), mat=M["led_cyan"], verts=20).parent = head
    K["sensor"] = head
    # dust motes
    K["dust"] = []
    rng = random.Random(21)
    for i in range(34):
        p = (rng.uniform(-2.5, 2.7), rng.uniform(-0.4, 4.9), rng.uniform(0.25, 4.1))
        o = ico("dust_%d" % i, rng.uniform(0.0035, 0.0075), p, mat=M["dust"], sub=1)
        K["dust"].append({"o": o, "base": Vector(p), "ph": rng.random() * 6.28, "sp": rng.uniform(0.25, 0.7)})
    return K
