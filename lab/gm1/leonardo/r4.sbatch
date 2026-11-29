#!/bin/bash
# GM1 Round 4 test (docs/research/2026-11-29-gm1-protocol.md): rep2-long through HX3's evaluator ($L/src/hx3c, read
# only), one run per A100, four per node (one case: two arms x two optimizer seeds).
# Usage: sbatch [--qos=boost_qos_dbg --time=00:30:00] r4.sbatch PLAN OUT_DIR
#   PLAN lines: name kill_s args...   (@H@ = hx3c dir, @O@ = OUT_DIR, @G@ = gm1 source dir)
#SBATCH --job-name=l2d-gm1r4
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=00:55:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/gm1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
H=$L/src/hx3c G=$L/src/gm1 O=$2
mkdir -p $O
cp $1 $O/plan-$SLURM_JOB_ID.txt
cd $L/src/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID"; nvidia-smi -L;
  sha256sum $H/evaluator.py $H/budget.py $H/jaxcache.py $H/blocks.py $H/hx1/*.py $H/train-v1.json \
    $H/cands/final/rep2-long.py s2ft_base.py skeleton_moves.py kl_sweep.py assets/lib-v5.json $G/r4-libs/*.json;
  find $L/src/differometor-fast/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > $O/probe-$SLURM_JOB_ID.txt
while read -r name kill rest; do
  [ -z "$name" ] && continue
  rest=${rest//@H@/$H}; rest=${rest//@O@/$O}; rest=${rest//@G@/$G}
  # shellcheck disable=SC2086
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$O/$name.err \
    timeout --signal=KILL $kill python $H/evaluator.py $rest &
  sleep 0.5
done < $1
wait
