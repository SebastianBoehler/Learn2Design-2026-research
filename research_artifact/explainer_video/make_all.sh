#!/usr/bin/env bash
# Full rebuild: silent masters -> narrated MP4s -> 720p share copies -> verification.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-../../.venv/bin/python}"
$PY render.py video --fmt wide -o out/learn2design-explainer-16x9-silent.mp4
$PY render.py video --fmt vertical -o out/learn2design-explainer-9x16-silent.mp4
[ -f audio/mix.wav ] || { $PY audio_tts.py; $PY audio_mix.py; }
for A in 16x9 9x16; do
  ffmpeg -loglevel error -y -i out/learn2design-explainer-$A-silent.mp4 -i audio/mix.wav -map 0:v -map 1:a \
    -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest out/learn2design-explainer-$A-narrated.mp4
done
mkdir -p out/share
ffmpeg -loglevel error -y -i out/learn2design-explainer-16x9-narrated.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -profile:v high \
  -pix_fmt yuv420p -crf 23 -preset medium -c:a aac -b:a 160k -movflags +faststart out/share/learn2design-explainer-16x9-720p.mp4
ffmpeg -loglevel error -y -i out/learn2design-explainer-9x16-narrated.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -profile:v high \
  -pix_fmt yuv420p -crf 23 -preset medium -c:a aac -b:a 160k -movflags +faststart out/share/learn2design-explainer-9x16-720p.mp4
for A in 16x9 9x16; do $PY audio_verify.py out/learn2design-explainer-$A-narrated.mp4 > out/audio-verify-$A-narrated.txt 2>/dev/null; done
echo MAKE_ALL_DONE
