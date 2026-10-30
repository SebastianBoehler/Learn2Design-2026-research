#!/bin/bash
# INIT1 chain on Galvani (Oct 30; predeclared in fable-log). Is donor selection the start-quality bottleneck?
# Stage A: init_sweep.py on the 10 Round 4 and 10 Round 3 topologies (lib-v4, every donor 300 steps, best 64 to 1500).
# Stage B (4 h, S2fTX on the fast core, A100):
#   orc-r4-cN   oracle library (16 best sweep donors) on R4, official optimizer seeds   (afterok its sweep)
#   ctl-r4-cN   lib-v4 with S2fT's own selection on R4, official optimizer seeds        (control, no dependency)
#   orc-r3-cN-S oracle library on R3, seeds 2026101701/02; controls are the existing e4 (lib-v4) and s2ftx (v1) runs
# Run from the login node:  bash init_chain.sh
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2
O=runs-init1
PP=$R/differometor-fast/src:$F
LIB=assets/lib-v4.json
mkdir -m 700 -p $F/$O $F/$O/libs
sub() {  # sub NAME TIME NICE DEP CMD
  local dep=(); [ -n "$4" ] && dep=(--dependency="$4")
  sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 --gres=gpu:1 \
    --cpus-per-task=2 --mem=32G --exclude=galvani-cn207,galvani-cn213,galvani-cn232 --time="$2" --nice="$3" "${dep[@]}" \
    --job-name="$1" --output=$F/$O/%x-%j.out --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP \
    --wrap="cd $F && $5"
}
X="$V fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget 14400"
S="$V init_sweep.py"
: > $F/$O/submitted.txt
while read c t o; do  # Round 4: sweep, oracle run, control run
  a=$(sub l2d-isw-r4-c$c 02:30:00 0 "" "$S sweep --topology-seed $t --library $LIB --out $O/isw-r4-c$c/sweep.json")
  b=$(sub l2d-orc-r4-c$c 04:55:00 0 "afterok:$a" "$S oracle --sweep $O/isw-r4-c$c/sweep.json --library $LIB --out $O/libs/orc-r4-c$c.json && $X --topology-seed $t --optimizer-seed $o --out $O/orc-r4-c$c --library $O/libs/orc-r4-c$c.json")
  d=$(sub l2d-ctl-r4-c$c 04:55:00 0 "" "$X --topology-seed $t --optimizer-seed $o --out $O/ctl-r4-c$c --library $LIB")
  echo "r4 c$c $t $o sweep $a oracle $b control $d" | tee -a $F/$O/submitted.txt
done < $F/r4cases.txt
while read c t o; do  # Round 3: sweep, oracle runs on the two seeds of the existing e4/s2ftx controls
  a=$(sub l2d-isw-r3-c$c 02:30:00 0 "" "$S sweep --topology-seed $t --library $LIB --out $O/isw-r3-c$c/sweep.json")
  ids=""
  for s in 2026101701 2026101702; do
    ids="$ids $(sub l2d-orc-r3-c$c-$s 04:55:00 10 "afterok:$a" "$S oracle --sweep $O/isw-r3-c$c/sweep.json --library $LIB --out $O/libs/orc-r3-c$c-$s.json && $X --topology-seed $t --optimizer-seed $s --out $O/orc-r3-c$c-$s --library $O/libs/orc-r3-c$c-$s.json")"
  done
  echo "r3 c$c $t sweep $a oracle$ids" | tee -a $F/$O/submitted.txt
done < $F/r3cases.txt
squeue -u $USER -h -o "%j" | sed -E 's/-c?[0-9]+(-[0-9]+)?$//' | sort | uniq -c
