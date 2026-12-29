# Spirulina — "Grown by light, tended by hand." (9:16 advert)

A 63-second premium vertical advert about a spirulina farm, in the same style as the Freebuff film: an original piano-and-strings score, three real CC BY-SA photographs, and five photoreal 3D hero shots rendered with Cycles (Blender 4.5.3, 48 samples + OIDN, 1080×1920).

![cover](cover.jpg)

## Deliverables

| File | What it is |
| --- | --- |
| [`spirulina-9x16.mp4`](spirulina-9x16.mp4) | **Final film.** 1080×1920 (9:16), 30 fps, 63.40 s, H.264 High yuv420p CRF 24 (69.2 MB, 8.73 Mbps), AAC 320 kbps 48 kHz, −14.0 LUFS, true peak -1.4 dBTP, +faststart |
| [`spirulina-9x16-review.mp4`](spirulina-9x16-review.mp4) | Lighter review copy, 720×1280 CRF 25, 10.4 MB |
| [`cover.jpg`](cover.jpg) | 1080×1920 cover frame (61.5 s, end card with CTA) |
| [`captions.srt`](captions.srt) | 39 word-timed caption cues (also burnt in as kinetic captions) |
| [`script.md`](script.md) | Full script, timeline, shot list, 3D render notes, approvals list |
| [`sources.md`](sources.md) | Every asset, licence, author and claim source |
| `audio/mix.wav`, `audio/music.wav` | Final mix (−14 LUFS) and original score |
| `audio/kokoro/am_michael/*.wav` | 14 Kokoro voice lines + `audio/vo_timing.json` |
| `shots/plates/<shot>/0001.jpg` | The five 1080×1920 3D hero plates (48 spp) + three 540×960 look probes in `shots/plates/probe/` |
| `shots/qa/` | QA contact sheets (4 × 16 frames, 1 s apart), encode report, ebur128 loudness summary, Whisper round-trip transcript |
| `assets/wordmark_*.png` | SPIRULINA wordmark PNGs (cream, white, ink, green, deep, lime, gold) |
| `fonts/` | All OFL fonts used by the film (Anton, Barlow Condensed, Archivo instances, Instrument Serif, IBM Plex Mono) |
| `scripts/` | All source: 3D scenes, score, mix, 2D compositor, timing, assembly |

Kept local, not committed: `audio/stems/` (regenerate with `mix.py`), and the intermediate frame sequence in `/tmp/spirulina/out/final_frames` (regenerate with `render.py`). QA stills in `/tmp` were working files.

## Specs

- Video: 1080×1920, 30 fps, 1902 frames, 63.40 s, yuv420p, BT.709, H.264 High@4.2, CRF 24 (8.73 Mbps), keyframe every 60 frames. CRF is chosen so the master stays under GitHub's 100 MB file limit (`assemble.py --max-mb`, default 95).
- Audio: AAC-LC 320 kbps, 48 kHz stereo. -14.0 LUFS integrated, true peak -1.4 dBTP reported by ffmpeg (WAV mix peak 0.773 = −2.2 dBFS; the mux applies `alimiter=limit=0.80` (−1.9 dBFS) before AAC).
- Voice: Kokoro-82M `am_michael` (Apache-2.0), speed 0.95, 41.1 s of speech in 14 lines, synthetic (disclosed on the end card).
- Music: original, 96 BPM, A minor → C major, drop at 36.60 s, final resolve at 56.60 s (synthesised in `scripts/score.py`, seed 916).
- 3D: Blender 4.5.3 Cycles, 48 samples + OpenImageDenoise (albedo + normal), AgX look, 1080×1920 hero plates on CPU (4 vCPU): `micro` 300 s, `pond` 383 s, `reactor` 341 s, `powder` 429 s, `logo` 421 s (about 21.5 min wall with two Blender jobs in parallel). Camera moves are smooth 2D pushes, pans and hit-shakes in `plate()`; no tracked screens are needed in this film.

## How it was made (pipeline)

```
scripts/lines.py ──► tts_kokoro.py ──► audio/kokoro/am_michael/*.wav ──► voice_timing.py ──► audio/vo_timing.json
        │                                                                                         │
scripts/make_wordmark.py ──► assets/wordmark_*.png                     scripts/timeline.py ◄────┘ ──► captions.srt
                                                                                   │
scripts/spirulina_scene.py ──► Blender Cycles (48 spp) ──► shots/plates/{micro,pond,reactor,powder,logo}/0001.jpg
                                                                                   │
scripts/score.py ──► audio/music.wav ──► mix.py ──► audio/mix.wav       scripts/render.py (timeline + gfx + film_common + scenes_part1/2)
                                                          │                        │
                                                          └───────► scripts/assemble.py ◄──┘ (ffmpeg libx264 + aac, review copy, cover)
```

### Timings

| Stage | Time (4 vCPU) |
| --- | --- |
| Kokoro VO (14 lines) | ~70 s |
| Whisper alignment (`voice_timing.py`) | ~25 s |
| `score.py` | ~65 s |
| `mix.py` | ~8 s |
| 3D hero plates (5 frames, 48 samples, CPU) | ~21.5 min wall (micro 300 s, pond 383 s, reactor 341 s, powder 429 s, logo 421 s; two Blender jobs in parallel) |
| 2D render (1902 frames, 4 workers) | ~4.5 min |
| Encode full (CRF 24) + review + cover | ~3.5 min |

### Reproduce

Local tools live outside the repo (not committed): Python venv at `/tmp/fbvenv` (pillow, numpy, scipy, soundfile, pyloudnorm, faster-whisper, kokoro-onnx, fonttools), Blender 4.5.3 at `/tmp/blender`, FFmpeg 7.0.2 at `/opt/freebuff/ffmpeg/bin`, the CC0 asset library at `.assets/` (git-ignored: one HDRI and six SFX files are used), Kokoro model at `/tmp/kokoro`, and the Algaephyte PBR-1 model in `assets/algaephyte-pbr/algaephyte-pbr-1.blend`. Fonts are committed in `video/spirulina/fonts/` (all SIL OFL 1.1), so the 2D pipeline works as-is.

```bash
# 1. voice + timings + captions + wordmarks
/tmp/fbvenv/bin/python video/spirulina/scripts/tts_kokoro.py
/tmp/fbvenv/bin/python video/spirulina/scripts/voice_timing.py
/tmp/fbvenv/bin/python video/spirulina/scripts/timeline.py          # writes captions.srt
/tmp/fbvenv/bin/python video/spirulina/scripts/make_wordmark.py

# 2. 3D hero plates (Cycles CPU, ~5–7 min per frame)
BL=/tmp/blender/blender; export LD_LIBRARY_PATH=/tmp/apt/root/usr/lib/x86_64-linux-gnu:/tmp/apt/root/lib/x86_64-linux-gnu
$BL -b --factory-startup --python video/spirulina/scripts/spirulina_scene.py -- --out /tmp/spirulina/out --mode frames --shots micro,pond,reactor,powder,logo --samples 48
# look probes (540×960, 12 spp, ~15–45 s each): replace --mode frames with --mode probe and add --out /tmp/spirulina/probe
for s in micro pond reactor powder logo; do cp /tmp/spirulina/out/$s/0001.jpg video/spirulina/shots/plates/$s/0001.jpg; done  # optional: refresh committed plates

# 3. music + mix
/tmp/fbvenv/bin/python video/spirulina/scripts/score.py
/tmp/fbvenv/bin/python video/spirulina/scripts/mix.py
/tmp/fbvenv/bin/python video/spirulina/scripts/whisper_check.py > video/spirulina/shots/qa/whisper_mix.txt

# 4. 2D composite, encode, cover, QA
SP_PLATES=/tmp/spirulina/out /tmp/fbvenv/bin/python video/spirulina/scripts/render.py frames --workers 4 --out /tmp/spirulina/out/final_frames
/tmp/fbvenv/bin/python video/spirulina/scripts/assemble.py --frames /tmp/spirulina/out/final_frames --crf 24
/tmp/fbvenv/bin/python video/spirulina/scripts/make_contact_sheets.py /tmp/spirulina/out/final_frames 'video/spirulina/shots/qa/contact_sheet_%d.jpg' 1.0 0.5
```

`SP_PLATES=/path/to/plates` sets the 3D plate directory for both `plate()` and `plate_card()` (default `/tmp/spirulina/out/frames` in `film_common.py`; `assemble.py` defaults to `/tmp/spirulina/out/final_frames`). Each `<shot>` folder holds `0001.jpg`. If a plate folder is missing, `plate()` falls back to a green studio gradient so the 2D edit still renders end to end. Note the harness writes `--out <dir>/<shot>/0001.jpg`, so for the commands above use `SP_PLATES=/tmp/spirulina/out` (the committed plates also live in `video/spirulina/shots/plates/`; copy them into `/tmp/spirulina/out/<shot>/` or point `SP_PLATES` there to skip Blender).

### Editing

- All timings are in `scripts/timeline.py`: section boundaries, `VO_START`, word times from `audio/vo_timing.json`, the build-burst beat grid (`BURST_START`, `BURST_SLICE`, `BLACKOUT_START`, `BLACKOUT_END`, used by both the scenes and `mix.py`), `caption_cues()` → SRT.
- Scenes are plain functions of absolute time in `scripts/scenes_part1.py` (hook, meet, care, systems, pond) and `scripts/scenes_part2.py` (build, drop, ask, logo). Every word slam reads its time from `word_time(line, word)`.
- `scripts/gfx.py` holds the PIL/numpy toolkit (fonts, word sprites with shadows, glows, pills, rings, icons, speed lines, flares, cards, grain, vignette) plus `photo_card()` and `plate_card()`. `scripts/film_common.py` holds plates, captions, backgrounds and shared widgets.
- Fast preview: `SP_PLATES=/tmp/spirulina/out /tmp/fbvenv/bin/python video/spirulina/scripts/render.py stills --times 1.5,9.6,40.7,61.5 --out /tmp/stills --sheet /tmp/sheet.jpg --cols 4 --scale 0.34`.

## Design notes

- **Hook in 4 s:** dark emerald macro filaments + "This water is not for drinking." (0.45 s), then "It's a farm." in lime (2.72 s).
- **Colour script:** deep emerald → cream brand world → dark ink → sunrise gold → dark ink → lime burst → dark studio with deep-green glossy wordmark.
- **Real photos, clearly credited:** `spirulina-farm.jpg` (Peter Potrowl, CC BY-SA 4.0), `tubular-pbr.jpg` (AlgaEnergy, CC BY-SA 4.0), `pbr-4000-igv.jpg` (IGV Biotech, CC BY-SA 3.0) — on-screen credits in sections D and I and in `sources.md`.
- **3D plates are illustrations:** labelled "ILLUSTRATIVE 3D RENDER" / "Illustrative 3D" in the film. The reactor is the project's Algaephyte PBR-1 research concept (20 L), not a product for sale.
- **QA results:** Whisper (base.en) on the final mix recognises all 14 lines in order, with one homophone slip ("closed tubes" → "close tubes"). The first contact sheets showed the pond word block overlapping and the drop chapter chip touching the big word; both were re-set and frames 810–899 and 1098–1255 re-rendered before encoding.
- **Facts only from the repo:** every number (30–37 °C, 60–70 % protein, 10–20 % phycocyanin, 20–50 µm mesh) is sourced in `sources.md`; no medical claims.
- **Transitions:** cream flash, brand-green wipe, darkening zoom, warm flare sweep, white flash, circle cuts, beat-cut flashes with speed lines and blackout before the drop. No two cuts use the same transition twice in a row.
- **Finish:** per-scene film grain (2.4 light / 3.8–4.8 dark), vignette, edge fades, global fade-out 62.95–63.40.
- **Change after first contact sheets:** the "PADDLE WHEELS / KEEP THE CULTURE / MOVING." block was re-set (lines resized and spaced) and the drop words moved down 24 px so the chapter counter never overlaps a word; frames 810–899 and 1098–1255 were re-rendered before encoding.

## Approvals and caveats

See `script.md` §7: synthetic voice disclosure, supporting micro-copy, the PBR-1 reactor shown as an illustrative research concept, CC BY-SA photo credit/share-alike note, CTA URL and wording, typographic logo treatment, and the "no medical claims" rule. This film is **not** published or posted anywhere; only Google Drive review copies are shared.
