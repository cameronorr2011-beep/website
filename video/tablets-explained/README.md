# Tablets, Explained

A 9:16 vertical explainer for Cameron Orr (@OrrBiologicals): the 10 best tablets you can buy right now, ranked from budget to premium, with a real price, screen, chip, battery, weight and "best for" card for each pick, and a 5-point checklist on how to choose. Every price and spec was checked on **December 29, 2026** at official US stores, and the film says so on screen.

## Final video

- **File:** `tablets-explained.mp4`
- **Format:** 1080 × 1920, 30 fps, H.264 High + AAC stereo 48 kHz, about 2 min 53 s (under 3 minutes)
- **Size and bitrate:** 20.6 MB, 0.95 Mbps (2 min 53.2 s = 173.20 s), 5196 frames, yuv420p
- **Verified:** `ffprobe` OK; full decode with `ffmpeg -v error -i tablets-explained.mp4 -f null -` produced no errors; loudness measured on the final MP4 with `ebur128`
- **Loudness:** −14.0 LUFS integrated, peak −0.9 dBFS in the final MP4 (FFmpeg `loudnorm`, same target as the bed film)
- **Cover:** `cover.jpg` (title card frame from the final MP4)
- **Contact sheet:** `contact-sheet.jpg` (19 frames from the final MP4)
- **Captions:** `captions.srt` (85 cues)
- **Script:** `script.md`
- **Sources, prices, specs, image and music credits:** `sources.md`
- **SHA-256:** `a067cb99e64d6e522de4346a69314b68cd6727ca897c6779650106aa7984aa0d` (20,580,471 bytes)

## How to download the video

1. **Direct link (easiest):** [github.com/cameronorr2011-beep/website/raw/refs/heads/main/video/tablets-explained/tablets-explained.mp4](https://github.com/cameronorr2011-beep/website/raw/refs/heads/main/video/tablets-explained/tablets-explained.mp4). On a phone, press and hold the link and pick **Download linked file** or **Save link as**. The mirror `https://raw.githubusercontent.com/cameronorr2011-beep/website/main/video/tablets-explained/tablets-explained.mp4` serves the same bytes.
2. **From the repo page (desktop):** open the file on GitHub and click the **download** icon (tooltip "Download raw file") at the top right of the file box.
3. **In the Freebuff chat (this chat session only):** the film page in the Browser panel plays the MP4 and has a **Download MP4** button. That preview server runs in this chat's cloud machine, so it is not permanent; the raw link and the repo file always work.

GitHub shows "Sorry about that, but we can't show files that are this big right now" on the file page because the MP4 is 20.6 MB, over GitHub's 10 MB limit for inline preview. This is only the inline preview: the file is in the repo, and the download icon and the direct links above save the full 20.6 MB file. The GitHub mobile app shows the same size message and has no obvious download button, so on a phone use the raw link in item 1 with press-and-hold. The earlier films (`what-bed-are-you-sleeping-in.mp4`, `gwarden-ai-workspace-9x16-review.mp4`) are 16–18 MB and show the same message on GitHub.

## The 10 picks (ranked, countdown 10 → 1)

| # | Tier | Tablet | Price (Dec 29, 2026) | Best for |
| ---: | --- | --- | --- | --- |
| 10 | Budget | Amazon Fire HD 10 | $154.99 | Streaming and reading |
| 9 | Budget | Samsung Galaxy Tab A11+ | $199.99 | Big-screen Android |
| 8 | Budget | Samsung Galaxy Tab S10 FE | $349.99 | Notes with the included S Pen |
| 7 | Budget+ | Apple iPad 11-inch (A16) | $449 | Best-value iPad |
| 6 | Mid-range | Lenovo Legion Tab Gen 5 | $699.99 | Gaming (165 Hz, Snapdragon 8 Elite Gen 5) |
| 5 | Mid-range | Apple iPad mini (A20 Pro) | $699 | Small and light, travel |
| 4 | Mid-range | Samsung Galaxy Tab S11 | $699.99 | Android flagship |
| 3 | Mid-range | Apple iPad Air 11-inch (M4) | $749 | Most people |
| 2 | Premium | Microsoft Surface Pro 13-inch (12th Ed) | $1,199.99 | Windows 2-in-1 |
| 1 | Premium | Apple iPad Pro 13-inch (M5) | $1,399 | Best overall (tandem OLED) |

Full specs and sources: `sources.md`.

## What is in the edit

- Hook: "10 tablets. 1 question." over a fan of the 10 real product renders.
- "Which one should you buy right now?" over a Pexels tech b-roll frame, with a price ticker.
- Date stamp card: "Every price checked — Dec 29, 2026 — official US stores" with the five stores.
- Price-spectrum diagram: all 10 picks placed on a $155 → $1,399 axis with budget / mid-range / premium zones.
- Title card: "Tablets, Explained — prices checked Dec 29, 2026".
- 10 product cards, one idea at a time: number + tier tag, big name, real official product render on a lit stage with a counting price badge, 2 × 2 spec tiles (screen, chip, battery, weight), a "best for" strip, an animated demo panel, and word-by-word karaoke captions.
- Moving demos: price ladder (all 10 prices), 11" vs 8.5" screen outline + 90 Hz sweep, S Pen writing a tick, A16 and M4 core dots, 165 Hz frame-rate lanes, weight bar vs the heaviest pick, 60 vs 120 Hz race, tablet ↔ laptop mode flip, tandem OLED pixel grid.
- Screen switches: back-view/second-view image wipes on the Tab S10 FE, Legion Tab, Surface Pro and iPad Pro cards.
- Checklist card: 5 points appear with ticks as the voice says them, plus a Kaggle data callout (3 in 4 listed screens reach 120 Hz) and a closing banner "Pick the cheapest one that fits your list."
- Outro: date stamp again, "Which tablet would you pick?", top-3 recap, comment and follow prompts, @OrrBiologicals.
- Audio: one voice (free Edge neural voice), one music bed ("Carefree" by Kevin MacLeod, incompetech, CC BY 4.0), and Freesound CC0 sound effects (whooshes, impacts, clicks, data whoosh), ducked under speech, mixed to −14 LUFS.

## Folder map

```text
video/tablets-explained/
  tablets-explained.mp4     final film (1080x1920, 30 fps, H.264 + AAC)
  cover.jpg                 cover frame from the final MP4
  contact-sheet.jpg         19-frame contact sheet from the final MP4
  script.md                 full script with timings, card data and sources
  sources.md                every price/spec source link + date, image URLs, Kaggle, credits
  captions.srt              SRT captions
  README.md                 this file
  source/
    render.py               Pillow + NumPy frame renderer, pipes frames into FFmpeg
    audio.py                timeline, music bed, SFX placement, ducking, loudnorm to -14 LUFS
    tts.py                  free Edge neural voice + word timings for every section
    tts_one.py              one-section retry helper (same voice)
    make_deliverables.py    SRT, cover, contact sheet, script.md
    narration/*.txt         voiceover text per section
    audio/*.mp3, *-words.json  voice takes and word timings (mix.wav is rebuilt by audio.py and is not committed)
    data/tablets.json       all 10 cards: price, specs, image, demo, source link
    data/timeline.json      section + word timings and animation cues
    data/kaggle-stats.json  stats computed from the Kaggle dataset
    kaggle/tablet_cleaned_2024.csv  Kaggle dataset copy (CC0)
    images/                 official product renders + Pexels b-roll stills
    fonts/                  Anton + Barlow Condensed (SIL OFL, licences included)
    qa/                     render log and QA stills
```

## Rebuild from this folder

Needs Python 3.12+, Pillow, NumPy, `edge-tts`, FFmpeg, and the asset library downloaded to `.assets/` in the repo root (see `tools/asset-library/`).

```bash
# 0. Asset library (full tier 3: 237 files, 4.47 GB; the repo's download.ps1 is for Windows)
node tools/asset-library/download-linux.mjs --tier 3 --dest .assets

# 1. Voice + word timings (needs internet; edge-tts is free)
cd video/tablets-explained
python3 source/tts.py            # or: python3 source/tts_one.py 11-checklist

# 2. Timeline, music bed, SFX, mix, loudness normalise to -14 LUFS
python3 source/audio.py

# 3. Render the film (about 4 minutes on 4 CPU cores)
python3 source/render.py --render --crf 20 --preset fast

# 4. SRT, cover, contact sheet, script.md
python3 source/make_deliverables.py

# 5. Check
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of default=nw=1 tablets-explained.mp4
ffmpeg -v error -i tablets-explained.mp4 -f null -
ffmpeg -hide_banner -i tablets-explained.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"
```

Quick preview stills without a full render: `python3 source/render.py --stills "2.3,16.0,19.0,131.0,168.0"` (writes to `source/qa/`).

## Credits and licences

- **Product images:** all 10 picks use the makers' own official product renders (Apple, Samsung, Lenovo PSREF PDF, Microsoft, Amazon). No image is drawn or faked. Links in `sources.md`.
- **Music (credit required, CC BY 4.0):** "Carefree" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0. Add this line to the YouTube description.
- **Sound effects:** Freesound CC0 files from the asset library (no credit required).
- **B-roll stills:** extracted from Pexels clips in the asset library (Pexels License).
- **Background texture:** Poly Haven `metal_plate` PBR diffuse map (CC0).
- **Kaggle dataset:** siddiquifaiznaeem/tablet-dataset-2024 (CC0).
- **Voice:** Edge neural voice (`en-US-AndrewNeural`, +30% rate) through `edge-tts`. Check the voice provider's terms before commercial use, same note as the bed film.
- **Fonts:** Anton and Barlow Condensed (SIL OFL; licence files in `source/fonts/`).
- **Running order:** `audio.py` uses the section order in its `ORDER` list (intro → cards 10..1 → checklist → outro), not alphabetical filenames.

## Delivery notes

- Committed to `main` in `cameronorr2011-beep/website` under `video/tablets-explained/`, including the MP4. Not uploaded to YouTube. No website or store code changed.
- `video/laptops-explained/` is not in this repo snapshot; the house style was matched to `videos/what-bed-are-you-sleeping-in/` and the brief. See `sources.md`.
- Rendered on CPU in this cloud machine (no GPU needed, no Blender). A GPU would only speed up re-encodes.
