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

Google Colab path: open `kaggle/petrichor_colab.ipynb` in Colab, set the runtime to T4 GPU, edit the config
cell (`MODE`, `SCENES`, `FRAMES`, `SAMPLES`, `FAST`, `CHUNK`), and run the cells. It mounts Google Drive first,
clones this repo (the PR branch, then `main` as fallback), downloads Blender and the CC0 assets, and renders the
chosen scenes. Every probe scene is zipped as `petrichor_probe_<scene>.zip` and every 40-frame final chunk as
`frames_<scene>_<start>-<end>.zip`; each zip is copied to **My Drive / Petrichor short / colab_out /** as soon
as it is ready. Final chunks already on Drive are skipped, so a new session resumes where the last one stopped.
`FAST = True` adds `--no-mblur --volume-fast`; `SAMPLES` overrides the per-scene samples for a faster final pass.

## Finishing and encode (CPU only)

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
- Master: H.264 High, yuv420p, 1080×1920, 30 fps, CRF 15, AAC 256 kbps 48 kHz, `+faststart`.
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

## Repo and PR

Source lives on branch `freebuff/f70cff4242a64d9e87e44235` in
`cameronorr2011-beep/website` with a pull request to `main`. No `AGENTS.md` exists in this website repo;
the workflow followed the current voidbuilds `AGENTS.md` (music licensing notes, Kaggle-then-Colab GPU order,
hyperrealism checklist and recursive video QC loop).
