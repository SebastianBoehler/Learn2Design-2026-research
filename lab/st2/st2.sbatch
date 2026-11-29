#!/bin/bash
# ST2 check (docs/research/2026-11-29-st2-check.md) on Leonardo: up to four sweep.py targets per node, one A100 and
# 8 CPUs each (GS1's layout). Usage: sbatch [--time=..] [--ntasks=N --gres=gpu:N --mem=$((60*N))G] st2.sbatch JOBS OUT
#   JOBS lines: "case topology_seed [sweep args...]"
# Smoke: sbatch --qos=boost_qos_dbg --time=00:30:00 --ntasks=1 --gres=gpu:1 --mem=60G st2.sbatch smoke.txt runs/st2/smoke
#SBATCH --job-name=l2d-st2
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=01:30:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/st2/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
S=$L/src/st2
O=$L/$2
mkdir -p $O
cd $L/src/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID"; nvidia-smi -L;
  python -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__)" 2>&1;
  sha256sum $S/*.py s2ft_base.py kl_sweep.py init_sweep.py pf_sweep.py pf0_power_census.py nc_sweep.py \
    skeleton_moves.py assets/lib-v5.json; } > $O/probe-$SLURM_JOB_ID.txt
while read -r case t rest; do
  [ -z "$case" ] && continue
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$O/$case.err \
    python $S/sweep.py --topology-seed $t --case $case --out $O/$case.json $rest &
done < $1
wait
