# Freebuff advert — sources, licences and credits

Every asset in this film is either made for it, captured from Freebuff's own public site, or released under CC0 / Apache-2.0 / SIL OFL. No third-party music, no stock footage, no AI video generators.

## Voice (text to speech)

| Item | Detail |
| --- | --- |
| Engine | **Kokoro-82M** (v1.0 ONNX build via `kokoro-onnx`), running locally on CPU |
| Licence | **Apache-2.0** (model weights and inference code) — commercial use allowed |
| Voice | `am_michael` (US English, male), speed 0.95 |
| Files | `audio/kokoro/am_michael/*.wav` — 14 lines generated from `scripts/lines.py` with `scripts/tts_kokoro.py` |
| Not used | Microsoft Edge TTS (the endpoints returned `ConnectionClosedBeforeAudio` / close code 1006 during production, so it was dropped) |
| QA | Word timings aligned with `faster-whisper` (MIT) in `scripts/voice_timing.py` → `audio/vo_timing.json`. The finished mix was transcribed back by Whisper to confirm all 14 lines stay intelligible over the music and effects. |

The voice is synthetic. It is not Cameron's voice. Please confirm the Kokoro `am_michael` voice is the one you want before publishing (re-generation is one command, see README).

## Music

| Item | Detail |
| --- | --- |
| Title | Original score for this advert (no title, no third-party samples) |
| Composer | Synthesised note by note in `scripts/score.py` (numpy additive piano, detuned saw strings, sub bass, synthesised kick/clap/snare/hats, risers, impacts, convolution reverb) |
| Licence | Original work made for this project — **no licence or attribution needed** |
| Tempo / key | 96 BPM, A minor resolving to C major; bar = 2.5 s, grid origin 1.60 s; drop on bar 15 at **36.60 s**; final resolve on bar 23 at **56.60 s** |
| Output | `audio/music.wav` (48 kHz stereo, −14 LUFS) |
| Note | The music in `.assets/music` (Kevin MacLeod, CC BY 4.0) was **not** used. |

## Sound effects

Freesound items from the project asset library (`.assets/sfx/freesound`, not committed). All **CC0 1.0** (public domain, attribution optional — credited here).

| ID | Title | Author | Licence | Used for |
| --- | --- | --- | --- | --- |
| 754422 | [Deep Cinematic Impact 3](https://freesound.org/people/zazz.sound.design/sounds/754422/) | zazz.sound.design | CC0 1.0 | opening hit (0.02 s), drop (36.60 s), final resolve (56.60 s) |
| 685732 | [Long Hit Reverb](https://freesound.org/people/xkeril/sounds/685732/) | xkeril | CC0 1.0 | tail wash under the drop and the end card |
| 222493 | [Digital Data Whoosh](https://freesound.org/people/qubodup/sounds/222493/) | qubodup | CC0 1.0 | scene transitions (4.0, 11.5, 18.3, 23.7, 31.9, 41.4, 50.2, 54.0 s …) |
| 830856 | [Whoosh Low](https://freesound.org/people/MeanRaccoon/sounds/830856/) | MeanRaccoon | CC0 1.0 | build cuts, feature-montage cuts, circle wipe |
| 393811 | [Swish Single 4](https://freesound.org/people/deleted_user_6479820/sounds/393811/) | deleted_user_6479820 | CC0 1.0 | six rapid build flashes, word hits, UI arrivals |
| 553077 | [Foley Camera Button](https://freesound.org/people/Nox_Sound/sounds/553077/) | Nox_Sound | CC0 1.0 | soft UI clicks (card landings, CTA) |

Synthesised in `scripts/mix.py`: notification dings (sine bells), kinetic-word ticks, laptop power-down blip, phone wake blip.

## 3D assets (Blender 4.5.3, Cycles, 48 samples + OIDN, 1080×1920 hero plates on CPU)

All from Poly Haven / ambientCG under **CC0 1.0** (public domain, attribution optional).

| Asset | Source | Licence | Use |
| --- | --- | --- | --- |
| Rogland Clear Night (HDRI) | https://polyhaven.com/a/rogland_clear_night | CC0 1.0 | night living-room lighting |
| Belfast Sunset (pure sky) (HDRI) | https://polyhaven.com/a/belfast_sunset_puresky | CC0 1.0 | sunrise key + rim for dawn / drop shots |
| Qwantani Dawn (pure sky) (HDRI) | https://polyhaven.com/a/qwantani_dawn_puresky | CC0 1.0 | haze tint and fill for dawn / drop shots |
| Studio Small 08 (HDRI) | https://polyhaven.com/a/studio_small_08 | CC0 1.0 | logo studio reflections |
| Sofa 01 | https://polyhaven.com/a/Sofa_01 | CC0 1.0 | living-room set |
| ArmChair 01 | https://polyhaven.com/a/ArmChair_01 | CC0 1.0 | living-room set |
| Coffee Table 01 | https://polyhaven.com/a/CoffeeTable_01 | CC0 1.0 | hero table (laptop, phone, Buffy) |
| Lantern 01 | https://polyhaven.com/a/Lantern_01 | CC0 1.0 | warm practical light |
| Anthurium Botany 01 | https://polyhaven.com/a/anthurium_botany_01 | CC0 1.0 | plant styling |
| Calathea Orbifolia 01 | https://polyhaven.com/a/calathea_orbifolia_01 | CC0 1.0 | plant styling |
| Dark Wood (PBR texture) | https://polyhaven.com/a/dark_wood | CC0 1.0 | floor |
| Fabric 030 (PBR texture) | https://ambientcg.com/view?id=Fabric030 | CC0 1.0 | rug |
| Buffy figure | Original mesh, materials and rigging made for this film in `scripts/freebuff_scene.py` | Original work | 3D Buffy mascot |
| Laptop / phone models | Original meshes made for this film in `scripts/freebuff_scene.py` | Original work | physical screens for the real UI |

The asset library (`cameronorrx/freebuff-3d-assets` on Kaggle) is a private, downscaled copy of these CC0 files used only as render input. It is not published.

## Brand assets and real product UI

| Item | Source | Notes |
| --- | --- | --- |
| Freebuff wordmark | `freebuff-logo.svg` captured from freebuff.com (Dec 2026) | Freebuff trademark, used here for a Freebuff advert. Extruded into the 3D logo shot; rasterised to PNG in `assets/wordmark_*.png` for 2D use. |
| Product screenshots | Captured from the live freebuff.com pages (`/`, `/free`, `/buffy`, `/chat`, Code) with Playwright at 3× pixel density | `shots/ui/*.png` (buffy_app, buffy_phone, code_app, chat_window, chat_phone, free_ad, free_phone …). These are real screens, not mock-ups. |
| Tiny UI drawn inside tracked 3D screens | `scripts/film_common.py → screen_mock()` | Simplified illustrations for the 180–900 px device screens in the 3D plates (a code editor, the Buffy chat, the phone wake screen). The large, readable UI shots are the real captures. |
| Notification cards | `scripts/film_common.py → feature_card()` / `bubble_sprite()` | Illustrative examples of what Buffy can do (plumber reminder, client-email alert, order, table booking, "Done. While you slept."). Example content only — not real customer data. |
| Brand fonts | `freebuff_sans_soft_latin.p.*.woff2` and `google_sans_flex_latin_normal.p.*.woff2` downloaded from freebuff.com, converted to TTF and instanced to the weights in `fonts/FreebuffSansSoft-{Bold,SemiBold}.ttf` and `fonts/GoogleSansFlex-{Bold,SemiBold,Medium}.ttf` with fontTools | Freebuff / Google brand fonts. Used only for this Freebuff advert. Not committed; see README for the file list. |
| Display fonts | Anton, Barlow Condensed (Google Fonts) | **SIL Open Font License 1.1** |

## Claims used in the film

All product statements come from Freebuff's own public copy captured on 2026-12-29:

| Line in the film | Where it comes from |
| --- | --- |
| "Meet Buffy, the personal assistant inside Freebuff." | freebuff.com/buffy — "Hey, I'm Buffy… The personal assistant inside Freebuff" |
| "Chatting with Buffy is free and unlimited." | freebuff.com — "Chat with Buffy, free and unlimited" copy |
| "Buffy sets reminders, flags alerts from your connected apps, and can shop and book for you." | freebuff.com/buffy feature copy |
| "Freebuff gives you Code. Chat. And Buffy." | freebuff.com — the three Freebuff modes |
| "Freebuff runs in the cloud. So close your laptop and go live your life. The work keeps going." | freebuff.com — work keeps running in the cloud when your computer sleeps |
| "Projects. Chats. Reminders. Alerts. Shopping. Bookings. Handled." | freebuff.com/buffy — list of what Buffy handles |
| "Non-intrusive ads pay for it." | freebuff.com — non-intrusive ads keep Freebuff free |
| "Freebuff. One free AI, for everything." | freebuff.com — tagline |
| "Start free at freebuff.com" | Call to action (the site is free to start) |

Supporting micro-copy written for the edit: "Buffy gets it done." (echoes the site's "gets it done" wording), "No limits. No upgrade.", "Free, always.", "Unlimited chats.", "One quiet ad", "Free for you", "By Buffy". Section labels and eyebrows set in the edit, built from those same claims: "WHAT YOU GET", "WHAT BUFFY DOES", "THE ANSWER", "ALL IN FREEBUFF", "INSIDE FREEBUFF", "TO CHAT WITH BUFFY", "CHATTING WITH BUFFY IS", "ONE FREE AI." / "FOR EVERYTHING." (the site tagline, split across lines), the chapter chips "01 / 07" … "07 / 07" and the cover line "HANDLED. / BY BUFFY". Example notification content and chat lines ("Book a table for Friday." → "Done — 7:30 pm, window table.") are fictional. No numbers, prices, user counts, model names or vendor names are claimed anywhere in the film.

## Software and services

- **Blender 4.5.3 LTS** (GPL-3.0) — 3D scenes, rendered with Cycles. The plates used in this cut are four 48-sample 1080×1920 hero frames rendered locally on CPU (6.8–13 min each). Earlier look tests ran on Kaggle's CPU pool (an L4 request was scheduled on CPU); the 615-frame dual-T4 sequence kernel (`cameronorrx/freebuff-3d-frames`, private) was staged and pushed but stayed QUEUED because Kaggle's free T4 capacity was saturated, so it is not the source of the plates in this cut.
- **FFmpeg 7.0.2** (LGPL/GPL build with libx264 and AAC) — H.264/AAC encode.
- **Python**: Pillow, numpy, scipy, soundfile, pyloudnorm, faster-whisper, Playwright, nbformat (open source).
- **Kaggle** — look-test renders and the staged (queued) 615-frame GPU sequence; the Kaggle account is Cameron's, and the kernel/dataset are private.
- **Google Drive** — review copies of the finished film only.
