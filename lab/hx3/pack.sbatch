#!/bin/bash
# HX3 checks / packed screens on Leonardo: one node, four A100s, one Slurm step per GPU (8 CPUs, 110 GB), each step
# runs pack_gpu.sh for its GPU (N concurrent evaluator processes per wave).
# Usage: sbatch [--qos=boost_qos_dbg --time=00:30:00] pack.sbatch PLAN OUT_DIR
#SBATCH --job-name=l2d-hx3
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=460G
#SBATCH --time=00:30:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/hx3/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2 H=$L/src/hx3
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
O=$2
mkdir -p $O
cp $1 $O/plan.txt
cd $L/src/fused2
nvidia-smi -L
for g in $(awk '{print $1}' $1 | sort -n | uniq); do
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=110G --input=none --output=$O/step$g.out \
    bash $H/pack_gpu.sh $g $O/plan.txt $O &
done
wait
