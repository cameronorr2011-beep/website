## 17. Music generation tools (added 2026-12-29)

Free, open music generation. No paid API and no key. Installed on the cloud
workspace outside the git tree (`~`, not committed):

- **ACE-Step 1.5** — main text-to-music model (full songs with vocals from
  tags + lyrics). Code: `~/ACE-Step-1.5` (official `git clone` + `uv sync`,
  venv `.venv`, 7.6 GB). Weights: `~/ACE-Step-1.5/checkpoints` (9.4 GB:
  `acestep-v15-turbo` DiT, VAE, `Qwen3-Embedding-0.6B`, `acestep-5Hz-lm-1.7B`).
  Licence: MIT (repo `LICENSE` and Hugging Face model card; the brief said
  Apache 2.0, the files say MIT).
- **Demucs 4.1.0** — stem separation (`htdemucs`). Venv: `~/demucs-venv`
  (1.1 GB, CPU torch). Licence: MIT.
- **ffmpeg** — already on PATH. Trim, fades, `loudnorm`, MP3 export.
- **HeartMuLa** (`github.com/HeartMuLa/heartlib`, Apache 2.0) — backup only,
  not installed because ACE-Step worked.

How to call (scripts live in the website repo, `music/tools/`):

```bash
bash music/tools/setup_music.sh                    # repeat install (uv, clone, patch, weights, demucs)
~/ACE-Step-1.5/.venv/bin/python music/tools/generate_phonk.py \
  --caption-file music/phonk/caption.txt --lyrics-file music/phonk/lyrics.txt \
  --out-dir music/phonk/candidates --seeds 1107 2203 1408 3301 --duration 130 --steps 8
~/demucs-venv/bin/demucs -n htdemucs --two-stems vocals -o out song.wav
bash music/tools/master_phonk.sh in.wav music/phonk phonk   # trim, fades, -14 LUFS, TP < -1 dBFS, WAV + MP3
```

Notes:

- **CPU only here.** No GPU in the cloud workspace (4 cores, 15 GB RAM).
  Upstream uses float32 on CPU and gets OOM-killed; `setup_music.sh` patches
  it to accept `ACESTEP_CPU_DTYPE=bfloat16` (set by the scripts). Use
  DiT-only mode (`thinking=False`, no LM). It is slow: 25 s screen clip about
  4 to 6 min, 130 s full song about 38 min. `generate_music()` defaults to a
  600 s timeout; the scripts set `ACESTEP_GENERATION_TIMEOUT=7200`.
- **Kaggle:** T4 GPU is preferred for big jobs, but the connected Kaggle
  plugin can only list/pull kernels and check status. It cannot create or
  run a kernel. Use Kaggle when a kernel can be pushed there.
- Full setup notes and timings: `music/MUSIC-SETUP.md` (website repo).
