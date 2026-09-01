from __future__ import annotations

import pytest

from lab.campaigns import remote_tasks
from lab.campaigns.remote_tasks import (
    RemoteState,
    RemoteResultInvalid,
    RemoteResourceLost,
    RemoteTaskSpec,
    RemoteTaskDeadlineExceeded,
    RemoteWorkerFailed,
    ResourceStatus,
    TransportError,
    run_detached_task,
)


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


class _ResetAfterSubmitClient:
    def __init__(self) -> None:
        self.submit_calls = 0
        self.physical_launches = 0
        self.states = iter(("running", "success"))

    def submit(self, spec: RemoteTaskSpec) -> RemoteState:
        self.submit_calls += 1
        if self.physical_launches == 0:
            self.physical_launches = 1
            raise TransportError("connection reset after remote launch")
        return RemoteState(spec.task_id, "running", pid=123)

    def inspect(self, task_id: str) -> RemoteState:
        return RemoteState(task_id, next(self.states), pid=123, exit_code=0)

    def fetch_result(self, spec: RemoteTaskSpec) -> dict:
        return {"task_id": spec.task_id, "status": "success"}

    def resource_status(self) -> ResourceStatus:
        return ResourceStatus.RUNNING


def _spec() -> RemoteTaskSpec:
    return RemoteTaskSpec(
        task_id="topology319-parallel8",
        command=("python", "-m", "runner"),
        cwd="/workspace/Learn2Design-2026",
        env={"PYTHONPATH": "/workspace/Learn2Design-2026"},
        result_path="/workspace/results/row.json",
        deadline_seconds=60,
    )


def test_transport_reset_after_submit_reconnects_without_relaunching() -> None:
    clock, client = _Clock(), _ResetAfterSubmitClient()
    row = run_detached_task(
        client,
        _spec(),
        validate=lambda result: result["status"] == "success",
        monotonic=clock.monotonic,
        sleep=clock.sleep,
        poll_seconds=1,
    )
    assert row["task_id"] == "topology319-parallel8"
    assert client.submit_calls == 2
    assert client.physical_launches == 1


def test_terminal_result_validation_failure_is_typed_for_safe_cleanup() -> None:
    clock, client = _Clock(), _ResetAfterSubmitClient()
    client.submit_calls = 1
    client.physical_launches = 1
    client.states = iter(("success",))
    with pytest.raises(RemoteResultInvalid) as captured:
        run_detached_task(
            client,
            _spec(),
            validate=lambda row: (_ for _ in ()).throw(ValueError("source mismatch")),
            monotonic=clock.monotonic,
            sleep=clock.sleep,
            poll_seconds=1,
        )
    assert captured.value.cleanup_permitted is True


def test_poll_and_fetch_transport_resets_recover_the_same_terminal_row() -> None:
    class ResettingClient:
        physical_launches = 1

        def __init__(self) -> None:
            self.inspect_calls = 0
            self.fetch_calls = 0

        def submit(self, spec: RemoteTaskSpec) -> RemoteState:
            return RemoteState(spec.task_id, "running", pid=7)

        def inspect(self, task_id: str) -> RemoteState:
            self.inspect_calls += 1
            if self.inspect_calls == 1:
                raise TransportError("poll reset")
            return RemoteState(task_id, "success", pid=7, exit_code=0)

        def fetch_result(self, spec: RemoteTaskSpec) -> dict:
            self.fetch_calls += 1
            if self.fetch_calls == 1:
                raise TransportError("rsync reset")
            return {"task_id": spec.task_id, "status": "success"}

        def resource_status(self) -> ResourceStatus:
            return ResourceStatus.RUNNING

    clock, client = _Clock(), ResettingClient()
    row = run_detached_task(
        client,
        _spec(),
        validate=lambda result: result["status"] == "success",
        monotonic=clock.monotonic,
        sleep=clock.sleep,
        poll_seconds=1,
    )
    assert row["status"] == "success"
    assert client.physical_launches == 1
    assert client.inspect_calls == 3
    assert client.fetch_calls == 2


def test_controller_rejects_state_for_a_different_task_identity() -> None:
    clock, client = _Clock(), _ResetAfterSubmitClient()
    client.submit_calls = 1
    client.physical_launches = 1
    client.inspect = lambda task_id: RemoteState("different-task", "success", pid=123, exit_code=0)
    with pytest.raises(RemoteResultInvalid, match="task identity"):
        run_detached_task(
            client,
            _spec(),
            validate=lambda row: True,
            monotonic=clock.monotonic,
            sleep=clock.sleep,
            poll_seconds=1,
        )


@pytest.mark.parametrize(
    ("mode", "expected_error"),
    (
        ("worker_failed", RemoteWorkerFailed),
        ("resource_absent", RemoteResourceLost),
        ("recovery_deadline", RemoteTaskDeadlineExceeded),
    ),
)
def test_terminal_failure_modes_are_typed_and_permit_exact_cleanup(mode: str, expected_error: type[Exception]) -> None:
    class FailureClient:
        def submit(self, spec: RemoteTaskSpec) -> RemoteState:
            if mode == "resource_absent":
                raise TransportError("connection lost")
            return RemoteState(spec.task_id, "running", pid=8)

        def inspect(self, task_id: str) -> RemoteState:
            if mode == "worker_failed":
                return RemoteState(task_id, "failed", pid=8, exit_code=2, error="worker exit 2")
            raise TransportError("still unavailable")

        def fetch_result(self, spec: RemoteTaskSpec) -> dict:
            raise AssertionError("failure mode must not fetch a result")

        def resource_status(self) -> ResourceStatus:
            return ResourceStatus.ABSENT if mode == "resource_absent" else ResourceStatus.RUNNING

    clock = _Clock()
    with pytest.raises(expected_error) as captured:
        run_detached_task(
            FailureClient(),
            _spec(),
            validate=lambda row: True,
            monotonic=clock.monotonic,
            sleep=clock.sleep,
            poll_seconds=20,
        )
    assert captured.value.cleanup_permitted is True


def test_resource_identity_mismatch_fails_closed_without_cleanup_permission() -> None:
    class MismatchedResourceClient(_ResetAfterSubmitClient):
        def resource_status(self) -> ResourceStatus:
            return ResourceStatus.MISMATCH

    with pytest.raises(remote_tasks.RemoteResourceMismatch) as captured:
        run_detached_task(MismatchedResourceClient(), _spec(), validate=lambda row: True)
    assert captured.value.cleanup_permitted is False
