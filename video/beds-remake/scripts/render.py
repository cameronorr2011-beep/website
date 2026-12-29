#!/usr/bin/env python3
"""Frame renderer for "What Bed Are You Sleeping In?" (remake).

Each shot is a photographic plate with a depth map. Every frame is built from:
  1. a depth-parallax camera move (dolly / drift) on the plate          (cv2.remap)
  2. shot-specific atmosphere and light that really move:
       cliff  - drifting clouds and mist, rolling swell + sun glints on the sea, swaying grass, breathing sun glow
       rain   - pouring rain streaks outside the glass, droplets and running drops on the glass,
                two distant lightning flashes, breathing lamp glow
       aurora - flowing procedural aurora curtains + drifting sky, twinkling stars, falling snow, lantern glow
       neon   - flickering neon with pink/cyan glow, twinkling windows, rising steam, drizzle, breathing under-bed light
       desert - slowly rotating Milky Way, twinkling stars, two shooting stars, drifting sand dust, lantern glow
       lagoon - rippling water with moving caustics and glints, swaying canopy fabric, swaying palms
       home   - billowing curtain, shimmering sea outside the window, drifting dust motes in the sunbeam
       close  - the cliff plate again (slow pull back) with the same sea, cloud and sun motion
  3. soft bloom, vignette, film grain
  4. typography overlay from gfx.py

Usage:
  python3 render.py --still 0.6,4.5,9.0 --out /tmp/beds/test      # test stills (JPEG)
  python3 render.py --all --workers 4 --out /tmp/beds/frames      # full film frames f_00000.jpg ...
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import DUR, FPS, NFRAMES, SHOTS, shot_at  # noqa: E402
import gfx  # noqa: E402

cv2.setNumThreads(1)
ROOT = HERE.parent
PLATES = ROOT / "shots" / "plates"
DEPTH = ROOT / "shots" / "depth"
W, H = 1080, 1920
HW, HH = 540, 960
QW, QH = 270, 480

XS, YS = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
XH, YH = np.meshgrid(np.arange(HW, dtype=np.float32), np.arange(HH, dtype=np.float32))
XQ, YQ = np.meshgrid(np.arange(QW, dtype=np.float32), np.arange(QH, dtype=np.float32))
XHn, YHn = XH / HW, YH / HH
XQn, YQn = XQ / QW, YQ / QH

F32 = np.float32

SHOT_BY_KEY = {s[0]: s for s in SHOTS}
KEYS = [s[0] for s in SHOTS]

MOVES = {
    # z0 -> z1 dolly, px/py drift (source px at full res), kz depth-zoom coupling, (cx, cy) look-at
    "cliff":  dict(z0=1.035, z1=1.165, px0=20, px1=-12, py0=8, py1=-12, kz=0.30, cx=0.54, cy=0.55),
    "rain":   dict(z0=1.035, z1=1.150, px0=-16, px1=14, py0=2, py1=-8, kz=0.28, cx=0.52, cy=0.55),
    "aurora": dict(z0=1.040, z1=1.140, px0=-24, px1=24, py0=4, py1=-6, kz=0.26, cx=0.50, cy=0.55),
    "neon":   dict(z0=1.035, z1=1.160, px0=12, px1=-16, py0=14, py1=-10, kz=0.30, cx=0.50, cy=0.56),
    "desert": dict(z0=1.045, z1=1.150, px0=-12, px1=12, py0=8, py1=-10, kz=0.28, cx=0.50, cy=0.56),
    "lagoon": dict(z0=1.150, z1=1.040, px0=14, px1=-10, py0=-2, py1=-10, kz=0.30, cx=0.50, cy=0.55),
    "home":   dict(z0=1.040, z1=1.150, px0=18, px1=2, py0=4, py1=-8, kz=0.26, cx=0.54, cy=0.56),
    "close":  dict(z0=1.180, z1=1.070, px0=-14, px1=16, py0=-12, py1=6, kz=0.24, cx=0.54, cy=0.53),
}
PLATE_FOR = {"close": "cliff"}

BLOOM = {"cliff": 0.55, "rain": 0.60, "aurora": 0.62, "neon": 0.60, "desert": 0.62, "lagoon": 0.52, "home": 0.52, "close": 0.60}
VIG = {"cliff": 0.80, "rain": 0.74, "aurora": 0.76, "neon": 0.72, "desert": 0.76, "lagoon": 0.86, "home": 0.84, "close": 0.68}
GRAIN = {"cliff": 0.028, "rain": 0.030, "aurora": 0.032, "neon": 0.032, "desert": 0.030, "lagoon": 0.024, "home": 0.026, "close": 0.028}


def ease_io(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def make_fbm(size=512, base=6, octaves=5, seed=0):
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size), F32)
    amp, tot, s = 1.0, 0.0, base
    for o in range(octaves):
        n = rng.random((s, s)).astype(F32)
        n = cv2.resize(n, (size, size), interpolation=cv2.INTER_CUBIC)
        out += n * amp
        tot += amp
        amp *= 0.5
        s = min(size, s * 2)
    out /= tot
    out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    return out.astype(F32)


TEX = {
    "fbm": make_fbm(512, 5, 5, 11),
    "fbm2": make_fbm(512, 24, 3, 23),
    "noise": np.random.default_rng(31).random((HH, HW)).astype(F32),
    "rnd1": cv2.GaussianBlur(np.random.default_rng(41).random((HH, HW)).astype(F32), (0, 0), 2.2),
    "rnd2": np.random.default_rng(43).random((HH, HW)).astype(F32),
    "rnd3": np.random.default_rng(47).random((HH, HW)).astype(F32),
}


def sample_tex(name, xs, ys):
    t = TEX[name]
    return cv2.remap(t, xs.astype(F32), ys.astype(F32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def up(a):
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)


def box(xs_n, ys_n, x0, x1, y0, y1, feather=0.02):
    return ss(x0 - feather, x0 + feather, xs_n) * (1 - ss(x1 - feather, x1 + feather, xs_n)) * \
           ss(y0 - feather, y0 + feather, ys_n) * (1 - ss(y1 - feather, y1 + feather, ys_n))


# =========================================================================== Shot
class Shot:
    def __init__(self, key: str):
        self.key = key
        pk = PLATE_FOR.get(key, key)
        self.plate = cv2.cvtColor(cv2.imread(str(PLATES / f"{pk}.jpg")), cv2.COLOR_BGR2RGB).astype(F32) / 255.0
        self.depth = np.load(str(DEPTH / f"{pk}.npy")).astype(F32)
        self.ph = cv2.resize(self.plate, (HW, HH), interpolation=cv2.INTER_AREA)
        self.dh = cv2.resize(self.depth, (HW, HH), interpolation=cv2.INTER_AREA)
        self.dh3 = self.dh[..., None]
        self.d3 = self.depth[..., None]
        self.mv = MOVES[key]
        self.m = {}
        self.fx = getattr(self, "fx_" + key)
        self.setup()

    # ---------------------------------------------------------------- camera
    def cam_warp(self, p):
        mv = self.mv
        e = ease_io(p)
        z = mv["z0"] + (mv["z1"] - mv["z0"]) * e
        px = mv["px0"] + (mv["px1"] - mv["px0"]) * e
        py = mv["py0"] + (mv["py1"] - mv["py0"]) * e
        inv = 1.0 / z
        dep = self.depth - 0.42
        s = inv * (1.0 - mv["kz"] * dep)
        cx, cy = mv["cx"] * W, mv["cy"] * H
        mx = cx + (XS - cx) * s + px * dep
        my = cy + (YS - cy) * s + py * dep
        return cv2.remap(self.plate, mx.astype(F32), my.astype(F32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def local_displace(self, img, mask_h, dx_h, dy_h):
        """Displace the image (working at half res) inside a soft half-res mask, in place."""
        small = cv2.resize(img, (HW, HH), interpolation=cv2.INTER_AREA)
        warped = cv2.remap(small, (XH + dx_h).astype(F32), (YH + dy_h).astype(F32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        big = up(warped)
        m = up(mask_h)[..., None]
        img *= (1 - m)
        img += big * m

    def hsv(self):
        return cv2.cvtColor(self.ph, cv2.COLOR_RGB2HSV)  # H 0..360, S 0..1, V 0..1

    def add_h(self, img, layer_h, color, gain):
        """img += colour * gain * layer (layer at half res)."""
        img += up(layer_h)[..., None] * (np.array(color, F32) * gain)

    # ================================================================ cliff / close
    def setup_cliff(self):
        dep = self.dh
        hsv = self.hsv()
        Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        sky = ss(0.30, 0.11, dep) * (1 - ss(0.36, 0.46, YHn))
        water = ((Hh > 170) & (Hh < 275) & (Ss > 0.08) & (Vv > 0.08)).astype(F32)
        water *= ss(0.46, 0.54, YHn) * (1 - ss(0.76, 0.86, YHn)) * ss(0.14, 0.26, XHn) * (1 - ss(0.48, 0.62, dep))
        water = cv2.GaussianBlur(water, (0, 0), 3.5)
        grass = ((Hh > 55) & (Hh < 165) & (Ss > 0.18)).astype(F32) * ss(0.80, 0.90, YHn) * ss(0.55, 0.75, dep)
        grass = cv2.GaussianBlur(grass, (0, 0), 4.0)
        mist_band = ss(0.34, 0.44, YHn) * (1 - ss(0.58, 0.68, YHn)) * (1 - ss(0.48, 0.66, dep))
        sun_r2 = (((XHn - 0.47) / 0.16) ** 2 + ((YHn - 0.285) / 0.085) ** 2)
        glow = np.exp(-sun_r2).astype(F32)
        glow2 = np.exp(-sun_r2 / 5.0).astype(F32)
        self.m.update(sky=sky, water=water, grass=grass, mist_band=mist_band, glow=glow, glow2=glow2)

    fx_cliff = None  # assigned below

    def _cliff_common(self, img, tau, p, t):
        m = self.m
        # drifting clouds (soft sky drift) + cloud light modulation
        self.local_displace(img, m["sky"], -3.5 * tau, 0.6 * tau)
        cl = sample_tex("fbm", XH * 0.55 + tau * 6.0, YH * 0.55 + 30.0)
        self.add_h(img, m["sky"] * (cl - 0.5), (1.0, 0.93, 0.86), 0.20)
        # rolling swell + drift on the sea
        dx = 5.0 * np.sin(YH * 0.05 + tau * 1.7 + XH * 0.01) + 2.0 * np.sin(YH * 0.11 - tau * 2.2)
        dy = 3.5 * np.sin(XH * 0.04 - tau * 1.3 + YH * 0.02)
        self.local_displace(img, m["water"], dx, dy)
        # sun glints on the water
        sp = sample_tex("fbm2", XH * 0.5 + tau * 11.0, YH * 0.5 - tau * 5.0 + 40)
        sp = ss(0.60, 0.82, sp)
        self.add_h(img, sp * m["water"], (1.0, 0.86, 0.66), 0.55 + 0.15 * math.sin(tau * 2.6))
        # swaying grass on the cliff top
        gdx = 3.2 * np.sin(tau * 2.1 + YH * 0.035) * m["grass"]
        gdy = 1.0 * np.cos(tau * 1.7 + XH * 0.03) * m["grass"]
        self.local_displace(img, m["grass"], gdx, gdy)
        # sun glow breathing
        k = 0.85 + 0.13 * math.sin(tau * 0.7) + 0.04 * math.sin(tau * 2.3)
        self.add_h(img, m["glow"], (1.0, 0.72, 0.44), 0.17 * k)
        self.add_h(img, m["glow2"], (1.0, 0.64, 0.40), 0.06 * k)
        # sea mist drifting in from the left
        mist = sample_tex("fbm", XH * 0.42 + tau * 9.0, YH * 0.42 + 60.0)
        mist = ss(0.35, 0.85, mist) * m["mist_band"]
        self.add_h(img, mist, (1.0, 0.90, 0.82), 0.13)

    def fx_close(self, img, tau, p, t):
        self._cliff_common(img, tau, p, t)

    # ================================================================ rain
    def setup_rain(self):
        hsv = self.hsv()
        Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        outside = ss(0.52, 0.28, self.dh) * ss(0.24, 0.34, XHn) * (1 - ss(0.64, 0.74, YHn))
        outside = cv2.GaussianBlur(outside, (0, 0), 2.0)
        rng = np.random.default_rng(101)
        # rain streaks in the forest, two depth layers
        def mk(n, sp, ln, al, w):
            return dict(x=rng.uniform(-0.1, 1.15, n) * HW, ph=rng.random(n), sp=rng.uniform(*sp, n) * 0.5,
                        ln=rng.uniform(*ln, n) * 0.5, al=rng.uniform(*al, n), w=w)
        self.m.update(outside=outside, outside3=up(outside)[..., None],
                      streaks1=mk(360, (1500, 2300), (70, 130), (0.10, 0.26), 1),
                      streaks2=mk(90, (2300, 3300), (130, 220), (0.12, 0.24), 2))
        # static droplets on the glass
        ov = np.zeros((HH, HW), F32)
        n_drop = 520
        for _ in range(n_drop):
            x = rng.uniform(0.27, 0.99) * HW
            y = rng.uniform(0.03, 0.62) * HH
            r = rng.uniform(1.0, 3.4)
            v = rng.uniform(0.25, 0.7)
            cv2.circle(ov, (int(x), int(y)), int(round(r)), float(v), -1, cv2.LINE_AA)
            cv2.circle(ov, (int(x + r * 0.4), int(y + r * 0.5)), max(1, int(round(r * 0.35))), float(min(1.0, v * 1.5)), -1, cv2.LINE_AA)
        self.m["drop_static"] = cv2.GaussianBlur(ov, (0, 0), 0.6)
        # running drops
        runs = []
        for _ in range(26):
            runs.append(dict(x=rng.uniform(0.28, 0.98) * HW, y=rng.uniform(0, 1.0), sp=rng.uniform(45, 130) * 0.5,
                             r=rng.uniform(2.2, 4.2), tail=rng.uniform(50, 150) * 0.5, ph=rng.uniform(0, 6.28)))
        self.m["runners"] = runs
        g = np.exp(-(((XHn - 0.115) / 0.105) ** 2 + ((YHn - 0.575) / 0.070) ** 2)).astype(F32)
        self.m["lamp"] = g

    def fx_rain(self, img, tau, p, t):
        m = self.m
        out3 = m["outside3"]
        # --- lightning (two distant flashes)
        flash = 0.0
        for t0 in (1.85, 4.65):
            flash += math.exp(-((tau - t0) / 0.05) ** 2) + 0.6 * math.exp(-((tau - t0 - 0.20) / 0.07) ** 2)
        flash = min(1.0, flash)
        if flash > 0.002:
            img += out3 * (np.array([0.62, 0.74, 1.0], F32) * (0.40 * flash))
            img += np.array([0.03, 0.035, 0.05], F32) * flash * (1 - out3)
        # --- pouring rain outside the glass
        ov = np.zeros((HH, HW), F32)
        slope = -0.16
        for st in (m["streaks1"], m["streaks2"]):
            span = HH + 260
            y = ((st["ph"] * span + st["sp"] * tau) % span) - 130
            x = (st["x"] + slope * (y - HH * 0.5) + 0.02 * HH) % (HW + 80) - 40
            for i in range(len(x)):
                cv2.line(ov, (int(x[i] - slope * st["ln"][i]), int(y[i] - st["ln"][i])), (int(x[i]), int(y[i])), float(st["al"][i]), st["w"], cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 0.8)
        img += up(ov * m["outside"])[..., None] * np.array([0.80, 0.86, 0.96], F32) * 1.05 * (1 + 0.6 * flash)
        # --- droplets on the glass: static beads (shimmer) + running drops
        dv = m["drop_static"] * (0.78 + 0.22 * math.sin(tau * 2.4))
        for rd in m["runners"]:
            y = (rd["y"] * (HH * 0.62) + rd["sp"] * tau) % (HH * 0.62) + HH * 0.03
            x = rd["x"] + 4.0 * math.sin(tau * 1.9 + rd["ph"])
            tl = rd["tail"] * (0.7 + 0.3 * math.sin(tau * 0.8 + rd["ph"]))
            for k, wgt in ((1.0, 0.16), (0.66, 0.28), (0.33, 0.42)):
                cv2.line(dv, (int(x), int(y - tl * k)), (int(x), int(y)), float(wgt), 1, cv2.LINE_AA)
            cv2.circle(dv, (int(x), int(y)), int(round(rd["r"])), 0.85, -1, cv2.LINE_AA)
            cv2.circle(dv, (int(x + rd["r"] * 0.35), int(y + rd["r"] * 0.4)), max(1, int(round(rd["r"] * 0.4))), 1.0, -1, cv2.LINE_AA)
        dv = cv2.GaussianBlur(dv, (0, 0), 0.55)
        img += up(dv * m["outside"])[..., None] * np.array([0.80, 0.86, 0.96], F32) * 0.55
        # --- warm lamp glow breathing
        k = 0.86 + 0.10 * math.sin(tau * 2.1) + 0.04 * math.sin(tau * 6.3) + 0.06 * flash
        self.add_h(img, m["lamp"], (1.0, 0.62, 0.30), 0.30 * k)
        # --- cool haze over the forest
        self.add_h(img, m["outside"] * (0.5 + 0.5 * math.sin(tau * 0.5)), (0.56, 0.63, 0.74), 0.04)

    # ================================================================ aurora
    def setup_aurora(self):
        hsv = self.hsv()
        Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        dep = self.dh
        sky = ss(0.30, 0.13, dep) * (1 - ss(0.54, 0.68, YHn))
        sky *= 1 - np.clip((Ss - 0.30) * 4.0, 0, 1) * np.clip((0.62 - Vv) * 3.0, 0, 1)
        sky = cv2.GaussianBlur(sky, (0, 0), 2.0)
        hp = Vv - cv2.GaussianBlur(Vv, (0, 0), 5.0)
        stars = np.clip(hp * 7.0, 0, 1) * sky
        snow = ((Ss < 0.30) & (Vv > 0.45)).astype(F32) * ss(0.60, 0.70, YHn) * (1 - ss(0.52, 0.72, dep))
        snow = cv2.GaussianBlur(snow, (0, 0), 3.0)
        g = np.exp(-(((XHn - 0.825) / 0.11) ** 2 + ((YHn - 0.795) / 0.075) ** 2)).astype(F32)
        rng = np.random.default_rng(131)
        n = 200
        snowp = dict(x=rng.uniform(0, 1, n), y=rng.random(n), sp=rng.uniform(35, 120, n) * 0.5, r=rng.uniform(0.7, 2.6, n),
                     ph=rng.uniform(0, 6.28, n), al=rng.uniform(0.25, 0.85, n), sw=rng.uniform(6, 26, n))
        mist_band = ss(0.62, 0.72, YHn) * (1 - ss(0.50, 0.72, dep))
        self.m.update(sky=sky, stars=stars, snow=snow, lamp=g, snowp=snowp, mist_band=mist_band)

    def fx_aurora(self, img, tau, p, t):
        m = self.m
        # drifting sky (moves the plate's own aurora band slowly)
        self.local_displace(img, m["sky"], -5.0 * tau, -0.4 * tau)
        # flowing procedural aurora curtains (quarter res)
        xq, yq = XQn, YQn
        env = min(1.0, tau / 0.9) * min(1.0, max(0.0, (self.mv and 1.0))) * (0.88 + 0.12 * math.sin(tau * 0.55))
        layers = [
            (-0.06 + 0.011 * tau, 0.20, 5.2, 0.075, 0.62, (0.20, 1.00, 0.56), 1.00, 0.0),
            (0.44 + 0.014 * tau, 0.24, 4.0, 0.062, -0.48, (0.26, 1.00, 0.62), 0.82, 1.7),
            (0.80 - 0.010 * tau, 0.19, 6.3, 0.055, 0.38, (0.38, 0.95, 0.72), 0.62, 3.1),
        ]
        aur = np.zeros((QH, QW, 3), F32)
        profile = ss(0.01, 0.14, yq) * (1 - ss(0.46, 0.62, yq))
        for c0, a1, f1, w, sp, col, amp, ph in layers:
            xc = c0 + a1 * np.sin(yq * f1 * 3.0 + tau * sp * 1.75 + ph) + 0.07 * np.sin(yq * 11.0 - tau * sp * 0.9 + ph * 2.1)
            d = xq - xc
            core = np.exp(-(d / w) ** 2)
            halo = np.exp(-(d / (w * 3.3)) ** 2)
            rays = 0.55 + 0.45 * np.sin(YQ * 0.50 + tau * 2.7 + 6.0 * np.sin(xc * 6.5) + 2.2 * np.sin(d * 26.0 + tau * 0.8))
            lay = (core * rays + 0.30 * halo) * profile * amp
            aur += lay[..., None] * np.array(col, F32)
        up1 = up(cv2.resize(aur, (HW, HH), interpolation=cv2.INTER_LINEAR) * m["sky"][..., None])
        img += up1 * (0.36 * env)
        # twinkling stars
        tw = 0.55 + 0.45 * np.sin(tau * (1.9 + 2.8 * TEX["rnd1"]) + 6.283 * TEX["rnd2"])
        self.add_h(img, m["stars"] * (0.35 + 0.65 * tw), (0.86, 0.93, 1.0), 1.25)
        # falling snow
        ov = np.zeros((HH, HW), F32)
        sp = m["snowp"]
        yy = ((sp["y"] * (HH + 60) + sp["sp"] * tau) % (HH + 60)) - 30
        xx = (sp["x"] * (HW + 60) - sp["sw"] * tau + 8.0 * np.sin(tau * 1.3 + sp["ph"])) % (HW + 60) - 30
        for i in range(len(xx)):
            cv2.circle(ov, (int(xx[i]), int(yy[i])), int(round(sp["r"][i])), float(sp["al"][i] * (0.75 + 0.25 * math.sin(tau * 2.0 + sp["ph"][i]))), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 0.9)
        img += up(ov)[..., None] * np.array([0.90, 0.95, 1.0], F32) * 0.95
        # green light reflected on the snow
        k = 0.055 + 0.035 * math.sin(tau * 0.75 + 0.6)
        self.add_h(img, m["snow"], (0.30, 1.0, 0.62), k * 0.55)
        # thin drifting ground mist
        mist = ss(0.38, 0.85, sample_tex("fbm", XH * 0.45 + tau * 7.0, YH * 0.45 + 90)) * m["mist_band"]
        self.add_h(img, mist, (0.72, 0.84, 0.95), 0.07)
        # lantern glow breathing
        kl = 0.86 + 0.10 * math.sin(tau * 1.8) + 0.04 * math.sin(tau * 5.1)
        self.add_h(img, m["lamp"], (1.0, 0.60, 0.28), 0.32 * kl)

    # ================================================================ neon
    def setup_neon(self):
        hsv = self.hsv()
        Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        dep = self.dh
        R, G, B = self.ph[..., 0], self.ph[..., 1], self.ph[..., 2]
        neon = np.clip((Ss - 0.30) * 2.4, 0, 1) * np.clip((Vv - 0.42) * 2.5, 0, 1) * (1 - ss(0.56, 0.66, YHn)) * (1 - ss(0.46, 0.62, dep))
        neon = cv2.GaussianBlur(neon, (0, 0), 1.5)
        pink = neon * np.clip((R - B) * 3.0 + 0.55, 0, 1)
        cyan = neon * np.clip((B - R) * 3.0 + 0.55, 0, 1)
        city = (1 - ss(0.46, 0.62, dep)) * (1 - ss(0.56, 0.64, YHn))
        hp = Vv - cv2.GaussianBlur(Vv, (0, 0), 4.0)
        win = np.clip(hp * 6.0, 0, 1) * city
        warm = ((R > 0.55) & (R > G * 1.15) & (B < 0.45)).astype(F32) * ss(0.70, 0.78, YHn) * ss(0.40, 0.60, dep)
        warm = cv2.GaussianBlur(warm, (0, 0), 2.5)
        rng = np.random.default_rng(151)
        n = 200
        driz = dict(x=rng.uniform(-0.05, 1.1, n) * HW, ph=rng.random(n), sp=rng.uniform(1300, 2200, n) * 0.5,
                    ln=rng.uniform(40, 95, n) * 0.5, al=rng.uniform(0.06, 0.17, n))
        steam_band = ss(0.18, 0.34, YHn) * (1 - ss(0.54, 0.64, YHn)) * city
        self.m.update(pink=pink, cyan=cyan, city=city, win=win, warm=warm, driz=driz, steam_band=steam_band)

    def fx_neon(self, img, tau, p, t):
        m = self.m
        r1, r2 = TEX["rnd1"], TEX["rnd2"]
        # slow whole-city breathing + per-sign flicker
        breath = 0.82 + 0.18 * math.sin(tau * 1.15 + 0.4)
        f_p = 0.72 + 0.28 * np.sin(tau * 5.5 + 6.283 * r1 * 3.0) * np.sin(tau * 1.9 + 6.283 * r2)
        f_c = 0.72 + 0.28 * np.sin(tau * 6.3 + 6.283 * r2 * 3.0 + 1.3) * np.sin(tau * 1.6 + 6.283 * r1 + 0.7)
        dip = 1.0 - 0.35 * math.exp(-((tau - 2.55) / 0.07) ** 2)
        self.add_h(img, m["pink"] * f_p, (1.0, 0.26, 0.62), 0.19 * breath * dip)
        self.add_h(img, m["cyan"] * f_c, (0.22, 0.80, 1.0), 0.19 * breath * dip)
        # twinkling windows
        tw = 0.70 + 0.30 * np.sin(tau * (1.4 + 2.2 * r2) + 6.283 * r1)
        self.add_h(img, m["win"] * tw, (1.0, 0.90, 0.82), 0.85)
        # steam rising from the streets
        st = sample_tex("fbm", XH * 0.55 + tau * 5.0, YH * 0.55 + tau * 16.0 + 100)
        st = ss(0.38, 0.88, st) * m["steam_band"]
        self.add_h(img, st, (0.72, 0.76, 0.95), 0.065)
        # drizzle in front of the camera
        ov = np.zeros((HH, HW), F32)
        d = m["driz"]
        slope = -0.12
        span = HH + 200
        yy = ((d["ph"] * span + d["sp"] * tau) % span) - 100
        xx = (d["x"] + slope * (yy - HH * 0.5)) % (HW + 60) - 30
        for i in range(len(xx)):
            cv2.line(ov, (int(xx[i] - slope * d["ln"][i]), int(yy[i] - d["ln"][i])), (int(xx[i]), int(yy[i])), float(d["al"][i]), 1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 0.5)
        img += up(ov)[..., None] * np.array([0.86, 0.86, 0.98], F32) * 1.2
        # warm light under the bed breathing
        self.add_h(img, m["warm"], (1.0, 0.54, 0.26), 0.14 * (0.82 + 0.18 * math.sin(tau * 1.7 + 0.8)))

    # ================================================================ desert
    def setup_desert(self):
        hsv = self.hsv()
        Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        dep = self.dh
        sky = ss(0.28, 0.12, dep) * (1 - ss(0.32, 0.40, YHn))
        sky = cv2.GaussianBlur(sky, (0, 0), 1.5)
        hp = Vv - cv2.GaussianBlur(Vv, (0, 0), 4.0)
        stars = np.clip(hp * 7.5, 0, 1) * sky
        mirror = cv2.flip(self.plate, 1)
        mirror_h = cv2.resize(mirror, (HW, HH), interpolation=cv2.INTER_AREA) * 0.5
        self.ph_soft = self.ph * 0.5 + mirror_h  # soft mirror background for sky rotation edge fill
        self.ph_orig = self.ph.copy()
        band = ss(0.58, 0.70, YHn) * (1 - ss(0.42, 0.58, dep))
        g = np.exp(-(((XHn - 0.865) / 0.085) ** 2 + ((YHn - 0.705) / 0.060) ** 2)).astype(F32)
        self.m.update(sky=sky, stars=stars, band=band, lamp=g)

    def fx_desert(self, img, tau, p, t):
        m = self.m
        # Milky Way slowly rotates around a pole high on the left
        ang = math.radians(-0.22 + 0.55 * p)
        cx, cy = 0.20 * HW, 0.12 * HH
        ca, sa = math.cos(ang), math.sin(ang)
        dx = (cx + (XH - cx) * ca - (YH - cy) * sa) - XH - 2.0 * tau
        dy = (cy + (XH - cx) * sa + (YH - cy) * ca) - YH
        # rotate the half-res sky inside the mask (fill edges with mirrored plate)
        warped = cv2.remap(self.ph, (XH + dx).astype(F32), (YH + dy).astype(F32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        big = up(warped)
        m3 = up(m["sky"])[..., None]
        img *= (1 - m3)
        img += big * m3
        # twinkling stars
        tw = 0.50 + 0.50 * np.sin(tau * (1.8 + 3.0 * TEX["rnd1"]) + 6.283 * TEX["rnd2"])
        self.add_h(img, m["stars"] * (0.30 + 0.70 * tw), (0.88, 0.93, 1.0), 1.45)
        # shooting stars
        for t0, sx, sy, vx, vy in ((2.05, 0.62, 0.085, -0.52, 0.24), (5.25, 0.30, 0.05, -0.44, 0.30)):
            u = (tau - t0) / 0.62
            if 0 < u < 1:
                hx = (sx + vx * u) * HW
                hy = (sy + vy * u) * HH
                L = 46.0 * math.sin(math.pi * u)
                tl = L * 0.9
                ov = np.zeros((HH, HW), F32)
                a = math.sin(math.pi * u) ** 1.3
                cv2.line(ov, (int(hx - vx * 90 * 0.9), int(hy - vy * 90 * 0.9)), (int(hx), int(hy)), float(0.85 * a), 1, cv2.LINE_AA)
                cv2.circle(ov, (int(hx), int(hy)), 1, float(1.6 * a), -1, cv2.LINE_AA)
                ov = cv2.GaussianBlur(ov, (0, 0), 0.8) * m["sky"]
                img += up(ov)[..., None] * np.array([0.86, 0.92, 1.0], F32) * 1.15
        # drifting sand dust near the ground
        dust = ss(0.40, 0.90, sample_tex("fbm", XH * 0.5 - tau * 9.0, YH * 0.5 + 25)) * m["band"]
        self.add_h(img, dust, (1.0, 0.80, 0.58), 0.08)
        # lantern glow breathing
        kl = 0.84 + 0.11 * math.sin(tau * 1.9) + 0.04 * math.sin(tau * 5.7)
        self.add_h(img, m["lamp"], (1.0, 0.60, 0.28), 0.34 * kl)

    # ================================================================ lagoon
    def setup_lagoon(self):
        hsv = self.hsv()
        Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        dep = self.dh
        water = ((Hh > 150) & (Hh < 220) & (Ss > 0.16) & (Vv > 0.22)).astype(F32) * ss(0.26, 0.36, YHn) * (1 - ss(0.60, 0.76, dep))
        water = cv2.GaussianBlur(water, (0, 0), 3.0)
        canopy = ((Ss < 0.30) & (Vv > 0.62)).astype(F32) * box(XHn, YHn, 0.16, 0.995, 0.0, 0.62, 0.04)
        canopy *= ss(0.30, 0.42, dep) * (1 - ss(0.80, 0.92, dep))  # the fabric is mid-depth, not sky/bed
        canopy = cv2.GaussianBlur(canopy, (0, 0), 8.0)
        palms = ((Hh > 65) & (Hh < 165) & (Ss > 0.22)).astype(F32) * box(XHn, YHn, 0.60, 0.995, 0.20, 0.44, 0.03)
        palms = cv2.GaussianBlur(palms, (0, 0), 3.0)
        self.m.update(water=water, canopy=canopy, palms=palms)

    def fx_lagoon(self, img, tau, p, t):
        m = self.m
        # water: ripples, moving caustics, glints
        dx = 5.5 * np.sin(YH * 0.055 + tau * 1.9 + XH * 0.012) + 2.0 * np.sin(YH * 0.12 - tau * 2.4)
        dy = 4.0 * np.sin(XH * 0.04 - tau * 1.5 + YH * 0.02)
        self.local_displace(img, m["water"], dx, dy)
        ca = sample_tex("fbm2", XH * 0.42 + tau * 9.0, YH * 0.42 - tau * 13.0 + 20)
        ca = np.clip((ca - 0.52) * 3.0, 0, 1) ** 2
        self.add_h(img, ca * m["water"], (0.62, 1.0, 0.95), 0.30 + 0.07 * math.sin(tau * 1.4))
        sp = ss(0.70, 0.86, sample_tex("fbm2", XH * 0.9 - tau * 15.0, YH * 0.9 + tau * 7.0 + 60))
        self.add_h(img, sp * m["water"], (1.0, 0.98, 0.90), 0.34 + 0.08 * math.sin(tau * 2.2 + 0.5))
        # canopy fabric swaying in the breeze
        ramp = 0.30 + 0.70 * ss(0.05, 0.60, YHn)
        cdx = ramp * (5.2 * np.sin(tau * 1.65 + XH * 0.011 + YH * 0.017) + 2.2 * np.sin(tau * 2.8 + YH * 0.03 + 0.8))
        cdy = 2.0 * np.sin(tau * 1.3 + XH * 0.013)
        self.local_displace(img, m["canopy"], cdx, cdy)
        self.add_h(img, m["canopy"] * np.sin(tau * 1.9 + XH * 0.02 + YH * 0.012), (1.0, 0.98, 0.94), 0.045)
        # distant palms swaying
        pdx = 2.4 * np.sin(tau * 2.0 + YH * 0.08)
        pdy = 0.8 * np.sin(tau * 1.5 + XH * 0.05)
        self.local_displace(img, m["palms"], pdx, pdy)
        # warm sun sparkle over the whole frame (very soft)
        self.add_h(img, m["water"] * (0.5 + 0.5 * np.sin(tau * 0.8)), (1.0, 0.95, 0.82), 0.05)

    # ================================================================ home
    def setup_home(self):
        hsv = self.hsv()
        Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        dep = self.dh
        curtain = ((Ss < 0.30) & (Vv > 0.55)).astype(F32) * box(XHn, YHn, 0.08, 0.50, 0.07, 0.66, 0.03)
        curtain *= ss(0.35, 0.48, dep) * (1 - ss(0.72, 0.90, dep))
        curtain = cv2.GaussianBlur(curtain, (0, 0), 8.0)
        window = (1 - ss(0.28, 0.50, dep)) * box(XHn, YHn, 0.0, 0.40, 0.08, 0.56, 0.04)
        window = cv2.GaussianBlur(window, (0, 0), 2.5)
        # sunbeam wedge falling from the window across the room toward lower right
        beam = np.exp(-((YHn - (0.30 + 1.25 * (XHn - 0.15))) / 0.16) ** 2).astype(F32) * ss(0.02, 0.30, XHn) * (1 - ss(0.70, 0.98, XHn)) * (1 - ss(0.62, 0.86, YHn))
        beam = cv2.GaussianBlur(beam, (0, 0), 5.0)
        rng = np.random.default_rng(171)
        n = 70
        motes = dict(x=rng.uniform(0.02, 0.78, n), y=rng.uniform(0.12, 0.85, n), vx=rng.uniform(-0.012, 0.02, n), vy=rng.uniform(-0.014, 0.01, n),
                     r=rng.uniform(0.7, 2.0, n), ph=rng.uniform(0, 6.28, n), al=rng.uniform(0.25, 0.7, n))
        self.m.update(curtain=curtain, window=window, beam=beam, motes=motes)

    def fx_home(self, img, tau, p, t):
        m = self.m
        # curtain billowing in the morning breeze
        ramp = ss(0.06, 0.64, YHn) ** 0.8
        cdx = ramp * (6.4 * np.sin(tau * 1.45 + YH * 0.022 + XH * 0.009) + 2.4 * np.sin(tau * 2.5 + YH * 0.05 + 0.7))
        cdy = ramp * 2.4 * np.cos(tau * 1.45 + XH * 0.016 + 0.4)
        self.local_displace(img, m["curtain"], cdx, cdy)
        self.add_h(img, m["curtain"] * (np.sin(tau * 1.7 + XH * 0.03 + YH * 0.02) * 0.5 + 0.5), (1.0, 0.97, 0.90), 0.09)
        # sea shimmer outside the window
        wdx = 1.6 * np.sin(YH * 0.09 + tau * 2.1)
        self.local_displace(img, m["window"], wdx, np.zeros_like(wdx))
        self.add_h(img, m["window"] * (0.5 + 0.5 * np.sin(tau * 1.6 + YH * 0.03)), (1.0, 0.86, 0.66), 0.10)
        # sunbeam breathing
        self.add_h(img, m["beam"], (1.0, 0.80, 0.56), 0.12 * (0.80 + 0.20 * math.sin(tau * 0.85 + 0.3)))
        # drifting dust motes in the light
        ov = np.zeros((HH, HW), F32)
        mo = m["motes"]
        xx = ((mo["x"] + mo["vx"] * tau) % 0.80 + 0.02) * HW
        yy = ((mo["y"] + mo["vy"] * tau + 0.05 * np.sin(tau * 0.7 + mo["ph"])) % 0.80 + 0.10) * HH
        for i in range(len(xx)):
            a = mo["al"][i] * (0.45 + 0.55 * math.sin(tau * 1.3 + mo["ph"][i]) ** 2)
            cv2.circle(ov, (int(xx[i]), int(yy[i])), int(round(mo["r"][i])), float(a), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 0.9)
        img += up(ov)[..., None] * np.array([1.0, 0.92, 0.76], F32) * 0.55


Shot.fx_cliff = Shot._cliff_common
SETUP = {"cliff": Shot.setup_cliff, "close": Shot.setup_cliff, "rain": Shot.setup_rain, "aurora": Shot.setup_aurora,
         "neon": Shot.setup_neon, "desert": Shot.setup_desert, "lagoon": Shot.setup_lagoon, "home": Shot.setup_home}
REGISTRY: dict = {}


def make_shot(key):
    if key not in REGISTRY:
        sh = Shot.__new__(Shot)
        sh.key = key
        pk = PLATE_FOR.get(key, key)
        sh.plate = cv2.cvtColor(cv2.imread(str(PLATES / f"{pk}.jpg")), cv2.COLOR_BGR2RGB).astype(F32) / 255.0
        sh.depth = np.load(str(DEPTH / f"{pk}.npy")).astype(F32)
        sh.ph = cv2.resize(sh.plate, (HW, HH), interpolation=cv2.INTER_AREA)
        sh.dh = cv2.resize(sh.depth, (HW, HH), interpolation=cv2.INTER_AREA)
        sh.dh3 = sh.dh[..., None]
        sh.d3 = sh.depth[..., None]
        sh.mv = MOVES[key]
        sh.m = {}
        sh.fx = getattr(sh, "fx_" + key)
        SETUP[key](sh)
        REGISTRY[key] = sh
    return REGISTRY[key]


# =========================================================================== frame assembly
_VIG_CACHE = {}


def vignette(key):
    if key not in _VIG_CACHE:
        r = np.sqrt(((XHn - 0.5) * 1.08) ** 2 + ((YHn - 0.5) * 1.0) ** 2) / 0.72
        v = 1.0 - (1.0 - VIG[key]) * ss(0.55, 1.25, r) ** 1.2
        _VIG_CACHE[key] = up(v.astype(F32))
    return _VIG_CACHE[key]


def render_time(t: float, frame_idx: int = 0) -> Image.Image:
    sh_info = shot_at(t)
    key, a, b = sh_info[0], sh_info[1], sh_info[2]
    shot = make_shot(key)
    tau = t - a
    p = tau / (b - a)
    img = shot.cam_warp(p)
    shot.fx(img, tau, p, t)
    # brief exposure flash on each cut
    if tau < 0.09:
        img *= 1.0 + 0.09 * (1.0 - tau / 0.09)
    # bloom
    small = cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA)
    hl = np.maximum(small - 0.68, 0.0) * 1.7
    bl = cv2.GaussianBlur(hl, (0, 0), 3.6) * 0.60 + cv2.GaussianBlur(hl, (0, 0), 9.0) * 0.50
    img += up(bl) * BLOOM[key]
    # vignette
    img *= vignette(key)[..., None]
    # film grain (half res, stronger in shadows)
    rng = np.random.default_rng(1000 + frame_idx)
    g = rng.normal(0.0, 1.0, (HH, HW)).astype(F32)
    g = cv2.GaussianBlur(g, (0, 0), 0.55)
    lum_h = cv2.resize(img, (HW, HH), interpolation=cv2.INTER_AREA).mean(axis=2)
    amp = GRAIN[key] * (1.0 - 0.42 * np.clip(lum_h, 0, 1))
    img += up(g * amp)[..., None]
    np.clip(img, 0.0, 1.0, out=img)
    out8 = (img * 255.0 + 0.5).astype(np.uint8)
    pil = Image.fromarray(out8, "RGB").convert("RGBA")
    ov = gfx.overlay(t, close_dim=(key == "close" and key != "cliff"))
    pil.alpha_composite(ov)
    return pil.convert("RGB")


def render_frame(i: int, outdir: Path, quality: int = 95):
    t = i / FPS
    pil = render_time(t, i)
    pil.save(str(outdir / f"f_{i:05d}.jpg"), quality=quality, subsampling=1)


def _worker(job):
    idxs, outdir, quality = job
    outdir = Path(outdir)
    for i in idxs:
        dst = outdir / f"f_{i:05d}.jpg"
        if dst.exists():
            continue
        render_frame(i, outdir, quality)
    return len(idxs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", default="", help="comma-separated global times (s)")
    ap.add_argument("--out", default="/tmp/beds/test")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=NFRAMES)
    ap.add_argument("--quality", type=int, default=95)
    ap.add_argument("--gpu-check", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.still:
        for s in args.still.split(","):
            tt = float(s)
            t0 = time.time()
            pil = render_time(tt, int(tt * FPS))
            pil.save(str(out / f"t_{tt:06.2f}.jpg"), quality=92)
            print(f"t={tt:6.2f} shot={shot_at(tt)[0]:7s} {time.time() - t0:.2f}s", flush=True)
        return
    if args.all:
        from multiprocessing import Pool
        frames = list(range(args.start, args.end))
        # interleave so all workers stay busy on long and short shots
        chunks = [frames[k::args.workers] for k in range(args.workers)]
        jobs = [(c, str(out), args.quality) for c in chunks if c]
        t0 = time.time()
        with Pool(args.workers) as pool:
            for n, _ in enumerate(pool.imap_unordered(_worker, jobs)):
                pass
        print(f"rendered frames {args.start}..{args.end - 1} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
