#!/bin/bash
set -e
cd "$(dirname "$0")"
PY=/workspace/artifacts/video-studio/.venv/bin/python
SIL=out/learn2design-longform-16x9-silent.mp4
OUT=out/learn2design-longform-16x9.mp4
SHARE=out/learn2design-longform-16x9-720p.mp4
ffmpeg -loglevel error -y -i $SIL -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $OUT
ffmpeg -loglevel error -y -i $OUT -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart $SHARE
$PY audio_verify.py $OUT
for f in $OUT $SHARE; do ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,sample_rate,channels -of compact $f; done > out/ffprobe.txt
cat out/ffprobe.txt; ls -la $OUT $SHARE
