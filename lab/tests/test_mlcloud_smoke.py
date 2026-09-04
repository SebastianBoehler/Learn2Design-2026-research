from __future__ import annotations

import json
from pathlib import Path

import pytest

from lab.campaigns.mlcloud_smoke_payload import run_smoke
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.mlcloud_smoke_run import build_remote_task, validate_outcome
from lab.campaigns.slurm_spec import SlurmJobSpec


def test_smoke_payload_records_one_allocated_gpu_and_slurm_identity(tmp_path: Path) -> None:
    result = tmp_path / "result.json"
    environment = {
        "SLURM_JOB_ID": "417",
        "SLURM_JOB_NUM_NODES": "1",
        "SLURM_NTASKS": "1",
        "SLURM_JOB_CPUS_PER_NODE": "2",
        "CUDA_VISIBLE_DEVICES": "0",
    }

    def command(argv: list[str]) -> str:
        assert argv == [
            "nvidia-smi",
            "--query-gpu=name,uuid,memory.total,driver_version",
            "--format=csv,noheader,nounits",
        ]
        return "NVIDIA A100-SXM4-80GB, GPU-abc, 81920, 580.65.06"

    row = run_smoke(
        result,
        task_id="mlcloud-smoke-001",
        experiment="INFRA-SMOKE-001",
        environment=environment,
        command=command,
    )

    assert row["status"] == "success"
    assert row["job_id"] == "417"
    assert row["gpu"]["uuid"] == "GPU-abc"
    assert json.loads(result.read_text(encoding="utf-8")) == row

    with pytest.raises(FileExistsError):
        run_smoke(
            result,
            task_id="mlcloud-smoke-001",
            experiment="INFRA-SMOKE-001",
            environment=environment,
            command=command,
        )


def test_rendered_smoke_batch_freezes_scheduler_contract_and_zero_objective(tmp_path: Path) -> None:
    output = tmp_path / "package"
    remote_campaign = Path("/work/test")
    prepare_smoke_plan(
        output,
        task_id="mlcloud-smoke-001",
        submission_nonce="nonce-001",
        cluster="galvani",
        user="test-user",
        account="test-account",
        partition="a100-galvani",
        qos="normal",
        remote_campaign=remote_campaign,
        remote_python="/usr/bin/python3",
        remote_root=Path("/work/test/repo"),
        source_sha256="a" * 64,
    )
    batch = (output / "job.sbatch").read_text(encoding="utf-8")

    assert batch.startswith("#!/usr/bin/env bash\n#SBATCH --job-name=nonce-001\n")
    for directive in (
        "#SBATCH --account=test-account",
        "#SBATCH --partition=a100-galvani",
        "#SBATCH --qos=normal",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks=1",
        "#SBATCH --gpus=1",
        "#SBATCH --cpus-per-task=2",
        "#SBATCH --mem=8G",
        "#SBATCH --time=00:05:00",
        "#SBATCH --output=/work/test/logs/%j.out",
        "#SBATCH --error=/work/test/logs/%j.err",
    ):
        assert directive in batch
    assert "set -euo pipefail\numask 077\n" in batch
    assert "PYTHONPATH=/work/test/repo" in batch
    assert "lab.campaigns.mlcloud_smoke_payload" in batch
    assert "--result /work/test/result.json" in batch
    assert "objective" not in batch.lower()


def test_smoke_plan_freezes_spec_and_exact_batch_without_overwrite(tmp_path: Path) -> None:
    output = tmp_path / "package"
    remote_campaign = Path("/work/mlcloud-smoke-001")
    spec = prepare_smoke_plan(
        output,
        task_id="mlcloud-smoke-001",
        submission_nonce="nonce-001",
        cluster="galvani",
        user="test-user",
        account="test-account",
        partition="a100-galvani",
        qos="normal",
        remote_campaign=remote_campaign,
        remote_root=remote_campaign / "repo",
        remote_python="/usr/bin/python3",
        source_sha256="a" * 64,
    )

    batch = (output / "job.sbatch").read_bytes()
    assert spec.gpus == 1
    assert spec.job_name == "nonce-001"
    assert spec.script_sha256 == __import__("hashlib").sha256(batch).hexdigest()
    assert json.loads((output / "spec.json").read_text(encoding="utf-8")) == spec.as_dict()
    with pytest.raises(FileExistsError):
        prepare_smoke_plan(
            output,
            task_id="mlcloud-smoke-001",
            submission_nonce="nonce-001",
            cluster="galvani",
            user="test-user",
            account="test-account",
            partition="a100-galvani",
            qos="normal",
            remote_campaign=remote_campaign,
            remote_root=remote_campaign / "repo",
            remote_python="/usr/bin/python3",
            source_sha256="a" * 64,
        )


def test_smoke_remote_task_runs_the_frozen_controller_and_outcome(tmp_path: Path) -> None:
    output = tmp_path / "package"
    remote_campaign = Path("/work/mlcloud-smoke-001")
    spec = prepare_smoke_plan(
        output,
        task_id="mlcloud-smoke-001",
        submission_nonce="nonce-001",
        cluster="galvani",
        user="test-user",
        account="test-account",
        partition="a100-galvani",
        qos="normal",
        remote_campaign=remote_campaign,
        remote_root=remote_campaign / "repo",
        remote_python="/usr/bin/python3",
        source_sha256="a" * 64,
    )

    task = build_remote_task(spec, remote_python="/usr/bin/python3", remote_repo=remote_campaign / "repo")

    assert task.task_id == "mlcloud-smoke-001"
    assert task.cwd == str(remote_campaign)
    assert task.result_path == str(remote_campaign / "outcome.json")
    assert task.env == {"PYTHONPATH": str(remote_campaign / "repo")}
    assert task.command == (
        "/usr/bin/python3",
        "-m",
        "lab.campaigns.slurm_cli",
        "run",
        "--spec",
        str(remote_campaign / "control/spec.json"),
        "--script",
        str(remote_campaign / "control/job.sbatch"),
        "--outcome",
        str(remote_campaign / "outcome.json"),
    )


def test_smoke_remote_task_can_route_an_explicit_recovery_observer(tmp_path: Path) -> None:
    output = tmp_path / "package"
    remote_campaign = Path("/work/mlcloud-smoke-001")
    spec = prepare_smoke_plan(
        output,
        task_id="mlcloud-smoke-001",
        submission_nonce="nonce-001",
        cluster="galvani",
        user="test-user",
        account="test-account",
        partition="a100-galvani",
        qos="normal",
        remote_campaign=remote_campaign,
        remote_root=remote_campaign / "repo",
        remote_python="/usr/bin/python3",
        source_sha256="a" * 64,
    )

    task = build_remote_task(
        spec,
        remote_python="/usr/bin/python3",
        remote_repo=remote_campaign / "repo",
        action="recover",
        observer_task_id="mlcloud-smoke-001-recover-01",
    )

    assert task.task_id == "mlcloud-smoke-001-recover-01"
    assert task.command[3] == "recover"
    assert task.result_path == str(remote_campaign / "outcome.mlcloud-smoke-001-recover-01.json")


def test_smoke_outcome_requires_exact_identity_and_terminal_success(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\n"
    campaign = tmp_path / "campaign"
    spec = SlurmJobSpec(
        task_id="smoke-task",
        experiment="INFRA-SMOKE-001",
        submission_nonce="nonce-001",
        cluster="galvani",
        user="test-user",
        account="test-account",
        partition="a100-galvani",
        qos="normal",
        job_name="nonce-001",
        campaign_dir=campaign,
        stdout_path=campaign / "logs/%j.out",
        stderr_path=campaign / "logs/%j.err",
        result_path=campaign / "result.json",
        source_sha256="a" * 64,
        script_sha256=__import__("hashlib").sha256(batch).hexdigest(),
        nodes=1,
        tasks=1,
        gpus=1,
        cpus=2,
        memory="8G",
        time_limit="00:05:00",
        controller_timeout_seconds=600,
    )
    row = {
        "schema": "learn2design.slurm-controller-outcome.v1",
        "status": "success",
        "task_id": spec.task_id,
        "experiment": spec.experiment,
        "submission_nonce": spec.submission_nonce,
        "cluster": spec.cluster,
        "user": spec.user,
        "source_sha256": spec.source_sha256,
        "script_sha256": spec.script_sha256,
        "job_id": "417",
        "state": "COMPLETED",
        "exit_code": "0:0",
        "elapsed": "00:00:03",
        "result_sha256": "b" * 64,
    }

    assert validate_outcome(row, spec) is True
    with pytest.raises(ValueError, match="cluster"):
        validate_outcome(row | {"cluster": "ferranti"}, spec)
    with pytest.raises(ValueError, match="state"):
        validate_outcome(row | {"state": "FAILED"}, spec)
