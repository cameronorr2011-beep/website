#!/usr/bin/env python3
"""Rebuild the Botryococcus master after the flask re-render + end-card text fix, without re-rendering
the untouched middle of the film.

Only two picture ranges changed:
  frames 0..209      new flask 3D shot (composited by render.py from the new high-quality frames)
  frames 4862..5009  end card with the new music credit line (colony 0360 frame from the same GPU run)
The old master video stream is copied bit-exact for frames 210..4861 (7.000 s .. 162.067 s).
Audio is the unchanged trending mix (audio/mix.wav) encoded to AAC 256k exactly as before.

Steps:
  1. composite the two ranges with render.py (BC_THREED=<new 3D dir>, BC_REAL=<real frames dir>)
  2. encode range A and range C with the master x264 settings (preset slow / CRF 21 / maxrate 4000k / g 60 / bf 2)
  3. copy frames 210..4861 out of the old master (stream copy) and join A + middle + C with the concat demuxer
  4. mux with audio/mix.wav (AAC 256k, alimiter 0.80, faststart, title/comment metadata)
  5. re-encode the 720x1280 review copy and refresh the two vertical covers from the new hook frame

Run:  /tmp/fbvenv/bin/python rebuild_flask_splice.py --old /tmp/bc/master_before_flask.mp4 \
          --threed /tmp/bc/out_new --real /tmp/bc/real --work /tmp/bc/rebuild
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TITLE = "Botryococcus braunii — the alga that makes oil (Orr Biologicals)"
COMMENT = ("Hybrid film: real CC-licensed footage + illustrative Blender Cycles 3D. Synthetic narration (Kokoro-82M). "
           "Music: 'Simulacra', 'Ignis', 'Starfire' by Scott Buckley (CC BY 4.0).")
MID_START, MID_N = 210, 4652      # old master frames kept untouched (7.000 s .. 162.067 s)
TAIL_START, TAIL_N = 4862, 148    # new end-card frames (162.067 s .. 167.000 s)
XC = ["-c:v", "libx264", "-preset", "slow", "-crf", "21", "-profile:v", "high", "-level", "4.2",
      "-maxrate", "4000k", "-bufsize", "8000k", "-g", "60", "-bf", "2",
      "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
VF = "scale=1080:1920:flags=lanczos,format=yuv420p"
AAC_AF = "alimiter=limit=0.80:level=false"


def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        print("FAILED:", " ".join(str(c) for c in cmd)[:300], flush=True)
        raise SystemExit(1)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", default="/tmp/bc/master_before_flask.mp4", help="old master with the frames 210..4861")
    ap.add_argument("--threed", default="/tmp/bc/out_new", help="3D render dir with flask/0001..0210.jpg and colony/0360.jpg")
    ap.add_argument("--real", default="/tmp/bc/real")
    ap.add_argument("--frames", default="/tmp/bc/final_new", help="where the composited frames go")
    ap.add_argument("--work", default="/tmp/bc/rebuild")
    ap.add_argument("--audio", default=str(ROOT / "audio" / "mix.wav"))
    ap.add_argument("--master", default=str(ROOT / "botryococcus-braunii-9x16.mp4"))
    ap.add_argument("--review", default=str(ROOT / "botryococcus-braunii-9x16-review.mp4"))
    ap.add_argument("--composite", action="store_true", help="run render.py for the two ranges (default: reuse frames)")
    ap.add_argument("--no-covers", action="store_true", help="skip the cover stills (mechanics test)")
    a = ap.parse_args()

    work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
    frames = Path(a.frames); frames.mkdir(parents=True, exist_ok=True)
    py = sys.executable

    if a.composite:
        env = dict(os.environ, BC_THREED=a.threed, BC_REAL=a.real)
        for (s, e) in ((0, 210), (TAIL_START, 5010)):
            print(f"composite frames {s}..{e - 1}", flush=True)
            run([py, str(HERE / "render.py"), "frames", "--workers", "4", "--out", str(frames),
                 "--start", str(s), "--end", str(e)], env=env)
        # stills for the covers (hook 1.2 s, title 4.3 s)
        run([py, str(HERE / "render.py"), "still", "--times", "1.2,4.3", "--out", str(work / "still")], env=env)

    # ---- encode range A (new flask) and range C (new end card) as H.264 MP4 segments (video only)
    a_mp4, c_mp4, m_mp4 = work / "a.mp4", work / "c.mp4", work / "m.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", "0", "-i", str(frames / "%05d.jpg"),
         "-frames:v", "210", "-vf", VF] + XC + ["-an", "-video_track_timescale", "15360", str(a_mp4)])
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", str(TAIL_START), "-i", str(frames / "%05d.jpg"),
         "-frames:v", str(TAIL_N), "-vf", VF] + XC + ["-an", "-video_track_timescale", "15360", str(c_mp4)])
    # ---- copy the untouched middle (frames 210..4861) out of the old master, starting on the keyframe at 7.000 s
    run(["ffmpeg", "-v", "error", "-y", "-ss", "7.0", "-i", a.old, "-frames:v", str(MID_N), "-an",
         "-c:v", "copy", "-avoid_negative_ts", "make_zero", "-video_track_timescale", "15360", str(m_mp4)])
    lst = work / "concat.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in (a_mp4, m_mp4, c_mp4)), encoding="utf-8")
    # ---- mux A + middle + C with the unchanged music mix into the final master
    final_tmp = work / "master_new.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", a.audio,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
         "-af", AAC_AF, "-t", "167.0", "-movflags", "+faststart", "-metadata", f"title={TITLE}",
         "-metadata", f"comment={COMMENT}", str(final_tmp)])
    # ---- verify before replacing
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                      "-show_entries", "stream=nb_frames,width,height,r_frame_rate:format=duration,size",
                                      "-of", "json", str(final_tmp)], capture_output=True, text=True, check=True).stdout)
    nb = int(info["streams"][0]["nb_frames"])
    dur = float(info["format"]["duration"])
    size_mb = int(info["format"]["size"]) / 1e6
    print(f"new master: {nb} frames, {dur:.3f} s, {size_mb:.2f} MB", flush=True)
    if nb != 5010 or abs(dur - 167.0) > 0.05 or size_mb > 92.0:
        raise SystemExit(f"master check failed: frames={nb} dur={dur} size={size_mb}")
    shutil.copyfile(final_tmp, a.master)

    # ---- review copy 720x1280 CRF 27 (same settings as before)
    run(["ffmpeg", "-v", "error", "-y", "-i", a.master, "-i", a.audio, "-map", "0:v:0", "-map", "1:a:0",
         "-vf", "scale=720:1280:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "27",
         "-profile:v", "high", "-level", "3.1", "-g", "60", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
         "-af", AAC_AF, "-shortest", "-movflags", "+faststart", a.review])
    print(f"review: {Path(a.review).stat().st_size / 1e6:.1f} MB", flush=True)

    # ---- covers from the new hook frame (t=1.2 s) and title frame (t=4.3 s)
    if a.no_covers:
        print("covers skipped", flush=True)
    else:
        st = work / "still"
        for src, dst in ((st / "t001.20.jpg", ROOT / "cover-9x16.jpg"), (st / "t004.30.jpg", ROOT / "cover-9x16-alt.jpg")):
            im = Image.open(src).convert("RGB")
            im.save(dst, quality=94)
            print("cover:", dst.name, im.size, flush=True)
        im = Image.open(st / "t001.20.jpg").convert("RGB")
        w, h = im.size
        ch = int(w * 9 / 16)
        y0 = max(0, (h - ch) // 2 - 120)
        im.crop((0, y0, w, y0 + ch)).resize((1280, 720), Image.LANCZOS).save(ROOT / "cover-16x9.jpg", quality=92)
        print("cover: cover-16x9.jpg 1280x720", flush=True)

    # ---- encode report
    rep = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,bit_rate,sample_rate,channels:"
                          "format=duration,size,bit_rate:format_tags=title,comment", "-of", "json", a.master],
                         capture_output=True, text=True, check=True).stdout
    (ROOT / "qa" / "encode_report.json").write_text(rep, encoding="utf-8")
    print("done", flush=True)


if __name__ == "__main__":
    main()
