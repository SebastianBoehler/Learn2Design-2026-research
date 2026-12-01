#!/bin/bash
# DX1 alert watcher: every 20 min write each Leonardo run's best (data/dx1-20261130/status.txt); exit early when a
# cold arm reaches <= -0.80 or a polish arm (*pol*) improves beyond -0.835, so the design is verified at once.
D=$(dirname "$0")/../../.journal/day-review-20261011/fused2/data/dx1-20261130
for i in $(seq 1 ${1:-6}); do
  timeout 120 ssh -o BatchMode=yes -o ControlPath=~/.ssh/hx1-cm-%C cineca-leonardo 'R=/leonardo_work/AIFAC_P02_1675/l2d/dx1/runs; date -u +%FT%TZ; for d in $R/[de]*; do python3 -c "
import json,sys
r=[json.loads(l) for l in open(\"$d/curve.jsonl\")]
print(\"$(basename $d)\", r[-1][\"step\"] if r else 0, round(r[-1][\"best\"],4) if r else None)"; done' > "$D/status.tmp" 2>/dev/null && mv "$D/status.tmp" "$D/status.txt"
  if awk 'NR>1 && $3!="None" && (($1 !~ /pol/ && $3 <= -0.80) || ($1 ~ /pol/ && $3 < -0.835)) {f=1} END{exit !f}' "$D/status.txt"; then
    echo ALERT; cat "$D/status.txt"; exit 0; fi
  sleep 1200
done
cat "$D/status.txt"
