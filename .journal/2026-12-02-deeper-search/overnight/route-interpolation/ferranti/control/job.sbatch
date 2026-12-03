#!/bin/bash
#SBATCH --job-name=deeper-20261203-ferranti-interp-c9
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261203-ferranti-interp-c9
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=00:50:00
#SBATCH --output=/weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-c9/logs/%j.out
#SBATCH --error=/weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-c9/logs/%j.err
#SBATCH --chdir=/weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-c9
set -euo pipefail
umask 077
cd /weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-c9
printf '%s  %s\n' e331b65ad205ef71556430101fb37f98d8a88e1a4d3a5e892342efc87f208278 SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export ROUTE_SOURCE_SHA=e331b65ad205ef71556430101fb37f98d8a88e1a4d3a5e892342efc87f208278
export PYTHONPATH=/weka/gehler/gfh527/learn2design/microscope-validation-20261202/controller:/weka/gehler/gfh527/learn2design/lab/dff/src:/weka/gehler/gfh527/learn2design/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
export XLA_FLAGS=--xla_gpu_deterministic_ops=true
unset JAX_COMPILATION_CACHE_DIR
cd /weka/gehler/gfh527/learn2design/lab/fused2
exec /weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python /weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-c9/run_routes.py /weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-c9/c9.json /weka/gehler/gfh527/learn2design/deeper-search-20261202/interp-c9 H100
