"""Animated 3D shots: sunrise raceway algae farm.

`pond`    (24.00-32.00 s, 240 f): aerial fly-over, descending arc across the farm.
`raceway` (11.75-18.62 s, 206 f): low skim over the culture channel, past a turning
          paddle wheel and foam, rising to the sunrise.
All water is vertex-animated; paddle wheels turn; foam and spray move; the camera
really flies through the scene. Cycles + DoF.
"""
from __future__ import annotations

import math
import random

import bpy
from a3d_common import *

SUN_POS = (14.0, 64.0, 4.0)


def _build_farm(scene, shot):
    setup_cycles(scene, ctxdummy["width"], ctxdummy["height"], ctxdummy["samples"], ctxdummy["device"])
    setup_compositor(scene, glow=True, threshold=1.05, strength=0.38, size=8)
    scene.view_settings.exposure = -0.70
    make_sky_world(scene, sun_elev=3.2, sun_rot=0.0, strength=0.32, sun_intensity=0.9,
                   dust=3.0, air=1.3, ozone=1.0, altitude=30.0)
    scene.view_settings.look = "AgX - Medium High Contrast"

    # materials
    earth = noise_mat("Earth", (0.018, 0.016, 0.012), (0.075, 0.060, 0.038), scale=0.45, rough=0.95,
                      bump=0.45, detail=6.0, bump_dist=0.06)
    bund = noise_mat("Bund", (0.16, 0.145, 0.115), (0.36, 0.32, 0.25), scale=3.2, rough=0.88, bump=0.3,
                     detail=5.0, bump_dist=0.04)
    path = noise_mat("ServicePath", (0.24, 0.215, 0.17), (0.42, 0.37, 0.29), scale=2.4, rough=0.90,
                     bump=0.25, detail=4.0, bump_dist=0.03)
    water = principled("CultureWater", (0.0020, 0.050, 0.018, 1), rough=0.020, metal=0.0,
                       **{"IOR": 1.333, "Coat Weight": 1.0, "Coat Roughness": 0.010,
                          "Emission Color": (0.002, 0.040, 0.014, 1), "Emission Strength": 0.06,
                          "Specular IOR Level": 0.90})
    steel = principled("GalvSteel", (0.56, 0.57, 0.54, 1), rough=0.28, metal=0.9,
                       **{"Coat Weight": 0.25, "Coat Roughness": 0.12})
    dark = principled("DarkSteel", (0.035, 0.040, 0.036, 1), rough=0.42, metal=0.55)
    cream = principled("CreamPanel", (0.70, 0.66, 0.55, 1), rough=0.45, metal=0.0)
    roof = principled("DarkRoof", (0.045, 0.055, 0.050, 1), rough=0.5, metal=0.4)
    glass = glass_mat("GreenhouseFilm", tint=(0.94, 0.97, 0.90), rough=0.16, ior=1.25, coat=0.2)
    foam_m = principled("Foam", (0.90, 0.95, 0.88, 1), rough=0.72, metal=0.0,
                        **{"Subsurface Weight": 0.15, "Emission Color": (0.8, 0.9, 0.8, 1),
                           "Emission Strength": 0.10})
    glow, _ = None, None
    window_m = emission_mat("WindowGlow", (1.0, 0.62, 0.28), 4.0)
    leaf_m = noise_mat("Shrub", (0.012, 0.030, 0.014), (0.035, 0.060, 0.026), scale=2.0, rough=0.9,
                       bump=0.25, detail=4.0)
    hill_m = principled("Hills", (0.045, 0.040, 0.036, 1), rough=0.95, metal=0.0)

    # ground and fields
    add_plane("Ground", 260, 260, (0, 45, 0.0), earth)
    field_m = noise_mat("FieldRows", (0.024, 0.030, 0.014), (0.060, 0.056, 0.028), scale=0.7, rough=0.92,
                        bump=0.5, detail=7.0, bump_dist=0.08)
    for (fx, fy, fw, fl) in [(-17, 8, 14, 30), (17, 6, 14, 28), (-16, 30, 16, 26), (17, 31, 15, 24),
                             (-11, -10, 9, 9), (12, -11, 10, 8)]:
        add_cube(f"Field{fx}_{fy}", (fw, fl, 0.06), (fx, fy, 0.03), field_m, bevel=0.02)
    # service paths between ponds and across the front
    for x in (-3.15, 3.15):
        add_cube(f"PathNS{x}", (0.62, 90, 0.045), (x, 24, 0.0225), path, bevel=0.015)
    add_cube("PathCross", (64, 0.70, 0.045), (0, -7.2, 0.0225), path, bevel=0.015)
    add_cube("PathFar", (64, 0.55, 0.045), (0, 12.2, 0.0225), path, bevel=0.015)

    # distant hills on the sunrise horizon
    for i, (hx, hy, hw, hh) in enumerate([(-36, 76, 30, 4.5), (-12, 82, 24, 3.0), (14, 78, 34, 5.0),
                                          (42, 76, 28, 3.8), (-58, 72, 22, 3.2), (64, 72, 24, 3.4)]):
        add_sphere(f"Hill{i}", 1.0, (hx, hy, -0.7), hill_m, scale=(hw, 10.0, hh), segs=32, rings=16)

    waters = []
    wheels = []
    foams = []
    grng = random.Random(101)

    def make_pond(name, cx, cy, w, L, rot_deg=-3.0, wheel=False, wheel_speed=1.0, hoop=False, waves=True):
        rot = math.radians(rot_deg)
        g = empty(name, (cx, cy, 0.0), rot=(0, 0, rot))
        # water surface
        nx, ny = (18, 56) if L > 9 else (12, 36)
        ob = make_grid_surface(name + "_water", 0, 0, w - 0.30, L - 0.30, 0.295, water, nx=nx, ny=ny, parent=g)
        if waves:
            waters.append(WaveSurface(ob, nx, ny, amp=0.055, phase=grng.uniform(0, 6.28),
                                      speed=grng.uniform(0.85, 1.15), freq=12.0 / max(w, 4.0)))
        # outer walls + central island
        add_cube(name + "_wL", (0.18, L, 0.36), (-w / 2 + 0.09, 0, 0.20), bund, bevel=0.035, parent=g)
        add_cube(name + "_wR", (0.18, L, 0.36), (w / 2 - 0.09, 0, 0.20), bund, bevel=0.035, parent=g)
        add_cube(name + "_wB", (w, 0.18, 0.36), (0, -L / 2 + 0.09, 0.20), bund, bevel=0.035, parent=g)
        add_cube(name + "_wF", (w, 0.18, 0.36), (0, L / 2 - 0.09, 0.20), bund, bevel=0.035, parent=g)
        add_cube(name + "_isl", (0.26, L * 0.76, 0.20), (0, 0, 0.34), bund, bevel=0.07, segs=3, parent=g)
        for sy in (-1, 1):
            add_cyl(name + f"_cap{sy}", 0.145, 0.20, (0, sy * L * 0.38, 0.34), bund, verts=28, bevel=0.04, parent=g)
        # dark liner strip on top of walls
        for sx in (-1, 1):
            add_cube(name + f"_liner{sx}", (0.05, L - 0.16, 0.025), (sx * (w / 2 - 0.175), 0, 0.388), dark, parent=g)
        wc = None
        if wheel:
            wx = w * 0.275
            wy = -L * 0.265
            ww = w * 0.335
            gz = 0.58
            wg = empty(name + "_wheel", (wx, wy, gz), parent=g)
            add_cyl(name + "_axle", 0.040, ww + 0.10, (0, 0, 0), steel, rot=(0, math.radians(90), 0), verts=24, parent=wg)
            add_cyl(name + "_drum", 0.075, ww * 0.92, (0, 0, 0), dark, rot=(0, math.radians(90), 0), verts=24, parent=wg)
            R = 0.360
            chord = 2 * (R + 0.14) * math.sin(math.pi / 8) * 0.86
            for k in range(8):
                a = k * math.pi / 4 + math.pi / 8
                add_cube(f"{name}_blade{k}", (ww * 0.90, 0.045, 0.27), (0, R * math.cos(a), R * math.sin(a)),
                         steel, rot=(a, 0, 0), bevel=0.012, parent=wg)
                add_cube(f"{name}_arm{k}", (0.050, 0.050, 0.34), (0, 0.18 * math.cos(a + math.pi / 8 * 0), 0.18 * math.sin(a)),
                         dark, rot=(a, 0, 0), parent=wg)
            # spoked end wheels make the paddle wheel unmistakable
            for sx in (-1, 1):
                xr = sx * (ww * 0.475)
                add_torus(f"{name}_rim{sx}", 0.50, 0.030, (xr, 0, 0), cream,
                          rot=(0, math.radians(90), 0), major_segs=44, minor_segs=8, parent=wg)
                add_torus(f"{name}_rim2{sx}", 0.235, 0.022, (xr, 0, 0), dark,
                          rot=(0, math.radians(90), 0), major_segs=32, minor_segs=8, parent=wg)
                for k in range(8):
                    a = k * math.pi / 4 + math.pi / 8
                    add_cube(f"{name}_spoke{sx}_{k}", (0.035, 0.038, 0.31),
                             (xr, 0.34 * math.cos(a), 0.34 * math.sin(a)), dark, rot=(a, 0, 0), parent=wg)
            # motor + pipe on the bank
            add_cube(name + "_motor", (0.42, 0.34, 0.30), (w / 2 + 0.30, wy, 0.44), cream, bevel=0.04, parent=g)
            add_cube(name + "_motorTop", (0.46, 0.38, 0.06), (w / 2 + 0.30, wy, 0.61), roof, bevel=0.02, parent=g)
            add_cyl(name + "_pipe", 0.065, 0.62, (w / 2 + 0.02, wy + 0.18, 0.46), steel,
                    rot=(0, math.radians(90), 0), verts=16, parent=g)
            # foam mat under the wheel
            add_sphere(name + "_foam", 1.0, (wx, wy + 0.05, 0.325), foam_m, scale=(ww * 0.58, 0.50, 0.028),
                       segs=28, rings=10, parent=g)
            # world position of wheel and downstream direction for foam specs
            wxw = cx + wx * math.cos(rot) - wy * math.sin(rot)
            wyw = cy + wx * math.sin(rot) + wy * math.cos(rot)
            wheels.append(dict(grp=wg, speed=wheel_speed, ph=grng.uniform(0, 6.28), cx=wxw, cy=wyw,
                               rot=rot, ww=ww, foam_ob=None))
            foams.append(dict(cx=wxw, cy=wyw, rot=rot, ww=ww, wy=wy))
        if hoop:
            # hoop-house tunnel over the right part of the pond
            hx = -w * 0.16
            hlen = L * 0.42
            hcy = L * 0.10
            hr = w * 0.34
            hh = 1.45
            # translucent curved film + metal ribs
            prof = [(hr * math.cos(math.pi * i / 12), hh * math.sin(math.pi * i / 12)) for i in range(13)]
            verts, faces = [], []
            nseg = 8
            for j in range(nseg + 1):
                y = hcy - hlen / 2 + hlen * j / nseg
                for (x, z) in prof:
                    verts.append((hx + x, y, 0.30 + z))
            m = len(prof)
            for j in range(nseg):
                for i in range(m - 1):
                    a = j * m + i
                    faces.append((a, a + 1, a + m + 1, a + m))
            me = bpy.data.meshes.new(name + "_hoopfilm")
            me.from_pydata(verts, [], faces)
            me.update()
            fo = bpy.data.objects.new(name + "_hoopfilm", me)
            link(fo, g)
            me.materials.append(glass)
            for p in me.polygons:
                p.use_smooth = True
            for j in range(nseg + 1):
                y = hcy - hlen / 2 + hlen * j / nseg
                for i in range(0, len(prof) - 1, 2):
                    x0, z0 = prof[i]; x1, z1 = prof[i + 1]
                    ln = math.hypot(x1 - x0, z1 - z0)
                    ang = math.atan2(z1 - z0, x1 - x0)
                    add_cube(f"{name}_rib{j}_{i}", (ln, 0.035, 0.035), (hx + (x0 + x1) / 2, y, 0.30 + (z0 + z1) / 2),
                             steel, rot=(0, -ang, 0), parent=g)
        return g

    # foreground + mid rows
    make_pond("PondMain", 0.0, 1.2, 4.7, 14.6, rot_deg=-3.0, wheel=True, wheel_speed=1.55)
    make_pond("PondLeft", -6.15, 2.3, 4.2, 13.4, rot_deg=-3.0, wheel=True, wheel_speed=1.25, hoop=False)
    make_pond("PondRight", 6.25, 3.1, 4.2, 13.2, rot_deg=-3.0, wheel=False)
    make_pond("PondFarL", -6.0, 18.2, 4.2, 12.8, rot_deg=-3.0, wheel=False)
    make_pond("PondFarC", 0.0, 17.8, 4.7, 13.6, rot_deg=-3.0, wheel=True, wheel_speed=1.4)
    make_pond("PondFarR", 6.15, 18.6, 4.2, 13.0, rot_deg=-3.0, wheel=False)
    make_pond("PondBackL", -5.9, 32.2, 4.2, 11.4, rot_deg=-3.0, wheel=False)
    make_pond("PondBackC", 0.0, 32.0, 4.7, 11.8, rot_deg=-3.0, wheel=True, wheel_speed=1.3)
    make_pond("PondBackR", 6.1, 32.6, 4.2, 11.4, rot_deg=-3.0, wheel=False)

    # hoop house over the left foreground pond
    hx0, hcy0, hlen0, hr0, hh0 = -6.15, 4.0, 6.0, 1.95, 1.55
    prof = [(hr0 * math.cos(math.pi * i / 14), hh0 * math.sin(math.pi * i / 14)) for i in range(15)]
    verts, faces = [], []
    nseg = 10
    for j in range(nseg + 1):
        y = hcy0 - hlen0 / 2 + hlen0 * j / nseg
        for (x, z) in prof:
            verts.append((hx0 + x, y, 0.30 + z))
    m = len(prof)
    for j in range(nseg):
        for i in range(m - 1):
            a = j * m + i
            faces.append((a, a + 1, a + m + 1, a + m))
    me = bpy.data.meshes.new("HoopFilm")
    me.from_pydata(verts, [], faces)
    me.update()
    fo = bpy.data.objects.new("HoopFilm", me)
    link(fo)
    me.materials.append(glass)
    for p in me.polygons:
        p.use_smooth = True
    for j in range(nseg + 1):
        y = hcy0 - hlen0 / 2 + hlen0 * j / nseg
        for i in range(0, len(prof) - 1, 2):
            x0, z0 = prof[i]; x1, z1 = prof[i + 1]
            ln = math.hypot(x1 - x0, z1 - z0)
            ang = math.atan2(z1 - z0, x1 - x0)
            add_cube(f"HoopRib{j}_{i}", (ln, 0.038, 0.038), (hx0 + (x0 + x1) / 2, y, 0.30 + (z0 + z1) / 2),
                     steel, rot=(0, -ang, 0))

    # control cabin left of the main pond, with glowing windows
    bx, by = -2.55, 7.9
    add_cube("Cabin", (1.9, 1.45, 1.35), (bx, by, 0.675), cream, bevel=0.035)
    add_cube("CabinRoof", (2.12, 1.66, 0.12), (bx, by, 1.40), roof, bevel=0.03, rot=(0.08, 0, 0))
    add_cube("CabinWinA", (0.62, 0.035, 0.50), (bx - 0.42, by - 0.735, 0.82), window_m)
    add_cube("CabinWinB", (0.62, 0.035, 0.50), (bx + 0.42, by - 0.735, 0.82), window_m)
    add_cube("CabinDoor", (0.36, 0.045, 0.98), (bx + 0.02, by - 0.735, 0.52), roof)
    add_cube("CabinTank", (0.60, 0.60, 0.70), (bx + 1.35, by + 0.15, 0.35), steel, bevel=0.06)
    add_point("CabinLight", (bx, by - 1.2, 1.1), 22.0, (1.0, 0.60, 0.30), radius=0.3)

    # solar array on the left front field, tilted panels on frames
    panel_m = principled("SolarPanel", (0.008, 0.020, 0.045, 1), rough=0.12, metal=0.75,
                         **{"Coat Weight": 0.6, "Coat Roughness": 0.04})
    for r in range(2):
        for c in range(4):
            px = -11.6 + c * 1.05
            py = -8.8 + r * 2.1
            add_cube(f"Solar{r}_{c}", (0.92, 1.35, 0.035), (px, py, 0.62), panel_m,
                     rot=(math.radians(24), 0, 0), bevel=0.015)
            add_cube(f"SolarLeg{r}_{c}", (0.05, 0.05, 0.62), (px, py + 0.18, 0.31), steel)

    # storage tanks and pipework near the main pond start (right side)
    for i, (tx, ty) in enumerate([(3.95, -4.8), (4.72, -4.6), (5.48, -4.35)]):
        add_cyl(f"Tank{i}", 0.36, 1.25, (tx, ty, 0.625), cream, verts=40, bevel=0.06)
        add_cyl(f"TankCap{i}", 0.25, 0.10, (tx, ty, 1.29), steel, verts=28)
        add_torus(f"TankRing{i}", 0.365, 0.022, (tx, ty, 0.86), steel, major_segs=40, minor_segs=8)
    add_cube("TankManifold", (1.9, 0.10, 0.10), (4.7, -4.2, 0.50), steel)
    for i, tx in enumerate([3.95, 4.72, 5.48]):
        add_cube(f"TankPipes{i}", (0.09, 0.7, 0.09), (tx, -4.45, 0.50), steel)

    # shrubs / small trees around the edges
    srng = random.Random(303)
    for i in range(34):
        side = -1 if i % 2 == 0 else 1
        x = side * srng.uniform(9.5, 24.0)
        y = srng.uniform(-8.0, 40.0)
        r = srng.uniform(0.55, 1.15)
        add_sphere(f"Shrub{i}", r, (x, y, r * 0.72), leaf_m, scale=(1.0, srng.uniform(0.8, 1.2), srng.uniform(0.8, 1.15)),
                   segs=14, rings=8)

    # foam blobs trailing from each paddle wheel
    nfw = len(foams)
    per = 16
    foam_cloud = Cloud("FoamBlobs", max(1, nfw * per), foam_m, seed=17, subdiv=2, kind="ico")
    fblob = []
    frng = random.Random(707)
    for wi, fd in enumerate(foams):
        for k in range(per):
            idx = wi * per + k
            foam_cloud.objs[idx].visible_shadow = False
            fblob.append(dict(idx=idx, wi=wi, rad=frng.uniform(0.05, 0.34) * fd["ww"] / 1.5 + 0.05,
                              a0=frng.uniform(0, 6.28), sp=frng.uniform(0.25, 0.6),
                              size=frng.uniform(0.022, 0.060), ph=frng.uniform(0, 6.28),
                              trail=frng.uniform(0.0, 1.0), side=frng.uniform(-1, 1)))

    # lights: low warm sun (back/left), warm key, lime fill
    sun = add_sun("SunLamp", SUN_POS, 4.6, (1.0, 0.50, 0.22), angle_deg=1.6)
    warm_key = add_area("WarmKey", (-8.0, -6.0, 8.0), (0.0, 4.0, 0.3), 480.0, (1.0, 0.70, 0.44), size=7.0)
    lime_fill = add_area("LimeFill", (2.0, 1.0, 12.0), (0.5, 6.0, 0.3), 240.0, (0.55, 1.0, 0.72), size=9.0)
    front_fill = add_area("FrontFill", (4.0, -12.0, 4.0), (0.0, 0.0, 0.3), 95.0, (1.0, 0.78, 0.58), size=5.0)

    cam = make_camera(scene, lens=32, fstop=4.5, focus=8.0)
    cam.data.dof.aperture_blades = 0
    scene.view_settings.exposure = -0.70

    return dict(waters=waters, wheels=wheels, foams=foams, foam_cloud=foam_cloud, fblob=fblob, per=per,
                cam=cam, sun=sun, warm_key=warm_key, lime_fill=lime_fill)


def build(scene, ctx):
    global ctxdummy
    ctxdummy = ctx
    shot = ctx["shot"]
    S = _build_farm(scene, shot)
    cam = S["cam"]
    waters = S["waters"]; wheels = S["wheels"]; foam_cloud = S["foam_cloud"]; fblob = S["fblob"]; per = S["per"]
    foams = S["foams"]
    scene.frame_start, scene.frame_end = 1, SHOTS[shot]

    def update(f, t):
        u = clamp((f - 1) / (SHOTS[shot] - 1))
        for ws in waters:
            ws.update(t)
        # paddle wheels rotate, foam blobs pulse + trail downstream
        for wi, wd in enumerate(wheels):
            wd["grp"].rotation_euler = (t * wd["speed"] * 2.0 + wd["ph"], 0.0, 0.0)
        for d in fblob:
            fd = foams[d["wi"]]
            prog_ = (d["trail"] + t * 0.34 * (1.0 + 0.2 * d["sp"])) % 1.0
            # local coordinates: around the wheel then downstream (+Y)
            ang = d["a0"] + t * d["sp"] * 2.2
            lx = (d["rad"] * 0.9 * math.cos(ang) + fd["ww"] * 0.06)
            ly = fd["wy"] * 0.0 + 0.10 + fd["ww"] * 0.34 * math.sin(ang) * 0.45 + prog_ * 1.5
            # downstream is +Y in pond local, transform by pond rotation
            wx = fd["cx"] + lx * math.cos(fd["rot"]) - ly * math.sin(fd["rot"])
            wy = fd["cy"] + lx * math.sin(fd["rot"]) + ly * math.cos(fd["rot"])
            z = 0.315 + 0.020 * math.sin(t * 4.0 + d["ph"]) + 0.018 * prog_ * math.sin(ang * 2.0)
            size = d["size"] * 1.35 * (1.0 - 0.45 * prog_) * (1.0 + 0.18 * math.sin(t * 5.0 + d["ph"]))
            foam_cloud.set(d["idx"], (wx, wy, z), size)

        if shot == "pond":
            # descending aerial arc across the main pond, then rising toward the sunrise
            loc = catmull([(-2.6, -13.2, 7.2), (-2.7, -9.0, 6.2), (-2.2, -4.5, 5.4), (-1.3, 0.2, 4.8),
                           (-0.5, 4.4, 4.5)], smooth(u))
            tgt = catmull([(0.35, 3.2, 0.65), (0.10, 6.2, 0.62), (-0.20, 9.4, 0.65), (-0.35, 12.8, 0.72),
                           (-0.10, 16.5, 0.85)], smooth(u))
            focus = (tgt[0], tgt[1] - 2.0, 0.4)
            set_camera(cam, loc, tgt, focus=focus, lens=lerp(30, 32, smooth(u)), fstop=4.0,
                       roll=0.030 * math.sin(u * math.pi * 1.4 + 0.3))
            # a gentle hit at the "sunrise" start
            hit = math.exp(-max(0.0, t - 0.25) * 4.0) if t >= 0.25 else 0.0
            S["sun"].data.energy = 4.6 * (1.0 + 0.25 * hit)
        else:
            # low orbit around the turning paddle wheel: front-left -> front -> front-right
            loc = catmull([(-2.35, -7.55, 1.55), (-0.55, -7.85, 1.72), (1.05, -7.55, 1.88),
                           (2.55, -6.95, 2.10), (3.65, -6.25, 2.42)], smooth(u))
            tgt = catmull([(0.85, -2.65, 0.66), (1.00, -2.72, 0.64), (1.08, -2.74, 0.62),
                           (1.00, -2.62, 0.62), (0.72, -2.25, 0.66)], smooth(u))
            focus = (1.09, -2.73, 0.62)
            set_camera(cam, loc, tgt, focus=focus, lens=lerp(38, 43, smooth(u)), fstop=4.0,
                       roll=0.030 * math.sin(u * math.pi * 1.6 + 0.2))
            hp = math.exp(-((t - 2.9) ** 2) * 1.6)
            S["warm_key"].data.energy = 480.0 * (1.0 + 0.25 * hp)
            cam.location.z += 0.030 * math.exp(-((t - 3.1) ** 2) * 3.0) * math.sin(t * 38)

    update(1, 0.0)
    scene.frame_set(1)
    log(shot, "built")
    return update
