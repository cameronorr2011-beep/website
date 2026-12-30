# Botryococcus braunii — the alga that makes oil (9:16 YouTube Short)

Client: Cameron Orr / Orr Biologicals (orrbiologicals.com). Format: YouTube Short, 1080×1920, 30 fps, 167.0 s (2:47), H.264 High + AAC stereo 48 kHz, −14 LUFS.
Hybrid look: ~55 % real openly licensed footage (15 clips, 23 uses) and ~45 % hyperreal illustrative 3D (Blender 4.5.3 Cycles, 6 original scenes, 1 835 unique frames, on-screen in 15 uses). Every 3D shot is labelled **"ILLUSTRATIVE 3D RENDER"**.

## Files

| File | What it is |
| --- | --- |
| `botryococcus-braunii-9x16.mp4` | **Master** — 1080×1920, 30 fps, H.264 CRF 21 / capped 4.0 Mbps (about 89 MB, fits GitHub < 100 MB), AAC 256k, faststart, title metadata |
| `botryococcus-braunii-9x16-review.mp4` | Review copy — 720×1280, CRF 27, AAC 160k |
| `cover-9x16.jpg` | Cover still, vertical — hook frame (0:01.2): "THIS GREEN POND SCUM / MAKES CRUDE OIL" over the 3D flask |
| `cover-9x16-alt.jpg` | Alternate vertical cover — title card (0:04.3) |
| `cover-16x9.jpg` | Cover still, 1280×720 — 16:9 band of the hook frame for YouTube/thumbnail reuse |
| `botryococcus-braunii-captions.srt` (`captions.srt`) | 103 karaoke cue captions (burned in; SRT is for reference/re-upload) |
| `description.txt` | Title, description with chapters, keywords, 10 hashtags, AI disclosure, footage credits, CTA |
| `credits.md` | Full source list: every clip with title/author/licence/URL, 3D scenes, voice, music, fonts, software, references |
| `research_notes.md` | Sourced facts used in the script, corrections, YouTube AI-disclosure policy notes |
| `qa/` | Encode report, EBU R128 loudness scans, spectrogram, waveform, Whisper round-trip, trend/candidate logs, round 1 + round 2 contact sheets (every 3 s), motion report |
| `scripts/` | Everything to reproduce: script/timeline, TTS, alignment, music edit + mix, 3D scenes, compositor, encoder, remux, QA |
| `audio/` | Voice lines (`kokoro/am_michael/`), word timings, `music.wav`, `mix.wav`, stems (`stems/` old score, `stems_trending/` new mix) |
| `raw/real/` | Source clips (transcoded) + `src/` originals, `previews/`, `footage.json`, `credits_footage.md` |
| `raw/music/` | `tracks.json` (title, artist, source URL, CC BY 4.0, attribution) + the three MP3s (gitignored, 31 MB; re-download from `tracks.json` URLs) |
| `fonts/` | OFL fonts copied from the spirulina master |

## Shot list (167.0 s)

| # | In (s) | Out (s) | Source | Kind | On screen |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.0 | 7.0 | `flask` 3D (bc_flask.py) | 3D | Hook: "THIS GREEN POND SCUM / MAKES CRUDE OIL" (0.3–2.8), then title "BOTRYOCOCCUS BRAUNII · THE ALGA THAT MAKES OIL" (2.85–6.9); golden oil droplets rise in the flask |
| 2 | 7.0 | 10.5 | `volvox_klepnev3` (Klepnev, CC BY 4.0) | Real | "30–40% OIL BY DRY WEIGHT / UP TO 75% REPORTED IN LAB" |
| 3 | 10.5 | 13.5 | `green_bubbly_liquid` (Mixkit) | Real | "30–40%" stat holds |
| 4 | 13.5 | 15.0 | `colonial_algae_klepnev` (Klepnev, CC BY 4.0) | Real | "30–40%" stat holds |
| 5 | 15.0 | 23.0 | `colony` 3D f1–240 (bc_colony.py) | 3D | "LONG-CHAIN LIQUID HYDROCARBONS / BOTRYOCOCCENES" → "1849 / NAMED BY KÜTZING" |
| 6 | 23.0 | 30.9 | `refinery_plant_night` (Mixkit) | Real | History chips "KUKERSITE · ESTONIA · ~460 Myr", "COORONGITE · AUSTRALIA" (fossil algal oil shales) |
| 7 | 30.9 | 35.0 | `scientist_microscope` (Mixkit) | Real | "AFTER THE 1970s OIL SHOCKS · U.S. AQUATIC SPECIES PROGRAM · 1978–1996 · 18 YEARS OF RESEARCH" |
| 8 | 35.0 | 39.5 | `power_plant_smoke` (Mixkit) | Real | Chips → "JAPAN KEPT THE RESEARCH GOING / ALGAL FUEL NEVER WENT AWAY" |
| 9 | 39.5 | 43.0 | `industrial_towers_steam` (Mixkit) | Real | "THE OIL WAS REAL. / THE ECONOMICS WERE NOT." |
| 10 | 43.0 | 46.0 | `pond_reflection` (Mixkit) | Real | "FRESH & BRACKISH / PONDS AND LAKES" |
| 11 | 46.0 | 48.0 | `water_drops_pond` (Mixkit) | Real | headline holds |
| 12 | 48.0 | 54.0 | `raceway` 3D (bc_pond.py) | 3D | "SLOW GROWTH · ONE DIVISION: 3 DAYS OR MORE" |
| 13 | 54.0 | 65.5 | `colony` 3D f241–585 | 3D | Biology callouts: "COLONY ~100–500 µm", "CELLS 8–16 µm", "OILY MATRIX", "HYDROCARBONS OUTSIDE THE CELL", "Sunlight and carbon dioxide" |
| 14 | 65.5 | 69.5 | `colonial_algae_klepnev` (Klepnev, CC BY 4.0) | Real | "TYPE A — C23–C31 · odd-chain alkadienes & alkatrienes" (real clip of other green microalgae, note on screen) |
| 15 | 69.5 | 73.5 | `desmid_klepnev` (Klepnev, CC BY 4.0) | Real | "TYPE B — C30–C37 · botryococcenes, cracked into fuel" |
| 16 | 73.5 | 77.5 | `closterium_parvulum` (Mikhaltsov, CC BY 4.0) | Real | "TYPE L — C40 · lycopadiene → lubricant, jet fuel" |
| 17 | 77.5 | 83.5 | `oscillatoria_gleocapsa` (BCC, CC0) | Real | "THREE TYPES: A · B · L · PROPOSED AS 3 SEPARATE SPECIES" |
| 18 | 83.5 | 85.5 | `spirulina_farm` src 33.0 (AADN Com, CC BY 3.0) | Real | "GROW IT. / THEN GET THE OIL OUT." |
| 19 | 85.5 | 99.5 | `pbr` 3D f1–420 (bc_pbr.py) | 3D | "PHOTOBIOREACTOR — PUMPS KEEP THE CULTURE MOVING" (two rotating impellers, finned motor, coupling guard, flanges, valve, bubbles); steps "01 CONCENTRATE · 02 DEWATER · 03 EXTRACT" + pill "SOLVENTS · PRESSURE · ELECTRIC PULSES" |
| 20 | 99.5 | 101.3 | `lab_mixing_liquids` (Mixkit) | Real | Steps hold |
| 21 | 101.3 | 108.0 | `refinery` 3D f1–200 (bc_refinery.py) | 3D | "HYDROCRACKING — HYDROGEN + CATALYST" |
| 22 | 108.0 | 110.5 | `industrial_towers_steam` src 16 (Mixkit) | Real | "1982 · HYDROCRACKING TEST" |
| 23 | 110.5 | 118.5 | `fuel` 3D f1–240 (bc_fuel.py) | 3D | "1982 · HYDROCRACKING TEST" tiles 67 % gasoline / 15 % jet fuel / 15 % diesel; footnote Hillen et al. 1982, natural bloom oil, fractions of the distillate |
| 24 | 118.5 | 121.5 | `refinery_plant_night` src 8 (Mixkit) | Real | "SCALE — SLOW GROWTH · COSTLY HARVEST" |
| 25 | 121.5 | 124.5 | `power_plant_smoke` src 12 (Mixkit) | Real | "SCALE" holds |
| 26 | 124.5 | 128.3 | `lab_mixing_liquids` src 7 (Mixkit) | Real | "SO WHERE DOES IT STAND? — RENEWABLE FUELS · SPECIALTY CHEMICALS — high-value products." |
| 27 | 128.3 | 132.0 | `oooze_bioreactor` (Studio Theresa Schubert, CC BY 3.0) | Real | "BUT: CONTAMINATION IS COMMON · HARVEST COSTS MORE THAN PETROLEUM" |
| 28 | 132.0 | 136.0 | `spirulina_farm` src 30 (AADN Com, CC BY 3.0) | Real | "BUT:" hold |
| 29 | 136.0 | 140.5 | `industrial_towers_steam` src 16 (Mixkit) | Real | "$59–186 PER BARREL · ALGAL OIL ESTIMATE (1995) · vs under $20 for crude petroleum" |
| 30 | 140.5 | 145.6 | `refinery` 3D reuse f1–153 | 3D | "2022 · EXXONMOBIL ENDED ALGAE BIOFUEL FUNDING" |
| 31 | 145.6 | 152.0 | `scientist_microscope` src 8 (Mixkit) | Real | "A RESEARCH ORGANISM / NOT YET A COMMERCIAL FUEL CROP" |
| 32 | 152.0 | 158.0 | `flask` 3D reuse f30–209 | 3D | "BOTRYOCOCCUS BRAUNII / A MICROALGA THAT MAKES OIL" (music key lift to Starfire at 152.0) |
| 33 | 158.0 | 162.0 | `colony` 3D reuse f241–360 | 3D | "FOLLOW ORR BIOLOGICALS · ORRBIOLOGICALS.COM" — CTA lockup |
| 34 | 162.0 | 167.0 | `colony` hold f360, slow push | 3D | End card: ORR BIOLOGICALS, CTA pill, orrbiologicals.com, credits block (real footage / 3D / synthetic voice + music), Kützing 1849 footer |

Chapter markers in the chrome: 01 The Organism · 02 History · 03 Habitat · 04 Biology · 05 Refinement · 06 Outlook. Credit strip bottom-left on every real clip ("REAL FOOTAGE · author · licence"); "ILLUSTRATIVE 3D RENDER" tag on every 3D shot.

## Script / narration

26 lines, written from `research_notes.md` (`scripts/lines.py`). Cautious phrasing where the literature is uncertain: 30–40 % dry weight typical with up to 75 % in lab reports; "fossil algal oil shales" for kukersite/torbanite/coorongite (kukersite's main organic matter is now credited to *Gloeocapsomorpha prisca* — noted on screen); Race L = lycopadiene (C40), not reticulene; 1982 Hillen et al. yields are fractions of the distilled oil from a natural bloom; no cracking temperature is stated; "proposed as three separate species (2024)".

## Production pipeline

1. **Research** — `research_notes.md` (primary sources: GBIF, PubMed, OpenAlex, Wikipedia, journals; YouTube AI-disclosure policy).
2. **Real footage** — 24 clips considered, 15 used, all Wikimedia Commons or Mixkit with clear licences; Pexels/Pixabay returned HTTP 403 and were skipped; no YouTube download and no bot-evasion tool. No free-licence microscope clip of *B. braunii* itself exists, so the real microscope shots are labelled as other green microalgae and *Botryococcus* is shown as 3D.
3. **Voice** — Kokoro-82M (`am_michael`, Apache-2.0), speed 1.03, CPU; word timing by faster-whisper base.en (`audio/vo_timing.json`).
4. **Music** — three real CC BY 4.0 recordings by Scott Buckley, edited in `scripts/build_music_trending.py` (see "Music bed (2026-12-30)" below): Simulacra 0–83.7 s (hook, quiet break, rebuild), Ignis 83.66–152.56 s (drop at 83.5 s, drive through refinement/outlook), Starfire 100.0–115.2 s (key lift F → F♯, CTA, fade 164.0–167.0). The original synthesised score (`scripts/score.py`) is retired and kept for reference only.
5. **Mix** — `scripts/mix_trending.py` (adapted from `mix.py`): voice + new music bed with sidechain ducking (−5.7 dB, 0.52, under speech) + the same synthesised SFX (bus 0.80), loudness to −14.0 LUFS, CEIL 0.70. Master after AAC encode: −14.0 LUFS, LRA 2.6 LU, true peak −2.8 dBFS (`qa/ebur128_master_mp4.txt`).
6. **3D** — six original Blender scenes (flask, colony, raceway, PBR, refinery, fuel), Python-animated every frame, Cycles 4 spp, 396×704, **CPU only** (no GPU available in this cloud workspace: `nvidia-smi` missing; the Kaggle plugin can only list/pull kernels, not create/run one — the earlier T4 attempt in the spirulina chat stayed queued). Upscaled to 1080×1920 (Lanczos) and graded in the composite. Total 1 835 frames; render_seconds ≈ 7–15 s/frame on 4 vCPU.
7. **Composite** — `scripts/render.py`: timeline-driven (`scripts/timeline.py`), grade, vignette, film grain (4.4 real / 5.0 3D), top/bottom gradients, dark panels behind text, Anton/Archivo/Barlow/IBM Plex Mono type, karaoke captions, chapter chrome, 3D tag, credit strips, footnotes, cut flashes, fade in/out. 5 010 frames.
8. **Encode** — `scripts/assemble.py`: master CRF 21 with maxrate 4 000 k (auto-lowers rate if over 92 MB), review 720×1280 CRF 27, covers. Music swap of 2026-12-30: `scripts/remux_audio.py` copies the master video stream bit-exact (md5 `bfb5cd57d204d7a175dfe1fd866860e2` before and after), replaces audio with AAC 256k `alimiter=limit=0.80`, updates title/comment metadata, and re-encodes the review copy from the new master with the same 720×1280 CRF 27 / preset medium / profile high / level 3.1 / g60 / AAC 160k settings.

Reproduce (after installing deps in `/tmp/fbvenv` and Blender 4.5.3 in `/tmp/blender`):

```
cd video/botryococcus/scripts
python lines.py && python tts.py && python voice_timing.py        # voice + word timings
python build_music_trending.py && python mix_trending.py          # CC BY 4.0 music bed, mix, stems, loudness QA
python remux_audio.py                                             # audio swap on existing master + review (no frame re-render)
python score.py && python mix.py                                  # retired: original synthesised score (reference only)
python timeline.py && python extract_real.py                      # captions.srt, /tmp/bc/real/NN
python /tmp/bc/mkjobs.py && cat /tmp/bc/jobs.txt | xargs -P 4 -n 3 /tmp/bc/render_one.sh   # 3D -> /tmp/bc/out
python render.py frames --workers 4 --out /tmp/bc/final_frames    # composite 5010 frames
python render.py still --times 1.2,4.3 --out /tmp/bc/covsrc       # cover sources
python assemble.py                                                # master + review + encode_report.json
python qa_sheets.py --frames /tmp/bc/final_frames --out ../qa --prefix round3
```

## Flask v2 + end-card fix (in progress, 2026-12-30)

Cameron: the 3D flask was "blurry and fake", and chose the GPU route ("google collab").

**Done and verified on CPU probes** (540×960, 32 samples, `qa/flask_v2_probe_f0030.jpg`, `_f0120.jpg`, `_f0195.jpg`):
- `scripts/bc_flask.py` rebuilt. Real borosilicate glass shell with 2.8 mm wall and rolled lip, IOR 1.5, transmission 1, faint smear roughness; closed culture volume with a meniscus, green volume absorption + scatter (turbid suspension), 150 Botryococcus-like cell clusters and 380 single cells, oil droplets, bubbles, 400 condensation beads on the glass above the liquid line; white enamel graduation print (50/100/150/200 mL, `assets/flask/grad_print.png`) and a printed paper strain label (`assets/flask/label.png`, generated by `scripts/make_flask_textures.py`); Poly Haven CC0 wood bench (2k diffuse/rough/normal/disp) and studio HDRI; petri dishes, test tube rack with tubes, amber bottle, micropipette, stirring rod, marker; area/spot lights with Cycles shadow caustics (`is_caustics_light/caster/receiver`), 95 mm lens, f/18, 9-blade aperture, HDRI world for glass reflections. Camera push-in 0.61 → 0.50 m over 210 frames; no compositor glow (no soft bloom).
- `scripts/render.py`: end-card credit line changed to "Synthetic narration (Kokoro-82M, Apache-2.0). Music: 'Simulacra', 'Ignis' and 'Starfire' by Scott Buckley (CC BY 4.0)." (line 435); `BC_THREED` / `BC_REAL` env overrides added.
- `scripts/rebuild_flask_splice.py`: mechanics tested end-to-end with stand-in frames. It composites only frames 0–209 and 4862–5009, encodes them with the master settings, copies old frames 210–4861 bit-exact, joins with the concat demuxer and muxes the unchanged trending mix. Test output: 5010 frames, 167.000 s, 88.96 MB, frame positions 210–4861 identical to the old master (mean abs diff 0.00). Review copy 27.1 MB.

**Waiting on a GPU run** (not yet rendered):
- Kaggle: kernel saved as `cameronorrx/render-botryococcus-flask-gpu` (`kaggle/render_flask_gpu.py`), T4, 256 samples, 1080×1920, Blender 4.5.3 LTS downloaded in-kernel. Every run attempt was rejected by Kaggle: *"Maximum batch GPU session count of 2 reached"* (two other GPU sessions are active/queued on the cameronorrx account, not started here). No Kaggle GPU output yet.
- Colab: the cloud browser is signed out, so a Colab T4 run needs Cameron's Google sign-in. Notebook ready: `kaggle/botryococcus_flask_colab.ipynb`. Steps: open https://colab.research.google.com/github/cameronorr2011-beep/website/blob/main/video/botryococcus/kaggle/botryococcus_flask_colab.ipynb → Runtime → Change runtime type → T4 GPU → Save → Runtime → Run all → Allow Drive. It renders `flask` 1–210 and `colony` 0360, zips them, saves `botryococcus_out.zip` to My Drive and downloads it. ~30–90 min.
- Finish once the zip arrives: unzip to `/tmp/bc/out_new` (`flask/0001..0210.jpg`, `colony/0360.jpg`), then run `BC_THREED=/tmp/bc/out_new BC_REAL=/tmp/bc/real /tmp/fbvenv/bin/python scripts/rebuild_flask_splice.py --composite`, QA frames, loudness, update README/credits and the Drive folder.

## Music bed (2026-12-30) — replaced the synthesised score

Cameron asked for "real trending music, not synthetic crap". Recon that day on YouTube Music Trending 20 US, tokchart.com and TikTok Creative Center found only copyrighted chart songs (none licence-clear, none fit a 2:47 algae-to-oil science film); the YouTube Audio Library needs a login and Pixabay returned 403. Full log: `qa/music_trending_recon.md`. So the film now uses three **real, cleared recordings by Scott Buckley, CC BY 4.0**, level-matched and cut to the picture; this is **not** claimed as a TikTok/Shorts chart sound.

| Film (s) | Track | Source window | Role |
| --- | --- | --- | --- |
| 0.0–83.7 | **Simulacra** | 0.00–83.70 | Hook from frame 1 (percussion, timpani, arpeggiated synths, chugging guitar); quiet tense break ~36–43 s over "THE OIL WAS REAL. THE ECONOMICS WERE NOT." and habitat; rebuilds through biology |
| 83.3–152.2 | **Ignis** | 83.66–152.56 | Drop on the beat at 83.5 s ("05 REFINEMENT"); orchestra, children's choir, driving synth through reactor, hydrocracking, 1982 yield, scale, $59–186/barrel |
| 151.8–167.0 | **Starfire** | 100.00–115.20 | Key lift F → F♯ for the CTA at 152.0 s; own fade-out 164.0–167.0 |

0.40 s equal-power crossfades at 83.5 and 152.0 s; cues set to −17.0 / −16.0 / −14.5 LUFS in the bed (`qa/music_trending_edit.json`). Credits and required YouTube-description attribution: `credits.md` §4 and `description.txt` MUSIC CREDITS block.

**How candidates were checked** (20 recordings: 9 Scott Buckley, 11 Kevin MacLeod): librosa structure/tempo/key/loudness profile; **CLAP** (`laion/larger_clap_music_and_speech`) text-fit and mood scores on opening/loudest windows; **AST** AudioSet tags; targeted checks at the planned cut points and beat times; CLAP comparison of 17 candidate windows for the hook and the CTA (`qa/music_candidates_clap_ast.log`, `qa/music_trending_windows.log`, `qa/music_trending_recon.md`). Kevin MacLeod cues were rejected (dated synth/electronic character). This is model- and measurement-based listening, not a human listener.

## Test loop (2 rounds + final still checks)

Tools: vision review of contact sheets every 3 s (`qa/round1_*.jpg`, `qa/round2_*.jpg`, 56 frames each, 6×4 grid at 240×427), full-res stills at key beats, and a motion check (`qa/motion_report.json`): mean absolute luma difference between two composite frames 0.3 s apart inside every one of the 34 segments. All 34 segments have diff > 2.0 (range 2.4–34.6); real microscope clips are the lowest (slow subjects), 3D shots 4.2–11.6 while the camera moves; the biggest values are title/stat animations. This is an indirect motion check — no frame can be "still" if diff > 0, but it does not judge whether the motion looks natural.

**Before round 1 (probe stills while building)** — fixed: text overlapping between history chips and captions (timeline positions moved); missing dark panels behind text blocks (added `rounded_panel`); PBR impeller not readable (opaque dark culture) → culture made more transmissive/brighter, steel brighter, two small in-tube point lights, exposure −0.25 → −0.05, re-rendered from scratch (old frames deleted); font-string bug in endcard (`MONO` passed instead of `font(MONO, 20)`) crashed frames 162.0 s+ → fixed to `font(MONO, 20)`; `SHOTS["colony"]` 420→585 and `SHOTS["fuel"]` 210→240 so frames 421–585 and 211–240 exist (timeline needs them); endcard URL pill produced "ORRBIOLOGICALS.COM" and footer overflowed/duplicated → literal "ORRBIOLOGICALS.COM" via string, footer now `draw_text_fit`, credits box +26 px taller, removed unused author (Brandon Seah) from endcard credits.

**Round 1** (contact sheets round1_1..3, full 5010 frames):
1. First 2.85 s had no headline (caption only) → added hook headline event 0.30–2.80 s "THIS GREEN POND SCUM / MAKES CRUDE OIL" (86 px cream / 128 px gold), re-rendered frames 0–90.
2. Segment 17 (83.5–85.5 s) used `spirulina_farm` src 8.0 — very dark (mean luma 17) and unreadable under "GROW IT." → probed brightness per second; src 24.0 showed a French title card; **src 33.0** is a bright glass photobioreactor flask (luma 120), re-extracted real segment 17 only and re-rendered frames 2504–2565.
3. Checked and kept: pond reflection vertical clip (correct orientation, green pond); "HARVEST" steps overlay (legible on dark panels); end-card transition (clean).
4. Minor, accepted: ~1 s of refracted steam in `refinery` reads slightly stylised at full size but holds up at 1080×1920 with grain and grade; the "1982 · HYDROCRACKING TEST" callout ghost-fades for ~0.2 s across the 109 s cut.
5. 5-detail realism pass on the six 3D shots: (a) light behaves plausibly — warm key/cool rim, grow-light strip reflections on glass, flare on the refinery light; (b) material response — transmissive green culture with condensation beads, brushed steel and painted couplings, mylar/soil in the pond shot, glossy oil droplets; (c) geometry reads as real — flanges, bolts, ladders, railing, valve handle, beaker meniscus; (d) no tell-tale "floating" props — bases sit on the bench/ground with contact shadow; (e) motion — rising bubbles/droplets, turning impellers, steam drift, slow push-ins. Known soft spots: refinery steam spheres are soft-edged at full size; flask label text is a simple printed strip (no readable brand).

**Round 2** (after the two fixes; `qa/round2_*.jpg`, `qa/motion_report.json` refreshed): hook frame at 1.0 s shows the headline; segment 17 luma 17 → 120 with visible reactor glass; all other 32 segments unchanged; no new overlaps. No further render needed.

**Whisper round-trip on the final mix** (`qa/whisper_mix.txt` is the old synth-score mix; `qa/whisper_mix_trending.txt` is the new music mix): all 26 lines are recognised in order on both. Homophone slips are the same class as before — scientific names and a few ordinary words (new mix: "botryococcus brawnyine", "micro-alka", "botryococcynes", "Cukersight", "Corongae", "lycopaedien", "Type of" for Type A, "natural dune", "more than trolling", "or biologics"). Captions and on-screen spellings come from the script, not from Whisper.

**Audio checks — what is direct and what is indirect**: direct measurements: integrated loudness −14.0 LUFS (mix and master), LRA 2.6 LU, true peak −2.8 dBFS master / −3.1 dBFS mix, per-stem levels (VO −18.74, music bed −16.15, ducked music −21.05, SFX −23.68 LUFS before master gain), speech-to-music ratio during speech (median VO/music_duck 3.4 dB, vs 0.7 dB on the old synth mix), spectrogram and waveform images of the new master (`qa/audio_spectrogram_trending.png`, `qa/audio_waveform_trending.png`: audible quiet break ~36–42 s, section changes at ~84 s and ~152 s, no clipping, no silent gaps, clean fade to silence at 167.0 s); Whisper speech recognition of the new mix. Indirect / not checked: nobody listened with ears; voice naturalness, how the new music feels emotionally, sibilance, SFX balance and stereo image are **unverified by human listening** and should be checked by Cameron on speakers/phones before upload. No audio-language model reviewed the finished mix.

## YouTube metadata

Title, description with chapters, keywords, 10 hashtags and footage credits are in `description.txt`. Suggested Shorts title: "Botryococcus braunii: The Microalga That Makes Crude Oil | Algae Biofuel Explained". Pin a comment asking "Would you grow your own oil?" if wanted.

## What needs Cameron's decision / approval

1. **Synthetic voice** — it is Kokoro-82M `am_michael`, not Cameron's voice. Approve, or record a replacement and re-run `voice_timing.py`/`mix.py`/`render.py`.
2. **AI disclosure** — realistic-labelled 3D scenes were generated with AI/3D tools. YouTube Studio → Details/Attributes → "AI use" → the honest answer is **Yes** (altered or synthetic content that looks realistic); the film also says so on screen and in the description.
3. **"Real footage" caveat** — the real microscope clips show other green microalgae, not *B. braunii*; this is written on screen and in the description. If a real *B. braunii* clip is licensed later, swap it into the biology section.
4. **CTA wording / URL** — "FOLLOW FOR MORE REAL MICROALGAE SCIENCE" and "orrbiologicals.com". If the channel handle or a Shorts-specific landing page differs, changes are in `timeline.py` (events) and `render.py` (title pill, endcard).
5. **Cover choice** — `cover-9x16.jpg` (hook flask) is the default; `cover-9x16-alt.jpg` (title card) is the alternative; `cover-16x9.jpg` is for wide use.
6. **Music / trending audio** — the film now carries three real CC BY 4.0 Scott Buckley cues (Simulacra, Ignis, Starfire) instead of the synthesised score. **The CC BY 4.0 attribution block in `description.txt` (MUSIC CREDITS) must stay in the YouTube description.** These are cleared cinematic tracks, not a TikTok/Shorts chart sound: chart hits checked on 2026-12-30 were all copyrighted, so if reach matters more than the baked-in music, pick the trending sound in the YouTube app at upload time; the description credit still applies to the film audio.
7. **On-screen end-card line** — frames 162–167 s still read "original synthesised score" (burned into the picture from `render.py` line 434). The audio is now Scott Buckley's CC BY 4.0 music. Fix: change that one string and re-render the last 5 s (frames 4860–5010, needs the `colony` 3D frames regenerated); the text is accurate for nothing now, so it should be fixed before publishing if possible.
8. **Claims to re-confirm before publishing** — figures are sourced in `credits.md` §7; the one to watch is the $59–186/barrel estimate (1995, U.S. ASP context, Wikipedia summary of algal-fuel economics) and the 2022 ExxonMobil decision (Wikipedia, algae fuel).

## Known limits (stated plainly)

- No GPU: 3D was rendered on 4 vCPU at 396×704 / 4 spp and upscaled — fine at phone size, softer than the spirulina master's GPU renders if you zoom on a 1080×1920 monitor.
- No ear / human check: loudness, peaks, stems, CLAP/AST candidate scores, spectrogram and Whisper were checked; subjective audio quality of the new mix is untested by a listener. The CLAP/AST scoring is indirect and could not judge musical taste.
- End-card text caveat: the burned-in end card still says "original synthesised score" (see approvals item 7).
- Trending-audio limits: no live TikTok/Instagram sound chart is visible logged out; YouTube Audio Library needs a login; the three cues are licence-clear Scott Buckley recordings, not top-chart songs.
- No real *B. braunii* footage or real tubular-PBR footage was available under a clear licence; those moments are 3D, and labelled.
- No YouTube upload, no "flag as AI" promise, no bot-protection bypass: upload and the "AI use" answer are left to Cameron.
- Timing note: the rendered film is 2:47, inside the ≤ 3 min Shorts limit (2:50 target band 2:30–2:50).
