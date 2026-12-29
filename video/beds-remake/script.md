# What Bed Are You Sleeping In? — script (remake)

A 68.3-second vertical film (1080×1920, 30 fps). Seven beds, one question.
A calm narrator counts down six impossible beds — cliff, glass room, forest,
rooftop, desert, lagoon — then turns to the truth: the bed that matters is the one
you wake up in. Closing question: **"So, what bed are you sleeping in? Comment your number."**

## Logline

Six beds you cannot book. One question you can answer in the comments.

## Spoken script, supers and timing

| Time (s) | Section | Voiceover (Kokoro `bm_george`, synthetic) | On-screen supers / graphics |
| --- | --- | --- | --- |
| 0.00–11.55 | **BED N° 06 — The Cliff** (11.55 s) | *hook* 0.35–2.51: "You have never slept in a bed like this." · 3.05–6.89: "Bed number six: the cliff. Waves below. First light on your face." · 7.60–10.74: "You wake before your alarm. The horizon is already awake." | 0.35–3.0 kinetic slam words **YOU HAVE / NEVER SLEPT / IN A BED / LIKE THIS.** in ink on the bright sunrise sky, then a gold rule. 2.95–6.3 title **What Bed Are / You Sleeping In?** (Instrument Serif + Italic) + "A SHORT FILM IN SEVEN BEDS". 6.35–11.55 lower-left label: **BED N° 06 / The Cliff / OCEAN · SUNRISE · NO WALLS**. Word-synced captions at the bottom. |
| 11.55–18.95 | **BED N° 05 — The Glass Room** (7.40 s) | 11.85–14.21: "Number five: the glass room. Let it pour." · 14.85–17.95: "You are warm. You are dry. And the storm is right outside." | Label: **BED N° 05 / The Glass Room / STORM · WARM LAMP · DRY**. Captions. |
| 18.95–27.10 | **BED N° 04 — The Forest** (8.15 s) | 19.25–22.55: "Number four: the forest. Snow falls soft. No sound." · 23.15–26.39: "Just green light, moving across the sky, above the pines." | Label: **BED N° 04 / The Forest / SNOW · PINES · GREEN LIGHT**. Captions. |
| 27.10–33.35 | **BED N° 03 — The Rooftop** (6.25 s) | 27.40–30.56: "Number three: the rooftop. A city that never switches off." · 31.25–32.65: "You sleep above all of it." | Label: **BED N° 03 / The Rooftop / RAIN · NEON · CITY BELOW**. Captions. |
| 33.35–41.00 | **BED N° 02 — The Desert** (7.65 s) | 33.65–36.25: "Number two: the desert. No walls. No noise." · 36.95–40.21: "Just still, warm air, and more stars than you knew existed." | Label: **BED N° 02 / The Desert / SAND · STILL AIR · STARS**. Captions. |
| 41.00–48.85 | **BED N° 01 — The Lagoon** (7.85 s) — the lift; the music swells | 41.30–44.56: "Number one: the lagoon. Turquoise water under the floorboards." · 45.22–48.06: "Time slows down, to the speed of one small wave." | Label: **BED N° 01 / The Lagoon / TURQUOISE · TEAK · ONE SMALL WAVE**. Captions. |
| 48.85–58.45 | **BED N° 07 — Your Own Bed** (9.60 s) — the turn | 49.15–52.55: "But here is the truth. You do not need a cliff, or an aurora." · 53.10–55.20: "You need the bed that makes you want tomorrow." · 56.10–57.72: "It decides how you wake up." | Label: **BED N° 07 / Your Own Bed / MORNING · WINDOW · HOME**. The score hushes to piano and pad. Captions. |
| 58.45–68.30 | **The question** (9.85 s; over the cliff, sunrise, slow pull-back) | 58.80–61.40: "So, what bed are you sleeping in? Comment your number." · 62.00–67.30: "One: lagoon. Two: desert. Three: rooftop. Four: forest. Five: glass room. Six: cliff." | **So, what bed / are you sleeping in?** (Instrument Serif + Italic, white). Gold pill **COMMENT YOUR NUMBER**. Numbered list appears on each spoken number: 01 Lagoon · 02 Desert · 03 Rooftop · 04 Forest · 05 Glass room · 06 Cliff · **07 Your own** (appears at 67.28, unspoken, on the resolve chord). Footer **FOLLOW FOR MORE** from 67.45. |

Top bar (from 2.95 s to the end): micro-title "WHAT BED ARE YOU SLEEPING IN?" left, section counter
"06 / 07 … THE QUESTION" right, and a gold progress line.

## Why this cut works on a phone

- **Hook in the first second:** the bed on the cliff is on screen from frame 0 and the first words land at 0.35 s; the title lands before 3 s.
- **One idea per shot, a new world every 6–12 s:** cliff → rain → aurora → rooftop → desert → lagoon → a real bedroom.
- **Open loop, closed last:** "Bed number six" opens a countdown; "Number one: the lagoon" pays it; "But here is the truth" turns it; the closing question asks the viewer's own answer.
- **Comment driver:** the seven numbered answers (the narrator lists six, the seventh — "Your own" — lands on screen with the final chord), plus a gold "COMMENT YOUR NUMBER" pill.
- **Sound-off version:** every shot carries its own motion and mood, the label names the bed, captions carry the words, and the closing card reads on its own.

## Sound

- **Voice:** Kokoro-82M, `bm_george`, speed 1.12, 59.2 s of speech in 18 lines; word timings from `faster-whisper` (`base.en`).
- **Score:** original, synthesised in `scripts/score.py` (felt piano, strings, sub bass, soft kick pulse in rooftop and lagoon, airy swells, convolution reverb). D major, 76 BPM; chords change on every shot boundary. The swell comes at 41.00 s (lagoon, "Number one"), the hush at 48.85 s ("But here is the truth"), the resolve on D at 66.35 s (with the "07 Your own" row and a bell chime).
- **Ambience:** a separate bed per shot — sea wash + wind on the cliff; steady rain on glass + storm rumble in the glass room; cold wind in the pines; city hum + drizzle on the rooftop; dry night wind in the desert; water lapping + breeze on the lagoon; soft air and distant water at home. Sources: CC0 Freesound files from the project asset library and noise synthesis (`scripts/mix.py`).
- **Mix:** voice −20.9 dBFS RMS over ducked music at −25.0 dBFS RMS; overall −14.0 LUFS integrated, −2.3 dBTP, 48 kHz stereo AAC 320 kbps.
