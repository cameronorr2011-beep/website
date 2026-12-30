#!/usr/bin/env bash
# Assemble master, phone-review copy, cover and QA contact sheet.
set -euo pipefail
cd "$(dirname "$0")/.."
FR=renders/frames
OUT=exports
mkdir -p "$OUT" renders/contact exports/logs
COUNT=$(ls "$FR"/f_*.jpg 2>/dev/null | wc -l)
if [ "$COUNT" -lt 2650 ]; then echo "Only $COUNT/2650 frames rendered"; exit 1; fi

# 1) Master: 1080x1920, 30 fps, H.264 High, AAC 256k, faststart
ffmpeg -y -hide_banner -loglevel warning -stats \
  -framerate 30 -start_number 0 -i "$FR/f_%05d.jpg" -i audio/mix_master.wav \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -profile:v high -level 4.2 \
  -r 30 -g 60 -keyint_min 30 -bf 2 -movflags +faststart \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -t 88.336 \
  "$OUT/pc-build-tiers-ranked-1080x1920.mp4" 2> exports/logs/encode_master.log

# 2) Phone review copy: 720x1280
ffmpeg -y -hide_banner -loglevel warning -stats \
  -i "$OUT/pc-build-tiers-ranked-1080x1920.mp4" \
  -vf "scale=720:1280:flags=lanczos" \
  -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -profile:v high -level 4.0 \
  -r 30 -g 60 -movflags +faststart \
  -c:a aac -b:a 160k -ar 48000 -ac 2 \
  "$OUT/pc-build-tiers-ranked-720x1280-review.mp4" 2> exports/logs/encode_review.log

# 3) Cover, captions, transcript, final audio
cp exports/stills/full/cover_clean.jpg "$OUT/pc-build-tiers-ranked-cover.jpg"
cp audio/pc-build-tiers-ranked.srt "$OUT/pc-build-tiers-ranked.srt"
cp audio/transcript.txt "$OUT/pc-build-tiers-ranked-transcript.txt"
cp audio/mix_master.wav "$OUT/pc-build-tiers-ranked-audio-master.wav"

# 4) Contact sheet: 16 frames across the film (4x4, 270x480 each => 1080x1920)
SELECT="001.60 006.00 010.50 015.20 023.80 031.80 039.50 046.90 052.00 057.50 062.00 067.30 070.20 073.20 080.80 085.70"
i=0
rm -f renders/contact/c_*.jpg
for t in $SELECT; do
  i=$((i+1))
  fn=$(python3 -c "print(f'{int(round(float('$t')*30)):05d}')")
  cp "$FR/f_$fn.jpg" "renders/contact/c_$(printf '%02d' $i).jpg"
done
ffmpeg -y -hide_banner -loglevel error -framerate 1 -i renders/contact/c_%02d.jpg \
  -vf "scale=270:480:flags=lanczos,tile=4x4" -frames:v 1 -q:v 2 "$OUT/contact-sheet.jpg"

# 5) Technical QA report
{
  echo "== MASTER =="; ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_name,profile,width,height,r_frame_rate,avg_frame_rate,pix_fmt,sample_rate,channels -of default=nw=1 "$OUT/pc-build-tiers-ranked-1080x1920.mp4"
  echo "== REVIEW =="; ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_name,profile,width,height,r_frame_rate,avg_frame_rate,pix_fmt,sample_rate,channels -of default=nw=1 "$OUT/pc-build-tiers-ranked-720x1280-review.mp4"
  echo "== DECODE CHECK (master) =="; ffmpeg -v error -i "$OUT/pc-build-tiers-ranked-1080x1920.mp4" -f null - && echo "decode OK"
  echo "== DECODE CHECK (review) =="; ffmpeg -v error -i "$OUT/pc-build-tiers-ranked-720x1280-review.mp4" -f null - && echo "decode OK"
  echo "== BLACK DETECT =="; ffmpeg -hide_banner -i "$OUT/pc-build-tiers-ranked-1080x1920.mp4" -vf "blackdetect=d=0.2:pix_th=0.06" -an -f null - 2>&1 | grep -E "black_start" || echo "no black segments >= 0.2 s"
  echo "== FREEZE DETECT =="; ffmpeg -hide_banner -i "$OUT/pc-build-tiers-ranked-1080x1920.mp4" -vf "freezedetect=n=0.002:d=0.5" -an -f null - 2>&1 | grep -E "freeze_start|freeze_end" || echo "no freezes >= 0.5 s"
  echo "== FRAME COUNT =="; ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$OUT/pc-build-tiers-ranked-1080x1920.mp4"
  echo "== LOUDNESS (master mp4 audio) =="; ffmpeg -hide_banner -nostats -i "$OUT/pc-build-tiers-ranked-1080x1920.mp4" -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -A14 "Summary" | grep -E "I:|LRA:|Peak:" | head -4
} > exports/qa-report.txt 2>&1
cat exports/qa-report.txt
echo "ASSEMBLY COMPLETE"
