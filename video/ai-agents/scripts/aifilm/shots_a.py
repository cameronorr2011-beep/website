"""Shots D1-D4b: wake, machine wide, tool pick, result return, memory save, memory forget."""
from __future__ import annotations

import math

from .const import *
from .rig import CYAN, RED, AMBER, lerp, lerp3, clamp, smooth, seg, rad


def qbez(a, c, b, v):
    return tuple((1 - v) ** 2 * a[i] + 2 * (1 - v) * v * c[i] + v * v * b[i] for i in range(3))


def D1(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((1.62, 0.85, 1.86), (1.22, 1.58, 2.06), u), (0.02, 3.50, 2.16), lens=50, fstop=2.0)
    g.set_arm((1.08, 1.22, 1.12), open_=0.15, mode="rest")
    ign = seg(t, 0.32, 0.82)
    flick = 1.0
    if 0.32 < t < 1.15:
        flick = 0.5 + 0.5 * abs(math.sin(t * 41.0)) + 0.2 * math.sin(t * 19.0)
    s = ign * (10.5 + 4.5 * math.sin(t * 3.0)) * flick
    g.set_core(max(0.0, s), CYAN, 95 * ign)
    g.set_rings(t, fast=0.3 + 1.4 * ign)
    g.set_port(CYAN, 0.3 + 2.2 * ign)
    g.set_trolley(90, 0.4 + 3.2 * ign, (1.0, 0.62, 0.2))
    g.set_cubes(0.10 + 0.30 * ign, t)
    g.set_liquid(0.45, 0.0, t, tokens=False)
    g.set_gauge(0.35)
    for n in g.tool_names:
        g.tool_glow(n, 0.3 + 1.8 * ign)


def D2(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((0.62, -3.45, 1.62), (0.40, -3.00, 1.74), u), lerp3((0.15, 3.10, 1.86), (0.08, 3.10, 1.80), u), lens=42, fstop=2.8)
    g.set_core(10.5 + 1.8 * math.sin(t * 3.1), CYAN, 80)
    g.set_rings(t, fast=0.8)
    g.set_cubes(0.55, t)
    g.set_liquid(0.42, 0.0, t, tokens=True)
    g.set_gauge(0.38)
    g.set_trolley(90, 5.0, (1.0, 0.62, 0.2))
    g.set_stations({"PLAN": 0.6}, t)
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")


def D3a(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((-1.50, -1.50, 1.76), (-1.12, -1.22, 1.84), u), lerp3((-0.42, 1.92, 1.34), (-0.08, 2.18, 1.52), u), lens=34, fstop=2.6)
    hover = (-0.80, 1.45, 1.46)
    grab = (-0.80, 1.45, TOOL_TOP_Z)
    lift = (-0.52, 1.62, 1.88)
    ctrl = (0.36, 1.95, 2.42)
    if t < 0.5:
        T = lerp3(HOME, hover, smooth(t / 0.5)); open_ = 1.0; mode = "rest"; rp = 0.0
    elif t < 0.95:
        T = lerp3(hover, grab, smooth((t - 0.5) / 0.45)); open_ = 1.0; mode = "rest"; rp = 0.0
    elif t < 1.15:
        T = grab; open_ = 1.0 - smooth((t - 0.95) / 0.2); mode = "rest"; rp = 0.0
    elif t < 1.55:
        T = lerp3(grab, lift, smooth((t - 1.15) / 0.4)); open_ = 0.0; mode = "held"; rp = 0.0
    elif t < 2.80:
        v = smooth((t - 1.55) / 1.25)
        T = qbez(lift, ctrl, PORT, v); open_ = 0.0; mode = "held"; rp = v
    elif t < 3.0:
        T = PORT; open_ = smooth((t - 2.80) / 0.2); mode = "docked"; rp = 1.0
    else:
        T = lerp3(PORT, HOME, smooth((t - 3.0) / 0.8)); open_ = 1.0; mode = "docked"; rp = 1.0
    g.set_arm(T, open_=open_, tool="SEARCH", mode=mode, rot_prog=rp)
    g.tool_glow("SEARCH", 2.2 + 3.0 * (1.0 if mode == "held" else 0.0) + 1.2 * (1.0 if mode == "docked" else 0.0))
    g.set_core(10.0 + 1.5 * math.sin(t * 3.0), CYAN, 78)
    g.set_rings(t, fast=0.9)
    g.set_port(CYAN, 2.2 + 1.6 * (1.0 if mode == "docked" else 0.0))
    g.set_trolley(90, 5.5, (1.0, 0.62, 0.2))
    g.set_stations({"ACT": 0.65}, t)
    g.set_cubes(0.5, t)
    g.set_liquid(0.43, 0.0, t, tokens=True)


def D3b(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((1.68, 0.62, 1.92), (1.36, 1.16, 2.02), u), (0.24, 3.16, 2.00), lens=32, fstop=2.2)
    g.set_arm(HOME, open_=1.0, tool="SEARCH", mode="docked", rot_prog=1.0)
    # result packet pops out of the docked tool and flies into the core
    p0 = (PORT[0] + 0.05, PORT[1] - 0.10, PORT[2] + 0.02)
    ctrl = (1.02, 3.02, 2.38)
    if 0.30 <= t <= 1.15:
        v = smooth((t - 0.30) / 0.85)
        g.set_orb(qbez(p0, ctrl, CORE, v), 14.0 * (0.6 + 0.4 * math.sin(t * 40) ** 2))
    elif 1.15 < t < 1.5:
        v = (t - 1.15) / 0.35
        g.set_orb(CORE, 12.0 * (1 - v))
    else:
        g.set_orb((0, 0, 0), 0.0)
    hit = t >= 1.15
    flare = 22.0 * math.exp(-max(0.0, t - 1.15) / 0.30) if hit else 0.0
    g.set_core(10.0 + 1.5 * math.sin(t * 3.0) + flare, CYAN, 80 + 90 * (flare / 22.0))
    g.set_rings(t, fast=1.0 + 2.5 * (flare / 22.0))
    g.set_port((1.0, 0.75, 0.35) if t < 0.9 else CYAN, 2.6 + 2.4 * (1.0 if t > 1.15 else 0.0))
    g.tool_glow("SEARCH", 3.6 - 2.2 * seg(t, 1.1, 1.6), (1.0, 0.82, 0.5))
    g.set_trolley(90, 5.5, (1.0, 0.62, 0.2))
    g.set_stations({"ACT": 0.55}, t)
    g.set_cubes(0.5, t)
    g.set_liquid(0.45, 0.0, t, tokens=True)


def D4(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((-0.78, 2.42, 2.40), (-0.98, 2.72, 2.56), u), lerp3((SH_X, 3.52, 2.40), (SH_X, 3.84, 2.52), u), lens=44, fstop=2.2)
    g.set_core(10.0, CYAN, 76)
    g.set_rings(t, fast=0.8)
    g.set_cubes(0.50, t)
    # the three new cubes glide onto shelf 1
    for i, nc in enumerate(g.S["new"]):
        o = nc["root"]; tgt = nc["target"]
        t0 = 0.22 + i * 0.52; dur = 0.88
        if t < t0:
            o.hide_render = True
            g.emis(nc["mat"], (0.35, 0.85, 1.0) if i else (1.0, 0.55, 0.2), 0.01)
            continue
        v = smooth((t - t0) / dur)
        o.hide_render = False
        o.location = (lerp(-1.42, tgt.x, v), tgt.y, tgt.z + 0.085 * math.sin(math.pi * v))
        o.rotation_euler = (0, 0, rad(24) * (1 - v))
        col = (1.0, 0.55, 0.2) if i == 0 else (0.35, 0.85, 1.0)
        s = 0.15 + 3.4 * v + (0.5 * math.sin(t * 6 + i) if v >= 0.999 else 0.0)
        g.emis(nc["mat"], col, s)
    g.set_liquid(0.44, 0.0, t, tokens=True)
    g.set_gauge(0.38)
    g.set_trolley(90, 5.0, (1.0, 0.62, 0.2))
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")
    g.L["shelf"].data.energy = 120.0
    g.L["fill"].data.energy = 50.0


def D4b(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((-0.88, 4.20, 2.84), (-0.70, 3.55, 2.72), u), lerp3((SH_X, 3.80, 2.50), (SH_X, 3.45, 2.44), u), lens=44, fstop=2.2)
    g.set_core(10.0, CYAN, 76)
    g.set_rings(t, fast=0.8)
    g.set_liquid(0.44, 0.0, t, tokens=True)
    g.set_gauge(0.38)
    g.set_trolley(90, 5.0, (1.0, 0.62, 0.2))
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")
    g.L["shelf"].data.energy = 130.0
    g.L["fill"].data.energy = 52.0
    cubes = g.S["cubes"]
    stale_targets = {(2, 2): 1.55, (2, 3): 1.80, (2, 4): 2.05, (1, 1): 1.30}
    for c in cubes:
        key = (c["shelf"], c["slot"])
        col = (1.0, 0.55, 0.2) if c["kind"] == "amber" else (0.35, 0.85, 1.0)
        if key in stale_targets:
            tf = stale_targets[key]
            dim = seg(t, 0.25 + 0.1 * (key[1] - 2), 0.9 + 0.1 * (key[1] - 2))
            s = lerp(1.6, 0.12, dim)
            g.emis(c["mat"], lerp3(col, (0.5, 0.48, 0.45), dim), s)
            if t >= tf and key != (1, 1):
                dt = t - tf
                o = c["root"]
                o.location = (c["base"].x, c["base"].y - 0.05 * dt, max(-0.6, c["base"].z - 2.6 * dt * dt))
                o.rotation_euler = (dt * 3.4, dt * 1.7, dt * 2.2)
                o.hide_render = (c["base"].z - 2.6 * dt * dt) < 0.03
            continue
        # the rest: a ranking wave later brightens the cubes worth keeping
        wave_t = 2.55 + clamp((4.7 - c["base"].y) * 0.42, 0.0, 1.0)
        boost = math.exp(-((t - wave_t) / 0.24) ** 2)
        keep = 1.0 if c["kind"] != "dim" else 0.5
        s = 0.62 + 1.9 * boost * keep
        g.emis(c["mat"], lerp3(col, (0.85, 0.95, 1.0), 0.35 * boost), s)
    # keep the new cubes from D4 docked on shelf 1
    for i, nc in enumerate(g.S["new"]):
        nc["root"].hide_render = False
        nc["root"].location = nc["target"]
        nc["root"].rotation_euler = (0, 0, 0)
        g.emis(nc["mat"], (1.0, 0.55, 0.2) if i == 0 else (0.35, 0.85, 1.0), 2.2 + 0.6 * math.sin(t * 4 + i))
    g.emis(g.S["led_mat"], (1.0, 0.6, 0.3), 3.2 + 2.0 * seg(t, 0.4, 1.2) - 1.2 * seg(t, 1.3, 2.2) + 1.6 * math.exp(-((t - 3.0) / 0.5) ** 2))


def D4c(g, t, d):
    """Shelf ranking: stale cubes dim and drop, then a bright wave keeps what helps."""
    u = smooth(t / d)
    g.set_cam(lerp3((-0.62, 2.35, 2.30), (-0.95, 3.15, 2.52), u), lerp3((SH_X, 3.50, 2.40), (SH_X, 3.98, 2.46), u), lens=42, fstop=2.2)
    g.set_core(10.0, CYAN, 76)
    g.set_rings(t, fast=0.8)
    g.set_liquid(0.44, 0.0, t, tokens=True)
    g.set_gauge(0.38)
    g.set_trolley(90, 5.0, (1.0, 0.62, 0.2))
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")
    g.L["shelf"].data.energy = 125.0
    g.L["fill"].data.energy = 50.0
    stale = {(2, 2), (2, 3), (2, 4), (1, 1), (0, 3), (3, 2)}
    for c in g.S["cubes"]:
        key = (c["shelf"], c["slot"])
        col = (1.0, 0.55, 0.2) if c["kind"] == "amber" else (0.35, 0.85, 1.0)
        if key in stale:
            dim = seg(t, 0.10, 0.75)
            tf = 1.05 + 0.22 * (key[1] % 3)
            g.emis(c["mat"], lerp3(col, (0.5, 0.48, 0.45), dim), lerp(0.8, 0.10, dim))
            o = c["root"]
            if t >= tf:
                dt = t - tf
                o.location = (c["base"].x, c["base"].y - 0.06 * dt, max(-0.6, c["base"].z - 2.8 * dt * dt))
                o.rotation_euler = (dt * 3.2, dt * 1.6, dt * 2.0)
                o.hide_render = (c["base"].z - 2.8 * dt * dt) < 0.03
            continue
        wave_t = 1.95 + clamp((4.7 - c["base"].y) * 0.36, 0.0, 0.9)
        boost = math.exp(-((t - wave_t) / 0.22) ** 2)
        keep = 1.0 if c["kind"] != "dim" else 0.55
        s = 0.55 + 2.0 * boost * keep
        g.emis(c["mat"], lerp3(col, (0.9, 0.97, 1.0), 0.4 * boost), s)
    for i, nc in enumerate(g.S["new"]):
        nc["root"].hide_render = False
        nc["root"].location = nc["target"]
        nc["root"].rotation_euler = (0, 0, 0)
        w = math.exp(-((t - (2.0 + 0.2 * i)) / 0.22) ** 2)
        col = (1.0, 0.55, 0.2) if i == 0 else (0.35, 0.85, 1.0)
        g.emis(nc["mat"], lerp3(col, (0.95, 0.98, 1.0), 0.4 * w), 0.7 + 2.4 * w)
    g.emis(g.S["led_mat"], (1.0, 0.6, 0.3), 2.2 + 2.5 * math.exp(-((t - 2.15) / 0.5) ** 2))
