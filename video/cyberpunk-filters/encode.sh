#!/usr/bin/env bash
# Encode the rendered frames + audio mix into the master and the phone review copy.
# Run from video/cyberpunk-filters after `node src/render.mjs frames ...`.
set -euo pipefail
cd "$(dirname "$0")"

FR=renders/frames/f_%05d.jpg
AUD=audio/mix.wav
MASTER=renders/cyberpunk-filters-short-master-1080x1920.mp4
REVIEW=renders/cyberpunk-filters-short-review-720x1280.mp4
# JPEG (full-range RGB) -> limited-range BT.709 YUV, tagged so players do not shift colours.
VF_MASTER="scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p"
VF_REVIEW="scale=720:1280:flags=lanczos+accurate_rnd+full_chroma_int:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p"
COLOR="-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709"

[ -f renders/frames/f_00000.jpg ] || { echo "missing frames; render first"; exit 1; }
[ -f renders/frames/f_01619.jpg ] || { echo "missing frames; render first"; exit 1; }
[ -f "$AUD" ] || { echo "missing audio/mix.wav; build it with audio/build_mix.py"; exit 1; }

# Master: 1080x1920, 30 fps, H.264 High, yuv420p BT.709, 2-pass 12 Mbps VBR, AAC 320k, faststart.
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i "$FR" -i "$AUD" -shortest \
  -vf "$VF_MASTER" $COLOR \
  -c:v libx264 -preset slow -profile:v high -level 4.2 -b:v 12000k -maxrate 18000k -bufsize 24000k \
  -pass 1 -passlogfile renders/.pass-master -an -f mp4 /dev/null
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i "$FR" -i "$AUD" -shortest \
  -vf "$VF_MASTER" $COLOR \
  -c:v libx264 -preset slow -profile:v high -level 4.2 -b:v 12000k -maxrate 18000k -bufsize 24000k \
  -pass 2 -passlogfile renders/.pass-master \
  -c:a aac -b:a 320k -ar 48000 -ac 2 \
  -movflags +faststart -metadata title="10 Fixes That Made My Raw 3D Scene Look REAL" \
  -metadata artist="Cameron Orr" -metadata comment="Music: High Forever (Marlon Hoffstadt Remix) by Petite Meller" \
  "$MASTER"
rm -f renders/.pass-master*

# Phone review copy: 720x1280, 30 fps, CRF 25, AAC 160k, faststart.
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i "$FR" -i "$AUD" -shortest \
  -vf "$VF_REVIEW" $COLOR \
  -c:v libx264 -preset medium -profile:v high -crf 25 -maxrate 5000k -bufsize 10000k \
  -c:a aac -b:a 160k -ar 48000 -ac 2 \
  -movflags +faststart -metadata title="10 Fixes That Made My Raw 3D Scene Look REAL (review copy)" \
  "$REVIEW"

echo "== files"; ls -lh "$MASTER" "$REVIEW"
for f in "$MASTER" "$REVIEW"; do
  echo "== ffprobe $f"
  ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,color_range,color_space,sample_rate,channels,bit_rate -of default=nw=1 "$f"
  echo "== decode check $f"
  ffmpeg -v error -i "$f" -f null - && echo "decode ok"
done
echo "== loudness (master)"
ffmpeg -hide_banner -nostats -i "$MASTER" -af ebur128=peak=true -f null - 2>&1 | grep -A 14 "Summary:" | grep -E "I:|LRA:|Peak:"
