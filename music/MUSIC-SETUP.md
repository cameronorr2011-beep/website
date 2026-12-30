# Music tool setup notes

What was installed in the cloud workspace on 2026-12-29, and what worked.
No paid API, no key.

## Installed tools

| Tool | Where | Licence | Notes |
| --- | --- | --- | --- |
| ACE-Step 1.5 | `~/ACE-Step-1.5` (venv `.venv`, 7.6 GB) | MIT (code and weights, see note) | Official method: `git clone` + `uv sync`. Text-to-music with vocals, tags and lyrics. |
| ACE-Step 1.5 model checkpoints | `~/ACE-Step-1.5/checkpoints` (9.4 GB) | MIT (Hugging Face model card) | `acestep-v15-turbo` DiT (2B), VAE, `Qwen3-Embedding-0.6B`, `acestep-5Hz-lm-1.7B`. Downloaded with `acestep.model_downloader.download_main_model()`. |
| Demucs 4.1.0 | `~/demucs-venv` (1.1 GB, CPU torch 2.16) | MIT | `htdemucs` weights download on first use. Stem separation. |
| ffmpeg | already on PATH | LGPL/GPL | Trimming, fades, loudness normalisation, MP3 export. |
| uv 0.14.0 | `~/.local/bin/uv` | MIT/Apache 2.0 | Official installer. |

Licence note: the request said ACE-Step 1.5 is Apache 2.0, but the repo
`LICENSE` and the Hugging Face model card for `ACE-Music/Ace-Step1.5` both say
MIT. Follow the repo files if that matters for distribution.

Not installed: HeartMuLa (`github.com/HeartMuLa/heartlib`, Apache 2.0). It is
the backup and was not needed because ACE-Step installed and generated.

## Repeat setup

```bash
bash music/tools/setup_music.sh
```

The script installs uv, clones ACE-Step 1.5, runs `uv sync`, applies the CPU
patch below, downloads the checkpoints, and creates the Demucs venv.

## What worked

- `uv sync` from the repo root worked as documented. It pulls CUDA torch
  wheels (7.6 GB venv) but they also run on CPU.
- Model download from Hugging Face worked: `ACE-Step/Ace-Step1.5` redirects to
  `ACE-Music/Ace-Step1.5` and is 10.1 GB in total.
- Demucs in its own venv with CPU torch (`--index-url
  https://download.pytorch.org/whl/cpu`, then `pip install demucs numpy scipy`).
  It needed `numpy` and `scipy` explicitly. `demucs -n htdemucs --two-stems
  vocals` worked on a 10 s test (36 s on 4 CPU cores).
- ffmpeg `loudnorm` (two pass), `ebur128`, `silenceremove` and `afade` all
  worked for mastering.

## CPU notes (no GPU here)

- This cloud workspace has no GPU (`nvidia-smi` missing, 4 CPU cores, 15 GB
  RAM). PyTorch CPU only.
- Upstream ACE-Step uses `float32` on CPU. Loading the 2B DiT that way was
  OOM-killed on this VM. The setup script patches
  `acestep/core/generation/handler/init_service_orchestrator.py` to read
  `ACESTEP_CPU_DTYPE` (use `bfloat16`). `music/tools/generate_phonk.py` sets it
  by default. With bf16 the process uses about 7.2 GB RAM.
- DiT-only mode (`thinking=False`, `llm_handler=None`) runs on CPU. The
  5Hz LM (`vllm` backend) is not used on CPU.
- `generate_music()` has a 600 s default timeout. A full-length song on CPU
  needs more, so the scripts set `ACESTEP_GENERATION_TIMEOUT=7200`.
- Speed is slow on 4 CPU cores: a 10 s clip with 4 steps took 4.6 min, a
  25 s screen clip 3.4 to 5.5 min, and the 130 s final song at 8 steps
  2268 s (37.8 min: about 2 min DCW setup, 17 min diffusion, 16 min tiled
  VAE decode). Use a GPU for fast runs.

## Kaggle note

Cameron prefers Kaggle T4 for GPU work. The connected Kaggle plugin here
exposes only `KAGGLE_LIST_KERNELS`, `KAGGLE_PULL_KERNEL` and
`KAGGLE_KERNELS_STATUS`. It cannot create, push or start a kernel. Both
connected accounts showed no kernels. So Kaggle GPU could not be used from
this workspace; the song was made on CPU with the turbo DiT and no LM.

## How to call the tools

```bash
# 1. Generate candidates (ACE-Step 1.5, text2music, CPU bf16, DiT-only)
~/ACE-Step-1.5/.venv/bin/python music/tools/generate_phonk.py \
  --caption-file music/phonk/caption.txt \
  --lyrics-file music/phonk/lyrics.txt \
  --out-dir music/phonk/candidates \
  --seeds 1107 2203 1408 3301 --duration 110 --steps 8

# 2. Separate stems (Demucs)
~/demucs-venv/bin/demucs -n htdemucs --two-stems vocals -o out path/to/song.wav

# 3. Master for social: trim, fades, -14 LUFS, TP under -1 dBFS, WAV + MP3
bash music/tools/master_phonk.sh music/phonk/candidates/<file>.wav music/phonk phonk
```

ACE-Step Python API: `acestep.handler.AceStepHandler`,
`acestep.inference.GenerationParams`, `GenerationConfig`, `generate_music`.
REST/Gradio servers (`uv run acestep-api`, `uv run acestep`) were not started;
this workspace has no browser and the CLI/API path was simpler.
