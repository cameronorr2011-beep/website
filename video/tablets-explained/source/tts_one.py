#!/usr/bin/env python3
"""Voice one or more narration sections (atomic writes) with the same voice as tts.py."""
import asyncio, json, sys
from pathlib import Path
import edge_tts
ROOT = Path(__file__).resolve().parents[1]
NARR = ROOT / "source" / "narration"; AUDIO = ROOT / "source" / "audio"
VOICE = "en-US-AndrewNeural"; RATE = "+30%"

async def make(name):
    out = AUDIO / f"{name}.mp3"; wj = AUDIO / f"{name}-words.json"
    if out.exists() and out.stat().st_size > 5000 and wj.exists() and wj.stat().st_size > 100:
        print(name, "skip", flush=True); return
    text = (NARR / f"{name}.txt").read_text(encoding="utf-8").strip()
    for attempt in range(1, 21):
        events = []
        try:
            c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
            tmp = AUDIO / f"{name}.tmp.mp3"; tmp.write_bytes(b"")
            with tmp.open("wb") as f:
                async for ch in c.stream():
                    if ch["type"] == "audio": f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        events.append({"text": ch["text"], "start": round(ch["offset"]/1e7,4), "end": round((ch["offset"]+ch["duration"])/1e7,4)})
            if not events or tmp.stat().st_size < 5000: raise RuntimeError("empty")
            tmp.replace(out); wj.write_text(json.dumps(events, indent=1)); print(name, "ok", len(events), flush=True); return
        except Exception as e:
            print(name, "try", attempt, type(e).__name__, flush=True); await asyncio.sleep(4 * attempt)
    print(name, "FAILED", flush=True)

async def main():
    for n in sys.argv[1:]:
        await make(n)
asyncio.run(main())
