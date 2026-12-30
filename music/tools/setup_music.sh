#!/usr/bin/env bash
# Repeatable setup for the free, open music tools used in this repo.
# No paid API, no key. Installs to ~ (outside the git tree, not committed):
#   ~/ACE-Step-1.5   ACE-Step 1.5 (uv venv, ~7.6 GB + 9.4 GB model checkpoints)
#   ~/demucs-venv    Demucs 4 stem separation (CPU torch, ~1.1 GB)
# System tools used: ffmpeg (already on PATH in this workspace), git, curl.
set -euo pipefail

# 1. uv (official installer)
if ! command -v uv >/dev/null 2>&1 && [ ! -x "$HOME/.local/bin/uv" ]; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
export PATH="$HOME/.local/bin:$PATH"

# 2. ACE-Step 1.5 (official method: git clone + uv sync)
if [ ! -d "$HOME/ACE-Step-1.5" ]; then
  git clone --depth 1 https://github.com/ACE-Step/ACE-Step-1.5.git "$HOME/ACE-Step-1.5"
fi
cd "$HOME/ACE-Step-1.5"
uv sync

# CPU-only patch: allow bfloat16 weights on CPU. The upstream default is
# float32 on CPU, which needs more RAM than this 15 GB VM has (the load gets
# OOM-killed). Set ACESTEP_CPU_DTYPE=bfloat16 when calling the API.
python3 - <<'EOF'
p = "acestep/core/generation/handler/init_service_orchestrator.py"
s = open(p).read()
old = '''            else:
                self.dtype = torch.bfloat16 if resolved_device == "xpu" else torch.float32
'''
new = '''            else:
                if resolved_device == "cpu":
                    _cpu_dtype = os.environ.get("ACESTEP_CPU_DTYPE", "float32").lower()
                    if _cpu_dtype in ("bfloat16", "bf16"):
                        self.dtype = torch.bfloat16
                    elif _cpu_dtype in ("float16", "fp16"):
                        self.dtype = torch.float16
                    else:
                        self.dtype = torch.float32
                else:
                    self.dtype = torch.bfloat16 if resolved_device == "xpu" else torch.float32
'''
if old in s:
    open(p, "w").write(s.replace(old, new))
    print("Applied CPU bfloat16 patch")
else:
    print("CPU bfloat16 patch already applied or upstream changed")
EOF

# 3. Download the main model (DiT turbo 2B + VAE + Qwen3 text encoder + 1.7B LM, ~10 GB)
uv run python -c "from acestep.model_downloader import download_main_model; print(download_main_model(prefer_source='huggingface'))"

# 4. Demucs (stem separation) in its own CPU venv
if [ ! -x "$HOME/demucs-venv/bin/demucs" ]; then
  python3 -m venv "$HOME/demucs-venv"
  "$HOME/demucs-venv/bin/pip" install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
  "$HOME/demucs-venv/bin/pip" install demucs numpy scipy
fi

echo "Done."
echo "ACE-Step:  ~/ACE-Step-1.5/.venv/bin/python  (API: acestep.handler / acestep.inference)"
echo "Demucs:    ~/demucs-venv/bin/demucs -n htdemucs --two-stems vocals -o out song.wav"
