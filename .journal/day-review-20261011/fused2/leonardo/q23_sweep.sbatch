#!/bin/bash
# Q2/Q3: rerun INIT1 stage A (init_sweep.py sweep) for one target on Leonardo; compare every donor's merit curve and
# the phase timings with the Galvani sweep.json (q23_compare.py). Usage: sbatch q23_sweep.sbatch r4 1
#SBATCH --job-name=l2d-q23
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --time=01:30:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/q23/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
cd $L/src/fused2
t=$(awk -v c="$2" '$1==c {print $2}' ${1}cases.txt)
python init_sweep.py sweep --topology-seed $t --library assets/lib-v4.json --out $L/runs/q23/isw-$1-c$2-$SLURM_JOB_ID.json
