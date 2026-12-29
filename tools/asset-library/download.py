#!/usr/bin/env python3
"""Linux/macOS port of download.ps1: download the free asset library from manifest.json.

Usage: python3 tools/asset-library/download.py --budget-gb 25 --dest .assets
Picks tier 3 (full) at 25 GB: all level-3 files plus the level-0 shared
video/music/sfx/images. Resumable (.part + Range), size + MD5 checks,
extracts ambientCG zips, writes _download-manifest.json and LICENSES.txt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def tier_for(gb: int) -> int:
    return 1 if gb <= 5 else 2 if gb <= 15 else 3


def md5(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest().lower()


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest().lower()


def good(item: dict, path: Path) -> bool:
    if not path.exists():
        return False
    size = int(item.get("size") or 0)
    if size > 0 and path.stat().st_size != size:
        return False
    want = (item.get("md5") or "").lower()
    if want and md5(path) != want:
        return False
    return True


def fmt(n: float) -> str:
    if n >= 1e9:
        return f"{n / 1e9:.2f} GB"
    if n >= 1e6:
        return f"{n / 1e6:.1f} MB"
    if n >= 1e3:
        return f"{n / 1e3:.0f} KB"
    return f"{int(n)} B"


def download(item: dict, dest: Path, force: bool = False) -> str:
    final = dest / item["path"]
    final.parent.mkdir(parents=True, exist_ok=True)
    part = final.with_name(final.name + ".part")
    expected = int(item.get("size") or 0)
    if not force and good(item, final):
        return "skipped"
    if final.exists():
        final.unlink()
    if force and part.exists():
        part.unlink()

    for attempt in range(1, 5):
        start = part.stat().st_size if part.exists() else 0
        if expected > 0 and start >= expected:
            part.unlink()
            start = 0
        req = urllib.request.Request(item["url"], headers={"User-Agent": "AssetLibraryDownloader/1.0"})
        if start > 0:
            req.add_header("Range", f"bytes={start}-")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                code = resp.status
                append = code == 206 and start > 0
                if not append:
                    start = 0
                mode = "ab" if append else "wb"
                with part.open(mode) as fh:
                    while True:
                        block = resp.read(1 << 20)
                        if not block:
                            break
                        fh.write(block)
            break
        except Exception as exc:  # noqa: BLE001
            print(f"      retry {attempt}: {exc}", flush=True)
            if attempt == 4:
                raise
            time.sleep(3 * attempt)

    size = part.stat().st_size
    if expected > 0 and size != expected:
        part.unlink()
        raise RuntimeError(f"size mismatch {item['path']}: got {size}, want {expected}")
    want = (item.get("md5") or "").lower()
    if want and md5(part) != want:
        part.unlink()
        raise RuntimeError(f"md5 mismatch {item['path']}")
    part.replace(final)
    return "downloaded"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-gb", type=int, default=25)
    ap.add_argument("--dest", default=str(ROOT / ".assets"))
    ap.add_argument("--manifest", default=str(Path(__file__).with_name("manifest.json")))
    ap.add_argument("--only", default="")
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    tier = tier_for(args.budget_gb)
    only = {c.strip().lower() for c in args.only.split(",") if c.strip()}
    selected = [f for f in data["files"] if f.get("level") in (0, tier) and (not only or f["category"] in only)]
    total = sum(int(f.get("size") or 0) for f in selected)
    print(f"tier {tier} ({data['levels'][str(tier)]['name']}): {len(selected)} files, {fmt(total)} -> {args.dest}", flush=True)
    if args.dry_run:
        for f in selected:
            print(f"  [{f['category']}] {f['path']} ({fmt(f['size'])})")
        return 0

    dest = Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)
    landed, ok, skipped, failed = [], 0, 0, 0
    for i, item in enumerate(selected, 1):
        final = dest / item["path"]
        state = "verified" if args.verify_only else "missing-or-bad"
        try:
            if args.verify_only:
                if good(item, final):
                    ok += 1
                    landed.append(item)
                    state = "verified"
            else:
                state = download(item, dest, args.force)
                if state == "skipped":
                    skipped += 1
                    print(f"[{i}/{len(selected)}] {item['path']}  skipped (verified)", flush=True)
                else:
                    ok += 1
                    print(f"[{i}/{len(selected)}] {item['path']}  ok ({fmt(item['size'])})", flush=True)
                # unpack ambientCG zips
                if item.get("extract") and final.exists():
                    unpack = final.with_suffix("")
                    marker = unpack / ".extracted"
                    if args.force or not marker.exists():
                        unpack.mkdir(parents=True, exist_ok=True)
                        with zipfile.ZipFile(final) as zf:
                            zf.extractall(unpack)
                        marker.write_text(time.strftime("%Y-%m-%dT%H:%M:%S"), encoding="ascii")
                if final.exists():
                    rec = dict(item)
                    rec["status"] = state
                    rec["bytes"] = final.stat().st_size
                    rec["sha256"] = sha256(final)
                    landed.append(rec)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"[{i}/{len(selected)}] {item['path']}  FAILED: {exc}", flush=True)

    if not args.verify_only and landed:
        manifest_path = dest / "_download-manifest.json"
        merged: dict[str, dict] = {}
        if manifest_path.exists():
            try:
                for r in json.loads(manifest_path.read_text(encoding="utf-8-sig")).get("files", []):
                    merged[r["path"]] = r
            except Exception:  # noqa: BLE001
                merged = {}
        for r in landed:
            merged[r["path"]] = r
        records = list(merged.values())
        out = {
            "library": "Cameron free asset library", "tier": tier,
            "tierName": data["levels"][str(tier)]["name"], "budgetGB": args.budget_gb,
            "completedAt": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "totalBytes": sum(int(r.get("bytes") or 0) for r in records), "files": records,
        }
        manifest_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
        lines = ["Cameron free asset library - licenses and credits", ""]
        for name, lic in data["licenses"].items():
            lines.append(f"  {name}: {lic['name']} - {lic['url']}")
            lines.append(f"      attribution: {lic['attribution']}")
        lines += ["", "Credit lines you must publish (CC BY 4.0 music):"]
        for r in records:
            if r["source"] == "incompetech":
                lines.append("  " + r["attribution"])
        (dest / "LICENSES.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Done. ok: {ok}, skipped: {skipped}, failed: {failed}, landed records: {len(landed)}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
