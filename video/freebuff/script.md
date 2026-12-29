# Freebuff — "Buffy doesn't sleep" (9:16 advert)

| | |
| --- | --- |
| File | `freebuff-9x16.mp4` (1080×1920, 30 fps, H.264 High + AAC 48 kHz stereo) |
| Review copy | `freebuff-9x16-review.mp4` (720×1280, lighter bitrate) |
| Runtime | **63.40 s** (1902 frames) |
| Cover | `cover.jpg` (1080×1920) |
| Captions | `captions.srt` (38 cues, word-timed) + burnt-in kinetic captions |
| Audio loudness | −14.0 LUFS integrated, true peak −1.4 dBFS |

**Logline.** A premium night-to-sunrise spot: your computer sleeps — Buffy doesn't. In 63 seconds the film moves from a dark living room with one dying laptop screen, through real Freebuff product UI, into a sunrise hero shot of 3D Buffy and a 96 BPM piano-and-strings build that drops exactly when the word "PROJECTS" hits.

**Look and feel.** Cinematic 3D (Cycles, full global illumination, depth of field, haze, dust, film grain, halation), real Freebuff screenshots composited as floating glass-clean cards, Anton + Google Sans Flex typography that slams in word by word on the voice, a brand palette of cream `#F8FAF6`, Freebuff green `#5FA052`, deep green `#204F00` and lime `#7CFF3F` with warm gold accents. In the 2D sections no shot lasts longer than 2.5 s and every cut is on a voice word or a music beat; in the four 3D shots the hero plate holds while the typography re-sets every 1–2 s (the camera moves are 2D, see §6).

---

## 1. Synced timeline

| # | Section | In | Out | Length | 3D plate | Music |
| --- | --- | --- | --- | --- | --- | --- |
| A | Hook — "Your computer sleeps. Buffy doesn't." | 0.00 | 4.30 | 4.3 s | `night` (126 f) | Opening hit, solo piano |
| B | Meet Buffy / free & unlimited | 4.30 | 11.75 | 7.45 s | — (2D + real UI) | Piano + soft pulse enters |
| C | What Buffy does (reminders, alerts, shop, book) | 11.75 | 18.60 | 6.85 s | — | Pulse, strings build |
| D | Code · Chat · Buffy | 18.60 | 24.00 | 5.4 s | — | Strings soar, drums in |
| E | Cloud, life, work keeps going | 24.00 | 32.00 | 8.0 s | `dawn` (225 f) | Full band, A-minor lift |
| F | Build — rapid-fire montage | 32.00 | 36.60 | 4.6 s | — | Snare roll + riser, beat cuts 32.85 / 33.475 / 34.10 / 34.725 / 35.35 / 35.90, six word flashes, blackout 36.44 |
| G | DROP — Projects… Handled. + feature montage | 36.60 | 45.40 | 8.8 s | `buffy` (156 f, 36.60–41.60) | **Drop at 36.60** (bar 15), cuts on beats 41.60 / 42.225 / 42.85 / 43.475 / 44.10 / 44.725 |
| H | How is it free? → ads → why → pre-logo | 45.40 | 56.00 | 10.6 s | — | Sparse Am–F–C, rebuild 54.1 |
| I | End card — One free AI, for everything. | 56.00 | 63.40 | 7.4 s | `logo` (108 f, 56.60–60.20) + hold | **Final resolve at 56.60** (bar 23, C major), cadence, fade 62.95–63.40 |

The frame counts in the 3D plate column (126 f, 225 f, 156 f, 108 f) are the full 3D sequences staged for the optional GPU run; the delivered cut uses one hero plate per shot with 2D camera moves (§6).

Music grid: 96 BPM, beat 0.625 s, bar 2.5 s, origin 1.60 s. Chords: Am–F–C–G (rising to F–C–G–Am in section E; build F–G; drop Am–F–C–G; question Am–F–C; final C).

---

## 2. Voice script

Voice: Kokoro-82M `am_michael`, speed 0.95, US English. Times are absolute in the film. Every word is timed (`audio/vo_timing.json`) and drives the on-screen typography.

| Start | VO line | What appears on screen at the same moment |
| --- | --- | --- |
| 0.45 | **Your computer sleeps.** | Anton: YOUR COMPUTER / SLEEPS. The laptop UI dims and CRT-collapses at 1.12–1.30 s. |
| 2.15 | **Buffy doesn't.** | BUFFY / DOESN'T. in lime; the 3D phone wakes (2.04 s) and a "Done. While you slept." bubble flies out of it. |
| 4.65 | **Meet Buffy, the personal assistant inside Freebuff.** | "Meet Buffy." (Google Sans Flex Bold), "The personal assistant." / "Inside Freebuff." underline; real Buffy desktop window + phone float in. |
| 8.45 | **Chatting with Buffy is free, and unlimited.** | Chat exchange (Book a table for Friday → Done — 7:30 pm, window table), giant green FREE. (9.47), lime-highlighted UNLIMITED. (10.35), "No limits. No upgrade." |
| 12.10 | **Buffy sets reminders, flags alerts from your connected apps, and can shop and book for you.** | "Buffy gets it done." + tag chips Reminders / Alerts / Shopping / Bookings; four notification cards land on the phone in sync. |
| 19.00 | **Freebuff gives you Code. Chat. And Buffy.** | Three real UI cards cascade: Code, Chat, Buffy; "ALL IN FREEBUFF". |
| 24.20 | **And Freebuff runs in the cloud.** | RUNS IN / THE CLOUD. over the sunrise plate. |
| 26.90 | **So close your laptop, and go live your life.** | CLOSE YOUR / LAPTOP. → GO LIVE / YOUR LIFE. |
| 30.40 | **The work keeps going.** | THE WORK / KEEPS GOING. + "Task done — While you were away" card. |
| 36.95 | **Projects. Chats. Reminders. Alerts. Shopping. Bookings. Handled.** | Seven kinetic words over 3D Buffy with a 01/07 chapter counter; HANDLED. holds with a "BY BUFFY" pill. |
| 45.75 | **So how is it free?** | HOW IS / IT / FREE? (question mark bursts). |
| 47.85 | **Non-intrusive ads pay for it.** | "Non-intrusive ads / pay for it." + real freebuff.com/free screen with the Northwind Hosting ad banner ringed ("ONE QUIET AD") and the mobile view; "FREE FOR YOU" stamp. |
| 50.50 | **That is why chatting with Buffy is free, and unlimited.** | "Chatting with Buffy is / FREE, / AND / UNLIMITED." + real Buffy window and phone. |
| 57.10 | **Freebuff. One free AI, for everything.** | 3D logo plate; "ONE FREE AI." + "FOR EVERYTHING."; CTA "Start free at freebuff.com" and "Chatting with Buffy is free and unlimited." |

Spoken length: 38.8 s of speech across 63.4 s. Voice is ducked-friendly: music drops about 6 dB under every line. Whisper recognises all 14 lines in order from the final mix, with two homophone slips ("Code → cold", "Handled → handling") that are clear in context on screen (§5).

---

## 3. Shot by shot

### A. Hook (0.00–4.30) — 3D `night` plate
Night living room, cold moonlight through a six-pane window, snow-like dust in the air, brass lantern, dark wood table with an open laptop and a black phone. The laptop screen carries a mini Code UI and dies at frame 34 (1.13 s) with a light bloom and the first title collapsing like a CRT. At frame 62 (2.07 s) the phone wakes: a white screen, a cyan glow, a shock ring, then the "Done. While you slept." bubble slides out while BUFFY DOESN'T. slams in lime with an underline swipe. In: 8 % punch-in zoom and 16 px shake decaying over 10 frames. Out: zoom + cream flash (4.02–4.30). Music: opening impact + sparse piano.

### B. Meet Buffy / free & unlimited (4.30–11.75) — cream 2D, real UI
- **B1 (4.30–8.1):** cream background with slow green and gold glows, Freebuff wordmark bug top-left, green pill "INSIDE FREEBUFF". Real `buffy_app.png` window (880 px wide, rounded 44 px, −2.6° tilt, 48 px blur shadow) and real `buffy_phone.png` (322 px, +4.8°) float over a thin green orbit ring; both enter with an overshoot and bob continuously. Headline, sub-line and "Inside Freebuff." build word by word on the voice, with a green underline wipe.
- **B2 (8.2–11.75):** the phone glides to lower right; a live chat plays ("Book a table for Friday." → typing dots → "Done — 7:30 pm, window table.") with two claim chips "Unlimited chats" and "Free, always". FREE. hits at 9.47 (Anton 326 px, green, shock rings, lime sparkles, 1.85× scale slam); UNLIMITED. hits at 10.35 in ink on a lime highlight wiping left to right. Out: brand-green circle wipe (11.55–11.75).

### C. What Buffy does (11.75–18.60) — cream 2D, real UI
"WHAT BUFFY DOES" pill, "Buffy gets it done." headline, four tag chips that light up green as each card lands, real `buffy_phone.png` (482 px) swaying slightly toward each arrival (spring reaction). Four white notification cards with vector icons: *Reminder set · Call the plumber · 6:00 pm* (clock, 12.66 s), *Alert flagged · Client email · Urgent* (bell, 14.18 s), *Order placed · Arrives tomorrow* (bag, 16.52 s), *Booking confirmed · Table for 2 · Fri 7:30 pm* (calendar, 17.16 s). Each lands on the word with an overshoot, ring pulse, swish and ascending ding. Karaoke captions at the bottom. Out: darkening zoom to ink (18.36–18.60).

### D. Code · Chat · Buffy (18.60–24.00) — dark ink 2D, real UI
Deep green-black set, watermark wordmark, two orbit rings with travelling glints, "WHAT YOU GET" lime pill. Real `code_app.png` (770 px, −3.4°) lands first with a "CODE" chip, then real `chat_window.png` (+2.6°) with a gold "CHAT" chip, then real `buffy_phone.png` (302 px, +5°) with a lime "BUFFY" chip. The group pushes in 4 % through the end. "ALL IN FREEBUFF" pill. Out: warm flare sweep + cream flash into the sunrise.

### E. Cloud / life / work (24.00–32.00) — 3D `dawn` plate
Warm sunrise through the same window, golden haze and dust, 3D Buffy standing on the coffee table beside the lit phone (real UI mock tracked onto its screen), closed laptop on the left. Camera pushes in slowly (2D zoom 1.03 → 1.09) and pans up the frame on the `dawn` hero plate; `plate_xf()` keeps the tracked phone screen locked. Typography (Anton, white with warm shadows): RUNS IN / THE CLOUD. (LIME), CLOSE YOUR / LAPTOP. (GOLD), GO LIVE / YOUR LIFE. (GOLD), THE WORK / KEEPS GOING. (LIME) — each block slams in on its words, gets a highlight wipe, exits up before the next. Rising sync arcs pulse from the phone during the cloud line; "Task done — While you were away" card pops at 30.78. Out: white flash (31.84–32.00).

### F. Build (32.00–36.60) — beat-cut 2D montage, growing shake
Seven rhythm-locked cuts, each with a white flash on the cut, radial speed lines and a shake that grows from 4 px to 18 px:
1. 32.00–32.85: ALWAYS ON. + real `code_app.png` zooming out, lime underline, green grid.
2. 32.85–33.475: FREE. TO CHAT WITH BUFFY (cream) + `buffy_phone.png`.
3. 33.475–34.10: UNLIMITED. (ink on lime wipe, dark) + `free_phone.png` with its real Lumen Notes ad banner.
4. 34.10–34.725: CODE. CHAT. BUFFY. with the three cards fanning in at 0.07 s intervals.
5. 34.725–35.35: callback YOUR COMPUTER / SLEEPS. (night-blue) + `buffy_app.png`, which dims as it "falls asleep".
6. 35.35–35.90: callback BUFFY / DOESN'T. (lime, shock ring) + `buffy_phone.png`.
7. 35.90–36.44: six slices of 0.09 s — PROJECTS (ink) · CHATS (cream) · REMINDERS (green) · ALERTS (ink) · SHOPPING (gold) · BOOKINGS (forest) — with progress dots and accelerating swishes. Blackout 36.44–36.60 with a pulsing lime dot.

### G. Drop (36.60–45.40) — 3D `buffy` hero + 2D feature montage
- **36.60–41.60, 3D `buffy` plate:** hero shot of 3D Buffy waving on the sunlit coffee table at frame left, the phone standing fully in frame at right with its tracked chat screen (Buffy UI, lime glow). Camera punches in 10 % with a 20 px shake on the drop, then pushes in slowly (2D zoom to 1.055) with a slight upward pan on the `buffy` hero plate; `plate_xf()` keeps the tracked phone screen locked. On the drop: 10 % punch-in, 20 px shake, white flash, lime + gold shock rings, 24 sparkles. Seven kinetic words (Anton, fit to 984 px, 1.6× slam, shrink-out, underline bar in the accent colour, icon badge, chapter chip "01 / 07"):
  **PROJECTS** (36.95, white, lime underline) · **CHATS** (37.37, gold) · **REMINDERS** (38.15, white) · **ALERTS** (38.69, lime) · **SHOPPING** (39.39, white, gold underline) · **BOOKINGS** (39.85, gold) · **HANDLED.** (40.53–41.60, lime, check badge, pulsing rings, "BY BUFFY" pill).
- **41.60–45.40, feature montage** — six 0.625 s cuts on the beat, each with a word, index dots and a real UI card:
  PROJECTS (`code_app.png`, dark) · CHATS (`chat_doc0.png`, cream, ink word on a gold highlight) · REMINDERS (`free_phone.png` with white border, brand green) · ALERTS (`free_ad.png`, dark + gold) · SHOPPING (`buffy_phone.png`, cream, ink word on a lime highlight) · BOOKINGS (`buffy_app.png` with gold border, dark + gold). Out: fade to black 45.30–45.40.

### H. How is it free? → ads → why → pre-logo (45.40–56.00)
- **45.40–45.75:** black breath with a pulsing lime dot and two rings.
- **45.75–47.22:** HOW IS / IT / FREE? — Anton 252/336 px, FREE? in lime with double shock ring and sparkles; caption "SO HOW IS IT FREE?".
- **47.22–47.62:** green circle wipe swept by a cream circle wipe.
- **47.62–50.50, ads:** cream; "THE ANSWER" deep-green pill; "Non-intrusive ads / pay for it." (second line green, underline wipe). Real `free_ad.png` (760 px, −2.2°) showing the authentic Freebuff free-tier screen (work log, the single Northwind Hosting ad banner, composer). A pulsing gold ring and "ONE QUIET AD" badge call out the banner; real `free_phone.png` (232 px) shows the mobile view; "FREE FOR YOU" green stamp pops at 49.50. Out: slide left (50.20–50.50).
- **50.50–54.02, why:** "THAT IS WHY" ink pill; "Chatting with Buffy is" word by word; giant green **FREE,** (52.16, ring burst + sparkles); "AND" (52.42); **UNLIMITED.** ink on lime highlight (53.10); real `buffy_app.png` and `buffy_phone.png` settle underneath.
- **54.10–56.00, pre-logo:** dark green set, 46 rising lime/gold particles, 2D Freebuff wordmark (740 px) with a light sweep, "ONE FREE AI, FOR EVERYTHING." pill, growing speed lines, ring pulse, white burst 55.70–56.00.

### I. End card (56.00–63.40) — 3D `logo` plate
- **56.00–56.60:** lime-white burst resolving into the deep-green 2D wordmark with speed lines.
- **56.60–60.20, 3D `logo` plate:** the real Freebuff wordmark, imported from its SVG, extruded and bevelled into a glossy lime-green solid that hovers 4.5 cm over a dark mirror floor in a deep-green studio. A focused green halo glows on the matte backdrop behind it, a warm gold rim sits on the left edge and a lime rim on the right, a strip light runs along the top bevels and a soft key spot picks out the wordmark and its reflection. In the full 3D sequence the camera drifts in and slightly right (58 mm, f/4); in this cut the frame-54 hero plate gets a slow 2D push-in (zoom 1.02 → 1.04, then to 1.085 during the hold). Top: cream wordmark eyebrow (pops on "Freebuff", underline sweep at 57.10) and "ONE FREE AI." (Google Sans Flex Bold; "free" in lime) at 57.86–58.22. Bottom: "FOR EVERYTHING." (Anton, "EVERYTHING." in lime with highlight wipe) at 58.54 / 59.02.
- **60.20–63.40, hold:** slow push-in on the plate with a reflection sweep; green CTA pill "Start free at freebuff.com" with arrow (pops 60.26, gentle pulse), "Chatting with Buffy is free and unlimited." beneath (60.78). Global fade to black 62.95–63.40.

---

## 4. Captions

- `captions.srt`: 38 cues, 1–3 words per cue, timed from Whisper word alignment of the Kokoro lines (`scripts/voice_timing.py`). Uppercase, punctuation kept. Use it for muted autoplay on platforms that ask for a sidecar file.
- Burnt-in captions: the film uses **open captions throughout, in two forms**. Where the narration names things that no headline repeats — "Buffy sets reminders, flags alerts from your connected apps, and can shop and book for you." (section C) and "Freebuff gives you Code. Chat. And Buffy." (section D) — a karaoke caption runs at the bottom (Google Sans Flex Bold 62–64 px; active word white on a green pill with a small spring pop; spoken words at 62 % and upcoming words at 46 % on dark plates, ink on cream plates). In the other seven sections the headline typography is the caption: every spoken word appears on screen in sync with the voice, so a second caption is not burnt in.
- White-on-image text always sits on a dark gradient veil or soft shadow.

---

## 5. Sound

- **Score** (`scripts/score.py` → `audio/music.wav`): original, synthesised. Piano arpeggios and a slow top-line melody, five-voice detuned string pads and string melody (octaves, shimmer layer in the drop), sub bass, kick/clap/snare/hats, snare rolls and pitch risers in the builds, impacts on 0.02 / 36.60 / 56.60, convolution reverb, sidechain pump during the drop, master EQ and soft-knee limiter. −14 LUFS.
- **Mix** (`scripts/mix.py` → `audio/mix.wav`): VO normalised and presence-EQ'd, music ducked ≈ 6 dB under speech (attack 60 ms, release 300 ms), CC0 whooshes/swishes/impacts/clicks + synth dings/ticks/blips placed on cuts, final loudness −14.0 LUFS, true peak −1.4 dBFS, 48 kHz stereo. Stems in `audio/stems/`.
- Whisper round-trip on `mix.wav`: all 14 lines recognised in order (one homophone slip "Code → cold" and "Handled → handling", both clear in context on screen).

---

## 6. 3D render notes

| Shot | Plate used | Resolution | Engine | Samples | Denoise | Device (measured) |
| --- | --- | --- | --- | --- | --- | --- |
| night | frame 1 | 1080×1920 | Cycles (Blender 4.5.3) | 48 (adaptive) | OpenImageDenoise (albedo + normal) | CPU, 792 s |
| dawn | frame 1 | 1080×1920 | Cycles | 48 | OIDN | CPU, 820 s (parallel with night) |
| buffy | frame 1 | 1080×1920 | Cycles | 48 | OIDN | CPU, 408 s |
| logo | frame 54 | 1080×1920 | Cycles | 48 | OIDN | CPU, 143 s |

The four 3D hero shots in this cut are single 1080×1920 hero plates (48 samples + OIDN) rendered locally with Cycles on a 4-core CPU. The camera moves are smooth 2D pushes, pans and hit-shakes applied in `plate()` (`zoom`, `cx/cy`, `dx/dy`); `plate_xf()` moves the tracked screen quads by the same crop window, so the UI overlays stay pixel-locked to the laptop and phone screens at every zoom level.

Full camera-move sequences for all four shots (615 frames: night 126, dawn 225, buffy 156, logo 108; 5.2 GB of source assets compressed to a 52 MB private Kaggle dataset `cameronorrx/freebuff-3d-assets`) are staged in `scripts/build_kaggle_kernel.py` and `scripts/freebuff_scene.py --mode frames` for a dual-GPU Kaggle run (`cameronorrx/freebuff-3d-frames`, two NVIDIA T4 GPUs in parallel, `--gpu0 "dawn,logo" --gpu1 "night,buffy"`). The kernel was pushed and stayed QUEUED because Kaggle's free T4 capacity was saturated on the production day (`kaggle quota` showed 0 of 30 GPU hours used; an L4 request was scheduled on CPU instead). If the kernel finishes, unzip `out.zip` and re-run `render.py frames` + `assemble.py` to swap in the camera-move plates; nothing else changes. `shots/track/*_track.json` gives the four screen-corner coordinates per frame for night, dawn and buffy; the 2D compositor maps the UI onto those quads with a supersampled perspective transform (`paste_quad` in `scripts/film_common.py`).

---

## 7. What needs Cameron's OK before publishing

1. **Voice** — Kokoro `am_michael` (synthetic US male). Happy to switch voice or speed.
2. **Wording** — all product claims come from freebuff.com copy, quoted in `sources.md`; the supporting micro-copy and section labels ("Buffy gets it done.", "No limits. No upgrade.", "One quiet ad", "Free for you", "WHAT YOU GET", "WHAT BUFFY DOES", "THE ANSWER") and all notification card content (plumber, client email, table for two) are illustrative examples written for the edit.
3. **Ad screenshot** — the ads section shows real freebuff.com/free screenshots that include the placeholder advertiser "Northwind Hosting" and "Lumen Notes". If those should be swapped or blurred for publishing, say so.
4. **Brand font licence** — Freebuff Sans Soft and Google Sans Flex were taken from freebuff.com; confirm the advert is covered for paid media use.
5. **Logo** — the 3D wordmark is extruded from the real SVG and rendered as a glossy lime-green solid over a mirror floor on a dark set (not the flat brand green). Confirm the treatment is fine for the brand.
