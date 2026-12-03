#!/usr/bin/env bash
#SBATCH --job-name=deeper-20261203-galvani-interp-smoke
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261203-galvani-interp-smoke
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:05:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/interp-smoke/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/interp-smoke/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202/interp-smoke
set -euo pipefail
umask 077
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/microscope-validation-20261202/controller
exec /mnt/lustre/work/gehler/gfh527/microscope-validation-20261202/controller/python-with-work -m lab.campaigns.mlcloud_smoke_payload --result /mnt/lustre/work/gehler/gfh527/deeper-search-20261202/interp-smoke/result.json --task-id deeper-20261203-galvani-interp-smoke --experiment INFRA-SMOKE-001
