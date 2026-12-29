# What Bed Are You Sleeping In? (remake) — sources, licences and credits

Every asset in this film was made for it, taken from the project's CC0 asset
library, or is released under CC0 / Apache-2.0 / MIT / SIL OFL. No third-party
music, no stock footage, no paid keys were used.

## How the pictures were made (read this first)

The seven hero images (`shots/hero/*.jpg`, 752×1392) are **AI-generated stills**
made for this film with the Freebuff image generator (the `generate_image`
tool). They are illustrative imagery, not photographs of real places.

Because Kaggle's T4 GPU slots were not available in this session (see README
§ "Tools and what actually ran"), the film could not be rendered as animated
Cycles scenes. Instead each still was turned into a moving shot on CPU:

1. **Plate + depth** (`scripts/build_plates.py`): the still is cropped to 9:16,
   graded and upscaled to 1080×1920; a depth map comes from **Depth Anything V2
   Small** (Apache-2.0, ONNX conversion by `onnx-community`, run on CPU with
   ONNX Runtime).
2. **Camera** (`scripts/render.py`, `cam_warp`): every frame is re-projected
   from the plate and its depth map — a dolly move with depth parallax and a
   lateral drift, so the bed, the mid-ground and the far background move at
   different rates.
3. **Atmosphere that moves** (`scripts/render.py`, one function per shot):
   - cliff / close: drifting clouds and cloud light, rolling swell, sun glints on
     the water, swaying cliff grass, drifting sea mist, breathing sun glow
   - glass room: two layers of pouring rain streaks outside the glass, 520 static
     droplets plus 26 running drops on the glass, two distant lightning flashes,
     breathing lamp glow
   - forest: three procedural aurora curtains flowing above the pines (plus a
     drifting plate ribbon), twinkling stars, 200 falling snowflakes, green light
     reflected on the snow, lantern glow
   - rooftop: per-sign neon flicker with pink and cyan glow, twinkling windows,
     rising street steam, falling drizzle, breathing light under the bed
   - desert: slowly rotating Milky Way, twinkling stars, two shooting stars,
     drifting sand dust, lantern glow
   - lagoon: rippling water with moving caustics and glints, swaying canopy
     fabric, swaying palms
   - home: billowing curtain, shimmering sea outside the window, dust motes in a
     breathing sunbeam
4. **Finish**: soft bloom, vignette, per-frame film grain (stronger in shadows),
   brief exposure flash on each cut, then the typography layer (`scripts/gfx.py`).

## Generated hero images (7)

| File | Shot | Generator | Licence / status |
| --- | --- | --- | --- |
| `shots/hero/cliff.jpg` | Bed on a sea cliff at sunrise | Freebuff `generate_image` (9:16) | AI-generated for this film, 2026-12-29 |
| `shots/hero/rain.jpg` | Bed in a glass pavilion in a rainstorm | same | same |
| `shots/hero/aurora.jpg` | Bed in a snowy pine clearing under the aurora | same | same |
| `shots/hero/neon.jpg` | Bed on a rooftop above a neon city | same | same |
| `shots/hero/desert.jpg` | Bed on a dune under the Milky Way | same | same |
| `shots/hero/lagoon.jpg` | Bed on a teak deck over a turquoise lagoon | same | same |
| `shots/hero/home.jpg` | Cozy bedroom with a billowing curtain at sunrise | same | same |

The full prompts are in the chat log; the shared bed description ("king-size
walnut bed, deep white linen duvet, four plump white pillows, oatmeal wool
throw") keeps the same bed across all seven stills. No real people appear in
any frame.

## Models, libraries and tools

| Tool | Version / file | Licence | Used for |
| --- | --- | --- | --- |
| Depth Anything V2 Small (ONNX) | `onnx-community/depth-anything-v2-small` `onnx/model.onnx` on Hugging Face | Apache-2.0 (model: Depth Anything V2, Yang et al.) | depth maps |
| ONNX Runtime | 1.32.0 | MIT | depth inference on CPU |
| Kokoro-82M (kokoro-onnx) | `kokoro-v1.0.onnx`, `voices-v1.0.bin` (thewh1teagle/kokoro-onnx v1.0 release) | Apache-2.0 | voiceover, voice `bm_george` |
| faster-whisper | 1.2.1, `base.en` int8 | MIT (model: OpenAI Whisper, MIT) | word-level timing; final intelligibility round-trip |
| OpenCV (headless) | 5.1.0 | Apache-2.0 | remap/reprojection, resampling, drawing |
| NumPy | 2.x | BSD-3-Clause | all frame and audio maths |
| Pillow | 13.0 | MIT-CMU (HPND) | typography overlay |
| SciPy | 1.18 | BSD-3-Clause | audio filters and resampling |
| soundfile / libsndfile | 0.14 | BSD-3-Clause / LGPL-2.1 (libsndfile) | WAV I/O |
| pyloudnorm | 0.2.0 | MIT | loudness measurement/normalisation |
| FFmpeg | 7.0.2 static | LGPL/GPL (build dependent) | H.264/AAC encoding, loudness and decode checks |

## Music

| Item | Detail |
| --- | --- |
| Title | Original score for this film (no title, no third-party samples) |
| Composer | Synthesised note by note in `scripts/score.py` (numpy: felt piano partials + hammer noise, detuned-saw string ensembles, sub bass, soft kick pulse, airy swell, noise-reverb convolution) |
| Licence | Original work made for this project — no licence or attribution needed |
| Key / tempo | D major, 76 BPM; chord changes follow the shot boundaries; swell at 41.00 s (lagoon), hush at 48.85 s (home), resolve at 66.35 s |
| Output | `audio/music.wav` (48 kHz stereo 24-bit), mixed in `audio/mix.wav` at −14.0 LUFS |
| Note | The asset library's Incompetech tracks (`music/incompetech`, CC BY 4.0) were **not** used. |

## Sound effects (CC0 1.0, Freesound, via `.assets/sfx/freesound`)

Fetched with `node tools/asset-library/download-linux.mjs --tier 1 --dest .assets --only sfx`.
Not committed (`.assets/` is git-ignored); attribution is optional under CC0 and is given here.

| Freesound ID | Title | Author | Licence | Link | Used for |
| --- | --- | --- | --- | --- | --- |
| 754422 | Deep Cinematic Impact 3 | zazz.sound.design | CC0 1.0 | https://freesound.org/people/zazz.sound.design/sounds/754422/ | opening hit (0.00), lagoon lift (41.00), final resolve (66.35) |
| 685732 | Long Hit Reverb | xkeril | CC0 1.0 | https://freesound.org/people/xkeril/sounds/685732/ | washes under 41.00 and 66.35 |
| 830856 | Whoosh Low | MeanRaccoon | CC0 1.0 | https://freesound.org/people/MeanRaccoon/sounds/830856/ | soft whoosh on every cut |
| 393811 | Swish Single 4 | deleted_user_6479820 | CC0 1.0 | https://freesound.org/people/deleted_user_6479820/sounds/393811/ | swishes on the six spoken numbers of the closing list |
| 584945 | Rain Loop 1 | richwise | CC0 1.0 | https://freesound.org/people/richwise/sounds/584945/ | rain in the glass room; light drizzle on the rooftop |
| 700637 | Calm Lakeside Morning | xkeril | CC0 1.0 | https://freesound.org/people/xkeril/sounds/700637/ | sea wash on the cliff, water lapping on the lagoon, morning air at home |

All wind, storm rumble, city hum, horizon air and bell chimes are synthesised in
`scripts/mix.py` (numpy). No other sound files are used. The engine's own
voice/sound quotas were not used.

## Fonts (all SIL Open Font License 1.1, committed in `fonts/`)

| File(s) | Family | Designer / source | Licence |
| --- | --- | --- | --- |
| `InstrumentSerif-Regular.ttf`, `InstrumentSerif-Italic.ttf` | Instrument Serif | Rodrigo Fuenzalida, Google Fonts (github.com/Instrument/instrument-serif) | SIL OFL 1.1 — https://openfontlicense.org |
| `Archivo-Medium.ttf`, `-SemiBold.ttf`, `-Bold.ttf`, `-Black.ttf` | Archivo | Omnibus-Type, Google Fonts | SIL OFL 1.1 |
| `BarlowCondensed-Medium.ttf`, `-Bold.ttf`, `-Black.ttf` | Barlow Condensed | Jeremy Tribby, Google Fonts | SIL OFL 1.1 (`fonts/OFL-BarlowCondensed.txt`) |
| `Anton-Regular.ttf` | Anton | Vernon Adams, Google Fonts | SIL OFL 1.1 (`fonts/OFL-Anton.txt`; committed, not used on screen in this cut) |
| `IBMPlexMono-Medium.ttf` | IBM Plex Mono | IBM | SIL OFL 1.1 |

Font files were copied from the repository's earlier films (`video/spirulina/fonts`,
`video/best-free-ai-providers/fonts`) so the folder builds on its own.

## Asset library (CC0 starter tier)

`node tools/asset-library/download-linux.mjs --tier 1 --dest .assets --only sfx`
downloaded the 10 Freesound SFX files (CC0 1.0). The Poly Haven HDRIs, PBR
textures and models and the Incompetech music in the larger tiers were **not**
downloaded or used, because the Blender Cycles path could not run in this
session (see README).
