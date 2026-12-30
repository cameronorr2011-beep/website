#!/usr/bin/env python3
"""Generate voice lines with word timings. Uses edge-tts; keeps existing files."""
import asyncio, json, sys
from pathlib import Path
import edge_tts
ROOT = Path(__file__).resolve().parents[1]
spec = json.loads((ROOT/'src'/'narration.json').read_text())
OUT = ROOT/'audio'/'vo'; OUT.mkdir(parents=True, exist_ok=True)
async def make(sec):
    sid = sec['id']; mp3 = OUT/f'{sid}.mp3'; wj = OUT/f'{sid}.json'
    if mp3.exists() and mp3.stat().st_size > 4000 and wj.exists():
        return
    text = sec['text']
    for attempt in range(1, 9):
        try:
            events=[]
            c = edge_tts.Communicate(text, spec['voice'], rate=spec['rate'], boundary='WordBoundary')
            with mp3.open('wb') as f:
                async for ch in c.stream():
                    if ch['type']=='audio': f.write(ch['data'])
                    elif ch['type']=='WordBoundary':
                        events.append({'text':ch['text'],'start':round(ch['offset']/1e7,4),'end':round((ch['offset']+ch['duration'])/1e7,4)})
            if not events or mp3.stat().st_size < 4000: raise RuntimeError('empty')
            wj.write_text(json.dumps(events, indent=1))
            print(f"{sid}: {len(text.split())} words, {len(events)} timings, {events[-1]['end']:.2f}s", flush=True)
            return
        except Exception as e:
            print(f"{sid} try {attempt}: {type(e).__name__}", flush=True); await asyncio.sleep(2*attempt)
    raise SystemExit(f'failed {sid}')
async def main():
    ids = set(sys.argv[1:])
    for sec in spec['sections']:
        if not ids or sec['id'] in ids:
            await make(sec)
asyncio.run(main())
