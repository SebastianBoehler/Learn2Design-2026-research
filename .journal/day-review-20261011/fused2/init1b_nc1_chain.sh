#!/bin/bash
# INIT1b + NC1 on Galvani (Oct 31; predeclared in fable-log Oct 31). NOT SUBMITTED until the human approves each stage.
#   bash init1b_nc1_chain.sh diag    D0: 2 instrumented 1 h S2fTX runs on overrun topologies (r4 c2 silent, r4 c4 fork)
#   bash init1b_nc1_chain.sh rerun   INIT1b: the 20 overrun 4 h runs (existing oracle libs), 6 h limit, unbuffered + dumps
#   bash init1b_nc1_chain.sh ctl3    INIT1b-C: fresh lib-v4 S2fT-selection controls on all 10 R3 topologies x 2 seeds
#   bash init1b_nc1_chain.sh nc1     NC1: rule-built starts (uniform / skeleton / power) on the 20 targets
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
F=$R/fused2; PP=$R/differometor-fast/src:$F
O=runs-init1b; N=runs-nc1; LIBS=runs-init1/libs; LIB=assets/lib-v4.json
mkdir -m 700 -p $F/$O $F/$N
GPU="(while true; do nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used --format=csv,noheader; sleep 60; done) > $F/$O/gpu-\$SLURM_JOB_ID.log 2>&1 &"
sub() {  # sub NAME TIME OUTDIR CMD
  sbatch --parsable --account=gehler --partition=a100-galvani --qos=normal --nodes=1 --ntasks=1 --gres=gpu:1 \
    --cpus-per-task=2 --mem=32G --exclude=galvani-cn207,galvani-cn213,galvani-cn232 --time="$2" \
    --job-name="$1" --output=$F/$3/%x-%j.out \
    --export=ALL,XLA_PYTHON_CLIENT_PREALLOCATE=false,PYTHONPATH=$PP,PYTHONUNBUFFERED=1 \
    --wrap="cd $F && $4"
}
X="$V diag_run.py --k-steps 32 --commit-rows 4 --eval-equivalent"
case "${1:-}" in
diag)
  while read c t o; do
    [ "$c" = 2 ] || [ "$c" = 4 ] || continue
    echo "d0 r4 c$c $(sub l2d-d0-r4-c$c 01:30:00 $O "$GPU $X --budget 3600 --topology-seed $t --optimizer-seed $o --out $O/d0-r4-c$c --library $LIB")"
  done < $F/r4cases.txt | tee -a $F/$O/submitted.txt ;;
rerun)
  while read c t o; do
    case " 2 3 4 5 7 10 " in *" $c "*) ;; *) continue ;; esac
    echo "r4 c$c orc $(sub l2d-orb-r4-c$c 06:00:00 $O "$GPU $X --budget 14400 --topology-seed $t --optimizer-seed $o --out $O/orc-r4-c$c --library $LIBS/orc-r4-c$c.json")" \
      "ctl $(sub l2d-ctb-r4-c$c 06:00:00 $O "$GPU $X --budget 14400 --topology-seed $t --optimizer-seed $o --out $O/ctl-r4-c$c --library $LIB")"
  done < $F/r4cases.txt | tee -a $F/$O/submitted.txt
  while read c t o; do
    case " 1 3 8 9 " in *" $c "*) ;; *) continue ;; esac
    for s in 2026101701 2026101702; do
      echo "r3 c$c $s orc $(sub l2d-orb-r3-c$c-$s 06:00:00 $O "$GPU $X --budget 14400 --topology-seed $t --optimizer-seed $s --out $O/orc-r3-c$c-$s --library $LIBS/orc-r3-c$c-$s.json")"
    done
  done < $F/r3cases.txt | tee -a $F/$O/submitted.txt ;;
ctl3)
  while read c t o; do
    for s in 2026101701 2026101702; do
      echo "r3 c$c $s ctl $(sub l2d-ctb-r3-c$c-$s 06:00:00 $O "$GPU $X --budget 14400 --topology-seed $t --optimizer-seed $s --out $O/ctl-r3-c$c-$s --library $LIB")"
    done
  done < $F/r3cases.txt | tee -a $F/$O/submitted.txt ;;
nc1)
  for r in r4 r3; do
    while read c t o; do
      echo "$r c$c $t $(sub l2d-nc1-$r-c$c 03:00:00 $N "$V nc_sweep.py --topology-seed $t --out $N/$r-c$c.json")"
    done < $F/${r}cases.txt
  done | tee -a $F/$N/submitted.txt ;;
*) echo "usage: $0 diag|rerun|ctl3|nc1" >&2; exit 2 ;;
esac
