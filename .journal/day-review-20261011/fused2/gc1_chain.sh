#!/bin/bash
# GC1 on Galvani (Oct 31; predeclared in fable-log). NOT SUBMITTED until the human approves.
#   bash gc1_chain.sh gc1    20 jobs: relax / grayplain / gray / grayrelax on the INIT1/NC1 targets, ~2.7 h each
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2; PP=$R/differometor-fast/src:$F
G=runs-gc1
mkdir -m 700 -p $F/$G
case "${1:-}" in
gc1)
  for r in r4 r3; do
    while read c t o; do
      echo "$r c$c $t $(sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 \
        --gres=gpu:1 --cpus-per-task=2 --mem=32G --exclude=galvani-cn207,galvani-cn213,galvani-cn232 --time=04:00:00 \
        --job-name=l2d-gc1-$r-c$c --output=$F/$G/%x-%j.out \
        --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP,PYTHONUNBUFFERED=1 \
        --wrap="cd $F && $V gc_sweep.py --topology-seed $t --out $G/$r-c$c.json")"
    done < $F/${r}cases.txt
  done | tee -a $F/$G/submitted.txt ;;
*) echo "usage: $0 gc1" >&2; exit 2 ;;
esac
