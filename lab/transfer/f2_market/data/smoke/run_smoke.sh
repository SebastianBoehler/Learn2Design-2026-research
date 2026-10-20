#!/bin/bash
# CPU smoke of the real CLI on the real family (Oct 20): archive of 2 cold-solved instances, then every arm
# on evaluation instance 1000 at a small budget. Mechanics only; not evidence.
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=${PY:-../../../.venv/bin/python}
D=data/smoke
$PY factory.py --instances 0:2 --budget 4000 --out $D/archive.jsonl --refs $D/refs
for arm in cold restarts donor shuffled; do
  $PY runner.py --instance 1000 --arm $arm --seed 1 --budget 8000 --n-cand 2 --archive $D/archive.jsonl \
      --refs $D/refs --ckpt 500 --out $D/runs/$arm-1000-1
done
$PY summarise.py "$D/runs/*/result.json" --out $D/summary.json
