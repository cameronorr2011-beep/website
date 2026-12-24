# Algaephyte PBR-1 — 24-second concept film (Kaggle timeline notebook)

**Status: research concept. Synthetic visualisation only. This is not a built device, not measured culture data and not a demonstration of performance.**

This folder holds the Kaggle timeline notebook behind the 24-second PBR-1 concept film. The film compresses one 24 h day of the five-channel light template into one 24 s loop (1 s = 1 h) and renders the PBR-1 concept model in Blender Cycles.

## Files

| Path | What it is |
| --- | --- |
| `algaephyte_pbr1_film_timeline.ipynb` | Executed Kaggle notebook (12 cells: 7 markdown, 5 code; standard library + NumPy + Matplotlib only, no external data). It computes the per-frame timeline and draws the storyboard figure. |
| `kernel-metadata.json` | Kaggle push metadata. `is_private: true`, CPU only, internet disabled. |
| `output/film-timeline-pbr1-v1.json` | The timeline: 576 frames (24 s at 24 fps) with clock, phase, shot, cutaway flag, five channel shares, PAR, envelope, core colour and power, studio gain, bubble glow and culture density. |
| `output/fig3_film_storyboard.png` | Storyboard figure (2407×1323): four shot panels above a chart of the 24-second clock, shots, phases, PAR and channel mix. |
| `../../data/film/` | Local mirror of the timeline JSON and storyboard PNG served by the page. |

The Kaggle notebook is owned by `cameronorrx` and is **private**:
<https://www.kaggle.com/code/cameronorrx/algaephyte-pbr-1-film-timeline>

Kaggle run status on 2026-12-23: **COMPLETE**. The downloaded Kaggle timeline passed the same canonical SHA-256 check as the local mirror (`ad159bfdb74f63ff57270d09974c7dfaf9162d8791cc17fb2be38fa2440eab95`). Always trust `integrity.canonical_sha256` inside the JSON; the SHA-256 of the JSON file itself depends on whitespace and is not the integrity value. Kaggle log warnings came from nbconvert's own dependencies (Python 3.13 SyntaxWarnings), not from notebook code.

## Delivered film (2026-12-23/24 UTC)

- **Base render:** 192 Blender Cycles frames at 960×540 (8 samples, adaptive 0.10, OpenImageDenoise, AgX) on frames 1, 4, 7, … 574 (8 fps), rendered locally on CPU. The cloud runner restarted once mid-render; saved frames were skipped and the render resumed at frame 277.
- **24 fps raw sequence:** `interpolate_film.py` (ffmpeg `minterpolate`, 8 → 24 fps) yields 576 RGBA raw frames.
- **Final composite:** `finish_film.py` at 1920×1080 with the studio field, grain, clock, PAR readout, channel bars and titles drawn natively at 1080p (`final-0001.jpg … final-0576.jpg`).
- **Deliverables in `assets/algaephyte-pbr/`:** `algaephyte-pbr-1-film-1080p.mp4` (H.264, about 48 MB), `-720p.mp4` (about 5.1 MB), `-1080p.webm` (VP9, about 8.5 MB), poster (WebP + JPEG), four chapter stills (960 and 640 px WebP), contact sheet (WebP + JPEG).
- **Verified with ffmpeg decode:** 1920×1080, 24 fps, 576 frames, 24.00 s for the 1080p MP4 and WebM; 1280×720, 24 fps, 576 frames for the 720p MP4. None has an audio stream.
- **Kaggle CPU diagnostic:** the small kernel `algaephyte-pbr-1-film-diag2` found the dataset, loaded the film `.blend` on Kaggle CPU and rendered frame 60 at 480×270 (1 sample) in 4.7 s. The session was then cancelled by the platform (`CANCEL_ACKNOWLEDGED`), in line with the longer CPU shard cancellations. A batch GPU slot did not open during the build.

## Film structure

| Shot | Frames | Time | Template clock | What happens |
| --- | --- | --- | --- | --- |
| 01 Hero orbit | 1–192 | 0.0–8.0 s | 09:00–17:00 | Full-spectrum day, noon peak at 3.0 s. Camera arcs from front three-quarter to rear-right. |
| 02 Cutaway | 193–300 | 8.0–12.5 s | 17:00–21:30 | Glass, culture, foam and diffuser hidden; bare quartz sleeve and 48 emitters shown. The 18:30–20:00 sunset ramp (9.5–11.0 s) dims the core to zero. |
| 03 Night shift | 301–480 | 12.5–20.0 s | 21:30–05:00 | Core, diffuser and LEDs off from 20:00 to 06:00 (frames 265–504, 10 s). Cool rim, OLED fascia, pumps and bubbles remain. |
| 04 Dawn return | 481–576 | 20.0–24.0 s | 05:00–09:00 | Warm white leads the 06:00–07:30 ramp (21.0–22.5 s). Camera settles on the opening pose so the loop closes at 09:00. |

The template is an **experimental light hypothesis**, not a circadian prescription or a validated protocol. The clock in the film is template time, not measured time.

## Timeline fields (per frame)

`frame, frame_index, t_s, hour, clock, phase, shot, cutaway, channels, shares, total_par, par_fraction, envelope, shoulder, night, core_rgb, core_power, bubble_glow, studio_gain, studio_warm, studio_cool, culture_density`

Key anchors: frame 1 = 09:00, PAR 550 µmol m⁻² s⁻¹; noon at t = 3.0 s (frame 73); 20:00 at t = 11.0 s (frame 265, PAR 0); 06:00 at t = 21.0 s (frame 505, PAR 0); last frame 08:57; cutaway frames 193–300; dark seconds 10.0.

## How the film is made

1. **Kaggle timeline notebook** (this folder) computes the 576-frame timeline and the storyboard figure. It is the single source for lighting, clock, cutaway window and HUD values.
2. **Blender scene builder** `tools/blender/build_film_scene.py` opens `assets/algaephyte-pbr/algaephyte-pbr-1.blend`, clears old animation, sets 576 frames at 24 fps, and adds driven cameras, the cutaway hide/show window, 180 bubble objects, fan and pump rotors, light-rig animation from the timeline, and a small fill light for the cutaway. Output: `assets/algaephyte-pbr/algaephyte-pbr-1-film.blend`.
3. **Frame renderer** `tools/blender/render_film_frames.py` renders RGBA frames with Blender 4.5.3 Cycles (CPU or GPU/OptiX/CUDA), OpenImageDenoise and AgX. **Delivered build (2026-12-23/24 UTC):** rendered locally on CPU at 960×540, 8 samples, adaptive 0.10, on every third film frame (frames 1, 4, 7, … 574 = 192 base frames at 8 fps).
4. **Temporal interpolation** `tools/algaephyte-pbr/interpolate_film.py` uses ffmpeg `minterpolate` (motion-compensated, bidirectional, variable block size) to synthesise the two missing frames between every rendered pair, producing raw frames 1–576 at 24 fps. Two looped anchors are appended in scratch so the last two frames are covered.
5. **Compositor** `tools/algaephyte-pbr/finish_film.py` upscales each raw frame to a 1920×1080 canvas and lays it over an animated studio field (day → sunset → night → dawn), adding contrast, sharpen, grain, header, clock, PAR readout, five channel bars, shot titles/callouts, footer and a progress line. Typography and HUD are drawn natively at 1080p; the HUD clock and bars use the timeline value for each output frame.
6. **Encoder** `tools/algaephyte-pbr/encode_film.py` writes the web deliverables into `assets/algaephyte-pbr/`: 1080p MP4 (H.264, silent), 720p MP4, 1080p WebM (VP9), poster (WebP + JPEG), four chapter stills (960 and 640 px), and a contact sheet.
7. **Kaggle GPU kernel (staged, not used for this build)** `tools/algaephyte-pbr/build_kaggle_film_kernel.py` stages the private dataset `cameronorrx/algaephyte-pbr-1-film-assets` and the private kernel `cameronorrx/algaephyte-pbr-1-film-render` (4 resumable render legs of 144 frames at native 1920×1080, composite, encode, then delete raw/final frames). Every push on 2026-12-23 returned `Maximum batch GPU session count of 2 reached`; the account limit is two concurrent batch GPU sessions. CPU shard kernels (`build_kaggle_cpu_shards.py`; limit five concurrent sessions) were also staged and pushed, but the runs were cancelled at or before the first Blender frame, and API pushes were rate-limited. The delivered film therefore comes from the local Cycles CPU render above; the Kaggle notebook timeline and its hash are unchanged.

## Run locally

With Python 3.11+ and `numpy`, `matplotlib`, `nbformat`, `nbclient`, `ipykernel` installed, from the repository root:

```sh
/tmp/algaephyte-tools/venv/bin/python tools/algaephyte-pbr/build_film_notebook.py
# execute the notebook, then mirror output/ to algaephyte/pbr/data/film/
```

Push the timeline notebook (private, CPU only):

```sh
KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels push -p algaephyte/pbr/kaggle/film
KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels status cameronorrx/algaephyte-pbr-1-film-timeline
```

Render the delivered build locally (CPU, roughly 35 min for the 192 base frames on the 4-core VM):

```sh
blender -b assets/algaephyte-pbr/algaephyte-pbr-1-film.blend --python tools/blender/render_film_frames.py -- \
  --out /tmp/algaephyte-tools/final_raw --range 1 576 --step 3 --width 960 --height 540 --samples 8 --adaptive 0.10 --device cpu
python3 tools/algaephyte-pbr/interpolate_film.py --raw /tmp/algaephyte-tools/final_raw --out /tmp/algaephyte-tools/final_interp
python3 tools/algaephyte-pbr/finish_film.py --raw /tmp/algaephyte-tools/final_interp \
  --timeline algaephyte/pbr/data/film/film-timeline-pbr1-v1.json --fonts tools/algaephyte-pbr/fonts \
  --out /tmp/algaephyte-tools/final_frames --width 1920 --height 1080
python3 tools/algaephyte-pbr/encode_film.py --final /tmp/algaephyte-tools/final_frames --out assets/algaephyte-pbr
```

Optional native 1080p Kaggle GPU path (requires a free batch GPU slot; the account limit is two):

```sh
python3 tools/algaephyte-pbr/build_kaggle_film_kernel.py
KAGGLE_API_TOKEN="$KAGGLE" kaggle datasets create -p /tmp/algaephyte-film-kaggle/dataset --dir-mode zip
KAGGLE_API_TOKEN="$KAGGLE" kaggle kernels push -p /tmp/algaephyte-film-kaggle/kernel --accelerator NvidiaTeslaT4
```

The Kaggle dataset root is flat on purpose: `--dir-mode zip` would otherwise wrap each sub-directory in its own zip file.

## Gwarden API probe (no generated media used)

A Gwarden OpenAI-compatible gateway key (project secret `GWARDEN`, never stored in files) was tested on 2026-12-23 for help with media generation. It authenticated, but no media could be generated with it:

- `POST /v1/videos` with `minimax-h3` → HTTP 402 `plan_required` (a paid General plan is required).
- `POST /v1/images/generations` with `gpt-image-2` → HTTP 400 `upstream_error` ("Image generation failed upstream (status 404). No charge.") on the main, dev and boost hosts, at two sizes.
- `POST /v1/audio/speech` → upstream 403.
- Chat models: `deepseek-v4.1-flash-1017` and `gemini-4-argon` returned 502/405; `gwarden-ai` and `glm-5.3` returned 402 `gateway_required`.

**No Gwarden-generated image, video, audio or text is used in the film or on the page.** The machine-readable probe log is `algaephyte/pbr/data/film/gwarden-probe-2026-12-23.json`.

## What this does not establish

- The film is not evidence that the PBR-1 concept works, is safe, is manufacturable at the shown cost, or achieves any growth, lipid or pigment result.
- The 24 s loop is a visualisation device; it does not prove that the light template entrains any organism or improves yield.
- Geometry, bubbles, rotors, foam and culture appearance are illustrative. No measured spectrum, PAR map, temperature or camera calibration is represented.
- The notebook is a deterministic synthetic calculation, not a validated control policy or digital twin of a real reactor.
