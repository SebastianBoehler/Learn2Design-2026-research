#!/bin/bash
# GM1 offline start check on Leonardo (lab/gm1/gm_sweep.py, all arms of one target per GPU, up to four per node).
# Usage: sbatch [--ntasks=N --gres=gpu:N --mem=$((60*N))G] gm1.sbatch JOBS_FILE
#   JOBS_FILE lines: "name topology_seed starts_npz out_json [extra gm_sweep args]"
#SBATCH --job-name=l2d-gm1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=10:00:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/gm1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$L/src/differometor-fast/src:$L/src/gm1/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
S=$L/src/gm1 R=$L/runs/gm1
mkdir -p $R/logs
cd $S/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID"; nvidia-smi -L;
  sha256sum gm_sweep.py init_sweep.py skeleton_moves.py s2ft_base.py $S/starts/*/*.npz;
  find $L/src/differometor-fast/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > $R/logs/probe-$SLURM_JOB_ID.txt
while read -r name seed starts out rest; do
  [ -z "$name" ] && continue
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$R/logs/$name.err \
    python gm_sweep.py --topology-seed $seed --starts $starts --out $out $rest &
done < $1
wait
