#!/bin/bash
#SBATCH --job-name=deeper-20261202-leonardo-routes-c2
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-leonardo-routes-c2
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --time=00:50:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/routes-c2/logs/%j.out
#SBATCH --error=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/routes-c2/logs/%j.err
#SBATCH --chdir=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/routes-c2
set -euo pipefail
umask 077
module load python/3.11.7
cd /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/routes-c2
printf '%s  %s\n' aaac56bfc6dc01144237b245afc5c3aa66f580ef29bfaccc230f5cf140f7d88f SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export ROUTE_SOURCE_SHA=aaac56bfc6dc01144237b245afc5c3aa66f580ef29bfaccc230f5cf140f7d88f
export PYTHONPATH=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/controller:/leonardo_work/AIFAC_P02_1675/l2d/lab/dff/src:/leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
export XLA_FLAGS=--xla_gpu_deterministic_ops=true
unset JAX_COMPILATION_CACHE_DIR
cd /leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
exec /leonardo_work/AIFAC_P02_1675/l2d/venv/bin/python /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/routes-c2/run_routes.py /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/routes-c2/c2.json /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/routes-c2 A100
