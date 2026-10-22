#!/usr/bin/env bash
# Cuts the approach explainer (full cut, 720p, voiced) into one clip per beat for the story page.
# Beat times come from research_artifact/explainer_video/studio/ap_script.py (CUT=full); clips go to media/ (gitignored).
# EMBARGO: the full cut contains the post-competition beat 'after'. Keep the page private until the report is public.
# The physics act (how a detector works) comes from the 17-min lesson master, chapters 2-7 (studio/timeline.py).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
VID="$ROOT/research_artifact/explainer_video"
mkdir -p "$HERE/media"
cd "$VID/studio"

cut() {  # src name t0 t1
  ffmpeg -nostdin -loglevel error -y -ss "$3" -to "$4" -i "$1" -vf scale=1280:-2 \
    -c:v libx264 -crf 25 -preset slow -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "$HERE/media/$2.mp4"
  mid=$(python3 -c "print(($4 - $3) * 0.62)")
  ffmpeg -nostdin -loglevel error -y -ss "$mid" -i "$HERE/media/$2.mp4" -frames:v 1 -q:v 4 "$HERE/media/$2.jpg"
  echo "$2 $3-$4"
}

CUT=full "$ROOT/.venv/bin/python" -c "import ap_script as a; [print(b, t0, t1) for b, t0, t1 in a.BEATS]" |
while read -r beat t0 t1; do cut "$VID/out/approach-explainer-full.mp4" "$beat" "$t0" "$t1"; done

"$ROOT/.venv/bin/python" -c "
import timeline as T
for c, name in zip(range(2, 8), ('rules', 'interference', 'shot', 'pressure', 'cavity', 'squeeze')):
    print(name, T.TITLE_W[c][0], T.CH_END[c])" |     # from the title card, skipping the recap ladder card
while read -r name t0 t1; do cut "$VID/out/learn2design-lesson-16x9.mp4" "phys-$name" "$t0" "$t1"; done

# the whole approach explainer for the hero
cp "$VID/out/approach-explainer-full.mp4" "$HERE/media/film.mp4"
ffmpeg -nostdin -loglevel error -y -ss 244 -i "$HERE/media/film.mp4" -frames:v 1 -q:v 4 "$HERE/media/film.jpg"
