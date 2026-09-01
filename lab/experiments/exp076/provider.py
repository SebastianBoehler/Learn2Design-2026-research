"""Exact RunPod creation, adoption, readiness, and deletion for EXP-076."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
import json
from pathlib import Path
import time

from lab.campaigns.remote_shell import command, ssh

from .pod_contract import (
    PodContractIncomplete,
    PodContractMismatch,
    require_exact_running_pod,
)
from .resource import GPU_ID, POD_NAME, create_arguments, hard_deadline, validate_live_gate

KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
TERMINAL_RUNTIME = {"exited", "stopped", "terminated"}
TERMINAL_DESIRED = {"exited", "terminated"}
CREATION_RECONCILIATION_SECONDS = 30.0
CREATION_RECONCILIATION_POLL_SECONDS = 2.0


class CreationReconciliationError(RuntimeError):
    """An ambiguous create response could not be reconciled safely."""

    cleanup_permitted = False


def _mark_cleanup_confirmed(error: BaseException, pod_id: str) -> BaseException:
    error.resource_cleanup_confirmed = True
    error.cleaned_resource_id = pod_id
    return error


def _all_pods() -> list[dict]:
    value = json.loads(command(["runpodctl", "pod", "list", "--all"], timeout=60))
    if not isinstance(value, list):
        raise RuntimeError("RunPod all-pods response is not a list")
    return value


def _pod_get(pod_id: str) -> dict:
    return json.loads(command(["runpodctl", "pod", "get", pod_id, "--include-machine"], timeout=60))


def _exact_from_all(pod_id: str) -> dict | None:
    matches = [pod for pod in _all_pods() if pod.get("id") == pod_id]
    if len(matches) > 1:
        raise RuntimeError(f"provider returned duplicate exact pod ID: {pod_id}")
    if not matches:
        return None
    info = matches[0]
    if info.get("name") != POD_NAME:
        raise RuntimeError("exact pod ID exists under a different name")
    return info


def live_gate() -> dict[str, object]:
    help_text = command(["runpodctl", "pod", "create", "--help"], timeout=60)
    if "--terminate-after" not in help_text:
        raise RuntimeError("runpodctl lacks provider termination deadline support")
    user = json.loads(command(["runpodctl", "user"], timeout=60))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"], timeout=60))
    return validate_live_gate(user, offers, _all_pods())


def wait_exact(
    pod_id: str,
    allowed_data_centers: set[str] | frozenset[str],
    *,
    timeout_seconds: float = 600,
) -> dict:
    stop_at = time.monotonic() + timeout_seconds
    last_error: Exception | None = None
    while time.monotonic() < stop_at:
        try:
            info = _pod_get(pod_id)
        except Exception as error:
            last_error = error
            _sleep_within(stop_at)
            continue
        if not isinstance(info, dict):
            last_error = RuntimeError("RunPod exact-pod response is not an object")
            _sleep_within(stop_at)
            continue
        runtime = str(info.get("runtimeStatus") or "").lower()
        desired = str(info.get("desiredStatus") or "").lower()
        if runtime in TERMINAL_RUNTIME or desired in TERMINAL_DESIRED:
            raise RuntimeError(f"exact EXP-076 pod terminated before readiness: {pod_id}")
        if runtime == "running" and (info.get("ssh") or {}).get("ip"):
            try:
                require_exact_running_pod(info, pod_id, allowed_data_centers)
            except PodContractMismatch:
                raise
            except PodContractIncomplete as error:
                last_error = error
                _sleep_within(stop_at)
                continue
            try:
                gpu = ssh(
                    info,
                    KEY,
                    "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits",
                    timeout=60,
                )
            except Exception as error:
                last_error = error
                _sleep_within(stop_at)
                continue
            parts = [part.strip() for part in gpu.split(",")]
            try:
                name, memory = parts
                exact_memory = int(memory)
            except (TypeError, ValueError) as error:
                raise RuntimeError(f"created pod returned invalid GPU identity: {gpu}") from error
            if name != GPU_ID or exact_memory < 79_000:
                raise RuntimeError(f"created pod differs from exact EXP-076 GPU: {gpu}")
            return info
        _sleep_within(stop_at)
    detail = f"; last transient error: {last_error}" if last_error else ""
    raise TimeoutError(f"exact EXP-076 pod did not become SSH-ready: {pod_id}{detail}") from last_error


def _sleep_within(stop_at: float) -> None:
    remaining = stop_at - time.monotonic()
    if remaining > 0:
        time.sleep(min(5.0, remaining))


def adopt_exact(pod_id: str, allowed_data_centers: set[str] | frozenset[str]) -> dict:
    """Adopt only an exact still-active ledger pod, discovered with --all."""
    listed = _exact_from_all(pod_id)
    if listed is None:
        raise RuntimeError("exact EXP-076 pod is absent")
    if str(listed.get("runtimeStatus") or "").lower() in TERMINAL_RUNTIME:
        raise RuntimeError("exact EXP-076 pod is stopped or terminated")
    return wait_exact(pod_id, allowed_data_centers)


def delete_exact(pod_id: str) -> None:
    """Delete only the exact ID/name and prove absence from the all-pods view."""
    if _exact_from_all(pod_id) is None:
        return
    command(["runpodctl", "pod", "delete", pod_id], timeout=120)
    stop_at = time.monotonic() + 180
    while time.monotonic() < stop_at:
        if _exact_from_all(pod_id) is None:
            return
        time.sleep(3)
    raise TimeoutError("exact EXP-076 pod deletion was not confirmed with --all")


def _creation_record(
    pod_id: str,
    created_at: datetime,
    deadline: datetime,
    gate: dict[str, object],
) -> dict[str, object]:
    return {
        "pod_id": pod_id,
        "pod_name": POD_NAME,
        "provider_created_at": created_at.isoformat(),
        "provider_terminate_after": deadline.isoformat(),
        "live_gate_at_launch": gate,
    }


def _cleanup_creation_timeout(
    *,
    on_created: Callable[[dict[str, object]], None] | None,
    created_at: datetime,
    deadline: datetime,
    gate: dict[str, object],
) -> str:
    stop_at = time.monotonic() + CREATION_RECONCILIATION_SECONDS
    last_error: Exception | None = None
    while True:
        try:
            matches = [pod for pod in _all_pods() if pod.get("name") == POD_NAME]
        except Exception as error:
            last_error = error
        else:
            if len(matches) > 1:
                raise CreationReconciliationError("ambiguous EXP-076 pods after creation failure")
            if matches:
                pod_id = matches[0].get("id")
                if not isinstance(pod_id, str) or not pod_id:
                    raise CreationReconciliationError("named EXP-076 pod lacks an exact ID")
                record = _creation_record(pod_id, created_at, deadline, gate)
                try:
                    if on_created is not None:
                        on_created(record)
                except BaseException as error:
                    delete_exact(pod_id)
                    raise _mark_cleanup_confirmed(error, pod_id)
                delete_exact(pod_id)
                return pod_id
        remaining = stop_at - time.monotonic()
        if remaining <= 0:
            raise CreationReconciliationError(
                "could not prove absence of a delayed EXP-076 pod after creation failure"
            ) from last_error
        time.sleep(min(CREATION_RECONCILIATION_POLL_SECONDS, remaining))


def create_exact(*, on_created: Callable[[dict[str, object]], None] | None = None) -> tuple[dict, dict[str, object]]:
    """Reverify the paid gate, create once, and return exact bound metadata."""
    gate = live_gate()
    centers = tuple(str(center) for center in gate["available_data_centers"])
    created_at = datetime.now(UTC)
    deadline = hard_deadline(created_at)

    def reconcile_creation() -> str:
        return _cleanup_creation_timeout(
            on_created=on_created,
            created_at=created_at,
            deadline=deadline,
            gate=gate,
        )

    try:
        raw = command(create_arguments(deadline, centers), timeout=120)
    except BaseException as error:
        _mark_cleanup_confirmed(error, reconcile_creation())
        raise
    try:
        created = json.loads(raw)
    except json.JSONDecodeError as error:
        failure = RuntimeError("pod creation returned invalid JSON and no exact ID")
        raise _mark_cleanup_confirmed(failure, reconcile_creation()) from error
    pod_id = created.get("id") if isinstance(created, dict) else None
    if not isinstance(pod_id, str) or not pod_id:
        failure = RuntimeError("pod creation returned no exact ID")
        raise _mark_cleanup_confirmed(failure, reconcile_creation())
    record = _creation_record(pod_id, created_at, deadline, gate)
    try:
        if on_created is not None:
            on_created(record)
        return wait_exact(pod_id, frozenset(centers)), record
    except BaseException as error:
        delete_exact(pod_id)
        _mark_cleanup_confirmed(error, pod_id)
        raise
