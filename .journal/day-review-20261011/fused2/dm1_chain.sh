#!/bin/bash
# DM1 on Galvani (Oct 30; predeclared in fable-log): skeleton flips vs equal-cost polish from our deepest designs.
# 10 R4 fast-core best designs (r4fr3dff) + the best stored design of each R3 topology (data/designs_r3.jsonl).
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2; O=runs-dm1; PP=$R/differometor-fast/src:$F
mkdir -m 700 -p $F/$O
sub() {  # sub NAME CMD
  sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 --gres=gpu:1 \
    --cpus-per-task=2 --mem=32G --exclude=galvani-cn207,galvani-cn213,galvani-cn232 --time=03:00:00 \
    --job-name="$1" --output=$F/$O/%x-%j.out --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP \
    --wrap="cd $F && $2"
}
: > $F/$O/submitted.txt
for c in 1 2 3 4 5 6 7 8 9 10; do
  id=$(sub l2d-dm1-r4-c$c "$V skeleton_moves.py --design data/r4-dff-20261029/r4fr3dff-c$c/result.json --out $O/r4-c$c.jsonl")
  echo "r4 c$c $id" | tee -a $F/$O/submitted.txt
done
while read c t o; do
  id=$(sub l2d-dm1-r3-c$c "$V skeleton_moves.py --designs-jsonl data/designs_r3.jsonl --topology-seed $t --out $O/r3-c$c.jsonl")
  echo "r3 c$c $t $id" | tee -a $F/$O/submitted.txt
done < $F/r3cases.txt
