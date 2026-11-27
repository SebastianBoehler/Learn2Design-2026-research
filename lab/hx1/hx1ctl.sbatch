#!/bin/bash
# HX1 follow-up control (docs/research/2026-11-27-hx1-followup-protocol.md): S2fTX + lib-v4 with H2H ctl flags at the
# given budget (its own schedule), up to four runs per node, one A100 each.
# Usage: sbatch [--time=..] hx1ctl.sbatch JOBS_FILE OUT_DIR   (lines: name topology_seed optimizer_seed budget_s)
#SBATCH --job-name=l2d-hx1ctl
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=00:55:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/hx1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
O=$2
mkdir -p $O
cd $L/src/fused2
nvidia-smi -L
while read name t o bud; do
  [ -z "$name" ] && continue
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$O/$name.err \
    timeout --signal=KILL $(( ${bud%.*} + 900 )) \
    python fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget $bud --topology-seed $t \
      --optimizer-seed $o --out $O/$name --library assets/lib-v4.json &
done < $1
wait
