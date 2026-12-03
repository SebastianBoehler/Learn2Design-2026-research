#!/bin/bash
#SBATCH --job-name=deeper-20261202-leonardo-replay-trace
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-leonardo-replay-trace
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --time=00:35:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace/logs/%j.out
#SBATCH --error=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace/logs/%j.err
#SBATCH --chdir=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace
set -euo pipefail
umask 077
module load python/3.11.7
cd /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace
printf '%s  %s\n' 77491835411565debdac2cbf75a5dfba1265d0033a4fd92b951a3782b6a3aadb SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export REPLAY_SOURCE_SHA=77491835411565debdac2cbf75a5dfba1265d0033a4fd92b951a3782b6a3aadb
export PYTHONPATH=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/controller:/leonardo_work/AIFAC_P02_1675/l2d/lab/dff/src:/leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
unset JAX_COMPILATION_CACHE_DIR
cd /leonardo_work/AIFAC_P02_1675/l2d/lab/fused2
XLA_FLAGS= /leonardo_work/AIFAC_P02_1675/l2d/venv/bin/python /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace/replay_trace.py default /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace A100
test -s /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace/default.json
XLA_FLAGS=--xla_gpu_deterministic_ops=true /leonardo_work/AIFAC_P02_1675/l2d/venv/bin/python /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace/replay_trace.py deterministic /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace A100
cd /leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202/replay-trace
/leonardo_work/AIFAC_P02_1675/l2d/venv/bin/python - <<'PYTHON'
import hashlib
import json
import os
from pathlib import Path
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
hashes = {}
for mode in ('default', 'deterministic'):
    raw = Path(f'{mode}.json').read_bytes()
    receipt = json.loads(raw)
    assert receipt['job_id'] == os.environ['SLURM_JOB_ID']
    assert receipt['source_sha'] == os.environ['REPLAY_SOURCE_SHA']
    assert receipt['status'] == 'success' and receipt['mode'] == mode
    assert [r['step'] for r in receipt['rows']] == list(range(50, 83))
    hashes[mode] = hashlib.sha256(raw).hexdigest()
write_json_durable_no_clobber(Path('result.json'), dict(
    status='success', job_id=os.environ['SLURM_JOB_ID'], mode_sha256=hashes))
PYTHON
