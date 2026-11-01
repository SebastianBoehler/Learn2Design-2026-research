#!/bin/bash
# Q5: replicate 16 completed Galvani INIT1 four-hour S2fTX runs on Leonardo with the same code, library and seeds
# (ctl-r4 c1/c6/c8/c9 with lib-v4; orc-r3 c2/c4/c5/c6/c7/c10 x seeds 2026101701/02 with their oracle libraries).
# Four runs per node, 8 CPUs each (layout from Q4). Usage: sbatch q5_replicate.sbatch G  (G = 0..3, lines 4G+1..4G+4
# of q5_cases.txt). Readout: q5_readout.py.
#SBATCH --job-name=l2d-q5
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=05:00:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/q5/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
cd $L/src/fused2
sed -n "$((4 * $1 + 1)),$((4 * $1 + 4))p" leonardo/q5_cases.txt | while read name t o lib; do
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --output=$L/runs/q5/$name-$SLURM_JOB_ID.out \
    python fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget 14400 --topology-seed $t \
      --optimizer-seed $o --out $L/runs/q5/$name --library $lib &
done
wait
