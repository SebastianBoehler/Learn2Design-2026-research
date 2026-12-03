#!/bin/bash
#SBATCH --job-name=probe-20261202-f4-c2
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --comment=probe-20261202-f4-c2
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=/weka/gehler/gfh527/learn2design/probe-selector-20261202/f4-c2/logs/%j.out
#SBATCH --error=/weka/gehler/gfh527/learn2design/probe-selector-20261202/f4-c2/logs/%j.err
#SBATCH --chdir=/weka/gehler/gfh527/learn2design/probe-selector-20261202/f4-c2
set -euo pipefail
umask 077
cd /weka/gehler/gfh527/learn2design/probe-selector-20261202/payload
sha256sum -c SHA256SUMS
sha256sum -c remote-dependencies.sha256
export DIFO_SOURCE_SHA=f11f1412b9512f27333c38455b5863fcbf2e998fc70b81cf720fcdd22c3616f5
export DIFO_ENV_SHA=$(sha256sum remote-dependencies.sha256 | cut -d' ' -f1)
export PYTHONPATH=/weka/gehler/gfh527/learn2design/probe-selector-20261202/controller:/weka/gehler/gfh527/learn2design/lab/dff/src:/weka/gehler/gfh527/learn2design/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
cd /weka/gehler/gfh527/learn2design/lab/fused2
exec /weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python /weka/gehler/gfh527/learn2design/probe-selector-20261202/payload/worker.py f4-c2 /weka/gehler/gfh527/learn2design/probe-selector-20261202/f4-c2
