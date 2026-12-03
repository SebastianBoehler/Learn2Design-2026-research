#!/bin/bash
#SBATCH --job-name=deeper-20261202-ferranti-f4-c1
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-ferranti-f4-c1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=/weka/gehler/gfh527/learn2design/deeper-search-20261202/f4-c1/logs/%j.out
#SBATCH --error=/weka/gehler/gfh527/learn2design/deeper-search-20261202/f4-c1/logs/%j.err
#SBATCH --chdir=/weka/gehler/gfh527/learn2design/deeper-search-20261202/f4-c1
set -euo pipefail
umask 077
cd /weka/gehler/gfh527/learn2design/deeper-search-20261202/f4-c1
printf '%s  %s
' 9aebcfb655bb1a0aefdd37750774850919f6428fff63c6f3e4e39dc3932437cc SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export DEEPER_SOURCE_SHA=9aebcfb655bb1a0aefdd37750774850919f6428fff63c6f3e4e39dc3932437cc DEEPER_ENV_SHA=44dfd9013d8e48e15226be26ed4f3852c393943c526a2e99730cdae471510f40
export PYTHONPATH=/weka/gehler/gfh527/learn2design/microscope-validation-20261202/controller:/weka/gehler/gfh527/learn2design/lab/dff/src:/weka/gehler/gfh527/learn2design/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
cd /weka/gehler/gfh527/learn2design/lab/fused2
exec /weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python /weka/gehler/gfh527/learn2design/deeper-search-20261202/f4-c1/worker.py f4-c1 /weka/gehler/gfh527/learn2design/deeper-search-20261202/f4-c1 H100
