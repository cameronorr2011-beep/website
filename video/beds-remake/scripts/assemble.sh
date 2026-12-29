#!/usr/bin/env bash
# Encode the master and review copy for "What Bed Are You Sleeping In?" (remake).
# Usage: bash scripts/assemble.sh [frames_dir]   (default /tmp/beds/frames)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$HERE"
FRAMES="${1:-/tmp/beds/frames}"

# Master: 1080x1920, 30 fps, CRF 20.5 (keeps the file under GitHub's 100 MB limit), AAC 320k, faststart
ffmpeg -y -hide_banner -loglevel error -framerate 30 -start_number 0 -i "$FRAMES/f_%05d.jpg" -i audio/mix.wav \
  -c:v libx264 -preset slow -crf 20.5 -profile:v high -level 4.2 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -x264-params keyint=60:min-keyint=30 \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart beds-9x16.mp4

# Review copy: 720x1280, CRF 25, AAC 128k
ffmpeg -y -hide_banner -loglevel error -i beds-9x16.mp4 -vf "scale=720:1280:flags=lanczos" \
  -c:v libx264 -preset medium -crf 25 -profile:v high -level 4.0 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 128k -ar 48000 -ac 2 -movflags +faststart beds-9x16-review.mp4

ffmpeg -v error -i beds-9x16.mp4 -f null - && echo "master decode ok"
ffmpeg -v error -i beds-9x16-review.mp4 -f null - && echo "review decode ok"
ls -la beds-9x16.mp4 beds-9x16-review.mp4
