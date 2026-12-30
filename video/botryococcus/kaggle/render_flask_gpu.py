"""Kaggle GPU kernel: render the Botryococcus `flask` shot (210 frames) and the `colony` end-card
frame (0360) with Blender 4.5.3 Cycles on a T4, then leave the JPEGs in /kaggle/working/out.

Paste this file into a Kaggle kernel (script or notebook cell):
  - Accelerator: GPU T4 x1  (machine_shape NvidiaTeslaT4)
  - Internet: on
  - Output: /kaggle/working/out/flask/0001.jpg .. 0210.jpg and /kaggle/working/out/colony/0360.jpg

It is also pushed with KAGGLE_SAVE_KERNEL from the website repo. Nothing here needs a login.
"""
import os
import shutil
import subprocess
import sys
import time
import urllib.request

RAW = "https://raw.githubusercontent.com/cameronorr2011-beep/website/main/video/botryococcus/"
WORK = "/kaggle/working"
REPO = os.path.join(WORK, "bc")          # scripts + assets fetched from GitHub
OUT = os.path.join(WORK, "out")
BL_DIR = "/tmp/blender453"
BL_URL = "https://download.blender.org/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz"

FILES = [
    "scripts/bc_common.py", "scripts/bc_render.py", "scripts/bc_flask.py", "scripts/bc_colony.py",
    "assets/hdri/studio_small_08_2k.hdr",
    "assets/textures/wood_table_001_diff_2k.jpg", "assets/textures/wood_table_001_rough_2k.jpg",
    "assets/textures/wood_table_001_nor_gl_2k.jpg", "assets/textures/wood_table_001_disp_2k.jpg",
    "assets/flask/grad_print.png", "assets/flask/label.png",
]
# optional overrides when testing a branch build: KSRC=owner/repo/branch
SRC = os.environ.get("BC_RAW", RAW)


def fetch(rel):
    dst = os.path.join(REPO, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    url = SRC + rel
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "orr-biologicals-render/1.0"})
            data = urllib.request.urlopen(req, timeout=120).read()
            open(dst, "wb").write(data)
            print("fetched", rel, len(data), flush=True)
            return
        except Exception as e:  # noqa
            print("fetch fail", rel, e, flush=True)
            time.sleep(3)
    raise SystemExit("could not fetch " + rel)


def run(cmd, **kw):
    print("+", " ".join(cmd), flush=True)
    p = subprocess.run(cmd, **kw)
    print("exit", p.returncode, flush=True)
    return p.returncode


def main():
    print("python", sys.version, flush=True)
    os.system("nvidia-smi || true")
    os.system("df -h /kaggle/working /tmp || true")
    # 1. Blender 4.5.3 LTS
    bl = os.path.join(BL_DIR, "blender")
    if not os.path.exists(bl):
        os.makedirs("/tmp/bl", exist_ok=True)
        print("downloading Blender...", flush=True)
        rc = run(["bash", "-lc", f"cd /tmp/bl && curl -L --retry 3 -o bl.tar.xz {BL_URL} && ls -l bl.tar.xz && tar -xf bl.tar.xz && rm -rf {BL_DIR} && mv blender-4.5.3-linux-x64 {BL_DIR}"])
        if rc != 0:
            raise SystemExit("Blender download/extract failed")
    print(run(["bash", "-lc", f"{bl} --version | head -3"], capture_output=False), flush=True)
    # 2. scripts + assets
    for rel in FILES:
        fetch(rel)
    os.makedirs(OUT, exist_ok=True)
    env = dict(os.environ)
    env["LD_LIBRARY_PATH"] = "/usr/local/nvidia/lib64:" + env.get("LD_LIBRARY_PATH", "")
    script = os.path.join(REPO, "scripts", "bc_render.py")
    base = [bl, "-b", "--factory-startup", "-t", "4", "--python", script, "--"]
    # 3. flask: 210 frames at 1080x1920, 256 samples, GPU
    t0 = time.time()
    rc = run(base + ["--shot", "flask", "--out", OUT, "--width", "1080", "--height", "1920", "--samples", "256",
                     "--device", "gpu", "--assets", os.path.join(REPO, "assets"), "--fonts", os.path.join(REPO, "fonts")],
             env=env)
    print("flask rc", rc, "seconds", round(time.time() - t0, 1), flush=True)
    if rc != 0:
        raise SystemExit(rc)
    # 4. colony frame 360 for the end card (single frame, same high settings)
    t1 = time.time()
    rc = run(base + ["--shot", "colony", "--out", OUT, "--width", "1080", "--height", "1920", "--samples", "256",
                     "--device", "gpu", "--start", "360", "--end", "360",
                     "--assets", os.path.join(REPO, "assets"), "--fonts", os.path.join(REPO, "fonts")],
             env=env)
    print("colony rc", rc, "seconds", round(time.time() - t1, 1), flush=True)
    fl = sorted(os.listdir(os.path.join(OUT, "flask")))
    print("flask frames:", len(fl), fl[:2], fl[-2:], flush=True)
    print("colony:", os.listdir(os.path.join(OUT, "colony")) if os.path.isdir(os.path.join(OUT, "colony")) else "MISSING", flush=True)
    # keep the working dir tidy: drop Blender and the source copy, keep only out/
    for d in ("/tmp/bl", BL_DIR, os.path.join(REPO, "scripts", "__pycache__")):
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    main()
