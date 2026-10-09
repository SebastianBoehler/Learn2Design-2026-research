"""Short-lived SSH adapter for the detached remote-task control plane."""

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

from .remote_tasks import (
    RemoteResultInvalid,
    RemoteState,
    RemoteTaskSpec,
    ResourceStatus,
    TransportError,
)
from .remote_worker import SENTINEL

CommandRunner = Callable[[list[str], float], str]


def _default_command(argv: list[str], timeout: float) -> str:
    try:
        completed = subprocess.run(
            argv,
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as error:
        detail = getattr(error, "stderr", None) or getattr(error, "stdout", None) or str(error)
        raise TransportError(str(detail).strip()) from error
    return completed.stdout.strip()


class SshRemoteTaskClient:
    """Submit, inspect, and fetch through independent bounded SSH calls."""

    def __init__(
        self,
        *,
        info: dict,
        key: Path,
        remote_python: str,
        remote_root: str,
        task_root: str,
        local_result: Path,
        resource_status: Callable[[], ResourceStatus],
        command_runner: CommandRunner = _default_command,
    ) -> None:
        self.info = info
        self.key = key
        self.remote_python = remote_python
        self.remote_root = remote_root
        self.task_root = task_root
        self.local_result = local_result
        self._resource_status = resource_status
        self._command = command_runner

    def _ssh_options(self) -> list[str]:
        return [
            "-n",
            "-i",
            str(self.key),
            "-p",
            str(self.info["ssh"]["port"]),
            "-o",
            "BatchMode=yes",
            "-o",
            "ConnectTimeout=20",
            "-o",
            "ServerAliveInterval=15",
            "-o",
            "ServerAliveCountMax=3",
            "-o",
            "TCPKeepAlive=yes",
            "-o",
            "StrictHostKeyChecking=accept-new",
        ]

    def _ssh(self, remote_command: str, timeout: float = 60) -> str:
        argv = [
            "ssh",
            *self._ssh_options(),
            f"root@{self.info['ssh']['ip']}",
            remote_command,
        ]
        return self._command(argv, timeout)

    def _worker(self, action: str, *arguments: str) -> RemoteState:
        command = [
            "set -e;",
            f"cd {shlex.quote(self.remote_root)};",
            f"PYTHONPATH={shlex.quote(self.remote_root)}",
            shlex.quote(self.remote_python),
            "-m lab.campaigns.remote_worker",
            action,
            "--task-root",
            shlex.quote(self.task_root),
            *(shlex.quote(argument) for argument in arguments),
        ]
        output = self._ssh(" ".join(command))
        matches = [line[len(SENTINEL) :] for line in output.splitlines() if line.startswith(SENTINEL)]
        if len(matches) != 1:
            raise TransportError(f"remote worker emitted {len(matches)} state rows")
        try:
            value = json.loads(matches[0])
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

    def resource_status(self) -> ResourceStatus:
        return self._resource_status()

    def _rsync_shell(self) -> str:
        options = [part for part in self._ssh_options() if part != "-n"]
        return " ".join(shlex.quote(part) for part in ["ssh", *options])

    def fetch_result(self, spec: RemoteTaskSpec) -> dict:
        self.local_result.parent.mkdir(parents=True, exist_ok=True)
        temporary_root = Path(
            tempfile.mkdtemp(
                prefix=f".{self.local_result.name}.fetch-",
                dir=self.local_result.parent,
            )
        )
        temporary = temporary_root / self.local_result.name
        try:
            self._command(
                [
                    "rsync",
                    "-rtz",
                    "-e",
                    self._rsync_shell(),
                    f"root@{self.info['ssh']['ip']}:{spec.result_path}",
                    str(temporary),
                ],
                300,
            )
            remote_hash = self._ssh(f"sha256sum {shlex.quote(spec.result_path)} | cut -d' ' -f1")
            local_hash = hashlib.sha256(temporary.read_bytes()).hexdigest()
            if remote_hash != local_hash:
                raise RemoteResultInvalid("remote/local result hash mismatch")
            try:
                row = json.loads(temporary.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                raise RemoteResultInvalid("remote result is not valid JSON") from error
            if not isinstance(row, dict):
                raise RemoteResultInvalid("remote result must be a JSON object")
            if self.local_result.exists():
                if self.local_result.read_bytes() != temporary.read_bytes():
                    raise RemoteResultInvalid("existing local result differs from remote")
            else:
                os.replace(temporary, self.local_result)
                descriptor = os.open(self.local_result.parent, os.O_RDONLY)
                try:
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
            return row
        finally:
            shutil.rmtree(temporary_root, ignore_errors=True)
