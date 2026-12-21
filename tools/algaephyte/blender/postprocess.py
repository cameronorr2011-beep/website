#!/usr/bin/env python3
"""Convert the rendered PNGs into web assets, build previews, OG card and manifest.

Run with Pillow available:  /tmp/bl-venv/bin/python postprocess.py
"""
import json
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = ROOT / "assets" / "algaephyte"
PREV = HERE / "preview"
FONTS = ROOT / "studio" / "assets" / "fonts"

STILLS = [
    ("hero-still", "Hero three-quarter studio render of the complete Algaephyte A-01 instrument"),
    ("anatomy", "Clean three-quarter view used for the interactive anatomy hotspots"),
    ("exploded", "Exploded view: lid and probes, imager pod, vessel, light columns, pump, electronics tray and base shell"),
    ("detail-lid", "Macro: 316L lid, imager pod, pH/DO/temperature probes, vent filter and feed line"),
    ("detail-panel", "Macro: front fascia display, rotary encoder, illuminated run button and etched wordmark"),
    ("detail-pump", "Macro: peristaltic pump head with three rollers, clear cover and silicone tubing"),
    ("detail-light", "Macro: light column diffuser beside the culture with graduations and bubbles"),
    ("detail-rear", "Macro: rear I/O panel with DC jack, USB-C service port, rocker switch, fuse, fan and barbs"),
]


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def preview(name, width=900):
    p = ASSETS / f"{name}.png"
    if not p.exists():
        return None
    im = Image.open(p).convert("RGB")
    h = round(im.height * width / im.width)
    im.resize((width, h), Image.LANCZOS).save(PREV / f"{name}_preview.jpg", quality=86)
    return im


def annotate(key, img_name, json_name, out_name):
    p = ASSETS / f"{img_name}.png"
    jp = HERE / json_name
    if not p.exists() or not jp.exists():
        return
    data = json.loads(jp.read_text())
    im = Image.open(p).convert("RGB").resize((900, 675), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = font("BarlowCondensed-Bold.ttf", 22)
    for k, v in data.items():
        x, y = v["x"] * 9.0, v["y"] * 6.75
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(232, 178, 96), outline=(10, 20, 15), width=3)
        label = str(k)
        bb = d.textbbox((0, 0), label, font=f)
        d.text((x - (bb[2] - bb[0]) / 2, y - (bb[3] - bb[1]) / 2 - 3), label, font=f, fill=(10, 20, 15))
    im.save(PREV / out_name, quality=88)


def make_og():
    hero = ASSETS / "hero-still.png"
    if not hero.exists():
        return
    W, H = 1200, 630
    canvas = Image.new("RGB", (W, H), (6, 11, 9))
    src = Image.open(hero).convert("RGB")
    # crop the product on the right half
    crop_h = src.height
    crop_w = int(crop_h * (W * 0.62) / H)
    x0 = int((src.width - crop_w) * 0.52)
    right = src.crop((x0, 0, x0 + crop_w, crop_h)).resize((int(W * 0.62), H), Image.LANCZOS)
    canvas.paste(right, (int(W * 0.38), 0))
    # darken left edge into the render
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), 255)
    mask = Image.new("L", (int(W * 0.62), H), 0)
    md = ImageDraw.Draw(mask)
    for x in range(mask.width):
        t = x / mask.width
        a = int(255 * max(0.0, 1.0 - t * 1.15) ** 1.5)
        md.line([(x, 0), (x, H)], fill=a)
    canvas.paste(Image.new("RGB", (int(W * 0.62), H), (6, 11, 9)), (int(W * 0.38), 0), mask)
    d = ImageDraw.Draw(canvas)
    emerald, amber, ivory, mute = (108, 226, 166), (232, 178, 96), (240, 238, 226), (150, 165, 152)
    d.rectangle([64, 92, 116, 96], fill=emerald)
    d.text((64, 108), "ORR BIOLOGICALS  ·  LOS ANGELES", font=font("ShareTechMono-Regular.ttf", 20), fill=mute)
    d.text((58, 150), "ALGAEPHYTE", font=font("BebasNeue-Regular.ttf", 132), fill=ivory)
    d.text((62, 280), "A-01", font=font("BebasNeue-Regular.ttf", 70), fill=amber)
    d.text((232, 302), "BENCH CULTURE INSTRUMENT", font=font("BarlowCondensed-Bold.ttf", 31), fill=ivory)
    d.line([64, 386, 540, 386], fill=(54, 84, 68), width=2)
    d.text((64, 404), "5 L VESSEL  ·  6 SENSOR CHANNELS  ·  12 V DC", font=font("ShareTechMono-Regular.ttf", 19), fill=(210, 220, 208))
    d.text((64, 450), "Engineering design study. Concept render, not a photograph.", font=font("BarlowCondensed-Medium.ttf", 22), fill=mute)
    url = "orrbiologicals.com/algaephyte"
    uf = font("ShareTechMono-Regular.ttf", 18)
    uw = d.textlength(url, font=uf)
    d.rounded_rectangle([64, 508, 64 + uw + 52, 560], radius=26, fill=(108, 226, 166))
    d.text((90, 521), url, font=uf, fill=(8, 20, 14))
    canvas.save(ASSETS / "og-algaephyte.jpg", quality=90, optimize=True)


def encode_loop(fps=24):
    """Encode the rendered loop frames (assets/algaephyte/frames/loop_*.png) to MP4."""
    import shutil
    import subprocess
    frames = ASSETS / "frames"
    pngs = sorted(frames.glob("loop_*.png"))
    ffmpeg = ROOT / "studio" / "bin" / "ffmpeg"
    if not (frames / "loop_done").exists() or not pngs or not ffmpeg.exists():
        print("loop: not finished yet or ffmpeg missing, skipped")
        return
    out = ASSETS / "hero-loop.mp4"
    cmd = [str(ffmpeg), "-y", "-framerate", str(fps), "-i", str(frames / "loop_%04d.png"),
           "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", "-an", str(out)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(pngs[0]).convert("RGB")
    im.save(ASSETS / "hero-poster.jpg", quality=86, optimize=True)
    print("loop encoded:", out.name, out.stat().st_size, "bytes,", len(pngs), "frames @", fps, "fps")


def main():
    encode_loop()
    manifest = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "tools/algaephyte/blender/a01_build.py", "renderer": "Blender 4.2.3 LTS Cycles CPU + OpenImageDenoise", "files": []}
    for name, desc in STILLS:
        p = ASSETS / f"{name}.png"
        if not p.exists():
            print("missing", name)
            continue
        im = preview(name)
        webp = ASSETS / f"{name}.webp"
        im.save(webp, "WEBP", quality=86, method=6)
        entry = {"file": webp.name, "width": im.width, "height": im.height, "bytes": webp.stat().st_size, "description": desc}
        if name == "hero-still":
            jpg = ASSETS / "hero-still.jpg"
            im.save(jpg, quality=88, optimize=True, progressive=True)
            entry["jpg"] = {"file": jpg.name, "bytes": jpg.stat().st_size}
            # preview poster (used before the loop video loads)
            im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS).save(ASSETS / "hero-poster.jpg", quality=86, optimize=True)
        manifest["files"].append(entry)
    annotate("anatomy", "anatomy", "anatomy-hotspots.json", "anatomy-hotspots-check.jpg")
    annotate("exploded", "exploded", "exploded-hotspots.json", "exploded-hotspots-check.jpg")
    make_og()
    og = ASSETS / "og-algaephyte.jpg"
    if og.exists():
        manifest["files"].append({"file": og.name, "width": 1200, "height": 630, "bytes": og.stat().st_size, "description": "Social share card built from the hero render"})
    for extra in ("hero-loop.mp4", "hero-poster.jpg"):
        f = ASSETS / extra
        if f.exists():
            manifest["files"].append({"file": extra, "bytes": f.stat().st_size, "description": "Seamless hero loop (Blender Cycles, 72 frames at 24 fps, 1024x768, 3.0 s, no audio)" if extra.endswith(".mp4") else "Hero poster frame"})
    (HERE / "renders.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
