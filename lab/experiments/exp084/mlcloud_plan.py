"""Generate exact Galvani Slurm packages for EXP-084."""

from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import (
    write_bytes_durable_no_clobber,
    write_json_durable_no_clobber,
)
from lab.campaigns.slurm_spec import SlurmJobSpec

from . import protocol

CLUSTER = "galvani"
USER = "gfh527"
ACCOUNT = "gehler"
PARTITION = "a100-galvani"
QOS = "normal"
CPUS = 4
MEMORY = "32G"
STAGES = {
    "probe": ("00:30:00", 2_100),
    "science": ("14:00:00", 51_000),
}


def _header(spec: SlurmJobSpec) -> str:
    return (
        "#!/usr/bin/env bash\n"
        f"#SBATCH --job-name={spec.job_name}\n"
        f"#SBATCH --account={spec.account}\n"
        f"#SBATCH --partition={spec.partition}\n"
        f"#SBATCH --qos={spec.qos}\n"
        f"#SBATCH --comment={spec.submission_nonce}\n"
        f"#SBATCH --nodes={spec.nodes}\n"
        f"#SBATCH --ntasks={spec.tasks}\n"
        f"#SBATCH --gpus={spec.gpus}\n"
        f"#SBATCH --cpus-per-task={spec.cpus}\n"
        f"#SBATCH --mem={spec.memory}\n"
        f"#SBATCH --time={spec.time_limit}\n"
        f"#SBATCH --output={spec.stdout_path}\n"
        f"#SBATCH --error={spec.stderr_path}\n"
        f"#SBATCH --chdir={spec.campaign_dir}\n"
        "set -euo pipefail\n"
        "umask 077\n"
    )


def _render_batch(spec: SlurmJobSpec, stage: str, remote_root: Path, source: str) -> bytes:
    repo = remote_root / "repo"
    venv = remote_root / "venv"
    probe = remote_root / "probe" / "runtime_probe.json"
    environment = (
        f"export PYTHONPATH={shlex.quote(str(repo))}\n"
        "export JAX_ENABLE_X64=1\n"
        "export PYTHONHASHSEED=0\n"
    )
    if stage == "probe":
        command = (
            "/usr/bin/python3", "-m", "lab.experiments.exp084.bootstrap",
            "--venv", str(venv), "--output", str(spec.result_path), "--source", source,
        )
    else:
        command = (
            str(venv / "bin/python"), "-m", "lab.experiments.exp084.runner",
            "--output", str(spec.result_path),
            "--probe", str(probe),
            "--raw-dir", str(spec.campaign_dir / "raw"),
            "--source", source,
        )
    return (_header(spec) + environment + f"exec {shlex.join(command)}\n").encode()


def prepare_plan(
    output_dir: Path,
    *,
    stage: str,
    task_id: str,
    submission_nonce: str,
    remote_root: Path,
    source: str,
) -> SlurmJobSpec:
    if stage not in STAGES or not remote_root.is_absolute():
        raise ValueError("EXP-084 stage or remote root is invalid")
    expected_parent = Path('/mnt/lustre/work/gehler/gfh527/learn2design')
    if (remote_root.parent != expected_parent or not remote_root.name.startswith('exp084-')
            or '..' in remote_root.parts):
        raise ValueError('EXP-084 remote root must be a dedicated campaign directory')
    time_limit, timeout = STAGES[stage]
    campaign = remote_root / stage
    result = campaign / ("runtime_probe.json" if stage == "probe" else "summary.json")
    draft = SlurmJobSpec(
        task_id=task_id,
        experiment=protocol.EXPERIMENT,
        submission_nonce=submission_nonce,
        cluster=CLUSTER,
        user=USER,
        account=ACCOUNT,
        partition=PARTITION,
        qos=QOS,
        job_name=submission_nonce,
        campaign_dir=campaign,
        stdout_path=campaign / "logs" / "%j.out",
        stderr_path=campaign / "logs" / "%j.err",
        result_path=result,
        source_sha256=source,
        script_sha256="0" * 64,
        nodes=1,
        tasks=1,
        gpus=1,
        cpus=CPUS,
        memory=MEMORY,
        time_limit=time_limit,
        controller_timeout_seconds=timeout,
    )
    batch = _render_batch(draft, stage, remote_root, source)
    spec = replace(draft, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(output_dir / "job.sbatch", batch)
    write_json_durable_no_clobber(output_dir / "spec.json", spec.as_dict())
    return spec


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--stage", choices=tuple(STAGES), required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--submission-nonce", required=True)
    parser.add_argument("--remote-root", type=Path, required=True)
    parser.add_argument("--source", required=True)
    prepare_plan(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()
