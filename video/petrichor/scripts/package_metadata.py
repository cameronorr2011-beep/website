#!/usr/bin/env python3
"""Write the posting kit (title, description, tags, credits) and copy it next to the final renders.

Run: python3 scripts/package_metadata.py --out final
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

TITLE = "Which Petrichor Hits Hardest? | Calm 3D Rain in 7 Scenes #shorts"
TITLE_SHORT = "Which Petrichor Hits Hardest? | 7 Calm Rain Scenes"

DESCRIPTION = """Which petrichor hits hardest? Seven quiet, hyper-real rain moments, built and rendered in 3D.

01  First rain on hot asphalt
02  Dry soil turning dark
03  Rain on a tin porch roof
04  Forest trail after the storm
05  Rain streaks by a warm lamp
06  Beads on petals and leaves
07  Steam rising in the sun

Comment your number.

A slow, wordless short: no voiceover, no fast cuts, just rain, warm light and the smell after the storm.

Music: "Let Go" by Ark Patrol feat. Veronika Redd — slowed + reverb edit.
Rights note: the music is a third-party commercial recording. All rights remain with the artists and labels. This edit was made for this short at Cameron's request and is not claimed as cleared. Before publishing on YouTube, add the licensed sound from the Shorts music library if it is available in your region, or keep this credit and accept the Content ID claim.

Visuals: original 3D scenes built in Blender 4.5.3 (Cycles) and rendered on a GPU, then edited and graded.
Assets: Poly Haven CC0 textures, HDRIs and models (asphalt_03, worn_asphalt, brown_mud_03, mud_forest, forrest_ground_01, pine_bark, knotted_pine_bark, knitted_fleece, rough_linen, beige_wall_001, rusty_corrugated_iron, weathered_planks, brown_planks_09, dark_wood; kloppenheim_06_puresky, overcast_soil_puresky, qwantani_dusk_2_puresky, misty_pines, rosendal_park_sunset_puresky; Rockingchair_01, Lantern_01, fern_02, dandelion_01, planter_pot_clay, rock_moss_set_01, potted_plant_01, mid_century_lounge_chair, grass_medium_01). Fonts: Archivo, Barlow Condensed, Instrument Serif, IBM Plex Mono (SIL Open Font License).

#petrichor #rain #slowedandreverb #calm #relaxing #rainvibes #cozy #3dart #shorts
"""

TAGS = [
    "petrichor", "petrichor rain", "first rain", "rain on hot asphalt", "rain smell", "rain on tin roof",
    "rain on a tin roof", "rain on window", "rain streaks", "forest trail after rain", "rain on leaves",
    "water beads on petals", "peony rain", "steam rising pavement", "steam after rain", "wet asphalt",
    "calm rain", "relaxing rain", "cozy rain", "slow living", "rain vibes", "slowed and reverb",
    "let go ark patrol", "ark patrol let go slowed", "3d rain animation", "blender cycles", "hyperreal 3d",
    "cinematic rain", "rain ambience", "calm shorts", "which petrichor hits hardest",
]

CREDITS = """# Credits and rights — Petrichor short

**Title:** Which petrichor hits hardest?
**Format:** 9:16 vertical, 35.0 s, 1080×1920 master, 30 fps, no voiceover.

## Music
- **Track:** "Let Go (feat. Veronika Redd)" by Ark Patrol.
- **Edit:** slowed to 0.82× speed (about 18 % slower, roughly 3.4 semitones down), warm hall convolution reverb, 1.1 s fade-in, 2.4 s fade-out, loudness-normalised to about −14 LUFS / −1.5 dBTP, cut to 35.0 s.
- **Source recording:** Internet Archive item `ark-patrol-let-go-feat.-veronika-redd-256k` (public upload of the commercial release).
- **Rights:** third-party commercial recording. Copyright and neighbouring rights remain with Ark Patrol, Veronika Redd, Heroic Music Group and their partners. The edit was made for this short at Cameron's request; it is **not** claimed as cleared. For publishing, the safe route is to add "Let Go" from the YouTube Shorts music library (the official "Let Go (Slowed to perfection)" or licensed sound) if it is available; otherwise keep the credit and expect a Content ID claim.
- **End card credit:** `Music · "Let Go" by Ark Patrol feat. Veronika Redd` / `slowed + reverb edit · all rights remain with the artists and labels`.

## Visuals
- Original 3D scenes modelled, shaded, lit and animated procedurally in Blender 4.5.3 LTS (Cycles, CUDA/OptiX GPU rendering, OpenImageDenoise, AgX Medium High Contrast).
- Rendered on Kaggle GPU or Google Colab GPU (never on Cameron's PC and never CPU 3D-rendered for the final frames).
- Finishing, typography, crossfades, end card and encoding: Python + Pillow + FFmpeg on CPU (no 3D rendering).

## CC0 assets (Poly Haven, CC0 1.0 — no attribution required, credited as good practice)
**Textures (2k):** asphalt_03, worn_asphalt, brown_mud_03, mud_forest, forrest_ground_01, leaves_forest_ground, pine_bark, knotted_pine_bark, knitted_fleece, rough_linen, beige_wall_001, rusty_corrugated_iron, weathered_planks, brown_planks_09, dark_wood, rough_wood.
**HDRIs (2k):** kloppenheim_06_puresky, belfast_sunset_puresky, overcast_soil_puresky, qwantani_dusk_2_puresky, misty_pines, kloofendal_misty_morning_puresky, rosendal_park_sunset_puresky.
**Models:** Rockingchair_01, Lantern_01, fern_02, dandelion_01, planter_pot_clay, rock_moss_set_01, potted_plant_01, book_encyclopedia_set_01, mid_century_lounge_chair, grass_medium_01.

## Fonts (SIL Open Font License 1.1)
Archivo (Bold, SemiBold, Medium), Barlow Condensed (Bold, Medium), Instrument Serif (Regular, Italic), IBM Plex Mono (Medium). Licence files are in `fonts/`.

## Tools
Blender 4.5.3 LTS, Python 3.12, NumPy, SciPy, Pillow, FFmpeg 7.0.2, Kaggle GPU kernels / Google Colab notebook, Poly Haven API.
"""

SCRIPT = """# Petrichor short — shot script and edit map

Total length 35.0 s = 1,050 timeline frames at 30 fps. Seven scenes, 150 timeline frames (5.0 s) each, with 8-frame crossfades.
Each scene is rendered 158 frames (150 + 8 outgoing handle frames); frames 151–158 extend the camera move for the crossfade.

| # | Scene | In | Out | Label (bottom) | Camera | Key content |
|---|-------|----|-----|----------------|--------|-------------|
| 01 | First rain on hot asphalt | 0.00 s | 5.00 s | 01 FIRST RAIN ON HOT ASPHALT | Low wide 32 mm, slow push-in | Sunset-lit wet street, mirror puddles with ripple rings and splash crowns, curb grass, street lamp, distant warm windows, first drops. |
| 02 | Dry soil turning dark | 5.00 s | 10.00 s | 02 DRY SOIL TURNING DARK | Low 40 mm macro-ish push-in | Crumbly wet garden soil, clods and pebbles, seedlings, dandelions, ferns, clay pot, raised-bed planks, rain and puddles. |
| 03 | Rain on a tin porch roof | 10.00 s | 15.00 s | 03 RAIN ON A TIN PORCH ROOF | 34 mm slow push through the porch | Rocking chair with rust wool throw, side table, lit lantern, steaming mug, rain curtain beyond the porch, drips from the roof edge, tin roof overhead. |
| 04 | Forest trail after the storm | 15.00 s | 20.00 s | 04 FOREST TRAIL AFTER THE STORM | 30 mm glide forward along the trail | Misty pine trunks, ferns, mossy rocks, wet path with puddles, golden sun shafts and light rain. |
| 05 | Rain streaks by a warm lamp | 20.00 s | 25.00 s | 05 RAIN STREAKS BY A WARM LAMP | 38 mm slow dolly toward the window | Beads and running drops on glass, brass lamp with warm shade on a wooden table, books, steaming tea, armchair with throw, blue dusk garden and rain outside. |
| 06 | Beads on petals and leaves | 25.00 s | 30.00 s | 06 BEADS ON PETALS AND LEAVES | 55 mm macro push-in | Layered rose and peach peonies with cupped ruffled petals, beads on petals and rose leaves, wet dark table with puddle film, warm bokeh. |
| 07 | Steam rising in the sun | 30.00 s | 35.00 s | 07 STEAM RISING IN THE SUN | 32 mm low push-in | Golden sunlit wet lot, last drops and ripples, wooden bench, trees, steam plumes rising and drifting through warm haze. |

## Typography
- **Top question (persistent):** "Which petrichor / hits hardest?" — Archivo Bold, white fill, black stroke, soft shadow. Word-by-word reveal at 0.35 s, 0.78 s, 1.21 s, 1.64 s (0.42 s each).
- **Scene label (bottom, above Shorts UI):** number in warm gold + uppercase label in Barlow Condensed Bold, white with black outline; fades/slides in at local frames 12–24, out at 136–148; hidden while the end card is shown.
- **End card (31.4 s → fade to black at 34.4 s):** dark blurred glass panel, "YOUR TURN", "Comment your number." in Instrument Serif, numbered list 01–07, divider, music credit lines; scene label hidden.

## Audio
- "Let Go (feat. Veronika Redd)" by Ark Patrol — 0.82× slowed + warm hall reverb edit, 35.0 s, −14 LUFS.
- Fades in over 1.1 s, fades out over the last 2.4 s; no voiceover.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "final"))
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    (out / "title.txt").write_text(TITLE + "\n")
    (out / "title_short.txt").write_text(TITLE_SHORT + "\n")
    (out / "description.txt").write_text(DESCRIPTION)
    (out / "tags.txt").write_text("\n".join(TAGS) + "\n")
    (out / "tags.json").write_text(json.dumps(TAGS, indent=2))
    (out / "credits.md").write_text(CREDITS)
    (out / "script.md").write_text(SCRIPT)
    meta = {"title": TITLE, "title_short": TITLE_SHORT, "description": DESCRIPTION, "tags": TAGS,
            "music": "Let Go (feat. Veronika Redd) - Ark Patrol - slowed + reverb edit (rights not cleared; credit as required)",
            "format": "9:16, 1080x1920, 30 fps, 35.0 s"}
    (out / "metadata.json").write_text(json.dumps(meta, indent=2))
    print("posting kit written to", out)


if __name__ == "__main__":
    main()
