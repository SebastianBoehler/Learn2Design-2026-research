#!/bin/bash
# HX4 campaign (docs/research/2026-11-28-hx4-protocol.md; copy of lab/hx3/hx3.sbatch with its own name and dirs): one solo run per A100, any number of nodes (4 GPUs each).
# Usage: sbatch --nodes=N --ntasks=4N [--qos=boost_qos_dbg --time=00:30:00] hx3.sbatch PLAN OUT_DIR
#   PLAN lines: name kill_s script args...   (script relative to $L/src/fused2 or absolute; @H@ = hx3 dir, @O@ = OUT_DIR)
#SBATCH --job-name=l2d-hx4
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --ntasks-per-node=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=460G
#SBATCH --time=00:30:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/hx4/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
H=$L/src/hx4
O=$2
mkdir -p $O
cp $1 $O/plan.txt
cd $L/src/fused2
srun --ntasks-per-node=1 --ntasks=$SLURM_NNODES bash -c 'echo "$(hostname) $(nvidia-smi -L | wc -l) GPUs"' > $O/nodes.txt || true
while read -r name kill script rest; do
  [ -z "$name" ] && continue
  rest=${rest//@H@/$H}; rest=${rest//@O@/$O}; script=${script//@H@/$H}
  # shellcheck disable=SC2086  # rest is a plain word list (no spaces inside arguments)
  srun --exclusive --nodes=1 --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=110G --input=none \
    --output=$O/$name.err timeout --signal=KILL $kill python $script $rest &
  sleep 0.5
done < $1
wait
