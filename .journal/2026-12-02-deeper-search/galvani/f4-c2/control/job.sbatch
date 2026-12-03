#!/bin/bash
#SBATCH --job-name=deeper-20261202-galvani-f4-c2
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-galvani-f4-c2
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/f4-c2/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/f4-c2/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/f4-c2
set -euo pipefail
umask 077
cd /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/f4-c2
printf '%s  %s
' 6df9d556e6dc96527ccbf5338ebfda638c0905f2d36488dc185eb4c53fe70100 SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export DEEPER_SOURCE_SHA=6df9d556e6dc96527ccbf5338ebfda638c0905f2d36488dc185eb4c53fe70100 DEEPER_ENV_SHA=1e56ca9a2e0120c1a8910100256b5799fd3ca440d35a89cf7048ab2dd23b28ca
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/microscope-validation-20261202/controller:/mnt/lustre/work/gehler/gfh527/learn2design/sb/lab/dff/src:/mnt/lustre/work/gehler/gfh527/learn2design/sb/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
cd /mnt/lustre/work/gehler/gfh527/learn2design/sb/lab/fused2
exec /mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g/venv-cu12/bin/python /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/f4-c2/worker.py f4-c2 /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/f4-c2 A100
