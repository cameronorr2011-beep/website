# Spirulina advert — sources, licences and credits

Every asset in this film is made for it, taken from this website under its own open licence, or released under CC0 / Apache-2.0 / SIL OFL. No third-party music, no stock footage, no AI video generators.

## Voice (text to speech)

| Item | Detail |
| --- | --- |
| Engine | **Kokoro-82M** (v1.0 ONNX build via `kokoro-onnx`), running locally on CPU |
| Licence | **Apache-2.0** (model weights and inference code) — commercial use allowed |
| Voice | `am_michael` (US English, male), speed 0.95 |
| Files | `audio/kokoro/am_michael/*.wav` — 14 lines generated from `scripts/lines.py` with `scripts/tts_kokoro.py` (unchanged in this cut) |
| QA | Word timings aligned with `faster-whisper` (MIT) in `scripts/voice_timing.py` → `audio/vo_timing.json`. The finished mix was transcribed back by Whisper to check all 14 lines stay intelligible over the music and effects |

The voice is synthetic. It is not Cameron's voice, and the film says so in the end-card micro-copy ("Real facts. Illustrative 3D. Synthetic voice.").

## Music

| Item | Detail |
| --- | --- |
| Title | Original score for this advert (no title, no third-party samples) |
| Composer | Synthesised note by note in `scripts/score.py` (numpy additive piano, detuned saw strings, sub bass, synthesised kick/clap/snare/hats, risers, impacts, convolution reverb) |
| Licence | Original work made for this project — **no licence or attribution needed** |
| Tempo / key | 96 BPM, A minor resolving to C major; bar = 2.5 s, grid origin 1.60 s; drop on bar 15 at **36.60 s**; final resolve on bar 23 at **56.60 s** |
| Output | `audio/music.wav` (48 kHz stereo, −14 LUFS) — unchanged in this cut |
| Note | Same skeleton and instrumentation as the Freebuff film, with a different random seed (`916`) so every note is new. Music in `.assets/music` was **not** used. |

## Sound effects

Freesound items from the project asset library (`.assets/sfx/freesound`, not committed). All **CC0 1.0** (public domain, attribution optional — credited here). The mix was not changed for the animated-3D cut.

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

All from the repository's `assets/real/` folder; credits as listed in `assets/real/CREDITS.md`. In this cut the photos appear only in the two 2D sections (Systems and Build), credited on screen in Systems and on the end-card line, and here.

| File | Photo | Creator / credit | Licence | Source page | Where it appears |
| --- | --- | --- | --- | --- | --- |
| `spirulina-farm.jpg` | *Argagnon – Ferme de spiruline – 2* (open raceway pond under a hoop house) | © Peter Potrowl | **CC BY-SA 4.0** | https://commons.wikimedia.org/wiki/File:Argagnon_-_Ferme_de_spiruline_-_2.jpg | Systems "OPEN PONDS" card; Build cut 1 ("A LIVING CROP.") |
| `tubular-pbr.jpg` | *Tubular Photobioreactors* (rows of glass tubes) | AlgaEnergy | **CC BY-SA 4.0** | https://commons.wikimedia.org/wiki/File:Tubular_Photobioreactors.jpg | Systems "CLOSED TUBES" card |
| `pbr-4000-igv.jpg` | *Photobioreactor PBR 4000 G IGV Biotech* | IGV Biotech | **CC BY-SA 3.0** | https://commons.wikimedia.org/wiki/File:Photobioreactor_PBR_4000_G_IGV_Biotech.jpg | Build cut 5 ("HARVEST.") |

License texts: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ · CC BY-SA 3.0 https://creativecommons.org/licenses/by-sa/3.0/

Attribution: "spirulina-farm.jpg" by Peter Potrowl, CC BY-SA 4.0; "tubular-pbr.jpg" by AlgaEnergy, CC BY-SA 4.0; "pbr-4000-igv.jpg" by IGV Biotech, CC BY-SA 3.0. Each photo is shown as a rounded card inside this film; no other alteration was made.

## Animated 3D sequences and generated imagery

All 3D imagery is **animated** and was built and rendered for this film (Blender 4.5.3, Cycles, 4 samples + OpenImageDenoise, AgX, 432×768 per frame on CPU, upscaled to 1080×1920 in the composite). Nothing in the film is a still 3D plate. All 3D sequences are **illustrations**, not photographs of a real farm, lab, reactor, dryer or product.

| Sequence | Frames | What it shows | Script | Notes |
| --- | --- | --- | --- | --- |
| `helix` | 129 | Jade helix tunnel with bubbles, twin thin strands, motes and bokeh (hook 0.00–4.30 s) | `scripts/a3d_helix.py` — original procedural scene | Stylised Arthrospira helix form; illustrative 3D. |
| `lab` | 224 | Cream gallery with three glass culture columns, rotating helices, rising bubbles (meet, 4.30–11.75 s) | `scripts/a3d_lab.py` — original procedural scene | Illustrative 3D; on-screen tag "ILLUSTRATIVE 3D RENDER". |
| `pond` | 240 | Sunrise raceway farm: nine ponds with vertex-animated water, four spoked paddle wheels with foam, hoop house, cabin, tanks, solar panels, hills (24.00–32.00 s) | `scripts/a3d_pond.py` — original procedural scene; sky from Blender's built-in Nishita physical sky | An idealised farm, not a real site. No HDRI file used. |
| `tubes` | 150 | Glass photobioreactor rack with flowing culture, bubbles, rotating helices and sliding light bands (drop, 36.60–41.60 s; Systems card; Build card) | `scripts/a3d_tubes.py` — original procedural scene | Stylised closed-tube illustration; not the Algaephyte PBR-1 model. |
| `dry` | 194 | Glass cyclone spray dryer with swirling powder grains, vortex ribbons, powder stream and stone dish with green mound (47.62–54.10 s; Build card) | `scripts/a3d_dry.py` — original procedural scene | Illustrative 3D of drying and powder; on-screen tag "ILLUSTRATIVE 3D RENDER". |
| `product` | 279 | Illustrative glass jar of green powder with gold lid, cream stone pedestal, twin helix, extruded "SPIRULINA" wordmark and 3D "DIETARY SUPPLEMENT" subtitle (54.10–63.40 s; dark teaser to 56.60, lit end card after) | `scripts/a3d_product.py`; label `assets/jar_label.png` built by `scripts/a3d_label.py` | **Not a real product, kit or packaging.** Label reads "SPIRULINA / ARTHROSPIRA PLATENSIS / SINGLE-INGREDIENT / DIETARY SUPPLEMENT / ILLUSTRATIVE 3D RENDER — NOT ACTUAL PACKAGING / NOT FOR RESALE". The "DIETARY SUPPLEMENT" category, label layout and packaging microcopy are invented for the illustration and flagged for approval (`script.md` §7). |
| `montage` | 114 (re-used) | Six beat clips: `tubes` 50–68, `pond` 60–78, `lab` 60–78, `helix` 25–43, `pond` 120–138, `dry` 40–58 | Symlinked frames from the sequences above | Animated 3D re-used in the drop montage (41.60–45.40 s). |
| `helix_q` | 67 (re-used) | `helix` frames 25–91 behind the question (45.40–47.62 s) | Symlinked frames | Animated 3D re-used. |

**Not used in this cut:** the earlier single-frame plates (`micro`, `pond`, `reactor`, `powder`, `logo`), the Algaephyte PBR-1 research-concept model, the Poly Haven HDRI and the old `shots/plates/` images. They remain in the repository and `shots/plates/` only as history; they are not part of the film. The PBR-1 model is the project's own 20 L research concept (`algaephyte/pbr/index.html`); it is no longer shown in the film, so no product-status caveat applies to it in this cut.

**Fonts inside renders:** the 3D wordmark, subtitle and jar label use Anton and Barlow Condensed (SIL OFL 1.1, see table below). The 2D `SPIRULINA` wordmark PNGs in `assets/wordmark_*.png` were generated with `scripts/make_wordmark.py`.

**Render method:** each sequence builds its geometry once, then a Python `update(frame, t)` changes camera, object transforms, materials, particles, light energies and emission per frame. Cycles renders each frame with OIDN denoising. 1216 unique frames were rendered at 432×768, 4 samples on 4 vCPU (1300 renders including a camera-timing re-render of the product pull-back) (no GPU; a Kaggle T4 kernel stayed queued and never ran). The 2D composite upscales 3D frames to 1080×1920 and adds native-1080p typography, veils, flashes and small 2D hit-shakes. QA: `qa/3d_contact_sheet.jpg`, `qa/3d_motion_report.json` (produced by `scripts/a3d_qa.py`).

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

All factual statements and numbers come from the Orr Biologicals articles in this repository; nothing is invented. Sources were checked on 2026-12-29. Voice lines, numbers and claims are unchanged from the first cut.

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

Supporting copy written for this edit (not factual claims): "A SPIRULINA FARM", "Warm. Alkaline. Alive.", "ALKALINE WATER", "THE ONLY FOOD IT NEEDS", "Balance is everything.", "WHAT A FARM DOES", "WHAT A FARM USES", "GROWN BY LIGHT", "OUTDOORS OR INDOORS", "THE QUESTION", "A MICROALGAE FARM", "Explore the farm at orrbiologicals.com", "Real facts. Illustrative 3D. Synthetic voice.", the 3D-montage chips ("SUNRISE LIGHT", "BICARBONATE", "PADDLE WHEELS", "WARM WATER · 30–37 °C", "CLOSED PHOTOBIOREACTORS", "STRAIN · RINSE · DRY") and the illustrative jar label ("SPIRULINA", "ARTHROSPIRA PLATENSIS", "SINGLE-INGREDIENT", "DIETARY SUPPLEMENT", "ILLUSTRATIVE 3D RENDER — NOT ACTUAL PACKAGING", "NOT FOR RESALE"). "The only food it needs" is a simplification for pacing: light is its energy source, while bicarbonate supplies carbon and nutrients supply nitrogen and trace metals.

The film makes **no medical or health claims** and gives no dosage, cure or treatment statement. "Protein-rich food" and the protein/phycocyanin percentages describe composition only. The jar is an illustration, not a product for sale; its "DIETARY SUPPLEMENT" label is design copy, not a regulatory label.

## Software and services

- **Blender 4.5.3 LTS** (GPL-3.0) — animated 3D scenes, rendered with Cycles on CPU at 432×768, 4 samples + OpenImageDenoise, AgX view transform, compositor bloom.
- **FFmpeg 7.0.2** (LGPL/GPL build with libx264 and AAC) — H.264/AAC encode.
- **Python**: Pillow, numpy, scipy, soundfile, pyloudnorm, faster-whisper, kokoro-onnx, fontTools (open source).
- **Kaggle Notebooks (T4)** — GPU slot requested for rendering; kernels stayed queued and never ran, so no GPU compute was consumed and the CPU fallback was used.
- **Google Drive** — review copies of the finished film only.

## Note on the earlier films and pages

- The film is a companion to the Freebuff advert in `video/freebuff/` and reuses its editing system, palette and score structure, but every scene, line, 3D sequence, voice file, music seed and encoded frame here was made for Spirulina. The first static-plate cut of this advert is superseded by this animated-3D cut; the old plates remain in `shots/plates/` only for reference.
- No third-party trademarks, brand names or logos appear in the film apart from the open-licensed fonts listed above.
