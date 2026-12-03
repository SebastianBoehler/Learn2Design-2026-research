#!/bin/bash
#SBATCH --job-name=deeper-20261202-leonardo-f4-c3
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-leonardo-f4-c3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --time=01:00:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/f4-c3/logs/%j.out
#SBATCH --error=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/f4-c3/logs/%j.err
#SBATCH --chdir=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/f4-c3
set -euo pipefail
umask 077
module load python/3.11.7
cd /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/f4-c3
printf '%s  %s
' 8574a143836f19f6488f99d00c07c594c2a6f5aaca2ab707690b95f05de406d4 SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export DEEPER_SOURCE_SHA=8574a143836f19f6488f99d00c07c594c2a6f5aaca2ab707690b95f05de406d4 DEEPER_ENV_SHA=4f8d56c2b57c01f96665b0eb77c9c37678d22416683d61fc987c067be2a0d98b
export PYTHONPATH=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/controller:/leonardo_work/AIFAC_P02_1675/l2d/lab/dff/src:/leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
cd /leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
exec /leonardo_work/AIFAC_P02_1675/l2d/venv/bin/python /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/f4-c3/worker.py f4-c3 /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/f4-c3 A100
