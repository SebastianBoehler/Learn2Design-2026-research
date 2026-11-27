#!/bin/bash
# HX3 cache-key probe: one GPU on each of two nodes, prints cache-key component hashes (see keyprobe.py).
#SBATCH --job-name=l2d-hx3key
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=boost_qos_dbg
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --time=00:08:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/hx3/slurm/%x-%j.out
set -euo pipefail
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false
mkdir -p $L/runs/hx3/keyprobe
srun --ntasks=2 --ntasks-per-node=1 bash -c 'python '$L'/src/hx3/probes/keyprobe.py /tmp/hx3key-$SLURM_JOB_ID-$SLURM_PROCID '$L'/runs/hx3/keyprobe 2>&1 | sed "s/^/[$SLURM_PROCID] /"'
