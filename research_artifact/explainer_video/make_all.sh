#!/bin/bash
# Film + score, trailer, chapter clips, blog loops, gallery. Run from this directory.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-$HOME/.cache/l2d-studio/venv/bin/python}
W=${WORKERS:-10}
mkdir -p out/edits out/blog audio
$PY build_cache.py
$PY tts_maya.py            # narration (Maya1 on MPS); timing follows the voice
$PY render.py video --workers $W -o out/film-silent.mp4
$PY sound_design.py        # UI sound design + voice -> audio/mix.wav
M=out/learn2design-lesson-16x9.mp4
ffmpeg -loglevel error -y -i out/film-silent.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $M
ffmpeg -loglevel error -y -i $M -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart out/learn2design-lesson-16x9-720p.mp4
$PY trailer_audio.py trailer out/edits/trailer.wav
$PY edit.py trailer --workers $W
$PY -c "from edit import mux; mux('out/edits/trailer-16x9-silent.mp4','out/edits/trailer.wav','out/edits/trailer-16x9.mp4')"
$PY edit.py chapters
$PY edit.py loops --workers $W
$PY gallery.py
