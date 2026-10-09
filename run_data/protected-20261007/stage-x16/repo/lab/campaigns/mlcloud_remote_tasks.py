"""Bounded SSH-alias adapter for detached ML Cloud task supervision."""

from __future__ import annotations

import base64
from collections.abc import Callable
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile

from .remote_tasks import RemoteResultInvalid, RemoteState, RemoteTaskSpec, ResourceStatus, TransportError
from .remote_worker import SENTINEL


CommandRunner = Callable[[list[str], float], str]
IDENTITY_SENTINEL = "MLCLOUD_IDENTITY_JSON="
SSH_OPTIONS = (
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
)


def _default_command(argv: list[str], timeout: float) -> str:
    try:
        completed = subprocess.run(argv, check=True, capture_output=True, text=True, timeout=timeout)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as error:
        detail = getattr(error, "stderr", None) or getattr(error, "stdout", None) or str(error)
        raise TransportError(str(detail).strip()) from error
    return completed.stdout.strip()


class MlcloudRemoteTaskClient:
    def __init__(
        self,
        *,
        ssh_alias: str,
        expected_cluster: str,
        expected_user: str,
        remote_python: str,
        remote_root: str,
        task_root: str,
        local_result: Path,
        command_runner: CommandRunner = _default_command,
    ) -> None:
        self.ssh_alias = ssh_alias
        self.expected_cluster = expected_cluster
        self.expected_user = expected_user
        self.remote_python = remote_python
        self.remote_root = remote_root
        self.task_root = task_root
        self.local_result = local_result
        self._command = command_runner

    def _ssh(self, command: str, timeout: float = 60) -> str:
        return self._command(["ssh", "-n", *SSH_OPTIONS, self.ssh_alias, command], timeout)

    def resource_status(self) -> ResourceStatus:
        command = (
            "set -euo pipefail; "
            "cluster=$(scontrol show config | awk -F= '/^ClusterName/{gsub(/ /,\"\",$2); print $2}'); "
            "user=$(id -un); "
            f"printf '{IDENTITY_SENTINEL}{{\"cluster\":\"%s\",\"user\":\"%s\"}}\\n' \"$cluster\" \"$user\""
        )
        output = self._ssh(command)
        rows = [line[len(IDENTITY_SENTINEL) :] for line in output.splitlines() if line.startswith(IDENTITY_SENTINEL)]
        if len(rows) != 1:
            raise TransportError("ML Cloud identity probe emitted an invalid response")
        try:
            identity = json.loads(rows[0])
        except json.JSONDecodeError as error:
            raise TransportError("ML Cloud identity probe emitted invalid JSON") from error
        if identity != {"cluster": self.expected_cluster, "user": self.expected_user}:
            return ResourceStatus.MISMATCH
        return ResourceStatus.RUNNING

    def _worker(self, action: str, *arguments: str) -> RemoteState:
        command = " ".join(
            [
                "set -euo pipefail;",
                f"cd {shlex.quote(self.remote_root)};",
                f"PYTHONPATH={shlex.quote(self.remote_root)}",
                shlex.quote(self.remote_python),
                "-m lab.campaigns.remote_worker",
                action,
                "--task-root",
                shlex.quote(self.task_root),
                *(shlex.quote(argument) for argument in arguments),
            ]
        )
        output = self._ssh(command)
        rows = [line[len(SENTINEL) :] for line in output.splitlines() if line.startswith(SENTINEL)]
        if len(rows) != 1:
            raise TransportError(f"remote worker emitted {len(rows)} state rows")
        try:
            value = json.loads(rows[0])
            return RemoteState(
                task_id=value["task_id"],
                status=value["status"],
                pid=value.get("pid"),
                exit_code=value.get("exit_code"),
                error=value.get("error"),
            )
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            raise TransportError("remote worker emitted invalid state") from error

    def submit(self, spec: RemoteTaskSpec) -> RemoteState:
        encoded = base64.urlsafe_b64encode(json.dumps(spec.as_dict(), sort_keys=True).encode()).decode()
        return self._worker("submit", "--encoded-spec", encoded)

    def inspect(self, task_id: str) -> RemoteState:
        return self._worker("inspect", "--task-id", task_id)

    def fetch_result(self, spec: RemoteTaskSpec) -> dict:
        self.local_result.parent.mkdir(parents=True, exist_ok=True)
        temporary_root = Path(tempfile.mkdtemp(prefix=f".{self.local_result.name}.fetch-", dir=self.local_result.parent))
        temporary = temporary_root / self.local_result.name
        try:
            self._command(
                [
                    "rsync",
                    "-rtz",
                    "--timeout=60",
                    "-e",
                    shlex.join(("ssh", *SSH_OPTIONS)),
                    f"{self.ssh_alias}:{spec.result_path}",
                    str(temporary),
                ],
                300,
            )
            remote_hash = self._ssh(f"sha256sum {shlex.quote(spec.result_path)} | cut -d' ' -f1")
            if hashlib.sha256(temporary.read_bytes()).hexdigest() != remote_hash:
                raise RemoteResultInvalid("remote/local result hash mismatch")
            row = json.loads(temporary.read_text(encoding="utf-8"))
            if not isinstance(row, dict):
                raise RemoteResultInvalid("remote result must be a JSON object")
            if self.local_result.exists() and self.local_result.read_bytes() != temporary.read_bytes():
                raise RemoteResultInvalid("existing local result differs from remote")
            if not self.local_result.exists():
                os.replace(temporary, self.local_result)
            return row
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise RemoteResultInvalid("remote result is not valid JSON") from error
        finally:
            shutil.rmtree(temporary_root, ignore_errors=True)
