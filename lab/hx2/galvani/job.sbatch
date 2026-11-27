#!/bin/bash
# HX2 on Galvani (docs/research/2026-11-27-hx2-protocol.md): one evaluation, one A100.
# Submitted only through submit.sh (held, nonce in --comment, ledger, verified, released). Env from submit.sh:
#   HX1_MODE (hx1 = HX2 evaluator | s2ftx), HX1_NAME, HX1_SEED, HX1_OSEED, HX1_CAND, HX1_BUDGET, HX1_OUT
#   HX1_OSEED: S2fTX optimizer seed (s2ftx) or the re-run seed, - for none (hx1)
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx2/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
H=$R/hx2/src
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$R/differometor-fast/src:$R/hx2/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$HX1_OUT"
cd $R/hx2/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-}";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader; } > "$HX1_OUT/$HX1_NAME.probe.txt"
B=${HX1_BUDGET%.*}
if [ "$HX1_MODE" = hx1 ]; then
  OS=""; [ "$HX1_OSEED" != "-" ] && OS="--opt-seed $HX1_OSEED"
  timeout --signal=KILL $((B + 840)) $V $H/evaluator.py --candidate "$H/$HX1_CAND" $OS --topology-seed "$HX1_SEED" \
    --budget-s "$HX1_BUDGET" --train $H/train-v1.json --require-gpu --out "$HX1_OUT/$HX1_NAME.json" \
    2> "$HX1_OUT/$HX1_NAME.err"
else
  timeout --signal=KILL $((B + 900)) $V fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget "$B" \
    --topology-seed "$HX1_SEED" --optimizer-seed "$HX1_OSEED" --out "$HX1_OUT/$HX1_NAME" \
    --library assets/lib-v4.json > "$HX1_OUT/$HX1_NAME.err" 2>&1
fi
