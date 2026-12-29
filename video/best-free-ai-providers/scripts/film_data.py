#!/usr/bin/env python3
"""Shared timeline and provider data for audio.py and render.py."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "audio"
SHOTS = ROOT / "screenshots"

W, H, FPS = 1080, 1920, 30
VOICE_DELAY = 0.30

WORDS = json.loads((AUDIO / "words-scaled.json").read_text(encoding="utf-8"))


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9$]+", "", s.lower())


_NORM = [norm(w["text"]) for w in WORDS]


def find_phrase(phrase: str, lo: int, hi: int) -> int | None:
    """Return the index of the first word of phrase inside WORDS[lo:hi]."""
    parts = [norm(p) for p in phrase.split() if norm(p)]
    if not parts:
        return None
    n = len(parts)
    for i in range(lo, min(hi, len(WORDS)) - n + 1):
        if all(_NORM[i + k] == parts[k] for k in range(n)):
            return i
    return None


def need(phrase: str, lo: int, hi: int) -> int:
    idx = find_phrase(phrase, lo, hi)
    if idx is None:
        raise SystemExit(f"phrase not found in words[{lo}:{hi}]: {phrase!r}")
    return idx


def wt(i: int) -> float:
    """Wall-clock time (s) of word i, including the voice delay."""
    return WORDS[i]["start"] + VOICE_DELAY


# ---------------------------------------------------------------------------
# Intro / segments / outro boundaries
# ---------------------------------------------------------------------------
INTRO_FREE = need("free", 0, 6)            # "Free."
INTRO_NOW = need("right now", 0, 8)        # "Right now."
INTRO_TEN = need("ten providers", 0, 10)   # "Ten providers."
INTRO_ZERO = need("zero dollars", 0, 12)   # "Zero dollars."
INTRO_COUNT = need("let's count", 0, 14)   # "Let's count them down."
FIRST_SEG = need("number ten", 0, 20)
OUTRO_START = need("so chat", 380, len(WORDS))

SEG_DEFS = [
    dict(id="kaggle", start="number ten", end="nine mistral"),
    dict(id="mistral", start="nine mistral", end="eight cloudflare"),
    dict(id="cloudflare", start="eight cloudflare", end="seven deepseek"),
    dict(id="deepseek", start="seven deepseek", end="six qwen"),
    dict(id="qwen", start="six qwen", end="five groq"),
    dict(id="groq", start="five groq", end="four gwarden"),
    dict(id="gwarden", start="four gwarden", end="three openrouter"),
    dict(id="openrouter", start="three openrouter", end="two freebuff"),
    dict(id="freebuff", start="two freebuff", end="number one google"),
    dict(id="google", start="number one google", end="so chat"),
]

_seg_idx = []
for k, d in enumerate(SEG_DEFS):
    a = need(d["start"], 0, len(WORDS))
    b = OUTRO_START if k == len(SEG_DEFS) - 1 else need(d["end"], a + 1, len(WORDS))
    _seg_idx.append((a, b))

INTRO_START = 0.0
FIRST_SEG_TIME = wt(_seg_idx[0][0])
INTRO_END = FIRST_SEG_TIME
DUR = round(WORDS[-1]["end"] + VOICE_DELAY + 3.7, 2)

# ---------------------------------------------------------------------------
# Provider content (facts checked 2026-12-29 against provider pages; see sources.md)
# ---------------------------------------------------------------------------
PROVIDERS = [
    dict(
        rank=10, id="kaggle", accent="#36C5F0", score=6.5,
        title=[("KAGGLE", 132)], tag="NO. 10  •  FREE GPU",
        badge=dict(label="FREE GPU", value="30 h", sub="every week  •  NVIDIA P100"),
        chips=[("30 h GPU / week", "thirty"), ("56,000+ models", "fifty-six"), ("Not a chat app", "not a chat")],
        tiles=[("30 h", "GPU HOURS / WEEK", "thirty"), ("P100", "NVIDIA TESLA GPU", None), ("60 min", "IDLE TIMEOUT", "sixty")],
        catch="An older P100 GPU. Not a chat app.", catch_cue="catch",
        shot="10-kaggle.png", url="kaggle.com/docs/efficient-gpu-usage",
        broll=("6804117_code-on-screen", 1.0), broll2=("9847377_city-night-drone", 10.0), bcut="notebooks",
    ),
    dict(
        rank=9, id="mistral", accent="#FF7000", score=6.8,
        title=[("MISTRAL", 132)], tag="NO. 9  •  FREE VIBE AGENT",
        badge=dict(label="FREE PLAN", value="$0", sub="Vibe on web, mobile, CLI"),
        chips=[("Latest models", "latest"), ("100+ connectors", "one hundred"), ("Limited messages", "limited messages")],
        tiles=[("$0", "VIBE FREE PLAN", "nine"), ("100+", "CONNECTORS", "one hundred"), ("2", "PROJECT FOLDERS", "limited coding")],
        catch="No free API. Limits are not published.", catch_cue="catch",
        shot="09-mistral.png", url="mistral.ai/pricing",
        broll=("9847377_city-night-drone", 14.0), broll2=("36328529_developer-multiple-monitors", 2.0), bcut="limited messages",
    ),
    dict(
        rank=8, id="cloudflare", accent="#F6821F", score=7.0,
        title=[("CLOUDFLARE", 98), ("WORKERS AI", 98)], tag="NO. 8  •  NEURON ALLOWANCE",
        badge=dict(label="NEURONS / DAY", value="10K", sub="free on the Workers Free plan"),
        chips=[("GPT-OSS 120B", "gpt"), ("Llama 4 Scout", "llama"), ("Gemma 4 26B", "gemma")],
        tiles=[("10,000", "FREE NEURONS / DAY", "ten thousand"), ("$0.011", "PER 1,000 AFTER", "a day"), ("120B", "GPT-OSS RUNS FREE", "gpt")],
        catch="DeepSeek, GLM & Kimi need paid billing.", catch_cue="catch",
        shot="08-cloudflare.png", url="developers.cloudflare.com/workers-ai/platform/pricing",
        broll=("6804117_code-on-screen", 9.0), broll2=("9847377_city-night-drone", 22.0), bcut="catch",
    ),
    dict(
        rank=7, id="deepseek", accent="#5B8CFF", score=7.3,
        title=[("DEEPSEEK", 128)], tag="NO. 7  •  FREE CHAT, PAID API",
        badge=dict(label="WEB + APP", value="$0", sub="DeepSeek-V4.1-Flash-1214"),
        chips=[("DeepSeek-V4.1-Flash", "running"), ("1M context", "one million"), ("DeepThink + Search", "deepthink")],
        tiles=[("$0", "WEB CHAT + APP", "the web chat"), ("1M", "TOKEN CONTEXT", "one million"), ("$0.15", "API / 1M IN, OFF-PEAK", "fifteen")],
        catch="No free API. Heavy use can hit daily limits.", catch_cue="catch",
        shot="07-deepseek.png", url="deepseek.com  •  api-docs.deepseek.com",
        broll=("36328529_developer-multiple-monitors", 0.5), broll2=("39006644_programmer-laptop", 3.0), bcut="catch",
    ),
    dict(
        rank=6, id="qwen", accent="#B48CFF", score=7.6,
        title=[("QWEN", 138), ("CHAT", 138)], tag="NO. 6  •  FREE FLAGSHIPS",
        badge=dict(label="CONTEXT", value="1M", sub="Qwen3.8-Max  &  Qwen4-Max"),
        chips=[("Qwen3.7-Plus", "qwen three point seven"), ("Qwen3.8-Max", "qwen three point eight"), ("Qwen4-Max", "qwen four")],
        tiles=[("$0", "CHAT + GUEST MODE", "free"), ("1M", "TOKEN CONTEXT", "one million"), ("40", "VIDEO CREDITS / DAY", "catch")],
        catch="Daily limits are not published.", catch_cue="catch",
        shot="06-qwen-chat.png", url="chat.qwen.ai",
        broll=("39006644_programmer-laptop", 1.0), broll2=("9847377_city-night-drone", 3.0), bcut="one million",
    ),
    dict(
        rank=5, id="groq", accent="#FF4B2B", score=7.9,
        title=[("GROQ", 146)], tag="NO. 5  •  FAST OPEN MODELS",
        badge=dict(label="REQUESTS / DAY", value="100", sub="free plan  •  10 per minute"),
        chips=[("GPT-OSS 120B", "gpt"), ("GPT-OSS 20B", "twenty b"), ("Qwen3.8 27B", "qwen three"), ("Whisper large v3", "whisper")],
        tiles=[("10", "REQUESTS / MINUTE", "ten requests"), ("100", "REQUESTS / DAY", "one hundred a day"), ("200K", "TOKENS / DAY", "two hundred")],
        catch="Small daily token cap. Open models only.", catch_cue="catch",
        shot="05-groq.png", url="groq.com",
        broll=("6804117_code-on-screen", 5.0), broll2=("36328529_developer-multiple-monitors", 6.0), bcut="free plan",
    ),
    dict(
        rank=4, id="gwarden", accent="#3EE0D0", score=8.2,
        title=[("GWARDEN", 128)], tag="NO. 4  •  LIMITED-TIME PROMO",
        badge=dict(label="PROMO PRICE", value="$0", sub="per 1M tokens  •  limited time"),
        chips=[("DeepSeek V4.1 Flash", "deepseek"), ("Gemini 4 Argon", "gemini"), ("96-model gateway", "zero dollars")],
        tiles=[("$0", "PROMO / 1M TOKENS", "zero dollars"), ("96", "MODELS IN CATALOG", "four"), ("7-day", "FREE TRIAL, $6 POOL", "seven-day")],
        catch="Limited-time promo. Keys come via Telegram.", catch_cue="catch",
        shot="04-gwarden.png", url="gwarden.su  •  dev.gwarden.su",
        broll=("9847377_city-night-drone", 18.0), broll2=("6804117_code-on-screen", 13.0), bcut="catch",
    ),
    dict(
        rank=3, id="openrouter", accent="#8FA8FF", score=8.6,
        title=[("OPENROUTER", 94)], tag="NO. 3  •  30 FREE MODELS",
        badge=dict(label="FREE MODELS", value="30", sub="one key  •  listed at $0"),
        chips=[("Nemotron 3 Ultra", "nemotron"), ("GLM 5.3", "g l m"), ("Gemma 4 31B", "gemma")],
        tiles=[("30", "FREE MODEL VARIANTS", "thirty"), ("50", "REQUESTS / DAY", "fifty"), ("1,000", "AFTER $10 CREDITS", "one thousand")],
        catch="50 a day is tight until you top up $10.", catch_cue="catch",
        shot="03-openrouter.png", url="openrouter.ai/models?max_price=0",
        broll=("36328529_developer-multiple-monitors", 4.0), broll2=("39006644_programmer-laptop", 6.0), bcut="catch",
    ),
    dict(
        rank=2, id="freebuff", accent="#FFB020", score=9.2,
        title=[("FREEBUFF", 122)], tag="NO. 2  •  ADS PAY FOR IT",
        badge=dict(label="FREE HOURS / DAY", value="15 h", sub="on DeepSeek V4.1 Flash"),
        chips=[("DeepSeek V4.1 Flash", "fifteen"), ("Beam 1.0 — unmetered", "beam"), ("Solar Pro 4 — promo", "unmetered")],
        tiles=[("30 h", "DAILY POOL (US)", "thirty hours"), ("15 h", "ON V4.1 FLASH / DAY", "fifteen"), ("$0", "NO CARD  •  ADS PAY", "zero dollars")],
        catch="A coding agent, not an open API. Daily pool.", catch_cue="catch",
        shot="02-freebuff.png", url="freebuff.com/pricing",
        broll=("39006644_programmer-laptop", 4.0), broll2=("9847377_city-night-drone", 26.0), bcut="catch",
    ),
    dict(
        rank=1, id="google", accent="#FFD15C", score=9.5, winner=True,
        title=[("GOOGLE", 108), ("AI STUDIO", 108)], tag="NO. 1  •  THE STRONGEST FREE MODELS",
        badge=dict(label="CONTEXT", value="1M", sub="Gemini Helium  &  4 Hydrogen"),
        chips=[("Gemini Helium", "gemini helium"), ("Gemini 4 Hydrogen", "gemini four"), ("Gemini 3.8 Flash", "gemini three")],
        tiles=[("$0", "FREE TIER API KEY", "free models"), ("1M", "TOKEN CONTEXT", "one million"), ("~20", "REQUESTS / DAY, TOP MODELS", "twenty")],
        catch="~20 requests/day on top models. Free prompts improve Google's products.", catch_cue="catch",
        shot="01-google-ai-studio.png", url="aistudio.google.com",
        broll=("9847377_city-night-drone", 6.0), broll2=("6804117_code-on-screen", 17.0), bcut="catch",
    ),
]

for k, (p, (a, b)) in enumerate(zip(PROVIDERS, _seg_idx)):
    p["i0"], p["i1"] = a, b
    p["start"] = wt(a)
    p["end"] = wt(_seg_idx[k + 1][0]) if k + 1 < len(_seg_idx) else wt(OUTRO_START)
    p["accent_rgb"] = tuple(int(p["accent"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    p["chip_times"] = [wt(need(phrase, a, b)) for _, phrase in p["chips"]]
    p["tile_times"] = [wt(need(phrase, a, b)) if phrase else p["start"] + 0.30 + 0.16 * i for i, (_, _, phrase) in enumerate(p["tiles"])]
    p["catch_time"] = wt(need(p["catch_cue"], a, b))
    p["bcut_time"] = wt(need(p["bcut"], a, b))

# Outro cues
OUTRO = dict(
    start=wt(OUTRO_START), end=DUR,
    q1=wt(need("chat free", OUTRO_START, len(WORDS))),
    q2=wt(need("api free", OUTRO_START, len(WORDS))),
    q3=wt(need("coding agent", OUTRO_START, len(WORDS))),
    q4=wt(need("gpu kaggle", OUTRO_START, len(WORDS))),
    line=wt(need("free is never", OUTRO_START, len(WORDS))),
    check=wt(need("check the limits", OUTRO_START, len(WORDS))),
    pick=wt(need("pick your trade", OUTRO_START, len(WORDS))),
    follow=wt(need("follow for more", OUTRO_START, len(WORDS))),
)

INTRO = dict(
    free=wt(INTRO_FREE), now=wt(INTRO_NOW), ten=wt(INTRO_TEN), zero=wt(INTRO_ZERO),
    title=wt(INTRO_COUNT), end=INTRO_END,
)


def provider_at(t: float):
    for p in PROVIDERS:
        if p["start"] <= t < p["end"]:
            return p
    return None


if __name__ == "__main__":
    print(f"DUR={DUR}s  intro_end={INTRO_END:.2f}  outro_start={OUTRO['start']:.2f}")
    print("INTRO", {k: round(v, 2) for k, v in INTRO.items()})
    for p in PROVIDERS:
        print(f"#{p['rank']:>2} {p['id']:<10} {p['start']:7.2f} -> {p['end']:7.2f}  ({p['end'] - p['start']:4.1f}s)  "
              f"chips={[round(x - p['start'], 1) for x in p['chip_times']]} tiles={[round(x - p['start'], 1) for x in p['tile_times']]} "
              f"catch={p['catch_time'] - p['start']:.1f} bcut={p['bcut_time'] - p['start']:.1f}")
    print("OUTRO", {k: round(v, 2) for k, v in OUTRO.items()})
