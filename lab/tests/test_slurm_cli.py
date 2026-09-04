from __future__ import annotations

import json
from pathlib import Path

import pytest

from lab.campaigns import slurm_cli
from lab.campaigns.slurm_cli import run_and_record_outcome, run_from_files
from lab.campaigns.slurm_spec import SlurmJob, SlurmJobSpec, SlurmTerminal
from lab.tests.slurm_fixtures import FakeScheduler, slurm_spec


@pytest.fixture(autouse=True)
def _deployment_work_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WORK", str(tmp_path / "work"))


class _OneShotInput:
    def __init__(self, *, text: str | None = None, payload: bytes | None = None) -> None:
        self.text = text
        self.payload = payload
        self.reads = 0

    def read_text(self, *, encoding: str) -> str:
        assert encoding == "utf-8"
        assert self.text is not None
        self.reads += 1
        if self.reads != 1:
            raise AssertionError("specification was read more than once")
        return self.text

    def read_bytes(self) -> bytes:
        assert self.payload is not None
        self.reads += 1
        if self.reads != 1:
            raise AssertionError("batch was read more than once")
        return self.payload


def test_outcome_executes_the_spec_and_batch_read_once(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    spec_input = _OneShotInput(text=json.dumps(spec.as_dict()))
    batch_input = _OneShotInput(payload=batch)

    row = run_and_record_outcome(
        spec_input,  # type: ignore[arg-type]
        batch_input,  # type: ignore[arg-type]
        tmp_path / "outcome.json",
        FakeScheduler(spec.result_path),
    )

    assert row["status"] == "success"
    assert spec_input.reads == 1
    assert batch_input.reads == 1


def test_missing_work_fails_before_scheduler_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    spec_path = tmp_path / "spec.json"
    batch_path = tmp_path / "job.sbatch"
    spec_path.write_text(json.dumps(spec.as_dict()), encoding="utf-8")
    batch_path.write_bytes(batch)
    scheduler = FakeScheduler(spec.result_path)
    monkeypatch.delenv("WORK", raising=False)

    with pytest.raises(KeyError, match="WORK"):
        run_from_files(spec_path, batch_path, scheduler)

    assert scheduler.submissions == 0
    assert scheduler.released == []
    assert scheduler.cancelled == []
    assert not spec.campaign_dir.exists()


def test_outcome_rejects_a_terminal_row_with_different_identity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    spec_path = tmp_path / "spec.json"
    batch_path = tmp_path / "job.sbatch"
    spec_path.write_text(json.dumps(spec.as_dict()), encoding="utf-8")
    batch_path.write_bytes(batch)

    execute = slurm_cli._run_controller

    def execute_then_corrupt(*args: object, **kwargs: object) -> SlurmTerminal:
        terminal = execute(*args, **kwargs)  # type: ignore[arg-type]
        terminal_path = spec.campaign_dir / "terminal.json"
        row = json.loads(terminal_path.read_text(encoding="utf-8"))
        row["task_id"] = "different-task"
        terminal_path.write_text(json.dumps(row), encoding="utf-8")
        return terminal

    monkeypatch.setattr(slurm_cli, "_run_controller", execute_then_corrupt)

    row = run_and_record_outcome(
        spec_path,
        batch_path,
        tmp_path / "outcome.json",
        FakeScheduler(spec.result_path),
    )

    assert row["status"] == "failed"
    assert row["error"] == "durable Slurm terminal identity mismatch"


def test_recover_reconstructs_one_no_clobber_outcome_from_terminal_ledger(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    spec_path = tmp_path / "spec.json"
    batch_path = tmp_path / "job.sbatch"
    outcome_path = tmp_path / "outcome.json"
    spec_path.write_text(json.dumps(spec.as_dict()), encoding="utf-8")
    batch_path.write_bytes(batch)
    run_from_files(spec_path, batch_path, FakeScheduler(spec.result_path))

    class ReplayOnlyScheduler(FakeScheduler):
        def nonce_exists(self, user: str, nonce: str) -> bool:
            raise AssertionError("terminal replay queried scheduler nonce")

        def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]:
            raise AssertionError("terminal replay queried scheduler jobs")

        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            raise AssertionError("terminal replay resubmitted the job")

        def inspect(self, job_id: str) -> SlurmJob:
            raise AssertionError("terminal replay inspected the scheduler job")

        def release(self, job_id: str) -> None:
            raise AssertionError("terminal replay released a scheduler job")

        def cancel(self, job_id: str) -> None:
            raise AssertionError("terminal replay cancelled a scheduler job")

        def terminal(self, job_id: str) -> SlurmTerminal:
            raise AssertionError("terminal replay queried scheduler accounting")

    scheduler = ReplayOnlyScheduler(spec.result_path)
    row = run_and_record_outcome(
        spec_path,
        batch_path,
        outcome_path,
        scheduler,
        recover=True,
    )

    assert row["status"] == "success"
    assert row["job_id"] == "417"
    assert json.loads(outcome_path.read_text(encoding="utf-8")) == row
    with pytest.raises(FileExistsError):
        run_and_record_outcome(spec_path, batch_path, outcome_path, scheduler, recover=True)
