# Phonk song — "Memphis pull up" (dark Memphis phonk)

Generated on 2026-12-30 (UTC) with ACE-Step 1.5 in the cloud workspace.
Free, open tools only. No paid API and no key. Acceptable disclosure: this is
AI-generated music.

## Files

| File | What it is |
| --- | --- |
| `phonk-master.wav` | Master: 48 kHz, stereo, 24-bit PCM WAV, 124.4 s (2:04) |
| `phonk.mp3` | MP3 copy: 320 kbps, 48 kHz stereo, 124.5 s |
| `prompt-tags.md` | Chosen caption/tags, variant caption, lyrics, settings |
| `caption.txt`, `caption-b.txt`, `lyrics.txt` | Raw prompt inputs fed to the model |
| `candidates.md` | Four candidates, measurements, and why the winner won |
| `../../music/tools/` | Setup, generation, analysis and mastering scripts |
| `../MUSIC-SETUP.md` | What was installed, what worked, CPU/Kaggle notes |

Intermediate audio that is not committed (kept on the build machine):
`candidates/phonk-raw.wav` (raw 130 s render) and `screen/*.wav` (four 25 s
screening clips). The scripts rebuild them.

## Result

- Length: 124.44 s (2:04) after trimming trailing silence and adding fades.
- Loudness: -13.8 LUFS integrated, loudness range 4.0 LU, true peak
  -1.5 dBFS in the WAV master and -1.1 dBFS in the MP3 (both under -1 dBFS).
- No clipped samples, no flat-topped samples, no DC offset issues.
- Structure (5 s RMS windows, dB): quiet dark strings intro -19 to -16, build
  to -13.2, a break around 55-60 s at -23.9, then sustained drop energy
  -15.3 to -14.7, ending with a 2.5 s fade-out and no clicks.

## Prompt and model

- Model: `acestep-v15-turbo` (2.0B DiT) from ACE-Step 1.5, text2music,
  `thinking=False` (DiT-only; the 5 Hz LM is not used on CPU).
- Caption (prompt A, winner): see `caption.txt`. Tags cover dark Memphis
  phonk, 140 BPM, A minor, dusty cowbell melody, distorted 808 bass with
  clipping/slides, crunchy lo-fi drums, vinyl crackle, tape hiss, chopped
  pitched Memphis vocal chants, cinematic intro, hard drop, clean ending.
- Lyrics: short original chopped phrases in `lyrics.txt` with
  `[Intro]`, `[Drop]`, `[Break]`, `[Outro]` section tags.
- Seed 2203, 140 BPM, A minor, 4/4, 130 s requested, 8 inference steps,
  guidance 1.0 (turbo default).

## How it was made

1. Installed ACE-Step 1.5 (official `git clone` + `uv sync`) and Demucs, plus
   the CPU fixes. See `../MUSIC-SETUP.md` and `../tools/setup_music.sh`.
2. No GPU was available. The Kaggle plugin here can only list/pull kernels and
   check status, so Kaggle T4 could not be used. Ran on CPU (4 cores, 15 GB
   RAM) with bfloat16 weights and no LM. A 130 s song took 2268 s (37.8 min):
   about 2 min for the DCW setup, 17 min diffusion, 16 min tiled VAE decode.
3. Screened 4 candidates (2 prompts x 2 seeds) as 25 s, 4-step renders.
   Measured loudness, peak, clipping, transient density, band balance and
   Demucs vocal vs instrumental energy. Pick: prompt A, seed 2203
   (`candidates.md`).
4. Rendered the winner full length (130 s, 8 steps).
5. Mastered with `../tools/master_phonk.sh`: trim silence, 0.15 s fade-in,
   2.5 s fade-out, two-pass ffmpeg `loudnorm` to -14 LUFS with true peak
   -1.5 dBTP, then WAV 24-bit and MP3 320 kbps.

## Notes and limits

- No speaker or headphones exist in this cloud workspace, so nobody listened
  to the track here. The choice and the master were checked with numbers
  (loudness, true peak, clipping, envelope, band balance, Demucs stems).
  Cameron should listen once before posting.
- The raw ACE-Step render reached 0 dBFS before its own normalisation; the
  master has no clipped samples after processing.
- AI-generated music: check platform rules and label it as AI-made where
  needed. Style ("Memphis phonk") is a genre; the lyrics are original.

## Rebuild

```bash
bash music/tools/setup_music.sh
~/ACE-Step-1.5/.venv/bin/python music/tools/generate_phonk.py \
  --caption-file music/phonk/caption.txt --lyrics-file music/phonk/lyrics.txt \
  --out-dir music/phonk/candidates --seeds 2203 --duration 130 --steps 8 \
  --bpm 140 --key "A minor"
bash music/tools/master_phonk.sh music/phonk/candidates/<render>.wav music/phonk phonk
```
