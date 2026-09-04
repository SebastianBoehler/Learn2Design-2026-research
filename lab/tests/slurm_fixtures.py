"""Shared Slurm controller fixtures."""

from __future__ import annotations

import hashlib
from pathlib import Path

from lab.campaigns.slurm_controller import Scheduler, SlurmController
from lab.campaigns.slurm_spec import SlurmAccounting, SlurmJob, SlurmJobSpec, SlurmTerminal


class FakeScheduler:
    def __init__(self, result_path: Path) -> None:
        self.result_path = result_path
        self.submissions = 0
        self.released: list[str] = []
        self.cancelled: list[str] = []
        self.job = SlurmJob(
            job_id="417",
            job_name="smoke-nonce",
            cluster="test-cluster",
            user="test-user",
            account="test-account",
            partition="test-a100",
            qos="normal",
            comment="smoke-nonce",
            state="PENDING",
            held=True,
            nodes=1,
            tasks=1,
            cpus=2,
            gpus=1,
            memory="8G",
            time_limit="00:05:00",
            stdout_path=str(result_path.parent / "logs" / "417.out"),
            stderr_path=str(result_path.parent / "logs" / "417.err"),
            work_dir=str(result_path.parent),
        )

    def live_cluster(self) -> str:
        return "test-cluster"

    def live_user(self) -> str:
        return "test-user"

    def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]:
        return ()

    def nonce_exists(self, user: str, nonce: str) -> bool:
        return False

    def accounting(self, job_id: str) -> SlurmAccounting | None:
        return None

    def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
        self.submissions += 1
        return "417"

    def inspect(self, job_id: str) -> SlurmJob:
        assert job_id == "417"
        return self.job

    def release(self, job_id: str) -> None:
        self.released.append(job_id)
        self.result_path.write_text('{"status":"success"}\n', encoding="utf-8")

    def cancel(self, job_id: str) -> None:
        self.cancelled.append(job_id)

    def terminal(self, job_id: str) -> SlurmTerminal:
        return SlurmTerminal(job_id=job_id, state="COMPLETED", exit_code="0:0", elapsed="00:00:03")


def slurm_spec(tmp_path: Path, batch: bytes) -> SlurmJobSpec:
    campaign = tmp_path / "campaign"
    return SlurmJobSpec(
        task_id="smoke-task",
        experiment="INFRA-SMOKE-001",
        submission_nonce="smoke-nonce",
        cluster="test-cluster",
        user="test-user",
        account="test-account",
        partition="test-a100",
        qos="normal",
        job_name="smoke-nonce",
        campaign_dir=campaign,
        stdout_path=campaign / "logs" / "%j.out",
        stderr_path=campaign / "logs" / "%j.err",
        result_path=campaign / "result.json",
        source_sha256="a" * 64,
        script_sha256=hashlib.sha256(batch).hexdigest(),
        nodes=1,
        tasks=1,
        gpus=1,
        cpus=2,
        memory="8G",
        time_limit="00:05:00",
        controller_timeout_seconds=600,
    )


def slurm_controller(tmp_path: Path, scheduler: Scheduler) -> SlurmController:
    """Build a controller with a test-local deployment control root."""
    return SlurmController(scheduler, control_root=tmp_path / "slurm-control")
