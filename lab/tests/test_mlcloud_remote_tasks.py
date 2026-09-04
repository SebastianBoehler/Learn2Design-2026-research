from __future__ import annotations

import hashlib
import json
from pathlib import Path

from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient
from lab.campaigns.remote_tasks import RemoteTaskSpec, ResourceStatus
from lab.campaigns.remote_worker import SENTINEL


def _remote_spec() -> RemoteTaskSpec:
    return RemoteTaskSpec(
        task_id="mlcloud-smoke-001",
        command=("bash", "-lc", "set -euo pipefail; python -m lab.campaigns.slurm_cli run"),
        cwd="/work/repo",
        env={"PYTHONPATH": "/work/repo"},
        result_path="/work/campaign/terminal.json",
        deadline_seconds=600,
    )


def test_alias_client_validates_cluster_user_and_submits_detached_worker(tmp_path: Path) -> None:
    calls: list[list[str]] = []

    def command(argv: list[str], timeout: float) -> str:
        calls.append(argv)
        if "MLCLOUD_IDENTITY_JSON" in argv[-1]:
            return 'MLCLOUD_IDENTITY_JSON={"cluster":"test-cluster","user":"test-user"}'
        return SENTINEL + json.dumps(
            {
                "task_id": "mlcloud-smoke-001",
                "status": "starting",
                "pid": 42,
                "exit_code": None,
                "error": None,
            }
        )

    client = MlcloudRemoteTaskClient(
        ssh_alias="mlcloud-test",
        expected_cluster="test-cluster",
        expected_user="test-user",
        remote_python="/usr/bin/python3",
        remote_root="/work/repo",
        task_root="/work/tasks",
        local_result=tmp_path / "terminal.json",
        command_runner=command,
    )

    assert client.resource_status() is ResourceStatus.RUNNING
    assert client.submit(_remote_spec()).task_id == "mlcloud-smoke-001"
    for argv in calls:
        assert argv[:13] == [
            "ssh",
            "-n",
            "-o",
            "BatchMode=yes",
            "-o",
            "ConnectTimeout=15",
            "-o",
            "ConnectionAttempts=1",
            "-o",
            "ServerAliveInterval=15",
            "-o",
            "ServerAliveCountMax=3",
            "mlcloud-test",
        ]
    assert "set -euo pipefail" in calls[-1][-1]
    assert "lab.campaigns.remote_worker" in calls[-1][-1]


def test_result_fetch_uses_bounded_liveness_and_hash_verification(tmp_path: Path) -> None:
    row = b'{"status":"success"}\n'
    expected_hash = hashlib.sha256(row).hexdigest()
    calls: list[list[str]] = []

    def command(argv: list[str], timeout: float) -> str:
        calls.append(argv)
        if argv[0] == "rsync":
            Path(argv[-1]).write_bytes(row)
            return ""
        return expected_hash

    client = MlcloudRemoteTaskClient(
        ssh_alias="mlcloud-test",
        expected_cluster="test-cluster",
        expected_user="test-user",
        remote_python="/usr/bin/python3",
        remote_root="/work/repo",
        task_root="/work/tasks",
        local_result=tmp_path / "result.json",
        command_runner=command,
    )

    assert client.fetch_result(_remote_spec()) == {"status": "success"}
    assert calls[0][:4] == ["rsync", "-rtz", "--timeout=60", "-e"]
    assert "BatchMode=yes" in calls[0][4]
    assert "ServerAliveInterval=15" in calls[0][4]
    assert calls[1][0] == "ssh"
