"""Generate one immutable zero-Objective ML Cloud smoke package."""

from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
from pathlib import Path

from .durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber
from .mlcloud_smoke_payload import render_smoke_batch
from .slurm_spec import SlurmJobSpec


def prepare_smoke_plan(
    output_dir: Path,
    *,
    task_id: str,
    submission_nonce: str,
    cluster: str,
    user: str,
    account: str,
    partition: str,
    qos: str,
    remote_campaign: Path,
    remote_root: Path,
    remote_python: str,
    source_sha256: str,
) -> SlurmJobSpec:
    result = remote_campaign / "result.json"
    draft = SlurmJobSpec(
        task_id=task_id,
        experiment="INFRA-SMOKE-001",
        submission_nonce=submission_nonce,
        cluster=cluster,
        user=user,
        account=account,
        partition=partition,
        qos=qos,
        job_name=submission_nonce,
        campaign_dir=remote_campaign,
        stdout_path=remote_campaign / "logs" / "%j.out",
        stderr_path=remote_campaign / "logs" / "%j.err",
        result_path=result,
        source_sha256=source_sha256,
        script_sha256="0" * 64,
        nodes=1,
        tasks=1,
        gpus=1,
        cpus=2,
        memory="8G",
        time_limit="00:05:00",
        controller_timeout_seconds=600,
    )
    batch = render_smoke_batch(draft, remote_python=remote_python, remote_root=remote_root)
    spec = replace(draft, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(output_dir / "job.sbatch", batch)
    write_json_durable_no_clobber(output_dir / "spec.json", spec.as_dict())
    return spec


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--submission-nonce", required=True)
    parser.add_argument("--cluster", required=True)
    parser.add_argument("--user", required=True)
    parser.add_argument("--account", required=True)
    parser.add_argument("--partition", required=True)
    parser.add_argument("--qos", required=True)
    parser.add_argument("--remote-campaign", type=Path, required=True)
    parser.add_argument("--remote-root", type=Path, required=True)
    parser.add_argument("--remote-python", required=True)
    parser.add_argument("--source-sha256", required=True)
    args = parser.parse_args()
    prepare_smoke_plan(**vars(args))


if __name__ == "__main__":
    main()
