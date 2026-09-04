from __future__ import annotations

import hashlib
import json
from pathlib import Path
import fcntl

import pytest

from lab.campaigns.slurm_controller import (
    ControllerBusy,
    DuplicateSubmission,
    SlurmJobFailed,
    SubmissionAcknowledgementLost,
)
from lab.campaigns.slurm_cli import run_and_record_outcome, run_from_files
from lab.campaigns.slurm_spec import SlurmJob, SlurmJobSpec, SlurmTerminal
from lab.tests.slurm_fixtures import FakeScheduler, slurm_controller as _controller, slurm_spec as _spec


def test_held_job_is_persisted_before_exact_release_and_terminal_result(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)
    scheduler = FakeScheduler(spec.result_path)

    terminal = _controller(tmp_path, scheduler).run(spec, batch)

    identity = json.loads((spec.campaign_dir / "identity.json").read_text(encoding="utf-8"))
    assert identity["job_id"] == "417"
    assert identity["user"] == "test-user"
    assert identity["script_sha256"] == hashlib.sha256(batch).hexdigest()
    assert scheduler.submissions == 1
    assert scheduler.released == ["417"]
    assert scheduler.cancelled == []
    assert terminal.state == "COMPLETED"
    terminal_row = json.loads((spec.campaign_dir / "terminal.json").read_text())
    assert terminal_row["schema"] == "learn2design.slurm-terminal.v1"
    assert terminal_row["result_sha256"] == hashlib.sha256(spec.result_path.read_bytes()).hexdigest()


def test_lost_submit_ack_recovers_one_held_job_without_resubmitting(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    class LostAckScheduler(FakeScheduler):
        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            self.submissions += 1
            raise SubmissionAcknowledgementLost("response disappeared after acceptance")

        def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]:
            assert (user, nonce) == ("test-user", "smoke-nonce")
            return (self.job,)

    scheduler = LostAckScheduler(spec.result_path)

    terminal = _controller(tmp_path, scheduler).run(spec, batch)

    assert terminal.state == "COMPLETED"
    assert scheduler.submissions == 1
    assert scheduler.released == ["417"]


def test_identity_persistence_failure_rolls_back_only_the_held_job(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    class LedgerFailureScheduler(FakeScheduler):
        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            job_id = super().submit_held(spec, batch)
            (spec.campaign_dir / "identity.json").mkdir()
            return job_id

    scheduler = LedgerFailureScheduler(spec.result_path)

    with pytest.raises(OSError):
        _controller(tmp_path, scheduler).run(spec, batch)

    assert scheduler.cancelled == ["417"]
    assert scheduler.released == []
    failure = json.loads((spec.campaign_dir / "failure.json").read_text(encoding="utf-8"))
    assert failure["schema"] == "learn2design.slurm-failure.v1"
    assert failure["job_id"] == "417"
    assert failure["phase"] == "before-release"


def test_user_mismatch_quarantines_without_release_or_cancellation(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)
    scheduler = FakeScheduler(spec.result_path)
    scheduler.job = SlurmJob(
        **{**scheduler.job.__dict__, "user": "different-user"},
    )

    with pytest.raises(RuntimeError, match="user mismatch"):
        _controller(tmp_path, scheduler).run(spec, batch)

    assert scheduler.released == []
    assert scheduler.cancelled == []
    failure = json.loads((spec.campaign_dir / "failure.json").read_text(encoding="utf-8"))
    assert failure["phase"] == "identity-quarantine"
    assert failure["job_id"] == "417"


def test_scheduler_inspection_failure_quarantines_without_blind_cancellation(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    class InspectionFailureScheduler(FakeScheduler):
        def inspect(self, job_id: str) -> SlurmJob:
            raise RuntimeError("unsupported scheduler field")

    scheduler = InspectionFailureScheduler(spec.result_path)

    with pytest.raises(RuntimeError, match="unsupported scheduler field"):
        _controller(tmp_path, scheduler).run(spec, batch)

    assert scheduler.cancelled == []
    assert scheduler.released == []
    row = json.loads((spec.campaign_dir / "failure.json").read_text(encoding="utf-8"))
    assert row["schema"] == "learn2design.slurm-failure.v1"
    assert row["phase"] == "scheduler-inspect"
    assert row["job_id"] == "417"
    assert row["cleanup_status"] == "not-attempted-unverified"


def test_duplicate_invocation_fails_before_a_second_submission(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)
    first = FakeScheduler(spec.result_path)
    _controller(tmp_path, first).run(spec, batch)
    second = FakeScheduler(spec.result_path)

    with pytest.raises(DuplicateSubmission):
        _controller(tmp_path, second).run(spec, batch)

    assert second.submissions == 0
    assert second.released == []


def test_scheduler_nonce_collision_fails_before_attempt_or_submission(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    class ExistingNonceScheduler(FakeScheduler):
        def nonce_exists(self, user: str, nonce: str) -> bool:
            return True

    scheduler = ExistingNonceScheduler(spec.result_path)

    with pytest.raises(DuplicateSubmission, match="nonce"):
        _controller(tmp_path, scheduler).run(spec, batch)

    assert scheduler.submissions == 0
    assert not (spec.campaign_dir / "attempt.json").exists()


def test_task_lock_fails_without_waiting_or_submitting(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)
    spec.campaign_dir.mkdir(parents=True, mode=0o700)
    lock_path = spec.campaign_dir / ".controller.lock"
    scheduler = FakeScheduler(spec.result_path)

    with lock_path.open("a+") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(ControllerBusy):
            _controller(tmp_path, scheduler).run(spec, batch)

    assert scheduler.submissions == 0


def test_controller_crash_recovers_the_same_held_job_without_sbatch(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    class CrashAfterAcceptance(FakeScheduler):
        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            self.submissions += 1
            raise SystemExit("controller process died after Slurm accepted the job")

    with pytest.raises(SystemExit):
        _controller(tmp_path, CrashAfterAcceptance(spec.result_path)).run(spec, batch)

    class RecoveryScheduler(FakeScheduler):
        def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]:
            return (self.job,)

    recovery = RecoveryScheduler(spec.result_path)
    terminal = _controller(tmp_path, recovery).recover(spec, batch)

    assert terminal.state == "COMPLETED"
    assert recovery.submissions == 0
    assert recovery.released == ["417"]


def test_lost_release_ack_recovers_running_job_without_second_release(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    class LostReleaseAck(FakeScheduler):
        def release(self, job_id: str) -> None:
            self.released.append(job_id)
            self.job = SlurmJob(**{**self.job.__dict__, "state": "RUNNING", "held": False})
            self.result_path.write_text('{"status":"success"}\n', encoding="utf-8")
            raise RuntimeError("release response disappeared")

    scheduler = LostReleaseAck(spec.result_path)

    with pytest.raises(RuntimeError, match="release response disappeared"):
        _controller(tmp_path, scheduler).run(spec, batch)

    assert (spec.campaign_dir / "identity.json").is_file()
    assert not (spec.campaign_dir / "terminal.json").exists()
    terminal = _controller(tmp_path, scheduler).recover(spec, batch)

    assert terminal.state == "COMPLETED"
    assert scheduler.submissions == 1
    assert scheduler.released == ["417"]


def test_slurm_spec_round_trips_frozen_json(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    restored = SlurmJobSpec.from_dict(spec.as_dict())

    assert restored == spec
    restored.validate()
    with pytest.raises(ValueError, match="job_name"):
        SlurmJobSpec.from_dict(spec.as_dict() | {"job_name": "different"})


def test_file_interface_runs_the_frozen_spec_and_exact_batch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)
    spec_path, batch_path = tmp_path / "spec.json", tmp_path / "job.sbatch"
    spec_path.write_text(json.dumps(spec.as_dict()), encoding="utf-8")
    batch_path.write_bytes(batch)
    monkeypatch.setenv("WORK", str(tmp_path / "work"))

    terminal = run_from_files(spec_path, batch_path, FakeScheduler(spec.result_path))

    assert terminal.state == "COMPLETED"
    assert (spec.campaign_dir / "terminal.json").is_file()


def test_file_interface_records_an_immutable_controller_outcome(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)
    spec_path, batch_path, outcome_path = tmp_path / "spec.json", tmp_path / "job.sbatch", tmp_path / "outcome.json"
    spec_path.write_text(json.dumps(spec.as_dict()), encoding="utf-8")
    batch_path.write_bytes(batch)
    monkeypatch.setenv("WORK", str(tmp_path / "work"))

    row = run_and_record_outcome(
        spec_path,
        batch_path,
        outcome_path,
        FakeScheduler(spec.result_path),
    )

    assert row["schema"] == "learn2design.slurm-controller-outcome.v1"
    assert row["status"] == "success"
    assert row["task_id"] == "smoke-task"
    assert row["cluster"] == "test-cluster"
    assert row["job_id"] == "417"
    assert row["result_sha256"] == hashlib.sha256(spec.result_path.read_bytes()).hexdigest()
    assert json.loads(outcome_path.read_text(encoding="utf-8")) == row
    with pytest.raises(FileExistsError):
        run_and_record_outcome(spec_path, batch_path, outcome_path, FakeScheduler(spec.result_path))


def test_failed_released_job_preserves_terminal_accounting_without_relaunch(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    class FailedScheduler(FakeScheduler):
        def release(self, job_id: str) -> None:
            self.released.append(job_id)

        def terminal(self, job_id: str) -> SlurmTerminal:
            return SlurmTerminal(job_id=job_id, state="FAILED", exit_code="1:0", elapsed="00:00:02")

    scheduler = FailedScheduler(spec.result_path)

    with pytest.raises(SlurmJobFailed, match="FAILED"):
        _controller(tmp_path, scheduler).run(spec, batch)

    row = json.loads((spec.campaign_dir / "terminal.json").read_text(encoding="utf-8"))
    assert row["state"] == "FAILED"
    assert row["exit_code"] == "1:0"
    assert row["result_sha256"] is None
    assert scheduler.submissions == 1
