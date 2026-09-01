"""Exact RunPod inspection, creation, adoption, and cleanup for EXP-075."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from pathlib import Path

from lab.experiments.exp069.remote import command, ssh
from lab.experiments.exp072.runner import write_json_durable

from .execution import KEY
from .pod_contract import require_exact_running_pod
from .resource import (
    GPU_ID,
    POD_NAME,
    create_arguments,
    hard_deadline,
    validate_live_gate,
)

RESUMABLE_STATUSES = {
    "provisioned",
    "remote_seed_running",
    "remote_setup_running",
    "runtime_probe_running",
    "scientific_matrix_running",
    "recovery_required",
}


def live_gate() -> dict[str, object]:
    if "--terminate-after" not in command(["runpodctl", "pod", "create", "--help"], timeout=60):
        raise RuntimeError("runpodctl lacks provider termination deadline support")
    user = json.loads(command(["runpodctl", "user"], timeout=60))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"], timeout=60))
    pods = json.loads(command(["runpodctl", "pod", "list"], timeout=60))
    return validate_live_gate(user, offers, pods)


def _pod_get(pod_id: str) -> dict:
    return json.loads(command(["runpodctl", "pod", "get", pod_id, "--include-machine"], timeout=60))


def wait_exact(pod_id: str) -> dict:
    stop_at = time.monotonic() + 600
    while time.monotonic() < stop_at:
        info = _pod_get(pod_id)
        if str(info.get("runtimeStatus", "")).lower() in {"exited", "terminated", "stopped"}:
            raise RuntimeError(f"exact EXP-075 pod terminated before readiness: {pod_id}")
        if info.get("runtimeStatus") == "running" and (info.get("ssh") or {}).get("ip"):
            require_exact_running_pod(info, pod_id)
            gpu = ssh(info, KEY, "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits")
            name, memory = [part.strip() for part in gpu.split(",")]
            if name == GPU_ID and int(memory) >= 79_000:
                return info
            raise RuntimeError(f"created pod differs from exact EXP-075 contract: {info}; gpu={gpu}")
        time.sleep(5)
    raise TimeoutError(f"exact EXP-075 pod did not become SSH-ready: {pod_id}")


def delete_exact(pod_id: str) -> None:
    try:
        info = _pod_get(pod_id)
    except Exception:
        live = json.loads(command(["runpodctl", "pod", "list"], timeout=60))
        matches = [row for row in live if row.get("id") == pod_id]
        if not matches:
            return
        info = matches[0]
    if info.get("id") != pod_id or info.get("name") != POD_NAME:
        raise RuntimeError("refusing to delete a pod that differs from exact EXP-075 identity")
    command(["runpodctl", "pod", "delete", pod_id], timeout=120)
    stop_at = time.monotonic() + 180
    while time.monotonic() < stop_at:
        live = json.loads(command(["runpodctl", "pod", "list"], timeout=60))
        if not any(row.get("id") == pod_id for row in live):
            return
        time.sleep(3)
    raise TimeoutError("exact EXP-075 pod deletion was not confirmed")


def provision(path: Path, campaign: dict) -> tuple[dict, dict]:
    created_at = datetime.now(UTC)
    gate, deadline = live_gate(), hard_deadline(created_at)
    created = json.loads(command(create_arguments(deadline), timeout=120))
    pod_id = created.get("id")
    if not isinstance(pod_id, str) or not pod_id:
        raise RuntimeError("pod creation returned no exact ID")
    updated = campaign | {
        "status": "provisioned",
        "resource": {"pod_id": pod_id, "pod_name": POD_NAME},
        "provider_created_at": created_at.isoformat(),
        "provider_terminate_after": deadline.isoformat(),
        "live_gate_at_launch": gate,
    }
    try:
        write_json_durable(path, updated)
        return wait_exact(pod_id), updated
    except BaseException as error:
        cleanup_running = updated | {
            "status": "cleanup_running",
            "terminal_status_before_cleanup": "failed",
            "error_type": type(error).__name__,
            "error": str(error),
            "cleanup_permitted": True,
            "resource_cleanup_confirmed": False,
        }
        write_json_durable(path, cleanup_running)
        cleanup, cleanup_error = False, None
        try:
            delete_exact(pod_id)
            cleanup = True
        except BaseException as deletion_error:
            cleanup_error = {"error_type": type(deletion_error).__name__, "error": str(deletion_error)}
        write_json_durable(
            path,
            cleanup_running
            | {
                "status": "failed" if cleanup else "cleanup_required",
                "resource_cleanup_confirmed": cleanup,
                "resource_cleanup_error": cleanup_error,
            },
        )
        raise


def acquire(path: Path, campaign: dict) -> tuple[dict, dict]:
    if campaign.get("status") == "local_preflight_passed":
        return provision(path, campaign)
    if campaign.get("status") not in RESUMABLE_STATUSES:
        raise PermissionError("EXP-075 campaign is not launchable or resumable")
    identity = campaign.get("resource")
    if not isinstance(identity, dict):
        raise PermissionError("resumable campaign lacks exact resource identity")
    pod_id = identity.get("pod_id")
    if not isinstance(pod_id, str) or identity.get("pod_name") != POD_NAME:
        raise PermissionError("resumable campaign resource identity mismatch")
    return wait_exact(pod_id), campaign
