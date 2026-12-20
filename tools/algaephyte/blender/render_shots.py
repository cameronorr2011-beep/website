"""Render Algaephyte A-01 stills and the hero loop.

Usage:
  blender -b -P render_shots.py -- hero --out assets/algaephyte
  blender -b -P render_shots.py -- preview hero [anatomy ...]
  blender -b -P render_shots.py -- loop --out assets/algaephyte [--frames 96] [--res 1200x900] [--samples 10]
"""
import json
import sys
import time
from math import sin, cos, radians, pi
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import a01_build
import a01_studio

STILLS = {
    "hero": ("hero-still", "hero", 1600, 1200, 48, False),
    "anatomy": ("anatomy", "anatomy", 1600, 1200, 48, False),
    "exploded": ("exploded", "exploded", 1600, 1200, 56, True),
    "detail_lid": ("detail-lid", "detail_lid", 1400, 1050, 56, False),
    "detail_panel": ("detail-panel", "detail_panel", 1400, 1050, 48, False),
    "detail_pump": ("detail-pump", "detail_pump", 1400, 1050, 56, False),
    "detail_rear": ("detail-rear", "detail_rear", 1400, 1050, 40, False),
    "detail_light": ("detail-light", "detail_light", 1400, 1050, 48, False),
}


def project(scene, cam, p):
    co = world_to_camera_view(scene, cam, bpy.mathutils_vector(p))
    return {"x": round(co.x * 100.0, 2), "y": round((1.0 - co.y) * 100.0, 2)}


def _vec(p):
    from mathutils import Vector
    return Vector(p)


def parse_args():
    argv = sys.argv
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    opts = {"out": str(ROOT / "assets" / "algaephyte"), "preview": False, "shots": [],
            "frames": 96, "res": "1200x900", "samples": 10, "still_samples": None, "save_blend": False}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--out":
            opts["out"] = args[i + 1]; i += 2
        elif a == "--frames":
            opts["frames"] = int(args[i + 1]); i += 2
        elif a == "--res":
            opts["res"] = args[i + 1]; i += 2
        elif a == "--samples":
            opts["samples"] = int(args[i + 1]); i += 2
        elif a == "--still-samples":
            opts["still_samples"] = int(args[i + 1]); i += 2
        elif a == "--save-blend":
            opts["save_blend"] = True; i += 1
        elif a == "preview":
            opts["preview"] = True; i += 1
            while i < len(args) and not args[i].startswith("--"):
                opts["shots"].append(args[i]); i += 1
        else:
            opts["shots"].append(a); i += 1
    return opts


def render_still(b, M, cams, scene, key, outdir, preview=False, res_override=None, samples_override=None):
    label, camname, w, h, samples, exploded = STILLS[key]
    a01_build.set_exploded(b, exploded)
    scene.camera = cams[camname]
    if preview:
        w, h, samples = 800, 600, 12
        outdir.mkdir(parents=True, exist_ok=True)
        path = outdir / f"{label}_preview.jpg"
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 88
    else:
        if res_override:
            w, h = res_override
        if samples_override:
            samples = samples_override
        outdir.mkdir(parents=True, exist_ok=True)
        path = outdir / f"{label}.png"
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGB"
    a01_studio.configure_render(scene, w, h, samples, threshold=0.05 if preview else 0.03)
    scene.render.filepath = str(path)
    bpy.context.view_layer.update()
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    print(f"RENDERED {path.name}: {w}x{h} @ {samples} spp in {dt:.1f}s", flush=True)

    if key in ("anatomy", "exploded") and not preview:
        bpy.context.view_layer.update()
        cam = cams[camname]
        if key == "anatomy":
            data = {}
            for k, v in a01_build.ANATOMY_ANCHORS.items():
                co = world_to_camera_view(scene, cam, _vec(v["p"]))
                data[k] = {"x": round(co.x * 100.0, 2), "y": round((1.0 - co.y) * 100.0, 2), "name": v["name"]}
            (HERE / "anatomy-hotspots.json").write_text(json.dumps(data, indent=1) + "\n")
            print("HOTSPOTS anatomy:", json.dumps(data))
        else:
            data = {}
            for k, v in a01_build.EXPLODED_ANCHORS.items():
                co = world_to_camera_view(scene, cam, _vec(v["p"]))
                data[str(k)] = {"x": round(co.x * 100.0, 2), "y": round((1.0 - co.y) * 100.0, 2), "name": v["name"]}
            (HERE / "exploded-hotspots.json").write_text(json.dumps(data, indent=1) + "\n")
            print("HOTSPOTS exploded:", json.dumps(data))
    # leave the scene in the normal (assembled) state
    a01_build.set_exploded(b, False)
    return dt, path


def render_loop(b, M, cams, scene, outdir, frames=96, res=(1200, 900), samples=10):
    a01_build.set_exploded(b, False)
    cam = cams["hero"]
    scene.camera = cam
    outdir.mkdir(parents=True, exist_ok=True)
    a01_studio.configure_render(scene, res[0], res[1], samples, threshold=0.10)
    cy = scene.cycles
    cy.max_bounces = 4
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 3
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 6
    cy.adaptive_min_samples = 2
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    target = (0.005, 0.0, 0.228)
    base = (-0.37, -1.21, 0.49)
    dx, dy = base[0] - target[0], base[1] - target[1]
    rotor = b.empties["RotorGroup"]
    bubbles = b.empties["BubbleRig"]
    t_start = time.time()
    dir_frames = outdir / "frames"
    dir_frames.mkdir(exist_ok=True)
    for f in range(1, frames + 1):
        t = 2 * pi * (f - 1) / frames
        ang = radians(3.4) * sin(t)
        x = dx * cos(ang) - dy * sin(ang)
        y = dx * sin(ang) + dy * cos(ang)
        cam.location = (target[0] + x, target[1] + y, base[2] + 0.024 * sin(t + 0.6))
        a01_studio.look_at(cam, target)
        rotor.rotation_euler = (0.0, t / 3.0, 0.0)
        bubbles.location = (0.002 * sin(t), 0.0, 0.0035 * sin(t))
        a01_studio.pulse_lights(t)
        scene.frame_set(f)
        scene.render.filepath = str(dir_frames / f"loop_{f:04d}.png")
        tf = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"LOOP frame {f}/{frames} in {time.time() - tf:.1f}s (elapsed {time.time() - t_start:.0f}s)", flush=True)
    print(f"LOOP done: {frames} frames in {time.time() - t_start:.0f}s", flush=True)


def main():
    opts = parse_args()
    b, M, cams, scene = a01_build.build_all()
    outdir = Path(opts["out"])
    if opts["save_blend"]:
        blend = HERE / "algaephyte_a01.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        print("saved", blend)
    preview_dir = HERE / "preview"
    shots = opts["shots"] or ["hero"]
    timings = {}
    for key in shots:
        if key == "loop":
            res = tuple(int(v) for v in opts["res"].lower().split("x"))
            if opts["preview"]:
                render_loop(b, M, cams, scene, preview_dir, frames=4, res=(800, 600), samples=8)
            else:
                render_loop(b, M, cams, scene, outdir, frames=opts["frames"], res=res, samples=opts["samples"])
        elif key in STILLS:
            dt, path = render_still(b, M, cams, scene, key, preview_dir if opts["preview"] else outdir, preview=opts["preview"], samples_override=opts["still_samples"])
            timings[key] = round(dt, 1)
        else:
            print("unknown shot", key)
    if timings:
        print("TIMINGS", json.dumps(timings))


if __name__ == "__main__":
    main()
