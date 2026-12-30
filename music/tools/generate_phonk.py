#!/usr/bin/env python3
"""Generate phonk candidates with ACE-Step 1.5 (text2music).

Runs on CPU in DiT-only mode (LM disabled, thinking off): the caption, lyrics
and metadata are passed directly to the diffusion transformer.  Use it with
the ACE-Step venv:

    ~/ACE-Step-1.5/.venv/bin/python music/tools/generate_phonk.py \
        --caption-file music/phonk/caption.txt \
        --lyrics-file music/phonk/lyrics.txt \
        --out-dir music/phonk/candidates --seeds 1107 2203 1408 3301
"""
import argparse
import os
import sys
import time

PROJECT_ROOT = os.path.expanduser("~/ACE-Step-1.5")
sys.path.insert(0, PROJECT_ROOT)

for _k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(_k, None)
os.environ.setdefault("ACESTEP_PROJECT_ROOT", PROJECT_ROOT)
# On CPU the default float32 weights need more RAM than this VM has.
os.environ.setdefault("ACESTEP_CPU_DTYPE", "bfloat16")
# CPU renders of a full song take longer than the 600 s default limit.
os.environ.setdefault("ACESTEP_GENERATION_TIMEOUT", "7200")

from acestep.handler import AceStepHandler  # noqa: E402
from acestep.inference import GenerationConfig, GenerationParams, generate_music  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--caption-file", required=True)
    ap.add_argument("--lyrics-file", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--duration", type=float, default=140.0)
    ap.add_argument("--bpm", type=int, default=140)
    ap.add_argument("--key", default="A minor")
    ap.add_argument("--language", default="en")
    ap.add_argument("--steps", type=int, default=8)
    args = ap.parse_args()

    caption = open(args.caption_file, encoding="utf-8").read().strip()
    lyrics = open(args.lyrics_file, encoding="utf-8").read().strip()
    if len(caption) > 512:
        raise SystemExit(f"caption is {len(caption)} chars, max is 512")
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

    for seed in args.seeds:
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
            vocal_language=args.language,
            duration=args.duration,
            inference_steps=args.steps,
            guidance_scale=1.0,
            seed=seed,
        )
        config = GenerationConfig(
            batch_size=1,
            use_random_seed=False,
            seeds=[seed],
            audio_format="wav",
        )
        t1 = time.time()
        print(f"[seed {seed}] start", flush=True)
        res = generate_music(dit, None, params, config, save_dir=args.out_dir)
        elapsed = time.time() - t1
        if res.success:
            for a in res.audios:
                print(f"[seed {seed}] OK {elapsed:.1f}s -> {a.get('path')}", flush=True)
        else:
            print(f"[seed {seed}] FAIL {elapsed:.1f}s: {res.status_message} {res.error}", flush=True)


if __name__ == "__main__":
    main()
