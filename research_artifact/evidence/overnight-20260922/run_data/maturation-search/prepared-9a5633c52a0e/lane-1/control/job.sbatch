#!/usr/bin/env bash
#SBATCH --job-name=landscape-search-20260922-124953-9a5633c5-lane-1
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=landscape-search-20260922-124953-9a5633c5-lane-1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:35:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/lane-1/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/lane-1/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/lane-1
#SBATCH --kill-on-invalid-dep=yes
#SBATCH --dependency=afterok:2906446
set -euo pipefail
umask 077
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/repo
export JAX_ENABLE_X64=1
export PYTHONHASHSEED=0
export JAX_ENABLE_COMPILATION_CACHE=false
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4
export MPLCONFIGDIR=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/lane-1/mpl-cache
exec /mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python -m lab.maturation_search.coordinator --root /mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5 --index 1
