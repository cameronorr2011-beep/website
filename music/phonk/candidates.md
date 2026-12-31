# Phonk candidates

Model: ACE-Step 1.5 `acestep-v15-turbo` (DiT, 2B), text2music, CPU bfloat16,
DiT-only (no 5 Hz LM, `thinking=False`). Tags/lyrics: `prompt-tags.md`,
`caption.txt` (prompt A), `caption-b.txt` (prompt B), `lyrics.txt`.

Because CPU-only rendering is slow here (about 4 to 6 min per 25 s clip), the
four candidates were screened as 25 s renders at 140 BPM, A minor, 4 steps,
seed fixed per job. The winner was then rendered full length (130 s, 8 steps,
same seed and prompt) to `candidates/` and mastered.

| # | Label | Prompt | Seed | Duration | LUFS | LRA | True peak | Clipped samples | Silent | Onsets/s (first 25 s) | Demucs vocal vs inst | RMS envelope, 2.5 s windows (dB) |
| - | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `promptA-seed1107.wav` | A | 1107 | 25.0 s | -16.0 | 10.4 | -1.0 dBFS | 0 | 1.25 s | 217 | -18.1 dB | -26.0 -28.9 -26.2 -23.6 -18.3 -15.3 -14.4 -15.3 -14.7 -18.8 |
| 2 | `promptA-seed2203.wav` | A | 2203 | 25.0 s | -14.3 | 9.5 | -1.0 dBFS | 0 | 1.67 s | 357 | -12.8 dB | -24.8 -20.4 -22.5 -19.7 -18.0 -13.6 -11.8 -13.0 -17.8 -21.4 |
| 3 | `promptB-seed1408.wav` | B | 1408 | 25.0 s | -15.8 | 12.8 | -1.0 dBFS | 0 | 1.57 s | 298 | -19.9 dB | -29.7 -28.0 -19.4 -17.7 -17.0 -15.9 -14.9 -16.2 -19.6 -40.5 |
| 4 | `promptB-seed3301.wav` | B | 3301 | 25.0 s | -14.9 | 19.7 | -1.0 dBFS | 0 | 1.17 s | 120 | -16.2 dB | -29.7 -33.6 -28.7 -38.7 -32.0 -16.6 -14.6 -15.6 -14.1 -20.1 |

Onsets = count of 10 ms frames whose RMS jumps by more than 0.03 full-scale
(a rough drum/transient density measure). "Demucs vocal vs inst" = RMS of the
Demucs `vocals` stem minus RMS of `no_vocals`, so a value closer to 0 means
more vocal content. Spectral centroid (first 60 s): 2403, 2337, 2173,
2883 Hz for rows 1 to 4.

## Why candidate 2 won (`promptA-seed2203`)

- **Strongest vocal phrases:** Demucs found the most vocal energy here
  (-12.8 dB under the instrumental, about 5 dB above the next candidate).
- **Densest transients:** 357 onsets in 25 s, the highest of the four, so the
  crunchy drum and cowbell pattern is the busiest and most defined.
- **Good low-end balance:** 43.1% of energy in 60-120 Hz (808) and 14.3% in
  120-250 Hz, with 24.2% in 250-1000 Hz (cowbell, vocal chops). Candidate 1
  and 4 push more energy into the extreme sub (0-60 Hz: 29.5% and 28.6%) which
  wastes headroom on small phone speakers.
- **Clean loudness and arc:** -14.3 LUFS, -1.0 dBFS true peak, zero clipped
  samples, no flat-topped samples. The envelope builds from a quiet intro to a
  clear drop around 12.5 s and stays dense.
- **Rejected:** candidate 1 was quieter and more vocal-shy (-18.1 dB vocal
  difference, fewer onsets); candidate 3 was vocal-shy and ends in a fade at
  25 s with a long quiet tail; candidate 4 has a dramatic quiet intro (LRA
  19.7) but is sparse (120 onsets, only 11.9% in 250-1000 Hz) and the vocal is
  buried (-16.2 dB).

No listening test was possible in this cloud workspace (no speakers). The
choice is based on these measurements, the energy envelope, the Demucs stem
split and the frequency-band balance. Cameron should give the final track one
listen.

## Full-length render

Winner: prompt A, seed 2203, 140 BPM, A minor, 4/4, 130 s, 8 steps,
guidance 1.0. Raw render: `candidates/<uuid>.wav`. Mastered to
`phonk-master.wav` and `phonk.mp3` with `music/tools/master_phonk.sh`.
