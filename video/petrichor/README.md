# Petrichor — "Which petrichor hits hardest?"

A 35.0 s vertical YouTube Short (9:16, 1080×1920, 30 fps) about the smell of first rain:
seven calm, hyper-real 3D rain scenes, one per beat, with a soft slowed + reverb music edit
and no voiceover. Nothing is posted automatically.

- **Master:** `final/Petrichor_Which-one-hits-hardest_1080x1920_30fps_master.mp4`
- **Phone review copy:** `final/Petrichor_Which-one-hits-hardest_720x1280_review.mp4`
- **Google Drive folder:** "Petrichor short" (master, review copy, cover, stills, posting kit)
- **Posting kit:** `final/title.txt`, `description.txt`, `tags.txt`, `metadata.json`, `credits.md`, `script.md`
- **Stills:** `stills/cover_1080x1920.jpg`, `stills/clean/`, `stills/graded/`
- **QC:** `qa/qc_rounds.md`, `qa/final_frames/`, `qa/final_contact_sheet.jpg`

## Look and pace

- Style references: Calm Haven (`N0ZfgFmVuq4`) and Calm Flow (`4nOzOSZOZoI`) — quiet, warm, low-contrast calm,
  slow camera moves, short white question text with a dark outline, word-by-word reveal, soft slowed + reverb music.
- Not copied: Goody AI ASMR (`BqvU09L4cgM`) — no ASMR objects, no weird AI toy images, no text-to-video plates.
- Every scene is real 3D geometry built in Blender 4.5.3 LTS: individual rain drops with motion blur, splash crowns,
  animated ripple rings, wet PBR materials with puddles, glistening leaves/petals, volumetric mist/steam and slow camera moves.
- No uniform colours: all surfaces combine PBR albedo, roughness, normals, displacement/bump, wet coats and
  per-object noise variation.

## Scene map (5.0 s each, 8-frame crossfades, 1,050 timeline frames)

| # | Scene | Label | Main ingredients |
|---|-------|-------|------------------|
| 01 | `asphalt` | 01 FIRST RAIN ON HOT ASPHALT | Sunset-lit wet road, mirror puddles (flattened water surface at puddle threshold), ripples, splash crowns, curb grass, street lamp, distant warm windows, first drops |
| 02 | `soil` | 02 DRY SOIL TURNING DARK | Wet garden soil ground with real clods/pebbles mesh detail, seedlings with beads, dandelions, ferns, clay pot, raised-bed planks, rain and puddles |
| 03 | `porch` | 03 RAIN ON A TIN PORCH ROOF | Corrugated tin roof, wood porch, rocking chair + rust wool throw, side table, lit lantern, steaming mug, rain curtain, roof-edge drips, wet-yard puddles |
| 04 | `forest` | 04 FOREST TRAIL AFTER THE STORM | Procedural pine trunks, ferns, grass, dandelions, mossy rocks, fallen leaves, wet trail with puddles, global mist, sun shafts, light rain |
| 05 | `window` | 05 RAIN STREAKS BY A WARM LAMP | Room with window, 420 glass beads + 13 animated running drops, brass lamp with warm shade, books, steaming tea, armchair + throw, blue dusk garden with rain |
| 06 | `petals` | 06 BEADS ON PETALS AND LEAVES | Three layered peonies (≈100 individual cupped/ruffled petals), ~160 beads on petals/leaves, wet table + puddles, warm bokeh, macro rain |
| 07 | `steam` | 07 STEAM RISING IN THE SUN | Golden wet lot with mirror puddles, last drops and ripples, wooden bench, trees, four animated noise steam plumes, warm haze |

Persistent top text: **"Which petrichor / hits hardest?"** — Archivo Bold, white fill, black stroke, soft shadow,
word-by-word reveal at 0.35 / 0.78 / 1.21 / 1.64 s. End card at 31.4 s: "YOUR TURN / Comment your number." with
numbered 01–07 list and music credit; fades to black over the last 0.45 s.

## GPU rendering rule

All 3D rendering happens on **Kaggle GPU** (`kaggle/kernel_template.py`, pushed as script kernels via
`kaggle/make_kernel.py`) or **Google Colab GPU** (`kaggle/petrichor_colab.ipynb`). Cameron's PC and this
cloud workspace never render 3D frames. Local/CPU work is limited to:
- building the audio edit (`scripts/audio_build.py`),
- scene build checks in Blender without rendering (`--mode check`),
- finishing, typography, crossfades, end card, stills and encoding (`scripts/petrichor_gfx.py`, `scripts/petrichor_post.py`).

The renderer is `scripts/petrichor_render.py`:
```bash
# Kaggle probe job (3 full-size QC stills per scene, final settings)
python3 kaggle/make_kernel.py --mode probe --tag probe01 --scenes all \
  --out /tmp/petrichor/kjobs/probe01 --push --slug petrichor-probe-01

# Kaggle final job (158 frames per scene = 150 + 8 crossfade handles)
python3 kaggle/make_kernel.py --mode final --tag final_a --scenes asphalt,soil,porch \
  --out /tmp/petrichor/kjobs/final_a --push --slug petrichor-final-a --timeout 39600
```
Inside the kernel: downloads Blender 4.5.3 LTS, extracts the embedded scripts, fetches the CC0 Poly Haven
assets with `scripts/fetch_assets.py`, runs a build check, renders with Cycles on the GPU (CUDA/OptiX,
OpenImageDenoise, AgX Medium High Contrast, 1080×1920), and zips the outputs under `/kaggle/working`.

Google Colab path (used for this render; Kaggle GPU stayed `QUEUED`): open `kaggle/petrichor_colab.ipynb` on a
T4 GPU runtime. Cell 3 clones this repo (branch `BRANCH`, default `freebuff/f70cff4242a64d9e87e44235`; it fetches
and checks out the latest commit when `/content/petrichor_repo` already exists), installs Blender 4.5.3 LTS and
the CC0 assets. Cell 4 reads `kaggle/colab_run.json` from the repo when present, so a run is configured from git
(`MODE`, `SCENES`, `FRAMES`, `SAMPLES`, `FAST`, `ADAPTIVE`, `CHUNK`, `SKIP_CHECK`, optional `JOBS` frame ranges)
and started with **Run all**; it then zips every probe scene (`petrichor_probe_<scene>…zip`) or every 40-frame
final chunk (`frames_<scene>_<start>-<end>.zip`) and uploads the zip to `envs.sh` (catbox and litterbox are
tried first but refuse uploads from Colab). Zips up to 1.9 MB go up as one file and print `XFER <zip> <url> <MB>`;
larger zips are split into parts under 1.9 MB (`envs.sh` rejects files over 2 MiB) and print
`XPARTS <zip> <count> <url> …`. The parts are downloaded here, concatenated, zip-tested and unzipped into
`renders/probes/` or `renders/frames/<scene>/`. Google Drive OAuth could not be completed from this cloud
browser (Google asked for phone verification), so `USE_DRIVE` is `False` and `envs.sh` is the transport.

Fast final settings (verified by the probe rounds, see `qa/qc_rounds.md`): `SAMPLES = 14` (global `--samples`),
`FAST = True` → `--no-mblur --volume-fast` = no motion blur (drop meshes are already elongated streaks), coarse
volume steps (48 max steps, rate 2.5), fewer light paths (max 5 / diffuse 2 / glossy 3 / transmission 5 /
transparent 8) and the FAST OIDN prefilter, `ADAPTIVE = 0.08` with min 8 samples. On the T4 this gives
11–14 s per frame for scenes 1–6 and 18–22 s for steam at full 1080×1920; the default 72–88 samples with
motion blur took 60–170 s per frame.

## Finishing, encode and delivery (CPU only)

```bash
# typography / end-card previews from probe stills
python3 scripts/petrichor_post.py --mode probe --probe-dir renders/probes

# final master + 720x1280 review + stills + QC frames + contact sheet
python3 scripts/petrichor_post.py --mode full \
  --renders renders/frames --audio audio/letgo-slowed-reverb-35s.wav \
  --out final --stills stills --qa qa
```
- Timeline: 7 × 150 frames; 8-frame linear-light crossfade at each boundary using the previous scene's
  handle frames 151–158; final fade to black over the last 14 frames.
- Finishing: gentle highlight bloom, mild S-curve, warm highlights / cool shadows, soft vignette, fine animated grain,
  light unsharp mask. Typography and end card are drawn after grading so text stays crisp.
- Master: H.264 High, yuv420p, 1080×1920, 30 fps, CRF 19, preset slow, AAC 256 kbps 48 kHz, `+faststart`.
  CRF 19 measures about 20 Mbps on the busiest forest/window frames and keeps the 35 s master around 80–90 MB,
  inside the <100 MB check in `scripts/qa_video.py` and GitHub's 100 MB file limit (CRF 15 gave ~40 Mbps,
  about 160 MB).
- Review: 720×1280 H.264 CRF 22 + AAC 128 kbps.

## Audio

`audio/letgo-slowed-reverb-35s.wav` (48 kHz / 24-bit stereo, 35.0 s, measured about −14.0 LUFS, true peak
about −1.9 dBFS; `audio/music_edit_report.json`) is a slowed (0.82×) + warm hall reverb edit of
"Let Go (feat. Veronika Redd)" by Ark Patrol, rebuilt by `scripts/audio_build.py`.

**Rights:** the recording is a third-party commercial track and is **not claimed as cleared**. It is used because
Cameron asked for it. All rights remain with Ark Patrol, Veronika Redd, Heroic Music Group and partners. For
publishing, add the licensed sound from the YouTube Shorts music library if available (for example the official
"Let Go (Slowed to perfection)" or a licensed "Let Go" sound), or keep the credit and accept a Content ID claim.
The end card and description both credit the track.

## Assets and licences

- **Poly Haven (CC0 1.0):** 16 textures, 7 HDRIs and 10 glTF models, downloaded at runtime by `scripts/fetch_assets.py`
  (2k textures/HDRIs, 1k–2k models). Full list in `final/credits.md`.
- **Fonts (SIL OFL 1.1):** Archivo, Barlow Condensed, Instrument Serif, IBM Plex Mono — copied from `video/beds-remake/fonts/`
  with their licence files into `fonts/`.
- **Original procedural content:** peonies, leaves, beads, splash/ripple/drip meshes, rain, steam volumes, room, porch,
  trees, bench, garden props, water materials and all lighting/cameras.

## Folder layout

```
video/petrichor/
  README.md  script.md  credits.md  description.txt  tags.txt  title.txt  metadata.json   (posting kit also in final/)
  audio/           35 s edit (wav/mp3), waveform, spectrogram, build report
  fonts/           OFL fonts used by the overlay
  kaggle/          kernel_template.py, make_kernel.py, petrichor_colab.ipynb
  scripts/         petrichor_lib.py, petrichor_scenes.py, petrichor_scene_*.py, petrichor_render.py,
                   fetch_assets.py, audio_build.py, petrichor_gfx.py, petrichor_post.py, package_metadata.py
  renders/         GPU outputs (not committed): probes/, frames/
  qa/              qc_rounds.md, overlay probe sheets, final frames, contact sheet, video QA report
  stills/          cover + clean/graded full-size stills for all 7 scenes
  final/           master, review, posting kit, video_qa_report.json
```

## Final render log

Settings: 14 samples, FAST pass (`--no-mblur --volume-fast`), adaptive sampling 0.08, 1080×1920, OIDN denoise,
158 frames per scene (150 timeline frames + 8 crossfade handles), on Google Colab T4 GPUs in chunks of 40 frames.

| Scene | Per-frame GPU time | Frames collected | Status |
|-------|--------------------|------------------|--------|
| 01 asphalt | 10.4–12.4 s | 158 / 158 | done |
| 02 soil | 11.4–13.1 s | 158 / 158 | done |
| 03 porch | 12.2–14.2 s | 158 / 158 | done |
| 04 forest | 12.6–14.7 s | 158 / 158 | done (2027-01-01, Colab T4) |
| 05 window | 13.0–14.8 s | 158 / 158 | done (2027-01-01, Colab T4) |
| 06 petals | 11.4–13.5 s | 158 / 158 | done (2026-12-31, Colab T4) |
| 07 steam | 18.7–22.7 s | 80 / 158 | frames 1–80 done (2027-01-01, Colab T4); 81–158 pending: the T4 session disconnected at 17:17 UTC on quota and Colab refused a new GPU ("usage limits"); Kaggle batch jobs still queued. The timeline reads steam frames 1–150 only (151–158 are crossfade handles for a next scene, and steam is last), so the resume config `JOBS=steam:81-150` in `kaggle/colab_run.json` renders the 70 frames still needed. |

Transport: each 40-frame chunk is zipped on the Colab VM and the zip is split into parts under 1.9 MB
(`envs.sh` rejects files over 2 MiB). Part URLs come back as `XPARTS <zip> <count> <url> …`; the parts are
downloaded, concatenated, checked with `zipfile.testzip()` and unzipped into `renders/frames/<scene>/`.
The CPU finishing pass, video QA and QuickShare upload run after all seven scenes are collected.

2027-01-01 Colab T4 run (config B, `window,forest,steam`): setup ~2.5 min; window 13.0–14.8 s/frame, forest
12.6–14.7 s/frame, steam 18.7–22.7 s/frame. Steam chunks 1–40 and 41–80 were collected; the VM disconnected
at steam frame 102/120 and the next connect was refused with Colab's GPU usage limit, so steam 81–150 (the 70
frames the timeline still needs) are re-rendered by the `JOBS` resume config on the next GPU session (Colab
after the quota resets, or Kaggle when the queued kernels start).

CPU post checks made while waiting (2027-01-01): partial clips encoded with `--mode full --partial` over
forest + window (t 15.0–25.0 s) and over steam frames 1–80 with the end card (t 30.0–32.67 s). Graded frames
at 15.40 s, 20.40 s, 30.40 s, 31.13 s and 31.73 s were viewed; the new scenes match the warm cozy grade and the
end card is legible. CRF check: 5 s of forest at CRF 19 = 20.2 Mbps (~88 MB for 35 s); CRF 15 gave 39.8 Mbps
(~160 MB), so the post default is now CRF 19.

## Repo and PR

Source lives on branch `freebuff/f70cff4242a64d9e87e44235` in
`cameronorr2011-beep/website` with a pull request to `main`. No `AGENTS.md` exists in this website repo;
the workflow followed the current voidbuilds `AGENTS.md` (music licensing notes, Kaggle-then-Colab GPU order,
hyperrealism checklist and recursive video QC loop).
