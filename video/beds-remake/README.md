# What Bed Are You Sleeping In? — remake (beds-remake)

A 68.3-second vertical film for Cameron: **six impossible beds and one question.**
One bed on a sea cliff at sunrise. One in a glass room while rain pours down
outside. One in a snowy pine forest under a flowing aurora. One on a rooftop
above a neon city. One in a desert under the Milky Way. One on a teak deck over
a turquoise lagoon. Then the turn — *your own bed* — and the question:
**"So, what bed are you sleeping in? Comment your number."**

This is a new film in a new folder. The earlier `videos/what-bed-are-you-sleeping-in/`
countdown is untouched.

![cover](cover.jpg)

## Deliverables

| File | What it is |
| --- | --- |
| [`beds-9x16.mp4`](beds-9x16.mp4) | **Master.** 1080×1920 (9:16), 30 fps, 68.30 s, 2,049 frames, H.264 High@4.2 yuv420p BT.709, CRF 20.5 (7.88 Mbps video), AAC-LC 320 kbps 48 kHz stereo, +faststart. 70,027,497 bytes (66.8 MiB). |
| [`beds-9x16-review.mp4`](beds-9x16-review.mp4) | **Review copy.** 720×1280, 30 fps, 68.31 s, H.264 High CRF 25, AAC 128 kbps, +faststart. 11,745,286 bytes (11.2 MiB). |
| [`cover.jpg`](cover.jpg) | 1080×1920 cover: the sea-cliff bed at sunrise, clean (no typography), pulled from the same render pipeline at 7.2 s. 415,886 bytes. |
| [`script.md`](script.md) | Spoken script, on-screen supers, timing table, sound notes. |
| [`sources.md`](sources.md) | Every asset, model, font, sound and licence. **Read the first section:** the seven hero images are AI-generated; the film is built from them with a depth-parallax + procedural atmosphere renderer. |
| `qa/` | Contact sheet per shot (`shot-01-cliff.jpg` … `shot-08-close.jpg`), master sheet (`contact-sheet.jpg`), the 36 frames pulled from the final MP4 (`final-frames/`), `whisper-roundtrip.txt`. |
| `shots/hero/` | The seven generated 9:16 hero stills (752×1392). |
| `shots/plates/` | Graded 1080×1920 plates used by the renderer. |
| `audio/` | `music.wav` (score), `mix.wav` (final mix, −14.0 LUFS), `vo/bm_george/*.wav` (18 voice lines), `vo_timing.json`. |
| `scripts/` | All source: `lines.py`, `tts_kokoro.py`, `voice_timing.py`, `timeline.py`, `build_plates.py`, `render.py`, `gfx.py`, `score.py`, `mix.py`, `assemble.sh`. |
| `fonts/` | OFL font files (Instrument Serif, Archivo, Barlow Condensed, Anton, IBM Plex Mono). |

SHA-256: master `fc1f1dc9d81560f5d678fef7a81622fb1a741c1e885d6c0bdb0cf1db8fa82753`,
review `5bf80c45a37a4340028280d24cd345b704953445130ff2e9bd0619a7881baa23`,
cover `d766e78b984e1a25ce2664d53a5bd7ae748307a5e7479eae9c007e58a99aae4a`.

## Shot list (what actually moves in each shot)

Total 68.30 s. Every shot has a camera dolly/drift with depth parallax **and** its own moving atmosphere.

| # | Time (s) | Shot | Hero plate | Camera move | Real motion inside the shot | Frames | Render time (4-worker share) |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 0.00–11.55 | **BED N° 06 — The Cliff** (hook + title) | `shots/hero/cliff.jpg` | Push-in 1.035→1.165 toward the bed and horizon, drift right→left, rise | Cloud drift + moving cloud light, rolling swell, sun glints on the sea, swaying cliff grass, drifting sea mist, breathing sun glow | 346 | 1 min 09 s |
| 2 | 11.55–18.95 | **BED N° 05 — The Glass Room** | `shots/hero/rain.jpg` | Push-in 1.035→1.150, drift left→right | Two layers of pouring rain streaks outside the glass, 520 static droplets and 26 running drops on the glass, two distant lightning flashes (13.4 s, 16.2 s), breathing lamp glow | 222 | 51 s |
| 3 | 18.95–27.10 | **BED N° 04 — The Forest** | `shots/hero/aurora.jpg` | Push-in 1.040→1.140, drift right→left | Three procedural aurora curtains flowing above the pines + drifting plate ribbon, twinkling stars, 200 falling snowflakes, green light on the snow, lantern glow | 245 | 50 s |
| 4 | 27.10–33.35 | **BED N° 03 — The Rooftop** | `shots/hero/neon.jpg` | Push-in 1.035→1.160, drift left, tilt up | Per-sign neon flicker with pink/cyan glow, one brief neon dip at 29.65 s, twinkling windows, rising street steam, falling drizzle, breathing under-bed light | 187 | 42 s |
| 5 | 33.35–41.00 | **BED N° 02 — The Desert** | `shots/hero/desert.jpg` | Push-in 1.045→1.150, drift right | Milky Way slowly rotating around the pole, twinkling stars, two shooting stars (35.4 s, 38.6 s), drifting sand dust, lantern glow | 230 | 46 s |
| 6 | 41.00–48.85 | **BED N° 01 — The Lagoon** (the lift) | `shots/hero/lagoon.jpg` | Pull-back 1.150→1.040 revealing more water, drift left | Rippling turquoise water with moving caustics and sun glints, swaying canopy fabric, swaying palms | 236 | 60 s |
| 7 | 48.85–58.45 | **BED N° 07 — Your Own Bed** (the turn) | `shots/hero/home.jpg` | Push-in 1.040→1.150 toward the bed, slight drift | Billowing curtain with moving folds, shimmering sea outside the window, drifting dust motes in a breathing sunbeam | 288 | 64 s |
| 8 | 58.45–68.30 | **The question** (end card over the cliff) | `shots/hero/cliff.jpg` (reused) | Slow pull-back 1.180→1.070 with drift | Same sea, cloud, mist and sun motion as shot 1, dimmed for the closing card | 295 | 70 s |

Frame render: **2,049 frames in 4 min 36 s wall** on 4 vCPU (17 min 07 s CPU time; about 0.42 s per frame single-thread, 2.1 frames/s with four workers). Master encode 1 min 35 s; review encode about 20 s; score 78 s; mix about 15 s; plates + depth 15 s; voice (18 lines) about 40 s; Whisper alignment about 60 s.

## Structure of the film

- **Hook (0.35–3.0 s):** "You have never slept in a bed like this." — slams in word by word over the cliff bed.
- **Title (2.95–6.3 s):** *What Bed Are You Sleeping In?* — "A SHORT FILM IN SEVEN BEDS".
- **Countdown, 06 → 01:** cliff → glass room → forest → rooftop → desert → lagoon. Each cut lands 0.3 s before the new line, with a soft whoosh, a brief exposure flash, a new ambience bed and a chord change.
- **Turn (48.85 s):** your own bed — the score drops to piano and pad, the window curtain billows, the colour turns warm.
- **The question (58.45–68.30 s):** closing question, gold **COMMENT YOUR NUMBER** pill, numbered answer list appearing on each spoken number, and **07 Your own** landing with the resolve chord at 67.28 s.
- **Typography:** Instrument Serif + Italic for the titles, Archivo for captions and the list, Barlow Condensed for micro-labels, IBM Plex Mono for counters. Captions are hand-broken phrases with the current word lit in gold.
- **Finish:** soft bloom, vignette, per-frame film grain (stronger in shadows), word-synced captions, top micro-title and progress line.

## Tools and what actually ran — honest notes

Cameron asked for Blender Cycles on a Kaggle T4 GPU (and the `studio/` image/video
stack where it gives a more real result). Here is what this cloud workspace had,
and what happened:

- **No Blender, no `studio/`, no ComfyUI / Open-Higgsfield stack in this workspace.**
  This chat is the website repo checkout on a 4 vCPU / 15 GB RAM CPU box with no GPU.
  There is no `studio/` folder and no `videostack` here; those live in the voidbuilds
  machine per its `AGENTS.md`. The `tools/` folder has only the website build tools
  and `tools/asset-library/`.
- **Kaggle T4 GPU was not usable in this session.** The Kaggle token (`KAGGLE` secret,
  account `cameronorrx`) authenticates, quota shows 0 of 30 GPU hours used, but every
  GPU push was refused with **"Maximum batch GPU session count of 2 reached"** — the
  account's two concurrent GPU session slots were held by other runs (one of them,
  `cameronorrx/spirulina-gpu-ping`, has been sitting `QUEUED` since 21:38 UTC, an hour
  before this film started). The ping kernel for this job is staged at
  `/tmp/kping` (`cameronorrx/beds-gpu-ping`) but could not be pushed. So **no render
  in this film ran on a GPU.**
- **Cycles was therefore not used.** A Cycles CPU render of 2,049 frames on 4 vCPU
  is not feasible in one session, so the film uses the fallback that keeps the
  photographic look: the image generator for the seven hyperreal hero plates, then a
  CPU depth-parallax + procedural-atmosphere renderer for real motion in every shot
  (see `sources.md`). The asset library was used only for its CC0 Freesound SFX
  (tier 1, `--only sfx`); no Poly Haven HDRIs, PBR maps or models were loaded.
- **The reality check:** the plates are photoreal AI stills, not Cycles renders, and
  the motion is 2.5D (camera parallax + animated atmosphere), not full 3D. It looks
  like a cinematic moving photograph; it is not a physically simulated scene. If
  Cameron wants true Cycles animation on a T4, the hero plates here are ready to be
  used as style references and the loop can be re-run when a Kaggle GPU slot frees.
- **Voice and music:** Kokoro-82M (Apache-2.0, CPU) and an original score synthesised
  in numpy; the engine's own voice/music quotas were not needed.

## QA (what was checked)

- **Contact sheet per shot** pulled from the final MP4 (`qa/shot-01-cliff.jpg` … `qa/shot-08-close.jpg`; 36 frames in `qa/final-frames/`) and a master sheet `qa/contact-sheet.jpg`. All eight were reviewed on screen.
- **Fixes after review:** label block was unreadable over bright linen → left-weighted mid/bottom scrim added; aurora bled onto the pines → sky mask tightened and gain cut; rain droplets looked like confetti → brightness cut; lightning blew out the right side → calmer, bluer flash; neon bloom and street steam reduced for a crisper city; canopy and curtain sway reduced with softer masks to remove ghost edges; sun glow and cliff grade warmed; hook underline now appears only after the last word; closing title and option rows resized; captions re-broken into hand-set phrases; a full re-render followed (4 min 36 s).
- **Motion check:** frame-pair difference heatmaps (`/tmp/beds/motion_check.py`, not committed) confirmed independent movement in sky, water, rain, aurora, snow, neon, stars, canopy and curtain — not just camera pans.
- **No black frames, no dead frames:** `blackdetect` finds none. `freezedetect` fires once, 67.97–68.30 s: the 0.33 s hold on the finished end card, by design.
- **Decode:** full `ffmpeg -v error -i … -f null -` passes for both master and review.
- **Loudness (from the master):** −14.0 LUFS integrated, LRA 2.5 LU, true peak −2.3 dBFS. Voice bus −20.9 dBFS RMS vs ducked music −25.0 dBFS RMS; the lagoon section is the loudest (−14.4 dBFS RMS).
- **Intelligibility:** Whisper round-trip on the final MP4 audio (`qa/whisper-roundtrip.txt`) recovers every line; the only mis-transcription is Whisper writing "what better you sleeping in" for "what bed are you sleeping in".
- **Not checked:** the soundtrack was not auditioned by ear in this environment (levels, ducking, loudness and the round-trip transcript were checked by measurement); the captions were reviewed on still frames, not watched in real-time playback. Please play it on a phone before posting.

## Known limits

- 2.5D motion: the camera moves and the atmosphere moves, but the bed itself does
  not deform (sheets do not ripple, nothing moves across the foreground). A true
  3D Cycles remake is the next step if a GPU becomes available.
- Review at 720×1280 is a little softer than the master; the master is the file to post.
- The neon city signs in the plate are blurred and not readable (as prompted), so
  no third-party brand is shown.

## Rebuild

Needs Python 3.12 with Pillow, NumPy, SciPy, OpenCV headless, soundfile,
pyloudnorm, onnxruntime, kokoro-onnx, faster-whisper; FFmpeg on PATH.

```bash
cd video/beds-remake
# models (not committed): Kokoro at /tmp/kokoro, Depth Anything V2 Small at /tmp/models/depth/model.onnx
# SFX (CC0): from the repo root:  node tools/asset-library/download-linux.mjs --tier 1 --dest .assets --only sfx
python3 scripts/tts_kokoro.py bm_george 1.12      # voice lines -> audio/vo/bm_george/
VOICE=bm_george python3 scripts/voice_timing.py   # word timings -> audio/vo_timing.json
python3 scripts/score.py                          # audio/music.wav
python3 scripts/mix.py                            # audio/mix.wav
python3 scripts/build_plates.py                   # shots/plates/*.jpg + shots/depth/*.npy
python3 scripts/render.py --all --workers 4 --out /tmp/beds/frames   # 2,049 frames
bash scripts/assemble.sh /tmp/beds/frames         # beds-9x16.mp4, beds-9x16-review.mp4
```

## Google Drive (folder "What Bed Remake")

Uploaded from the raw GitHub files on `main`; sizes match the repo files byte for byte.

- Folder: https://drive.google.com/drive/folders/11s83vtAKoKM-LyvC6xs8SSLrWoxvP9iE
- Master `beds-9x16.mp4` (70,027,497 bytes): https://drive.google.com/file/d/1af0eOJDmBMPOpUMDOReKgmuapcSPXuxT/view
- Review `beds-9x16-review.mp4` (11,745,286 bytes): https://drive.google.com/file/d/1o9jQD9XNDVmzQEvr8SiF5c8XJt0YOCPG/view
- Cover `cover.jpg` (415,886 bytes): https://drive.google.com/file/d/1Nu-LmtGyp_BL3zN7YQyoYBgzZhxQHCPN/view

## Repo

- Folder: `video/beds-remake/` on `main` of `cameronorr2011-beep/website`
- Film commit: `15ffbf91` (97 files, all under `video/beds-remake/`), merged onto `main` in `279b8393`.
- Raw master: https://raw.githubusercontent.com/cameronorr2011-beep/website/main/video/beds-remake/beds-9x16.mp4
- The earlier `videos/what-bed-are-you-sleeping-in/` folder was not touched.
