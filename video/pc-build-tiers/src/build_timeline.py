#!/usr/bin/env python3
"""Build the master timeline from voice files. Writes timeline.json and a JS mirror."""
import json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VO = ROOT / 'audio' / 'vo'
spec = json.loads((ROOT / 'src' / 'narration.json').read_text())
TIER_IDS = ['t0', 't200', 't400', 't700', 't1000', 't2000', 't3000', 't5000']
ORDER = ['hook'] + TIER_IDS + ['verdict', 'cta']
LEAD = {'hook': 0.10, 'verdict': 0.12, 'cta': 0.12}
TAIL = {'hook': 0.55, 't5000': 0.50, 'verdict': 0.32, 'cta': 1.15, 't2000': 0.26, 't3000': 0.26}
MIN = {'hook': 4.05}


def dur(path: Path) -> float:
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], text=True)
    return float(out.strip())


def r(x, nd=3):
    return round(float(x), nd)


segments, words, t = [], [], 0.0
for sid in ORDER:
    lead = LEAD.get(sid, 0.12)
    tail = TAIL.get(sid, 0.22)
    mp3 = VO / f'{sid}.mp3'
    timings = json.loads((VO / f'{sid}.json').read_text())
    adur = dur(mp3)
    spoken = timings[-1]['end']
    voice_start = t + lead
    end = voice_start + spoken + tail
    end = max(end, t + MIN.get(sid, 0.0))
    kind = 'hook' if sid == 'hook' else ('outro' if sid in ('verdict', 'cta') else 'tier')
    seg = {
        'id': sid, 'kind': kind, 'start': r(t), 'end': r(end),
        'dur': r(end - t), 'voiceStart': r(voice_start), 'voiceEnd': r(voice_start + adur),
        'spokenEnd': r(voice_start + spoken), 'audioDur': r(adur),
        'text': next(s['text'] for s in spec['sections'] if s['id'] == sid),
        'speaker': next(s['speaker'] for s in spec['sections'] if s['id'] == sid),
    }
    if kind == 'tier':
        seg['tierIndex'] = TIER_IDS.index(sid)
    segments.append(seg)
    for w in timings:
        words.append({
            'text': w['text'], 'start': r(voice_start + w['start']), 'end': r(voice_start + w['end']),
            'localStart': r(lead + w['start']), 'localEnd': r(lead + w['end']), 'seg': sid,
        })
    t = end
# small clean end pad
t += 0.15
total = r(t)
timeline = {'fps': 30, 'width': 1080, 'height': 1920, 'total': total, 'segments': segments, 'words': words}
(ROOT / 'timeline.json').write_text(json.dumps(timeline, indent=1))
html = 'window.TIMELINE=' + json.dumps(timeline, separators=(',', ':')) + ';\n'
(ROOT / 'src' / 'timeline.js').write_text(html)
print('total', total)
for s in segments:
    print(f"{s['id']:8s} {s['start']:6.2f} -> {s['end']:6.2f}  ({s['dur']:.2f}s)  voice {s['voiceStart']:.2f}..{s['spokenEnd']:.2f}")
