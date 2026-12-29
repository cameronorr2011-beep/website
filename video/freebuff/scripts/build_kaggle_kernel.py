#!/usr/bin/env python3
"""Stage a Kaggle GPU kernel (probe or full render) for the Freebuff 3D hero shots.

The current freebuff_scene.py is embedded in the notebook (gzip + base64) so every
push carries the latest scene script; the assets come from the private dataset
cameronorrx/freebuff-3d-assets.

  python3 build_kaggle_kernel.py probe  --shots night,dawn,buffy,logo
  python3 build_kaggle_kernel.py frames --shots night,dawn,buffy,logo --samples 48
  KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels push -p /tmp/fbfilm/kernel-<name> --accelerator NvidiaL4
  KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels status cameronorrx/freebuff-3d-<name>
  KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels output cameronorrx/freebuff-3d-<name> -p /tmp/fbfilm/out-<name>
"""
from __future__ import annotations

import argparse
import base64
import gzip
import json
import os
import shutil
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[3]
BRAND = ROOT / "video" / "freebuff"
STAGE = Path("/tmp/fbfilm")
DATASET_ID = "cameronorrx/freebuff-3d-assets"
KERNEL_BASE = "cameronorrx/freebuff-3d-"
ACCELERATOR = os.environ.get("FB_KAGGLE_ACCEL", "NvidiaTeslaT4")   # default GPU (T4 x2); NvidiaL4 started but ran on CPU (not enabled for this account). Must be in kernel-metadata.json.


def md(s):
    return nbf.v4.new_markdown_cell(s.strip("\n"))


def code(s):
    return nbf.v4.new_code_cell(s.strip("\n"))


def build(name: str, shots: str, samples: int, frames: str, mode: str, gpu0: str = "", gpu1: str = "") -> Path:
    src = (BRAND / "scripts" / "freebuff_scene.py").read_text(encoding="utf-8")
    blob = base64.b64encode(gzip.compress(src.encode("utf-8"), 9)).decode("ascii")
    k = STAGE / f"kernel-{name}"
    if k.exists():
        shutil.rmtree(k)
    k.mkdir(parents=True)
    extra = f"--frames {frames} " if frames else ""
    if mode == "probe":
        extra += "--timing 1 "
    run_base = ('/tmp/blender/blender -b --factory-startup --python /kaggle/working/freebuff_scene.py -- '
                '--assets "$A" --out /kaggle/working/out --mode {mode} --shots {sh} '
                '--samples ' + str(samples) + ' --device gpu {fr}')
    if gpu0 or gpu1:
        def part(g, spec):
            sh, _, fr = spec.partition("@")
            fr = f"--frames {fr} " if fr else ""
            return f'( CUDA_VISIBLE_DEVICES={g} {run_base.format(mode=mode, sh=sh, fr=fr)}> /kaggle/working/render_{g}.log 2>&1; echo "gpu{g} exit=$?" ) &'
        parts = [part(g, sp) for g, sp in ((0, gpu0), (1, gpu1)) if sp]
        run_cmd = ("\n".join(parts) + "\nwait\n"
                   "for g in 0 1; do if [ -f /kaggle/working/render_$g.log ]; then echo \"--- gpu$g\"; "
                   "grep -E '^\\[fb\\]|Error|Traceback' /kaggle/working/render_$g.log | tail -12; fi; done")
    else:
        run_cmd = (run_base.format(mode=mode, sh=shots, fr=extra) + '> /kaggle/working/render.log 2>&1; '
                   'echo "blender exit=$?"; grep -E "^\\[fb\\]|Error|Traceback" /kaggle/working/render.log | tail -60')
    cells = [
        md(f"# Freebuff advert 3D hero shots - {name}\n\nPrivate render kernel (Blender 4.5 Cycles, Kaggle GPU). "
           f"Mode `{mode}`, shots `{shots}`, samples {samples}. Assets: `{DATASET_ID}` (Poly Haven CC0)."),
        code("!nvidia-smi; echo '---'; python -V; nproc; free -g | head -2; "
             "echo '---'; find /kaggle/input -maxdepth 6 -name 'freebuff-logo.svg' | head -3"),
        code("%%bash\nset -e\n"
             "if [ ! -x /tmp/blender/blender ]; then\n"
             "  curl -fsSL --retry 3 -m 280 -o /tmp/blender.tar.xz https://mirrors.ocf.berkeley.edu/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz \\\n"
             "    || curl -fsSL --retry 3 -m 280 -o /tmp/blender.tar.xz https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz\n"
             "  mkdir -p /tmp/blender && tar -xJf /tmp/blender.tar.xz -C /tmp/blender --strip-components=1\n"
             "fi\n/tmp/blender/blender --version | head -1"),
        code(f"import base64, gzip\nfrom pathlib import Path\n"
             f"blob = {blob!r}\n"
             f"Path('/kaggle/working/freebuff_scene.py').write_bytes(gzip.decompress(base64.b64decode(blob)))\n"
             f"print('scene script bytes:', Path('/kaggle/working/freebuff_scene.py').stat().st_size)"),
        code("%%bash\nset -u\n"
             "LOGO=$(find /kaggle/input -maxdepth 8 -name 'freebuff-logo.svg' | head -1)\n"
             "echo \"logo=$LOGO\"\n"
             "A=$(dirname \"$(dirname \"$LOGO\")\")\n"
             "echo \"assets=$A\"\n"
             "ls \"$A\" | head\n"
             f"{run_cmd}"),
        code("%%bash\ncd /kaggle/working\nls -la out | head -40\n"
             "du -sh out 2>/dev/null\n"
             "for d in out/*/; do echo \"$d $(ls $d | wc -l)\"; done\n"
             "grep -hE 'FULLRES|DONE|device=|Error|Traceback' render*.log | tail -12\n"
             "if [ -d out ]; then zip -qr -1 out.zip out; fi\nls -la out.zip 2>/dev/null"),
    ]
    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    }
    nbf.write(nb, str(k / f"{name}.ipynb"))
    meta = {
        "id": KERNEL_BASE + name, "title": f"Freebuff 3D {name}", "code_file": f"{name}.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_tpu": False, "enable_internet": True, "machine_shape": ACCELERATOR,
        "dataset_sources": [DATASET_ID], "competition_sources": [], "kernel_sources": [], "model_sources": [],
    }
    (k / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("staged", k)
    return k


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name", choices=["probe", "frames", "probe2", "frames2", "frames3"])
    ap.add_argument("--shots", default="night,dawn,buffy,logo")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--frames", default="")
    ap.add_argument("--mode", default="")
    ap.add_argument("--gpu0", default="", help="parallel plan for GPU 0: SHOTS[@f0:f1], e.g. dawn,logo")
    ap.add_argument("--gpu1", default="", help="parallel plan for GPU 1: SHOTS[@f0:f1], e.g. night,buffy@1:124")
    a = ap.parse_args()
    mode = a.mode or ("probe" if a.name.startswith("probe") else "frames")
    build(a.name, a.shots, a.samples, a.frames, mode, a.gpu0, a.gpu1)
