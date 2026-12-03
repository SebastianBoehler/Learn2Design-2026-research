#!/bin/bash
#SBATCH --job-name=deeper-20261203-leonardo-durable-replay
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261203-leonardo-durable-replay
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --time=03:30:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/durable-replay-20261203/logs/%j.out
#SBATCH --error=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/durable-replay-20261203/logs/%j.err
#SBATCH --chdir=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/durable-replay-20261203
set -euo pipefail
umask 077
module load python/3.11.7
cd /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/durable-replay-20261203
printf '%s  %s\n' 568f8c556e058c2ba95ddb26f9b8300bc088549195712c20b65ff11e976e041f SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export ROUTE_SOURCE_SHA=568f8c556e058c2ba95ddb26f9b8300bc088549195712c20b65ff11e976e041f
export PYTHONPATH=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/controller:/leonardo_work/AIFAC_P02_1675/l2d/lab/dff/src:/leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
export XLA_FLAGS=--xla_gpu_deterministic_ops=true
unset JAX_COMPILATION_CACHE_DIR
cd /leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
exec /leonardo_work/AIFAC_P02_1675/l2d/venv/bin/python /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/durable-replay-20261203/replay.py /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/durable-replay-20261203
