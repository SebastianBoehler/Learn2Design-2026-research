#!/bin/bash
# gt_submit.sh: GraviTune optimizer baseline (gt_jobs.txt, 30 runs; docs/research/2026-10-21-gravitune-optimizer-baseline.md).
# One A100 job per line, Slurm time = budget + 50 min. Run on the Galvani login node from fused2/:  bash gt_submit.sh
set -euo pipefail
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2
PP=$R/differometor-fast-bands/src:$F
EX=galvani-cn201,galvani-cn207,galvani-cn213,galvani-cn232,galvani-cn241
mkdir -p $F/runs
while read -r py runner args; do
  out=$(sed -E 's/.*--out ([^ ]+).*/\1/' <<<"$args"); budget=$(sed -E 's/.*--budget ([0-9]+).*/\1/' <<<"$args")
  [ -e "$F/$out/result.json" ] && { echo "skip $out (result exists)"; continue; }
  mins=$(( budget / 60 + 50 )); t=$(printf '%02d:%02d:00' $((mins / 60)) $((mins % 60)))
  name=l2d-${out#runs/}
  id=$(sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 --gres=gpu:1 \
    --cpus-per-task=2 --mem=32G --exclude=$EX --time="$t" --job-name="$name" --output=$F/runs/%x-%j.out \
    --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP --wrap="cd $F && $V $runner $args")
  echo "$name $id $t"
done < $F/gt_jobs.txt
