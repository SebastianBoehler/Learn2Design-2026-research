#!/bin/bash
# DL1 on Galvani (docs/research/2026-11-28-dl1-protocol.md, addendum): one rep2-long evaluation, one A100. Copy of
# lab/hx1/galvani/job.sbatch (hx1 mode only) with root sb/dl1 and --library $DL1_LIB (assets/lib-v4.json or lib-v5.json).
# Submitted only through submit.sh (held, nonce in --comment, ledger, verified, released). Env from submit.sh:
#   HX1_MODE (hx1), HX1_NAME, HX1_SEED, HX1_CAND, HX1_BUDGET, HX1_OUT, DL1_LIB
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/dl1/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb
H=$R/dl1/src
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$R/differometor-fast/src:$R/dl1/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$HX1_OUT"
cd $R/dl1/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-}";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  sha256sum $H/evaluator.py $H/context.py $H/sandbox.py $H/train-v1.json "$H/$HX1_CAND" s2ft_base.py skeleton_moves.py kl_sweep.py "$DL1_LIB";
  find $R/differometor-fast/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$HX1_OUT/$HX1_NAME.probe.txt"
B=${HX1_BUDGET%.*}
[ "$HX1_MODE" = hx1 ] || { echo "DL1 runs hx1 mode only" >&2; exit 2; }
timeout --signal=KILL $((B + 840)) $V $H/evaluator.py --candidate "$H/$HX1_CAND" --topology-seed "$HX1_SEED" \
  --budget-s "$HX1_BUDGET" --train $H/train-v1.json --require-gpu --library "$DL1_LIB" --out "$HX1_OUT/$HX1_NAME.json" \
  2> "$HX1_OUT/$HX1_NAME.err"
