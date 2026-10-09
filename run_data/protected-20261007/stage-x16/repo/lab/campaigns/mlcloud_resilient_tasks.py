"""ML Cloud reconciliation for an ambiguous detached-wrapper exit."""

from __future__ import annotations

from collections.abc import Callable
import time

from .remote_tasks import RemoteResultInvalid, RemoteTaskClient, RemoteTaskSpec
from .resilient_remote_tasks import DurableRemoteWorkerFailed, run_resilient_task as _run_resilient_task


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
    """Accept a valid durable success row even if its wrapper exit was ambiguous."""
    try:
        return _run_resilient_task(
            client,
            spec,
            validate=validate,
            monotonic=monotonic,
            sleep=sleep,
            poll_seconds=poll_seconds,
            recovery_seconds=recovery_seconds,
        )
    except DurableRemoteWorkerFailed as error:
        row = error.failure_result
        if row.get("status") != "success":
            error.cleanup_permitted = False
            raise
        try:
            valid = validate(row)
        except Exception as validation_error:
            invalid = RemoteResultInvalid(f"remote result failed validation: {validation_error}")
            invalid.cleanup_permitted = False
            raise invalid from validation_error
        if valid is False:
            invalid = RemoteResultInvalid("remote result failed validation")
            invalid.cleanup_permitted = False
            raise invalid from error
        return row
