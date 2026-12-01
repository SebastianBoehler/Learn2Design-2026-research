#!/bin/bash
# DX1 alert watcher: write every run's best (Leonardo and Galvani) to data/dx1-20261130/status.txt; exit early when a
# non-polish run reaches <= -0.80, or a polish run (*pol*, *fam*) improves beyond -0.835, for immediate verification.
D=$(dirname "$0")/../../.journal/day-review-20261011/fused2/data/dx1-20261130
Q='for d in $R/*/; do f=$d/curve.jsonl; [ -s $f ] || continue; python3 -c "
import json,sys
r=json.loads(open(\"$f\").read().strip().splitlines()[-1]); print(\"$(basename $d)\", r[\"step\"], round(r[\"best\"],4))"; done'
for i in $(seq 1 ${1:-1}); do
  { date -u +%FT%TZ
    timeout 120 ssh -o BatchMode=yes -o ControlPath=~/.ssh/hx1-cm-%C cineca-leonardo "R=/leonardo_work/AIFAC_P02_1675/l2d/dx1/runs; $Q" | sed 's/^/leo /'
    timeout 120 ssh -o BatchMode=yes mlcloud-galvani "R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/dx1/runs; $Q" | sed 's/^/gal /'
  } > "$D/status.tmp" 2>/dev/null && mv "$D/status.tmp" "$D/status.txt"
  if awk 'NF==4 && (($2 !~ /pol|fam|donor/ && $4 <= -0.80) || ($2 ~ /pol|fam|donor/ && $4 < -0.835)) {f=1} END{exit !f}' "$D/status.txt"; then
    echo ALERT; sort -k4 -g "$D/status.txt" | head -20; exit 0; fi
  [ "$i" -lt "${1:-1}" ] && sleep ${2:-900}
done
sort -k4 -g "$D/status.txt" | head -25
