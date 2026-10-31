#!/bin/bash
#SBATCH --job-name=l2d-q1-smoke
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=boost_qos_dbg
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --time=00:15:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/q1/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
cd $L/src/fused2
python $L/leo/q1_smoke.py $L/ref/isw-r4-c1-sweep.json
