#!/usr/bin/env bash
#SBATCH --job-name=r3d-x16-mal5x-1421832150-20261010-89dff380
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=r3d-x16-mal5x-1421832150-20261010-89dff380
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --time=08:45:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x16-20261009/tasks/x16-mal5x-1421832150-20261010/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x16-20261009/tasks/x16-mal5x-1421832150-20261010/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x16-20261009/tasks/x16-mal5x-1421832150-20261010
set -euo pipefail
umask 077
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x16-20261009/repo
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
exec /mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python -m lab.submission_clean.arm --package /mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x16-20261009/mal5x --topology-seed 1421832150 --optimizer-seed 20261010 --seconds 28800 --out /mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x16-20261009/tasks/x16-mal5x-1421832150-20261010/result.json
