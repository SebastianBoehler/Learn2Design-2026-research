#!/bin/bash
# FL1 fidelity check (lab/fl1/fidelity.py): one topology per GPU, debug QOS. Not a scored run.
# Usage: sbatch fid.sbatch OUT_DIR SEED...
#SBATCH --job-name=l2d-fl1-fid
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=boost_qos_dbg
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=00:25:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/fl1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
O=$1; shift
mkdir -p $O
cd $L/src/fused2
nvidia-smi -L
for T in "$@"; do
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$O/fid-$T.err \
    python $L/src/fl1/fidelity.py run --rows $L/src/fl1/fid/rows-$T.json --out $O/fid-$T.json &
done
wait
