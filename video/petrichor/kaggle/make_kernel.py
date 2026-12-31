#!/usr/bin/env python3
"""Build a self-contained Kaggle script kernel folder for a Petrichor GPU job, and optionally push it.

Usage:
  python3 make_kernel.py --mode probe --tag probe01 --out /tmp/petrichor/kjobs/probe01 [--push] [--slug petrichor-probe-01]
        [--accelerator NvidiaTeslaT4] [--timeout 32400] [--scenes all] [--frames 18,78,138] [--samples 0]
  python3 make_kernel.py --mode final --tag final_a --scenes asphalt,soil,porch --out /tmp/petrichor/kjobs/final_a --push --slug petrichor-final-a
The kernel embeds the Blender scripts (gzip+base64) so it does not depend on GitHub at runtime.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS_DIR = HERE.parent / "scripts"
TEMPLATE = HERE / "kernel_template.py"
SCRIPT_FILES = [
    "fetch_assets.py", "petrichor_lib.py", "petrichor_scenes.py", "petrichor_render.py",
    "petrichor_scene_porch.py", "petrichor_scene_forest.py", "petrichor_scene_window.py",
    "petrichor_scene_petals.py", "petrichor_scene_steam.py",
]


def bundle():
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for name in SCRIPT_FILES:
            p = SCRIPTS_DIR / name
            ti = tf.gettarinfo(str(p), arcname=name)
            ti.uid = ti.gid = 0; ti.uname = ti.gname = "root"; ti.mtime = 0
            with open(p, "rb") as f:
                tf.addfile(ti, f)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["probe", "final", "check"], required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--scenes", default="all")
    ap.add_argument("--frames", default="")
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--start", type=int, default=None)
    ap.add_argument("--end", type=int, default=None)
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--adaptive", type=float, default=0.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--slug", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--accelerator", default="NvidiaTeslaT4")
    ap.add_argument("--timeout", type=int, default=32400)
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--wait", action="store_true", help="poll status after push until it leaves queued or --wait-max seconds pass")
    ap.add_argument("--wait-max", type=int, default=900)
    args = ap.parse_args()

    job = {"mode": args.mode, "tag": args.tag, "scenes": args.scenes}
    if args.frames:
        job["frames"] = args.frames
    if args.samples:
        job["samples"] = args.samples
    if args.start is not None:
        job["start"] = args.start; job["end"] = args.end
    if args.cpu:
        job["cpu"] = True
    if args.fast:
        job["fast"] = True
    if args.adaptive:
        job["adaptive"] = args.adaptive
    b64 = bundle()
    tpl = TEMPLATE.read_text()
    code = tpl.replace("__JOB_JSON__", json.dumps(job)).replace("__SCRIPTS_B64__", b64)
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    slug = args.slug or f"petrichor-{args.tag}"
    title = args.title or slug
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": f"cameronorrx/{slug}", "title": title, "code_file": "kernel.py", "language": "python",
        "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
        "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": [],
    }, indent=2))
    (out / "kernel.py").write_text(code)
    print(f"kernel folder: {out} ({len(code) / 1024:.0f} KB, slug cameronorrx/{slug}, accelerator {args.accelerator})")
    if args.push:
        env = dict(**__import__("os").environ)
        tok = env.get("KAGGLE_API_TOKEN") or env.get("KAGGLE_KEY")
        if not tok:
            raise SystemExit("KAGGLE_API_TOKEN not set")
        cmd = [sys.executable, "-m", "kaggle", "kernels", "push", "-p", str(out), "--accelerator", args.accelerator, "-t", str(args.timeout)]
        r = subprocess.run(cmd, env={**env, "PYTHONPATH": "/tmp/petrichor/pylib:" + env.get("PYTHONPATH", "")},
                           capture_output=True, text=True)
        print(r.stdout[-1500:] + r.stderr[-1500:])
        if r.returncode != 0:
            raise SystemExit(r.returncode)
        if args.wait:
            import time, urllib.request
            H = {"Authorization": f"Bearer {tok}"}
            t0 = time.time()
            while time.time() - t0 < args.wait_max:
                time.sleep(20)
                req = urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName=cameronorrx&kernelSlug={slug}", headers=H)
                try:
                    with urllib.request.urlopen(req, timeout=30) as rr:
                        st = json.loads(rr.read().decode())
                except Exception as e:
                    print("status error", e); continue
                print(f"  [{int(time.time() - t0):4d}s] status={st.get('status')} msg={st.get('failureMessage', '')[:200]}", flush=True)
                if st.get("status") not in ("queued",):
                    break


if __name__ == "__main__":
    main()
