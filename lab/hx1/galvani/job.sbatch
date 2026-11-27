#!/bin/bash
# HX1 follow-up on Galvani (docs/research/2026-11-27-hx1-followup-protocol.md): one evaluation, one A100.
# Submitted only through submit.sh (held, nonce in --comment, ledger, verified, released). Env from submit.sh:
#   HX1_MODE (hx1 | s2ftx), HX1_NAME, HX1_SEED, HX1_OSEED, HX1_CAND, HX1_BUDGET, HX1_OUT
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx1r2/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
H=$R/hx1r2/src
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$R/differometor-fast/src:$R/hx1r2/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$HX1_OUT"
cd $R/hx1r2/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-}";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader; } > "$HX1_OUT/$HX1_NAME.probe.txt"
B=${HX1_BUDGET%.*}
if [ "$HX1_MODE" = hx1 ]; then
  timeout --signal=KILL $((B + 840)) $V $H/evaluator.py --candidate "$H/$HX1_CAND" --topology-seed "$HX1_SEED" \
    --budget-s "$HX1_BUDGET" --train $H/train-v1.json --require-gpu --out "$HX1_OUT/$HX1_NAME.json" \
    2> "$HX1_OUT/$HX1_NAME.err"
else
  # Warmup watchdog: a run whose fused-kernel warmup has not finished after 25 min is the Galvani compile hang
  # (D0, Oct 31; 5 of 10 fresh ctl runs on Nov 27); stop it then instead of at the time limit.
  ( sleep 1500; grep -q "warmup done" "$HX1_OUT/$HX1_NAME.err" 2>/dev/null \
      || { echo "HX1 WATCHDOG: no warmup after 1500 s" >> "$HX1_OUT/$HX1_NAME.err"; pkill -KILL -f "out $HX1_OUT/$HX1_NAME " ; } ) &
  timeout --signal=KILL $((B + 1800)) $V fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget "$B" \
    --topology-seed "$HX1_SEED" --optimizer-seed "$HX1_OSEED" --out "$HX1_OUT/$HX1_NAME" \
    --library assets/lib-v4.json > "$HX1_OUT/$HX1_NAME.err" 2>&1
fi
