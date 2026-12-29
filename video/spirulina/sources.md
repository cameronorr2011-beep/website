# Spirulina advert — sources, licences and credits

Every asset in this film is made for it, taken from this website under its own open licence, or released under CC0 / Apache-2.0 / SIL OFL. No third-party music, no stock footage, no AI video generators.

## Voice (text to speech)

| Item | Detail |
| --- | --- |
| Engine | **Kokoro-82M** (v1.0 ONNX build via `kokoro-onnx`), running locally on CPU |
| Licence | **Apache-2.0** (model weights and inference code) — commercial use allowed |
| Voice | `am_michael` (US English, male), speed 0.95 |
| Files | `audio/kokoro/am_michael/*.wav` — 14 lines generated from `scripts/lines.py` with `scripts/tts_kokoro.py` |
| QA | Word timings aligned with `faster-whisper` (MIT) in `scripts/voice_timing.py` → `audio/vo_timing.json`. The finished mix was transcribed back by Whisper to check all 14 lines stay intelligible over the music and effects |

The voice is synthetic. It is not Cameron's voice, and the film says so in the end-card micro-copy ("Real facts. Illustrative 3D. Synthetic voice.").

## Music

| Item | Detail |
| --- | --- |
| Title | Original score for this advert (no title, no third-party samples) |
| Composer | Synthesised note by note in `scripts/score.py` (numpy additive piano, detuned saw strings, sub bass, synthesised kick/clap/snare/hats, risers, impacts, convolution reverb) |
| Licence | Original work made for this project — **no licence or attribution needed** |
| Tempo / key | 96 BPM, A minor resolving to C major; bar = 2.5 s, grid origin 1.60 s; drop on bar 15 at **36.60 s**; final resolve on bar 23 at **56.60 s** |
| Output | `audio/music.wav` (48 kHz stereo, −14 LUFS) |
| Note | Same skeleton and instrumentation as the Freebuff film, with a different random seed (`916`) so every note is new. Music in `.assets/music` was **not** used. |

## Sound effects

Freesound items from the project asset library (`.assets/sfx/freesound`, not committed). All **CC0 1.0** (public domain, attribution optional — credited here).

| ID | Title | Author | Licence | Used for |
| --- | --- | --- | --- | --- |
| 754422 | [Deep Cinematic Impact 3](https://freesound.org/people/zazz.sound.design/sounds/754422/) | zazz.sound.design | CC0 1.0 | opening hit (0.02 s), drop (36.60 s), final resolve (56.60 s) |
| 685732 | [Long Hit Reverb](https://freesound.org/people/xkeril/sounds/685732/) | xkeril | CC0 1.0 | tail wash under the drop and the end card |
| 222493 | [Digital Data Whoosh](https://freesound.org/people/qubodup/sounds/222493/) | qubodup | CC0 1.0 | scene transitions (4.0, 8.1, 11.5, 18.3, 23.7, 31.9, 41.4, 47.4, 50.4, 53.9, 55.6, 60.2 s) |
| 830856 | [Whoosh Low](https://freesound.org/people/MeanRaccoon/sounds/830856/) | MeanRaccoon | CC0 1.0 | build cuts, montage cuts, circle wipe |
| 393811 | [Swish Single 4](https://freesound.org/people/deleted_user_6479820/sounds/393811/) | deleted_user_6479820 | CC0 1.0 | six rapid build flashes, word hits, card arrivals |
| 553077 | [Foley Camera Button](https://freesound.org/people/Nox_Sound/sounds/553077/) | Nox_Sound | CC0 1.0 | soft UI clicks (card landings, CTA) |

Synthesised in `scripts/mix.py`: notification dings (sine bells), kinetic-word ticks, two small blips.

## Photographs (real, unmodified apart from crop/rounding in the 2D cards)

All from the repository's `assets/real/` folder; credits as listed in `assets/real/CREDITS.md`. Photos are shown in the film and credited on screen and in the end-card line.

| File | Photo | Creator / credit | Licence | Source page | Where it appears |
| --- | --- | --- | --- | --- | --- |
| `spirulina-farm.jpg` | *Argagnon – Ferme de spiruline – 2* (open raceway ponds under a hoop house) | © Peter Potrowl | **CC BY-SA 4.0** | https://commons.wikimedia.org/wiki/File:Argagnon_-_Ferme_de_spiruline_-_2.jpg | meet (4.9–8.5), care card, build c1, systems "OPEN PONDS", montage LIGHT |
| `tubular-pbr.jpg` | *Tubular Photobioreactors* (rows of glass tubes) | AlgaEnergy | **CC BY-SA 4.0** | https://commons.wikimedia.org/wiki/File:Tubular_Photobioreactors.jpg | systems "CLOSED TUBES", montage GROWTH |
| `pbr-4000-igv.jpg` | *Photobioreactor PBR 4000 G IGV Biotech* | IGV Biotech | **CC BY-SA 3.0** | https://commons.wikimedia.org/wiki/File:Photobioreactor_PBR_4000_G_IGV_Biotech.jpg | build c5 ("HARVEST.") |

License texts: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ · CC BY-SA 3.0 https://creativecommons.org/licenses/by-sa/3.0/

Attribution: "spirulina-farm.jpg" by Peter Potrowl, CC BY-SA 4.0; "tubular-pbr.jpg" by AlgaEnergy, CC BY-SA 4.0; "pbr-4000-igv.jpg" by IGV Biotech, CC BY-SA 3.0. Each photo is shown as a rounded card inside this film; no other alteration was made.

## 3D plates and generated imagery

All 3D plates were built and rendered for this film (Blender 4.5.3, Cycles, 48 samples, OpenImageDenoise, AgX, 1080×1920). They are **illustrations**, not photographs of a real farm.

| Plate | What it shows | Sources / assets | Notes |
| --- | --- | --- | --- |
| `micro` | Macro helix filaments and bubbles in deep emerald water (hook, 0.00–4.20 s; also inset in meet/care) | `scripts/shot_micro.py` — original procedural scene | Stylised cyanobacterium filaments (helical Arthrospira form). |
| `pond` | Sunrise raceway farm with paddle wheel, hoop house, tanks, cabin and hills (24.00–32.00 s) | `scripts/shot_pond.py` — original scene; sky from Poly Haven **Belfast Sunset (pure sky) 8K HDRI**, CC0 1.0 (https://polyhaven.com/a/belfast_sunset_puresky); `.assets/hdri/polyhaven/belfast_sunset_puresky_8k.hdr` | An idealised farm, not a real site. |
| `reactor` | Glossy closed photobioreactor with glowing green culture (36.60–41.80 s; also montage card) | `scripts/shot_reactor.py` — opens `assets/algaephyte-pbr/algaephyte-pbr-1.blend` (the project's own PBR-1 model) and adds halo, rim lights, bubbles and camera | **Algaephyte PBR-1 is a 20 L research concept** (see `algaephyte/pbr/index.html`: "Research concept"), not a validated product for sale. Labelled as a freestanding illustration of "careful control", not as a commercial product. |
| `powder` | Spoon resting in a dish of deep green spirulina powder (47.62–50.70 s; build flash) | `scripts/shot_powder.py` — original procedural scene | Styled illustration; on-screen tag reads "ILLUSTRATIVE 3D RENDER". Not a product photo. |
| `logo` | Extruded deep-green "SPIRULINA" wordmark on a dark mirror floor with a glowing helix above (56.60–60.20 s + hold) | `scripts/shot_logo.py`; wordmark curve set in Anton and converted to a bevelled mesh | Anton is SIL OFL 1.1, so the 3D wordmark can be used commercially. |

The `SPIRULINA` 2D wordmarks in `assets/wordmark_*.png` were generated for this film with `scripts/make_wordmark.py` (Anton, OFL).

## Fonts

All fonts in `video/spirulina/fonts/` are **SIL Open Font License 1.1** and are committed with their OFL licence texts where available.

| File(s) | Family | Where from | Licence |
| --- | --- | --- | --- |
| `Anton-Regular.ttf` | Anton | Google Fonts / copied from `video/best-free-ai-providers/fonts` | SIL OFL 1.1 |
| `BarlowCondensed-Bold.ttf`, `-Black.ttf`, `-Medium.ttf` | Barlow Condensed | Google Fonts / copied from `video/best-free-ai-providers/fonts` (OFL texts alongside) | SIL OFL 1.1 |
| `Archivo-Bold.ttf`, `-SemiBold.ttf`, `-Medium.ttf`, `-Black.ttf` | Archivo | Static instances made with fontTools from `tools/algaephyte-pbr/fonts/Archivo[wdth,wght].ttf` (OFL) | SIL OFL 1.1 |
| `InstrumentSerif-Regular.ttf`, `InstrumentSerif-Italic.ttf` | Instrument Serif | Google Fonts | SIL OFL 1.1 |
| `IBMPlexMono-Medium.ttf` | IBM Plex Mono | Google Fonts | SIL OFL 1.1 |

## Claims used in the film

All factual statements and numbers come from the Orr Biologicals articles in this repository; nothing is invented. Sources were checked on 2026-12-29.

| Line / on-screen fact | Source text | Where |
| --- | --- | --- |
| "Meet Spirulina: a cyanobacterium that farms light." | "'Spirulina' is really Arthrospira, a cyanobacterium (a prokaryote)… It uses the blue pigment phycocyanin (about 10–20% of dry weight) to harvest light." | `blog/spirulina-is-a-cyanobacterium.html` |
| "Feed it light and bicarbonate, and it grows." | "Zarrouk's medium is built on about 16.8 g/L sodium bicarbonate: carbon source and pH buffer." Light provides the energy. | `blog/zarrouk-medium-and-nutrients.html`, `blog/light-temperature-mixing.html` |
| "A farm keeps the water warm, mixed, oxygenated, and rich in nutrients." | "Spirulina grows well between about 30 and 37°C, and many strains grow fastest near 35°C." "Gentle mixing keeps filaments suspended, brings nutrients to the cells and removes excess oxygen." | `blog/light-temperature-mixing.html` |
| "Warm water · 30–37 °C" (cards and chips) | "Temperature: about 30–37°C, often best near 35°C." (A starting culture is also given as about 30–35°C.) | `blog/light-temperature-mixing.html`, `blog/how-to-start-home-spirulina-culture.html` |
| "Open ponds. Closed tubes. Careful control." / "OUTDOORS OR INDOORS" | "Open ponds expose the culture to the outdoors… Closed systems offer more options for containment and control, but they add construction, cleaning and running costs." "At commercial scale, algae grow in glass tubes… tubular photobioreactors." | `photobioreactors/index.html`, `index.html` |
| "At sunrise, light reaches every channel." / "Paddle wheels keep the culture moving." | Generic description of how a raceway pond works; paddle wheels circulate the culture. No specific farm, pond count or site data is claimed. | Illustrative; see `photobioreactors/index.html` on mixing |
| "Carbon in · oxygen out" / "Oxygen released" | Photosynthesis uses CO2/bicarbonate and releases oxygen; gentle mixing removes excess oxygen. | `blog/light-temperature-mixing.html` |
| "A protein-rich food, dried to a powder." + "60–70% protein by dry weight" | "Nitrogen, as nitrate at about 2.5 g/L, supports the 60–70% protein content." | `blog/zarrouk-medium-and-nutrients.html` |
| "Phycocyanin 10–20% dry weight" (ask section chip) | "phycocyanin (about 10–20% of dry weight)" | `blog/spirulina-is-a-cyanobacterium.html` |
| "Harvest is simple. Strain. Rinse. Dry." | "Harvesting Spirulina is low-tech." | `blog/harvesting-and-using-fresh-spirulina.html` |
| "MESH OPENINGS: 20–50 µm" | "Harvest on a mesh with 20–50 µm openings. Rinse the paste with clean water to remove alkaline salts." | `blog/harvesting-and-using-fresh-spirulina.html` |
| "Fresh spirulina is perishable. Drying helps it keep." | "Treat fresh paste as perishable: refrigerate it, use it within 1–2 days… or dry it at low temperature (heat damages some phycocyanin) or freeze it for longer storage." | `blog/harvesting-and-using-fresh-spirulina.html` |
| "Warm water. Alkaline pH. Soft, steady light." | "It grows best near pH 9.5–10.5." Light about 100–250 µmol/m²/s at the surface; more than that can cause photoinhibition. | `blog/spirulina-is-a-cyanobacterium.html`, `blog/light-temperature-mixing.html` |

Supporting copy written for this edit (not factual claims): "A SPIRULINA FARM", "Warm. Alkaline. Alive.", "ALKALINE WATER", "THE ONLY FOOD IT NEEDS", "Balance is everything.", "WHAT A FARM DOES", "WHAT A FARM USES", "GROWN BY LIGHT", "OUTDOORS OR INDOORS", "THE QUESTION", "A MICROALGAE FARM", "Explore the farm at orrbiologicals.com", "Real facts. Illustrative 3D. Synthetic voice." "The only food it needs" is a simplification for pacing: light is its energy source, while bicarbonate supplies carbon and nutrients supply nitrogen and trace metals.

The film makes **no medical or health claims** and gives no dosage, cure or treatment statement. "Protein-rich food" and the protein/phycocyanin percentages describe composition only.

## Software and services

- **Blender 4.5.3 LTS** (GPL-3.0) — 3D scenes, rendered with Cycles on CPU, 48 samples + OpenImageDenoise, AgX view transform.
- **FFmpeg 7.0.2** (LGPL/GPL build with libx264 and AAC) — H.264/AAC encode.
- **Python**: Pillow, numpy, scipy, soundfile, pyloudnorm, faster-whisper, kokoro-onnx, fontTools (open source).
- **Google Drive** — review copies of the finished film only.

## Note on the earlier films and pages

- The film is a companion to the Freebuff advert in `video/freebuff/` and reuses its editing system, palette and score structure, but every scene, line, 3D plate, voice file, music seed and encoded frame here was made for Spirulina.
- No third-party trademarks, brand names or logos appear in the film apart from the open-licensed fonts listed above.
