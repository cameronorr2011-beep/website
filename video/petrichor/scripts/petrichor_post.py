#!/usr/bin/env python3
"""Timeline assembly, finishing, stills and encodes for the Petrichor short (CPU only).

Modes:
  probe  - overlay/typography previews from probe stills in --probe-dir
  full   - assemble & encode the 35.0 s master + 720x1280 review + stills + QC frames
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import petrichor_gfx as G  # noqa: E402

W, H, FPS = G.W, G.H, G.FPS
SCENE_LEN = G.SCENE_LEN
TRANS = 8
N_FINAL = 7 * SCENE_LEN  # 1050 frames = 35.0 s
AUDIO_DUR = 35.0

SLUGS = ["01_first-rain-on-hot-asphalt", "02_dry-soil-turning-dark", "03_rain-on-a-tin-porch-roof",
         "04_forest-trail-after-the-storm", "05_rain-streaks-by-a-warm-lamp", "06_beads-on-petals-and-leaves",
         "07_steam-rising-in-the-sun"]
STILL_CLEAN_FRAME = {"asphalt": 100, "soil": 100, "porch": 100, "forest": 100, "window": 100, "petals": 100, "steam": 112}
STILL_GRADED_FRAME = {"asphalt": 88, "soil": 88, "porch": 88, "forest": 88, "window": 88, "petals": 88, "steam": 36}
MASTER_NAME = "Petrichor_Which-one-hits-hardest_1080x1920_30fps_master.mp4"
REVIEW_NAME = "Petrichor_Which-one-hits-hardest_720x1280_review.mp4"


def srgb_to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(x):
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * (x ** (1.0 / 2.4)) - 0.055)


def blend_linear(a_img, b_img, w):
    a = srgb_to_lin(np.asarray(a_img, dtype=np.float32) / 255.0)
    b = srgb_to_lin(np.asarray(b_img, dtype=np.float32) / 255.0)
    out = lin_to_srgb(a * (1.0 - w) + b * w)
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), "RGB")


def load_render(renders, scene, frame):
    for ext in (".jpg", ".png"):
        p = Path(renders) / scene / f"{scene}_{frame:04d}{ext}"
        if p.exists():
            return Image.open(p).convert("RGB")
    raise FileNotFoundError(f"missing render {scene} frame {frame} in {renders}")


def timeline_base(renders, t):
    i = t // SCENE_LEN
    local = t % SCENE_LEN + 1
    if i > 0 and local <= TRANS:
        a = load_render(renders, G.SCENE_META[i - 1][0], SCENE_LEN + local)
        b = load_render(renders, G.SCENE_META[i][0], local)
        w = local / float(TRANS + 1.0)
        return blend_linear(a, b, w), i, local
    return load_render(renders, G.SCENE_META[i][0], local), i, local


def timeline_frame(renders, t):
    base, i, local = timeline_base(renders, t)
    return G.apply_overlays(base, t, scene_i=i, local=local)


# --------------------------------------------------------------------------- probe preview mode
def find_probe(probe_dir, scene):
    d = Path(probe_dir)
    files = sorted(d.glob(f"probe_{scene}_f*.jpg")) + sorted(d.glob(f"probe_{scene}_f*.png"))
    out = []
    for p in files:
        try:
            fr = int(p.stem.split("_f")[-1])
        except ValueError:
            continue
        out.append((fr, p))
    return out


def make_sheet(items, dst, cols=4, tile_w=300, tile_h=533, labels=None):
    rows = (len(items) + cols - 1) // cols
    pad = 14
    sheet = Image.new("RGB", (cols * (tile_w + pad) + pad, rows * (tile_h + pad + 18) + pad), (16, 16, 18))
    from PIL import ImageDraw, ImageFont
    try:
        f = ImageFont.truetype(str(G.FONT_DIR / "IBMPlexMono-Medium.ttf"), 15)
    except Exception:
        f = ImageFont.load_default()
    dr = ImageDraw.Draw(sheet)
    for k, im in enumerate(items):
        c = k % cols; r = k // cols
        x = pad + c * (tile_w + pad); y = pad + r * (tile_h + pad + 18)
        sheet.paste(im.resize((tile_w, tile_h), Image.LANCZOS), (x, y))
        if labels:
            dr.text((x + 2, y + tile_h + 3), labels[k], font=f, fill=(225, 220, 210))
    sheet.save(dst, quality=92)
    return dst


def mode_probe(args):
    probe_dir = Path(args.probe_dir)
    out = Path(args.out or (HERE.parent / "qa" / "overlay_probes"))
    out.mkdir(parents=True, exist_ok=True)
    made = []
    labels = []
    for i, (scene, num, _, _) in enumerate(G.SCENE_META):
        probes = find_probe(probe_dir, scene)
        if not probes:
            print(f"[probe] no probes for {scene} in {probe_dir}")
            continue
        for fr, p in probes:
            lt = i * SCENE_LEN + min(fr, SCENE_LEN) - 1
            base = Image.open(p).convert("RGB")
            img = G.apply_overlays(base, lt, scene_i=i, local=min(fr, SCENE_LEN))
            dst = out / f"{scene}_f{fr:03d}_overlay.jpg"
            img.save(dst, quality=93)
            made.append(img); labels.append(f"{scene} f{fr} t={lt / FPS:.1f}s")
    # title reveal sequence on the first available probe (prefer asphalt)
    seq_base = None
    for scene in ("asphalt", "porch", "petals", "soil", "forest", "window", "steam"):
        pr = find_probe(probe_dir, scene)
        if pr:
            seq_base = Image.open(pr[0][1]).convert("RGB")
            break
    if seq_base is not None:
        for t in (0, 12, 22, 34, 48, 64):
            img = G.apply_overlays(seq_base, t, scene_i=None, local=None, include_end=False)
            dst = out / f"title_t{t:03d}_{t / FPS:04.2f}s.jpg"
            img.save(dst, quality=93)
            made.append(img); labels.append(f"title t={t / FPS:.2f}s")
    # end-card sequence on the last available scene probe (steam preferred)
    end_base = None
    for scene in ("steam", "petals", "porch", "forest", "window", "soil", "asphalt"):
        pr = find_probe(probe_dir, scene)
        if pr:
            end_base = Image.open(pr[-1][1]).convert("RGB")
            break
    if end_base is not None:
        for t in (934, 946, 958, 978, 1006, 1040):
            local = min(t - 6 * SCENE_LEN + 1, SCENE_LEN)
            img = G.apply_overlays(end_base, t, scene_i=6, local=local, include_end=True)
            dst = out / f"endcard_t{t:04d}_{t / FPS:05.2f}s.jpg"
            img.save(dst, quality=93)
            made.append(img); labels.append(f"end t={t / FPS:.2f}s")
    if made:
        make_sheet(made[:12], out / "overlay_probe_sheet_A.jpg", labels=labels[:12])
        if len(made) > 12:
            make_sheet(made[12:24], out / "overlay_probe_sheet_B.jpg", labels=labels[12:24])
    print(f"[probe] wrote {len(made)} overlay previews to {out}")
    return {"out": str(out), "count": len(made)}


# --------------------------------------------------------------------------- stills
def write_stills(renders, outdir, cover_scene="porch", cover_frame=92):
    out = Path(outdir)
    clean_dir = out / "clean"; graded_dir = out / "graded"
    clean_dir.mkdir(parents=True, exist_ok=True); graded_dir.mkdir(parents=True, exist_ok=True)
    index = []
    for i, (scene, num, label, _) in enumerate(G.SCENE_META):
        cf = STILL_CLEAN_FRAME[scene]
        img = load_render(renders, scene, cf)
        cp = clean_dir / f"{SLUGS[i]}_clean.jpg"
        img.save(cp, quality=96)
        gf = STILL_GRADED_FRAME[scene]
        t = i * SCENE_LEN + gf - 1
        local = gf
        base = load_render(renders, scene, gf)
        gimg = G.apply_overlays(base, t, scene_i=i, local=local, include_end=False)
        gp = graded_dir / f"{SLUGS[i]}_graded.jpg"
        gimg.save(gp, quality=95)
        index.append({"scene": scene, "number": num, "label": label, "clean": str(cp), "graded": str(gp),
                      "clean_frame": cf, "graded_frame": gf})
    # cover
    ci = [m[0] for m in G.SCENE_META].index(cover_scene)
    t = ci * SCENE_LEN + cover_frame - 1
    base = load_render(renders, cover_scene, cover_frame)
    cover = G.apply_overlays(base, t, scene_i=ci, local=cover_frame, include_end=False)
    cover_path = out / "cover_1080x1920.jpg"
    cover.save(cover_path, quality=95)
    index.append({"cover": str(cover_path), "scene": cover_scene, "frame": cover_frame})
    (out / "stills_index.json").write_text(json.dumps(index, indent=2))
    return index


# --------------------------------------------------------------------------- full assemble
def mode_full(args):
    renders = Path(args.renders)
    outdir = Path(args.out); outdir.mkdir(parents=True, exist_ok=True)
    qa_dir = Path(args.qa or (HERE.parent / "qa")); qa_dir.mkdir(parents=True, exist_ok=True)
    qf_dir = qa_dir / "final_frames"; qf_dir.mkdir(parents=True, exist_ok=True)
    master = outdir / MASTER_NAME
    review = outdir / REVIEW_NAME
    audio = str(Path(args.audio))
    start = args.start or 0
    end = args.end or N_FINAL
    ff_log = outdir / "ffmpeg_master.log"

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
           "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if args.partial:
        cmd += ["-t", f"{(end - start) / FPS:.3f}"]
    cmd += ["-i", audio,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf), "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-level", "4.2", "-x264-params", "keyint=60:min-keyint=30:scenecut=0",
            "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-metadata", "title=Which petrichor hits hardest?",
            str(master)]
    logf = open(ff_log, "w")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=logf, stderr=logf)
    # QC frames requested for saving
    qc_times = [12, 44, 162, 312, 462, 612, 762, 912, 934, 952, 982, 1032]
    qc_set = set(qc_times)
    t0 = time.time()
    saved = {}
    for k, t in enumerate(range(start, end)):
        try:
            frame = timeline_frame(renders, t)
        except Exception as e:
            proc.stdin.close(); proc.wait(); logf.close()
            raise RuntimeError(f"timeline frame {t} failed: {e}")
        if t in qc_set:
            qp = qf_dir / f"f{t:04d}_{t / FPS:05.2f}s.jpg"
            frame.save(qp, quality=93)
            saved[t] = frame
        proc.stdin.write(frame.tobytes())
        if (k + 1) % 30 == 0 or k == 0:
            el = time.time() - t0
            done = k + 1; total = end - start
            eta = el / done * (total - done)
            print(f"[full] frame {t + 1}/{end} ({done}/{total}) elapsed={el:.1f}s eta={eta:.1f}s", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    logf.close()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}; see {ff_log}")
    print(f"[full] master encoded in {time.time() - t0:.1f}s -> {master}", flush=True)
    result = {"master": str(master), "audio": audio, "frames": end - start}
    if args.partial:
        return result

    # review copy
    rcmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-i", str(master),
            "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-crf", "22",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", str(review)]
    subprocess.run(rcmd, check=True, stderr=open(outdir / "ffmpeg_review.log", "w"))
    print(f"[full] review copy -> {review}", flush=True)
    result["review"] = str(review)

    # stills
    stills = write_stills(renders, args.stills or (HERE.parent / "stills"), cover_scene=args.cover_scene, cover_frame=args.cover_frame)
    result["stills"] = stills

    # contact sheet of QC frames
    items = [saved[t] for t in sorted(saved)]
    labels = [f"{t / FPS:.2f}s" for t in sorted(saved)]
    make_sheet(items, qa_dir / "final_contact_sheet.jpg", cols=4, tile_w=360, tile_h=640, labels=labels)
    result["qc_frames"] = sorted(saved)
    result["elapsed_s"] = round(time.time() - t0, 1)
    (qa_dir / "post_report.json").write_text(json.dumps(result, indent=2))
    print("[full] DONE", flush=True)
    return result


def main():
    argv = sys.argv[1:]
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["probe", "full"], required=True)
    ap.add_argument("--probe-dir", default=str(here.parent / "renders" / "probes"))
    ap.add_argument("--out", default="")
    ap.add_argument("--renders", default=str(here.parent / "renders" / "frames"))
    ap.add_argument("--audio", default=str(here.parent / "audio" / "letgo-slowed-reverb-35s.wav"))
    ap.add_argument("--qa", default=str(here.parent / "qa"))
    ap.add_argument("--stills", default=str(here.parent / "stills"))
    ap.add_argument("--cover-scene", default="porch")
    ap.add_argument("--cover-frame", type=int, default=92)
    ap.add_argument("--preset", default="slow")
    ap.add_argument("--crf", type=int, default=19)  # 19 keeps the 35 s master under 100 MB (QA check)
    ap.add_argument("--partial", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=N_FINAL)
    args = ap.parse_args(argv)
    if args.mode == "probe":
        mode_probe(args)
    else:
        mode_full(args)


if __name__ == "__main__":
    main()
