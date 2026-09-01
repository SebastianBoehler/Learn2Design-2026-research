from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

import pytest

from lab.campaigns import remote_worker
from lab.campaigns.remote_tasks import (
    RemoteResultInvalid,
    RemoteTaskSpec,
    ResourceStatus,
    TransportError,
    run_detached_task,
)
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient


def _spec() -> RemoteTaskSpec:
    return RemoteTaskSpec(
        task_id="topology319-parallel8",
        command=("python", "-m", "runner"),
        cwd="/workspace/Learn2Design-2026",
        env={"PYTHONPATH": "/workspace/Learn2Design-2026"},
        result_path="/workspace/results/row.json",
        deadline_seconds=60,
    )


def test_remote_submit_is_detached_and_idempotent_across_controller_restart(tmp_path: Path) -> None:
    result, counter = tmp_path / "row.json", tmp_path / "launches.txt"
    script = (
        "import json,pathlib,time;"
        f"c=pathlib.Path({str(counter)!r});c.open('a').write('run\\n');"
        "time.sleep(0.1);"
        f"pathlib.Path({str(result)!r}).write_text(json.dumps({{'status':'success'}}))"
    )
    spec = RemoteTaskSpec(
        task_id="restart-safe-task",
        command=(sys.executable, "-c", script),
        cwd=str(tmp_path),
        env={},
        result_path=str(result),
        deadline_seconds=10,
    )

    remote_worker.submit_task(tmp_path / "tasks", spec)
    remote_worker.submit_task(tmp_path / "tasks", spec)
    stop_at = time.monotonic() + 5
    while time.monotonic() < stop_at:
        state = remote_worker.inspect_task(tmp_path / "tasks", spec.task_id)
        if state.status in {"success", "failed"}:
            break
        time.sleep(0.02)

    assert state.status == "success"
    assert json.loads(result.read_text(encoding="utf-8"))["status"] == "success"
    assert counter.read_text(encoding="utf-8").splitlines() == ["run"]
    remote_worker.submit_task(tmp_path / "tasks", spec)
    assert counter.read_text(encoding="utf-8").splitlines() == ["run"]

    changed = RemoteTaskSpec(
        task_id=spec.task_id,
        command=(sys.executable, "-c", "raise SystemExit(1)"),
        cwd=spec.cwd,
        env={},
        result_path=spec.result_path,
        deadline_seconds=spec.deadline_seconds,
    )
    with pytest.raises(ValueError, match="different specification"):
        remote_worker.submit_task(tmp_path / "tasks", changed)


def test_ssh_client_uses_short_worker_commands_and_keepalives(tmp_path: Path) -> None:
    calls = []

    def command_runner(argv: list[str], timeout: float) -> str:
        calls.append((argv, timeout))
        action = "submit" if "submit" in argv[-1] else "inspect"
        status = "starting" if action == "submit" else "running"
        state = {
            "task_id": _spec().task_id,
            "status": status,
            "pid": 123,
            "exit_code": None,
            "error": None,
        }
        return remote_worker.SENTINEL + json.dumps(state)

    client = SshRemoteTaskClient(
        info={"ssh": {"ip": "203.0.113.10", "port": 2222}},
        key=tmp_path / "key",
        remote_python="/opt/l2d/bin/python",
        remote_root="/workspace/Learn2Design-2026",
        task_root="/workspace/.l2d-tasks",
        local_result=tmp_path / "row.json",
        resource_status=lambda: ResourceStatus.RUNNING,
        command_runner=command_runner,
    )
    assert client.submit(_spec()).status == "starting"
    assert client.inspect(_spec().task_id).status == "running"

    for argv, timeout in calls:
        assert timeout <= 60
        assert "ServerAliveInterval=15" in argv
        assert "ServerAliveCountMax=3" in argv
        assert "lab.campaigns.remote_worker" in argv[-1]
        assert "runner" not in argv[-1]


def test_ssh_submit_command_executes_the_real_detached_worker_protocol(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[2]

    def local_ssh(argv: list[str], timeout: float) -> str:
        completed = subprocess.run(
            ["bash", "-lc", argv[-1]],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
        )
        return completed.stdout.strip()

    result = tmp_path / "row.json"
    script = f"import pathlib;pathlib.Path({str(result)!r}).write_text('{{\"status\":\"success\"}}')"
    spec = RemoteTaskSpec(
        task_id="ssh-protocol-task",
        command=(sys.executable, "-c", script),
        cwd=str(root),
        env={"PYTHONPATH": str(root)},
        result_path=str(result),
        deadline_seconds=10,
    )
    client = SshRemoteTaskClient(
        info={"ssh": {"ip": "local-fixture", "port": 22}},
        key=tmp_path / "key",
        remote_python=sys.executable,
        remote_root=str(root),
        task_root=str(tmp_path / "tasks"),
        local_result=tmp_path / "local-row.json",
        resource_status=lambda: ResourceStatus.RUNNING,
        command_runner=local_ssh,
    )
    client.submit(spec)
    stop_at = time.monotonic() + 5
    while time.monotonic() < stop_at:
        state = client.inspect(spec.task_id)
        if state.status in {"success", "failed"}:
            break
        time.sleep(0.02)
    assert state.status == "success"


def test_end_to_end_submit_reset_recovers_one_detached_run_and_exact_result(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[2]
    reset_submit_once = True

    def local_transport(argv: list[str], timeout: float) -> str:
        nonlocal reset_submit_once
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
        if reset_submit_once and "remote_worker submit" in argv[-1]:
            reset_submit_once = False
            raise TransportError("connection reset after submit response was lost")
        return completed.stdout.strip()

    remote_result = tmp_path / "remote-row.json"
    local_result = tmp_path / "local-row.json"
    counter = tmp_path / "launches.txt"
    script = (
        "import json,pathlib,time;"
        f"c=pathlib.Path({str(counter)!r});c.open('a').write('run\\n');"
        "time.sleep(0.1);"
        f"pathlib.Path({str(remote_result)!r}).write_text("
        "json.dumps({'task_id':'e2e-reset-task','status':'success'}))"
    )
    spec = RemoteTaskSpec(
        task_id="e2e-reset-task",
        command=(sys.executable, "-c", script),
        cwd=str(root),
        env={"PYTHONPATH": str(root)},
        result_path=str(remote_result),
        deadline_seconds=5,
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
    row = run_detached_task(
        client,
        spec,
        validate=lambda value: value == {"task_id": "e2e-reset-task", "status": "success"},
        poll_seconds=0.02,
    )
    assert row["status"] == "success"
    assert json.loads(local_result.read_text(encoding="utf-8")) == row
    assert counter.read_text(encoding="utf-8").splitlines() == ["run"]


def test_remote_supervisor_enforces_its_own_deadline_if_controller_disappears(tmp_path: Path) -> None:
    result = tmp_path / "late-row.json"
    spec = RemoteTaskSpec(
        task_id="remote-deadline-task",
        command=(sys.executable, "-c", "import time;time.sleep(2)"),
        cwd=str(tmp_path),
        env={},
        result_path=str(result),
        deadline_seconds=0.1,
    )
    started = time.monotonic()
    remote_worker.submit_task(tmp_path / "tasks", spec)
    stop_at = started + 1
    while time.monotonic() < stop_at:
        state = remote_worker.inspect_task(tmp_path / "tasks", spec.task_id)
        if state.status in {"success", "failed"}:
            break
        time.sleep(0.02)
    assert state.status == "failed"
    assert "TimeoutExpired" in (state.error or "")
    assert time.monotonic() - started < 1


def test_fetch_rejects_malformed_result_as_typed_failure(tmp_path: Path) -> None:
    remote_result = tmp_path / "remote-row.json"
    remote_result.write_text("not-json", encoding="utf-8")

    def local_transport(argv: list[str], timeout: float) -> str:
        if argv[0] == "rsync":
            shutil.copy2(remote_result, argv[-1])
            return ""
        return hashlib.sha256(remote_result.read_bytes()).hexdigest()

    client = SshRemoteTaskClient(
        info={"ssh": {"ip": "local-fixture", "port": 22}},
        key=tmp_path / "key",
        remote_python=sys.executable,
        remote_root=str(tmp_path),
        task_root=str(tmp_path / "tasks"),
        local_result=tmp_path / "local-row.json",
        resource_status=lambda: ResourceStatus.RUNNING,
        command_runner=local_transport,
    )
    spec = RemoteTaskSpec(
        task_id="malformed-result-task",
        command=(sys.executable, "-c", "pass"),
        cwd=str(tmp_path),
        env={},
        result_path=str(remote_result),
        deadline_seconds=10,
    )
    with pytest.raises(RemoteResultInvalid, match="valid JSON"):
        client.fetch_result(spec)


def test_malformed_ssh_state_is_treated_as_recoverable_transport_failure(tmp_path: Path) -> None:
    client = SshRemoteTaskClient(
        info={"ssh": {"ip": "local-fixture", "port": 22}},
        key=tmp_path / "key",
        remote_python=sys.executable,
        remote_root=str(tmp_path),
        task_root=str(tmp_path / "tasks"),
        local_result=tmp_path / "local-row.json",
        resource_status=lambda: ResourceStatus.RUNNING,
        command_runner=lambda argv, timeout: remote_worker.SENTINEL + "not-json",
    )
    with pytest.raises(TransportError, match="invalid state"):
        client.submit(_spec())
