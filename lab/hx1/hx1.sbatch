#!/bin/bash
# HX1 (Nov 26, docs/research/2026-11-26-hx1-protocol.md): evaluate up to four candidates per node, one A100 each.
# Usage: sbatch [--qos=boost_qos_dbg --time=00:30:00] hx1.sbatch JOBS_FILE OUT_DIR
#   JOBS_FILE lines: name topology_seed candidate_path budget_s   (paths relative to $L/src/hx1)
#SBATCH --job-name=l2d-hx1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=00:45:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/hx1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
H=$L/src/hx1
O=$2
mkdir -p $O
cd $L/src/fused2
nvidia-smi -L
while read name seed cand bud; do
  [ -z "$name" ] && continue
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$O/$name.err \
    timeout --signal=KILL $(( ${bud%.*} + 600 + 240 )) \
    python $H/evaluator.py --candidate $H/$cand --topology-seed $seed --budget-s $bud --train $H/train-v1.json \
      --require-gpu --out $O/$name.json &
done < $1
wait
