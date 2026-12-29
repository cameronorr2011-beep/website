# Freebuff — "Buffy doesn't sleep" (9:16 advert)

A 63-second premium vertical advert for Freebuff, with an original piano-and-strings score, real Freebuff product UI, and four photoreal 3D hero shots rendered with Cycles (Blender 4.5.3, 48 samples).

![cover](cover.jpg)

## Deliverables

| File | What it is |
| --- | --- |
| [`freebuff-9x16.mp4`](freebuff-9x16.mp4) | **Final film.** 1080×1920 (9:16), 30 fps, 63.40 s, H.264 High yuv420p CRF 24 (8.6 Mbps), 68.5 MB, AAC 320 kbps 48 kHz, −14.0 LUFS, true peak −0.8 dBTP, +faststart |
| [`freebuff-9x16-review.mp4`](freebuff-9x16-review.mp4) | Lighter review copy, 720×1280 CRF 25 (1.2 Mbps), 9.7 MB, AAC 166 kbps |
| [`cover.jpg`](cover.jpg) | 1080×1920 cover frame (41.0 s, "HANDLED. / BY BUFFY") |
| [`captions.srt`](captions.srt) | 38 word-timed caption cues (also burnt in as kinetic captions) |
| [`script.md`](script.md) | Full script, timeline, shot list, 3D render notes, approvals list |
| [`sources.md`](sources.md) | Every asset, licence, author and claim source |
| `audio/mix.wav`, `audio/music.wav` | Final mix (−14 LUFS) and original score |
| `audio/kokoro/am_michael/*.wav` | 14 Kokoro voice lines |
| `shots/ui/`, `shots/track/`, `shots/qa/` | Real freebuff.com captures, screen-tracking data, QA contact sheets (`encode_report.json`, contact sheets) |
| `assets/` | Freebuff wordmark PNGs (white/ink/green/deep/lime/cream/gold) |
| `scripts/` | All source: 3D scene, score, mix, 2D compositor, timing, assembly, Kaggle staging |

Kept local, not committed (regenerate with the commands below): `audio/stems/`, `fonts/` (file list and sources under Reproduce), `shots/raw/`, `shots/probe/`, `shots/plates_dev/`, debug stills.

## Specs

- Video: 1080×1920, 30 fps, 1902 frames, 63.40 s, yuv420p, BT.709, H.264 High@4.2, CRF 24 (8.6 Mbps), keyframe every 60 frames. CRF is chosen so the master stays under GitHub's 100 MB file limit (`assemble.py --max-mb`, default 95).
- Audio: AAC-LC 320 kbps, 48 kHz stereo. −14.0 LUFS integrated, LRA 7.1 LU, true peak −1.4 dBFS in the WAV mix and −0.8 dBTP after AAC encoding (the mux applies a look-ahead limiter at −1.9 dBFS).
- Voice: Kokoro-82M `am_michael` (Apache-2.0), speed 0.95, 38.8 s of speech in 14 lines.
- Music: original, 96 BPM, A minor → C major, drop at 36.60 s, final resolve at 56.60 s (synthesised in `scripts/score.py`).
- 3D: Blender 4.5.3 Cycles, 48 samples + OpenImageDenoise (albedo + normal), 1080×1920 hero plates: night frame 1, dawn frame 1, buffy frame 1, logo frame 54 (CPU, 6.8–13 min per frame; `freebuff_scene.py --mode frames --frames N:N`). Camera moves are smooth 2D pushes, pans and hit-shakes in `plate()`; `plate_xf()` moves the tracked screen quads by the same crop, so the UI stays pixel-locked to the laptop and phone screens. The 615-frame GPU camera-move sequences (night 126, dawn 225, buffy 156, logo 108) are staged for Kaggle T4 ×2 (`build_kaggle_kernel.py frames`); the kernel stayed QUEUED in Kaggle's saturated free-GPU queue, so this cut uses the hero plates (see `script.md` §6).

## How it was made (pipeline)

```
scripts/lines.py ──► tts_kokoro.py ──► audio/kokoro/am_michael/*.wav ──► voice_timing.py ──► audio/vo_timing.json
                                                                                                   │
scripts/freebuff_scene.py ──► Blender Cycles (48 spp) ──► plates/{night,dawn,buffy,logo}/0001.jpg   (optional: build_kaggle_kernel.py ──► Kaggle T4 ×2 ──► out/{shot}/####.jpg)
        │                                   │                                              │
        └─ --mode track ──► shots/track/*_track.json ───────────────────────────────┐       │
                                                                                    ▼       ▼
scripts/score.py ──► audio/music.wav ──► mix.py ──► audio/mix.wav          scripts/render.py (timeline.py + gfx.py + film_common.py + scenes_part1/2.py)
                                                        │                                   │
                                                        └──────────────► scripts/assemble.py ◄┘ (ffmpeg libx264 + aac, review copy, cover)
```

### Timings

| Stage | Time (4 vCPU) |
| --- | --- |
| Kokoro VO (14 lines) | ~70 s |
| `score.py` | ~65 s |
| `mix.py` | ~8 s |
| 2D render (1902 frames, 4 workers) | ~2.7 min |
| 3D hero plates (4 frames, 48 samples, CPU) | ~23 min wall / 36.1 CPU-min (night 13.2 + dawn 13.7 ran in parallel, then buffy 6.8, logo 2.4) |
| Encode full (CRF 24) + review + cover | ~4.5 min |

### Reproduce

Local tools live outside the repo (they are not committed): Python venv at `/tmp/fbvenv` (pillow, numpy, scipy, soundfile, pyloudnorm, faster-whisper, kokoro-onnx, kaggle, nbformat, playwright), Blender 4.5.3 at `/tmp/blender`, FFmpeg 7.0.2 at `/opt/freebuff/ffmpeg/bin`, the CC0 asset library at `.assets/` (git-ignored), and the voice model at `/tmp/kokoro`.

Fonts are not committed either: put them in `video/freebuff/fonts/` with the file names in `gfx.FONT_FILES`:

| File(s) | Font | Where to get it |
| --- | --- | --- |
| `Anton-Regular.ttf` | Anton | [Google Fonts](https://fonts.google.com/specimen/Anton), SIL OFL 1.1 |
| `BarlowCondensed-Bold.ttf`, `-Black.ttf`, `-Medium.ttf` | Barlow Condensed | [Google Fonts](https://fonts.google.com/specimen/Barlow+Condensed), SIL OFL 1.1 |
| `GoogleSansFlex-Bold.ttf`, `-SemiBold.ttf`, `-Medium.ttf` | Google Sans Flex | `google_sans_flex_latin_normal` woff2 from freebuff.com, converted to TTF and instanced with fontTools; needs a licence for paid media (see `script.md` §7) |
| `FreebuffSansSoft-Bold.ttf`, `-SemiBold.ttf` | Freebuff Sans Soft | `freebuff_sans_soft_latin` woff2 from freebuff.com, converted to TTF and instanced with fontTools; needs a licence for paid media (see `script.md` §7) |

`render.py` fails on a missing font file; everything else (voice, score, mix, 3D plates) works with the tools listed above.

```bash
# 1. voice + timings + captions
/tmp/fbvenv/bin/python video/freebuff/scripts/tts_kokoro.py
/tmp/fbvenv/bin/python video/freebuff/scripts/voice_timing.py
/tmp/fbvenv/bin/python video/freebuff/scripts/timeline.py          # writes captions.srt

# 2. 3D hero plates (Cycles CPU, ~7–14 min per frame) and screen tracks
BL=/tmp/blender/blender; LD_LIBRARY_PATH=/tmp/apt/root/usr/lib/x86_64-linux-gnu:/tmp/apt/root/lib/x86_64-linux-gnu \
  $BL -b --factory-startup --python video/freebuff/scripts/freebuff_scene.py -- --assets /tmp/fbfilm/dataset/assets \
  --out /tmp/fbfilm/out/frames --mode frames --shots night --frames 1:1 --samples 48 --device cpu      # repeat for dawn, buffy (frame 1)
LD_LIBRARY_PATH=/tmp/apt/root/usr/lib/x86_64-linux-gnu:/tmp/apt/root/lib/x86_64-linux-gnu \
  $BL -b --factory-startup --python video/freebuff/scripts/freebuff_scene.py -- --assets /tmp/fbfilm/dataset/assets \
  --out /tmp/fbfilm/out/frames --mode frames --shots logo --frames 54:54 --samples 48 --device cpu
LD_LIBRARY_PATH=/tmp/apt/root/usr/lib/x86_64-linux-gnu:/tmp/apt/root/lib/x86_64-linux-gnu \
  $BL -b --factory-startup --python video/freebuff/scripts/freebuff_scene.py -- --assets /tmp/fbfilm/dataset/assets \
  --out /tmp/fbfilm/track --mode track --shots night,dawn,buffy                                             # shots/track/*_track.json
# asset folder: run scripts/stage_kaggle.py to build /tmp/fbfilm/dataset/assets from .assets/ + the logo SVG

# 2b. OPTIONAL full camera-move sequences on Kaggle T4 x2 (615 frames, ~3-5 h; the delivered cut does not need them)
/tmp/fbvenv/bin/python video/freebuff/scripts/build_kaggle_kernel.py frames --shots night,dawn,buffy,logo --samples 48 --gpu0 "dawn,logo" --gpu1 "night,buffy"
KAGGLE_API_TOKEN="$KAGGLE" /tmp/fbvenv/bin/kaggle kernels push -p /tmp/fbfilm/kernel-frames --accelerator NvidiaTeslaT4
KAGGLE_API_TOKEN="$KAGGLE" /tmp/fbvenv/bin/kaggle kernels output cameronorrx/freebuff-3d-frames -p /tmp/fbfilm/out-frames
mkdir -p /tmp/fbfilm/gpu_frames && cd /tmp/fbfilm/gpu_frames && unzip -q -o /tmp/fbfilm/out-frames/out.zip && mv out/* . && rmdir out
FB_PLATES=/tmp/fbfilm/gpu_frames /tmp/fbvenv/bin/python video/freebuff/scripts/render.py frames --workers 4 --out /tmp/fbfilm/final_frames_gpu
/tmp/fbvenv/bin/python video/freebuff/scripts/assemble.py --frames /tmp/fbfilm/final_frames_gpu --crf 24

# 3. music + mix
/tmp/fbvenv/bin/python video/freebuff/scripts/score.py
/tmp/fbvenv/bin/python video/freebuff/scripts/mix.py

# 4. 2D composite, encode, cover
FB_PLATES=/tmp/fbfilm/out/frames /tmp/fbvenv/bin/python video/freebuff/scripts/render.py frames --workers 4 --out /tmp/fbfilm/final_frames
/tmp/fbvenv/bin/python video/freebuff/scripts/assemble.py --frames /tmp/fbfilm/final_frames --crf 24
/tmp/fbvenv/bin/python video/freebuff/scripts/make_contact_sheets.py /tmp/fbfilm/final_frames 'video/freebuff/shots/qa/contact_sheet_%d.jpg' 1.0 0.5   # QA sheets
```

`FB_PLATES=/path/to/frames` sets the 3D plate directory (default `/tmp/fbfilm/out/frames`); each `<shot>` folder holds `0001.jpg` (hero plate) or the full `####.jpg` sequence. If a plate folder is missing, `plate_list()` in `film_common.py` falls back to `shots/plates_dev/<shot>/` and then to `shots/probe/probe_<shot>_*.jpg` (local working stills, not committed; any 1080×1920 JPEG sequence works), so the 2D edit still renders end to end.

### Editing

- All timings are in `scripts/timeline.py`: section boundaries, `VO_START`, word times from `audio/vo_timing.json`, the build-burst beat grid (`BURST_START`, `BURST_SLICE`, `BLACKOUT_START`, `BLACKOUT_END`, used by both the scenes and `mix.py`), `caption_cues()` → SRT.
- Scenes are plain functions of absolute time in `scripts/scenes_part1.py` (hook, meet, tasks, suite, dawn) and `scripts/scenes_part2.py` (build, drop, ask, logo). Every word slam reads its time from `word_time(line, word)`.
- `scripts/gfx.py` holds the PIL/numpy toolkit (fonts, word sprites with shadows, glows, pills, rings, icons, speed lines, flares, cards, grain, vignette). `scripts/film_common.py` holds plates, perspective screen tracking, captions, backgrounds and shared widgets.
- Fast preview: `render.py stills --times 0.5,9.6,40.7 --out /tmp/stills --sheet /tmp/sheet.jpg --cols 4 --scale 0.34`.

## Design notes

- **Hook in 2 s:** laptop dies at 1.13 s, phone wakes at 2.07 s, "BUFFY DOESN'T." lands at 2.15 s.
- **Colour script:** night blue → cream brand world → dark ink → sunrise gold → dark ink → lime burst → studio dark with glossy green wordmark.
- **Real product, not mock-ups:** the big UI cards are 3× screenshots of freebuff.com (Buffy desktop + phone, Code, Chat, the `/free` ad screen, mobile). Tiny UI inside the 3D screens is drawn in `screen_mock()` and mapped onto the tracked screen quads.
- **Transitions:** cream flash, circle wipes, darkening zoom, warm flare sweep, white flash, whip-up, beat-cut flashes with speed lines and blackout before the drop. No two cuts use the same transition twice in a row.
- **Finish:** per-scene film grain (2.4 light / 4.0–4.8 dark), vignette, edge fades, global fade-out 62.95–63.40.
- **Render note:** Kaggle's free GPU queue never started the 615-frame T4 kernel during production (`kaggle quota` showed 0 of 30 GPU hours used; L4 requests ran on CPU). The cut therefore uses four 48-sample 1080×1920 hero plates with 2D camera moves and quad-locked UI overlays.

## Approvals and caveats

See `script.md` §7: synthetic voice choice, supporting micro-copy and example notification text, real ad creatives visible in the `/free` screenshots (Northwind Hosting, Lumen Notes), brand-font licence for paid media, and the lime-metallic 3D logo treatment. This film is **not** published or posted anywhere; only a Google Drive review copy is shared.
