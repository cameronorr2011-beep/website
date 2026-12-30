#!/usr/bin/env python3
"""Audio mix for PC Build Tiers Ranked:
voice + cleared music (Kevin MacLeod, CC BY 4.0) with sidechain ducking + synced SFX.
Outputs 48 kHz stereo WAVs into audio/ and an SRT from caption chunks.
"""
import json, math, pathlib, subprocess, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SR = 48000
rng = np.random.default_rng(20261230)
TL = json.loads((ROOT / 'timeline.json').read_text())
SEGS = TL['segments']
TOTAL = TL['total']
N = int(round(TOTAL * SR)) + 1
SFX_DIR = ROOT.parent.parent / 'videos' / 'what-bed-are-you-sleeping-in' / 'audio'


def load(path, ch=2, start=None, dur=None):
    cmd = ['ffmpeg', '-v', 'error']
    if start is not None:
        cmd += ['-ss', str(start)]
    cmd += ['-i', str(path)]
    if dur is not None:
        cmd += ['-t', str(dur)]
    cmd += ['-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype='<f4').reshape(-1, ch).astype(np.float32).copy()


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)) + 1e-12))


def fade(x, fin=0.01, fout=0.02):
    n = len(x)
    a = max(1, int(fin * SR)); b = max(1, int(fout * SR))
    y = x.copy()
    if a < n:
        y[:a] *= np.linspace(0, 1, a, dtype=np.float32)[:, None] if x.ndim == 2 else np.linspace(0, 1, a, dtype=np.float32)
    if b < n:
        ramp = np.linspace(1, 0, b, dtype=np.float32)
        if x.ndim == 2:
            y[-b:] *= ramp[:, None]
        else:
            y[-b:] *= ramp
    return y


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n).astype(np.float32)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = np.clip((f - lo) / max(1.0, lo * 0.4), 0, 1) * np.clip((hi - f) / max(1.0, hi * 0.35), 0, 1)
    y = np.fft.irfft(spec * mask, n).astype(np.float32)
    return y / (np.max(np.abs(y)) + 1e-9)


def sine(freq, dur, amp=1.0, decay=None):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    y = np.sin(2 * np.pi * freq * t) * amp
    if decay:
        y *= np.exp(-t / decay)
    return y.astype(np.float32)


def sweep(f0, f1, dur, amp=1.0, decay=None, shape=2.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    u = t / max(dur, 1e-6)
    f = f0 + (f1 - f0) * (u ** shape)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * amp
    if decay:
        y *= np.exp(-t / decay)
    return y.astype(np.float32)


def stereo(x, pan=0.0):
    if x.ndim == 2:
        return x
    l = math.sqrt(0.5 * (1 - pan)); r = math.sqrt(0.5 * (1 + pan))
    return np.stack([x * l * 1.414, x * r * 1.414], axis=1).astype(np.float32)


def add(track, x, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= len(track) or i < 0:
        return
    if track.ndim == 1:
        xs = (x * gain) if x.ndim == 1 else (x.mean(axis=1) * gain)
    else:
        xs = stereo(x * gain, pan) if x.ndim == 1 else x[:] * gain
    j = min(len(track), i + len(xs))
    track[i:j] += xs[:j - i]
    return


def synth_sfx():
    S = {}
    # deep impact: sub drop + noise thump + click
    n = int(0.75 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (78 * np.exp(-t * 3.2) + 34) * t) * np.exp(-t * 5.2)
    nz = bandnoise(n, 60, 800) * np.exp(-t * 22) * 0.35
    S['impact_big'] = (sub * 0.9 + nz).astype(np.float32)
    S['thumb'] = sweep(150, 48, 0.22, 0.9, 0.07)
    # riser
    dur = 1.25; n = int(dur * SR); t = np.arange(n) / SR
    nz = bandnoise(n, 400, 4200)
    nz = np.convolve(nz, np.ones(8) / 8, mode='same')
    env = (t / dur) ** 2.2
    tone = np.sin(2 * np.pi * np.cumsum(180 + 900 * (t / dur) ** 2) / SR) * 0.25
    S['riser'] = ((nz * 0.75 + tone) * env).astype(np.float32)
    # cash / price pop
    n = int(0.38 * SR); t = np.arange(n) / SR
    d1 = np.sin(2 * np.pi * 1568 * t) * np.exp(-t * 14)
    d2 = np.zeros(n, dtype=np.float32); k = int(0.07 * SR); tt = np.arange(n - k) / SR
    d2[k:] = np.sin(2 * np.pi * 2093 * tt) * np.exp(-tt * 12) * 0.85
    click = bandnoise(n, 1500, 5200) * np.exp(-t * 90) * 0.35
    S['cash'] = (d1 * 0.55 + d2 + click).astype(np.float32)
    # burn sting: two low descending saw-ish notes
    def saw_note(f, d, amp=1.0):
        nn = int(d * SR); tx = np.arange(nn) / SR
        y = sum(np.sin(2 * np.pi * f * h * tx) / h for h in range(1, 6))
        return (y * amp * np.exp(-tx * 7)).astype(np.float32)
    a = saw_note(196, 0.28, 0.5); b = saw_note(146.8, 0.40, 0.5)
    buzz = np.concatenate([a, b]); S['burn'] = np.convolve(buzz, [0.25, 0.5, 0.25], mode='same')
    # chime arpeggio
    def chime(freqs=(1047, 1319, 1568, 2093), step=0.085, dur=0.9):
        n = int((dur + step * len(freqs)) * SR); out = np.zeros(n, dtype=np.float32)
        for i, f in enumerate(freqs):
            nn = int(dur * SR); tt = np.arange(nn) / SR
            tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2 * tt)) * np.exp(-tt * 4.5)
            j = int(i * step * SR); out[j:j + nn] += tone.astype(np.float32) * 0.45
        return out
    S['chime'] = chime()
    S['chime_short'] = chime((1568, 2093), 0.07, 0.5)
    # pop for CTA button
    S['pop'] = sweep(520, 880, 0.14, 0.8, 0.07)
    return S


def make_fan_bed(dur, tier_index):
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR
    base_f = 46 + tier_index * 5.5
    hum = np.sin(2 * np.pi * base_f * t) * 0.35 + np.sin(2 * np.pi * base_f * 2.01 * t) * 0.18 + np.sin(2 * np.pi * base_f * 3.02 * t) * 0.08
    air = bandnoise(n, 180 + tier_index * 40, 1400 + tier_index * 260) * 0.6
    wob = 0.78 + 0.22 * np.sin(2 * np.pi * (4.2 + tier_index * 0.9) * t + tier_index)
    if tier_index == 0:
        wob *= 0.8 + 0.2 * np.sin(2 * np.pi * 1.3 * t)
    y = (hum * 0.5 + air * 0.5) * wob
    return fade(y.astype(np.float32), 0.35, 0.4)


def main():
    S = synth_sfx()
    # ---------------- voice stem
    voice = np.zeros(N, dtype=np.float32)
    for seg in SEGS:
        v = load(ROOT / 'audio' / 'vo' / f"{seg['id']}.mp3", ch=1)[:, 0]
        v = fade(v, 0.005, 0.02)
        add(voice, v, seg['voiceStart'], 1.0)
    speech = voice[np.abs(voice) > 1e-4]
    v_gain = 0.17 / (rms(speech) + 1e-9)
    voice *= v_gain
    print('voice gain', round(v_gain, 3), 'voice rms', round(rms(voice[np.abs(voice) > 1e-4]), 4), 'peak', round(float(np.max(np.abs(voice))), 3))

    # ---------------- music stem
    music = load(ROOT / 'audio' / 'music' / 'neon-laser-horizon.mp3', ch=2, start=6.0, dur=TOTAL)
    if len(music) < N:
        music = np.vstack([music, np.zeros((N - len(music), 2), dtype=np.float32)])
    music = music[:N].copy()
    m_gain = 0.095 / (rms(music) + 1e-9)
    music *= m_gain
    print('music gain', round(m_gain, 3), 'music rms', round(rms(music), 4))

    # ---------------- speech envelope for ducking
    mask = np.zeros(N, dtype=np.float32)
    for seg in SEGS:
        a = max(0, int((seg['voiceStart'] - 0.06) * SR)); b = min(N, int((seg['spokenEnd'] + 0.28) * SR))
        mask[a:b] = 1.0
    env = np.zeros(N, dtype=np.float32)
    ca = 1 - math.exp(-1 / (0.035 * SR)); cr = 1 - math.exp(-1 / (0.38 * SR))
    e = 0.0
    m_list = mask.tolist()
    env_l = [0.0] * N
    for i in range(N):
        tgt = m_list[i]
        e += (tgt - e) * (ca if tgt > e else cr)
        env_l[i] = e
    env = np.array(env_l, dtype=np.float32)
    duck = 1.0 - 0.60 * env
    music_ducked = music * duck[:, None]
    # fades
    fi = int(0.25 * SR); fo = int(3.0 * SR)
    music_ducked[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    music_ducked[-fo:] *= (np.linspace(1, 0, fo, dtype=np.float32) ** 1.6)[:, None]

    # ---------------- SFX stem
    sfx = np.zeros((N, 2), dtype=np.float32)
    imp = load(SFX_DIR / 'impact.mp3', ch=2)
    wh = load(SFX_DIR / 'whoosh.mp3', ch=2)
    tick = load(SFX_DIR / 'tick.mp3', ch=2)
    win = load(SFX_DIR / 'winner-chime.mp3', ch=2)
    buzzf = load(SFX_DIR / 'buzzer.mp3', ch=2)

    # hook
    add(sfx, S['impact_big'], 0.03, 0.95)
    add(sfx, imp, 0.02, 0.35)
    add(sfx, S['cash'], 0.40, 0.38, -0.25)
    add(sfx, S['pop'], 0.78, 0.42, 0.2)
    add(sfx, S['whoosh'] if 'whoosh' in S else wh, 0.92, 0.0)
    add(sfx, wh, 0.92, 0.42, -0.15)
    add(sfx, wh, 1.86, 0.38, 0.15)
    add(sfx, S['chime_short'], 2.02, 0.24)
    add(sfx, S['riser'], TL['segments'][0]['end'] - 1.25 - 1.0, 0.34, 0.0)  # riser into first reveal
    add(sfx, S['riser'], SEGS[0]['end'] - 1.05, 0.38, 0.0)
    add(sfx, S['impact_big'], SEGS[0]['end'] - 0.18, 0.5)

    tier_segs = [s for s in SEGS if s['kind'] == 'tier']
    for s in tier_segs:
        ti = s['tierIndex']; t0 = s['start']; d = s['dur']; acc = None
        add(sfx, wh, t0 - 0.10, 0.40, -0.2)
        add(sfx, S['thumb'], t0 + 0.02, 0.55)
        add(sfx, imp, t0 + 0.02, 0.30)
        # price badge pops in at +0.20
        add(sfx, S['cash'], t0 + 0.22, 0.34, 0.28)
        # panels slide in around +0.9
        add(sfx, tick, t0 + 0.90, 0.30, -0.1)
        # burn ribbon at +1.28
        add(sfx, S['burn'], t0 + 1.30, 0.26, 0.0)
        add(sfx, buzzf, t0 + 1.30, 0.10, 0.0)
        # fan bed through the shot
        bed = make_fan_bed(d - 0.35, ti)
        add(sfx, bed, t0 + 0.20, 0.050 + ti * 0.003, 0.0 if ti % 2 == 0 else 0.12)

    # verdict
    vs = next(s for s in SEGS if s['id'] == 'verdict')
    vw = [w for w in TL['words'] if w['seg'] == 'verdict']
    i_b1 = next(i for i, w in enumerate(vw) if w['text'].lower() == 'best')
    i_b2 = next(i for i, w in enumerate(vw) if i > i_b1 and w['text'].lower() == 'best')
    i_most = next(i for i, w in enumerate(vw) if w['text'].lower() == 'most')
    sw = [vs['start'] + 0.02, vw[i_b2]['start'] - 0.10, vw[i_most]['start'] - 0.10]
    add(sfx, wh, vs['start'] - 0.08, 0.4)
    add(sfx, S['thumb'], vs['start'] + 0.03, 0.5)
    add(sfx, S['impact_big'], vs['start'] + 0.02, 0.45)
    add(sfx, S['chime'], vs['start'] + 0.16, 0.26, -0.1)
    for k in (1, 2):
        add(sfx, wh, sw[k] - 0.12, 0.34, 0.15 * (-1) ** k)
        add(sfx, S['thumb'], sw[k] + 0.02, 0.45)
        add(sfx, win, sw[k] + 0.05, 0.26 if k == 2 else 0.20)
    add(sfx, S['riser'], 84.16 - 1.15, 0.30)

    # CTA
    cs = next(s for s in SEGS if s['id'] == 'cta')
    add(sfx, wh, cs['start'] - 0.06, 0.42)
    add(sfx, S['impact_big'], cs['start'] + 0.02, 0.55)
    add(sfx, S['cash'], cs['start'] + 0.34, 0.26, -0.2)
    add(sfx, S['pop'], cs['start'] + 0.72, 0.44)
    add(sfx, S['chime_short'], cs['start'] + 0.75, 0.34)
    add(sfx, tick, cs['start'] + 1.02, 0.32)
    add(sfx, S['chime'], cs['start'] + 1.30, 0.22)
    # small tick for each CTA ladder dot
    for i in range(8):
        add(sfx, tick, cs['start'] + 0.42 + i * 0.055, 0.16, -0.35 + i * 0.1)
    # final outro stinger
    add(sfx, S['impact_big'], TOTAL - 1.15, 0.5)
    add(sfx, S['chime'], TOTAL - 1.10, 0.30)

    # master SFX level: normalize peak to ~0.55
    sfx_peak = float(np.max(np.abs(sfx)))
    if sfx_peak > 0:
        sfx *= 0.55 / sfx_peak
    print('sfx peak normalized from', round(sfx_peak, 3))

    mix = music_ducked + voice[:, None] + sfx
    peak = float(np.max(np.abs(mix)))
    print('mix peak', round(peak, 3), 'rms', round(rms(mix), 4))
    if peak > 0.97:
        mix *= 0.97 / peak
        print('scaled mix to 0.97 peak')

    audio_out = ROOT / 'audio'
    # write 16-bit WAV via wave
    import wave
    pcm = np.int16(np.clip(mix, -1, 1) * 32767)
    with wave.open(str(audio_out / 'mix_pre.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    # also write individual stems for QA
    def write_stem(name, arr):
        p = np.int16(np.clip(arr, -1, 1) * 32767)
        with wave.open(str(audio_out / f'stem_{name}.wav'), 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(p.tobytes())
    write_stem('voice', voice[:, None] * np.ones((1, 2), dtype=np.float32))
    write_stem('music_ducked', music_ducked)
    write_stem('sfx', sfx)

    # ---------------- captions SRT from same chunking rules as UI
    chunks = []
    cur = []
    def flush():
        nonlocal cur
        if not cur:
            return
        text = ' '.join(w['text'] for w in cur)
        chunks.append((cur[0]['start'], cur[-1]['end'], text))
        cur = []
    # UI chunks use global word start with segment words. UI chunks can cross segment boundaries via gap rules; replicate exactly.
    words = TL['words']
    for w in words:
        prev = cur[-1] if cur else None
        ln = sum(len(x['text']) + 1 for x in cur) + len(w['text'])
        if cur and (len(cur) >= 4 or (prev and w['start'] - prev['end'] > 0.17) or ln > 24):
            flush()
        cur.append(w)
    flush()
    with open(audio_out / 'pc-build-tiers-ranked.srt', 'w') as f:
        for i, (a, b, text) in enumerate(chunks, 1):
            def ts(x):
                h = int(x // 3600); m = int((x % 3600) // 60); s = x % 60
                return f"{h:02d}:{m:02d}:{s:06.3f}".replace('.', ',')
            f.write(f"{i}\n{ts(a)} --> {ts(min(b, TOTAL))}\n{text.upper()}\n\n")
    # plain text transcript
    with open(audio_out / 'transcript.txt', 'w') as f:
        for s in SEGS:
            f.write(f"[{s['start']:.2f} - {s['end']:.2f}] {s['id'].upper()}: {s['text']}\n")
    print('wrote mix_pre.wav, stems, srt, transcript')


if __name__ == '__main__':
    main()
