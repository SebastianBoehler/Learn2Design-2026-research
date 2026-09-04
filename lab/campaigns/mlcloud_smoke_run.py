"""Reconnectable observer for one staged ML Cloud infrastructure smoke job."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from .mlcloud_remote_tasks import MlcloudRemoteTaskClient
from .mlcloud_resilient_tasks import run_resilient_task
from .remote_tasks import RemoteTaskClient, RemoteTaskSpec
from .slurm_spec import SlurmJobSpec


_SHA256 = re.compile(r"[0-9a-f]{64}")


def build_remote_task(
    spec: SlurmJobSpec,
    *,
    remote_python: str,
    remote_repo: Path,
) -> RemoteTaskSpec:
    campaign = spec.campaign_dir
    return RemoteTaskSpec(
        task_id=spec.task_id,
        command=(
            remote_python,
            "-m",
            "lab.campaigns.slurm_cli",
            "run",
            "--spec",
            str(campaign / "control/spec.json"),
            "--script",
            str(campaign / "control/job.sbatch"),
            "--outcome",
            str(campaign / "outcome.json"),
        ),
        cwd=str(campaign),
        env={"PYTHONPATH": str(remote_repo)},
        result_path=str(campaign / "outcome.json"),
        deadline_seconds=spec.controller_timeout_seconds + 60,
    )


def validate_outcome(row: dict, spec: SlurmJobSpec) -> bool:
    expected = {
        "schema": "learn2design.slurm-controller-outcome.v1",
        "status": "success",
        "task_id": spec.task_id,
        "experiment": spec.experiment,
        "submission_nonce": spec.submission_nonce,
        "cluster": spec.cluster,
        "user": spec.user,
        "source_sha256": spec.source_sha256,
        "script_sha256": spec.script_sha256,
        "state": "COMPLETED",
        "exit_code": "0:0",
    }
    for field, value in expected.items():
        if row.get(field) != value:
            raise ValueError(f"smoke outcome {field} mismatch")
    if not isinstance(row.get("job_id"), str) or not row["job_id"].isdigit():
        raise ValueError("smoke outcome job_id mismatch")
    if not isinstance(row.get("result_sha256"), str) or _SHA256.fullmatch(row["result_sha256"]) is None:
        raise ValueError("smoke outcome result_sha256 mismatch")
    return True


def run_staged_smoke(
    client: RemoteTaskClient,
    spec: SlurmJobSpec,
    *,
    remote_python: str,
    remote_repo: Path,
) -> dict:
    task = build_remote_task(spec, remote_python=remote_python, remote_repo=remote_repo)
    return run_resilient_task(
        client,
        task,
        validate=lambda row: validate_outcome(row, spec),
        poll_seconds=5,
        recovery_seconds=60,
    )


def _read_spec(path: Path) -> SlurmJobSpec:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError("Slurm specification must be a JSON object")
    return SlurmJobSpec.from_dict(value)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--ssh-alias", required=True)
    parser.add_argument("--remote-python", required=True)
    parser.add_argument("--remote-repo", type=Path, required=True)
    parser.add_argument("--task-root", required=True)
    parser.add_argument("--local-outcome", type=Path, required=True)
    args = parser.parse_args()
    spec = _read_spec(args.spec)
    client = MlcloudRemoteTaskClient(
        ssh_alias=args.ssh_alias,
        expected_cluster=spec.cluster,
        expected_user=spec.user,
        remote_python=args.remote_python,
        remote_root=str(args.remote_repo),
        task_root=args.task_root,
        local_result=args.local_outcome,
    )
    row = run_staged_smoke(
        client,
        spec,
        remote_python=args.remote_python,
        remote_repo=args.remote_repo,
    )
    print(json.dumps(row, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
