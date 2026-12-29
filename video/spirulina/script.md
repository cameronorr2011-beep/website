# Spirulina — "Grown by light, tended by hand." (9:16 advert)

| | |
| --- | --- |
| File | `spirulina-9x16.mp4` (1080×1920, 30 fps, H.264 High + AAC 48 kHz stereo) |
| Review copy | `spirulina-9x16-review.mp4` (720×1280, lighter bitrate) |
| Runtime | **63.40 s** (1902 frames) |
| Cover | `cover.jpg` (1080×1920, 3D product end card at 61.5 s) |
| Captions | `captions.srt` (39 cues, word-timed; unchanged) + burnt-in kinetic captions |
| Audio loudness | −14.0 LUFS integrated, true peak −1.4 dBTP (unchanged mix) |
| 3D | 8 animated 3D sequences, **1397 / 1902 frames = 46.57 s = 73.4 %** of runtime; 1216 unique frames rendered (1300 including a camera-timing re-render), 181 re-used |

**Logline.** A dark emerald helix tunnel opens the film: *"This water is not for drinking."* A beat later, in lime: *"It's a farm."* In 63 seconds the film explains a spirulina farm — the cyanobacterium that farms light in a bright laboratory of glass culture columns, the open ponds and closed tubes, the paddle wheels, the sunrise, the powder — and lands on a 96 BPM piano-and-strings drop as seven words hit: **LIGHT. CARBON. MIXING. WARMTH. GROWTH. HARVEST. SPIRULINA.** A dark jar turns on a cream pedestal, the lights snap on, an extruded 3D wordmark pops in, and the jar spins to face the lens.

**Look and feel.** Same script, voice, score, captions and cream/emerald/lime/gold palette as the first cut, rebuilt around **animated 3D**: Blender 4.5.3 Cycles + OIDN, one Python-updated scene per shot (camera, geometry, materials, particles, lights change every frame), real photographs of a spirulina farm and photobioreactors as floating cards in the two remaining 2D sections, Anton + Archivo + Barlow Condensed typography slamming in word by word on the voice, a score that builds for 36.6 s, drops on **SPIRULINA**, and resolves on the 3D jar and wordmark.

---

## 1. Synced timeline

| # | Section | In | Out | Length | Visual | Music |
| --- | --- | --- | --- | --- | --- | --- |
| A | Hook — "This water is not for drinking. It's a farm." | 0.00 | 4.30 | 4.3 s | **3D `helix`** (129 f) | Opening hit, solo piano |
| B | Meet Spirulina / feed it light and bicarbonate | 4.30 | 11.75 | 7.45 s | **3D `lab`** (224 f) + type | Piano + soft pulse enters |
| C | What a farm does — warm, mixed, oxygenated, nutrients | 11.75 | 18.60 | 6.85 s | 2D cream cards + helix card | Pulse, strings build |
| D | Open ponds · closed tubes · careful control | 18.60 | 24.00 | 5.4 s | 2D dark: 2 real photos + one animated `tubes` frame card | Strings soar, drums in |
| E | Sunrise farm — light, paddle wheels, growth | 24.00 | 32.00 | 8.0 s | **3D `pond`** (240 f) + type | Full band, A-minor lift |
| F | Build — rapid-fire montage | 32.00 | 36.60 | 4.6 s | 2D beat-cut montage (photos + live 3D cards) | Snare roll + riser, beat cuts 32.85 / 33.475 / 34.10 / 34.725 / 35.35 / 35.90, six word flashes, blackout 36.44 |
| G | DROP — Light…Spirulina. + process montage | 36.60 | 45.40 | 8.8 s | **3D `tubes`** (150 f, 36.60–41.60) + **3D montage** (114 f re-used) | **Drop at 36.60** (bar 15), cuts on beats 41.60 / 42.225 / 42.85 / 43.475 / 44.10 / 44.725 |
| H | What does it become? → powder → harvest → jar teaser | 45.40 | 56.00 | 10.6 s | **3D `helix_q`** (67 f re-used, 45.40–47.62) → **3D `dry`** (47.62–54.10) → **3D `product` teaser** (54.10–56.00) | Sparse Am–F–C, rebuild 54.1 |
| I | End card — Spirulina. Grown by light, tended by hand. | 56.00 | 63.40 | 7.4 s | **3D `product`** lights snap at 56.60 + lower-third type | **Final resolve at 56.60** (bar 23, C major), cadence, fade 62.95–63.40 |

Music grid: 96 BPM, beat 0.625 s, bar 2.5 s, origin 1.60 s. Chords: Am–F–C–G (rising to F–C–G–Am in section E; build F–G; drop Am–F–C–G; question Am–F–C; final C).

**3D coverage:** 129 + 224 + 240 + 150 + 114 + 67 + 194 + 279 = **1397 frames = 46.57 s (73.4 %)**; 2D-only sections C and F total 464 frames (15.47 s, 24.4 %); the remaining 1.4 % is the G→H hand-over and I open.

---

## 2. Voice script

Voice: Kokoro-82M `am_michael`, speed 0.95, US English. Times are absolute in the film. Every word is timed (`audio/vo_timing.json`) and drives the on-screen typography. **Voice, word timings and all 14 lines are unchanged from the first cut.**

| Start | VO line | What appears on screen at the same moment |
| --- | --- | --- |
| 0.45 | **This water is not for drinking.** | Over the 3D helix tunnel: Anton THIS WATER / IS NOT FOR / DRINKING. (gold underline); chip "ALKALINE WATER". |
| 2.72 | **It's a farm.** | IT'S A / FARM. in lime, ring burst and sparkles, pill "A SPIRULINA FARM", chip "Warm. Alkaline. Alive." |
| 4.55 | **Meet Spirulina: a cyanobacterium that farms light.** | Over the 3D lab gallery: "Meet Spirulina." (Archivo Bold), "A" / "cyanobacterium." (green underline), "that farms light." (lime underline); "ILLUSTRATIVE 3D RENDER" tag. |
| 8.72 | **Feed it light and bicarbonate, and it grows.** | Giant LIGHT. (green, 9.10), BICARBONATE. in ink on a lime highlight (9.66), "AND IT" pill, giant GROWS. (9.94–11.4); "Warm water." / "Alkaline pH. Soft, steady light."; small moving pond card. |
| 12.10 | **A farm keeps the water warm, mixed, oxygenated, and rich in nutrients.** | 2D cream card set: "Balance is everything." + tag chips Warmth / Mixing / Oxygen / Nutrients; four notification cards land on the spoken words (Warmth · 30–37 °C, Mixing, Oxygen · carbon in / oxygen out, Nutrients · bicarbonate / nitrate / trace metals); helix card bounces on each hit; karaoke captions below. |
| 19.00 | **Open ponds. Closed tubes. Careful control.** | Three cards cascade: real farm photo with "OPEN PONDS", real tubular reactors photo with "CLOSED TUBES", animated 3D `tubes` frame card with "CAREFUL CONTROL"; "OUTDOORS OR INDOORS" pill; photo credits. |
| 24.20 | **At sunrise, light reaches every channel.** | Over the 3D sunrise farm fly-over: AT SUNRISE, / LIGHT REACHES / EVERY CHANNEL. (LIME); light ripples on the water. |
| 27.12 | **Paddle wheels keep the culture moving.** | PADDLE WHEELS / KEEP THE CULTURE / MOVING. (GOLD underline, rings) while the camera flies over the turning spoked wheels. |
| 30.40 | **The culture keeps growing.** | THE CULTURE / KEEPS GROWING. (LIME); "Oxygen released · Carbon in · oxygen out" card. |
| 36.95 | **Light. Carbon. Mixing. Warmth. Growth. Harvest. Spirulina.** | Over the 3D tube rack: seven kinetic words with 01/07 chapter badges and icon pills; SPIRULINA. holds with "GROWN BY LIGHT". |
| 41.60 | (music drop; no VO) | Six-beat moving-3D montage: LIGHT → CARBON → MIXING → WARMTH → GROWTH → HARVEST, each with a chip and icon. |
| 45.75 | **So what does it become?** | Over the 3D helix tunnel: "So what" / "does it become?" (become? in lime with underline), giant translucent question mark; chips "Protein-rich · 60–70% by dry weight" and "Deep green · Phycocyanin 10–20% dry weight". |
| 47.85 | **A protein-rich food, dried to a powder.** | Over the 3D cyclone: "A protein-rich food." ("protein-rich" in lime), "DRIED TO A", giant POWDER. (LIME, 50.01) with rings and gold sparkles; "60–70% PROTEIN BY DRY WEIGHT" pill; "ILLUSTRATIVE 3D RENDER" tag. |
| 50.75 | **Harvest is simple. Strain. Rinse. Dry.** | Over the continuing 3D cyclone and dish: "Harvest is simple." (gold underline on "simple."); three step tiles land on 51.79 / 52.51 / 52.97 — Strain (mesh), Rinse (drop), Dry (sun); "MESH OPENINGS: 20–50 µm" pill; "Strain. Rinse. Dry." + "Fresh spirulina is perishable. Drying helps it keep." |
| 57.10 | **Spirulina. Grown by light, tended by hand.** | The lit 3D product shot: extruded SPIRULINA wordmark and turning jar (label faces lens). A lime scan bar underlines the wordmark on "Spirulina"; lower-third on the cream pedestal: "Grown by light." (gold underline, "light." in amber) and "TENDED BY HAND." (lime underline, "hand." in amber); CTA "Explore the farm at orrbiologicals.com"; "Real facts. Illustrative 3D. Synthetic voice."; photo/3D credit line. |

Spoken length: 41.1 s of speech across 63.4 s. Whisper recognises all 14 lines in order from the final mix (unchanged audio).

---

## 3. Shot by shot

### A. Hook (0.00–4.30) — animated 3D `helix`
Dark emerald macro tunnel built from glossy jade helix coils, glass bubbles, gold twin strands, glowing dust, foreground bokeh and a radial halo backdrop. Camera flies forward along the tunnel with a decaying 2D hit-shake; 2D punch-in (zoom 1.075 → 1.0) and 14 px shake on the opening hit. **THIS WATER / IS NOT FOR / DRINKING.** slams word by word (Anton, cream, warm shadows, DRINKING. in gold with underline swipe), a ripple ring pulses, "ALKALINE WATER" chip at 1.04 s. At 2.52 s the title clears; **IT'S A / FARM.** lands in lime (2.72 s, ring, 16 gold sparkles), with "A SPIRULINA FARM" pill and "Warm. Alkaline. Alive." chip. Out: cream flash (4.02–4.30).

### B. Meet Spirulina / feed it light and bicarbonate (4.30–11.75) — animated 3D `lab` + type
Cream gallery with a curved cyclorama, stone floor and bench, three tall glass culture columns, each holding rotating glossy helices and rising bubbles, plus drifting dust and warm window light strips. Camera arcs right-to-left and pushes in with a rack focus from the front column to the middle one; glass and gold rims catch the key light. Cream veils keep the type legible.
- **B1 (4.30–8.5):** brand bug, green pill "THE ORGANISM", "Meet Spirulina." (Archivo Bold), "A / cyanobacterium." with green underline, "that farms light." with lime underline; thin orbit ring and gold glint drifting around the lower columns; "ILLUSTRATIVE 3D RENDER" tag bottom right.
- **B2 (8.3–11.75):** "FEED IT" pill. **LIGHT.** (9.10, Anton 322 px, green, rings, sparkles), **BICARBONATE.** (9.66, ink on lime highlight), "AND IT" pill, **GROWS.** (10.94, green). Support lines "Warm water." / "Alkaline pH. Soft, steady light."; a small **moving** 3D pond card bobs at lower right. Out: brand-green wipe (11.55–11.75).

### C. What a farm does (11.75–18.60) — 2D cream cards + animated helix card
Green wipe opens to cream. "WHAT A FARM DOES" pill, "Balance is everything." (Archivo Bold). Four tag chips light up on the spoken word; a tall rounded card showing an animated frame of the **3D helix** sequence sways and bounces toward each arrival. Four notification cards land: **Warmth** · 30–37 °C (13.34), **Mixing** · keeps cells in light (14.08), **Oxygen** · carbon in / oxygen out (15.44), **Nutrients** · bicarbonate / nitrate / trace metals (16.66). Karaoke captions at the bottom. Out: darkening zoom to ink (18.36–18.60). *This section stays 2D in this cut.*

### D. Open ponds · closed tubes · careful control (18.60–24.00) — 2D dark cards, real photos + 3D `tubes` frame
Deep green-black set with a 7 % cream watermark wordmark, orbit rings and travelling lime/gold glints, brand bug and lime pill "WHAT A FARM USES". Real `spirulina-farm.jpg` (Peter Potrowl, CC BY-SA 4.0) lands with a green "OPEN PONDS" chip; real `tubular-pbr.jpg` (AlgaEnergy, CC BY-SA 4.0) lands on "Closed" with a gold "CLOSED TUBES" chip; an animated-frame card from the 3D `tubes` sequence sits at lower right with a lime "CAREFUL CONTROL" chip. Flares mark each chip; the group pushes in 4 % and drifts up. "OUTDOORS OR INDOORS" pill at the bottom; photo credit line. Out: warm flare sweep + cream flash (23.70–24.00).

### E. Sunrise farm (24.00–32.00) — animated 3D `pond`
Stylised sunrise raceway farm with nine ponds: vertex-animated culture water with sky reflections and moving ripples, four spoked paddle wheels with cream rims, steel blades and foam trails that turn continuously, hoop house with translucent film, control cabin with glowing windows, vertical tanks and pipes, solar panels, shrubs, fields, low hills and a procedural Nishita sunrise sky with single sun. Camera flies forward along the service road like a drone, descending slightly, main pond and turning wheel on the right, far ponds receding to the sun. Typography (Anton, cream with dark warm shadows, 1.4× slams; a cream 208 px wordmark sits top-left):
- **24.20–26.95:** AT SUNRISE, / LIGHT REACHES / EVERY CHANNEL. (CHANNEL. in LIME with underline and light-ripple rings).
- **27.12–29.85:** PADDLE WHEELS / KEEP THE CULTURE / MOVING. (MOVING. in GOLD with underline, rings, spinning ripple).
- **30.40–32.00:** THE CULTURE / KEEPS GROWING. (GROWING. in LIME, sparkles) + "Oxygen released · Carbon in · oxygen out" card (30.85 s).
Out: white flash with flare (31.84–32.00).

### F. Build (32.00–36.60) — 2D beat-cut montage, growing shake
Seven rhythm-locked cuts, each with a white flash on the cut, radial speed lines and a shake growing from 4 px to 18 px:
1. 32.00–32.85: **A LIVING CROP.** (Anton, cream, lime underline) + real farm photo card on dark green.
2. 32.85–33.475: **LIGHT.** (Anton 340 px, green, light ring) on cream + **moving** pond card; pill "THE ONLY FOOD IT NEEDS".
3. 33.475–34.10: **WARM WATER.** (ink on gold highlight) + "Warm water · 30–37 °C for a healthy culture" card.
4. 34.10–34.725: **MIX.** (gold) · **OXYGEN.** (cream) · **NUTRIENTS.** (lime) with three cards fanning in.
5. 34.725–35.35: **HARVEST.** (deep green, gold underline) + real `pbr-4000-igv.jpg` photo card (IGV Biotech, CC BY-SA 3.0).
6. 35.35–35.90: **DRY. MILL. / POWDER.** (lime, ring, animated dry-sequence frame card).
7. 35.90–36.44: six 0.09 s flashes — LIGHT · CARBON · MIXING · WARMTH · GROWTH · HARVEST — with progress dots. Blackout 36.44–36.60 with a pulsing lime dot. *This section stays 2D in this cut.*

### G. Drop (36.60–45.40) — animated 3D `tubes` + six-beat moving-3D montage
- **36.60–41.60, 3D `tubes`:** a rack of glass photobioreactor tubes in a dark emerald studio. The camera dollies forward in the aisle beside the hero tube with a rack focus from the near bubble stream to the turning helices inside, then back toward incoming bubbles. 84 glass bubbles rush toward the lens; 4 helices rotate inside the hero tube and 2 in the upper tube; 96 motes and 14 bokeh drift; lime and gold light bands slide along the glass; the other tubes glow with culture; motes and bokeh drift; a glowing helix curl sits inside the right tube. On the drop: white flash, lime + gold shock rings, 24 sparkles, 2D punch-in and hit-shake. Seven kinetic words (Anton, fit to 984 px, 1.6× slam, shrink-out, underline bar in the accent colour, icon badge, chapter chip "01 / 07" … "07 / 07"): **LIGHT.** (36.95, cream, lime underline, sun) · **CARBON.** (37.21, gold, drop) · **MIXING.** (37.51, cream, bubbles) · **WARMTH.** (38.37, cream, warm) · **GROWTH.** (38.83, cream, leaf) · **HARVEST.** (39.45, gold, mesh) · **SPIRULINA.** (40.11–41.6, lime, helix badge, pulsing rings, "GROWN BY LIGHT" pill).
- **41.60–45.40, moving-3D montage:** six 0.625 s beat cuts, each a different rendered 3D clip re-used as a moving background (tubes → pond wheel → lab columns → helix tunnel → pond water → cyclone vortex), with a white beat flash, dark top/bottom veils, speed lines and index dots. Words: **LIGHT** (SUNRISE LIGHT), **CARBON** (BICARBONATE), **MIXING** (PADDLE WHEELS), **WARMTH** (WARM WATER · 30–37 °C), **GROWTH** (CLOSED PHOTOBIOREACTORS), **HARVEST** (STRAIN · RINSE · DRY), each with an icon pill. "ILLUSTRATIVE 3D RENDER" tag; out: fade to black 45.30–45.40.

### H. What does it become? → powder → harvest → jar teaser (45.40–56.00)
- **45.40–47.62, the question over 3D `helix_q`:** re-used moving helix tunnel (frames 25–91 of `helix`), dark veils, brand bug, lime pill "THE QUESTION", huge translucent lime "?" drifting behind, orbit rings and gold glint. "So what" / "does it become?" (Archivo Bold; become? in lime with underline wipe, sparkles at 46.55). Chips "Protein-rich · 60–70% by dry weight" and "Deep green · Phycocyanin 10–20% dry weight". Out: zoom + cream flash (47.38–47.62).
- **47.62–54.10, 3D `dry`:** a tall glass cyclone spray dryer with steel collars, gold ring, support column, top cap and inlet pipe, over a dark stone pedestal and dish. Inside the glass, 128 powder grains spiral down in a deep-green vortex and two bright ribbons rotate; below the cone, 116 grains stream down and open into a swirling skirt onto the powder mound, while two more ribbons turn around the falling stream. Camera orbits from the vortex into a wider pull-back onto dish + stream, with a rack focus and a push on POWDER (50.01) and DRY (52.8, music accent).
  - **47.62–50.70:** brand bug, "A protein-rich food." (Archivo Bold, "protein-rich" in lime), "DRIED TO A" (Barlow Bold) with gold underline, giant **POWDER.** (Anton, LIME, 50.01, rings, gold sparkles, lime underline). "60–70% PROTEIN BY DRY WEIGHT" pill at 48.70; "ILLUSTRATIVE 3D RENDER" tag. Out: cream-white flash (50.50–50.70).
  - **50.70–54.10:** deep-green pill "HARVEST" at top-left, "Harvest is simple." (cream, "simple." with gold underline). Three 292×392 step tiles: **01 Strain** *through a fine mesh* (white, 51.79), **02 Rinse** *with fresh water* (deep green, 52.51), **03 Dry** *warm air, low light* (gold, 52.97); ghost tiles hold the stage from 51.06. "MESH OPENINGS: 20–50 µm" pill (51.98); "Strain. Rinse. Dry." in lime (53.12) and "Fresh spirulina is perishable. Drying helps it keep." (53.34, light sage). "ILLUSTRATIVE 3D RENDER" tag. Out: fade to dark (53.84–54.08).
- **54.10–56.00, 3D `product` teaser:** dark studio, the rim-lit jar turns slowly on its cream stone pedestal, label readable; "A MICROALGAE FARM" pill; "ILLUSTRATIVE 3D RENDER · NOT ACTUAL PACKAGING" at bottom right; a low lime glow builds toward the final hit.

### I. End card (56.00–63.40) — animated 3D `product`
- **56.00–56.60:** the teaser keeps turning; a pale lime glow, radial speed lines and a soft white build gather into the final hit.
- **56.60 lights snap on:** key, fill, rim, top spot, gold kicker and wordmark spotlight flare on with a 0.22 s ramp and a decaying camera pulse; the backdrop halo blooms. The twin jade/gold **helix** rises and turns behind the jar; the extruded, bevelled, cream-gold **SPIRULINA** 3D wordmark (Anton, 2.52 m wide, 0.14-unit extrusion) pops up with an overshoot while the smaller gold "DIETARY SUPPLEMENT" rises above it and a gold bar sweeps under it. The camera pulls back and arcs quickly from a close jar view to the full hero composition (settled by 57.8 s, then a slow drift outward). The **jar** spins two full turns (from 56.60+0.65 s) on a gold turntable, settling with its front label to the lens; 84 lime/gold motes orbit; the mirror floor reflects pedestal, jar and helix. "Spirulina." (57.10) is underlined by a lime scan bar beneath the 3D wordmark; 2D tagline on a soft cream lower veil: "Grown by light." (gold underline, amber "light.") at 58.2 / 58.8, then "TENDED BY HAND." (lime underline, amber "hand.") at 59.1 / 59.6 / 59.8, with sparkles.
- **60.20–63.40 hold:** CTA lime pill "Explore the farm at orrbiologicals.com" with arrow (pops 60.26, gentle pulse); "Real facts. Illustrative 3D. Synthetic voice." (60.78); credit line "Photos: Peter Potrowl, AlgaEnergy, IGV Biotech (CC BY-SA) · 3D: Blender Cycles" (61.35). Global fade to black 62.95–63.38.

---

## 4. Captions

- `captions.srt`: 39 cues, 1–3 words per cue, timed from Whisper word alignment of the Kokoro lines, generated by `scripts/timeline.py`. Uppercase, punctuation kept. **Unchanged** — none of the voice timings moved.
- Burnt-in captions: the film uses open captions throughout, in two forms. Where the narration lists things that no headline repeats — the care line (section C) — a karaoke caption runs at the bottom (Archivo Bold 58 px; active word white on a green pill; spoken words at 62 % and upcoming words at 46 % on cream). In the other sections the headline typography is the caption: every spoken word appears on screen in sync with the voice.
- White-on-image text always sits on a gradient veil or soft shadow.

---

## 5. Sound

- **Score** (`scripts/score.py` → `audio/music.wav`): original, synthesised. Piano 8th/16th arpeggios and top-line melody, five-voice detuned string pads, sub bass, drums, snare rolls and risers, impacts on 0.02 / 36.60 / 56.60, convolution reverb, sidechain pump, master EQ and limiter. −14 LUFS.
- **Mix** (`scripts/mix.py` → `audio/mix.wav`): VO normalised and presence-EQ'd, music ducked ≈ 6 dB under speech, CC0 whooshes/swishes/impacts/clicks + synth dings on cuts and card landings, −14.0 LUFS, 48 kHz stereo 24-bit.
- **Unchanged in the remake.** Whisper round-trip on `mix.wav` (base.en): **pass** — all 14 lines recognised in order (`qa/whisper_mix.txt`); one homophone slip "Closed tubes" → "close tubes".

---

## 6. 3D render notes

Blender 4.5.3, Cycles, **CPU (4 vCPU)** — the Kaggle T4 slot never started (kernel `cameronorrx/spirulina-gpu-ping` stayed `QUEUED` for over an hour, quota 0 h used), so the allowed CPU fallback was used. Every sequence: **432×768, 4 samples + OIDN (albedo + normal), AgX Medium High Contrast, compositor bloom**, 4 single-thread workers. Frames upscaled to 1080×1920 with Lanczos in the composite; typography and 2D sections render natively at 1080×1920.

| Sequence | Frames | What it is | Script | Per-frame (1 thread, 4 workers) |
| --- | --- | --- | --- | --- |
| `helix` | 129 | Jade helix tunnel: jade helix coils + thin twin strands, 26 glass bubbles, 120 motes, 18 bokeh, halo backdrop; camera flies forward | `a3d_helix.py` | ~7–8 s |
| `lab` | 224 | Cream gallery: 3 glass culture columns with 7 rotating helices, 66 bubbles, 64 dust motes, window light strips; arc + push + rack focus | `a3d_lab.py` | ~9.5 s |
| `pond` | 240 | Sunrise farm: 9 ponds with `WaveSurface` water (up to 18×56 grids), 9 spoked paddle wheels, foam trails, hoop house, cabin, tanks, solar panels, hills; Nishita sky; aerial fly-over | `a3d_pond.py` | ~8–9 s |
| `tubes` | 150 | Photobioreactor rack: live hero + second glass tubes with rotating helices and bubbles, 5 glowing tubes, 6 sliding light bands, rack, valves; dolly + rack focus | `a3d_tubes.py` | ~15 s |
| `dry` | 194 | Glass cyclone spray dryer: 128 vortex grains + 116 falling grains, 4 ribbons, 44 dust motes, stone dish + powder mound, steel/gold fittings; orbit + rack focus | `a3d_dry.py` | ~8–9 s |
| `product` | 279 | Illustrative jar (glass, gold ribbed lid, powder fill, two-panel image label), cream stone pedestal, gold turntable, twin helix, extruded 3D wordmark + subtitle, 84 motes, mirror floor; teaser → light snap → pull-back + 2-turn spin | `a3d_product.py` | ~8 s |
| `montage` | 114 (re-used) | Symlinks: tubes 50–68, pond 60–78, lab 60–78, helix 25–43, pond 120–138, dry 40–58 | — | — |
| `helix_q` | 67 (re-used) | Symlinks: helix 25–91 | — | — |

Total: **1216 unique frames rendered (1300 renders, including the 84-frame product pull-back re-render)**, about ~35 min wall on 4 vCPU (plus probes). Motion QA: `scripts/a3d_qa.py` → `qa/3d_contact_sheet.jpg` (6 frames × 8 sequences) and `qa/3d_motion_report.json` (mean absolute pixel difference between successive samples; every sequence > 1.0 on every interval). No static plates are used anywhere in this cut.

**Removed from the first cut:** the single-frame `micro`, `pond`, `reactor`, `powder` and `logo` plates; the Algaephyte PBR-1 model shot; the Poly Haven HDRI; all 2D camera pushes on 3D plates. Old plate files remain in `shots/plates/` for reference only.

---

## 7. What needs Cameron's OK before publishing

1. **Voice** — unchanged: Kokoro `am_michael` (synthetic US male), disclosed on the end card ("Synthetic voice.").
2. **Wording and facts** — unchanged script and numbers, all sourced in `sources.md`; no medical claims. Supporting micro-copy is unchanged except the two new 3D-montage chips ("SUNRISE LIGHT", "BICARBONATE", "PADDLE WHEELS", "WARM WATER · 30–37 °C", "CLOSED PHOTOBIOREACTORS", "STRAIN · RINSE · DRY") and the jar copy below.
3. **Illustrative jar and label** — the end-card jar is an original 3D illustration, not a real product, kit or packaging. Its label reads "SPIRULINA / ARTHROSPIRA PLATENSIS / SINGLE-INGREDIENT / DIETARY SUPPLEMENT / ILLUSTRATIVE 3D RENDER — NOT ACTUAL PACKAGING / NOT FOR RESALE". The "DIETARY SUPPLEMENT" category and all label layout are invented for the render and need your OK; the label is labelled illustrative on screen during the teaser. No price, dose, weight or health claim appears.
4. **Photo licences** — three real CC BY-SA photos still appear in the two 2D sections (Systems: open ponds + closed tubes; Build: farm + PBR 4000). CC BY-SA asks that adaptations be shared alike; the cards are unmodified crops inside the film, credited on screen in Systems and on the end card, and the photos remain under their own licences in `assets/real/`.
5. **CTA** — unchanged: "Explore the farm at orrbiologicals.com". Confirm the URL and wording.
6. **Logo treatment** — the 3D wordmark is set in Anton (OFL), extruded and bevelled, cream-gold with warm glow; a typographic treatment, not the site's HTML logo.
7. **CPU fallback / softness** — the 3D sequences are 432×768, 4 spp, upscaled to 1080×1920 (CPU fallback because Kaggle T4 never started). If you want a sharper master, the same scripts can render 720×1280 or 1080×1920 on a GPU (`--device gpu --width 900 --height 1600 --samples 20`); allow a longer render slot.
