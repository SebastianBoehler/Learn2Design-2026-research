#!/bin/bash
#SBATCH --job-name=deeper-20261202-ferranti-replay-trace
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --comment=deeper-20261202-ferranti-replay-trace
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=00:35:00
#SBATCH --output=/weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace/logs/%j.out
#SBATCH --error=/weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace/logs/%j.err
#SBATCH --chdir=/weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace
set -euo pipefail
umask 077
cd /weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace
printf '%s  %s\n' f874ada5cbf7040fc44027d3af18127a16772f836a8568475b9125df002608c7 SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export REPLAY_SOURCE_SHA=f874ada5cbf7040fc44027d3af18127a16772f836a8568475b9125df002608c7
export PYTHONPATH=/weka/gehler/gfh527/learn2design/microscope-validation-20261202/controller:/weka/gehler/gfh527/learn2design/lab/dff/src:/weka/gehler/gfh527/learn2design/lab/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
unset JAX_COMPILATION_CACHE_DIR
cd /weka/gehler/gfh527/learn2design/lab/fused2
XLA_FLAGS= /weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python /weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace/replay_trace.py default /weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace H100
test -s /weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace/default.json
XLA_FLAGS=--xla_gpu_deterministic_ops=true /weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python /weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace/replay_trace.py deterministic /weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace H100
cd /weka/gehler/gfh527/learn2design/deeper-search-20261202/replay-trace
/weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python - <<'PYTHON'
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
