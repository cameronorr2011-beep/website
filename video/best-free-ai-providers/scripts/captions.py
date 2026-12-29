#!/usr/bin/env python3
"""Caption tokens and cue chunks derived from the voiceover word timings.

Edge TTS gives one timing per spoken word and strips nearly all punctuation, so
cue boundaries come from three signals instead:
  * inter-word pauses (about 0.6 s between sentences, 0.1 to 0.17 s at commas),
  * the provider, intro and outro boundaries from film_data,
  * nothing else: capitalisation is unreliable (model names are capitalised too).

This module imports only film_data, so the SRT can be rebuilt without the asset
library or Pillow.
"""
from __future__ import annotations

import film_data as fd

# Spoken words that the captions show as one token (TTS splits them into pieces).
MERGE = [
    (("gpt", "o", "s", "s", "one", "twenty", "b"), "GPT-OSS 120B"),
    (("gpt", "o", "s", "s", "twenty", "b"), "GPT-OSS 20B"),
    (("qwen", "three", "point", "eight", "twentyseven", "b"), "QWEN3.8 27B"),
    (("deepseek", "v", "four", "point", "one", "flash"), "DEEPSEEK V4.1 FLASH"),
    (("qwen", "three", "point", "seven", "plus"), "QWEN3.7-PLUS"),
    (("qwen", "three", "point", "eight", "max"), "QWEN3.8-MAX"),
    (("qwen", "four", "max"), "QWEN4-MAX"),
    (("g", "l", "m", "five", "point", "three"), "GLM 5.3"),
    (("g", "l", "m"), "GLM"),
    (("gemini", "four", "hydrogen"), "GEMINI 4 HYDROGEN"),
    (("gemini", "four", "argon"), "GEMINI 4 ARGON"),
    (("gemini", "three", "point", "eight", "flash"), "GEMINI 3.8 FLASH"),
    (("gemini", "helium"), "GEMINI HELIUM"),
    (("gemma", "four"), "GEMMA 4"),
    (("one", "million"), "ONE MILLION"),
    (("one", "thousand"), "1,000"),
    (("ten", "thousand"), "10,000"),
    (("fiftysix", "thousand"), "56,000"),
    (("one", "hundred", "plus"), "100+"),
    (("december", "fourteenth"), "DECEMBER 14"),
    (("sevenday", "free", "trial"), "7-DAY FREE TRIAL"),
    (("one", "hundred", "a", "day"), "100 A DAY"),
    (("two", "hundred", "thousand", "tokens"), "200,000 TOKENS"),
    (("ten", "dollars"), "$10"),
    (("one", "hundred"), "100"),
]
_NORM = [fd.norm(w["text"]) for w in fd.WORDS]

HARD_PAUSE = 0.45   # sentence gap in the TTS timing
SOFT_PAUSE = 0.09   # comma, colon or list gap in the TTS timing
MAX_TOKENS = 4


def build_display_tokens() -> list[dict]:
    toks: list[dict] = []
    i = 0
    n = len(fd.WORDS)
    while i < n:
        hit = None
        for pat, disp in MERGE:
            k = len(pat)
            if tuple(_NORM[i:i + k]) == pat:
                hit = (k, disp)
                break
        if hit:
            k, disp = hit
            toks.append({"text": disp, "start": fd.wt(i),
                         "end": fd.WORDS[i + k - 1]["end"] + fd.VOICE_DELAY, "i": i, "merged": k > 1})
            i += k
        else:
            clean = fd.WORDS[i]["text"].upper().strip(".,:;?!")
            clean = clean.replace("\u201c", "").replace("\u201d", "")
            if clean:
                toks.append({"text": clean, "start": fd.wt(i),
                             "end": fd.WORDS[i]["end"] + fd.VOICE_DELAY, "i": i, "merged": False})
            i += 1
    return toks


def _segment_starts() -> set[int]:
    """Word indices where a new caption block must start (intro, each provider, outro)."""
    return {p["i0"] for p in fd.PROVIDERS} | {fd.OUTRO_START}


def _split_lines(ch: list[dict]) -> list[list[dict]]:
    if len(ch) <= 2:
        return [ch]
    if len(ch) == 3 and sum(len(t["text"]) for t in ch) <= 13:
        return [ch]
    return [ch[:2], ch[2:]]


def _balanced_sizes(n: int) -> list[int]:
    """Chunk sizes of 2 to 4 tokens, as even as possible, extras on the first chunks."""
    k = (n + MAX_TOKENS - 1) // MAX_TOKENS
    q, r = divmod(n, k)
    return [q + 1] * r + [q] * (k - r)


def _split_block(block: list[dict]) -> list[list[dict]]:
    """Split a sentence block into caption chunks.

    The block is first cut at comma and colon pauses (prosodic phrases). A phrase
    of one token joins its neighbour, then phrases longer than four tokens are
    split evenly. Phrases of two to four tokens stay whole.
    """
    phrases: list[list[dict]] = []
    cur: list[dict] = []
    for idx, tok in enumerate(block):
        cur.append(tok)
        nxt = block[idx + 1] if idx + 1 < len(block) else None
        if nxt is None or nxt["start"] - tok["end"] >= SOFT_PAUSE:
            phrases.append(cur)
            cur = []
    merged: list[list[dict]] = []
    i = 0
    while i < len(phrases):
        ph = phrases[i]
        if len(ph) == 1 and len(phrases) > 1:
            if i + 1 < len(phrases):
                phrases[i + 1] = ph + phrases[i + 1]
            else:
                merged[-1] = merged[-1] + ph
            i += 1
            continue
        merged.append(ph)
        i += 1
    out: list[list[dict]] = []
    for ph in merged:
        if len(ph) <= MAX_TOKENS:
            out.append(ph)
            continue
        pos = 0
        for size in _balanced_sizes(len(ph)):
            out.append(ph[pos:pos + size])
            pos += size
    # do not end a chunk on a dangling article or "to" when the next chunk has room
    for a, b in zip(out, out[1:]):
        if a and a is not b and a[-1]["text"] in ("A", "AN", "THE", "TO") and len(a) > 2 and len(b) < MAX_TOKENS:
            b.insert(0, a.pop())
    return out


def build_chunks(toks: list[dict] | None = None) -> list[dict]:
    toks = toks if toks is not None else build_display_tokens()
    segment_starts = _segment_starts()
    blocks: list[list[dict]] = []
    block: list[dict] = []

    for idx, tok in enumerate(toks):
        block.append(tok)
        nxt = toks[idx + 1] if idx + 1 < len(toks) else None
        pause = (nxt["start"] - tok["end"]) if nxt else 1.0
        if nxt is None or pause >= HARD_PAUSE or nxt["i"] in segment_starts:
            blocks.append(block)
            block = []

    flat = [ch for b in blocks for ch in _split_block(b)]
    out = []
    for i, ch in enumerate(flat):
        start = ch[0]["start"]
        end = flat[i + 1][0]["start"] if i + 1 < len(flat) else fd.DUR
        out.append({"tokens": ch, "lines": _split_lines(ch), "start": start, "end": end})
    return out


DISPLAY_TOKENS = build_display_tokens()
CHUNKS = build_chunks(DISPLAY_TOKENS)


def cue_text(chunk: dict) -> str:
    return "\n".join(" ".join(tok["text"] for tok in line) for line in chunk["lines"])


if __name__ == "__main__":
    for c in CHUNKS:
        print(f"{c['start']:7.2f} {c['end']:7.2f}  " + " / ".join(" ".join(t["text"] for t in line) for line in c["lines"]))
    print(len(CHUNKS), "chunks")
