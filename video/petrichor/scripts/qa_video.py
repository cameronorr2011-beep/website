#!/usr/bin/env python3
"""Objective QA for the final Petrichor deliverables: streams, loudness, black/freeze, motion, sizes."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np

MASTER = "Petrichor_Which-one-hits-hardest_1080x1920_30fps_master.mp4"
REVIEW = "Petrichor_Which-one-hits-hardest_720x1280_review.mp4"


def run(cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True)


def ffprobe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {path}: {r.stderr[-500:]}")
    return json.loads(r.stdout)


def summarize_probe(d):
    out = {"format": {k: d["format"].get(k) for k in ("format_name", "duration", "size", "bit_rate", "tags")}}
    for s in d.get("streams", []):
        if s.get("codec_type") == "video":
            out["video"] = {k: s.get(k) for k in ("codec_name", "profile", "pix_fmt", "width", "height", "r_frame_rate",
                                                  "avg_frame_rate", "nb_frames", "duration", "bit_rate", "level", "color_space",
                                                  "color_transfer", "color_primaries")}
        elif s.get("codec_type") == "audio":
            out["audio"] = {k: s.get(k) for k in ("codec_name", "sample_rate", "channels", "channel_layout", "bit_rate", "duration")}
    return out


def loudness(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af",
             "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"])
    txt = r.stderr
    i, j = txt.rfind("{"), txt.rfind("}")
    if i < 0 or j < 0:
        return {"error": txt[-400:]}
    m = json.loads(txt[i:j + 1])
    return {k: m.get(k) for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")}


def detect_events(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-an", "-vf",
             "blackdetect=d=0.12:pix_th=0.06,freezedetect=n=-52dB:d=0.25", "-f", "null", "-"])
    txt = r.stderr
    blacks = [{"start": float(a), "end": float(b), "duration": float(c)} for a, b, c in
              re.findall(r"black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)", txt)]
    freezes = [{"start": float(a), "duration": float(b)} for a, b in
               re.findall(r"freeze_start: ([\d.]+)\s+freeze_duration: ([\d.]+)", txt)]
    return {"black": blacks, "freeze": freezes}


def motion_series(path, fps=2.0, w=180, h=320):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "ignore")[-500:])
    buf = np.frombuffer(r.stdout, dtype=np.uint8)
    n = buf.size // (w * h * 3)
    frames = buf[: n * w * h * 3].reshape(n, h, w, 3).astype(np.float32) / 255.0
    lum = frames @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    means = lum.reshape(n, -1).mean(axis=1)
    diffs = np.abs(np.diff(lum, axis=0)).reshape(n - 1, -1).mean(axis=1)
    series = [{"t": round(i / fps, 2), "mean_luma": round(float(means[i]), 4),
               "motion": round(float(diffs[i]), 5) if i < len(diffs) else None} for i in range(n)]
    return {"fps": fps, "frames": n, "luma_min": round(float(means.min()), 4), "luma_max": round(float(means.max()), 4),
            "luma_mean": round(float(means.mean()), 4), "motion_median": round(float(np.median(diffs)), 5),
            "motion_min": round(float(diffs.min()), 5), "motion_max": round(float(diffs.max()), 5),
            "near_static_samples": int(np.sum(diffs < 0.0015)), "series": series}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default=str(Path(__file__).resolve().parent.parent / "final"))
    ap.add_argument("--audio", default=str(Path(__file__).resolve().parent.parent / "audio" / "letgo-slowed-reverb-35s.wav"))
    args = ap.parse_args()
    fin = Path(args.final)
    rep = {"master": {}, "review": {}, "audio": {}}
    mp4s = sorted(fin.glob("*.mp4"))
    for p in mp4s:
        key = "master" if "master" in p.name else ("review" if "review" in p.name else p.stem)
        rep[key] = {"path": str(p), "size_mb": round(p.stat().st_size / 1e6, 2), "probe": summarize_probe(ffprobe(p)),
                    "loudness": loudness(p), "events": detect_events(p), "motion": motion_series(p)}
    if Path(args.audio).exists():
        rep["audio"] = {"path": args.audio, "probe": summarize_probe(ffprobe(args.audio)), "loudness": loudness(args.audio)}
    # checks
    checks = []
    m = rep.get("master") or {}
    v = (m.get("probe") or {}).get("video", {})
    a = (m.get("probe") or {}).get("audio", {})
    fmt = (m.get("probe") or {}).get("format", {})
    def add(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": str(detail)})
    add("master 1080x1920", v.get("width") == 1080 and v.get("height") == 1920, f"{v.get('width')}x{v.get('height')}")
    add("master 30 fps", v.get("avg_frame_rate") in ("30/1", "30"), v.get("avg_frame_rate"))
    add("master ~35.0 s", abs(float(fmt.get("duration") or 0) - 35.0) < 0.15, fmt.get("duration"))
    add("master audio AAC 48 kHz stereo", a.get("codec_name") == "aac" and a.get("sample_rate") == "48000" and a.get("channels") == 2,
        f"{a.get('codec_name')} {a.get('sample_rate')} Hz {a.get('channels')} ch")
    add("master size under 100 MB (GitHub-safe)", m.get("size_mb", 999) < 100, f"{m.get('size_mb')} MB")
    lo = m.get("loudness", {})
    try:
        li = float(lo.get("input_i"))
    except Exception:
        li = None
    add("master audio near -14 LUFS", li is not None and -16.5 <= li <= -12.0, lo.get("input_i"))
    ev = m.get("events", {})
    freezes = [f for f in ev.get("freeze", []) if f["start"] < 34.2]
    add("no frozen section before the final fade", len(freezes) == 0, freezes[:3])
    mo = m.get("motion", {})
    add("motion present across the short", mo.get("motion_median", 0) > 0.0015, f"median={mo.get('motion_median')} min={mo.get('motion_min')}")
    if "review" in rep:
        rv = rep["review"]["probe"].get("video", {})
        add("review 720x1280", rv.get("width") == 720 and rv.get("height") == 1280, f"{rv.get('width')}x{rv.get('height')}")
        add("review smaller than master", rep["review"]["size_mb"] < m.get("size_mb", 0), f"{rep['review']['size_mb']} MB")
    rep["checks"] = checks
    (fin / "video_qa_report.json").write_text(json.dumps(rep, indent=2))
    # compact markdown
    lines = ["# Video QA report", ""]
    for c in checks:
        lines.append(f"- {'PASS' if c['ok'] else 'FAIL'} — {c['check']}: {c['detail']}")
    lines += ["", f"Master: {m.get('size_mb')} MB, video {v.get('codec_name')} {v.get('profile')} {v.get('width')}x{v.get('height')} "
              f"{v.get('avg_frame_rate')} fps, {v.get('nb_frames')} frames, audio {lo.get('input_i')} LUFS, TP {lo.get('input_tp')} dBTP.",
              f"Black sections: {ev.get('black')}; freezes: {ev.get('freeze')}",
              f"Motion: median {mo.get('motion_median')}, min {mo.get('motion_min')}, max {mo.get('motion_max')} across {mo.get('frames')} samples."]
    (fin / "video_qa.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    failed = [c for c in checks if not c["ok"]]
    return 0 if not failed else 2


if __name__ == "__main__":
    raise SystemExit(main())
