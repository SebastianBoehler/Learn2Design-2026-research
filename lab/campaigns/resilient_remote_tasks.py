"""Future-only detached task control with durable failure recovery."""

from __future__ import annotations

from collections.abc import Callable
import time
from typing import NoReturn

from .remote_tasks import (
    RemoteResourceLost,
    RemoteResourceMismatch,
    RemoteTaskClient,
    RemoteTaskSpec,
    RemoteWorkerFailed,
    ResourceStatus,
    TransportError,
    run_detached_task,
)


class DurableRemoteWorkerFailed(RemoteWorkerFailed):
    """A worker failure whose exact remote failure row was preserved locally."""

    def __init__(self, message: str, failure_result: dict) -> None:
        super().__init__(message)
        self.failure_result = failure_result


def _failure_message(row: dict, fallback: str) -> str:
    error_type, error = row.get("error_type"), row.get("error")
    if isinstance(error_type, str) and isinstance(error, str):
        return f"{error_type}: {error}"
    if isinstance(error, str):
        return error
    return fallback


def _check_resource(client: RemoteTaskClient, cause: TransportError) -> None:
    try:
        status = client.resource_status()
    except TransportError:
        return
    if status is ResourceStatus.MISMATCH:
        raise RemoteResourceMismatch("remote resource identity no longer matches") from cause
    if status is ResourceStatus.ABSENT:
        raise RemoteResourceLost("exact remote resource disappeared") from cause


def _recover_failure_result(
    client: RemoteTaskClient,
    spec: RemoteTaskSpec,
    worker_error: RemoteWorkerFailed,
    *,
    monotonic: Callable[[], float],
    sleep: Callable[[float], None],
    poll_seconds: float,
    recovery_seconds: float,
) -> NoReturn:
    reported_result = "result_exists=True" in str(worker_error)
    deadline = monotonic() + recovery_seconds
    while monotonic() < deadline:
        try:
            row = client.fetch_result(spec)
        except TransportError as error:
            _check_resource(client, error)
            if not reported_result:
                raise worker_error from error
            sleep(poll_seconds)
            continue
        raise DurableRemoteWorkerFailed(_failure_message(row, str(worker_error)), row) from worker_error
    raise RemoteWorkerFailed(f"{worker_error}; failure artifact recovery deadline exceeded") from worker_error


def run_resilient_task(
    client: RemoteTaskClient,
    spec: RemoteTaskSpec,
    *,
    validate: Callable[[dict], bool | None],
    monotonic: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    poll_seconds: float = 15.0,
    failure_recovery_seconds: float = 300.0,
) -> dict:
    """Run v1 idempotently and preserve an available failure row before cleanup."""
    if failure_recovery_seconds <= 0:
        raise ValueError("failure_recovery_seconds must be positive")
    try:
        return run_detached_task(
            client,
            spec,
            validate=validate,
            monotonic=monotonic,
            sleep=sleep,
            poll_seconds=poll_seconds,
        )
    except RemoteWorkerFailed as error:
        _recover_failure_result(
            client,
            spec,
            error,
            monotonic=monotonic,
            sleep=sleep,
            poll_seconds=poll_seconds,
            recovery_seconds=failure_recovery_seconds,
        )
