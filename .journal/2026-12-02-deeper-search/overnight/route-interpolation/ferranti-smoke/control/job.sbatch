#!/usr/bin/env bash
#SBATCH --job-name=deeper-20261203-ferranti-interp-smoke
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261203-ferranti-interp-smoke
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:05:00
#SBATCH --output=/weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-smoke/logs/%j.out
#SBATCH --error=/weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-smoke/logs/%j.err
#SBATCH --chdir=/weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-smoke
set -euo pipefail
umask 077
export PYTHONPATH=/weka/gehler/gfh527/learn2design/microscope-validation-20261202/controller
exec /weka/gehler/gfh527/learn2design/microscope-validation-20261202/controller/python-with-work -m lab.campaigns.mlcloud_smoke_payload --result /weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-smoke/result.json --task-id deeper-20261203-ferranti-interp-smoke --experiment INFRA-SMOKE-001
