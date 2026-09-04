from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from pathlib import Path
from threading import Barrier

import pytest

from lab.campaigns.slurm_controller import DuplicateSubmission, SlurmController
from lab.campaigns.slurm_spec import SlurmAccounting, SlurmJob, SlurmJobSpec, SlurmTerminal
from lab.tests.slurm_fixtures import FakeScheduler, slurm_spec


def test_recovery_rejects_drift_from_the_attempted_spec(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    original = slurm_spec(tmp_path, batch)
    control_root = tmp_path / "control"

    class CrashAfterAcceptance(FakeScheduler):
        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            raise SystemExit("controller exited after scheduler acceptance")

    with pytest.raises(SystemExit):
        SlurmController(CrashAfterAcceptance(original.result_path), control_root=control_root).run(original, batch)

    class RecoveryScheduler(FakeScheduler):
        def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]:
            return (self.job,)

    drifted = replace(original, source_sha256="b" * 64)
    scheduler = RecoveryScheduler(original.result_path)

    with pytest.raises(RuntimeError, match="(?:attempt identity|nonce reservation) mismatch"):
        SlurmController(scheduler, control_root=control_root).recover(drifted, batch)

    assert scheduler.released == []


def test_recovery_replays_a_persisted_terminal_without_scheduler_mutation(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    control_root = tmp_path / "control"
    SlurmController(FakeScheduler(spec.result_path), control_root=control_root).run(spec, batch)

    class NoMutationScheduler(FakeScheduler):
        def inspect(self, job_id: str) -> SlurmJob:
            raise AssertionError("persisted terminal recovery must not inspect Slurm")

        def release(self, job_id: str) -> None:
            raise AssertionError("persisted terminal recovery must not release Slurm")

        def terminal(self, job_id: str):
            raise AssertionError("persisted terminal recovery must not poll Slurm")

    scheduler = NoMutationScheduler(spec.result_path)
    terminal = SlurmController(scheduler, control_root=control_root).recover(spec, batch)

    assert terminal.job_id == "417"
    assert terminal.state == "COMPLETED"
    assert terminal.exit_code == "0:0"
    assert scheduler.submissions == 0


def test_shared_nonce_reservation_allows_only_one_cross_directory_submit(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    first_spec = slurm_spec(tmp_path / "first", batch)
    second_spec = replace(
        slurm_spec(tmp_path / "second", batch),
        task_id=first_spec.task_id,
        submission_nonce=first_spec.submission_nonce,
        job_name=first_spec.job_name,
    )
    barrier = Barrier(2)

    class RacingScheduler(FakeScheduler):
        def live_user(self) -> str:
            return "test-user"

        def nonce_exists(self, user: str, nonce: str) -> bool:
            barrier.wait(timeout=2)
            return False

    schedulers = (RacingScheduler(first_spec.result_path), RacingScheduler(second_spec.result_path))
    specs = (first_spec, second_spec)
    control_root = tmp_path / "control"

    def invoke(index: int) -> object:
        try:
            return SlurmController(schedulers[index], control_root=control_root).run(specs[index], batch)
        except Exception as error:
            return error

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = tuple(pool.map(invoke, range(2)))

    assert sum(scheduler.submissions for scheduler in schedulers) == 1
    assert sum(isinstance(outcome, DuplicateSubmission) for outcome in outcomes) == 1


def test_terminal_replay_must_match_the_durable_job_identity(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    control_root = tmp_path / "control"
    SlurmController(FakeScheduler(spec.result_path), control_root=control_root).run(spec, batch)
    terminal_path = spec.campaign_dir / "terminal.json"
    terminal_row = terminal_path.read_text(encoding="utf-8").replace('"job_id": "417"', '"job_id": "999"')
    terminal_path.write_text(terminal_row, encoding="utf-8")

    class NoSchedulerCalls(FakeScheduler):
        def live_cluster(self) -> str:
            return spec.cluster

        def live_user(self) -> str:
            return spec.user

        def inspect(self, job_id: str) -> SlurmJob:
            raise AssertionError("corrupt terminal replay must not inspect Slurm")

        def terminal(self, job_id: str):
            raise AssertionError("corrupt terminal replay must not query accounting")

    with pytest.raises(RuntimeError, match="terminal identity mismatch"):
        SlurmController(NoSchedulerCalls(spec.result_path), control_root=control_root).recover(spec, batch)


def test_returned_job_id_is_durable_before_scheduler_inspection(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)

    class InspectionFailure(FakeScheduler):
        def inspect(self, job_id: str) -> SlurmJob:
            submission = json.loads((spec.campaign_dir / "submission.json").read_text(encoding="utf-8"))
            assert submission == {
                **spec.identity(job_id),
                "schema": "learn2design.slurm-submission.v1",
                "acknowledgement": "sbatch",
            }
            raise RuntimeError("inspection unavailable")

    scheduler = InspectionFailure(spec.result_path)
    with pytest.raises(RuntimeError, match="inspection unavailable"):
        SlurmController(scheduler, control_root=tmp_path / "control").run(spec, batch)

    assert scheduler.cancelled == []
    assert json.loads((spec.campaign_dir / "failure.json").read_text(encoding="utf-8"))["job_id"] == "417"


def test_rollback_intent_precedes_cancel_and_cancel_errors_do_not_mask_root_cause(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)

    class LostCancelAck(FakeScheduler):
        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            job_id = super().submit_held(spec, batch)
            (spec.campaign_dir / "identity.json").mkdir()
            return job_id

        def cancel(self, job_id: str) -> None:
            assert (spec.campaign_dir / "rollback.json").is_file()
            self.cancelled.append(job_id)
            raise RuntimeError("cancel acknowledgement lost")

        def terminal(self, job_id: str) -> SlurmTerminal:
            return SlurmTerminal(job_id=job_id, state="CANCELLED", exit_code="0:15", elapsed="00:00:01")

    scheduler = LostCancelAck(spec.result_path)
    with pytest.raises(OSError) as raised:
        SlurmController(scheduler, control_root=tmp_path / "control").run(spec, batch)

    assert "cancel acknowledgement lost" not in str(raised.value)
    assert scheduler.cancelled == ["417"]
    assert (spec.campaign_dir / "rollback-confirmed.json").is_file()
    failure = json.loads((spec.campaign_dir / "failure.json").read_text(encoding="utf-8"))
    assert failure["cleanup_status"] == "confirmed"


def test_recovery_uses_exact_terminal_accounting_when_scontrol_aged_out(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    control_root = tmp_path / "control"

    class LostReleaseAck(FakeScheduler):
        def release(self, job_id: str) -> None:
            self.released.append(job_id)
            self.result_path.write_text('{"status":"success"}\n', encoding="utf-8")
            raise RuntimeError("release acknowledgement lost")

    with pytest.raises(RuntimeError, match="release acknowledgement lost"):
        SlurmController(LostReleaseAck(spec.result_path), control_root=control_root).run(spec, batch)

    class AccountingOnly(FakeScheduler):
        def accounting(self, job_id: str) -> SlurmAccounting:
            return SlurmAccounting(
                job_id=job_id,
                cluster=spec.cluster,
                user=spec.user,
                account=spec.account,
                partition=spec.partition,
                qos=spec.qos,
                job_name=spec.job_name,
                state="COMPLETED",
                exit_code="0:0",
                elapsed="00:00:03",
            )

        def inspect(self, job_id: str) -> SlurmJob:
            raise AssertionError("terminal accounting recovery must not require scontrol")

        def terminal(self, job_id: str) -> SlurmTerminal:
            raise AssertionError("one-shot terminal accounting must not be polled again")

    terminal = SlurmController(AccountingOnly(spec.result_path), control_root=control_root).recover(spec, batch)

    assert terminal.state == "COMPLETED"
    assert (spec.campaign_dir / "terminal.json").is_file()


def test_explicit_recovery_resumes_an_unverified_inspection_failure_without_sbatch(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    control_root = tmp_path / "control"

    class TransientInspection(FakeScheduler):
        def inspect(self, job_id: str) -> SlurmJob:
            raise RuntimeError("scontrol temporarily unavailable")

    with pytest.raises(RuntimeError, match="temporarily unavailable"):
        SlurmController(TransientInspection(spec.result_path), control_root=control_root).run(spec, batch)

    recovery = FakeScheduler(spec.result_path)
    terminal = SlurmController(recovery, control_root=control_root).recover(spec, batch)

    assert terminal.state == "COMPLETED"
    assert recovery.submissions == 0
    assert recovery.released == ["417"]


def test_submission_only_terminal_accounting_cannot_synthesize_verified_identity(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    control_root = tmp_path / "control"

    class TransientInspection(FakeScheduler):
        def inspect(self, job_id: str) -> SlurmJob:
            raise RuntimeError("scontrol temporarily unavailable")

    with pytest.raises(RuntimeError, match="temporarily unavailable"):
        SlurmController(TransientInspection(spec.result_path), control_root=control_root).run(spec, batch)

    class TerminalWithoutIdentity(FakeScheduler):
        def accounting(self, job_id: str) -> SlurmAccounting:
            return SlurmAccounting(
                job_id,
                spec.cluster,
                spec.user,
                spec.account,
                spec.partition,
                spec.qos,
                spec.job_name,
                "CANCELLED",
                "0:15",
                "00:00:01",
            )

        def inspect(self, job_id: str) -> SlurmJob:
            raise AssertionError("terminal unverified job must be quarantined")

    with pytest.raises(RuntimeError, match="terminal accounting exists without verified identity"):
        SlurmController(TerminalWithoutIdentity(spec.result_path), control_root=control_root).recover(spec, batch)

    assert not (spec.campaign_dir / "identity.json").exists()


def test_submission_persistence_failure_verifies_after_intent_then_rolls_back(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)

    class SubmissionPersistenceFailure(FakeScheduler):
        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            job_id = super().submit_held(spec, batch)
            (spec.campaign_dir / "submission.json").mkdir()
            return job_id

        def inspect(self, job_id: str) -> SlurmJob:
            assert (spec.campaign_dir / "rollback.json").is_file()
            return super().inspect(job_id)

        def terminal(self, job_id: str) -> SlurmTerminal:
            return SlurmTerminal(job_id, "CANCELLED", "0:15", "00:00:01")

    scheduler = SubmissionPersistenceFailure(spec.result_path)
    with pytest.raises(OSError):
        SlurmController(scheduler, control_root=tmp_path / "control").run(spec, batch)

    assert scheduler.released == []
    assert scheduler.cancelled == ["417"]
    assert (spec.campaign_dir / "rollback-confirmed.json").is_file()
