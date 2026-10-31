#!/bin/bash
# Q4: four instrumented 1 h S2fTX runs side by side on one BOOSTER node (4 x A100, 8 CPUs each), Round 4 c1, c2, c4,
# c7 with official seeds. c2 hung in fused-kernel warmup on Galvani with 2 CPUs (D0); here it gets 8.
#SBATCH --job-name=l2d-q4
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=01:40:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/q4/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
cd $L/src/fused2
for c in 1 2 4 7; do
  read t o < <(awk -v c=$c '$1==c {print $2, $3}' r4cases.txt)
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G \
    --output=$L/runs/q4/r4-c$c-$SLURM_JOB_ID.out \
    python diag_run.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget 3600 --topology-seed $t \
      --optimizer-seed $o --out $L/runs/q4/r4-c$c-$SLURM_JOB_ID --library assets/lib-v4.json &
done
wait
