#!/usr/bin/env python3
"""Stage the Freebuff 3D film assets into /tmp/fbfilm/dataset for Kaggle (and local Blender runs).

Downloads nothing: it copies from .assets/ (the free asset library, tier 3) and
downsizes textures and HDRIs so the private Kaggle dataset stays small.

Run:  /tmp/fbvenv/bin/python video/freebuff/scripts/stage_kaggle.py
Then: KAGGLE_API_TOKEN="$KAGGLE" kaggle datasets create -p /tmp/fbfilm/dataset --dir-mode zip
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from PIL import Image
import cv2

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / ".assets"
OUT = Path("/tmp/fbfilm")
DS = OUT / "dataset"
AS = DS / "assets"
DATASET_ID = "cameronorrx/freebuff-3d-assets"

HDRIS = {
    "rogland_clear_night_8k.hdr": "night.hdr",
    "belfast_sunset_puresky_8k.hdr": "sunrise.hdr",
    "qwantani_dawn_puresky_8k.hdr": "dawn.hdr",
    "studio_small_08_8k.hdr": "studio.hdr",
}
MODELS = ["Sofa_01", "ArmChair_01", "CoffeeTable_01", "anthurium_botany_01", "calathea_orbifolia_01", "Lantern_01"]
MAX_TEX = 2048


def resize_jpg(src: Path, dst: Path, max_side: int = MAX_TEX) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src)
    if max(im.size) > max_side:
        s = max_side / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.convert("RGB").save(dst, quality=92)


def main() -> None:
    for sub in ("assets/hdri", "assets/models", "assets/textures", "assets/brand", "assets/fonts"):
        (DS / sub).mkdir(parents=True, exist_ok=True)

    # --- HDRIs at 2K -------------------------------------------------------
    for src_name, dst_name in HDRIS.items():
        im = cv2.imread(str(SRC / "hdri" / "polyhaven" / src_name), cv2.IMREAD_ANYDEPTH | cv2.IMREAD_ANYCOLOR)
        sm = cv2.resize(im, (2048, 1024), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(AS / "hdri" / dst_name), sm)

    # --- models (gltf + bin + textures <= 2K) ------------------------------
    for m in MODELS:
        sdir = SRC / "models" / "polyhaven" / m / "4k"
        ddir = AS / "models" / m
        ddir.mkdir(parents=True, exist_ok=True)
        for f in sdir.iterdir():
            if f.is_dir():
                for t in f.iterdir():
                    resize_jpg(t, ddir / f.name / (t.stem + ".jpg"))
            elif f.suffix.lower() in (".gltf", ".bin"):
                shutil.copy2(f, ddir / f.name)

    # --- PBR textures (floor wood, rug fabric) ------------------------------
    wood = SRC / "textures" / "polyhaven" / "dark_wood" / "4k"
    for key, out in (("diff", "diff"), ("nor_gl", "nor"), ("rough", "rough")):
        resize_jpg(wood / f"dark_wood_{key}_4k.jpg", AS / "textures" / "floor" / f"{out}.jpg")
    fab = SRC / "textures" / "ambientcg" / "Fabric030" / "Fabric030_4K-JPG"
    for key, out in (("Color", "diff"), ("NormalGL", "nor"), ("Roughness", "rough")):
        resize_jpg(fab / f"Fabric030_4K-JPG_{key}.jpg", AS / "textures" / "rug" / f"{out}.jpg")

    # --- brand + fonts ------------------------------------------------------
    brand = ROOT / "video" / "freebuff"
    shutil.copy2(brand / "shots" / "raw" / "freebuff-logo.svg", AS / "brand" / "freebuff-logo.svg")
    shutil.copy2(brand / "fonts" / "google_sans_flex_latin_normal.p.2iz7-er822e48.ttf", AS / "fonts" / "GoogleSansFlex.ttf")
    shutil.copy2(brand / "fonts" / "Anton-Regular.ttf", AS / "fonts" / "Anton.ttf")

    # --- scene script -------------------------------------------------------
    shutil.copy2(brand / "scripts" / "freebuff_scene.py", DS / "freebuff_scene.py")

    meta = {"title": "Freebuff 3D Assets", "id": DATASET_ID, "licenses": [{"name": "other"}]}
    (DS / "dataset-metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    total = sum(p.stat().st_size for p in DS.rglob("*") if p.is_file())
    print(f"staged {DS}: {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
