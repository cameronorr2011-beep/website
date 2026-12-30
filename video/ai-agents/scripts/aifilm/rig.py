"""Per-frame procedural animation rig for the agent machine (no keyframes)."""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from .const import *
from .helpers import rad

CYAN = (0.22, 0.82, 1.0)
RED = (1.0, 0.14, 0.05)
AMBER = (1.0, 0.52, 0.12)
HOT = (1.0, 0.22, 0.04)
STATION_COL = (0.3, 0.9, 1.0)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def seg(t, t0, t1):
    """0..1 smoothstep between t0 and t1 seconds."""
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return smooth((t - t0) / (t1 - t0))


def lerp3(a, b, t):
    return tuple(lerp(a[i], b[i], t) for i in range(3))


class Rig:
    def __init__(self, M, R, C, B, A, S, T, K, L, cam, cam_target, world, fonts):
        self.M, self.R, self.C, self.B, self.A, self.S, self.T, self.K, self.L = M, R, C, B, A, S, T, K, L
        self.cam, self.cam_target, self.world = cam, cam_target, world
        self.fonts = fonts
        self.tool_names = list(TOOL_X.keys())
        self.dock_euler = Vector(PORT_N).normalized().to_track_quat("-Y", "Z").to_euler()
        self.dust = K["dust"]

    # ------------------------------------------------------------------ materials
    def emis(self, mat, color=None, strength=None):
        b = mat.node_tree.nodes.get("Principled BSDF")
        if color is not None:
            b.inputs["Emission Color"].default_value = (color[0], color[1], color[2], 1.0)
        if strength is not None:
            b.inputs["Emission Strength"].default_value = strength

    # ------------------------------------------------------------------ camera
    def set_cam(self, pos, look, lens=32.0, fstop=2.2, focus=None, roll=0.0):
        self.cam.location = Vector(pos)
        self.cam_target.location = Vector(look)
        self.cam.data.lens = lens
        self.cam.data.dof.aperture_fstop = fstop
        self.cam.data.dof.focus_object = focus if focus is not None else self.cam_target
        self.cam_target.rotation_euler = (0, 0, 0)
        self.cam.rotation_euler = (0, 0, 0)
        if roll:
            self.cam.rotation_euler = (0, roll, 0)

    # ------------------------------------------------------------------ core
    def set_core(self, strength, color=CYAN, light=60.0):
        pm = self.M["core_plasma"]
        pm.node_tree.nodes["GAIN"].inputs[1].default_value = strength * 0.072
        ramp = pm.node_tree.nodes["RAMP"].color_ramp
        hot = (color[0] * 0.55 + 0.45, color[1] * 0.55 + 0.45, color[2] * 0.55 + 0.45, 1.0)
        deep = (color[0] * 0.03, color[1] * 0.07, color[2] * 0.22, 1.0)
        midc = (color[0] * 0.25, color[1] * 0.72, color[2] * 0.95, 1.0)
        ramp.elements[0].color = deep
        ramp.elements[1].color = midc
        ramp.elements[2].color = hot
        self.emis(self.M["core_hot"], (min(1.0, color[0] * 0.4 + 0.6), min(1.0, color[1] * 0.4 + 0.6), min(1.0, color[2] * 0.4 + 0.6)), strength * 0.16)
        self.C["hot"].scale = (1.0 + 0.12 * math.sin(strength * 1.7),) * 3
        self.C["light"].data.energy = light
        self.C["light"].data.color = color

    def set_rings(self, t, fast=1.0, offset=0.0):
        r0, r1 = self.C["rings"]
        r0.rotation_euler = (r0["tilt_x"], r0["tilt_y"], offset + t * 1.15 * fast)
        r1.rotation_euler = (r1["tilt_x"], r1["tilt_y"], -offset * 1.3 - t * 0.85 * fast + 0.7)

    def set_port(self, color=(0.3, 0.9, 1.0), strength=3.0):
        self.emis(self.C["port_glow"].data.materials[0], color, strength)

    # ------------------------------------------------------------------ arm + tools
    def _ik(self, target):
        ax, ay, _ = ARM_BASE
        tx, ty, tz = target
        dx, dy = tx - ax, ty - ay
        yaw = math.atan2(-dx, dy)
        r = math.hypot(dx, dy)
        dz = tz - SH_Z
        d = clamp(math.hypot(r, dz), abs(L1 - L2E) + 0.02, L1 + L2E - 0.01)
        alpha = math.atan2(dz, r)
        c1 = clamp((L1 * L1 + d * d - L2E * L2E) / (2 * L1 * d), -1.0, 1.0)
        beta = alpha + math.acos(c1)
        c2 = clamp((L1 * L1 + L2E * L2E - d * d) / (2 * L1 * L2E), -1.0, 1.0)
        gamma = math.acos(c2)
        return yaw, beta, -(math.pi - gamma)

    def set_arm(self, target, open_=0.0, tool=None, mode="rest", rot_prog=0.0):
        """mode: rest | held | docked. tool: name of the tool this frame."""
        yaw, beta, elbow = self._ik(target)
        self.A["yaw"].rotation_euler = (0, 0, yaw)
        self.A["sh"].rotation_euler = (beta, 0, 0)
        self.A["el"].rotation_euler = (elbow, 0, 0)
        for i, s in enumerate((-1, 1)):
            self.A["fingers"][i].location.x = s * (0.075 + open_ * 0.045)
        bpy.context.view_layer.update()
        socket = self.A["socket"].matrix_world.translation.copy()
        for name, td in self.B["tools"].items():
            root = td["root"]
            if name != tool:
                root.location = (TOOL_X[name], TOOL_Y, TOOL_TOP_Z)
                root.rotation_euler = (0, 0, 0)
            elif mode == "rest":
                root.location = (TOOL_X[name], TOOL_Y, TOOL_TOP_Z)
                root.rotation_euler = (0, 0, 0)
            elif mode == "held":
                root.location = socket
                e = self.dock_euler
                root.rotation_euler = (e.x * rot_prog, e.y * rot_prog, e.z * rot_prog)
            elif mode == "docked":
                root.location = PORT
                root.rotation_euler = self.dock_euler
        return socket

    def tool_glow(self, name, strength, color=(1.0, 0.9, 0.78)):
        self.emis(self.B["tools"][name]["label_mat"], color, strength)

    def set_orb(self, loc, strength, color=(1.0, 0.86, 0.55)):
        o = self.C["orb"]
        o.location = Vector(loc)
        o.hide_render = strength <= 0.01
        self.emis(o.data.materials[0], color, max(strength, 0.01))

    # ------------------------------------------------------------------ memory shelf
    def set_cubes(self, base_glow=0.45, t=0.0):
        for c in self.S["cubes"]:
            c["root"].location = c["base"]
            c["root"].rotation_euler = (0, 0, 0)
            c["root"].scale = (1, 1, 1)
            c["root"].hide_render = False
            if c["kind"] == "dim":
                col, s = (0.5, 0.48, 0.45), base_glow * 0.35
            elif c["kind"] == "amber":
                col = (1.0, 0.55, 0.2)
                s = base_glow * (0.85 + 0.15 * math.sin(t * 1.3 + c["seed"] * 6))
            else:
                col = (0.35, 0.85, 1.0)
                s = base_glow * (0.85 + 0.15 * math.sin(t * 1.1 + c["seed"] * 6))
            self.emis(c["mat"], col, s)
        self.emis(self.S["led_mat"], (1.0, 0.6, 0.3), 3.5 * base_glow + 1.0)

    # ------------------------------------------------------------------ tank
    def set_liquid(self, level, temp=0.0, t=0.0, tokens=True, tok_speed=1.0):
        T = self.T
        level = clamp(level)
        h = max(0.02, LIQ_H * level)
        T["liquid"].scale = (1, 1, h)
        T["top"].location = (TANK[0], TANK[1], LIQ_Z0 + h)
        col = lerp3((1.0, 0.44, 0.07), (1.0, 0.17, 0.025), temp)
        lm = self.M["liquid"]
        lm.node_tree.nodes["GAIN"].inputs[1].default_value = 0.42 + level * 0.42 + temp * 0.55
        self.emis(lm, col, None)
        self.emis(self.M["liquid_surface"], lerp3((1.0, 0.72, 0.3), (1.0, 0.35, 0.1), temp), 1.3 + temp * 0.7)
        self.L["tank"].data.energy = (10.0 + 32.0 * level) * (1.0 - 0.1 * temp)
        self.L["tank"].data.color = lerp3((1.0, 0.55, 0.2), (1.0, 0.3, 0.1), temp)
        self.L["tank"].location = (TANK[0], TANK[1], LIQ_Z0 + h * 0.55)
        # bubbles
        for b in T["bubbles"]:
            if not tokens:
                b["o"].hide_render = True
                continue
            b["o"].hide_render = False
            u = (b["ph"] + t * 0.55) % 1.0
            z = LIQ_Z0 + 0.03 + u * max(0.05, h - 0.08)
            wob = 0.03 * math.sin(t * 2.1 + b["ph"] * 12)
            b["o"].location = (TANK[0] + b["dx"] * 0.9 + wob, TANK[1] + b["dy"] * 0.9 + wob, z)
            s = b["r"] / 0.03
            b["o"].scale = (s, s, s)
        # tokens
        for tk in T["tokens"]:
            o = tk["o"]
            if not tokens:
                o.hide_render = True
                continue
            o.hide_render = False
            u = (tk["ph"] + t * 0.48 * tok_speed) % 1.0
            ztop = 2.14
            zlow = max(0.42, LIQ_Z0 + h - 0.04)
            o.location = (TANK[0] + tk["dx"], TANK[1] + tk["dy"], ztop - (u ** 1.3) * (ztop - zlow))
            o.rotation_euler = (t * 0.8 + tk["rot"], t * 0.5 + tk["rot"], tk["rot"])
        self.emis(T["token_mat"], (1.0, 0.78, 0.42), 1.7 if tokens else 0.3)

    def set_gauge(self, v):
        self.T["needle"].rotation_euler = (0, 0, rad(55 - 97 * v))
        hot = clamp((v - 0.86) / 0.2)
        self.emis(self.M["gauge_face"], lerp3((0.92, 0.86, 0.72), (1.0, 0.6, 0.42), hot), 0.5 + 0.35 * clamp(v) + 0.5 * hot)

    def set_overflow(self, amount, t=0.0):
        T = self.T
        amount = clamp(amount)
        cu = T["overflow"].data
        cu.bevel_factor_end = max(0.001, amount)
        T["overflow"].hide_render = amount <= 0.01
        self.emis(self.M["spill"], (1.0, 0.35, 0.06), 0.9 + 0.8 * amount)
        pts = None
        from .build_extra import overflow_points
        pts = overflow_points()
        lip = Vector(pts[2])
        for i, d in enumerate(T["drops"]):
            o = d["o"]
            if amount < 0.2:
                o.hide_render = True
                continue
            o.hide_render = False
            u = (d["ph"] + t * 1.25) % 1.0
            # fall from lip outward and down to the floor
            idx = min(len(pts) - 2, int(u * (len(pts) - 2)))
            fr = u * (len(pts) - 2) - idx
            p = Vector(pts[idx]).lerp(Vector(pts[idx + 1]), fr)
            o.location = (p.x + 0.02 * math.sin(u * 20 + i), p.y, max(0.04, p.z))
            s = 0.7 + 0.6 * (1 - u)
            o.scale = (s, s, s * 1.4)
        sc = amount
        T["puddle"].scale = (0.92 * sc, 0.68 * sc, 0.001)
        T["puddle_glow"].scale = (0.5 * sc, 0.36 * sc, 0.001)
        for s in T["steam"]:
            o = s["o"]
            if amount < 0.3:
                o.hide_render = True
                continue
            o.hide_render = False
            u = (s["ph"] + t * 0.35) % 1.0
            fade = math.sin(math.pi * u)
            o.location = (T["puddle"].location.x + s["dx"] + 0.10 * u, T["puddle"].location.y + s["dy"] - 0.06 * u, 0.2 + u * 1.5)
            k = 0.35 + 0.9 * u
            o.scale = (k * fade + 0.001, k * fade + 0.001, k * fade + 0.001)
            self.emis(o.data.materials[0], (1.0, 0.42, 0.1), 0.15 + 0.55 * amount * fade)
        self.L["alarm"].data.energy = 75.0 * max(0.0, amount - 0.12) * (0.72 + 0.28 * math.sin(t * 9.0))
        self.L["alarm"].data.color = lerp3((1.0, 0.5, 0.14), (1.0, 0.12, 0.05), clamp((amount - 0.5) * 2.0))

    # ------------------------------------------------------------------ loop track
    def set_trolley(self, theta_deg, glow=6.0, color=(1.0, 0.62, 0.2)):
        cx, cy = TRACK_C
        a = rad(theta_deg)
        x = cx + TRACK_RX * math.cos(a)
        y = cy + TRACK_RY * math.sin(a)
        self.K["trolley"].location = (x, y, TRACK_Z + 0.085)
        tx, ty = -TRACK_RX * math.sin(a), TRACK_RY * math.cos(a)
        self.K["trolley"].rotation_euler = (0, 0, math.atan2(-tx, ty))
        self.emis(self.K["core_mat"], color, glow)

    def set_stations(self, levels=None, t=0.0):
        levels = levels or {}
        for name, d in self.K["stations"].items():
            v = levels.get(name, 0.22)
            self.emis(d["mat"], STATION_COL if v > 0.6 else (0.35, 0.55, 0.65), 0.25 + v * (4.2 + 0.9 * math.sin(t * 6 + len(name))))

    def set_brake(self, closed):
        self.K["brake_arm"].rotation_euler = (rad(-82.0 * (1.0 - clamp(closed))), 0, 0)

    # ------------------------------------------------------------------ dust + lights
    def set_dust(self, t, drift=1.0):
        for d in self.dust:
            p = d["base"]
            o = d["o"]
            o.location = (p.x + 0.06 * math.sin(t * d["sp"] + d["ph"]) * drift,
                          p.y + 0.05 * math.cos(t * d["sp"] * 0.8 + d["ph"] * 1.7) * drift,
                          p.z + 0.07 * math.sin(t * d["sp"] * 0.6 + d["ph"] * 0.5) * drift)

    def reset(self, t=0.0):
        self.L["key"].data.energy = 130.0
        self.L["kick"].data.energy = 95.0
        self.L["fill"].data.energy = 34.0
        self.L["pend0"].data.energy = 150.0
        self.L["pend1"].data.energy = 95.0
        self.L["shelf"].data.energy = 42.0
        self.set_core(9.0, CYAN, 70.0)
        self.set_rings(t)
        self.set_port(CYAN, 2.5)
        self.set_cubes(0.45, t)
        self.set_liquid(0.45, 0.0, t, tokens=True)
        self.set_gauge(0.35)
        self.set_overflow(0.0, t)
        self.set_trolley(90.0, 6.0, (1.0, 0.62, 0.2))
        self.set_stations({}, t)
        self.set_brake(0.0)
        self.set_dust(t)
        self.L["alarm"].data.energy = 0.0
        self.set_arm(HOME, open_=0.35, tool=None, mode="rest")
        for n in self.tool_names:
            self.tool_glow(n, 2.2)
        self.set_orb((0, 0, 0), 0.0)
