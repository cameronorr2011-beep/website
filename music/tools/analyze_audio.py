#!/usr/bin/env python3
"""Quick audio analysis for candidate comparison (uses ffmpeg).

Reports: duration, integrated loudness (LUFS), loudness range, true peak,
RMS, peak level, clipped samples, and silent fraction.

Usage: python3 music/tools/analyze_audio.py file.wav [file2.wav ...]
"""
import json
import re
import subprocess
import sys


def run(path):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af",
         "ebur128=peak=true:framelog=quiet,astats=metadata=0:reset=0", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True).stdout.strip())
    def last(pat, default=float("nan")):
        m = re.findall(pat, out)
        return float(m[-1]) if m else default
    i_lufs = last(r"I:\s+(-?[\d.]+) LUFS")
    lra = last(r"LRA:\s+(-?[\d.]+) LU")
    tp = last(r"Peak:\s+(-?[\d.]+) dBFS")
    rms = last(r"RMS level dB:\s+(-?[\d.]+)")
    peak = last(r"Peak level dB:\s+(-?[\d.]+)")
    flat = last(r"Flat factor:\s+([\d.]+)", 0.0)
    # silent frames from ebur128 momentary log is not captured; use silencedetect
    sd = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-45dB:d=0.3", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    sil = [float(x) for x in re.findall(r"silence_duration:\s+([\d.]+)", sd)]
    return {
        "file": path, "duration_s": round(dur, 2), "lufs": i_lufs, "lra": lra,
        "true_peak_dbfs": tp, "rms_db": rms, "peak_db": peak,
        "silent_s": round(sum(sil), 2), "astats_flat": flat,
    }


if __name__ == "__main__":
    rows = [run(p) for p in sys.argv[1:]]
    print(json.dumps(rows, indent=2))
