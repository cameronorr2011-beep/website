"""Stage private Kaggle CPU shard kernels for the PBR-1 film (fallback when batch GPU slots are full).

Each shard renders a contiguous frame range with Blender 4.5.3 Cycles on CPU, composites its
frames with finish_film.py at a 1920x1080 canvas (upscaling the raw render if the shard rendered
below 1080p), deletes raw PNGs, and exposes only final-####.jpg in /kaggle/working/out.
Pull every shard with `kaggle kernels output <id> -p <dir>` and pass the combined folder to
`tools/algaephyte-pbr/encode_film.py`.

Kaggle mounts attached datasets under a nested path such as /kaggle/input/datasets/<owner>/<slug>/,
so every cell locates the dataset by searching /kaggle/input for the film .blend file.

The Kaggle account limit is 5 concurrent batch CPU sessions. Push at most 5 shards at once and wait
for slots before pushing the rest.

Run:  python3 tools/algaephyte-pbr/build_kaggle_cpu_shards.py [--shards 10] [--samples 9] [--width 1440 --height 810]
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[2]
STAGE = Path("/tmp/algaephyte-film-kaggle")
DATASET_ID = "cameronorrx/algaephyte-pbr-1-film-assets"
TOTAL = 576

FIND_DS = 'DS=$(dirname "$(find /kaggle/input -maxdepth 7 -name \'algaephyte-pbr-1-film.blend\' | head -1)")'

BLENDER_DL = (
    "%%bash\nset -e\n"
    "if [ ! -x /tmp/blender/blender ]; then\n"
    "  curl -fL --retry 3 -m 280 -o /tmp/blender.tar.xz https://mirrors.ocf.berkeley.edu/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz \\\n"
    "    || curl -fL --retry 3 -m 280 -o /tmp/blender.tar.xz https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.5/blender-4.5.3-linux-x64.tar.xz\n"
    "  mkdir -p /tmp/blender && tar -xJf /tmp/blender.tar.xz -C /tmp/blender --strip-components=1\n"
    "fi\n"
    "/tmp/blender/blender --version | head -2\n"
)


def shard_id(i: int, n: int) -> str:
    return f"cameronorrx/algaephyte-pbr-1-film-cpu-s{i + 1:02d}of{n:02d}"


def split_ranges(n: int, start: int = 1, end: int = TOTAL):
    """Contiguous ranges covering [start, end]; the first shards get the extra frames."""
    total = end - start + 1
    base, rem = divmod(total, n)
    a = start
    for i in range(n):
        b = a + base + (1 if i < rem else 0) - 1
        yield i, a, b
        a = b + 1


def ranges(n: int):
    return split_ranges(n, 1, TOTAL)


def stage(n: int, samples: int, width: int, height: int, adaptive: float, start: int = 1, end: int = TOTAL, prefix: str = ""):
    meta_dir = STAGE / "cpu-shards"
    meta_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for i, a, b in split_ranges(n, start, end):
        kid = shard_id(i, n)
        slug = f"cpu-s{i + 1:02d}of{n:02d}"
        k = STAGE / f"shard-{slug}"
        if k.exists():
            shutil.rmtree(k)
        k.mkdir(parents=True)
        count = b - a + 1
        nb = nbf.v4.new_notebook()
        nb["cells"] = [
            nbf.v4.new_markdown_cell(
                f"# PBR-1 film CPU shard {i + 1}/{n} — frames {a}–{b}\n\n"
                "**Research concept. Synthetic visualisation. Not a built device.** Private fallback shard for the 24 s PBR-1 concept film "
                "(24 s = 24 h, 24 fps). It renders its frames with Blender 4.5.3 Cycles on CPU, composites overlays with "
                "`finish_film.py` at a 1920×1080 canvas, keeps only the final JPEGs and deletes raw PNGs."
            ),
            nbf.v4.new_code_cell(
                "!nproc; free -g | head -2; python -V; echo '--- input tree ---'; find /kaggle/input -maxdepth 5 | head -24"
            ),
            nbf.v4.new_code_cell(BLENDER_DL),
            nbf.v4.new_code_cell(
                "%%bash\nset -e\n"
                f"{FIND_DS}\n"
                "echo \"DATASET_DIR=$DS\"\n"
                "ls -lh \"$DS\" | head -16\n"
                "test -f \"$DS/algaephyte-pbr-1-film.blend\"\n"
                "/tmp/blender/blender -b \"$DS/algaephyte-pbr-1-film.blend\" --python \"$DS/render_film_frames.py\" -- \\\n"
                f"  --out /kaggle/working/raw --range {a} {b} --width {width} --height {height} --samples {samples} --adaptive {adaptive} --device cpu\n"
            ),
            nbf.v4.new_code_cell(
                "%%bash\nset -e\n"
                f"{FIND_DS}\n"
                "test -f \"$DS/finish_film.py\"\n"
                "python \"$DS/finish_film.py\" --raw /kaggle/working/raw --timeline \"$DS/film-timeline-pbr1-v1.json\" \\\n"
                "  --fonts \"$DS\" --out /kaggle/working/out --width 1920 --height 1080\n"
            ),
            nbf.v4.new_code_cell(
                "import pathlib, shutil\n"
                "d = pathlib.Path('/kaggle/working/out')\n"
                "files = sorted(d.glob('final-*.jpg'))\n"
                f"print('final frames:', len(files), 'expected:', {count})\n"
                "print('first:', files[0].name if files else None, 'last:', files[-1].name if files else None)\n"
                "shutil.rmtree('/kaggle/working/raw', ignore_errors=True)\n"
                f"assert len(files) == {count}, 'frame count mismatch'\n"
                f"print('SHARD_COMPLETE {slug}')\n"
            ),
        ]
        nb["metadata"] = {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        }
        nbf.write(nb, str(k / "shard.ipynb"))
        meta = {
            "id": kid,
            "title": f"Algaephyte PBR 1 Film CPU S{i + 1:02d}of{n:02d}",
            "code_file": "shard.ipynb",
            "language": "python",
            "kernel_type": "notebook",
            "is_private": True,
            "enable_gpu": False,
            "enable_tpu": False,
            "enable_internet": True,
            "dataset_sources": [DATASET_ID],
            "competition_sources": [],
            "kernel_sources": [],
            "model_sources": [],
        }
        (k / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
        entry = {"shard": i + 1, "id": kid, "first": a, "last": b, "count": count, "dir": str(k)}
        manifest.append(entry)
        print(f"staged {slug}: {a}-{b} ({count} frames) -> {k}")
    out = meta_dir / (f"manifest-{prefix}.json" if prefix else "manifest.json")
    out.write_text(json.dumps(
        {"total": TOTAL, "shards": n, "samples": samples, "width": width, "height": height,
         "adaptive": adaptive, "range": [start, end], "entries": manifest}, indent=2) + "\n")
    print("manifest:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shards", type=int, default=10)
    ap.add_argument("--samples", type=int, default=9)
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=810)
    ap.add_argument("--adaptive", type=float, default=0.08)
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=TOTAL)
    ap.add_argument("--prefix", default="")
    args = ap.parse_args()
    stage(args.shards, args.samples, args.width, args.height, args.adaptive, args.start, args.end, args.prefix)
