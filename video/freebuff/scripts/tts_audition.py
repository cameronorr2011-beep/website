#!/usr/bin/env python3
"""Generate every line with several Edge neural voices and report total spoken time."""
import asyncio, json, sys
from pathlib import Path
import edge_tts
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lines import LINES
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audio" / "audition"

VOICES = {
    "andrew": ("en-US-AndrewNeural", "+4%", "-2Hz"),
    "ava": ("en-US-AvaNeural", "+4%", "-1Hz"),
    "brian": ("en-US-BrianNeural", "+4%", "-2Hz"),
    "emma": ("en-US-EmmaNeural", "+4%", "-1Hz"),
    "sonia": ("en-GB-SoniaNeural", "+4%", "-2Hz"),
}

async def one(voice, rate, pitch, key, outdir, text, attempts=4):
    mp3 = outdir / f"{key}.mp3"; js = outdir / f"{key}.json"
    if mp3.exists() and js.exists() and mp3.stat().st_size > 1000:
        return json.loads(js.read_text())
    for a in range(attempts):
        try:
            events = []
            c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
            with mp3.open("wb") as f:
                async for ch in c.stream():
                    if ch["type"] == "audio": f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        events.append({"text": ch["text"], "start": round(ch["offset"]/1e7,4), "end": round((ch["offset"]+ch["duration"])/1e7,4)})
            if not events: raise RuntimeError("no words")
            js.write_text(json.dumps(events))
            return events
        except Exception as e:
            print("retry", key, type(e).__name__, e); await asyncio.sleep(2*(a+1))
    raise SystemExit(f"failed {key}")

async def main():
    for name, (voice, rate, pitch) in VOICES.items():
        d = OUT / name; d.mkdir(parents=True, exist_ok=True)
        total = 0.0; ends = []
        for key, text in LINES:
            ev = await one(voice, rate, pitch, key, d, text)
            total += ev[-1]["end"]
            ends.append(ev[-1]["end"])
        print(f"{name:7s} {voice:22s} spoken={total:5.1f}s  lines=" + " ".join(f"{x:.1f}" for x in ends))

asyncio.run(main())
