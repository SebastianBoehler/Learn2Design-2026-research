#!/bin/bash
# CT1 on Galvani (docs/research/2026-11-27-ct1-protocol.md): one four-hour run, one A100, 8 CPUs, then launch the
# lane's next queued run (next.sh). Submitted only through submit.sh. Env: CT1_NAME, CT1_T, CT1_O, CT1_OUT, CT1_QDIR,
# CT1_FLAGS (runner flags incl. --budget).
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/ct1/slurm/%x-%j.out
set -euo pipefail
umask 077
S=/mnt/lustre/work/gehler/gfh527/learn2design/sb
R=$S/ct1
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1 PYTHONPATH=$S/differometor-fast/src:$R/fused2
export CT1_HX1_DIR=$R/src/hx1
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$CT1_OUT"
cd $R/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-}";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  sha256sum $R/src/*.py $R/src/hx1/context.py $R/src/frozen/*.py $R/fused2/s2ftx.py $R/fused2/s2ft_base.py \
    $R/fused2/fused_runner.py $R/fused2/assets/lib-v4.json; } > "$CT1_OUT/$CT1_NAME.probe.txt"
FLAGS=${CT1_FLAGS//frozen\//$R\/src\/frozen\/}
B=$(sed -E 's/.*--budget ([0-9]+).*/\1/' <<<"$FLAGS")
set +e
# Galvani spends up to ~21 min outside the budget (engine build, compile); SIGABRT first so faulthandler dumps stacks.
timeout --signal=ABRT --kill-after=60 $((B + ${CT1_GRACE_S:-2700})) $V $R/src/runner.py --topology-seed "$CT1_T" --optimizer-seed "$CT1_O" \
  --out "$CT1_OUT/$CT1_NAME" $FLAGS > "$CT1_OUT/$CT1_NAME.err" 2>&1
echo "exit $?" >> "$CT1_OUT/$CT1_NAME.err"
set -e
bash $R/src/next.sh "$CT1_QDIR" || echo "next.sh failed" >> "$CT1_OUT/$CT1_NAME.err"
