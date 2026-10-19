#!/bin/bash
# Donor-factory chain on Galvani (Oct 18; predeclared in fable-log 10:45). Submits A1, E1, factory 1 -> v3 -> E3 + factory 2
# -> v4 -> E4 with Slurm dependencies. Run from the login node:  bash donor_chain.sh
set -euo pipefail
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2
PP=$R/differometor-fast/src:$F
sub() {  # sub NAME TIME NICE DEP CMD
  local dep=(); [ -n "$4" ] && dep=(--dependency="$4")
  sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 --gres=gpu:1 \
    --cpus-per-task=2 --mem=32G --exclude=galvani-cn207,galvani-cn213,galvani-cn232 --time="$2" --nice="$3" "${dep[@]}" \
    --job-name="$1" --output=$F/runs/%x-%j.out --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP \
    --wrap="cd $F && $5"
}
X="$V fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent"
mkdir -p $F/runs
# A1: audition check, v1 vs v2
while read c t o; do for lib in v1 v2; do
  L=""; [ $lib = v2 ] && L="--library assets/lib-v2.json"
  sub l2d-a1-c$c-$lib 00:40:00 0 "" "$X --topology-seed $t --optimizer-seed $o --budget 600 --out runs/a1-c$c-$lib $L" >/dev/null
done; done < $F/r3cases.txt
# factory round 1 (library v1)
F1=$(while read t; do sub l2d-fac1-$t 02:50:00 0 "" "$X --topology-seed $t --optimizer-seed 2026101811 --budget 7200 --out runs/fac1-$t"; done < $F/factory_topos.txt | paste -sd:)
B3=$(sub l2d-lib-v3 00:45:00 0 "afterany:$F1" "$V build_library.py --base assets/endpoint_library.json --designs 'runs/fac1-*/result.json' --out assets/lib-v3.json --max-loss 0.0")
# E1: R3 with v2
for o in 2026101701 2026101702; do while read c t oo; do
  sub l2d-e1-c$c-$o 04:50:00 50 "" "$X --topology-seed $t --optimizer-seed $o --budget 14400 --out runs/e1-c$c-$o --library assets/lib-v2.json" >/dev/null
done < $F/r3cases.txt; done
# E3 + factory round 2 after v3
for o in 2026101701 2026101702; do while read c t oo; do
  sub l2d-e3-c$c-$o 04:50:00 0 "afterok:$B3" "$X --topology-seed $t --optimizer-seed $o --budget 14400 --out runs/e3-c$c-$o --library assets/lib-v3.json" >/dev/null
done < $F/r3cases.txt; done
F2=$(while read t; do sub l2d-fac2-$t 02:50:00 0 "afterok:$B3" "$X --topology-seed $t --optimizer-seed 2026101812 --budget 7200 --out runs/fac2-$t --library assets/lib-v3.json"; done < $F/factory_topos.txt | paste -sd:)
B4=$(sub l2d-lib-v4 00:45:00 0 "afterany:$F2" "$V build_library.py --base assets/lib-v3.json --designs 'runs/fac2-*/result.json' --out assets/lib-v4.json --max-loss 0.0")
for o in 2026101701 2026101702; do while read c t oo; do
  sub l2d-e4-c$c-$o 04:50:00 0 "afterok:$B4" "$X --topology-seed $t --optimizer-seed $o --budget 14400 --out runs/e4-c$c-$o --library assets/lib-v4.json" >/dev/null
done < $F/r3cases.txt; done
echo "v3 build $B3, v4 build $B4"
squeue -u $USER -h -o "%j" | sed -E 's/-c?[0-9]+(-[a-z0-9]+)?$//' | sort | uniq -c
