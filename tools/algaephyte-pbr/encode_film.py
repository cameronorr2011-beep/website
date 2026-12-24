"""Encode final film frames into web + download videos, poster and chapter stills.

Usage:
  python3 tools/algaephyte-pbr/encode_film.py --final FINALDIR --out ASSETDIR [--poster-frame 60]

Requires imageio-ffmpeg (pip install imageio-ffmpeg). Outputs:
  algaephyte-pbr-1-film-1080p.mp4   H.264, 1920x1080, 24 fps, no audio
  algaephyte-pbr-1-film-720p.mp4    H.264, 1280x720, 24 fps
  algaephyte-pbr-1-film-1080p.webm  VP9, 1920x1080, 24 fps
  algaephyte-pbr-1-film-poster.webp + .jpg
  algaephyte-pbr-1-film-still-{hero,cutaway,night,dawn}.webp
  algaephyte-pbr-1-film-contact-sheet.webp + .jpg
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

try:
    import imageio_ffmpeg
except Exception as exc:  # pragma: no cover
    raise SystemExit("imageio-ffmpeg is required: pip install imageio-ffmpeg") from exc

CH_FRAMES = {"hero": 60, "cutaway": 238, "night": 360, "dawn": 540}
CONTACT_FRAMES = [60, 142, 238, 286, 360, 436, 520, 548]


def film_clock(frame: int) -> str:
    """Template clock printed in the film: 09:00 at frame 1, 1 s per hour, rounded to the minute."""
    minutes = int(round(((9.0 + (frame - 1) / 24.0) % 24.0) * 60.0)) % (24 * 60)
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def run(cmd, what):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    tail = "\n".join((r.stdout or "").strip().splitlines()[-8:])
    print(f"{what}: exit={r.returncode}\n{tail}", flush=True)
    if r.returncode != 0:
        raise SystemExit(f"{what} failed (exit {r.returncode})")
    return tail


def save_webp(img: Image.Image, path: Path, width: int | None, quality: int):
    im = img
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(path, "WEBP", quality=quality, method=6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", required=True, help="directory with final-0001.jpg ...")
    ap.add_argument("--out", required=True, help="asset output directory")
    ap.add_argument("--poster-frame", type=int, default=60)
    ap.add_argument("--skip-webm", action="store_true")
    ap.add_argument("--skip-720", action="store_true")
    args = ap.parse_args()

    final_dir = Path(args.final)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    frames = sorted(final_dir.glob("final-*.jpg"))
    if len(frames) < 576:
        raise SystemExit(f"expected 576 final frames, found {len(frames)} in {final_dir}")
    first_num = int(frames[0].stem.split("-")[-1])
    if first_num != 1:
        raise SystemExit("frames must start at final-0001.jpg")
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    seq = str(final_dir / "final-%04d.jpg")
    # JPEG frames are full-range BT.601. Phone hardware decoders (iOS/Safari) reject
    # full-range yuvj420p H.264, so every MP4 is converted to standard limited-range
    # BT.709 yuv420p and tagged as such.
    size = Image.open(frames[0]).size
    range_tv = "in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p"
    color_tags = ["-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
                  "-color_primaries", "bt709", "-color_trc", "bt709"]
    scale1080 = [] if size == (1920, 1080) else ["-vf", "scale=1920:1080:flags=lanczos"]
    print(f"final frame size {size}; 1080p scaling {'off' if not scale1080 else 'on'}", flush=True)

    # 1) 1080p H.264 MP4
    mp4_1080 = out / "algaephyte-pbr-1-film-1080p.mp4"
    run([ff, "-y", "-hide_banner", "-loglevel", "warning", "-framerate", "24", "-start_number", "1", "-i", seq,
         "-vf", f"scale=1920:1080:flags=lanczos:{range_tv}", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
         "-profile:v", "high", "-level", "4.0", *color_tags, "-movflags", "+faststart", "-an", mp4_1080],
        "encode 1080p mp4")

    # 2) 720p H.264 MP4
    if not args.skip_720:
        mp4_720 = out / "algaephyte-pbr-1-film-720p.mp4"
        run([ff, "-y", "-hide_banner", "-loglevel", "warning", "-framerate", "24", "-start_number", "1", "-i", seq,
             "-vf", f"scale=1280:720:flags=lanczos:{range_tv}", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
             "-profile:v", "high", "-level", "3.1", *color_tags, "-movflags", "+faststart", "-an", mp4_720],
            "encode 720p mp4")

    # 3) 1080p VP9 WebM (smaller web source for modern browsers)
    if not args.skip_webm:
        webm = out / "algaephyte-pbr-1-film-1080p.webm"
        run([ff, "-y", "-hide_banner", "-loglevel", "warning", "-framerate", "24", "-start_number", "1", "-i", seq,
             *scale1080, "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "31", "-row-mt", "1", "-cpu-used", "2", "-tile-columns", "1",
             "-pix_fmt", "yuv420p", "-an", webm], "encode 1080p webm")

    # 4) poster
    pf = int(args.poster_frame)
    poster = Image.open(final_dir / f"final-{pf:04d}.jpg").convert("RGB")
    save_webp(poster, out / "algaephyte-pbr-1-film-poster.webp", 1600, 86)
    poster.save(out / "algaephyte-pbr-1-film-poster.jpg", "JPEG", quality=88, optimize=True, progressive=True)

    # 5) chapter stills
    for name, f in CH_FRAMES.items():
        im = Image.open(final_dir / f"final-{f:04d}.jpg").convert("RGB")
        save_webp(im, out / f"algaephyte-pbr-1-film-still-{name}.webp", 960, 82)
        save_webp(im, out / f"algaephyte-pbr-1-film-still-{name}-640.webp", 640, 80)

    # 6) contact sheet 4 x 2
    cols, rows = 4, 2
    cw, ch, gap = 960, 540, 24
    pad, head = 56, 112
    W = pad * 2 + cols * cw + (cols - 1) * gap
    H = head + pad + rows * ch + (rows - 1) * gap
    sheet = Image.new("RGB", (W, H), (11, 20, 16))
    d = ImageDraw.Draw(sheet)
    font_dir = Path(__file__).resolve().parent / "fonts"
    if not font_dir.exists():
        font_dir = Path(__file__).resolve().parent
    try:
        f_title = ImageFont.truetype(str(font_dir / "InstrumentSerif-Regular.ttf"), 64)
        f_sub = ImageFont.truetype(str(font_dir / "IBMPlexMono-Regular.ttf"), 22)
    except Exception:
        f_title = f_sub = ImageFont.load_default()
    d.text((pad, 30), "Algaephyte PBR-1 — film contact sheet", font=f_title, fill=(239, 234, 223))
    d.text((pad, 104), "24 s loop · 24 fps · Cycles base frames + temporal interpolation · light timeline from Kaggle · synthetic visualisation, not a built device",
           font=f_sub, fill=(146, 165, 152))
    labels = ["01 Hero · 09:00–17:00", f"02 Hero · {film_clock(CONTACT_FRAMES[1])}", f"03 Cutaway · {film_clock(CONTACT_FRAMES[2])}",
              f"04 Cutaway · {film_clock(CONTACT_FRAMES[3])}", f"05 Night shift · {film_clock(CONTACT_FRAMES[4])}",
              f"06 Night shift · {film_clock(CONTACT_FRAMES[5])}", f"07 Dawn · {film_clock(CONTACT_FRAMES[6])}",
              f"08 Dawn · {film_clock(CONTACT_FRAMES[7])}"]
    for i, f in enumerate(CONTACT_FRAMES):
        im = Image.open(final_dir / f"final-{f:04d}.jpg").convert("RGB").resize((cw, ch), Image.LANCZOS)
        x = pad + (i % cols) * (cw + gap)
        y = head + pad // 2 + (i // cols) * (ch + gap)
        sheet.paste(im, (x, y))
        d.rectangle((x, y, x + cw - 1, y + ch - 1), outline=(49, 69, 58), width=2)
        d.text((x + 14, y + ch + 2), labels[i] if i < len(labels) else f"frame {f}", font=f_sub, fill=(185, 199, 187))
    # labels sit in the gap; trim extra bottom space for a second-row label
    sheet = sheet.crop((0, 0, W, H + 6))
    save_webp(sheet, out / "algaephyte-pbr-1-film-contact-sheet.webp", 2400, 84)
    sheet.save(out / "algaephyte-pbr-1-film-contact-sheet.jpg", "JPEG", quality=86, optimize=True, progressive=True)

    # summary sizes
    for p in sorted(out.glob("algaephyte-pbr-1-film-*")):
        print(f"OUT {p.name} {p.stat().st_size / 1024:.0f} KB", flush=True)
    print("ENCODE_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
