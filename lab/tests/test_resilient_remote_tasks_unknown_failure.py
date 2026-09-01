from __future__ import annotations

import pytest

from lab.campaigns.remote_tasks import (
    RemoteState,
    RemoteTaskSpec,
    RemoteWorkerFailed,
    ResourceStatus,
    TransportError,
)
from lab.campaigns.resilient_remote_tasks import run_resilient_task


class _Clock:
    now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


class _UnknownFailureClient:
    fetch_calls = 0

    def resource_status(self) -> ResourceStatus:
        return ResourceStatus.RUNNING

    def submit(self, spec: RemoteTaskSpec) -> RemoteState:
        return RemoteState(spec.task_id, "running", pid=7)

    def inspect(self, task_id: str) -> RemoteState:
        return RemoteState(task_id, "failed", pid=7, error="TimeoutExpired: worker timed out")

    def fetch_result(self, spec: RemoteTaskSpec) -> dict:
        self.fetch_calls += 1
        raise TransportError("artifact unavailable")


class _RunningWithCompleteResultClient:
    fetch_calls = 0

    def resource_status(self) -> ResourceStatus:
        return ResourceStatus.RUNNING

    def submit(self, spec: RemoteTaskSpec) -> RemoteState:
        return RemoteState(spec.task_id, "running", pid=7)

    def inspect(self, task_id: str) -> RemoteState:
        return RemoteState(task_id, "running", pid=7)

    def fetch_result(self, spec: RemoteTaskSpec) -> dict:
        self.fetch_calls += 1
        return {"status": "success", "task_id": spec.task_id}


def test_unknown_failure_artifact_state_denies_cleanup_after_fetch_exhaustion() -> None:
    spec = RemoteTaskSpec("task", ("python", "runner.py"), "/workspace", {}, "/row.json", 10)
    client, clock = _UnknownFailureClient(), _Clock()

    with pytest.raises(RemoteWorkerFailed, match="recovery deadline exceeded") as captured:
        run_resilient_task(
            client,
            spec,
            validate=lambda _row: True,
            monotonic=clock.monotonic,
            sleep=clock.sleep,
            poll_seconds=1,
            recovery_seconds=2,
        )

    assert captured.value.cleanup_permitted is False
    assert client.fetch_calls == 2


def test_deadline_reconciliation_fetches_a_complete_row_before_terminal_state() -> None:
    spec = RemoteTaskSpec("task", ("python", "runner.py"), "/workspace", {}, "/row.json", 2)
    client, clock = _RunningWithCompleteResultClient(), _Clock()

    row = run_resilient_task(
        client,
        spec,
        validate=lambda value: value.get("status") == "success",
        monotonic=clock.monotonic,
        sleep=clock.sleep,
        poll_seconds=1,
        recovery_seconds=2,
    )

    assert row == {"status": "success", "task_id": "task"}
    assert client.fetch_calls == 1
