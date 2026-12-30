#!/usr/bin/env python3
"""Single source of truth for the Botryococcus braunii Short.

Timings (seconds), voice placement, visual segments, overlay events and captions.
Frame rate 30 fps, 1080x1920. Film length 167.0 s (2:47).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio"
FPS = 30
W, H = 1080, 1920
DUR = 167.0
NFRAMES = int(round(DUR * FPS))
VOICE = "am_michael"

# ------------------------------------------------------------------ voice placement
# gap before each line (seconds)
GAPS = {
    "hook": 0.45, "what1": 0.20, "what2": 0.35, "what3": 0.30,
    "hist1": 0.50, "hist2": 0.40, "hist3": 0.45, "hist4": 0.45,
    "hab1": 0.50, "hab2": 0.45, "bio1": 0.50, "bio2": 0.35, "bio3": 0.40, "bio4": 0.45,
    "ref1": 0.50, "ref2": 0.40, "ref3": 0.35, "ref4": 0.45, "ref5": 0.45, "ref6": 0.50,
    "app1": 0.50, "app2": 0.35, "app3": 0.40, "app4": 0.45, "app5": 0.50, "end": 1.30,
}


def _load_vo():
    tj = json.loads((AUDIO / "vo_timing.json").read_text(encoding="utf-8"))
    out = {}
    t = 0.0
    for key, gap in GAPS.items():
        t += gap
        ln = tj["lines"][key]
        out[key] = dict(start=round(t, 3), dur=ln["dur"], end=round(t + ln["dur"], 3),
                        words=ln["words"], text=ln["text"])
        t += ln["dur"]
    return out


VO = _load_vo()
VO_START = {k: v["start"] for k, v in VO.items()}


def wt(key: str, word: str, occurrence: int = 0) -> float:
    """Absolute time of a spoken word (case-insensitive, punctuation-stripped)."""
    target = re.sub(r"[^a-z0-9]", "", word.lower())
    n = 0
    for w in VO[key]["words"]:
        if re.sub(r"[^a-z0-9]", "", w["w"].lower()) == target:
            if n == occurrence:
                return VO[key]["start"] + w["start"]
            n += 1
    raise KeyError(f"{key}:{word}")


# ------------------------------------------------------------------ visual segments
# (start, end, kind, name, kwargs)
#   kind "3d":  name = shot, kwargs: f0 (first frame, 1-based), f1 (last frame), zoom (list of (t,y,x) or None)
#   kind "real": name = clip stem, kwargs: src (start second in clip), cx (0..1 horizontal crop centre)
SEGMENTS = [
    (0.0, 7.0, "3d", "flask", dict(f0=1, f1=210)),
    (7.0, 10.5, "real", "volvox_klepnev3", dict(src=6.0, cx=0.55)),
    (10.5, 13.5, "real", "green_bubbly_liquid", dict(src=2.0, cx=0.50)),
    (13.5, 15.0, "real", "colonial_algae_klepnev", dict(src=7.0, cx=0.52)),
    (15.0, 23.0, "3d", "colony", dict(f0=1, f1=240)),
    (23.0, 30.9, "real", "refinery_plant_night", dict(src=0.6, cx=0.50)),
    (30.9, 35.0, "real", "scientist_microscope", dict(src=2.0, cx=0.58)),
    (35.0, 39.5, "real", "power_plant_smoke", dict(src=3.0, cx=0.50)),
    (39.5, 43.0, "real", "industrial_towers_steam", dict(src=4.0, cx=0.52)),
    (43.0, 46.0, "real", "pond_reflection", dict(src=2.0, cx=0.50)),
    (46.0, 48.0, "real", "water_drops_pond", dict(src=1.0, cx=0.50)),
    (48.0, 54.0, "3d", "raceway", dict(f0=1, f1=180)),
    (54.0, 65.5, "3d", "colony", dict(f0=241, f1=585)),
    (65.5, 69.5, "real", "colonial_algae_klepnev", dict(src=12.0, cx=0.50)),
    (69.5, 73.5, "real", "desmid_klepnev", dict(src=6.0, cx=0.50)),
    (73.5, 77.5, "real", "closterium_parvulum", dict(src=6.0, cx=0.50)),
    (77.5, 83.5, "real", "oscillatoria_gleocapsa", dict(src=2.0, cx=0.50)),
    (83.5, 85.5, "real", "spirulina_farm", dict(src=33.0, cx=0.50)),
    (85.5, 99.5, "3d", "pbr", dict(f0=1, f1=420)),
    (99.5, 101.3, "real", "lab_mixing_liquids", dict(src=3.0, cx=0.45)),
    (101.3, 108.0, "3d", "refinery", dict(f0=1, f1=200)),
    (108.0, 110.5, "real", "industrial_towers_steam", dict(src=12.0, cx=0.48)),
    (110.5, 118.5, "3d", "fuel", dict(f0=1, f1=240)),
    (118.5, 121.5, "real", "refinery_plant_night", dict(src=8.0, cx=0.50)),
    (121.5, 124.5, "real", "power_plant_smoke", dict(src=12.0, cx=0.50)),
    (124.5, 128.3, "real", "lab_mixing_liquids", dict(src=7.0, cx=0.50)),
    (128.3, 132.0, "real", "oooze_bioreactor", dict(src=10.0, cx=0.50)),
    (132.0, 136.0, "real", "spirulina_farm", dict(src=30.0, cx=0.50)),
    (136.0, 140.5, "real", "industrial_towers_steam", dict(src=16.0, cx=0.50)),
    (140.5, 145.6, "3d", "refinery", dict(f0=1, f1=153)),
    (145.6, 152.0, "real", "scientist_microscope", dict(src=8.0, cx=0.55)),
    (152.0, 158.0, "3d", "flask", dict(f0=30, f1=209)),
    (158.0, 162.0, "3d", "colony", dict(f0=241, f1=360)),
    (162.0, 167.0, "3d", "colony", dict(f0=360, f1=360, hold=True)),
]

# section cuts for the light flash on transitions
CUTS = [7.0, 15.0, 23.0, 30.9, 43.0, 48.0, 54.0, 65.5, 83.5, 85.5, 99.5, 101.3, 108.0,
        110.5, 118.5, 121.5, 128.3, 132.0, 140.5, 145.6, 152.0, 158.0, 162.0]

# chapters: (start, end, label)
CHAPTERS = [
    (7.0, 23.0, "01 · THE ORGANISM"),
    (23.0, 43.0, "02 · HISTORY"),
    (43.0, 54.0, "03 · HABITAT"),
    (54.0, 83.5, "04 · BIOLOGY"),
    (83.5, 121.5, "05 · REFINEMENT"),
    (121.5, 152.0, "06 · OUTLOOK"),
]

# ------------------------------------------------------------------ overlay events
# kinds:
#  title  : big two-line title card with pill
#  big    : big Anton words (list of (text, color, size)) centred, reveal at t
#  pill   : rounded pill label at (x, y, anchor) with text, colour
#  chips  : list of pills that appear at given times
#  stats  : three stat tiles
#  steps  : numbered steps
#  endcard: logo + CTA + credits
#  note   : small note at bottom
EVENTS = [
    # ---------------- hook headline (first 3 s, before the title card)
    dict(t0=0.30, t1=2.80, kind="big", lines=[("THIS GREEN POND SCUM", "cream", 86), ("MAKES CRUDE OIL", "gold", 128)], sub=None),
    # ---------------- hook title
    dict(t0=2.85, t1=6.9, kind="title", l1="BOTRYOCOCCUS", l2="BRAUNII", pill="THE ALGA THAT MAKES OIL",
         sub="ORR BIOLOGICALS · A MICROALGAE STORY"),
    # ---------------- what
    dict(t0=wt("what2", "thirty") - 0.15, t1=wt("what3", "That") - 0.35, kind="big",
         lines=[("30–40%", "lime", 200), ("OIL BY DRY WEIGHT", "cream", 74)],
         pill="UP TO 75% REPORTED IN LAB", sub="typical range 30–40% of dry mass · reviews up to 75%"),
    dict(t0=wt("what3", "long-chain") - 0.15, t1=23.0 - 1.35, kind="big",
         lines=[("LONG-CHAIN", "cream", 104), ("LIQUID HYDROCARBONS", "cream", 64), ("BOTRYOCOCCENES", "gold", 136)],
         sub=None),
    # ---------------- history
    dict(t0=20.35, t1=23.05, kind="big", lines=[("1849", "cream", 260), ("NAMED BY KÜTZING", "lime", 66)], sub=None),
    dict(t0=wt("hist2", "Estonia's") - 0.1, t1=30.85, kind="chips",
         chips=[(wt("hist2", "Fossil") + 0.0, "KUKERSITE · ESTONIA · ~460 Myr", "lime"),
                (wt("hist2", "and") + 0.05, "COORONGITE · AUSTRALIA", "gold")],
         sub="fossil algal oil shales"),
    dict(t0=wt("hist3", "the") - 0.25, t1=wt("hist3", "Japan") - 0.15, kind="chips",
         chips=[(wt("hist3", "the") - 0.15, "U.S. AQUATIC SPECIES PROGRAM · 1978–1996", "lime"),
                (wt("hist3", "studied") - 0.1, "18 YEARS OF RESEARCH", "cream")],
         heading="AFTER THE 1970s OIL SHOCKS"),
    dict(t0=wt("hist3", "Japan") - 0.15, t1=39.55, kind="chips",
         chips=[(wt("hist3", "Japan") - 0.1, "JAPAN KEPT THE RESEARCH GOING", "gold")],
         heading="ALGAL FUEL NEVER WENT AWAY"),
    dict(t0=39.65, t1=43.0 - 0.05, kind="big", lines=[("THE OIL WAS REAL.", "cream", 96), ("THE ECONOMICS WERE NOT.", "gold", 96)], sub=None),
    # ---------------- habitat
    dict(t0=43.1, t1=wt("hab1", "worldwide") + 0.92, kind="big", lines=[("FRESH & BRACKISH", "cream", 104), ("PONDS AND LAKES", "lime", 104)],
         sub="cosmopolitan · blooms in nutrient-rich water"),
    dict(t0=wt("hab2", "One") - 0.35, t1=wt("hab2", "Fast") - 0.10, kind="big",
         lines=[("SLOW GROWTH", "gold", 170), ("ONE DIVISION: 3 DAYS OR MORE", "cream", 64)], sub=None),
    dict(t0=wt("hab2", "Fast") - 0.05, t1=54.0 - 0.1, kind="big", lines=[("FAST ALGAE", "cream", 116), ("USUALLY WIN", "lime", 116)], sub=None),
    # ---------------- biology callouts over the 3D colony
    dict(t0=54.25, t1=65.35, kind="callout", x=70, y=360, side="left", text="COLONY · ~100–500 µm", sub="grape-like cluster", accent="lime"),
    dict(t0=wt("bio1", "clear") - 0.1, t1=65.35, kind="callout", x=1010, y=560, side="right", text="OILY MATRIX", sub="clear lipid biofilm", accent="gold"),
    dict(t0=wt("bio1", "Green") - 0.15, t1=65.35, kind="callout", x=70, y=690, side="left", text="CELLS · 6–14 µm", sub="green cells at the rim", accent="lime"),
    dict(t0=wt("bio2", "Liquid") - 0.1, t1=65.35, kind="callout", x=1010, y=870, side="right", text="HYDROCARBONS OUTSIDE THE CELL", sub="oil collects in the matrix", accent="gold"),
    dict(t0=wt("bio3", "Type") - 0.05, t1=wt("bio3", "Type", 1) - 0.15, kind="type", tag="TYPE A", big="C23–C31", desc="odd-chain alkadienes & alkatrienes", accent="lime"),
    dict(t0=wt("bio3", "Type", 1) - 0.05, t1=wt("bio3", "Type", 2) - 0.15, kind="type", tag="TYPE B", big="C30–C37", desc="botryococcenes · cracked into fuel", accent="gold"),
    dict(t0=wt("bio3", "Type", 2) - 0.05, t1=wt("bio4", "Some") - 0.05, kind="type", tag="TYPE L", big="C40", desc="lycopadiene · a tetraterpene", accent="lime"),
    dict(t0=wt("bio4", "Some") - 0.05, t1=83.45, kind="big",
         lines=[("THREE TYPES: A · B · L", "cream", 92), ("PROPOSED AS 3 SEPARATE SPECIES", "lime", 62)], sub="genomics proposal, 2024", small=True),
    # ---------------- refinement
    dict(t0=wt("ref1", "Growing") - 0.05, t1=85.45, kind="big", lines=[("GROW IT.", "cream", 150), ("THEN GET THE OIL OUT.", "gold", 84)], sub=None),
    dict(t0=85.65, t1=wt("ref3", "Harvest") - 0.2, kind="big", lines=[("PHOTOBIOREACTOR", "cream", 112), ("PUMPS KEEP THE CULTURE MOVING", "lime", 60)], sub=None),
    dict(t0=wt("ref3", "Harvest") - 0.1, t1=101.25, kind="steps",
         steps=[(wt("ref3", "Harvest") - 0.05, "01", "CONCENTRATE", "cells"),
                (wt("ref3", "removing") - 0.2, "02", "DEWATER", "water"),
                (wt("ref3", "extracting") - 0.2, "03", "EXTRACT", "oil")],
         pill_at=(wt("ref3", "solvents") - 0.1, "SOLVENTS · PRESSURE · ELECTRIC PULSES")),
    dict(t0=101.45, t1=wt("ref5", "In") - 0.05, kind="big", lines=[("HYDROCRACKING", "cream", 128), ("HYDROGEN + CATALYST", "lime", 70)], sub=None),
    dict(t0=wt("ref5", "In") - 0.05, t1=121.35, kind="stats",
         tiles=[(wt("ref5", "sixty-seven") - 0.1, "67%", "GASOLINE", "lime"),
                (wt("ref5", "fifteen") - 0.1, "15%", "JET FUEL", "gold"),
                (wt("ref5", "fifteen", 1) - 0.1, "15%", "DIESEL", "cream")],
         source="Hillen et al. 1982 — hydrocracked oil from a natural bloom"),
    dict(t0=wt("ref6", "The") - 0.05, t1=121.35, kind="big", lines=[("SCALE", "gold", 220), ("SLOW GROWTH · COSTLY HARVEST", "cream", 64)], sub="productivity stays low"),
    # ---------------- outlook
    dict(t0=121.6, t1=wt("app2", "But") - 0.1, kind="big", lines=[("SO WHERE DOES IT STAND?", "cream", 100), ("RENEWABLE FUELS · SPECIALTY CHEMICALS", "lime", 58)], sub="potential products"),
    dict(t0=wt("app2", "But") - 0.05, t1=wt("app3", "Algal") - 0.1, kind="chips",
         chips=[(wt("app2", "But"), "CONTAMINATION IS COMMON", "gold"), (wt("app2", "harvesting") - 0.1, "HARVEST COSTS MORE THAN PETROLEUM", "cream")],
         heading="BUT:"),
    dict(t0=wt("app3", "Algal") - 0.05, t1=wt("app4", "In") - 0.1, kind="price", big="$59–186", label="PER BARREL · ALGAL OIL ESTIMATE", sub="vs under $20 for crude petroleum (1995)", accent="gold"),
    dict(t0=wt("app4", "In") - 0.05, t1=wt("app5", "Botryococcus") - 0.1, kind="big",
         lines=[("2022", "gold", 210), ("EXXONMOBIL ENDED ALGAE FUEL FUNDING", "cream", 70)], sub=None),
    dict(t0=wt("app5", "Botryococcus") - 0.05, t1=152.0 - 0.05, kind="big",
         lines=[("A RESEARCH ORGANISM", "cream", 100), ("NOT YET A COMMERCIAL FUEL CROP", "gold", 72)], sub=None),
    # ---------------- ending
    dict(t0=wt("end", "Botryococcus") - 0.1, t1=wt("end", "Follow") - 0.2, kind="big",
         lines=[("BOTRYOCOCCUS BRAUNII", "cream", 112), ("A MICROALGA THAT MAKES OIL", "lime", 66)], sub=None),
    dict(t0=wt("end", "Follow") - 0.1, t1=161.85, kind="big",
         lines=[("FOLLOW", "cream", 150), ("ORR BIOLOGICALS", "lime", 120)], pill="ORRBICLOGICALS.COM".replace("BICL", "BIO"),
         sub="more real microalgae science"),
    dict(t0=162.0, t1=167.0, kind="endcard"),
]

# notes (small persistent source / credit lines)
NOTES = [
    (20.35, 22.95, "Botryococcus braunii Kützing, 1849"),
    (wt("hist2", "Fossil"), 30.85, "kukersite is fossil algal rock — modern work credits Gloeocapsomorpha prisca · torbanite & coorongite are the closer analogues"),
    (wt("bio3", "Type"), 83.45, "real microscope clips show other green microalgae (Volvox, desmids, Oscillatoria) — not Botryococcus"),
    (wt("ref5", "In"), 121.3, "measured on a natural bloom oil · percentages are fractions of the distillate"),
    (wt("app3", "Algal"), wt("app4", "In") - 0.1, "U.S. Aquatic Species Program estimate, 1995"),
    (wt("app5", "Botryococcus"), 151.9, "strains A, B and L are now proposed as three species (2024 genomics)"),
]

# REAL-footage credit strip (tiny, appears briefly on the first footage shot of each block)
CREDIT_STRIPS = [
    (7.05, 10.4, "REAL FOOTAGE · Alexander Klepnev · CC BY 4.0"),
    (10.55, 13.4, "REAL FOOTAGE · Mixkit Free License"),
    (23.05, 30.8, "REAL FOOTAGE · Mixkit Free License"),
    (30.95, 34.9, "REAL FOOTAGE · Mixkit Free License"),
    (43.05, 45.9, "REAL FOOTAGE · Mixkit Free License"),
    (65.55, 69.4, "REAL FOOTAGE · Alexander Klepnev · CC BY 4.0"),
    (69.55, 73.4, "REAL FOOTAGE · Alexander Klepnev · CC BY 4.0"),
    (73.55, 77.4, "REAL FOOTAGE · Anatoly Mikhaltsov · CC BY 4.0"),
    (77.55, 83.4, "REAL FOOTAGE · BCC Bioscience Image Library · CC0"),
    (83.55, 85.45, "REAL FOOTAGE · AADN Com · CC BY 3.0"),
    (128.35, 132.0, "REAL FOOTAGE · Studio Theresa Schubert · CC BY 3.0"),
]


# ------------------------------------------------------------------ caption cues
def caption_cues(max_words=4, max_dur=1.9):
    cues = []
    for key, ln in VO.items():
        words = ln["words"]
        cur = []
        for w in words:
            if cur and (len(cur) >= max_words or (w["end"] - cur[0]["start"]) > max_dur):
                cues.append(dict(key=key, start=ln["start"] + cur[0]["start"], end=ln["start"] + w["start"],
                                 text=" ".join(x["w"] for x in cur), words=cur, base=ln["start"]))
                cur = []
            cur.append(w)
        if cur:
            cues.append(dict(key=key, start=ln["start"] + cur[0]["start"], end=ln["start"] + cur[-1]["end"] + 0.12,
                             text=" ".join(x["w"] for x in cur), words=cur, base=ln["start"]))
    cues.sort(key=lambda c: c["start"])
    # cap end at next cue start
    for i in range(len(cues) - 1):
        cues[i]["end"] = min(cues[i]["end"], cues[i + 1]["start"] + 0.05)
    return cues


CUES = caption_cues()


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(path):
    out = []
    for i, c in enumerate(CUES, 1):
        txt = c["text"].upper()
        out.append(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{txt}\n")
    Path(path).write_text("\n".join(out), encoding="utf-8")


def segment_at(t):
    for seg in SEGMENTS:
        if seg[0] <= t < seg[1]:
            return seg
    return SEGMENTS[-1]


if __name__ == "__main__":
    write_srt(ROOT / "captions.srt")
    for k, v in VO.items():
        print(f"{k:6s} {v['start']:7.2f} -> {v['end']:7.2f}")
    print("cues:", len(CUES), "frames:", NFRAMES, "dur:", DUR)
