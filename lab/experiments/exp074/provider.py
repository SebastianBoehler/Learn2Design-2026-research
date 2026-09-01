"""Exact provider validation, provisioning, and cleanup for EXP-074."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from pathlib import Path

from lab.experiments.exp069.io import write_json
from lab.experiments.exp069.remote import command, pod_get, ssh

from .execution import KEY
from .resource import GPU_ID, GPU_RATE, IMAGE, POD_NAME, create_arguments, hard_deadline, validate_live_gate

RESUMABLE_STATUSES = {
    "provisioned",
    "remote_setup_running",
    "recovery_candidate_running",
    "matched_control_running",
    "population_scaling_running",
}


def live_gate() -> dict[str, object]:
    if "--terminate-after" not in command(["runpodctl", "pod", "create", "--help"]):
        raise RuntimeError("runpodctl lacks provider termination deadline support")
    user = json.loads(command(["runpodctl", "user"]))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"]))
    return validate_live_gate(user, offers)


def wait_exact(pod_id: str) -> dict:
    stop_at = time.monotonic() + 600
    while time.monotonic() < stop_at:
        info = pod_get(pod_id)
        if info.get("runtimeStatus") == "running" and (info.get("ssh") or {}).get("ip"):
            gpu = ssh(info, KEY, "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits")
            name, memory = [part.strip() for part in gpu.split(",")]
            exact = {"id": pod_id, "name": POD_NAME, "gpuCount": 1, "imageName": IMAGE}
            if (
                all(info.get(field) == value for field, value in exact.items())
                and name == GPU_ID
                and int(memory) >= 79_000
                and float(info.get("costPerHr", -1)) == GPU_RATE
            ):
                return info
            raise RuntimeError(f"created pod differs from exact contract: {info}; gpu={gpu}")
        time.sleep(5)
    raise TimeoutError(f"exact EXP-074 pod did not become SSH-ready: {pod_id}")


def delete_exact(pod_id: str) -> None:
    try:
        info = pod_get(pod_id)
    except Exception:
        live = json.loads(command(["runpodctl", "pod", "list"]))
        matches = [row for row in live if row.get("id") == pod_id]
        if not matches:
            return
        info = matches[0]
    if info.get("id") != pod_id or info.get("name") != POD_NAME:
        raise RuntimeError("refusing to delete a pod that differs from exact campaign identity")
    command(["runpodctl", "pod", "delete", pod_id])
    stop_at = time.monotonic() + 180
    while time.monotonic() < stop_at:
        live = json.loads(command(["runpodctl", "pod", "list"]))
        if not any(row.get("id") == pod_id for row in live):
            return
        time.sleep(3)
    raise TimeoutError("exact EXP-074 pod deletion was not confirmed")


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
        write_json(path, updated)
        return wait_exact(pod_id), updated
    except BaseException as error:
        cleanup, cleanup_error = False, None
        try:
            delete_exact(pod_id)
            cleanup = True
        except BaseException as deletion_error:
            cleanup_error = {"error_type": type(deletion_error).__name__, "error": str(deletion_error)}
        try:
            write_json(
                path,
                updated
                | {
                    "status": "failed",
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "resource_cleanup_confirmed": cleanup,
                    "resource_cleanup_error": cleanup_error,
                },
            )
        except BaseException:
            pass
        raise


def acquire(path: Path, campaign: dict) -> tuple[dict, dict]:
    if campaign.get("status") == "local_preflight_passed":
        return provision(path, campaign)
    if campaign.get("status") not in RESUMABLE_STATUSES:
        raise PermissionError("campaign is not launchable or resumable")
    identity = campaign.get("resource")
    if not isinstance(identity, dict):
        raise PermissionError("resumable campaign lacks exact resource identity")
    pod_id = identity.get("pod_id")
    if not isinstance(pod_id, str) or identity.get("pod_name") != POD_NAME:
        raise PermissionError("resumable campaign resource identity mismatch")
    return wait_exact(pod_id), campaign
