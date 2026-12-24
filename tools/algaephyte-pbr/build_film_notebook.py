"""Build the Kaggle film-direction notebook (timeline + storyboard) for PBR-1.

Run:  python3 tools/algaephyte-pbr/build_film_notebook.py
Then execute the notebook in algaephyte/pbr/kaggle/film/ with nbconvert/nbclient.
"""
from __future__ import annotations

import pathlib

import nbformat as nbf

ROOT = pathlib.Path(__file__).resolve().parents[2] / "algaephyte" / "pbr" / "kaggle" / "film"
nb = nbf.v4.new_notebook()
C = []


def md(s: str) -> None:
    C.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s: str) -> None:
    C.append(nbf.v4.new_code_cell(s.strip("\n")))


md(
    r"""
# Algaephyte PBR-1 — 24-second concept film timeline and storyboard

**Research concept. Synthetic visualisation. Not a built device, not measured performance.**

This notebook is the **direction layer** for the PBR-1 concept film: a 24-second loop rendered in Blender Cycles (24 fps, 576 frames) from the existing PBR-1 model. The film maps **24 hours of the five-channel light template onto 24 seconds** (1 s = 1 h).

- Clock mapping: the film opens at **09:00** and closes at **09:00** the next day, so the loop seam sits in full morning light. Noon is at 3.0 s; the sunset ramp 18:30–20:00 is at 9.5–11.0 s; the 10 h dark period is 11.0–21.0 s; the sunrise ramp 06:00–07:30 is at 21.0–22.5 s.
- Light functions, channel shares, ramps and the 550 µmol m⁻² s⁻¹ ceiling are copied from the executed twin notebook `algaephyte_pbr1_bounded_twin.ipynb` (Nannochloropsis oculata template). They are an **experimental template**, not a validated circadian prescription.
- The notebook exports `film-timeline-pbr1-v1.json` (per-frame light values, shot list, studio/core gains, clock) and `fig3_film_storyboard.png`.
- The Blender film script reads this JSON: the light core colour and power, studio dimming, cutaway window, chapter overlays and the video HUD all come from these numbers. Blender adds the 3D geometry, bubbles, cameras and rendering; the overlay compositor adds typography, the clock and channel bars.

**Limits.** The RGB glow mix is an illustrative, luminous-efficacy-weighted rendering choice, not a colourimetric model of the LED package or of what a camera would record. The film is a concept visualisation: no photobioreactor exists, no spectrum or gas-transfer behaviour was measured, and the timeline has no control authority.
"""
)

md("## 1. Setup and palette")
code(
    r"""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

SEED = 20261223
VERSION = "pbr1-film-1.0.0"
OUT = Path("output")
OUT.mkdir(exist_ok=True)
IS_KAGGLE = Path("/kaggle/working").exists()

BG = "#0B1410"; PANEL = "#101C16"; PANEL2 = "#16251D"
INK = "#EFEADF"; SOFT = "#B9C7BB"; MUTE = "#7F9487"; MOSS = "#A9C3AB"
GOLD = "#E3C08D"; RULE = "#31453A"; NIGHT = "#050A08"
CH_COLORS = {"450": "#7D9BFF", "525": "#5ED7A0", "660": "#FF6B5F", "730": "#D7896F", "warm_white": "#FFC989"}
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": PANEL, "savefig.facecolor": BG,
    "text.color": INK, "axes.labelcolor": SOFT, "axes.edgecolor": RULE,
    "xtick.color": SOFT, "ytick.color": SOFT, "font.size": 10,
    "axes.titleweight": "bold", "axes.titlesize": 11.5,
    "axes.spines.top": False, "axes.spines.right": False,
})
print("Film direction outputs:", OUT.resolve())
"""
)

md("## 2. Five-channel light template (identical functions to the twin notebook)")
code(
    r"""
# Experimental template copied from algaephyte_pbr1_bounded_twin.ipynb.
# Not a validated circadian prescription; 730 nm is an optional, species-dependent channel.
def smoothstep(x):
    x = min(1.0, max(0.0, float(x)))
    return x * x * (3.0 - 2.0 * x)

def photoperiod_envelope(hour):
    h = float(hour) % 24.0
    if 6.0 <= h < 20.0:
        if h < 7.5:
            return smoothstep((h - 6.0) / 1.5)
        if h < 18.5:
            return 1.0
        return 1.0 - smoothstep((h - 18.5) / 1.5)
    return 0.0

BANDS = ("450", "525", "660", "730", "warm_white")
BAND_LABELS = {"450": "450 nm royal blue", "525": "525 nm green", "660": "660 nm deep red",
               "730": "730 nm far-red (optional)", "warm_white": "warm white ~2700–3000 K"}
MIDDAY = {"450": 0.24, "525": 0.05, "660": 0.52, "730": 0.03, "warm_white": 0.16}
SHOULDER = {"450": 0.17, "525": 0.05, "660": 0.48, "730": 0.03, "warm_white": 0.27}

def spectral_template(hour, peak_par_umol=550.0):
    env = photoperiod_envelope(hour)
    h = float(hour) % 24.0
    if 7.5 <= h <= 18.5:
        w = 1.0
    elif 6.0 <= h < 7.5:
        w = (h - 6.0) / 1.5
    elif 18.5 < h < 20.0:
        w = 1.0 - (h - 18.5) / 1.5
    else:
        w = 0.0
    bands = {k: env * peak_par_umol * ((1.0 - w) * SHOULDER[k] + w * MIDDAY[k]) for k in BANDS}
    bands["total"] = sum(bands.values())
    return bands

# Film and species template constants
FPS = 24
DURATION_S = 24
N_FRAMES = FPS * DURATION_S          # 576 frames, frames 1..576
CLOCK_START_H = 9.0                 # film opens at 09:00 and closes at 09:00 next day
SPECIES = "nannochloropsis_oculata"
SPECIES_LABEL = "Nannochloropsis oculata (template hypothesis, not validated)"
PEAK_PAR = 550.0                    # µmol m-2 s-1 at the sleeve, from the twin weights package

# Shot list: (id, title, start_s, end_s, cutaway, note)
SHOTS = [
    ("hero",    "Hero orbit",       0.0,  8.0, False,
     "Front three-quarter; orbit around the process tubes toward the rear as morning turns to afternoon."),
    ("cutaway", "Cutaway",          8.0, 12.5, True,
     "Glass, culture, foam and diffuser hidden in render: sealed quartz sleeve, LED strips, PTFE sparger and bubble curtain. The template sunset (18:30–20:00) dims the core."),
    ("night",   "Night shift",     12.5, 20.0, False,
     "10 h dark period. Core off. Low-angle front view on the OLED fascia, pumps, rising bubbles and cool studio rim."),
    ("dawn",    "Dawn return",     20.0, 24.0, False,
     "Core returns on the 06:00–07:30 sunrise ramp; camera settles back to the opening pose so the film loops."),
]

# Illustrative visible-light mix for the LED glow. Luminous-efficacy weights approximate how much each
# channel contributes to the white/amber look of the core; this is a rendering choice, not a colorimetric claim.
CH_RGB = {"450": (0.20, 0.38, 1.00), "525": (0.20, 0.86, 0.50), "660": (1.00, 0.24, 0.10),
          "730": (0.80, 0.42, 0.26), "warm_white": (1.00, 0.78, 0.48)}
LUM_WEIGHT = {"450": 0.10, "525": 0.85, "660": 0.22, "730": 0.05, "warm_white": 1.00}

def visual_led_mix(bands, total):
    # Luminous-efficacy-weighted RGB mix of the five channels, normalised to max 1. Illustrative only.
    if total <= 1e-9:
        return [0.0, 0.0, 0.0]
    acc = np.zeros(3)
    for b in BANDS:
        share = bands[b] / total
        acc += share * LUM_WEIGHT[b] * np.array(CH_RGB[b])
    m = float(acc.max())
    if m <= 1e-12:
        return [0.0, 0.0, 0.0]
    return [round(float(v), 4) for v in (acc / m)]

def phase_for(hour, env):
    h = hour % 24.0
    if 6.0 <= h < 7.5:
        return "sunrise"
    if 7.5 <= h <= 18.5:
        return "day"
    if 18.5 < h < 20.0:
        return "sunset"
    return "night"

def shot_for(t):
    for sid, title, a, b, cut, note in SHOTS:
        if a <= t < b:
            return sid
    return SHOTS[-1][0]

def fmt_clock(hour):
    mins = int(round((hour % 24.0) * 60.0)) % (24 * 60)
    return f"{mins // 60:02d}:{mins % 60:02d}"

print("Frame count:", N_FRAMES, "| fps:", FPS, "| duration:", DURATION_S, "s")
print("Clock at key cut points:", {t: fmt_clock(CLOCK_START_H + t) for t in (0, 3, 8, 9.5, 11.0, 12.5, 20.0, 21.0, 22.5, 23.958)})
"""
)

md("## 3. Build the frame-accurate film timeline")
code(
    r"""
def build_timeline():
    frames = []
    for i in range(N_FRAMES):
        t = i / FPS
        hour = (CLOCK_START_H + t) % 24.0
        bands = spectral_template(hour, PEAK_PAR)
        total = float(bands["total"])
        env = photoperiod_envelope(hour)
        h = hour % 24.0
        if 7.5 <= h <= 18.5:
            w = 1.0
        elif 6.0 <= h < 7.5:
            w = (h - 6.0) / 1.5
        elif 18.5 < h < 20.0:
            w = 1.0 - (h - 18.5) / 1.5
        else:
            w = 0.0
        shoulder = (1.0 - w) * env
        sid = shot_for(t)
        cutaway = sid == "cutaway"
        channels = {b: round(float(bands[b]), 4) for b in BANDS}
        shares = {b: (round(float(bands[b] / total), 4) if total > 1e-9 else 0.0) for b in BANDS}
        led_rgb = visual_led_mix(bands, total)
        studio_gain = 0.36 + 0.64 * env
        frames.append({
            "frame": i + 1,
            "frame_index": i,
            "t_s": round(t, 6),
            "hour": round(hour, 6),
            "clock": fmt_clock(hour),
            "phase": phase_for(hour, env),
            "shot": sid,
            "cutaway": cutaway,
            "channels": channels,
            "shares": shares,
            "total_par": round(total, 4),
            "par_fraction": round(total / PEAK_PAR, 5),
            "envelope": round(env, 6),
            "shoulder": round(shoulder, 6),
            "night": round(1.0 - env, 6),
            "core_rgb": led_rgb,
            "core_power": round(env, 6),
            "bubble_glow": round(0.16 + 0.64 * env, 5),
            "studio_gain": round(studio_gain, 5),
            "studio_warm": round(shoulder, 5),
            "studio_cool": round(1.0 - env, 5),
            "culture_density": round(2.50 + 0.08 * (1.0 - math.cos(2.0 * math.pi * t / DURATION_S)) / 2.0, 5),
        })
    shots = [{"id": s[0], "title": s[1], "start_s": s[2], "end_s": s[3], "cutaway": s[4],
              "start_frame": int(round(s[2] * FPS)) + 1, "end_frame": int(round(s[3] * FPS)),
              "start_clock": fmt_clock((CLOCK_START_H + s[2]) % 24.0),
              "end_clock": fmt_clock((CLOCK_START_H + s[3]) % 24.0), "note": s[5]} for s in SHOTS]
    doc = {
        "schema": "algaephyte-pbr1-film-timeline/1",
        "version": VERSION,
        "title": "Algaephyte PBR-1 — twenty-four hours, in twenty-four seconds",
        "status": "research_concept_synthetic_visualisation",
        "validated": False,
        "built_device_exists": False,
        "synthetic_only": True,
        "provenance": {
            "generator": "algaephyte_pbr1_film_timeline.ipynb (Kaggle notebook)",
            "light_template_source": "algaephyte_pbr1_bounded_twin.ipynb — identical photoperiod_envelope and spectral_template functions",
            "weights_package": "pbr1-bounded-twin-1.0.0",
            "weights_sha256": "39dc9da7b4de4660fdcaf0424518d9ad2d40702db2ca694f66381ecc947a00b4",
            "seed": SEED,
        },
        "film": {
            "fps": FPS, "duration_s": DURATION_S, "frames": N_FRAMES,
            "width": 1920, "height": 1080, "loop": True,
            "clock_start_hour": CLOCK_START_H, "clock_start": "09:00", "clock_end": "09:00",
            "mapping": "1 second = 1 hour; clock(t) = (09:00 + t) mod 24:00",
            "light_template": {
                "name": "five-channel experimental template",
                "species": SPECIES, "species_label": SPECIES_LABEL,
                "peak_par_umol_m2_s": PEAK_PAR,
                "photoperiod": "14 h light 06:00–20:00 / 10 h dark; 90-minute smoothstep ramps 06:00–07:30 and 18:30–20:00",
                "circadian_claim": False,
                "note": "Template hypothesis only. 730 nm is optional and species-dependent. Not a validated circadian prescription.",
            },
            "visual_mix_note": "core_rgb is a luminous-efficacy-weighted RGB glow choice for rendering, not a colorimetric prediction.",
            "camera_note": "Camera poses are defined in tools/blender/build_film_scene.py; this timeline defines cut points, cutaway range and lighting.",
        },
        "key_events": [
            {"t_s": 0.0, "clock": "09:00", "event": "loop start / full morning light"},
            {"t_s": 3.0, "clock": "12:00", "event": "template midday, 550 µmol m-2 s-1"},
            {"t_s": 8.0, "clock": "17:00", "event": "cut to cutaway inspection"},
            {"t_s": 9.5, "clock": "18:30", "event": "sunset ramp begins"},
            {"t_s": 11.0, "clock": "20:00", "event": "light core reaches zero; dark period begins"},
            {"t_s": 12.5, "clock": "21:30", "event": "cut to night-shift full-vessel shot"},
            {"t_s": 20.0, "clock": "05:00", "event": "cut to dawn return shot"},
            {"t_s": 21.0, "clock": "06:00", "event": "sunrise ramp begins"},
            {"t_s": 22.5, "clock": "07:30", "event": "sunrise ramp completes"},
            {"t_s": 24.0, "clock": "09:00", "event": "loop end = loop start"},
        ],
        "shots": shots,
        "frames": frames,
        "summary": {
            "peak_par": PEAK_PAR,
            "noon_clock": fmt_clock((CLOCK_START_H + 3.0) % 24.0),
            "dark_start_s": 11.0, "dark_end_s": 21.0, "dark_seconds": 10.0,
            "light_seconds": 14.0,
            "cutaway_frames": [int(8.0 * FPS) + 1, int(12.5 * FPS)],
        },
    }
    return doc

def canonical(doc):
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

doc_a = build_timeline()
doc_b = build_timeline()
sha_a = hashlib.sha256(canonical(doc_a).encode("utf-8")).hexdigest()
sha_b = hashlib.sha256(canonical(doc_b).encode("utf-8")).hexdigest()
assert sha_a == sha_b, "timeline must be deterministic"
doc_a["integrity"] = {"canonical_sha256": sha_a, "deterministic_repeat": True}
(OUT / "film-timeline-pbr1-v1.json").write_text(json.dumps(doc_a, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

f = doc_a["frames"]
print("Frames:", len(f), "| canonical SHA-256:", sha_a[:16] + "…")
for t in (0.0, 3.0, 8.0, 9.5, 11.0, 12.5, 15.0, 20.0, 21.0, 22.5, 23.9583):
    fr = min(f, key=lambda x: abs(x["t_s"] - t))
    print(f"t={fr['t_s']:7.4f}s clock={fr['clock']} phase={fr['phase']:7s} shot={fr['shot']:7s} PAR={fr['total_par']:7.2f} core={tuple(fr['core_rgb'])} power={fr['core_power']:.3f} cut={fr['cutaway']}")
# sanity assertions on cut points and the template
assert f[0]["clock"] == "09:00" and f[0]["total_par"] == PEAK_PAR
assert f[72]["clock"] == "12:00" and abs(f[72]["total_par"] - 550.0) < 1e-6   # t=3.0 s
assert f[191]["shot"] == "hero" and f[192]["shot"] == "cutaway" and f[192]["cutaway"] is True
assert f[299]["shot"] == "cutaway" and f[300]["shot"] == "night"
assert f[479]["shot"] == "night" and f[480]["shot"] == "dawn"
assert abs(f[264]["total_par"]) < 1e-9   # t=11.0 s -> 20:00
assert abs(f[504]["total_par"]) < 1e-9   # t=21.0 s -> 06:00
assert abs(f[-1]["total_par"] - 550.0) < 0.5 and f[-1]["clock"] in ("08:57", "08:58", "08:59")
print("Timeline sanity checks passed.")
"""
)

md("## 4. Storyboard figure — 24 s light curve, shots and clock")
code(
    r"""
timeline = json.loads((OUT / "film-timeline-pbr1-v1.json").read_text(encoding="utf-8"))
fr = timeline["frames"]
t = np.array([x["t_s"] for x in fr]) + 0.5 / FPS   # bin centres for display
chans = {b: np.array([x["channels"][b] for x in fr]) for b in BANDS}
total = np.array([x["total_par"] for x in fr])

fig = plt.figure(figsize=(13.2, 7.4), dpi=180)
gs = fig.add_gridspec(2, 1, height_ratios=[3.0, 1.08], hspace=0.16, left=0.065, right=0.975, top=0.805, bottom=0.10)
ax = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1], sharex=ax)

# night shading behind the stack
ax.axvspan(11.0, 21.0, color=NIGHT, alpha=0.92, lw=0, zorder=0)
ax2.axvspan(11.0, 21.0, color=NIGHT, alpha=0.92, lw=0, zorder=0)
# shot boundary lines
for s in timeline["shots"][1:]:
    for a in (ax, ax2):
        a.axvline(s["start_s"], color=MOSS, lw=0.9, ls=(0, (2, 3)), alpha=0.55, zorder=4)
# key time-of-day lines inside the day
for tt in (3.0, 9.5, 11.0, 21.0, 22.5):
    ax.axvline(tt, color=GOLD if tt == 3.0 else MUTE, lw=0.7, ls=(0, (1, 4)), alpha=0.55, zorder=4)

order = ("660", "450", "warm_white", "525", "730")
ax.stackplot(t, [chans[b] for b in order], colors=[CH_COLORS[b] for b in order], alpha=0.92, lw=0, zorder=2)
ax.plot(t, total, color=INK, lw=1.35, alpha=0.95, zorder=5)
ax.set_xlim(0, 24); ax.set_ylim(0, 625)
ax.set_ylabel("Photon flux at light sleeve\n(µmol m⁻² s⁻¹)", labelpad=8)
ax.grid(axis="y", color=RULE, alpha=0.35, lw=0.6)
ax.set_axisbelow(False)
ax.tick_params(labelbottom=False, length=0)
ax.set_yticks([0, 100, 200, 300, 400, 500, 600])

# light-curve annotations
ax.text(5.0, 598, "DAY · template 550 µmol m⁻² s⁻¹ at the sleeve", color=INK, fontsize=9.2, fontweight="bold", ha="center", va="top")
ax.text(16.0, 598, "DARK · 10 h · core off", color=SOFT, fontsize=9.2, fontweight="bold", ha="center", va="top")
ax.annotate("sunset ramp 18:30–20:00\n(core dims to zero)", xy=(10.25, 260), xytext=(13.3, 380), color=SOFT, fontsize=8.0,
            arrowprops=dict(arrowstyle="-", color=MUTE, lw=0.7), ha="left", va="center")
ax.annotate("sunrise 06:00–07:30\n(warm shoulder leads)", xy=(21.75, 260), xytext=(19.32, 140), color=SOFT, fontsize=8.0,
            arrowprops=dict(arrowstyle="-", color=MUTE, lw=0.7), ha="center", va="center")
# legend row in the figure header
legend_names = {"660": "660 nm · deep red", "450": "450 nm · royal blue", "warm_white": "warm white · 2700–3000 K", "525": "525 nm · green", "730": "730 nm · far-red (optional)"}
for i, b in enumerate(order):
    lx = 0.066 + i * 0.158
    fig.patches.append(Rectangle((lx, 0.862), 0.010, 0.014, transform=fig.transFigure, facecolor=CH_COLORS[b], edgecolor="none", zorder=10))
    fig.text(lx + 0.015, 0.868, legend_names[b], color=SOFT, fontsize=7.8, va="center", ha="left", family="monospace")

# shot bands above the plot
for s in timeline["shots"]:
    a, b = s["start_s"], s["end_s"]
    ax.add_patch(Rectangle((a, 1.035), b - a, 0.055, transform=ax.get_xaxis_transform(), clip_on=False,
                           facecolor="#1D3327" if not s["cutaway"] else "#2B2618", edgecolor=RULE, lw=0.8, zorder=9))
    ax.text((a + b) / 2, 1.062, s["title"].upper(), transform=ax.get_xaxis_transform(),
            ha="center", va="center", fontsize=8.2, color=INK if not s["cutaway"] else GOLD, fontweight="bold", clip_on=False)
    ax.text(a + 0.12, 1.008, s["start_clock"], transform=ax.get_xaxis_transform(), ha="left", va="bottom",
            fontsize=7.2, color=MUTE, family="monospace", clip_on=False)
ax.text(23.88, 1.008, "09:00", transform=ax.get_xaxis_transform(), ha="right", va="bottom",
        fontsize=7.2, color=MUTE, family="monospace", clip_on=False)

# lower panels: clock + shot notes
ax2.set_xlim(0, 24); ax2.set_ylim(0, 1)
ax2.set_yticks([])
ax2.set_xticks(np.arange(0, 25, 2))
ax2.set_xticklabels([f"{int((9 + x) % 24):02d}:00" for x in np.arange(0, 25, 2)], fontsize=8.2)
ax2.set_xlabel("Film time (s) → template clock (1 s = 1 h)  ·  24 s loop, 24 fps, 576 frames", labelpad=7)
for sp in ("left", "bottom"):
    ax2.spines[sp].set_color(RULE)
# phase strip (one hourly block per film second)
for i in range(24):
    hh = (9 + i) % 24
    is_day = 6 <= hh < 20
    shoulder = hh in (6, 19)
    face = "#C9B195" if shoulder else ("#7E9F8B" if is_day else "#1B2A21")
    ax2.add_patch(Rectangle((float(i) + 0.015, 0.80), 0.97, 0.07, facecolor=face, lw=0, alpha=0.92))
ax2.text(0.05, 0.725, "DAYLIGHT (template hours 06:00–20:00; shoulders 06–07:30 and 18:30–20:00 shown lighter)", fontsize=7.0, color=MUTE, va="top", ha="left")
notes = {
    "hero": "01 · Hero orbit — full vessel,\nmorning → afternoon",
    "cutaway": "02 · Cutaway — core + sparger;\nsunset dims the core",
    "night": "03 · Night shift — OLED,\npumps, bubbles; core off",
    "dawn": "04 · Dawn — 06:00 ramp;\ncamera settles to loop",
}
for s in timeline["shots"]:
    a, b = s["start_s"], s["end_s"]
    ax2.plot([a + 0.12, b - 0.12], [0.55, 0.55], color=GOLD if s["cutaway"] else MOSS, lw=1.0, alpha=0.8, solid_capstyle="round")
    ax2.text((a + b) / 2, 0.43, notes[s["id"]], ha="center", va="top", fontsize=7.5, color=SOFT, linespacing=1.35)
fig.suptitle("PBR-1 concept film — 24 seconds = 24 hours", x=0.065, y=0.965, ha="left", fontsize=19, fontweight="bold", color=INK)
fig.text(0.065, 0.905, "Five-channel light timeline, shot list and clock for the Blender Cycles film. Experimental template only — not a validated circadian prescription, not measured device performance.",
         ha="left", fontsize=9.2, color=SOFT)
fig.text(0.975, 0.962, "FIG. 06 · KAGGLE TIMELINE", ha="right", fontsize=8.0, color=GOLD, family="monospace", fontweight="bold")
fig.savefig(OUT / "fig3_film_storyboard.png", dpi=180, bbox_inches="tight", pad_inches=0.22)
plt.show()
plt.close(fig)
print("Saved", OUT / "fig3_film_storyboard.png")
"""
)

md("## 5. Manifest and honest summary")
code(
    r"""
if not IS_KAGGLE:
    mirror = Path("../../data/film")
    mirror.mkdir(parents=True, exist_ok=True)
    for name in ("film-timeline-pbr1-v1.json", "fig3_film_storyboard.png"):
        (mirror / name).write_bytes((OUT / name).read_bytes())

manifest = []
for p in sorted(OUT.glob("*")):
    if p.is_file():
        manifest.append({"file": p.name, "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
print(json.dumps({
    "version": VERSION,
    "timeline_canonical_sha256": timeline["integrity"]["canonical_sha256"],
    "frames": len(timeline["frames"]), "fps": FPS, "duration_s": DURATION_S,
    "clock": ["09:00", "09:00"], "dark_seconds": timeline["summary"]["dark_seconds"],
    "cutaway_frames": timeline["summary"]["cutaway_frames"],
    "synthetic_only": True, "validated": False, "files": manifest,
}, indent=2))
print("\nREMINDER: film timeline for a research-concept visualisation only. No device exists; no performance is validated.")
"""
)

md(
    r"""
## 6. What this establishes — and what it does not

**It does:** fix the 24 s = 24 h clock, exact channel values, cut points, cutaway frame window and per-frame studio/core gains in one deterministic JSON; draw the storyboard used for review; and give the Blender + overlay pipeline a single source for lighting and HUD data.

**It does not:** model light penetration, culture colour, bubbles or camera exposure physically; prove any circadian or growth effect; describe a built machine; or replace the twin's calibration and validation requirements. The rendered film is a synthetic visualisation of a research concept.
"""
)

nb["cells"] = C
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
}
ROOT.mkdir(parents=True, exist_ok=True)
nbf.write(nb, ROOT / "algaephyte_pbr1_film_timeline.ipynb")
print("notebook written:", ROOT / "algaephyte_pbr1_film_timeline.ipynb", "| cells:", len(C))
