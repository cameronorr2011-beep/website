"""Shots D5-D8: context tank fill, overflow, the loop, loop close, failure, fix, close."""
from __future__ import annotations

import math

from .const import *
from .rig import CYAN, RED, AMBER, lerp, lerp3, clamp, smooth, seg, rad


ARM_DOWN = (0.52, 1.70, 0.80)


def trolley_xy(theta_deg):
    a = rad(theta_deg)
    return TRACK_C[0] + TRACK_RX * math.cos(a), TRACK_C[1] + TRACK_RY * math.sin(a)


def D5(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((0.55, 0.52, 1.04), (0.40, 0.90, 1.28), u), lerp3((2.45, 3.05, 1.24), (2.45, 3.05, 1.50), u), lens=30, fstop=2.2)
    fill = seg(t, 0.10, 3.75)
    level = lerp(0.30, 0.94, fill)
    temp = 0.35 * seg(t, 2.9, 3.75)
    g.set_liquid(level, temp, t, tokens=True, tok_speed=1.15)
    g.set_gauge(lerp(0.30, 0.88, fill))
    g.set_overflow(0.0, t)
    g.set_core(10.0 + 1.4 * math.sin(t * 3.0), CYAN, 76)
    g.set_rings(t, fast=0.85)
    g.set_trolley(90, 5.0, (1.0, 0.62, 0.2))
    g.set_stations({"PLAN": 0.5, "REPEAT": 0.25 + 0.35 * fill}, t)
    g.set_cubes(0.5, t)
    g.set_arm(ARM_DOWN, open_=0.2, mode="rest")


def D5b(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((0.98, 0.30, 1.30), (1.05, 0.70, 1.62), u), lerp3((2.00, 2.85, 1.56), (2.25, 2.42, 1.72), u), lens=26, fstop=2.2)
    grow = seg(t, 0.0, 1.3)
    level = lerp(0.95, 0.985, grow)
    temp = lerp(0.35, 1.0, seg(t, 0.4, 1.7))
    g.set_liquid(level, temp, t, tokens=True, tok_speed=1.4)
    g.set_gauge(lerp(0.9, 1.06, seg(t, 0.5, 1.7)))
    g.set_overflow(seg(t, 0.45, 1.55), t)
    # the core browns out as the window jams
    jam = seg(t, 1.5, 2.5)
    fl = 1.0 - 0.5 * jam + 0.18 * jam * math.sin(t * 33.0) + 0.1 * jam * math.sin(t * 11.0)
    g.set_core(max(1.0, 10.0 * fl), lerp3(CYAN, (1.0, 0.38, 0.12), seg(t, 1.5, 2.6)), 76 * (1 - 0.45 * jam))
    g.set_rings(t, fast=0.85 - 0.5 * jam)
    g.set_trolley(90, 5.0 - 2.8 * jam, lerp3((1.0, 0.62, 0.2), (1.0, 0.18, 0.08), jam))
    g.set_stations({"REPEAT": 0.4}, t)
    g.set_cubes(0.42, t)
    g.set_arm(ARM_DOWN, open_=0.2, mode="rest")


def D6(g, t, d):
    u = smooth(t / d)
    ang = rad(lerp(-27.0, 13.0, u))
    R = lerp(6.35, 5.55, u)
    pos = (0.15 + R * math.sin(ang), 2.95 - R * math.cos(ang), lerp(1.72, 2.16, u))
    look = lerp3((0.14, 2.98, 1.78), (0.10, 2.98, 1.64), u)
    g.set_cam(pos, look, lens=28, fstop=2.8)
    theta = 90.0 + 360.0 * smooth(clamp((t - 0.12) / 3.85))
    g.set_trolley(theta, 7.5, (1.0, 0.68, 0.28))
    # VO word slams relative to shot start (54.40 s in the cut)
    flashes = {"PLAN": 2.19, "ACT": 2.75, "OBSERVE": 3.25, "REPEAT": 3.49}
    levels = {}
    for name, a_s in STATION_ANG.items():
        dth = ((theta - a_s + 180.0) % 360.0) - 180.0
        pulse = math.exp(-(dth / 20.0) ** 2)
        fl = math.exp(-((t - flashes[name]) / 0.17) ** 2)
        levels[name] = clamp(0.22 + 0.62 * pulse + 0.85 * fl)
    g.set_stations(levels, t)
    g.set_core(11.0 + 2.6 * math.sin(t * 3.4), CYAN, 86)
    g.set_rings(t, fast=1.15)
    g.set_cubes(0.6, t)
    g.set_liquid(0.5, 0.0, t, tokens=True)
    g.set_gauge(0.42)
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")


def D6b(g, t, d):
    u = smooth(t / d)
    theta = 190.0 + 110.0 * u
    tx, ty = trolley_xy(theta)
    a = rad(theta)
    ox, oy = TRACK_RX * math.cos(a), TRACK_RY * math.sin(a)
    cx = clamp(TRACK_C[0] + 1.95 * ox, -2.70, 2.62)
    cy = clamp(TRACK_C[1] + 1.95 * oy, 0.95, 4.60)
    g.set_cam((cx, cy, 1.62 + 0.05 * u), (tx, ty, 1.30), lens=34, fstop=2.2)
    # the capsule scans OBSERVE as it sweeps past the front of the loop
    scan = math.exp(-((t - 1.92) / 0.34) ** 2)
    col = lerp3((1.0, 0.6, 0.22), (0.45, 0.9, 1.0), clamp(scan))
    g.set_trolley(theta, 6.5 + 5.0 * scan + 1.0 * math.sin(t * 9) * scan, col)
    levels = {}
    for name, a_s in STATION_ANG.items():
        dth = ((theta - a_s + 180.0) % 360.0) - 180.0
        levels[name] = clamp(0.2 + 0.8 * math.exp(-(dth / 22.0) ** 2) + (0.6 * scan if name == "OBSERVE" else 0.0))
    g.set_stations(levels, t)
    g.set_core(10.5 + 2.0 * math.sin(t * 3.2) + 4.0 * scan, CYAN, 82 + 30 * scan)
    g.set_rings(t, fast=1.0 + 0.6 * scan)
    g.set_cubes(0.55, t)
    g.set_liquid(0.48, 0.0, t, tokens=True)
    g.set_gauge(0.4)
    g.set_port(CYAN, 2.5 + 2.5 * scan)
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")
    for n in g.tool_names:
        g.tool_glow(n, 1.6 + 1.6 * scan)


def D7(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((0.10, -1.45, 1.86), (0.28, -0.95, 1.78), u), lerp3((0.42, 2.95, 1.52), (0.46, 2.95, 1.50), u), lens=28, fstop=2.8)
    red = seg(t, 0.05, 0.7)
    fl = 0.72 + 0.28 * abs(math.sin(t * 17.0)) + 0.12 * math.sin(t * 7.3)
    g.set_core(max(1.0, (5.5 + 3.5 * abs(math.sin(t * 9.0))) * fl), lerp3(CYAN, RED, red), 40)
    g.set_rings(t, fast=0.3)
    g.set_liquid(0.985, 1.0, t, tokens=True, tok_speed=1.5)
    g.set_gauge(1.06)
    g.set_overflow(1.0, t)
    g.set_trolley(252.0, 7.5 + 2.5 * abs(math.sin(t * 8.0)), (1.0, 0.16, 0.07))
    g.set_brake(1.0)
    g.set_stations({}, t)
    g.set_cubes(0.2, t)
    g.set_arm(ARM_DOWN, open_=0.2, mode="rest")
    for n in g.tool_names:
        g.tool_glow(n, 0.6, (1.0, 0.5, 0.35))


def D7b(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((1.45, 0.45, 1.46), (0.72, -1.50, 2.18), u), lerp3((1.90, 2.92, 1.52), (0.12, 2.95, 1.70), u), lens=28, fstop=2.8)
    level = lerp(0.985, 0.58, seg(t, 0.10, 2.2))
    temp = 1.0 - seg(t, 0.10, 2.4)
    g.set_liquid(level, temp, t, tokens=True, tok_speed=1.0)
    g.set_overflow(1.0 - seg(t, 0.10, 1.0), t)
    g.set_gauge(lerp(1.06, 0.42, seg(t, 0.10, 2.0)))
    brake = 1.0 - seg(t, 2.40, 2.90)
    g.set_brake(brake)
    th = 252.0 if t < 2.95 else 252.0 + 150.0 * smooth((t - 2.95) / 0.85)
    cg = lerp3((1.0, 0.16, 0.07), (0.45, 0.9, 1.0), seg(t, 1.9, 2.5))
    g.set_trolley(th, 6.0 + 4.0 * seg(t, 1.9, 2.4), cg)
    cyan = seg(t, 1.85, 2.35)
    flash = 24.0 * math.exp(-((t - 2.1) / 0.28) ** 2) if t > 1.75 else 0.0
    g.set_core(8.0 + 2.0 * cyan + flash + 1.5 * math.sin(t * 3.2), lerp3((1.0, 0.4, 0.12), CYAN, cyan), lerp(44, 88, cyan))
    g.set_rings(t, fast=lerp(0.35, 1.25, cyan))
    g.set_port(CYAN, 2.5 + 2.0 * cyan)
    # shelf purge wave
    for c in g.S["cubes"]:
        col = (1.0, 0.55, 0.2) if c["kind"] == "amber" else (0.35, 0.85, 1.0)
        wt = 1.15 + clamp((4.7 - c["base"].y) * 0.45, 0.0, 1.0)
        w = math.exp(-((t - wt) / 0.2) ** 2)
        g.emis(c["mat"], col, 0.2 + 0.4 * cyan + 2.2 * w)
    for i, nc in enumerate(g.S["new"]):
        nc["root"].hide_render = False
        nc["root"].location = nc["target"]
        nc["root"].rotation_euler = (0, 0, 0)
        g.emis(nc["mat"], (1.0, 0.55, 0.2) if i == 0 else (0.35, 0.85, 1.0), 0.3 + 2.4 * cyan)
    g.emis(g.S["led_mat"], (1.0, 0.6, 0.3), 1.2 + 3.0 * cyan + 1.2 * math.exp(-((t - 2.0) / 0.5) ** 2))
    levels = {"ACT": 0.3 + 0.7 * math.exp(-((t - 3.1) / 0.35) ** 2),
              "OBSERVE": 0.3 + 0.7 * math.exp(-((t - 3.55) / 0.35) ** 2),
              "REPEAT": 0.3 + 0.55 * cyan, "PLAN": 0.45 + 0.4 * cyan}
    g.set_stations(levels, t)
    g.set_arm(ARM_DOWN, open_=0.2, mode="rest")
    for n in g.tool_names:
        g.tool_glow(n, lerp(0.6, 2.4, cyan))


def D8(g, t, d):
    u = smooth(t / d)
    g.set_cam(lerp3((0.62, -3.30, 1.90), (0.40, -4.45, 2.32), u), lerp3((0.10, 3.05, 1.86), (0.04, 3.05, 1.99), u), lens=30, fstop=2.8)
    theta = 118.0 + 336.0 * smooth(clamp(t / (d - 0.2)))
    g.set_trolley(theta, 8.0, (1.0, 0.7, 0.3))
    levels = {}
    for name, a_s in STATION_ANG.items():
        dth = ((theta - a_s + 180.0) % 360.0) - 180.0
        levels[name] = clamp(0.42 + 0.58 * math.exp(-(dth / 24.0) ** 2))
    g.set_stations(levels, t)
    g.set_core(11.5 + 2.2 * math.sin(t * 3.0), CYAN, 90)
    g.set_rings(t, fast=1.1)
    g.set_cubes(0.62, t)
    g.set_liquid(0.52, 0.0, t, tokens=True)
    g.set_gauge(0.42)
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")
    for i, nc in enumerate(g.S["new"]):
        nc["root"].hide_render = False
        nc["root"].location = nc["target"]
        nc["root"].rotation_euler = (0, 0, 0)
        g.emis(nc["mat"], (1.0, 0.55, 0.2) if i == 0 else (0.35, 0.85, 1.0), 2.6)


def D8b(g, t, d):
    """Hero orbit on the re-ignited core while the capsule races the whole loop."""
    u = smooth(t / d)
    ang = rad(lerp(28.0, -22.0, u))
    R = lerp(2.70, 2.30, u)
    pos = (CORE[0] + R * math.sin(ang), CORE[1] - R * math.cos(ang), lerp(1.95, 2.15, u))
    g.set_cam(pos, (CORE[0], CORE[1] - 0.05, CORE[2] - 0.03), lens=36, fstop=1.9)
    g.set_core(11.5 + 2.2 * math.sin(t * 3.4), CYAN, 92)
    g.set_rings(t, fast=1.6)
    g.set_port(CYAN, 3.4)
    g.set_cubes(0.6, t)
    g.set_liquid(0.5, 0.0, t, tokens=True)
    g.set_gauge(0.42)
    theta = 20.0 + 300.0 * u
    g.set_trolley(theta, 8.0, (0.55, 0.92, 1.0))
    levels = {}
    for name, a_s in STATION_ANG.items():
        dth = ((theta - a_s + 180.0) % 360.0) - 180.0
        levels[name] = clamp(0.35 + 0.65 * math.exp(-(dth / 26.0) ** 2))
    g.set_stations(levels, t)
    g.set_arm((1.12, 1.25, 1.12), open_=0.2, mode="rest")
    for i, nc in enumerate(g.S["new"]):
        nc["root"].hide_render = False
        nc["root"].location = nc["target"]
        nc["root"].rotation_euler = (0, 0, 0)
        g.emis(nc["mat"], (1.0, 0.55, 0.2) if i == 0 else (0.35, 0.85, 1.0), 2.6)
    for n in g.tool_names:
        g.tool_glow(n, 2.4)
