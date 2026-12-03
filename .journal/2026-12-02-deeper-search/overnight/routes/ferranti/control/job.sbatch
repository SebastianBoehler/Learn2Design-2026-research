#!/bin/bash
#SBATCH --job-name=deeper-20261202-ferranti-routes-c9
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-ferranti-routes-c9
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=00:50:00
#SBATCH --output=/weka/gehler/gfh527/learn2design/deeper-search-20261202/routes-c9/logs/%j.out
#SBATCH --error=/weka/gehler/gfh527/learn2design/deeper-search-20261202/routes-c9/logs/%j.err
#SBATCH --chdir=/weka/gehler/gfh527/learn2design/deeper-search-20261202/routes-c9
set -euo pipefail
umask 077
cd /weka/gehler/gfh527/learn2design/deeper-search-20261202/routes-c9
printf '%s  %s\n' 4becad1c391ae4dfb1826742b4bf15d498a8443f3911ebd8a06823bb983c6847 SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export ROUTE_SOURCE_SHA=4becad1c391ae4dfb1826742b4bf15d498a8443f3911ebd8a06823bb983c6847
export PYTHONPATH=/weka/gehler/gfh527/learn2design/microscope-validation-20261202/controller:/weka/gehler/gfh527/learn2design/lab/dff/src:/weka/gehler/gfh527/learn2design/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
export XLA_FLAGS=--xla_gpu_deterministic_ops=true
unset JAX_COMPILATION_CACHE_DIR
cd /weka/gehler/gfh527/learn2design/lab/fused2
exec /weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python /weka/gehler/gfh527/learn2design/deeper-search-20261202/routes-c9/run_routes.py /weka/gehler/gfh527/learn2design/deeper-search-20261202/routes-c9/c9.json /weka/gehler/gfh527/learn2design/deeper-search-20261202/routes-c9 H100
