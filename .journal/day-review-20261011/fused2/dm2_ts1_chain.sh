#!/bin/bash
# DM2 + TS1 on Galvani (Oct 30; predeclared in fable-log 18:30). Nice 1000 so INIT1's pending jobs keep priority.
# DM2: block rebuilds (random / same-type transplant from data/deep20.json) vs equal-cost polish on the 20 deep designs.
# TS1: type-matched vs positional transplant starts on the 10 R4 and 10 R3 topologies.
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2; PP=$R/differometor-fast/src:$F
mkdir -m 700 -p $F/runs-dm2 $F/runs-ts1
sub() {  # sub NAME TIME OUTDIR CMD
  sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 --gres=gpu:1 \
    --cpus-per-task=2 --mem=32G --exclude=galvani-cn207,galvani-cn213,galvani-cn232 --time="$2" --nice=1000 \
    --job-name="$1" --output=$F/$3/%x-%j.out --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP \
    --wrap="cd $F && $4"
}
: > $F/runs-dm2/submitted.txt; : > $F/runs-ts1/submitted.txt
for c in 1 2 3 4 5 6 7 8 9 10; do
  echo "r4 c$c $(sub l2d-dm2-r4-c$c 03:30:00 runs-dm2 "$V block_moves.py --design data/r4-dff-20261029/r4fr3dff-c$c/result.json --out runs-dm2/r4-c$c.jsonl")" | tee -a $F/runs-dm2/submitted.txt
done
while read c t o; do
  echo "r3 c$c $t $(sub l2d-dm2-r3-c$c 03:30:00 runs-dm2 "$V block_moves.py --designs-jsonl data/designs_r3.jsonl --topology-seed $t --out runs-dm2/r3-c$c.jsonl")" | tee -a $F/runs-dm2/submitted.txt
done < $F/r3cases.txt
while read c t o; do
  echo "r4 c$c $t $(sub l2d-ts1-r4-c$c 01:30:00 runs-ts1 "$V ts_sweep.py --topology-seed $t --out runs-ts1/r4-c$c.json")" | tee -a $F/runs-ts1/submitted.txt
done < $F/r4cases.txt
while read c t o; do
  echo "r3 c$c $t $(sub l2d-ts1-r3-c$c 01:30:00 runs-ts1 "$V ts_sweep.py --topology-seed $t --out runs-ts1/r3-c$c.json")" | tee -a $F/runs-ts1/submitted.txt
done < $F/r3cases.txt
