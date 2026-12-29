#!/usr/bin/env python3
"""Make the voiceover with word-level timings using the free Edge neural voice."""
import asyncio
import json
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
TEXT = (ROOT / "scripts" / "narration.txt").read_text(encoding="utf-8").strip().replace("\n\n", " ")


async def make(voice: str, rate: str, pitch: str, name: str, attempts: int = 5) -> bool:
    audio_path = ROOT / "audio" / f"{name}.mp3"
    words_path = ROOT / "audio" / f"{name}-words.json"
    for attempt in range(1, attempts + 1):
        events = []
        try:
            communicate = edge_tts.Communicate(TEXT, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
            with audio_path.open("wb") as audio:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        events.append(
                            {
                                "text": chunk["text"],
                                "start": round(chunk["offset"] / 10_000_000, 4),
                                "end": round((chunk["offset"] + chunk["duration"]) / 10_000_000, 4),
                            }
                        )
            if not events or audio_path.stat().st_size < 20_000:
                raise RuntimeError("empty audio")
            words_path.write_text(json.dumps(events, indent=2), encoding="utf-8")
            print(f"{name}: {voice}, {rate}, {len(TEXT.split())} words in text, {len(events)} timings, last end {events[-1]['end']:.2f}s")
            return True
        except Exception as exc:
            print(f"attempt {attempt} with {voice} failed: {type(exc).__name__}: {exc}")
            await asyncio.sleep(2 * attempt)
    return False


async def main() -> None:
    if await make("en-US-AndrewNeural", "+32%", "-2Hz", "voiceover"):
        return
    if await make("en-US-GuyNeural", "+38%", "-2Hz", "voiceover"):
        return
    raise SystemExit("voiceover failed")


if __name__ == "__main__":
    asyncio.run(main())
