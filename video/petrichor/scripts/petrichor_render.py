#!/usr/bin/env python3
"""Blender entry point for the Petrichor 3D short.

Runs inside Blender 4.5:
  blender -b --factory-startup --python petrichor_render.py -- \
      --mode probe --scenes asphalt,soil --out /kaggle/working/out \
      --assets /kaggle/working/assets
Modes:
  check  - build every requested scene, report stats, render nothing
  probe  - render full-size QC stills at final settings
  final  - render frames 1..158 (scene frame) as JPEGs for compositing
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import petrichor_lib as L  # noqa: E402
import petrichor_scenes as S  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["check", "probe", "final"], default="probe")
    ap.add_argument("--scenes", default="all")
    ap.add_argument("--out", default="/tmp/petrichor_out")
    ap.add_argument("--assets", default="/tmp/petrichor/assets")
    ap.add_argument("--frames", default="", help="comma-separated local frames for probe (1..158)")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=L.RENDER_FRAMES)
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--resolution", default="", help="WxH for a fast timing check (optional)")
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-mblur", action="store_true", help="disable motion blur (faster final pass)")
    ap.add_argument("--volume-fast", action="store_true", help="coarser volume steps (faster final pass)")
    ap.add_argument("--adaptive", type=float, default=0.0, help="adaptive sampling threshold override")
    return ap.parse_args(argv)


def main():
    args = parse_args()
    L.ASSETS = Path(args.assets)
    L.RENDER_GPU = not args.cpu
    L.SAMPLE_OVERRIDE = args.samples or None
    L.NO_MBLUR = bool(args.no_mblur)
    L.VOL_FAST = bool(args.volume_fast)
    L.ADAPTIVE_OVERRIDE = args.adaptive or None
    outroot = Path(args.out)
    outroot.mkdir(parents=True, exist_ok=True)
    names = list(S.ORDER) if args.scenes == "all" else [x.strip() for x in args.scenes.split(",") if x.strip()]
    report = {"mode": args.mode, "scenes": {}, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for name in names:
        if name not in S.BUILDERS:
            raise SystemExit(f"unknown scene {name}; choose from {list(S.BUILDERS)}")
        t0 = time.time()
        print(f"\n=== SCENE {name} ({args.mode}) ===", flush=True)
        s = L.reset_scene()
        try:
            cfg = S.BUILDERS[name](s, args.mode, args)
        except Exception:
            traceback.print_exc()
            raise
        if args.resolution:
            w, h = args.resolution.lower().split("x")
            s.render.resolution_x = int(w); s.render.resolution_y = int(h)
        s.render.fps = L.FPS
        n_obj = len(bpy.data.objects)
        n_mesh = sum(1 for o in bpy.data.objects if o.type == "MESH")
        n_tri = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
        n_mat = len(bpy.data.materials)
        print(f"[{name}] built in {time.time() - t0:.1f}s: {n_obj} objects, {n_mesh} meshes, {n_tri} polys, {n_mat} mats; "
              f"samples={s.cycles.samples}, device={s.cycles.device}", flush=True)
        scene_rep = {"build_s": round(time.time() - t0, 1), "objects": n_obj, "polys": n_tri,
                     "samples": s.cycles.samples, "device": s.cycles.device, "config": cfg, "frames": {}}
        if args.mode == "check":
            report["scenes"][name] = scene_rep
            continue
        sdir = outroot / name
        sdir.mkdir(parents=True, exist_ok=True)
        if args.mode == "probe":
            if args.frames:
                frames = [int(x) for x in args.frames.split(",") if x.strip()]
            else:
                frames = S.PROBE_FRAMES.get(name, [35, 82, 130])
            for fr in frames:
                s.frame_set(fr)
                s.render.filepath = str(sdir / f"probe_{name}_f{fr:03d}.jpg")
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                dt = time.time() - t1
                scene_rep["frames"][str(fr)] = {"seconds": round(dt, 1), "path": s.render.filepath}
                print(f"[{name}] probe f{fr} in {dt:.1f}s -> {s.render.filepath}", flush=True)
        else:
            f0, f1 = args.start, args.end
            for fr in range(f0, f1 + 1):
                dst = sdir / f"{name}_{fr:04d}.jpg"
                if dst.exists() and dst.stat().st_size > 2000 and not args.force:
                    continue
                s.frame_set(fr)
                s.render.filepath = str(dst)
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                dt = time.time() - t1
                scene_rep["frames"][str(fr)] = round(dt, 1)
                print(f"[{name}] frame {fr}/{f1} in {dt:.1f}s", flush=True)
        report["scenes"][name] = scene_rep
        # persist incremental report
        (outroot / f"render_report_{name}.json").write_text(json.dumps(scene_rep, indent=2))
    report["elapsed_s"] = round(time.time() - sum(0 for _ in []) if False else 0, 1)
    rep_path = outroot / f"render_report_{args.mode}_{'_'.join(names) if len(names) <= 3 else 'all'}.json"
    rep_path.write_text(json.dumps(report, indent=2))
    print("REPORT", rep_path, flush=True)
    print("RENDER_DONE", flush=True)


if __name__ == "__main__":
    main()
