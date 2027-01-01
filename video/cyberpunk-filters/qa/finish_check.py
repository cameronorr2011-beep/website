#!/usr/bin/env python3
"""QA pass over the final rendered frames.

Usage: python qa/finish_check.py [renders/frames] [qa]

Checks: frame count/format/size, stuck frames, over-bright/dark frames, split-screen
left/right difference per fix, per-stage brightness progression, and writes review
contact sheets (qa/contact_overview_a.jpg, _b.jpg, qa/contact_fix_pairs_a.jpg, _b.jpg).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FRAMES = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "renders/frames"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE

FPS = 30
BEAT = 0.3871
INTRO = 1.74
FIX_DUR = 12 * BEAT
NFRAMES = 1620
FIX_NAMES = ["PBR TEXTURES", "BLOOM + NEON", "RAY-TRACED LOOK", "WET REFLECTIONS", "VOLUMETRIC FOG",
             "RAIN + RIPPLES", "DEPTH OF FIELD", "COLOR GRADE", "CHROMATIC ABERRATION", "FILM GRAIN + VIGNETTE"]


def load(f: int) -> Image.Image:
    return Image.open(FRAMES / f"f_{f:05d}.jpg").convert("RGB")


def luma(im: Image.Image) -> np.ndarray:
    a = np.asarray(im.resize((108, 192), Image.BILINEAR), dtype=np.float32) / 255.0
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def tile(im: Image.Image, size, label: str | None = None) -> Image.Image:
    t = im.resize(size, Image.LANCZOS)
    if label:
        d = ImageDraw.Draw(t)
        d.rectangle([0, 0, 8 * len(label) + 10, 16], fill=(0, 0, 0))
        d.text((4, 2), label, fill=(255, 235, 60))
    return t


def sheet(items, cols, size, path: Path, pad=6, bg=(14, 15, 20)):
    tw, th = size
    rows = (len(items) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), bg)
    for i, (im, label) in enumerate(items):
        x = pad + (i % cols) * (tw + pad)
        y = pad + (i // cols) * (th + pad)
        sh.paste(tile(im, size, label), (x, y))
    sh.save(path, quality=90)
    print("sheet", path.name, sh.size, len(items), "tiles")


def main():
    files = sorted(FRAMES.glob("f_*.jpg"))
    idx = [int(p.stem.split("_")[1]) for p in files]
    missing = [i for i in range(NFRAMES) if i not in set(idx)]
    print(f"frames present: {len(files)} / {NFRAMES}; missing: {len(missing)} {missing[:10]}")
    if missing:
        raise SystemExit(1)

    # format + size
    bad = []
    sizes = []
    for i in range(NFRAMES):
        p = FRAMES / f"f_{i:05d}.jpg"
        sizes.append(p.stat().st_size)
        if i % 30 == 0 or sizes[-1] < 20000:
            with Image.open(p) as im:
                if im.size != (1080, 1920):
                    bad.append((i, im.size))
        if sizes[-1] < 15000:
            bad.append((i, f"small {sizes[-1]}"))
    print(f"file size KB: min {min(sizes)/1024:.0f} median {int(np.median(sizes))/1024:.0f} max {max(sizes)/1024:.0f}; bad: {bad[:10]}")

    # temporal diffs (every 2nd frame) -> stuck or flash frames
    prev = None
    diffs = []
    for i in range(0, NFRAMES, 2):
        y = luma(load(i))
        if prev is not None:
            diffs.append((i, float(np.mean(np.abs(y - prev)))))
        prev = y
    d = np.array([x[1] for x in diffs])
    med = np.median(d)
    low = [(i, round(v, 4)) for i, v in diffs if v < med * 0.25]
    high = sorted(diffs, key=lambda x: -x[1])[:8]
    print(f"frame diff (mean abs luma, every 2nd frame): median {med:.4f}; stuck candidates: {low[:10]}")
    print("largest jumps (i, diff):", [(i, round(v, 3)) for i, v in high])

    # mean luma per frame + split stat
    lum = np.zeros(NFRAMES)
    stats = {}
    for i in range(NFRAMES):
        im = load(i)
        a = np.asarray(im.resize((108, 192), Image.BILINEAR), dtype=np.float32) / 255.0
        y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
        lum[i] = y.mean()
        stats[i] = (y, a)
    print(f"mean luma: min {lum.min():.3f} @f{lum.argmin()} max {lum.max():.3f} @f{lum.argmax()} mean {lum.mean():.3f}")
    dark = [(int(i), round(float(lum[i]), 3)) for i in np.where(lum < 0.06)[0]]
    print("very dark frames (<0.06):", dark[:12], "count", len(dark))

    # clipping: sample frames that are not flashes
    clips = []
    for t in np.arange(0.2, 53.9, 0.5):
        i = int(round(t * FPS))
        a = stats[i][1]
        f = a[int(0.1 * a.shape[0]):int(0.9 * a.shape[0])]
        over = float((f.max(axis=2) > 0.985).mean())
        clips.append((i, over))
    worst = sorted(clips, key=lambda x: -x[1])[:6]
    print("brightest clipped-area frames (all-pixel >0.985 inside 10-90% height):", [(i, round(v, 3)) for i, v in worst])

    # per-fix: split frame at beat 4 and full-after frame at beat 11
    print("\nfix  t_start  split_f  dY(L-R)  dRGB(L-R, x1000)  full_f  luma_full  luma_split_L  luma_split_R")
    pairs = []
    for k in range(10):
        t0 = INTRO + k * FIX_DUR
        fs = int(round((t0 + 4 * BEAT) * FPS))
        ff = int(round((t0 + 11 * BEAT) * FPS))
        ys, as_ = stats[fs]
        h, w = ys.shape
        L, R = ys[:, : w // 2], ys[:, w // 2:]
        dl = as_[:, : w // 2].mean(axis=(0, 1)) - as_[:, w // 2:].mean(axis=(0, 1))
        print(f"{k+1:3d}  {t0:7.3f}  {fs:7d}  {L.mean()-R.mean():+7.3f}  {np.round(dl*1000,1)}  {ff:7d}  {stats[ff][0].mean():.3f}  {L.mean():.3f}  {R.mean():.3f}")
        pairs.append((load(fs), load(ff)))

    # overview contact sheets: every 1.0 s
    times = [i * 1.0 for i in range(54)]
    items = [(load(int(round(t * FPS))), f"{t:04.1f}s f{int(round(t*FPS))}") for t in times]
    half = (len(items) + 1) // 2
    sheet(items[:half], 9, (180, 320), OUT / "contact_overview_a.jpg")
    sheet(items[half:], 9, (180, 320), OUT / "contact_overview_b.jpg")

    # per-fix pairs
    for part, rng in (("a", range(0, 5)), ("b", range(5, 10))):
        its = []
        for k in rng:
            fs, ff = pairs[k]
            its.append((fs, f"FIX {k+1:02d} SPLIT (beat 4)"))
            its.append((ff, f"FIX {k+1:02d} AFTER (beat 11)"))
        sheet(its, 4, (297, 528), OUT / f"contact_fix_pairs_{part}.jpg")


if __name__ == "__main__":
    main()
