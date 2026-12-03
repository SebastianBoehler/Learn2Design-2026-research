"""Freeze an exact-state two-process diagnostic derived from the verified cluster specs."""

from dataclasses import replace
import hashlib
import json
from pathlib import Path
import re
import shlex

from lab.campaigns.slurm_spec import SlurmJobSpec


HERE = Path(__file__).parent.resolve()
PARENT = HERE.parent
REFERENCE = PARENT / "ferranti/f4-c1"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(cluster, old_case):
    leaf = PARENT / cluster / old_case
    old = SlurmJobSpec.from_dict(json.loads((leaf / "control/spec.json").read_text()))
    root = old.campaign_dir.with_name("replay-trace")
    tag = f"deeper-20261202-{cluster}-replay-trace"
    spec = replace(old, campaign_dir=root, task_id=tag, experiment="DEEPER-REPLAY-TRACE-20261202",
                   submission_nonce=tag, job_name=tag, stdout_path=root / "logs/%j.out",
                   stderr_path=root / "logs/%j.err", result_path=root / "result.json", time_limit="00:35:00")
    row = json.loads((REFERENCE / "result.json").read_text())
    raw = (REFERENCE / "checkpoint.npz").read_bytes()
    if sha(raw) != row["checkpoint_sha256"]:
        raise ValueError("input checkpoint receipt changed")
    metadata = dict(checkpoint_sha256=sha(raw), seed=row["case"]["topology_seed"],
                    optimizer_seed=row["case"]["optimizer_seed"], topology=row["case"]["topology"],
                    parent_job=row["job_id"])
    payload = {"checkpoint.npz": raw, "input.json": json.dumps(metadata, sort_keys=True).encode(),
               "dependencies.sha256": (leaf / "dependencies.sha256").read_bytes(),
               **{p: (HERE / p).read_bytes() for p in ("replay_trace.py", "replay-protocol.md", "prepare_trace.py")}}
    manifest = "".join(f"{sha(v)}  {k}\n" for k, v in payload.items()).encode()
    spec = replace(spec, source_sha256=sha(manifest))
    previous = (leaf / "control/job.sbatch").read_text()
    python, _, _, _, gpu = shlex.split(previous.splitlines()[-1].removeprefix("exec "))
    paths = re.search(r"^export PYTHONPATH=(\S+)$", previous, re.M)[1]
    scientific_dir = re.findall(r"^cd (\S+)$", previous, re.M)[-1]
    module = "module load python/3.11.7\n" if cluster == "leonardo" else ""
    script = f"""#!/bin/bash
#SBATCH --job-name={tag}
#SBATCH --account={spec.account}
#SBATCH --partition={spec.partition}
#SBATCH --qos={spec.qos}
#SBATCH --comment={tag}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem={spec.memory}
#SBATCH --time=00:35:00
#SBATCH --output={spec.stdout_path}
#SBATCH --error={spec.stderr_path}
#SBATCH --chdir={root}
set -euo pipefail
umask 077
{module}cd {root}
printf '%s  %s\\n' {spec.source_sha256} SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export REPLAY_SOURCE_SHA={spec.source_sha256}
export PYTHONPATH={paths}
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
unset JAX_COMPILATION_CACHE_DIR
cd {scientific_dir}
XLA_FLAGS= {python} {root}/replay_trace.py default {root} {gpu}
test -s {root}/default.json
XLA_FLAGS=--xla_gpu_deterministic_ops=true {python} {root}/replay_trace.py deterministic {root} {gpu}
cd {root}
{python} - <<'PYTHON'
import hashlib
import json
import os
from pathlib import Path
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
hashes = {{}}
for mode in ('default', 'deterministic'):
    raw = Path(f'{{mode}}.json').read_bytes()
    receipt = json.loads(raw)
    assert receipt['job_id'] == os.environ['SLURM_JOB_ID']
    assert receipt['source_sha'] == os.environ['REPLAY_SOURCE_SHA']
    assert receipt['status'] == 'success' and receipt['mode'] == mode
    assert [r['step'] for r in receipt['rows']] == list(range(50, 83))
    hashes[mode] = hashlib.sha256(raw).hexdigest()
write_json_durable_no_clobber(Path('result.json'), dict(
    status='success', job_id=os.environ['SLURM_JOB_ID'], mode_sha256=hashes))
PYTHON
"""
    spec = replace(spec, script_sha256=sha(script.encode()))
    spec.validate()
    stage = HERE / cluster
    (stage / "control").mkdir(exist_ok=False, parents=True, mode=0o700)
    for name, data in {**payload, "SHA256SUMS": manifest}.items():
        (stage / name).write_bytes(data)
    (stage / "control/spec.json").write_text(json.dumps(spec.as_dict(), indent=2))
    (stage / "control/job.sbatch").write_text(script)


if __name__ == "__main__":
    prepare("ferranti", "f4-c1")
    prepare("leonardo", "f4-c3")
