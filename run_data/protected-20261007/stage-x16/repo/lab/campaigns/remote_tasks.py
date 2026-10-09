"""Reconnectable control plane for detached, idempotent remote tasks."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import Enum
import re
import time
from typing import Protocol

_TASK_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_TERMINAL = {"success", "failed"}


def validate_task_id(task_id: str) -> str:
    if _TASK_ID.fullmatch(task_id) is None:
        raise ValueError("task_id must be a safe non-empty identifier")
    return task_id


class TransportError(RuntimeError):
    """A temporary failure in the observer-to-worker connection."""


class ResourceStatus(Enum):
    RUNNING = "running"
    ABSENT = "absent"
    MISMATCH = "mismatch"


@dataclass(frozen=True)
class RemoteTaskSpec:
    task_id: str
    command: tuple[str, ...]
    cwd: str
    env: Mapping[str, str]
    result_path: str
    deadline_seconds: float

    def __post_init__(self) -> None:
        validate_task_id(self.task_id)
        if not self.command or any(not isinstance(part, str) or not part for part in self.command):
            raise ValueError("command must contain non-empty string arguments")
        if not self.cwd.startswith("/") or not self.result_path.startswith("/"):
            raise ValueError("cwd and result_path must be absolute")
        if self.deadline_seconds <= 0:
            raise ValueError("deadline_seconds must be positive")

    def as_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "command": list(self.command),
            "cwd": self.cwd,
            "env": dict(self.env),
            "result_path": self.result_path,
            "deadline_seconds": self.deadline_seconds,
        }

    @classmethod
    def from_dict(cls, value: Mapping[str, object]) -> "RemoteTaskSpec":
        raw_env = value.get("env")
        if not isinstance(raw_env, dict):
            raise TypeError("env must be a dictionary")
        raw_command = value.get("command")
        if not isinstance(raw_command, list):
            raise TypeError("command must be a list")
        return cls(
            task_id=str(value["task_id"]),
            command=tuple(str(part) for part in raw_command),
            cwd=str(value["cwd"]),
            env={str(key): str(item) for key, item in raw_env.items()},
            result_path=str(value["result_path"]),
            deadline_seconds=float(value["deadline_seconds"]),
        )


@dataclass(frozen=True)
class RemoteState:
    task_id: str
    status: str
    pid: int | None = None
    exit_code: int | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if self.status not in {"starting", "running", *_TERMINAL}:
            raise ValueError(f"unknown remote task status: {self.status}")


class RemoteTaskClient(Protocol):
    def submit(self, spec: RemoteTaskSpec) -> RemoteState: ...

    def inspect(self, task_id: str) -> RemoteState: ...

    def fetch_result(self, spec: RemoteTaskSpec) -> dict: ...

    def resource_status(self) -> ResourceStatus: ...


class RemoteTaskError(RuntimeError):
    cleanup_permitted = True


class RemoteWorkerFailed(RemoteTaskError):
    pass


class RemoteResourceLost(RemoteTaskError):
    pass


class RemoteResourceMismatch(RemoteTaskError):
    cleanup_permitted = False


class RemoteTaskDeadlineExceeded(RemoteTaskError):
    pass


class RemoteResultInvalid(RemoteTaskError):
    pass


def _resource_present(client: RemoteTaskClient, error: TransportError) -> None:
    try:
        status = client.resource_status()
    except TransportError:
        return
    if status is ResourceStatus.MISMATCH:
        raise RemoteResourceMismatch("remote resource identity no longer matches") from error
    if status is ResourceStatus.ABSENT:
        raise RemoteResourceLost("exact remote resource disappeared") from error


def _validate_state_identity(state: RemoteState, spec: RemoteTaskSpec) -> None:
    if state.task_id != spec.task_id:
        raise RemoteResultInvalid(
            f"remote task identity mismatch: expected={spec.task_id} actual={state.task_id}"
        )


def run_detached_task(
    client: RemoteTaskClient,
    spec: RemoteTaskSpec,
    *,
    validate: Callable[[dict], bool | None],
    monotonic: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    poll_seconds: float = 15.0,
) -> dict:
    """Submit once remotely, then survive observer transport loss until terminal."""
    if poll_seconds <= 0:
        raise ValueError("poll_seconds must be positive")
    deadline = monotonic() + spec.deadline_seconds
    acknowledged = False
    while monotonic() < deadline and not acknowledged:
        try:
            state = client.submit(spec)
            _validate_state_identity(state, spec)
            acknowledged = True
        except TransportError as error:
            _resource_present(client, error)
            sleep(poll_seconds)
    if not acknowledged:
        raise RemoteTaskDeadlineExceeded(f"task submission recovery deadline exceeded: {spec.task_id}")

    while monotonic() < deadline:
        try:
            state = client.inspect(spec.task_id)
            _validate_state_identity(state, spec)
            if state.status == "failed":
                raise RemoteWorkerFailed(state.error or f"remote worker failed with exit {state.exit_code}")
            if state.status == "success":
                row = client.fetch_result(spec)
                try:
                    valid = validate(row)
                except Exception as error:
                    raise RemoteResultInvalid(f"remote result failed validation: {error}") from error
                if valid is False:
                    raise RemoteResultInvalid("remote result failed validation")
                return row
        except TransportError as error:
            _resource_present(client, error)
        sleep(poll_seconds)
    raise RemoteTaskDeadlineExceeded(f"task recovery deadline exceeded: {spec.task_id}")
