#!/usr/bin/env python3
"""Download the CC0 Poly Haven assets used by the Petrichor 3D scenes.

Textures and HDRIs are fetched at 2k, models at 1k or 2k glTF (with their
buffers and image maps). Everything lands in <dest>/textures, <dest>/hdris,
<dest>/models. Poly Haven assets are CC0 1.0.

Run:  python3 scripts/fetch_assets.py --dest /tmp/petrichor/assets
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import posixpath
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "petrichor-short-build/1.0 (https://github.com/cameronorr2011-beep/website)"}

TEXTURES = {
    # id: resolution
    "asphalt_03": "2k",
    "worn_asphalt": "2k",
    "brown_mud_03": "2k",
    "mud_forest": "2k",
    "forrest_ground_01": "2k",
    "leaves_forest_ground": "2k",
    "pine_bark": "2k",
    "knotted_pine_bark": "2k",
    "knitted_fleece": "2k",
    "rough_linen": "2k",
    "beige_wall_001": "2k",
    "rusty_corrugated_iron": "2k",
    "weathered_planks": "2k",
    "brown_planks_09": "2k",
    "dark_wood": "2k",
    "rough_wood": "2k",
}

HDRIS = {
    # id: resolution
    "kloppenheim_06_puresky": "2k",
    "belfast_sunset_puresky": "2k",
    "overcast_soil_puresky": "2k",
    "qwantani_dusk_2_puresky": "2k",
    "misty_pines": "2k",
    "kloofendal_misty_morning_puresky": "2k",
    "rosendal_park_sunset_puresky": "2k",
}

MODELS = {
    # id: resolution
    "Rockingchair_01": "2k",
    "Lantern_01": "2k",
    "fern_02": "1k",
    "dandelion_01": "2k",
    "planter_pot_clay": "2k",
    "rock_moss_set_01": "1k",
    "potted_plant_01": "2k",
    "book_encyclopedia_set_01": "1k",
    "mid_century_lounge_chair": "2k",
    "grass_medium_01": "1k",
}


def get_bytes(url: str, timeout: int = 120, tries: int = 4) -> bytes:
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5 * (k + 1))
    raise RuntimeError(f"download failed: {url}: {last}")


def get_json(url: str):
    return json.loads(get_bytes(url, timeout=60))


def save(url: str, dst: Path, skip_existing: bool = True, min_size: int = 100) -> int:
    if skip_existing and dst.exists() and dst.stat().st_size >= min_size:
        return dst.stat().st_size
    dst.parent.mkdir(parents=True, exist_ok=True)
    data = get_bytes(url)
    tmp = dst.with_suffix(dst.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(dst)
    return len(data)


def fetch_texture(tid: str, res: str, dest: Path) -> list[str]:
    files = get_json(f"https://api.polyhaven.com/files/{tid}")
    out = dest / "textures" / tid
    picked = {}
    for key, suffix in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"),
                        ("Displacement", "disp"), ("AO", "ao")):
        node = files.get(key, {}).get(res) or files.get(key, {}).get("1k")
        if not node:
            continue
        j = node.get("jpg") or node.get("png")
        if not j:
            continue
        ext = ".jpg" if "jpg" in node else ".png"
        dst = out / f"{tid}_{suffix}{ext}"
        save(j["url"], dst)
        picked[suffix] = dst.name
    return [f"{tid}: {picked}"]


def fetch_hdri(hid: str, res: str, dest: Path) -> list[str]:
    files = get_json(f"https://api.polyhaven.com/files/{hid}")
    node = files["hdri"][res]
    hdr = node.get("hdr") or node.get("exr")
    dst = dest / "hdris" / f"{hid}.hdr"
    save(hdr["url"], dst, min_size=1000)
    return [f"{hid}: {dst.stat().st_size / 1e6:.1f} MB"]


def fetch_model(mid: str, res: str, dest: Path) -> list[str]:
    files = get_json(f"https://api.polyhaven.com/files/{mid}")
    g = files["gltf"][res]["gltf"]
    base_url = g["url"]
    out = dest / "models" / mid
    out.mkdir(parents=True, exist_ok=True)
    gpath = out / f"{mid}.gltf"
    save(base_url, gpath, min_size=100)
    doc = json.loads(gpath.read_text())
    include = g.get("include") or {}
    total = gpath.stat().st_size
    done = 0
    if include:
        for uri, inc in include.items():
            rel = urllib.parse.unquote(uri)
            dst = out / rel
            url = inc.get("url") or urllib.parse.urljoin(base_url, urllib.parse.quote(uri))
            total += save(url, dst, min_size=20)
            done += 1
    else:
        urls = []
        for b in doc.get("buffers", []):
            urls.append(b.get("uri"))
        for im in doc.get("images", []):
            urls.append(im.get("uri"))
        for uri in sorted(set(u for u in urls if u and not u.startswith("data:"))):
            rel = urllib.parse.unquote(uri)
            dst = out / rel
            url = urllib.parse.urljoin(base_url, urllib.parse.quote(uri))
            total += save(url, dst, min_size=20)
            done += 1
    return [f"{mid}: {total / 1e6:.1f} MB, {done} deps"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default="/tmp/petrichor/assets")
    ap.add_argument("--only", default="", help="textures, hdris, or models")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    dest = Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)
    jobs = []
    if args.only in ("", "textures"):
        jobs += [(fetch_texture, tid, res, dest) for tid, res in TEXTURES.items()]
    if args.only in ("", "hdris"):
        jobs += [(fetch_hdri, hid, res, dest) for hid, res in HDRIS.items()]
    if args.only in ("", "models"):
        jobs += [(fetch_model, mid, res, dest) for mid, res in MODELS.items()]
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(fn, *a): a[0] for fn, *a in jobs}
        for fut in cf.as_completed(futs):
            name = futs[fut]
            try:
                for line in fut.result():
                    print("ok", line, flush=True)
            except Exception as e:  # noqa: BLE001
                print("FAIL", name, e, flush=True)
                raise
    print(f"done in {time.time() - t0:.1f}s -> {dest}", flush=True)


if __name__ == "__main__":
    main()
