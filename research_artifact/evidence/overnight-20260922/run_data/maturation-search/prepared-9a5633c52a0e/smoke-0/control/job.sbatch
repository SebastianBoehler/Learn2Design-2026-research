#!/usr/bin/env bash
#SBATCH --job-name=landscape-search-20260922-124953-9a5633c5-smoke-0
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --comment=landscape-search-20260922-124953-9a5633c5-smoke-0
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:05:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/smoke-0/logs/%j.out
#SBATCH --error=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/smoke-0/logs/%j.err
#SBATCH --chdir=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/smoke-0
#SBATCH --kill-on-invalid-dep=yes
#SBATCH --dependency=afterok:2906320
set -euo pipefail
umask 077
export PYTHONPATH=/mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/repo
exec /usr/bin/python3 -m lab.campaigns.mlcloud_smoke_payload --result /mnt/lustre/work/gehler/gfh527/learn2design/landscape-search-20260922-124953-9a5633c5/smoke-0/result.json --task-id landscape-search-20260922-124953-9a5633c5-smoke-0 --experiment INFRA-SMOKE-001
