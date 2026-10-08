#!/usr/bin/env bash
#SBATCH --job-name=r3d-x8-lmtest-endpoints-all-v1-630e23f6
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=r3d-x8-lmtest-endpoints-all-v1-630e23f6
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x8-20261008/tasks/x8-lmtest-endpoints-all-v1/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x8-20261008/tasks/x8-lmtest-endpoints-all-v1/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x8-20261008/tasks/x8-lmtest-endpoints-all-v1
set -euo pipefail
umask 077
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x8-20261008/repo
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
exec /mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python -m lab.structgen.mutant_test --library /mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x8-20261008/endpoints-all-v1.json --steps 1500 --out /mnt/lustre/work/gehler/gfh527/learn2design/r3diag-x8-20261008/tasks/x8-lmtest-endpoints-all-v1/result.json
