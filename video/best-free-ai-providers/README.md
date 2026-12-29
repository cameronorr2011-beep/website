# 10 Best Free AI Model Providers Right Now

A 2-minute-26 explainer Short in the same countdown style as *What Bed Are You Sleeping In?*: ten provider cards, live counters, visual comparisons, a "THE CATCH" box for each pick, karaoke captions and no presenter. Every price, model name and limit was checked on 29 December 2026 against provider pricing, rate-limit or docs pages (four items are third-party readings of provider consoles, marked in [SOURCES.md](SOURCES.md)).

## Final video

- **File:** `best-free-ai-providers.mp4`
- **Format:** 1080 × 1920 (9:16), 30 fps, H.264 High (yuv420p) + AAC stereo 48 kHz 192 kb/s
- **Length:** 145.9 s (2:25.9) — under the 3-minute Shorts limit
- **Size:** 47,392,698 bytes (45.2 MB), 2.60 Mb/s average
- **Loudness:** −14.0 LUFS integrated, −0.9 dBFS true peak, LRA 1.8 LU
- **Captions:** `best-free-ai-providers.srt` (120 cues, covers the whole script) + karaoke captions burned into the picture on the ten ranked cards (99 of those cues); the hook, title card and outro are set as graphic text
- **Cover / poster:** `cover.jpg` (title-card frame, 1080 × 1920) and `poster.jpg` (first ranked card, pulled from the final MP4)
- **Contact sheet:** `cards/final-contact-sheet.jpg` (20 frames from the final MP4); separate frames in `cards/final-frames/`

## Ranking (10 → 1)

The **Free Value Score** is our editorial rating out of 10 (model strength, how much you get for $0, ease of start). The facts beside it come from the provider sources listed in [SOURCES.md](SOURCES.md).

| Rank | Provider | Score | Free offer on screen | The catch |
| ---: | --- | ---: | --- | --- |
| 10 | **Kaggle** | 6.5 | 30 GPU hours/week on an NVIDIA P100, 56,000+ models | Not a chat app; older P100; 60-minute idle timeout |
| 9 | **Mistral** | 6.8 | Free Vibe plan: latest models, 100+ connectors, 2 project folders | Limited messages/searches/coding; no free API |
| 8 | **Cloudflare Workers AI** | 7.0 | 10,000 Neurons/day free; GPT-OSS 120B/20B, Llama 4 Scout, Gemma 4 26B | DeepSeek, GLM & Kimi need paid billing |
| 7 | **DeepSeek** | 7.3 | Free web + app on DeepSeek V4.1 Flash (updated 14 Dec 2026), 1M context | API is paid ($0.15 in / $0.60 out per 1M off-peak) |
| 6 | **Qwen Chat** | 7.6 | Free Qwen3.7-Plus, Qwen3.8-Max, Qwen4-Max; 1M context | Daily limits not published; 40 video credits/day |
| 5 | **Groq** | 7.9 | GPT-OSS 120B/20B, Qwen3.8 27B, Whisper; 10 RPM, 100 RPD, 200K TPD | Small daily token cap; open models only |
| 4 | **Gwarden** | 8.2 | Limited-time promo: DeepSeek V4.1 Flash 1017 and Gemini 4 Argon at $0/1M tokens; 96 models; 7-day trial | Promo can end; keys via Telegram bot |
| 3 | **OpenRouter** | 8.6 | 30 free model variants (Nemotron 3 Ultra, GLM 5.3, Gemma 4 31B); 50 req/day, 1,000/day after $10 credits | 50 a day is tight until you top up |
| 2 | **Freebuff** | 9.2 | $0, no card, ads pay for it; 30 h/day US pool; 15 h/day on DeepSeek V4.1 Flash; unlimited messages/session; Beam 1.0, Nemotron 3.5 Lightning, Glyph Cluster unmetered | Ad-funded coding agent (web, desktop, terminal), not an open API; daily pool |
| 1 | **Google AI Studio** | 9.5 | Gemini Helium, Gemini 4 Hydrogen, Gemini 3.8 Flash, Gemma 4; 1M context; about 20 requests/day on top models | ~20 requests/day on top models; free prompts improve Google's products |

**Freebuff placement:** Freebuff is pick #2, not #1, and its card says plainly that it is an ad-funded coding agent rather than an open API. It ranks above OpenRouter because the free plan gives about 15 hours a day on DeepSeek V4.1 Flash with unlimited messages per session. Google AI Studio takes #1 because it offers the strongest free models.

## What is in the edit

- **Hook (0:00):** "Strong AI models. Free. Right now." over code-on-screen B-roll.
- **Title card (0:04):** "10 BEST FREE AI MODEL PROVIDERS RIGHT NOW" over a mosaic of the ten real site screenshots, with pills for Ten Providers / Zero Dollars / Ranked 10 to 1.
- **Ten ranked cards (0:08–2:05):** each with a tag line, two-line Anton name, headline badge, 10-segment Free Value Score meter, chips that type in on the voice, a tilted browser card showing the real screenshot with its URL, three metal-textured stat tiles that count up on the spoken numbers, a "CHECKED 29 DEC 2026" stamp, B-roll cuts under the panel, and "THE CATCH" box that slides in on the word "Catch".
- **Karaoke captions:** word-by-word highlighting in the provider's accent colour, 1–4 words per cue, timed from the TTS pauses so no cue crosses a sentence or a provider boundary.
- **Outro (2:05–2:26):** "Pick your trade" board (Chat free? Qwen · DeepSeek · Mistral / API free? Google AI Studio · OpenRouter · Groq / Coding agent? Freebuff / GPU? Kaggle), statement "Free is never quite free. Check the limits. Pick your trade.", "Comment your number one pick" and "Follow for more AI, explained."
- **Sound:** Edge TTS voiceover, ducked music bed, and SFX for whooshes, tiles, catch-card hits, chip ticks and the outro.

## Folder map

```text
best-free-ai-providers.mp4          final deliverable (45.3 MB)
cover.jpg                           title-card frame from the final MP4 (1080 × 1920)
poster.jpg                          first ranked-card frame from the final MP4
best-free-ai-providers.srt          caption file, 120 cues (hook, ten cards, outro)
README.md                           this file
SOURCES.md                          every claim, URL and check date, plus excluded candidates
script.md                           full script, on-screen text and shot list with timecodes
scripts/
  narration.txt                     spoken script (424 words)
  tts.py                            Edge TTS voice + raw word timings (falls back Andrew → Guy)
  audio.py                          music bed, ducking, SFX placement, final mix (-14 LUFS)
  broll.py                          extracts 432×768 @12 fps vertical frames from Pexels clips
  film_data.py                      timeline, provider facts, cue times
  captions.py                       caption tokens, cue chunks and line breaks (imports only film_data)
  render.py                         Pillow frame renderer piped to ffmpeg; --stills, --part i/n, --render
  make_srt.py                       writes the SRT from captions.py (needs no assets or Pillow)
  make_cards.py                     pulls cover, poster, contact sheet and frames from the final MP4
screenshots/                        real captures of all 10 provider sites (29 Dec 2026)
cards/
  screenshots-contact-sheet.jpg     all 10 screenshots on one sheet
  final-contact-sheet.jpg           20 frames from the final MP4
  final-frames/                     those 20 frames as separate JPEGs
audio/                              voiceover.mp3, voiceover-fast.wav, word timings, music.wav, mix.wav
broll/meta.json                     frame-count index for the extracted B-roll (frames are derived, not committed)
fonts/                              Anton + Barlow Condensed (SIL OFL, licence files included)
```

## Rebuild from this folder

Needs Python 3.12+, Pillow, NumPy, `edge-tts`, and FFmpeg on PATH, plus the repo asset library
(the repo has two downloaders for it: `node tools/asset-library/download-linux.mjs --tier 3 --dest .assets` on Linux/macOS, or `download.ps1` on Windows; about 4.5 GB, not committed).

```bash
python3 -m pip install --break-system-packages pillow numpy edge-tts

# 1. Voice and word timings (needs internet; edge-tts voice may vary by day).
python3 scripts/tts.py
ffmpeg -y -i audio/voiceover.mp3 -filter:a "atempo=1.06" -ar 48000 -ac 1 audio/voiceover-fast.wav

# 2. Music, SFX and final mix.
python3 scripts/audio.py

# 3. B-roll frames from .assets/video/pexels/*.mp4.
python3 scripts/broll.py

# 4. Render in 4 parts, join, and add the audio.
for i in 0 1 2 3; do python3 scripts/render.py --part $i/4 --output parts/part_$i.mp4 --crf 21 --preset medium & done; wait
printf "file 'part_0.mp4'\nfile 'part_1.mp4'\nfile 'part_2.mp4'\nfile 'part_3.mp4'\n" > parts/list.txt
ffmpeg -y -f concat -safe 0 -i parts/list.txt -c copy parts/video_silent.mp4
ffmpeg -y -i parts/video_silent.mp4 -i audio/mix.wav \
  -filter_complex "[1:a]loudnorm=I=-14:TP=-1.0:LRA=9[a]" -map 0:v:0 -map "[a]" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart best-free-ai-providers.mp4

# 5. Captions and card images.
python3 scripts/make_srt.py
python3 scripts/make_cards.py

# 6. Check.
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of default=nw=1 best-free-ai-providers.mp4
ffmpeg -v error -i best-free-ai-providers.mp4 -f null -
```

The word timings and all numbers live in the committed `audio/words-scaled.json` and `scripts/film_data.py`, so steps 3–6 rebuild the exact video without step 1. A single-process full render (`python3 scripts/render.py --render`) also works and takes about 12 minutes here; four parallel parts took about 6.5 minutes. The committed `broll/meta.json` indexes the extracted frames; the frames themselves are rebuilt by step 3 (they are not committed).

## Credits and licences

- **Music:** "Carefree" by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0. **This credit line must stay in the video description when published.**
- **Voice:** synthetic neural voice, Microsoft Edge TTS `en-US-GuyNeural` (+38%, then 1.06× speed). `en-US-AndrewNeural` failed with a connection error on 29 Dec 2026, so the build fell back to Guy, the same fallback the earlier film used. Check the voice provider's terms before commercial use.
- **B-roll:** Pexels License clips downloaded through the repo asset library: code-on-screen (6804117), city-night-drone (9847377), developer-multiple-monitors (36328529), programmer-laptop (39006644), forest-sunset (28291384). Extracted but not used: golden-beach-waves (15028198), forest-stream (856973).
- **Sound effects:** seven Freesound CC0 items from the asset library: whoosh-low (830856), digital-data-whoosh (222493), deep-cinematic-impact-3 (754422), long-hit-reverb (685732), swish-single-4 (393811), foley-camera-button (553077), cherry-mx-brown-mechanical-keyboard (432432).
- **Texture:** Poly Haven `metal_plate` (CC0), used for the stat tiles.
- **Fonts:** Anton and Barlow Condensed from Google Fonts, SIL Open Font License; licence files are in `fonts/`.
- **Screenshots:** real captures of each provider's public pages on 29 December 2026, shown inside the film for commentary and news reporting. They remain the property of their respective owners. No sponsorship or affiliate links.
- **Editorial:** the Free Value Score is our opinion; prices, model names and limits are the facts stated in [SOURCES.md](SOURCES.md) as of 29 December 2026. Most come from the provider's own pricing or docs page. Four items come from third-party readings of provider consoles or docs because the provider does not publish the number publicly: Google AI Studio's ~20 requests/day, Qwen Chat's model list and 40 daily video credits, Mistral's no-free-API rule and DeepSeek app usage notes. Free tiers change quickly — re-check before relying on a limit. The title card and outro therefore say "prices, models and limits checked Dec 2026" and "pricing, docs and console limits", not "provider's own site".

## Delivery

- Saved in `video/best-free-ai-providers/`, committed, and pushed to `main` (merge `df69964`, PR #28).
- Nothing was uploaded to YouTube. The file is ready for Cameron to review and upload as a Short.
- Not a medical, legal or financial claim; no paid promotions; no website or store code was touched.
