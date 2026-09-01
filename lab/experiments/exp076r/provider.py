"""Exact RunPod lifecycle for the EXP-076R retry resource."""

from collections.abc import Callable
from datetime import UTC, datetime
import json
from pathlib import Path
import time

from lab.campaigns.remote_shell import command, ssh

from .pod_contract import PodContractIncomplete, PodContractMismatch, require_exact_running_pod
from .resource import GPU_ID, POD_NAME, create_arguments, hard_deadline, validate_live_gate

KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
TERMINAL_RUNTIME = {"exited", "stopped", "terminated"}
TERMINAL_DESIRED = {"exited", "terminated"}


class CreationReconciliationError(RuntimeError):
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
    if matches[0].get("name") != POD_NAME:
        raise RuntimeError("exact pod ID exists under a different name")
    return matches[0]


def live_gate() -> dict[str, object]:
    help_text = command(["runpodctl", "pod", "create", "--help"], timeout=60)
    if "--terminate-after" not in help_text:
        raise RuntimeError("runpodctl lacks provider termination deadline support")
    user = json.loads(command(["runpodctl", "user"], timeout=60))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"], timeout=60))
    return validate_live_gate(user, offers, _all_pods())


def _sleep(stop_at: float) -> None:
    remaining = stop_at - time.monotonic()
    if remaining > 0:
        time.sleep(min(5.0, remaining))


def wait_exact(pod_id: str, centers: set[str] | frozenset[str], *, timeout_seconds: float = 600) -> dict:
    stop_at, last_error = time.monotonic() + timeout_seconds, None
    while time.monotonic() < stop_at:
        try:
            info = _pod_get(pod_id)
        except Exception as error:
            last_error = error
            _sleep(stop_at)
            continue
        runtime, desired = str(info.get("runtimeStatus") or "").lower(), str(info.get("desiredStatus") or "").lower()
        if runtime in TERMINAL_RUNTIME or desired in TERMINAL_DESIRED:
            raise RuntimeError(f"exact EXP-076R pod terminated before readiness: {pod_id}")
        if runtime == "running" and (info.get("ssh") or {}).get("ip"):
            try:
                require_exact_running_pod(info, pod_id, centers)
            except PodContractMismatch:
                raise
            except PodContractIncomplete as error:
                last_error = error
                _sleep(stop_at)
                continue
            try:
                gpu = ssh(info, KEY, "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits",
                          timeout=60)
            except Exception as error:
                last_error = error
                _sleep(stop_at)
                continue
            try:
                name, memory = [part.strip() for part in gpu.split(",")]
                exact_memory = int(memory)
            except (TypeError, ValueError) as error:
                raise RuntimeError(f"created pod returned invalid GPU identity: {gpu}") from error
            if name != GPU_ID or exact_memory < 79_000:
                raise RuntimeError(f"created pod differs from exact EXP-076R GPU: {gpu}")
            return info
        _sleep(stop_at)
    raise TimeoutError(f"exact EXP-076R pod did not become SSH-ready: {pod_id}; last={last_error}")


def adopt_exact(pod_id: str, centers: set[str] | frozenset[str]) -> dict:
    listed = _exact_from_all(pod_id)
    if listed is None or str(listed.get("runtimeStatus") or "").lower() in TERMINAL_RUNTIME:
        raise RuntimeError("exact EXP-076R pod is absent or terminal")
    return wait_exact(pod_id, centers)


def delete_exact(pod_id: str) -> None:
    if _exact_from_all(pod_id) is None:
        return
    command(["runpodctl", "pod", "delete", pod_id], timeout=120)
    stop_at = time.monotonic() + 180
    while time.monotonic() < stop_at:
        if _exact_from_all(pod_id) is None:
            return
        time.sleep(3)
    raise TimeoutError("exact EXP-076R pod deletion was not confirmed with --all")


def _record(pod_id: str, created: datetime, deadline: datetime, gate: dict) -> dict[str, object]:
    return {"pod_id": pod_id, "pod_name": POD_NAME, "provider_created_at": created.isoformat(),
            "provider_terminate_after": deadline.isoformat(), "live_gate_at_launch": gate}


def _reconcile(on_created: Callable[[dict[str, object]], None] | None, created: datetime,
               deadline: datetime, gate: dict) -> str:
    stop_at, last_error = time.monotonic() + 30, None
    while True:
        try:
            matches = [pod for pod in _all_pods() if pod.get("name") == POD_NAME]
        except Exception as error:
            last_error = error
        else:
            if len(matches) > 1:
                raise CreationReconciliationError("ambiguous EXP-076R pods after creation failure")
            if matches:
                pod_id = matches[0].get("id")
                if not isinstance(pod_id, str) or not pod_id:
                    raise CreationReconciliationError("named EXP-076R pod lacks an exact ID")
                try:
                    if on_created:
                        on_created(_record(pod_id, created, deadline, gate))
                except BaseException as error:
                    delete_exact(pod_id)
                    raise _mark_cleanup_confirmed(error, pod_id)
                delete_exact(pod_id)
                return pod_id
        remaining = stop_at - time.monotonic()
        if remaining <= 0:
            raise CreationReconciliationError("could not prove absence of delayed EXP-076R pod") from last_error
        time.sleep(min(2.0, remaining))


def create_exact(*, on_created: Callable[[dict[str, object]], None] | None = None) -> tuple[dict, dict]:
    gate = live_gate()
    centers = tuple(str(center) for center in gate["available_data_centers"])
    created, deadline = datetime.now(UTC), hard_deadline()
    try:
        raw = command(create_arguments(deadline, centers), timeout=120)
    except BaseException as error:
        raise _mark_cleanup_confirmed(error, _reconcile(on_created, created, deadline, gate))
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as error:
        failure = RuntimeError("pod creation returned invalid JSON")
        raise _mark_cleanup_confirmed(failure, _reconcile(on_created, created, deadline, gate)) from error
    pod_id = payload.get("id") if isinstance(payload, dict) else None
    if not isinstance(pod_id, str) or not pod_id:
        failure = RuntimeError("pod creation returned no exact ID")
        raise _mark_cleanup_confirmed(failure, _reconcile(on_created, created, deadline, gate))
    record = _record(pod_id, created, deadline, gate)
    try:
        if on_created:
            on_created(record)
        return wait_exact(pod_id, frozenset(centers)), record
    except BaseException as error:
        delete_exact(pod_id)
        raise _mark_cleanup_confirmed(error, pod_id)
