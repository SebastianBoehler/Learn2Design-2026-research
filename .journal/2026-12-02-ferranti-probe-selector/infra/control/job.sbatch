#!/usr/bin/env bash
#SBATCH --job-name=ferranti-probe-20261202-smoke
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --comment=ferranti-probe-20261202-smoke
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:05:00
#SBATCH --output=/weka/gehler/gfh527/learn2design/probe-selector-20261202/smoke/logs/%j.out
#SBATCH --error=/weka/gehler/gfh527/learn2design/probe-selector-20261202/smoke/logs/%j.err
#SBATCH --chdir=/weka/gehler/gfh527/learn2design/probe-selector-20261202/smoke
set -euo pipefail
umask 077
export PYTHONPATH=/weka/gehler/gfh527/learn2design/probe-selector-20261202/controller
exec /weka/gehler/gfh527/learn2design/probe-selector-20261202/controller/python-with-work -m lab.campaigns.mlcloud_smoke_payload --result /weka/gehler/gfh527/learn2design/probe-selector-20261202/smoke/result.json --task-id ferranti-probe-20261202-smoke --experiment INFRA-SMOKE-001
