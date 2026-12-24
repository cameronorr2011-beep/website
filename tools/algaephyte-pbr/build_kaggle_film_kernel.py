"""Stage the private Kaggle dataset + GPU kernel that renders the PBR-1 film with Blender Cycles.

Run:  python3 tools/algaephyte-pbr/build_kaggle_film_kernel.py
Outputs staging folders under /tmp/algaephyte-film-kaggle/:
  dataset/                       upload with `kaggle datasets create -p ... --dir-mode zip`
  kernel-probe/                  short GPU probe (2 frames) to measure devices + speed
  kernel/                        full 576-frame render (resumable), composite, encode, cleanup

The Kaggle GPU concurrency limit is account-wide; push the kernel when a slot is free:
  KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels push -p /tmp/algaephyte-film-kaggle/kernel-probe --accelerator NvidiaTeslaT4
  KAGGLE_API_TOKEN="$KAGGLE" kaggle datasets create -p /tmp/algaephyte-film-kaggle/dataset --dir-mode zip
  KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels push -p /tmp/algaephyte-film-kaggle/kernel --accelerator NvidiaTeslaT4
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[2]
STAGE = Path("/tmp/algaephyte-film-kaggle")
DATASET_ID = "cameronorrx/algaephyte-pbr-1-film-assets"
KERNEL_ID = "cameronorrx/algaephyte-pbr-1-film-render"
PROBE_ID = "cameronorrx/algaephyte-pbr-1-film-probe"

# Kaggle mounts attached datasets under a nested path such as
# /kaggle/input/datasets/<owner>/<slug>/ (or /kaggle/input/<slug>/ on older runners), so every
# bash cell locates the dataset by searching /kaggle/input for the film .blend file.
FIND_DS = 'DS=$(dirname "$(find /kaggle/input -maxdepth 7 -name \'algaephyte-pbr-1-film.blend\' | head -1)")'


def md(s):
    return nbf.v4.new_markdown_cell(s.strip("\n"))


def code(s):
    return nbf.v4.new_code_cell(s.strip("\n"))


def write_nb(path: Path, cells):
    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    }
    nbf.write(nb, str(path))


def stage_dataset():
    ds = STAGE / "dataset"
    if ds.exists():
        shutil.rmtree(ds)
    # Flat dataset root: Kaggle's "--dir-mode zip" zips each sub-directory separately, so keep every
    # file at the root and let the kernel read them directly from /kaggle/input/<dataset>/.
    ds.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "assets/algaephyte-pbr/algaephyte-pbr-1-film.blend", ds / "algaephyte-pbr-1-film.blend")
    for name in ("finish_film.py", "encode_film.py"):
        shutil.copy2(ROOT / "tools/algaephyte-pbr" / name, ds / name)
    shutil.copy2(ROOT / "tools/blender/render_film_frames.py", ds / "render_film_frames.py")
    shutil.copy2(ROOT / "algaephyte/pbr/data/film/film-timeline-pbr1-v1.json", ds / "film-timeline-pbr1-v1.json")
    for f in (ROOT / "tools/algaephyte-pbr/fonts").glob("*.ttf"):
        shutil.copy2(f, ds / f.name)
    meta = {
        "title": "Algaephyte PBR-1 Film Assets",
        "id": DATASET_ID,
        "licenses": [{"name": "other"}],
    }
    (ds / "dataset-metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("dataset staged:", ds, f"({sum(p.stat().st_size for p in ds.rglob('*') if p.is_file()) / 1048576:.1f} MB)")


def stage_probe():
    k = STAGE / "kernel-probe"
    if k.exists():
        shutil.rmtree(k)
    k.mkdir(parents=True)
    cells = [
        md("# PBR-1 film GPU probe\n\nResearch-concept synthetic visualisation. Checks the Kaggle GPU device and Blender download before the full 576-frame render."),
        code("!nvidia-smi; echo '---'; python -V; nproc; free -g | head -2; find /kaggle/input -maxdepth 5 | head -20"),
        code(
            "%%bash\nset -e\n"
            "if [ ! -x /tmp/blender/blender ]; then\n"
            "  curl -fL --retry 3 -m 280 -o /tmp/blender.tar.xz https://mirrors.ocf.berkeley.edu/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz \\\n"
            "    || curl -fL --retry 3 -m 280 -o /tmp/blender.tar.xz https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz\n"
            "  mkdir -p /tmp/blender && tar -xJf /tmp/blender.tar.xz -C /tmp/blender --strip-components=1\n"
            "fi\n"
            "/tmp/blender/blender --version | head -2\n"
        ),
        code(
            "%%bash\nset -e\n"
            f"{FIND_DS}\n"
            "echo \"DATASET_DIR=$DS\"\n"
            "/tmp/blender/blender -b \"$DS/algaephyte-pbr-1-film.blend\" --python \"$DS/render_film_frames.py\" -- \\\n"
            "  --out /kaggle/working/probe --frames 60,360 --width 1280 --height 720 --samples 24 --adaptive 0.06 --device gpu --require-gpu --force\n"
        ),
        code("!ls -lh /kaggle/working/probe; echo 'PROBE_COMPLETE'"),
    ]
    write_nb(k / "probe.ipynb", cells)
    meta = {
        "id": PROBE_ID, "title": "Algaephyte PBR 1 Film Probe", "code_file": "probe.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_tpu": False, "enable_internet": True,
        "dataset_sources": [DATASET_ID], "competition_sources": [], "kernel_sources": [], "model_sources": [],
    }
    (k / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("probe kernel staged:", k)


def stage_full():
    k = STAGE / "kernel"
    if k.exists():
        shutil.rmtree(k)
    k.mkdir(parents=True)
    cells = [
        md(
            "# Algaephyte PBR-1 — 24-second concept film render (Blender Cycles, Kaggle GPU)\n\n"
            "**Research concept. Synthetic visualisation. Not a built device and not measured performance.**\n\n"
            "This private kernel renders the 576 frames of the PBR-1 concept film from the Blender scene staged in the private dataset "
            "`algaephyte-pbr-1-film-assets`. The scene reads the light timeline produced by `algaephyte_pbr1_film_timeline.ipynb` "
            "(24 s = 24 h, 24 fps). The overlay compositor and encoder come from the same dataset. Rendering is resumable: existing frames are skipped."
        ),
        code("!nvidia-smi; echo '---'; python -V; nproc; free -g | head -2; df -h /kaggle/working | tail -1; echo '--- input ---'; find /kaggle/input -maxdepth 5 | head -20"),
        code(
            "%%bash\nset -e\n"
            "if [ ! -x /tmp/blender/blender ]; then\n"
            "  curl -fL --retry 3 -m 280 -o /tmp/blender.tar.xz https://mirrors.ocf.berkeley.edu/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz \\\n"
            "    || curl -fL --retry 3 -m 280 -o /tmp/blender.tar.xz https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz\n"
            "  mkdir -p /tmp/blender && tar -xJf /tmp/blender.tar.xz -C /tmp/blender --strip-components=1\n"
            "fi\n"
            "/tmp/blender/blender --version | head -2\n"
        ),
    ]
    # Four resumable render cells so progress survives a cell failure/timeout.
    ranges = [(1, 144), (145, 288), (289, 432), (433, 576)]
    for i, (a, b) in enumerate(ranges):
        cells.append(
            code(
                f"# Render frames {a}-{b} (leg {i + 1} of 4). Skips frames already in /kaggle/working/raw.\n"
                "%%bash\nset -e\n"
                f"{FIND_DS}\n"
                "echo \"DATASET_DIR=$DS\"\n"
                "/tmp/blender/blender -b \"$DS/algaephyte-pbr-1-film.blend\" --python \"$DS/render_film_frames.py\" -- \\\n"
                f"  --out /kaggle/working/raw --range {a} {b} --width 1920 --height 1080 --samples 32 --adaptive 0.045 --device gpu --require-gpu\n"
            )
        )
    cells += [
        code(
            "# Composite studio field + editorial overlays (HUD clock, channel bars, titles) from the Kaggle timeline.\n"
            "%%bash\nset -e\n"
            f"{FIND_DS}\n"
            "python \"$DS/finish_film.py\" --raw /kaggle/working/raw --timeline \"$DS/film-timeline-pbr1-v1.json\" \\\n"
            "  --fonts \"$DS\" --out /kaggle/working/final\n"
            "ls /kaggle/working/final | wc -l\n"
        ),
        code(
            "# Encode web MP4/WebM, poster, chapter stills and contact sheet.\n"
            "%%bash\nset -e\n"
            f"{FIND_DS}\n"
            "python -m pip install -q imageio-ffmpeg\n"
            "python \"$DS/encode_film.py\" --final /kaggle/working/final --out /kaggle/working/deliverables\n"
            "ls -lh /kaggle/working/deliverables\n"
        ),
        code(
            "# Keep the output zip small: drop raw + composited frames only after encoding succeeded.\n"
            "import shutil, pathlib\n"
            "d = pathlib.Path('/kaggle/working/deliverables')\n"
            "need = ['algaephyte-pbr-1-film-1080p.mp4', 'algaephyte-pbr-1-film-720p.mp4', 'algaephyte-pbr-1-film-1080p.webm', 'algaephyte-pbr-1-film-poster.webp']\n"
            "missing = [n for n in need if not (d / n).exists()]\n"
            "print('missing deliverables:', missing)\n"
            "if not missing:\n"
            "    for p in ('/kaggle/working/raw', '/kaggle/working/final', '/kaggle/working/probe'):\n"
            "        shutil.rmtree(p, ignore_errors=True)\n"
            "    print('RENDER_PIPELINE_COMPLETE')\n"
        ),
    ]
    write_nb(k / "film_render.ipynb", cells)
    meta = {
        "id": KERNEL_ID, "title": "Algaephyte PBR 1 Film Render", "code_file": "film_render.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_tpu": False, "enable_internet": True,
        "dataset_sources": [DATASET_ID], "competition_sources": [], "kernel_sources": [], "model_sources": [],
    }
    (k / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("full kernel staged:", k)


if __name__ == "__main__":
    STAGE.mkdir(parents=True, exist_ok=True)
    stage_dataset()
    stage_probe()
    stage_full()
