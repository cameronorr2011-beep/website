#!/usr/bin/env python3
"""Screen phonk prompt/seed variants with short ACE-Step 1.5 renders on CPU.

One process loads the model once, then renders each job (caption file, seed)
to <out-dir>/<label>.wav.  Used to pick the winner before the full-length run.

    ~/ACE-Step-1.5/.venv/bin/python music/tools/screen_phonk.py \
        --lyrics-file music/phonk/lyrics.txt \
        --jobs music/phonk/caption.txt:1107:promptA-seed1107 \
               music/phonk/caption.txt:2203:promptA-seed2203 \
               music/phonk/caption-b.txt:1408:promptB-seed1408 \
               music/phonk/caption-b.txt:3301:promptB-seed3301 \
        --out-dir music/phonk/screen --duration 25 --steps 4
"""
import argparse
import os
import shutil
import sys
import time

PROJECT_ROOT = os.path.expanduser("~/ACE-Step-1.5")
sys.path.insert(0, PROJECT_ROOT)
for _k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(_k, None)
os.environ.setdefault("ACESTEP_PROJECT_ROOT", PROJECT_ROOT)
os.environ.setdefault("ACESTEP_CPU_DTYPE", "bfloat16")
os.environ.setdefault("ACESTEP_GENERATION_TIMEOUT", "7200")

from acestep.handler import AceStepHandler  # noqa: E402
from acestep.inference import GenerationConfig, GenerationParams, generate_music  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lyrics-file", required=True)
    ap.add_argument("--jobs", nargs="+", required=True, help="caption_file:seed:label")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--duration", type=float, default=25.0)
    ap.add_argument("--steps", type=int, default=4)
    ap.add_argument("--bpm", type=int, default=140)
    ap.add_argument("--key", default="A minor")
    args = ap.parse_args()

    lyrics = open(args.lyrics_file, encoding="utf-8").read().strip()
    os.makedirs(args.out_dir, exist_ok=True)

    t0 = time.time()
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(
        project_root=PROJECT_ROOT,
        config_path="acestep-v15-turbo",
        device="cpu",
        use_flash_attention=False,
        compile_model=False,
        offload_to_cpu=False,
        offload_dit_to_cpu=False,
        quantization=None,
    )
    print(f"[init] ok={ok} in {time.time() - t0:.1f}s: {msg}", flush=True)
    if not ok:
        raise SystemExit(1)

    for job in args.jobs:
        cap_file, seed_s, label = job.split(":")
        seed = int(seed_s)
        caption = open(cap_file, encoding="utf-8").read().strip()
        params = GenerationParams(
            task_type="text2music",
            thinking=False,
            use_cot_metas=False,
            use_cot_caption=False,
            use_cot_language=False,
            caption=caption,
            lyrics=lyrics,
            instrumental=False,
            bpm=args.bpm,
            keyscale=args.key,
            timesignature="4",
            vocal_language="en",
            duration=args.duration,
            inference_steps=args.steps,
            guidance_scale=1.0,
            seed=seed,
        )
        config = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed], audio_format="wav")
        t1 = time.time()
        print(f"[{label}] start", flush=True)
        res = generate_music(dit, None, params, config, save_dir=args.out_dir)
        elapsed = time.time() - t1
        if res.success and res.audios:
            src = res.audios[0].get("path")
            dst = os.path.join(args.out_dir, f"{label}.wav")
            if src and os.path.exists(src):
                shutil.move(src, dst)
            print(f"[{label}] OK {elapsed:.1f}s -> {dst}", flush=True)
        else:
            print(f"[{label}] FAIL {elapsed:.1f}s: {res.status_message} {res.error}", flush=True)


if __name__ == "__main__":
    main()
