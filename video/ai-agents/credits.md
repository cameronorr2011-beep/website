# Credits and licences — "Prompt Engineering Is Dead. Context Engineering Is Next."

Film: **How AI agents actually work: tools, memory and the loop** (Cameron Orr, 9:16, 88.2 s, 30 fps).
All 3D, writing, narration and edit are original. The music is a real, released track under Creative Commons BY 4.0 (credit below). Real footage and sound effects are used under the licences listed below; nothing is used without a recorded licence.

## Real footage

| # | Used at | Clip (as published) | Author / publisher | Licence | Link |
|---|---------|---------------------|--------------------|---------|------|
| 1 | 0:00.0–0:00.8 | "Dell laptop keyboard mouse 02" (macro keycaps, blue backlight) | Suyash.dwivedi, Wikimedia Commons | CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/) | https://commons.wikimedia.org/wiki/File:Dell_laptop_keyboard_mouse_02.webm |
| 2 | 0:05.6–0:07.2, 0:42.8–0:44.3 | "Developer typing code on multiple monitors" (Pexels video 36328529) | Pexels contributor (uploader name not exposed by the Pexels download endpoint; page below) | Pexels License (https://www.pexels.com/license/) | https://www.pexels.com/video/36328529/ |
| 3 | 0:10.2–0:11.8, 0:27.0–0:28.8 | "Programmer typing code on a laptop" (Pexels video 39006644) | Pexels contributor (page below) | Pexels License (https://www.pexels.com/license/) | https://www.pexels.com/video/39006644/ |
| 4 | 0:11.8–0:13.4, 0:31.6–0:33.4, 1:00.6–1:02.9, 1:16.2–1:17.6 | "Computer code running on screen" (Pexels video 6804117) | Pexels contributor (page below) | Pexels License (https://www.pexels.com/license/) | https://www.pexels.com/video/6804117/ |
| 5 | 0:13.4–0:16.0, 1:19.0–1:20.4 | "Staubli TP80 pick and place.ogv" (Staubli TP80 robot pick-and-place) | no_kids_for_dads (via Wikimedia Commons) | CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/) | https://commons.wikimedia.org/wiki/File:Staubli_TP80_pick_and_place.ogv |
| 6 | 0:16.0–0:18.3, 0:47.3–0:50.7, 1:09.6–1:13.2, 1:17.6–1:19.0 | "OSIRIS-REx: Science Operations Center" (GSFC_20200709_M13657_OREx_SOC) | NASA Goddard Space Flight Center | Public domain (NASA media usage guidelines) | https://images.nasa.gov/details/GSFC_20200709_M13657_OREx_SOC |
| 7 | 0:18.3–0:20.6, 0:22.6–0:24.2, 0:33.4–0:35.3, 0:50.7–0:54.4, 1:06.1–1:07.4 | "Ames Research Center Unveils New Modular Supercomputing Facility" (ARC-20190821-AAV3214-ModularSupercomputer-BRollResource-NASAWeb): rack aisle, circuit boards, cabinet cabling | NASA Ames Research Center | Public domain (NASA media usage guidelines) | https://images.nasa.gov/details/ARC-20190821-AAV3214-ModularSupercomputer-BRollResource-NASAWeb |
| 8 | 0:38.4–0:39.6 | "NASA's Mission Control of the Future" (MCC_Of_The_Future_YouTube): mission control room and Earth map wall | NASA Johnson Space Center | Public domain (NASA media usage guidelines) | https://images.nasa.gov/details/MCC_Of_The_Future_YouTube |

Times are minutes:seconds in the final 88.2 s film. Pexels clips are cropped, graded and intercut; the Pexels License does not require attribution and forbids selling unaltered clips or implying endorsement by people or brands shown. Wikimedia Commons clips are cropped and graded (CC BY / CC BY-SA attribution and share-alike terms apply to the adapted clips). NASA footage is public domain and used without endorsement by NASA.

Downloaded but NOT used in the final cut: Pexels 9847377 ("City skyscrapers at night (drone)"), Wikimedia Commons "Baxter robot arms" video. They are not in the film.

## 3D (the agent machine)

- Every 3D shot was modelled, animated procedurally (no keyframes, no pre-made assets) and rendered by this project in **Blender 4.5.9 LTS (Cycles, CPU)**: 15 shots, 1,299 frames, 360x640 at 4 samples with OpenImageDenoise, upscaled 3x to 1080x1920 in the compositor. See README.md for the shot list and render log.
- Procedural PBR materials: concrete-block wall, concrete floor, dark wood, steel, brass, painted metal, rust. Image-based lighting from **Poly Haven** HDRIs (CC0 1.0): `studio_small_08` (2K). **Poly Haven** textures (CC0 1.0): `concrete_floor`, `concrete_block_wall`, `metal_plate`, `rusty_metal_02`, `dark_wood` (1K). https://polyhaven.com/
- Dust motes, plasma core, liquid, bubbles, tokens, overflow, steam, capsules, signage and text are original procedural geometry and shaders built in `scripts/aifilm/`.

## Narration

- Voice: **Kokoro-82M v1.0** (Apache-2.0), voice preset `am_fenrir`, speed 0.95, run locally through `kokoro-onnx`. 23 lines, 76.0 s of speech. Script: `scripts/lines.py` (original, written for this film).
- No cloud TTS, no cloned voice, no third-party voice actor.

## Music

**Music bed in the master and review copy:**

> "Rising Game" Kevin MacLeod (incompetech.com)
> Licensed under Creative Commons: By Attribution 4.0 License
> http://creativecommons.org/licenses/by/4.0/

- Artist: Kevin MacLeod. Title: "Rising Game" (ISRC USUAN1100593, 2009). Genre: Soundtrack (bass, brass, percussion, choir, guitar, strings, pipe organ). 112 BPM, 1:52, described by the author as "Dark piece in 2 roughly equal main parts. Gets progressively more exciting."
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ . It allows commercial reuse, editing and use on YouTube and Instagram if the credit above is given. The credit appears in the description and in this file.
- Source: https://incompetech.com/music/royalty-free/mp3-royaltyfree/Rising%20Game.mp3 (catalogue: https://incompetech.com/music/royalty-free/music.html , search "Rising Game").
- Edit in this film (`scripts/prep_music.py`): starts at 0:18.0 of the track, runs 88.2 s to the track's own outro, 0.30 s fade in, 1.60 s fade out, 35 Hz high-pass, stem at -17.0 LUFS. In the mix (`scripts/mix_agents.py`) it is ducked under the narration by about 10 dB and the full mix is mastered to -14.0 LUFS.
- Not used: the earlier original synthesised score (`scripts/score_agents.py`, 100 BPM, generated in Python) was replaced by the real track above. The script stays in the repo as an alternate bed, cleared as original work.
- Trending songs: no chart or trending commercial track is used. Those songs are licensed only inside the YouTube Shorts and Instagram Reels music libraries and cannot be baked into an exported MP4. If a trending sound is added in the app at posting time, the platform replaces or layers the audio from its own library.
- Sound design: original Python synthesis (blips, ticks, servo whir) plus **Freesound CC0 1.0** clips: `754422` deep cinematic impact, `685732` long hit reverb, `222493` digital data whoosh, `393811` swish single 4, `432432` Cherry MX Brown mechanical keyboard. https://freesound.org/

## Typefaces

- Anton, Barlow Condensed, Archivo, IBM Plex Mono and Instrument Serif, all under the SIL Open Font License 1.1 (font files and OFL licences come from the `cameronorr2011-beep/website` repo, `video/beds-remake/fonts/`).

## Software

- Blender 4.5.9 LTS (GPLv3), FFmpeg 7.0.2 (LGPL/GPL), Python 3.12 with NumPy, SciPy, Pillow, SoundFile, pyloudnorm, faster-whisper (CTranslate2), kokoro-onnx.
