"""Future-only detached task control with durable failure recovery."""

from __future__ import annotations

from collections.abc import Callable
import time
from typing import NoReturn

from .remote_tasks import (
    RemoteResourceLost,
    RemoteResourceMismatch,
    RemoteResultInvalid,
    RemoteState,
    RemoteTaskClient,
    RemoteTaskDeadlineExceeded,
    RemoteTaskSpec,
    RemoteWorkerFailed,
    ResourceStatus,
    TransportError,
    _validate_state_identity,
    run_detached_task,
)


class DurableRemoteWorkerFailed(RemoteWorkerFailed):
    """A worker failure whose exact remote failure row was preserved locally."""

    def __init__(self, message: str, failure_result: dict) -> None:
        super().__init__(message)
        self.failure_result = failure_result


class _IdentityCheckedClient:
    def __init__(
        self,
        client: RemoteTaskClient,
        validate_result: Callable[[dict], bool | None] | None = None,
    ) -> None:
        self._client = client
        self._validate_result = validate_result

    def _require_exact_resource(self) -> None:
        _raise_for_resource_status(self._client.resource_status())

    def submit(self, spec: RemoteTaskSpec) -> RemoteState:
        self._require_exact_resource()
        return self._client.submit(spec)

    def inspect(self, task_id: str) -> RemoteState:
        self._require_exact_resource()
        return self._client.inspect(task_id)

    def fetch_result(self, spec: RemoteTaskSpec) -> dict:
        self._require_exact_resource()
        row = self._client.fetch_result(spec)
        if self._validate_result is not None:
            return _validate_result(row, self._validate_result)
        return row

    def resource_status(self) -> ResourceStatus:
        return self._client.resource_status()


def _failure_message(row: dict, fallback: str) -> str:
    error_type, error = row.get("error_type"), row.get("error")
    if isinstance(error_type, str) and isinstance(error, str):
        return f"{error_type}: {error}"
    if isinstance(error, str):
        return error
    return fallback


def _raise_for_resource_status(status: ResourceStatus, cause: Exception | None = None) -> None:
    error: Exception | None = None
    if status is ResourceStatus.MISMATCH:
        error = RemoteResourceMismatch("remote resource identity no longer matches")
    elif status is ResourceStatus.ABSENT:
        error = RemoteResourceLost("exact remote resource disappeared")
    if error is not None:
        raise error from cause


def _validate_result(row: dict, validate: Callable[[dict], bool | None]) -> dict:
    try:
        valid = validate(row)
    except Exception as error:
        raise RemoteResultInvalid(f"remote result failed validation: {error}") from error
    if valid is False:
        raise RemoteResultInvalid("remote result failed validation")
    return row


def _sleep_within(
    deadline: float,
    *,
    monotonic: Callable[[], float],
    sleep: Callable[[float], None],
    poll_seconds: float,
) -> None:
    remaining = deadline - monotonic()
    if remaining > 0:
        sleep(min(poll_seconds, remaining))


def _check_resource(client: RemoteTaskClient, cause: TransportError) -> None:
    try:
        status = client.resource_status()
    except TransportError:
        return
    _raise_for_resource_status(status, cause)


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
    detail = str(worker_error)
    if "result_exists=True" in detail:
        reported_result: bool | None = True
    elif "result_exists=False" in detail:
        reported_result = False
    else:
        reported_result = None
    deadline = monotonic() + recovery_seconds
    while monotonic() < deadline:
        try:
            row = client.fetch_result(spec)
        except TransportError as error:
            _check_resource(client, error)
            if reported_result is False:
                missing = RemoteWorkerFailed(f"{worker_error}; worker reported no durable failure artifact")
                missing.cleanup_permitted = False
                raise missing from error
            _sleep_within(
                deadline,
                monotonic=monotonic,
                sleep=sleep,
                poll_seconds=poll_seconds,
            )
            continue
        raise DurableRemoteWorkerFailed(_failure_message(row, str(worker_error)), row) from worker_error
    exhausted = RemoteWorkerFailed(f"{worker_error}; failure artifact recovery deadline exceeded")
    exhausted.cleanup_permitted = False
    raise exhausted from worker_error


def _reconcile_after_deadline(
    client: RemoteTaskClient,
    spec: RemoteTaskSpec,
    deadline_error: RemoteTaskDeadlineExceeded,
    *,
    validate: Callable[[dict], bool | None],
    monotonic: Callable[[], float],
    sleep: Callable[[float], None],
    poll_seconds: float,
    recovery_seconds: float,
) -> dict:
    recovery_deadline = monotonic() + recovery_seconds
    while monotonic() < recovery_deadline:
        try:
            state = client.inspect(spec.task_id)
            _validate_state_identity(state, spec)
            if state.status == "success":
                return _validate_result(client.fetch_result(spec), validate)
            if state.status == "failed":
                row = client.fetch_result(spec)
                fallback = state.error or f"remote worker failed with exit {state.exit_code}"
                raise DurableRemoteWorkerFailed(_failure_message(row, fallback), row) from deadline_error
            if state.status in {"starting", "running"}:
                return _validate_result(client.fetch_result(spec), validate)
        except TransportError as error:
            _check_resource(client, error)
        _sleep_within(
            recovery_deadline,
            monotonic=monotonic,
            sleep=sleep,
            poll_seconds=poll_seconds,
        )
    exhausted = RemoteTaskDeadlineExceeded(f"{deadline_error}; terminal result reconciliation deadline exceeded")
    exhausted.cleanup_permitted = False
    raise exhausted from deadline_error


def run_resilient_task(
    client: RemoteTaskClient,
    spec: RemoteTaskSpec,
    *,
    validate: Callable[[dict], bool | None],
    monotonic: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    poll_seconds: float = 15.0,
    recovery_seconds: float = 300.0,
) -> dict:
    """Run v1 with per-operation identity checks and bounded terminal reconciliation."""
    if recovery_seconds <= 0:
        raise ValueError("recovery_seconds must be positive")
    checked_client = _IdentityCheckedClient(client)
    validated_client = _IdentityCheckedClient(client, validate_result=validate)
    try:
        try:
            return run_detached_task(
                validated_client,
                spec,
                validate=lambda row: True,
                monotonic=monotonic,
                sleep=sleep,
                poll_seconds=poll_seconds,
            )
        except RemoteWorkerFailed as error:
            _recover_failure_result(
                checked_client,
                spec,
                error,
                monotonic=monotonic,
                sleep=sleep,
                poll_seconds=poll_seconds,
                recovery_seconds=recovery_seconds,
            )
        except RemoteTaskDeadlineExceeded as error:
            return _reconcile_after_deadline(
                checked_client,
                spec,
                error,
                validate=validate,
                monotonic=monotonic,
                sleep=sleep,
                poll_seconds=poll_seconds,
                recovery_seconds=recovery_seconds,
            )
    except RemoteResultInvalid as error:
        error.cleanup_permitted = False
        raise
