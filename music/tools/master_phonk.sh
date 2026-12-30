#!/usr/bin/env bash
# Master a generated track for social use: trim silence, short fades,
# two-pass loudness normalisation to about -14 LUFS with true peak under
# -1 dBFS, then export WAV master + MP3 320 kbps.
#
# Usage: music/tools/master_phonk.sh <input.wav> <out-dir> <basename>
# Output: <out-dir>/<basename>-master.wav and <out-dir>/<basename>.mp3
set -euo pipefail

IN="$1"; OUT="$2"; BASE="$3"
mkdir -p "$OUT"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# 1. Trim leading/trailing silence (keep a 40 ms pad), apply short fades.
#    Fade-out length is computed from the trimmed duration (last 2.5 s).
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
TRIMMED="$TMP/trimmed.wav"
ffmpeg -hide_banner -loglevel error -y -i "$IN" \
  -af "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse" \
  -c:a pcm_s24le "$TRIMMED"
TDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TRIMMED")
FADEOUT=$(python3 -c "print(min(2.5, max(0.5, $TDUR * 0.05)))")
echo "input ${DUR}s -> trimmed ${TDUR}s, fade-out ${FADEOUT}s"
FADED="$TMP/faded.wav"
ffmpeg -hide_banner -loglevel error -y -i "$TRIMMED" \
  -af "afade=t=in:st=0:d=0.15,afade=t=out:st=$(python3 -c "print($TDUR - $FADEOUT)"):d=${FADEOUT}" \
  -c:a pcm_s24le "$FADED"

# 2. Pass 1: measure loudness.
JSON="$TMP/loudnorm.json"
ffmpeg -hide_banner -i "$FADED" -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2> "$TMP/pass1.log"
python3 - "$TMP/pass1.log" > "$JSON" <<'EOF'
import re, sys, json
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
t = t[t.rfind("{"):t.rfind("}") + 1]
d = json.loads(t)
print(f"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:target_offset={d['target_offset']}")
EOF
MEAS=$(cat "$JSON")
echo "pass 1: $MEAS"
I=$(echo "$MEAS" | sed 's/.*measured_I=\([^:]*\).*/\1/')
TP=$(echo "$MEAS" | sed 's/.*measured_TP=\([^:]*\).*/\1/')
LRA=$(echo "$MEAS" | sed 's/.*measured_LRA=\([^:]*\).*/\1/')
TH=$(echo "$MEAS" | sed 's/.*measured_thresh=\([^:]*\).*/\1/')
OFF=$(echo "$MEAS" | sed 's/.*target_offset=\([^:]*\).*/\1/')

# 3. Pass 2: apply loudness normalisation, keep true peak at -1.5 dBTP.
#    Output 24-bit / 48 kHz WAV.
ffmpeg -hide_banner -loglevel error -y -i "$FADED" \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${I}:measured_TP=${TP}:measured_LRA=${LRA}:measured_thresh=${TH}:offset=${OFF}:linear=true:print_format=summary" \
  -ar 48000 -c:a pcm_s24le "$OUT/$BASE-master.wav"

# 4. MP3 320 kbps copy.
ffmpeg -hide_banner -loglevel error -y -i "$OUT/$BASE-master.wav" \
  -c:a libmp3lame -b:a 320k -ar 48000 "$OUT/$BASE.mp3"

# 5. Report final loudness and peak.
ffmpeg -hide_banner -i "$OUT/$BASE-master.wav" \
  -af "ebur128=peak=true" -f null - 2>&1 | grep -E "I:|Peak:" | tail -4
