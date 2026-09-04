from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from lab.campaigns.remote_tasks import (
    RemoteResourceLost,
    RemoteResourceMismatch,
    RemoteResultInvalid,
    RemoteState,
    RemoteTaskDeadlineExceeded,
    RemoteTaskSpec,
    RemoteWorkerFailed,
    ResourceStatus,
    TransportError,
)
from lab.campaigns.mlcloud_resilient_tasks import run_resilient_task as run_mlcloud_resilient_task
from lab.campaigns.resilient_remote_tasks import DurableRemoteWorkerFailed, run_resilient_task
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def _spec(*, deadline_seconds: float = 10) -> RemoteTaskSpec:
    return RemoteTaskSpec(
        task_id="resilient-task",
        command=("python", "-m", "runner"),
        cwd="/workspace/project",
        env={},
        result_path="/workspace/results/row.json",
        deadline_seconds=deadline_seconds,
    )


class _Client:
    def __init__(
        self,
        *,
        states: tuple[str, ...] = ("success",),
        statuses: tuple[ResourceStatus, ...] = (),
        fetches: tuple[dict | Exception, ...] = ({"status": "success"},),
    ) -> None:
        self.states = states
        self.statuses = statuses
        self.fetches = fetches
        self.submit_calls = 0
        self.inspect_calls = 0
        self.fetch_calls = 0
        self.status_calls = 0
        self.events: list[str] = []

    def resource_status(self) -> ResourceStatus:
        self.events.append("identity")
        call, self.status_calls = self.status_calls, self.status_calls + 1
        return self.statuses[call] if call < len(self.statuses) else ResourceStatus.RUNNING

    def submit(self, spec: RemoteTaskSpec) -> RemoteState:
        self.events.append("submit")
        self.submit_calls += 1
        return RemoteState(spec.task_id, "running", pid=7)

    def inspect(self, task_id: str) -> RemoteState:
        self.events.append("inspect")
        call, self.inspect_calls = self.inspect_calls, self.inspect_calls + 1
        status = self.states[min(call, len(self.states) - 1)]
        error = "result_exists=True" if status == "failed" else None
        return RemoteState(task_id, status, pid=7, exit_code=1 if error else 0, error=error)

    def fetch_result(self, spec: RemoteTaskSpec) -> dict:
        self.events.append("fetch")
        call, self.fetch_calls = self.fetch_calls, self.fetch_calls + 1
        outcome = self.fetches[min(call, len(self.fetches) - 1)]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def _run_timed(client: _Client, clock: _Clock, *, deadline_seconds: float = 10) -> dict:
    return run_resilient_task(
        client,
        _spec(deadline_seconds=deadline_seconds),
        validate=lambda result: True,
        monotonic=clock.monotonic,
        sleep=clock.sleep,
        poll_seconds=1,
        recovery_seconds=2,
    )


def test_exact_resource_identity_precedes_every_remote_operation() -> None:
    client = _Client()
    row = run_resilient_task(client, _spec(), validate=lambda result: True)

    assert row["status"] == "success"
    assert client.events == ["identity", "submit", "identity", "inspect", "identity", "fetch"]


@pytest.mark.parametrize("phase", range(3), ids=("submit", "inspect", "fetch"))
@pytest.mark.parametrize(
    ("status", "error_type"),
    ((ResourceStatus.MISMATCH, RemoteResourceMismatch), (ResourceStatus.ABSENT, RemoteResourceLost)),
)
def test_identity_change_prevents_the_next_remote_operation(
    phase: int, status: ResourceStatus, error_type: type[Exception]
) -> None:
    statuses = [ResourceStatus.RUNNING] * 3
    statuses[phase] = status
    client = _Client(statuses=tuple(statuses))

    with pytest.raises(error_type) as captured:
        run_resilient_task(client, _spec(), validate=lambda result: True)

    assert [event for event in client.events if event != "identity"] == [
        "submit",
        "inspect",
        "fetch",
    ][:phase]
    if status is ResourceStatus.MISMATCH:
        assert captured.value.cleanup_permitted is False


@pytest.mark.parametrize(
    "message",
    (
        "remote/local result hash mismatch",
        "remote result is not valid JSON",
        "existing local result differs from remote",
    ),
)
@pytest.mark.parametrize("state", ("success", "failed"))
def test_invalid_fetched_artifacts_deny_cleanup(message: str, state: str) -> None:
    with pytest.raises(RemoteResultInvalid, match=message) as captured:
        run_resilient_task(
            _Client(states=(state,), fetches=(RemoteResultInvalid(message),)),
            _spec(),
            validate=lambda result: True,
        )

    assert captured.value.cleanup_permitted is False


def test_result_validator_rejection_denies_cleanup() -> None:
    with pytest.raises(RemoteResultInvalid, match="failed validation") as captured:
        run_resilient_task(_Client(), _spec(), validate=lambda result: False)
    assert captured.value.cleanup_permitted is False


def test_task_identity_validation_failure_denies_cleanup() -> None:
    class WrongTaskClient(_Client):
        def inspect(self, task_id: str) -> RemoteState:
            return RemoteState("different-task", "success", pid=7, exit_code=0)

    with pytest.raises(RemoteResultInvalid, match="task identity") as captured:
        run_resilient_task(WrongTaskClient(), _spec(), validate=lambda result: True)
    assert captured.value.cleanup_permitted is False


def test_failure_artifact_recovery_exhaustion_denies_cleanup() -> None:
    clock = _Clock()
    client = _Client(states=("failed",), fetches=(TransportError("artifact unavailable"),))
    with pytest.raises(RemoteWorkerFailed, match="recovery deadline exceeded") as captured:
        _run_timed(client, clock)

    assert captured.value.cleanup_permitted is False
    assert client.submit_calls == 1


def test_worker_reported_missing_failure_artifact_denies_cleanup() -> None:
    class NoArtifactClient(_Client):
        def inspect(self, task_id: str) -> RemoteState:
            self.inspect_calls += 1
            return RemoteState(
                task_id,
                "failed",
                pid=7,
                exit_code=137,
                error="exit=137 result_exists=False",
            )

    clock = _Clock()
    client = NoArtifactClient(fetches=(TransportError("artifact absent"),))

    with pytest.raises(RemoteWorkerFailed, match="no durable failure artifact") as captured:
        _run_timed(client, clock)

    assert captured.value.cleanup_permitted is False


def test_deadline_reconciles_and_refetches_a_terminal_success_without_relaunching() -> None:
    clock = _Clock()
    client = _Client(
        states=("running", "success"),
        fetches=(TransportError("result fetch reset"), {"status": "success"}),
    )
    row = _run_timed(client, clock, deadline_seconds=1)

    assert row["status"] == "success"
    assert client.submit_calls == 1
    assert client.inspect_calls == 3
    assert client.fetch_calls == 2


def test_deadline_preserves_a_terminal_failure_without_relaunching() -> None:
    failure = {"status": "failed", "error_type": "RuntimeError", "error": "late failure"}
    clock = _Clock()
    client = _Client(states=("running", "failed"), fetches=(failure,))

    with pytest.raises(RemoteWorkerFailed, match="RuntimeError: late failure") as captured:
        _run_timed(client, clock, deadline_seconds=1)

    assert captured.value.failure_result == failure
    assert client.submit_calls == 1
    assert client.inspect_calls == 2


def test_deadline_reconciliation_exhaustion_denies_cleanup_without_relaunching() -> None:
    clock = _Clock()
    client = _Client(states=("running",), fetches=(TransportError("result unavailable"),))

    with pytest.raises(RemoteTaskDeadlineExceeded, match="reconciliation deadline") as captured:
        _run_timed(client, clock, deadline_seconds=1)

    assert captured.value.cleanup_permitted is False
    assert client.submit_calls == 1
    assert client.inspect_calls == 3


def test_failed_worker_fetches_durable_failure_row_before_cleanup(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[2]
    remote_result = tmp_path / "remote-failure.json"
    local_result = tmp_path / "local-failure.json"
    failure = {
        "status": "failed",
        "error_type": "MemoryError",
        "error": "parallel32 allocation failed",
    }

    def local_transport(argv: list[str], timeout: float) -> str:
        if argv[0] == "rsync":
            remote_path = argv[-2].split(":", maxsplit=1)[1]
            shutil.copy2(remote_path, argv[-1])
            return ""
        completed = subprocess.run(
            ["bash", "-lc", argv[-1]],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
        )
        return completed.stdout.strip()

    script = (
        "import json,pathlib;"
        f"pathlib.Path({str(remote_result)!r}).write_text(json.dumps({failure!r}));"
        "raise SystemExit(1)"
    )
    spec = RemoteTaskSpec(
        task_id="durable-failure-task",
        command=(sys.executable, "-c", script),
        cwd=str(root),
        env={"PYTHONPATH": str(root)},
        result_path=str(remote_result),
        deadline_seconds=10,
    )
    client = SshRemoteTaskClient(
        info={"ssh": {"ip": "local-fixture", "port": 22}},
        key=tmp_path / "key",
        remote_python=sys.executable,
        remote_root=str(root),
        task_root=str(tmp_path / "tasks"),
        local_result=local_result,
        resource_status=lambda: ResourceStatus.RUNNING,
        command_runner=local_transport,
    )

    with pytest.raises(RemoteWorkerFailed, match="MemoryError: parallel32 allocation failed") as captured:
        run_resilient_task(client, spec, validate=lambda row: row["status"] == "success", poll_seconds=0.02)

    assert json.loads(local_result.read_text(encoding="utf-8")) == failure
    assert captured.value.failure_result == failure
    assert (
        hashlib.sha256(local_result.read_bytes()).hexdigest() == hashlib.sha256(remote_result.read_bytes()).hexdigest()
    )


def test_failure_artifact_fetch_reconnects_without_relaunching() -> None:
    failure = {"status": "failed", "error_type": "RuntimeError", "error": "recorded cause"}
    clock = _Clock()
    client = _Client(
        states=("failed",),
        fetches=(TransportError("connection reset while fetching failure row"), failure),
    )
    with pytest.raises(RemoteWorkerFailed, match="RuntimeError: recorded cause") as captured:
        _run_timed(client, clock)
    assert captured.value.failure_result == failure
    assert client.fetch_calls == 2


def test_worker_exit_ambiguity_accepts_a_valid_durable_success_artifact() -> None:
    client = _Client(
        states=("failed",),
        fetches=({"status": "success", "result_sha256": "a" * 64},),
    )

    row = run_mlcloud_resilient_task(client, _spec(), validate=lambda value: value["status"] == "success")

    assert row["status"] == "success"
    assert client.submit_calls == 1
    assert client.fetch_calls == 1


def test_mlcloud_failed_controller_outcome_denies_cleanup_until_evidence_is_bound() -> None:
    failure = {"status": "failed", "error_type": "RuntimeError", "error": "controller failed"}
    client = _Client(states=("failed",), fetches=(failure,))

    with pytest.raises(DurableRemoteWorkerFailed) as captured:
        run_mlcloud_resilient_task(client, _spec(), validate=lambda value: value["status"] == "success")

    assert captured.value.failure_result == failure
    assert captured.value.cleanup_permitted is False


def test_failure_fetch_identity_mismatch_still_fails_closed() -> None:
    client = _Client(
        states=("failed",),
        statuses=(ResourceStatus.RUNNING, ResourceStatus.RUNNING, ResourceStatus.MISMATCH),
    )
    with pytest.raises(RemoteResourceMismatch) as captured:
        run_resilient_task(client, _spec(), validate=lambda row: False)
    assert captured.value.cleanup_permitted is False
