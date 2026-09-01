from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from lab.campaigns.remote_tasks import (
    RemoteResourceMismatch,
    RemoteState,
    RemoteTaskSpec,
    RemoteWorkerFailed,
    ResourceStatus,
    TransportError,
)
from lab.campaigns.resilient_remote_tasks import run_resilient_task
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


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
    assert hashlib.sha256(local_result.read_bytes()).hexdigest() == hashlib.sha256(
        remote_result.read_bytes()
    ).hexdigest()


def test_failure_artifact_fetch_reconnects_without_relaunching() -> None:
    failure = {"status": "failed", "error_type": "RuntimeError", "error": "recorded cause"}

    class ResettingFailureClient:
        def __init__(self) -> None:
            self.fetch_calls = 0

        def submit(self, spec: RemoteTaskSpec) -> RemoteState:
            return RemoteState(spec.task_id, "running", pid=7)

        def inspect(self, task_id: str) -> RemoteState:
            return RemoteState(task_id, "failed", pid=7, exit_code=1, error="exit=1 result_exists=True")

        def fetch_result(self, spec: RemoteTaskSpec) -> dict:
            self.fetch_calls += 1
            if self.fetch_calls == 1:
                raise TransportError("connection reset while fetching failure row")
            return failure

        def resource_status(self) -> ResourceStatus:
            return ResourceStatus.RUNNING

    clock, client = _Clock(), ResettingFailureClient()
    with pytest.raises(RemoteWorkerFailed, match="RuntimeError: recorded cause") as captured:
        run_resilient_task(
            client,
            RemoteTaskSpec(
                task_id="retry-failure-fetch",
                command=("python", "-m", "runner"),
                cwd="/workspace/project",
                env={},
                result_path="/workspace/results/failure.json",
                deadline_seconds=10,
            ),
            validate=lambda row: False,
            monotonic=clock.monotonic,
            sleep=clock.sleep,
            poll_seconds=1,
        )
    assert captured.value.failure_result == failure
    assert client.fetch_calls == 2


def test_failure_fetch_identity_mismatch_still_fails_closed() -> None:
    class MismatchedFailureClient:
        def submit(self, spec: RemoteTaskSpec) -> RemoteState:
            return RemoteState(spec.task_id, "running", pid=7)

        def inspect(self, task_id: str) -> RemoteState:
            return RemoteState(task_id, "failed", pid=7, exit_code=1, error="exit=1 result_exists=True")

        def fetch_result(self, spec: RemoteTaskSpec) -> dict:
            raise TransportError("connection reset")

        def resource_status(self) -> ResourceStatus:
            return ResourceStatus.MISMATCH

    with pytest.raises(RemoteResourceMismatch) as captured:
        run_resilient_task(
            MismatchedFailureClient(),
            RemoteTaskSpec(
                task_id="mismatched-failure-fetch",
                command=("python", "-m", "runner"),
                cwd="/workspace/project",
                env={},
                result_path="/workspace/results/failure.json",
                deadline_seconds=10,
            ),
            validate=lambda row: False,
        )
    assert captured.value.cleanup_permitted is False
