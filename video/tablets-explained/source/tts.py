#!/usr/bin/env python3
"""Make the voiceover for each section with word-level timings (free Edge neural voice)."""
import asyncio
import json
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
NARR = ROOT / "source" / "narration"
AUDIO = ROOT / "source" / "audio"
VOICES = ["en-US-AndrewNeural"]
RATE = "+30%"


async def make(name: str, attempts: int = 12) -> None:
    text = (NARR / f"{name}.txt").read_text(encoding="utf-8").strip()
    audio_path = AUDIO / f"{name}.mp3"
    words_path = AUDIO / f"{name}-words.json"
    if audio_path.exists() and audio_path.stat().st_size > 5000 and words_path.exists() and words_path.stat().st_size > 100:
        print(f"{name}: already done, skip")
        return
    for attempt in range(1, attempts + 1):
        events = []
        voice = VOICES[(attempt - 1) % len(VOICES)]
        try:
            audio_path.write_bytes(b"")
            communicate = edge_tts.Communicate(text, voice, rate=RATE, boundary="WordBoundary")
            with audio_path.open("wb") as audio:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        events.append({
                            "text": chunk["text"],
                            "start": round(chunk["offset"] / 10_000_000, 4),
                            "end": round((chunk["offset"] + chunk["duration"]) / 10_000_000, 4),
                        })
            if not events or audio_path.stat().st_size < 5_000:
                raise RuntimeError("empty audio")
            words_path.write_text(json.dumps(events, indent=1), encoding="utf-8")
            print(f"{name}: {voice}, {len(text.split())} words, {len(events)} timings, last end {events[-1]['end']:.2f}s")
            return
        except Exception as exc:
            print(f"{name} attempt {attempt} failed: {type(exc).__name__}: {exc}")
            await asyncio.sleep(5 * attempt)
    raise SystemExit(f"TTS failed for {name}")


async def main() -> None:
    for path in sorted(NARR.glob("*.txt")):
        await make(path.stem)


if __name__ == "__main__":
    asyncio.run(main())
