#!/usr/bin/env python3
"""Build the 1080x1920 plates and depth maps from the 9:16 hero stills.

  shots/hero/<key>.jpg     752x1392 generated hero plate
  shots/plates/<key>.jpg   1080x1920 graded plate (the 2.5D camera source)
  shots/depth/<key>.npy    float32 depth (1 = near, 0 = far), 1080x1920

Depth comes from Depth Anything V2 Small (ONNX, Apache-2.0) run on CPU.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HERO = ROOT / "shots" / "hero"
PLATES = ROOT / "shots" / "plates"
DEPTH = ROOT / "shots" / "depth"
MODEL = Path("/tmp/models/depth/model.onnx")
W, H = 1080, 1920

# key: (crop_top_extra, grade)  grade = (contrast, black, gain_rgb, gamma, saturation, sharpen, lift)
GRADES = {
    "cliff":  dict(top=8,  contrast=1.09, black=0.016, gain=(1.00, 0.965, 0.905), gamma=1.06, sat=1.20, sharp=0.55, lift=0.002),
    "rain":   dict(top=12, contrast=1.06, black=0.016, gain=(0.975, 1.00, 1.035), gamma=1.04, sat=1.06, sharp=0.55, lift=0.006),
    "aurora": dict(top=10, contrast=1.08, black=0.020, gain=(0.97, 1.015, 1.02), gamma=1.05, sat=1.10, sharp=0.60, lift=0.004),
    "neon":   dict(top=14, contrast=1.10, black=0.026, gain=(1.02, 0.99, 1.02), gamma=1.03, sat=1.10, sharp=0.60, lift=0.004),
    "desert": dict(top=10, contrast=1.08, black=0.022, gain=(1.03, 1.00, 0.965), gamma=1.03, sat=1.08, sharp=0.60, lift=0.004),
    "lagoon": dict(top=8,  contrast=1.05, black=0.010, gain=(1.00, 1.015, 1.01), gamma=1.00, sat=1.10, sharp=0.55, lift=0.006),
    "home":   dict(top=8,  contrast=1.05, black=0.014, gain=(1.035, 1.00, 0.955), gamma=1.03, sat=1.04, sharp=0.50, lift=0.010),
}
ORDER = ["cliff", "rain", "aurora", "neon", "desert", "lagoon", "home"]


def grade(img: np.ndarray, g: dict) -> np.ndarray:
    x = img.astype(np.float32) / 255.0
    # S-curve contrast around mid grey + black point
    x = np.clip((x - 0.5) * g["contrast"] + 0.5, 0, 1)
    x = np.clip((x - g["black"]) / (1 - g["black"]), 0, 1)
    x = np.power(x, g["gamma"])
    x = x * np.array(g["gain"], dtype=np.float32) + g["lift"]
    # saturation
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = lum + (x - lum) * g["sat"]
    # soft highlight rolloff (keeps sunlit linen from clipping hard)
    x = np.where(x > 0.86, 0.86 + (1 - np.exp(-(x - 0.86) / 0.14)) * 0.14, x)
    return np.clip(x, 0, 1)


def main():
    PLATES.mkdir(parents=True, exist_ok=True)
    DEPTH.mkdir(parents=True, exist_ok=True)
    sess = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])
    iname = sess.get_inputs()[0].name
    mean = np.array([0.485, 0.456, 0.406], np.float32)
    std = np.array([0.229, 0.224, 0.225], np.float32)

    for key in ORDER:
        t0 = time.time()
        src = cv2.cvtColor(cv2.imread(str(HERO / f"{key}.jpg")), cv2.COLOR_BGR2RGB)
        h0, w0 = src.shape[:2]
        th = int(round(w0 * H / W))
        extra = h0 - th
        top = GRADES[key]["top"]
        crop = src[top:top + th, :w0]
        assert crop.shape[0] == th, (key, crop.shape, th)
        big = cv2.resize(crop, (W, H), interpolation=cv2.INTER_LANCZOS4)
        g = GRADES[key]
        rgb = grade(big, g)
        # unsharp mask on the graded float image
        blur = cv2.GaussianBlur(rgb, (0, 0), 1.2)
        rgb = np.clip(rgb + g["sharp"] * (rgb - blur) * 0.5, 0, 1)
        out8 = (rgb * 255.0 + 0.5).astype(np.uint8)
        cv2.imwrite(str(PLATES / f"{key}.jpg"), cv2.cvtColor(out8, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])

        # depth: run at 1036x1820 (both multiples of 14), resize back
        th_d, tw_d = 1036, 1820
        s = min(th_d / H, tw_d / W)
        nh, nw = int(round(H * s / 14)) * 14, int(round(W * s / 14)) * 14
        im = cv2.resize(out8, (nw, nh), interpolation=cv2.INTER_AREA)
        x = ((im.astype(np.float32) / 255.0) - mean) / std
        x = x.transpose(2, 0, 1)[None].astype(np.float32)
        d = sess.run(None, {iname: x})[0][0]
        d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
        # robust normalise: near = 1, far = 0
        lo, hi = np.percentile(d, 1.0), np.percentile(d, 99.6)
        dn = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
        dn = cv2.GaussianBlur(dn, (0, 0), 2.0).astype(np.float32)
        np.save(DEPTH / f"{key}.npy", dn)
        print(f"{key:7s} plate + depth in {time.time() - t0:.1f}s  depth mean {dn.mean():.3f}", flush=True)


if __name__ == "__main__":
    main()
