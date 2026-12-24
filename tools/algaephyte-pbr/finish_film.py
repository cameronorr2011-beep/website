"""Composite raw Blender film frames over the Orr studio field and add editorial overlays.

Usage:
  python3 tools/algaephyte-pbr/finish_film.py --raw RAWDIR --timeline TIMELINE.json \
      --fonts tools/algaephyte-pbr/fonts --out FINALDIR [--only 1,193,300,576] [--width 1920 --height 1080]

Raw frames are RGBA PNGs named frame-0001.png ...; outputs are JPEG frames final-0001.jpg ...
The timeline JSON (Kaggle notebook output) drives clock, channel bars, PAR, phase, cutaway label
and studio warmth, so the overlay can never drift from the light simulation.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


# ----------------------------------------------------------------------------- palette / helpers
def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


CREAM = (239, 234, 223)
SOFT = (203, 214, 204)
MOSS = (169, 195, 171)
GOLD = (227, 192, 141)
MUTE = (146, 165, 152)
CH_COLORS = {"450": (125, 155, 255), "525": (94, 215, 160), "660": (255, 107, 95),
             "730": (215, 137, 111), "warm_white": (255, 201, 137)}
CH_ORDER = ("660", "450", "warm_white", "525", "730")
CH_SHORT = {"660": "660", "450": "450", "warm_white": "WHT", "525": "525", "730": "730"}
PHASE_LABEL = {
    "day": "DAY · full template",
    "sunset": "SUNSET RAMP · 18:30–20:00",
    "night": "DARK PERIOD · core off",
    "sunrise": "SUNRISE RAMP · 06:00–07:30",
}


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def smooth(x):
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def alpha(c, a):
    return (int(c[0]), int(c[1]), int(c[2]), int(round(clamp(a) * 255)))


def fade_window(t, t_in, t_out, fin=0.45, fout=0.4):
    return smooth((t - t_in) / fin) * (1.0 - smooth((t - t_out + fout) / fout))


# ----------------------------------------------------------------------------- studio background
def build_backgrounds(w, h):
    """Precompute day, night and warm-shoulder background arrays (H, W, 3) float32 in 0..1."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx / max(w - 1, 1) - 0.5) * 2.0
    yn = yy / max(h - 1, 1)

    def field(top, bottom, halo, halo_gain, warm, warm_gain):
        t = hex_rgb(top)
        b = hex_rgb(bottom)
        base = b[None, None, :] + (t - b)[None, None, :] * (1.0 - yn)[..., None] ** 1.4
        gx = (xn + 0.07) / 0.60
        gy = (yn - 0.40) / 0.55
        glow = np.exp(-(gx * gx + gy * gy) * 1.25)[..., None]
        base = base + hex_rgb(halo)[None, None, :] * glow * halo_gain
        gx2 = (xn - 0.04) / 0.46
        gy2 = (yn - 0.76) / 0.19
        glow2 = np.exp(-(gx2 * gx2 + gy2 * gy2) * 1.3)[..., None]
        base = base + hex_rgb(warm)[None, None, :] * glow2 * warm_gain
        rr = np.sqrt((xn * 0.82) ** 2 + ((yn - 0.48) * 1.42) ** 2)
        vig = np.clip(1.0 - 0.42 * (rr ** 1.7), 0.30, 1.0)[..., None]
        return np.clip(base * vig, 0, 1).astype(np.float32)

    day = field("#0C1F18", "#030806", "#23483A", 0.82, "#2B3A2A", 0.55)
    night = field("#07161F", "#010507", "#123246", 0.74, "#10202A", 0.42)
    # warm dusk glow added in proportion to the template's shoulder factor
    gx = (xn - 0.05) / 0.55
    gy = (yn - 0.62) / 0.33
    glow = np.exp(-(gx * gx + gy * gy) * 1.1)
    rr = np.sqrt((xn * 0.82) ** 2 + ((yn - 0.48) * 1.42) ** 2)
    vig = np.clip(1.0 - 0.42 * (rr ** 1.7), 0.30, 1.0)
    warm_extra = (glow[..., None] * hex_rgb("#5A3A1E")[None, None, :] * 0.85 * vig[..., None]).astype(np.float32)
    return day, night, warm_extra


# ----------------------------------------------------------------------------- fonts / text helpers
class Fonts:
    def __init__(self, folder: Path):
        self.folder = folder
        self._cache = {}

    def _load(self, name, size, weight=None):
        key = (name, size, weight)
        if key in self._cache:
            return self._cache[key]
        path = self.folder / name
        font = ImageFont.truetype(str(path), size)
        if weight is not None:
            try:
                axes = font.get_variation_axes()
                vals = []
                for ax in axes:
                    nm = (ax.get("name") or "").lower() if isinstance(ax, dict) else ""
                    vals.append(weight if "weight" in str(nm) or "wght" in str(nm) else (ax.get("default", 100) if isinstance(ax, dict) else 100))
                font.set_variation_by_axes(vals)
            except Exception:
                pass
        self._cache[key] = font
        return font

    def serif(self, size):
        return self._load("InstrumentSerif-Regular.ttf", size)

    def serif_i(self, size):
        return self._load("InstrumentSerif-Italic.ttf", size)

    def sans(self, size, weight=400):
        # Kaggle sanitises brackets in uploaded filenames: Archivo[wdth,wght].ttf -> Archivowdthwght.ttf.
        for name in ("Archivo[wdth,wght].ttf", "Archivowdthwght.ttf"):
            if (self.folder / name).exists():
                return self._load(name, size, weight)
        return self._load("IBMPlexMono-Regular.ttf", size)

    def mono(self, size, weight=400):
        name = {400: "IBMPlexMono-Regular.ttf", 500: "IBMPlexMono-Medium.ttf", 600: "IBMPlexMono-SemiBold.ttf"}.get(weight, "IBMPlexMono-Regular.ttf")
        return self._load(name, size)


def tracked_width(draw, text, font, tracking=0.0):
    return sum(draw.textlength(ch, font=font) for ch in text) + tracking * max(0, len(text) - 1)


def draw_text(draw, x, y, text, font, fill, alpha_mul=1.0, anchor="la", tracking=0.0, shadow=True, layer=None):
    """Draw text with optional letter tracking, shadow and alpha. anchor uses PIL style (l/m/r + a/t/m/s/b)."""
    a_mul = clamp(alpha_mul)
    if a_mul <= 0.003:
        return 0.0
    w = tracked_width(draw, text, font, tracking)
    if anchor[0] == "r":
        x = x - w
    elif anchor[0] == "m":
        x = x - w / 2.0
    fill_a = alpha(fill, fill[3] / 255.0 * a_mul) if len(fill) == 4 else alpha(fill, a_mul)
    if shadow and layer is not None:
        sh = ImageDraw.Draw(layer)
        sfill = (0, 0, 0, int(115 * a_mul))
        if tracking <= 0.01:
            sh.text((x + 2, y + 2), text, font=font, fill=sfill, anchor=anchor)
        else:
            cx = x
            for ch in text:
                sh.text((cx + 2, y + 2), ch, font=font, fill=sfill, anchor=anchor)
                cx += draw.textlength(ch, font=font) + tracking
    if tracking <= 0.01:
        draw.text((x, y), text, font=font, fill=fill_a, anchor=anchor)
    else:
        cx = x
        for ch in text:
            draw.text((cx, y), ch, font=font, fill=fill_a, anchor=anchor)
            cx += draw.textlength(ch, font=font) + tracking
    return w


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(draw, layer, x, y, text, font, fill, max_width, line_height, alpha_mul=1.0, shadow=True):
    lines = wrap_text(draw, text, font, max_width)
    for i, ln in enumerate(lines):
        draw_text(draw, x, y + i * line_height, ln, font, fill, alpha_mul, "la", 0.0, shadow, layer)
    return len(lines) * line_height


# ----------------------------------------------------------------------------- overlays
def draw_logo(draw, cx, cy, r, a_mul=1.0):
    col_line = alpha(CREAM, 0.85 * a_mul)
    col_dot = alpha(CREAM, 0.95 * a_mul)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col_line, width=max(1, int(round(r * 0.085))))
    draw.ellipse((cx - r * 0.40, cy - r * 0.46, cx - r * 0.40 + r * 0.42, cy - r * 0.46 + r * 0.42), fill=col_dot)
    draw.ellipse((cx + r * 0.10, cy - r * 0.28, cx + r * 0.10 + r * 0.30, cy - r * 0.28 + r * 0.30), fill=alpha(CREAM, 0.72 * a_mul))
    draw.ellipse((cx - r * 0.16, cy + r * 0.06, cx - r * 0.16 + r * 0.35, cy + r * 0.06 + r * 0.35), fill=alpha(CREAM, 0.86 * a_mul))


def overlay_frame(img: Image.Image, fr: dict, tl: dict, fonts: Fonts, s: float) -> Image.Image:
    """Draw editorial HUD / titles on an RGB image (already finished), return RGB image."""
    W, H = img.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    t = fr["t_s"]
    env = fr["envelope"]
    frames = tl["frames"]
    peak = float(tl["film"]["light_template"]["peak_par_umol_m2_s"])

    def px(v):
        return int(round(v * s))

    # ---------------- persistent header ----------------
    hx, hy = px(92), px(54)
    draw_logo(d, hx + px(14), hy + px(13), px(13.5), 0.95)
    f_brand = fonts.sans(px(15), 650)
    w_brand = draw_text(d, hx + px(38), hy - px(4), "ORR BIOLOGICALS", f_brand, CREAM, 0.94, "la", px(2.6), True, layer)
    f_head2 = fonts.mono(px(12.5), 500)
    draw_text(d, hx + px(38) + w_brand + px(18), hy - px(2), "/", f_head2, MUTE, 0.8, "la", 0, True, layer)
    draw_text(d, hx + px(38) + w_brand + px(36), hy - px(2), "ALGAEPHYTE PBR-1", f_head2, MOSS, 0.96, "la", px(1.9), True, layer)
    f_headr = fonts.mono(px(10.5), 500)
    draw_text(d, W - px(92), hy - px(1), "RESEARCH CONCEPT · SYNTHETIC FILM", f_headr, SOFT, 0.72, "ra", px(1.7), True, layer)
    d.line((hx, px(98), W - px(92), px(98)), fill=alpha((220, 232, 222), 0.13), width=1)

    # ---------------- top-right HUD: clock, PAR, five-channel bars ----------------
    rx = W - px(92)
    y0 = px(134)
    draw_text(d, rx, y0, "TEMPLATE CLOCK", fonts.mono(px(10.5), 500), MOSS, 0.9, "ra", px(2.0), True, layer)
    draw_text(d, rx, y0 + px(16), fr["clock"], fonts.mono(px(46), 600), CREAM, 0.97, "ra", 0, True, layer)
    total = fr["total_par"]
    # IBM Plex Mono has no U+207B superscript minus, so write PAR as µmol/m²/s (µ and ² are present).
    par_line = f"{int(round(total))} µmol/m²/s at sleeve" if total > 0.5 else "0 µmol/m²/s · core off"
    draw_text(d, rx, y0 + px(78), par_line, fonts.mono(px(11.5), 400), SOFT, 0.82, "ra", 0, True, layer)
    d.line((rx - px(236), y0 + px(103), rx, y0 + px(103)), fill=alpha((220, 232, 222), 0.16), width=1)

    bar_w = px(142)
    row_h = px(23)
    x_right_val = rx
    x_bar1 = rx - px(42)
    x_bar0 = x_bar1 - bar_w
    x_lab = x_bar0 - px(12)
    for i, b in enumerate(CH_ORDER):
        yy = y0 + px(114) + i * row_h
        val = min(1.0, float(fr["channels"].get(b, 0.0)) / peak)
        c = CH_COLORS[b]
        draw_text(d, x_lab, yy + px(1), CH_SHORT[b], fonts.mono(px(10.5), 500), c, 0.92, "ra", 0, True, layer)
        d.rounded_rectangle((x_bar0, yy + px(5), x_bar1, yy + px(11)), radius=px(3), fill=alpha((230, 238, 230), 0.12))
        if val > 0.004:
            d.rounded_rectangle((x_bar0, yy + px(5), x_bar0 + max(px(3), int(bar_w * val)), yy + px(11)), radius=px(3), fill=alpha(c, 0.94))
        draw_text(d, x_right_val, yy + px(1), f"{int(round(fr['channels'].get(b, 0.0)))}", fonts.mono(px(10.5), 400), SOFT, 0.85, "ra", 0, True, layer)
    phase_txt = PHASE_LABEL.get(fr["phase"], fr["phase"].upper())
    draw_text(d, rx, y0 + px(114) + 5 * row_h + px(8), phase_txt, fonts.mono(px(10.5), 500), GOLD, 0.9, "ra", px(1.2), True, layer)

    # ---------------- shot callouts / title blocks ----------------
    tx = px(92)
    if t < 8.0:
        a = fade_window(t, 0.30, 4.05, 0.55, 0.50)
        if a > 0.002:
            draw_text(d, tx, px(598), "CONCEPT FILM · 24 SECONDS = 24 HOURS", fonts.mono(px(12), 500), MOSS, 0.95 * a, "la", px(2.3), True, layer)
            draw_text(d, tx - px(4), px(620), "Algaephyte PBR-1", fonts.serif(px(108)), CREAM, 0.98 * a, "la", 0, True, layer)
            draw_text(d, tx, px(748), "twenty-four hours, in twenty-four seconds.", fonts.serif_i(px(46)), GOLD, 0.95 * a, "la", 0, True, layer)
            body = ("A 20 L photobioreactor concept, studied across one template day. Every frame is a Cycles "
                    "render of the PBR-1 model: sealed light core, bubble curtain, heat path and base. Not a built device.")
            draw_paragraph(d, layer, tx, px(824), body, fonts.sans(px(16.5), 420), SOFT, px(590), px(26), 0.92 * a)
    elif t < 12.5:
        a = fade_window(t, 8.06, 12.40, 0.36, 0.34)
        if a > 0.002:
            draw_text(d, tx, px(566), "02 / CUTAWAY INSPECTION · 17:00–21:30", fonts.mono(px(12), 500), GOLD, 0.95 * a, "la", px(2.2), True, layer)
            draw_text(d, tx - px(3), px(590), "The core, exposed.", fonts.serif(px(74)), CREAM, 0.98 * a, "la", 0, True, layer)
            body = ("Glass, culture, foam and diffuser are hidden for this shot. Inside the sealed quartz sleeve sit "
                    "four LED strips and 48 emitters; a separate sintered-PTFE sparger ring releases the bubble curtain. "
                    "The 18:30–20:00 template sunset dims the core to zero.")
            draw_paragraph(d, layer, tx, px(700), body, fonts.sans(px(16.5), 420), SOFT, px(560), px(26), 0.92 * a)
            draw_paragraph(d, layer, tx, px(852), "Geometry is illustrative. No internal wiring is shown.", fonts.mono(px(11.5), 400), MUTE, px(560), px(18), 0.9 * a, shadow=True)
    elif t < 20.0:
        a = fade_window(t, 12.56, 19.85, 0.42, 0.36)
        if a > 0.002:
            draw_text(d, tx, px(566), "03 / NIGHT SHIFT · 10 H DARK", fonts.mono(px(12), 500), GOLD, 0.95 * a, "la", px(2.2), True, layer)
            draw_text(d, tx - px(3), px(590), "Ten hours of dark.", fonts.serif(px(74)), CREAM, 0.98 * a, "la", 0, True, layer)
            body = ("The template light core is off from 20:00 to 06:00. The OLED fascia, peristaltic pumps and bubble "
                    "curtain keep working while the studio drops to a cool rim.")
            draw_paragraph(d, layer, tx, px(700), body, fonts.sans(px(16.5), 420), SOFT, px(560), px(26), 0.92 * a)
            draw_paragraph(d, layer, tx, px(822), "Routine aeration template: 0.16 vvm · 3.2 L/min for 20 L. Design intent, not a measured flow.",
                           fonts.mono(px(11.5), 400), MUTE, px(560), px(18), 0.9 * a, shadow=True)
    else:
        a = fade_window(t, 20.30, 23.35, 0.50, 0.50)
        if a > 0.002:
            draw_text(d, tx, px(566), "04 / DAWN RETURN · 06:00–07:30 RAMP", fonts.mono(px(12), 500), GOLD, 0.95 * a, "la", px(2.2), True, layer)
            draw_text(d, tx - px(3), px(590), "Warm white leads the sunrise.", fonts.serif(px(70)), CREAM, 0.98 * a, "la", 0, True, layer)
            body = ("The 90-minute shoulder ramps the core back from zero, then blends into the deep-red-rich day mix. "
                    "The camera settles into the opening pose; the film loops at 09:00.")
            draw_paragraph(d, layer, tx, px(700), body, fonts.sans(px(16.5), 420), SOFT, px(560), px(26), 0.92 * a)
            draw_paragraph(d, layer, tx, px(822), "Experimental template only · not a validated circadian protocol.",
                           fonts.mono(px(11.5), 400), MUTE, px(560), px(18), 0.9 * a, shadow=True)

    # ---------------- persistent footer + progress ----------------
    fy = H - px(56)
    draw_text(d, hx, fy, "Blender Cycles render · light timeline from the Kaggle notebook · research concept, not a built device",
              fonts.mono(px(10.5), 400), MUTE, 0.82, "la", px(0.5), True, layer)
    n = len(frames)
    shot_id = fr["shot"]
    draw_text(d, rx, fy, f"SHOT {['hero', 'cutaway', 'night', 'dawn'].index(shot_id) + 1:02d} / 04  ·  24 FPS  ·  LOOP",
              fonts.mono(px(10.5), 500), MUTE, 0.82, "ra", px(1.2), True, layer)
    track_y = H - px(24)
    x0 = hx
    x1 = W - px(92)
    d.rounded_rectangle((x0, track_y, x1, track_y + px(2)), radius=px(1), fill=alpha((230, 238, 230), 0.16))
    prog = clamp((fr["frame_index"] + 0.5) / n)
    d.rounded_rectangle((x0, track_y, x0 + max(px(2), int((x1 - x0) * prog)), track_y + px(2)), radius=px(1), fill=alpha(CREAM, 0.72))
    for shot in tl["shots"]:
        sx = x0 + int((x1 - x0) * (shot["start_s"] / 24.0))
        d.rectangle((sx, track_y - px(4), sx + px(1), track_y + px(6)), fill=alpha(CREAM, 0.42))

    out = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    return out


# ----------------------------------------------------------------------------- per-frame pipeline
def composite_frame(raw_path: Path, out_path: Path, fr: dict, tl: dict, fonts: Fonts, bgs, grain_seed=412, target=None):
    day, night, warm_extra = bgs
    raw = Image.open(raw_path).convert("RGBA")
    # Optional canvas size: raw frames rendered below 1920x1080 (CPU fallback) are upscaled here so
    # every overlay, title and HUD element is still drawn natively at 1920x1080 and stays crisp.
    if target and raw.size != tuple(target):
        raw = raw.resize(tuple(target), Image.LANCZOS)
    w, h = raw.size
    s = w / 1920.0
    arr = np.asarray(raw).astype(np.float32) / 255.0
    rgb = arr[..., :3]
    a = arr[..., 3:4]
    env = float(fr["envelope"])
    shoulder = float(fr["shoulder"])
    bg = night + (day - night) * env + warm_extra * (shoulder * 0.85)
    bg = np.clip(bg, 0, 1)
    comp = rgb * a + bg * (1.0 - a)
    img = Image.fromarray((np.clip(comp, 0, 1) * 255.0 + 0.5).astype(np.uint8), "RGB")
    # finishing: gentle clarity + contrast + film grain (before overlays so text stays crisp)
    img = img.filter(ImageFilter.UnsharpMask(radius=max(0.8, 1.05 * s), percent=36, threshold=2))
    arr = np.asarray(img).astype(np.float32) / 255.0
    arr = np.clip((arr - 0.5) * 1.028 + 0.5, 0.0, 1.0)
    rng = np.random.default_rng(grain_seed + int(fr["frame_index"]))
    grain = rng.normal(0.0, 0.0062, size=(h, w, 1)).astype(np.float32)
    arr = np.clip(arr + grain, 0.0, 1.0)
    img = Image.fromarray((arr * 255.0 + 0.5).astype(np.uint8), "RGB")
    img = overlay_frame(img, fr, tl, fonts, s)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "JPEG", quality=95, subsampling=1, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="", help="comma-separated frame numbers")
    ap.add_argument("--width", type=int, default=0, help="background width; defaults to raw frame width")
    ap.add_argument("--height", type=int, default=0)
    args = ap.parse_args()

    raw_dir = Path(args.raw)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    tl = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    frames = {int(f["frame"]): f for f in tl["frames"]}
    fonts = Fonts(Path(args.fonts))

    if args.only:
        nums = [int(x) for x in args.only.split(",") if x.strip()]
    else:
        nums = sorted(int(p.stem.split("-")[-1]) for p in raw_dir.glob("frame-*.png"))
    if not nums:
        raise SystemExit("no raw frames found")
    # background cache for the working resolution
    probe = Image.open(raw_dir / f"frame-{nums[0]:04d}.png")
    W = args.width or probe.size[0]
    H = args.height or probe.size[1]
    bgs = build_backgrounds(W, H)
    for f in nums:
        raw_path = raw_dir / f"frame-{f:04d}.png"
        if not raw_path.exists():
            print("missing raw", raw_path, flush=True)
            continue
        out_path = out_dir / f"final-{f:04d}.jpg"
        composite_frame(raw_path, out_path, frames[f], tl, fonts, bgs, target=(W, H))
        print("composited", f, "->", out_path.name, flush=True)
    print("COMPOSITE_COMPLETE", len(nums), "frames", flush=True)


if __name__ == "__main__":
    main()
