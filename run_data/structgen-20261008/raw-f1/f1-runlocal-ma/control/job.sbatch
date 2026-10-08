#!/usr/bin/env bash
#SBATCH --job-name=r3d-f1-runlocal-ma-4eea5787
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=r3d-f1-runlocal-ma-4eea5787
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --time=05:00:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-f1-20261008/tasks/f1-runlocal-ma/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-f1-20261008/tasks/f1-runlocal-ma/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-f1-20261008/tasks/f1-runlocal-ma
set -euo pipefail
umask 077
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-f1-20261008/repo
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
exec /mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python -m lab.submission_clean.runlocal --validator /mnt/lustre/work/gehler/gfh527/learn2design/r3diag-f1-20261008/tools/validate_submission.py --zip /mnt/lustre/work/gehler/gfh527/learn2design/r3diag-f1-20261008/ma.zip --seconds 14400 --out /mnt/lustre/work/gehler/gfh527/learn2design/r3diag-f1-20261008/tasks/f1-runlocal-ma/result.json
