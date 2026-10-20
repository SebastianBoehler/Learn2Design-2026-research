#!/bin/bash
# dense_sweep.sh: band sweep (arm A, S2fTX + library v1, 2 h, seed 2026102001) on the 7 GraviTune bands (5 R3 topologies, c1-c5, after the Oct 20 queue trim) that are verified
# only for the dense fallback (kind=dense). Submitted from a Slurm job once the queue has room.
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb; V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2; PP=$R/differometor-fast-bands/src:$F; EX=galvani-cn201,galvani-cn207,galvani-cn213,galvani-cn232; n=0
for band in cosmology continuous_1 4_8 5_10 5_29 5_1379 6_1000; do while read c t o; do
  sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 --gres=gpu:1 --cpus-per-task=2 \
    --mem=32G --exclude=$EX --time=02:50:00 --job-name=l2d-t2A-$band-c$c --output=$F/runs/%x-%j.out \
    --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP \
    --wrap="cd $F && $V fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --kind dense --topology-seed $t --optimizer-seed 2026102001 --budget 7200 --out runs/t2A-$band-c$c --band $band" >/dev/null && n=$((n+1))
done < <(head -5 $F/r3cases.txt); done; echo "dense sweep submitted $n"
