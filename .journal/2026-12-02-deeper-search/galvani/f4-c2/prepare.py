"""Create immutable one-case cluster tasks from the development protocol."""

from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.slurm_spec import SlurmJobSpec


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
NAME = "deeper-search-20261202"
SETTINGS = {
    "ferranti": ("f4-c1", "gfh527", "gehler", "h100-ferranti",
                 "/weka/gehler/gfh527/learn2design", "lab", "lab/venv-cu12", "H100"),
    "galvani": ("f4-c2", "gfh527", "gehler", "a100-galvani",
                "/mnt/lustre/work/gehler/gfh527", "learn2design/sb/lab", "learn2design/sb/gs1g/venv-cu12", "A100"),
    "leonardo": ("f4-c3", "sboehler", "aifac_p02_1675", "boost_usr_prod",
                 "/leonardo_work/AIFAC_P02_1675/l2d", "lab", "venv", "A100"),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(cluster, settings):
    case, user, account, partition, work, lab, venv, gpu = settings
    work = Path(work)
    lab, python = work / lab, work / venv / "bin/python"
    root = work / NAME
    job_dir = root / case
    controller = root / "controller" if cluster == "leonardo" else work / "microscope-validation-20261202/controller"
    manifest_src = HERE.parent / "2026-12-02-ferranti-probe-selector/remote-dependencies.sha256"
    files = ("worker.py", "probe_source.py", "cases.json", "protocol.md", "prepare.py")
    dependencies = "".join(f"{h}  {lab}/{path.split('/lab/', 1)[1]}\n"
                           for h, path in (line.split() for line in manifest_src.read_text().splitlines()))
    manifest = "".join(f"{sha((HERE / p).read_bytes())}  {p}\n" for p in files)
    manifest += f"{sha(dependencies.encode())}  dependencies.sha256\n"
    nonce = f"deeper-20261202-{cluster}-{case}"
    spec = SlurmJobSpec(nonce, "DEEPER-STARTS-20261202", nonce, cluster, user, account, partition, "normal",
                        nonce, job_dir, job_dir / "logs/%j.out", job_dir / "logs/%j.err", job_dir / "result.json",
                        sha(manifest.encode()), "0"*64, 1, 1, 1, 8, "60G" if cluster == "leonardo" else "64G",
                        "01:00:00", 21600)
    module = "module load python/3.11.7\n" if cluster == "leonardo" else ""
    command = shlex.join([str(python), str(job_dir / "worker.py"), case, str(job_dir), gpu])
    script = f"""#!/bin/bash
#SBATCH --job-name={nonce}
#SBATCH --account={account}
#SBATCH --partition={partition}
#SBATCH --qos=normal
#SBATCH --comment={nonce}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem={spec.memory}
#SBATCH --time=01:00:00
#SBATCH --output={spec.stdout_path}
#SBATCH --error={spec.stderr_path}
#SBATCH --chdir={job_dir}
set -euo pipefail
umask 077
{module}cd {job_dir}
printf '%s  %s\n' {spec.source_sha256} SHA256SUMS | sha256sum -c
sha256sum -c SHA256SUMS
sha256sum -c dependencies.sha256
export DEEPER_SOURCE_SHA={spec.source_sha256} DEEPER_ENV_SHA={sha(dependencies.encode())}
export PYTHONPATH={controller}:{lab}/dff/src:{lab}/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
cd {lab}/fused2
exec {command}
"""
    spec = replace(spec, script_sha256=sha(script.encode()))
    spec.validate()
    stage = HERE / cluster / case
    (stage / "control").mkdir(exist_ok=False, parents=True, mode=0o700)
    for name in files:
        (stage / name).write_bytes((HERE / name).read_bytes())
    (stage / "dependencies.sha256").write_text(dependencies)
    (stage / "SHA256SUMS").write_text(manifest)
    (stage / "control/job.sbatch").write_text(script)
    (stage / "control/spec.json").write_text(json.dumps(spec.as_dict(), indent=2) + "\n")


if __name__ == "__main__":
    for key, values in SETTINGS.items():
        prepare(key, values)
