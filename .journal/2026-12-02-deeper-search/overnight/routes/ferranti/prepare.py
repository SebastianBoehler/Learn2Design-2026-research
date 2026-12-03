"""Stage per-cluster route screen specs from the existing verified deployment."""

from dataclasses import replace
import hashlib
import json
from pathlib import Path
import re
import shlex

from lab.campaigns.slurm_spec import SlurmJobSpec

HERE = Path(__file__).parent.resolve()
PARENT = HERE.parents[1]
PANEL = (("leonardo", "c2", "f4-c3"), ("galvani", "c8", "f4-c2"), ("ferranti", "c9", "f4-c1"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(cluster, case, deployed_case):
    leaf = PARENT / cluster / deployed_case
    old = SlurmJobSpec.from_dict(json.loads((leaf / "control/spec.json").read_text()))
    root = old.campaign_dir.with_name(f"routes-{case}")
    tag = f"deeper-20261202-{cluster}-routes-{case}"
    spec = replace(old, campaign_dir=root, task_id=tag, experiment="ALTERNATE-OPTICAL-ROUTES-20261202",
                   submission_nonce=tag, job_name=tag, stdout_path=root / "logs/%j.out",
                   stderr_path=root / "logs/%j.err", result_path=root / "result.json", time_limit="00:50:00")
    files = ("run_routes.py", "opt.py", "charts.py", "starts.py", "freeze_cases.py", "protocol.md", "prepare.py",
             f"{case}.json")
    payload = {name: (HERE / name).read_bytes() for name in files}
    payload["dependencies.sha256"] = (leaf / "dependencies.sha256").read_bytes()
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
#SBATCH --time=00:50:00
#SBATCH --output={spec.stdout_path}
#SBATCH --error={spec.stderr_path}
#SBATCH --chdir={root}
set -euo pipefail
umask 077
{module}cd {root}
printf '%s  %s\\n' {spec.source_sha256} SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export ROUTE_SOURCE_SHA={spec.source_sha256}
export PYTHONPATH={paths}
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
export XLA_FLAGS=--xla_gpu_deterministic_ops=true
unset JAX_COMPILATION_CACHE_DIR
cd {scientific_dir}
exec {python} {root}/run_routes.py {root}/{case}.json {root} {gpu}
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
    for task in PANEL:
        prepare(*task)
