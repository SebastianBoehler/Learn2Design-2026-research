#!/bin/bash
#SBATCH --job-name=deeper-20261202-galvani-routes-c8
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-galvani-routes-c8
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=00:50:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/routes-c8/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/routes-c8/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/routes-c8
set -euo pipefail
umask 077
cd /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/routes-c8
printf '%s  %s\n' b83b67dac1a05da609dfcfb4537d3afabf650f2fb31612d0026230537f3f4c18 SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export ROUTE_SOURCE_SHA=b83b67dac1a05da609dfcfb4537d3afabf650f2fb31612d0026230537f3f4c18
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/microscope-validation-20261202/controller:/mnt/lustre/work/gehler/gfh527/learn2design/sb/lab/dff/src:/mnt/lustre/work/gehler/gfh527/learn2design/sb/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
export XLA_FLAGS=--xla_gpu_deterministic_ops=true
unset JAX_COMPILATION_CACHE_DIR
cd /mnt/lustre/work/gehler/gfh527/learn2design/sb/lab/fused2
exec /mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g/venv-cu12/bin/python /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/routes-c8/run_routes.py /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/routes-c8/c8.json /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/routes-c8 A100
