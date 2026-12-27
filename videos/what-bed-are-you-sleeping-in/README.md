# What Bed Are You Sleeping In?

A fast, funny 9:16 ranked countdown for Cameron. Ten sleeping surfaces, scored from hardest to softest, with a luxury king bed as the winner.

## Final video

- **File:** `what-bed-are-you-sleeping-in.mp4`
- **Format:** 1080 × 1920, 30 fps, H.264 High + AAC stereo, about 58.8 seconds
- **Size:** 17,409,425 bytes (about 17.4 MB)
- **Loudness:** −14.0 LUFS integrated, −1.1 dBFS true peak
- **Poster:** `poster.jpg` (frame at 0.5 s, pulled from the final MP4)

## Tier list and hardness scores

| Rank | Sleeping surface | Hardness / 10 | The joke |
| ---: | --- | ---: | --- |
| 10 | Bare floor | 10.0 | Just you, the ground, and regret. |
| 9 | Concrete slab | 9.6 | Cold as a freezer. Bouncy as a parking lot. |
| 8 | Solid rock | 9.2 | Sleep like a caveman. Wake up shaped like a question mark. |
| 7 | Straw pallet | 8.5 | Hay on stone. Rustic? Yes. Comfortable? No. |
| 6 | Wooden plank | 7.8 | Pirates slept here. You will not. |
| 5 | Prison cot | 6.9 | Thin steel. Thinner mattress. Zero sympathy. |
| 4 | Bunk bed | 5.8 | It squeaks, the ceiling is close, and someone steals the bottom bunk. |
| 3 | Air mattress | 4.5 | Four point five at midnight. By two a.m., you are on the floor. |
| 2 | Cheap mattress | 3.1 | Springs in your back. A crater in the middle. |
| 1 | Luxury king bed | 0.5 | Winner: cloud sheets, a mountain of pillows, room to sprawl. |

## What is in the edit

- Hook in the first 2 seconds: "Think your bed is hard? You have no idea."
- Title card: "What Bed Are You Sleeping In?" / "The Hardest Bed Countdown".
- 10 ranked tiers, each with its own generated image, accent color, zoom or pull-back, impact shake, cut, hardness meter, and score card.
- Word-by-word kinetic captions synced to the voiceover.
- Closing question: "What bed are you sleeping in?" plus "Comment your hardness score" and "Follow for more rankings".
- High-energy original score that shifts from dark and heavy to a bright, warm finale.
- Sound effects for cuts, score slams, stone grind, buzzer, bunk squeak, air hiss, sad trombone, and winner chime.

## Folder map

```text
what-bed-are-you-sleeping-in.mp4     final deliverable
poster.jpg                           cover frame from the final MP4
README.md                            this file
scripts/
  narration.txt                      voiceover script
  tts.py                             free Edge neural voice + word timings
  audio.py                           original music synth + final audio mix
  render.py                          frame renderer and H.264/AAC encoder
images/                              10 generated 9:16 tier images
audio/                               voiceover, SFX, music, final mix, timing JSON
fonts/                               Anton + Barlow Condensed (SIL OFL, licences included)
cards/
  tier-contact-sheet.jpg             all 10 tier images on one sheet
  final-contact-sheet.jpg            16 frames pulled from the final MP4
  final-frames/                      those 16 frames as separate JPEGs
```

## Rebuild from this folder

Needs Python 3.12+, Pillow, NumPy, `edge-tts`, and FFmpeg on PATH.

```bash
python3 -m pip install --break-system-packages pillow numpy edge-tts

# 1. Regenerate the voiceover and raw word timings (needs internet).
python3 scripts/tts.py

# 2. Speed the voice by 6% and scale the word timings to match.
ffmpeg -y -i audio/voiceover.mp3 -filter:a "atempo=1.06" -ar 48000 -ac 1 audio/voiceover-fast.wav
python3 - <<'PY'
import json
from pathlib import Path
p = Path("audio")
w = json.loads((p / "voiceover-words.json").read_text())
for x in w:
    x["start"] = round(x["start"] / 1.06, 4)
    x["end"] = round(x["end"] / 1.06, 4)
(p / "words-scaled.json").write_text(json.dumps(w, indent=2))
PY

# 3. Rebuild the music and audio mix.
python3 scripts/audio.py

# 4. Render the final MP4 (about 2 to 3 minutes here).
python3 scripts/render.py --render --crf 22 --preset medium

# 5. Check the result.
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of default=nw=1 what-bed-are-you-sleeping-in.mp4
ffmpeg -v error -i what-bed-are-you-sleeping-in.mp4 -f null -
```

## Credits and notes

- **Images:** all ten tier pictures are AI-generated for this video. They are illustrative, not real photos.
- **Voice:** synthetic neural voice (Microsoft Edge TTS, `en-US-AndrewNeural`, +32% rate, then 1.06× speed). Check the voice provider's terms before commercial use.
- **Music:** original instrumental score composed in code by `scripts/audio.py`; no third-party song or sample.
- **Sound effects:** generated with the Freebuff sound tool.
- **Fonts:** Anton and Barlow Condensed from Google Fonts, SIL Open Font License; licence files are in `fonts/`.
- The day's built-in voice and music quotas were already used up, so the voice comes from Edge TTS and the score is synthesised locally.

## Delivery

- Gmail draft created for `cameronorr2011@gmail.com` with the file details and repo path. It was not sent.
- The MP4 is not attached to that draft: this chat has no local-file upload path into Gmail, and outbound tunnel routes were blocked. Attach the file from the chat download link if a phone-ready copy is needed.
- QuickShare is not available in cloud chats.
