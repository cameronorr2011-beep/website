"""Composite a raw PBR-1 Cycles render over the Orr Biologicals studio field.

Usage:
  python finish_render.py raw.png final.png [--web-prefix assets/algaephyte-pbr/pbr-1-hero]
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def studio_field(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx / max(w - 1, 1) - 0.5) * 2.0
    yn = yy / max(h - 1, 1)
    # Vertical forest-black base
    top = hex_rgb("#0C1F18")
    bottom = hex_rgb("#030806")
    base = bottom[None, None, :] + (top - bottom)[None, None, :] * (1.0 - yn)[..., None] ** 1.4
    # Broad cool-green halo behind the vessel
    gx = (xn + 0.05) / 0.62
    gy = (yn - 0.40) / 0.52
    glow = np.exp(-(gx * gx + gy * gy) * 1.20)[..., None]
    base = base + hex_rgb("#23483A")[None, None, :] * glow * 0.82
    # Warm secondary pool low behind the base
    gx2 = (xn - 0.04) / 0.46
    gy2 = (yn - 0.74) / 0.20
    glow2 = np.exp(-(gx2 * gx2 + gy2 * gy2) * 1.3)[..., None]
    base = base + hex_rgb("#2B3A2A")[None, None, :] * glow2 * 0.55
    # Soft edge vignette
    rr = np.sqrt((xn * 0.82) ** 2 + ((yn - 0.48) * 1.42) ** 2)
    vig = np.clip(1.0 - 0.42 * (rr ** 1.7), 0.32, 1.0)[..., None]
    base = base * vig
    return np.clip(base, 0, 1)


def finish(raw_path, out_path, web_prefix=None):
    raw = Image.open(raw_path).convert("RGBA")
    w, h = raw.size
    bg_rgb = studio_field(w, h)
    bg = Image.fromarray((np.clip(bg_rgb, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").convert("RGBA")
    comp = Image.alpha_composite(bg, raw).convert("RGB")
    # Gentle finishing: light contrast, slight clarity, and 1-level film grain
    comp = comp.filter(ImageFilter.UnsharpMask(radius=1.1, percent=38, threshold=2))
    arr = np.asarray(comp).astype(np.float32) / 255.0
    arr = np.clip((arr - 0.5) * 1.035 + 0.5, 0, 1)
    rng = np.random.default_rng(412)
    grain = rng.normal(0.0, 0.0065, size=(h, w, 1)).astype(np.float32)
    arr = np.clip(arr + grain, 0, 1)
    comp = Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGB")
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    comp.save(out_path, "PNG", optimize=True)
    print(f"final png {w}x{h}: {out_path} ({out_path.stat().st_size / 1024:.0f} KB)")
    if web_prefix:
        prefix = Path(web_prefix)
        prefix.parent.mkdir(parents=True, exist_ok=True)
        # Full and half-width web variants
        for suffix, maxw, q in (("", 1400, 88), ("-800", 800, 84)):
            im = comp.copy()
            if im.width > maxw:
                im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
            im.save(str(prefix) + suffix + ".webp", "WEBP", quality=q, method=6)
            im.save(str(prefix) + suffix + ".jpg", "JPEG", quality=q + 2, optimize=True, progressive=True)
        print("web variants written for", prefix)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("out")
    ap.add_argument("--web-prefix", default=None)
    a = ap.parse_args()
    finish(a.raw, a.out, a.web_prefix)
