#!/bin/bash
# FL1 (docs/research/2026-11-28-fl1-protocol.md): lab/dl1/dl1.sbatch with its own job name and output directory
# (= lab/hx1/hx1.sbatch plus --library $3 relative to $L/src/fused2 and a probe of the executed source hashes).
# Usage: sbatch [--qos=boost_qos_dbg --time=00:20:00] dl1.sbatch JOBS_FILE OUT_DIR LIBRARY
#   JOBS_FILE lines: name topology_seed candidate_path budget_s   (paths relative to $L/src/hx1)
#SBATCH --job-name=l2d-fl1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=00:40:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/fl1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
H=$L/src/hx1
O=$2
LIB=$3
mkdir -p $O
cd $L/src/fused2
nvidia-smi -L
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID"; sha256sum $H/evaluator.py $H/context.py $H/sandbox.py $H/train-v1.json \
    s2ft_base.py skeleton_moves.py kl_sweep.py $LIB assets/lib-v4.json;
  find $L/src/differometor-fast/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > $O/probe-$SLURM_JOB_ID.txt
while read name seed cand bud; do
  [ -z "$name" ] && continue
  sha256sum $H/$cand >> $O/probe-$SLURM_JOB_ID.txt
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$O/$name.err \
    timeout --signal=KILL $(( ${bud%.*} + 600 + 240 )) \
    python $H/evaluator.py --candidate $H/$cand --topology-seed $seed --budget-s $bud --train $H/train-v1.json \
      --require-gpu --library $LIB --out $O/$name.json &
done < $1
wait
