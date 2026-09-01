"""Durable exact-resource cleanup transitions for EXP-076."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from . import provider
from .failure_artifacts import FailureArtifactInvalid, merge_failure_manifest
from .ledger import read_json, write_json
from .resource import POD_NAME


def record_failure(path: Path, error: BaseException) -> tuple[BaseException, bool]:
    """Persist a failure and authorize cleanup only for exact terminal worker evidence."""
    ledger = read_json(path)
    try:
        failure_manifest = merge_failure_manifest(ledger, error)
    except FailureArtifactInvalid as manifest_error:
        error = manifest_error
        failure_manifest = dict(ledger.get("failure_artifact_manifest", {}))
    artifact_id = getattr(error, "failure_artifact_id", None)
    entry = getattr(error, "failure_artifact_entry", None)
    resource = ledger.get("resource", {})
    cleanup_confirmed = (
        getattr(error, "resource_cleanup_confirmed", False) is True
        and isinstance(resource, dict)
        and getattr(error, "cleaned_resource_id", None) == resource.get("pod_id")
        and resource.get("pod_name") == POD_NAME
    )
    cleanup_permitted = (
        isinstance(artifact_id, str)
        and isinstance(entry, dict)
        and failure_manifest.get(artifact_id) == entry
        and getattr(error, "cleanup_permitted", True) is not False
    )
    write_json(
        path,
        ledger
        | {
            "status": "failed" if cleanup_permitted or cleanup_confirmed else "recovery_required",
            "error_type": type(error).__name__,
            "error": str(error),
            "failure_artifact_manifest": failure_manifest,
            "cleanup_permitted": cleanup_permitted,
            "resource_cleanup_confirmed": cleanup_confirmed,
        },
    )
    return error, cleanup_permitted


def cleanup_bound(path: Path, pod_id: str, terminal_status: str) -> None:
    write_json(
        path,
        read_json(path)
        | {
            "status": "cleanup_running",
            "terminal_status_before_cleanup": terminal_status,
            "cleanup_permitted": True,
            "resource_cleanup_confirmed": False,
        },
    )
    provider.delete_exact(pod_id)
    write_json(
        path,
        read_json(path)
        | {
            "status": terminal_status,
            "resource_cleanup_confirmed": True,
            "cleanup_confirmed_at": datetime.now(UTC).isoformat(),
        },
    )


def recover_cleanup(path: Path) -> dict:
    ledger = read_json(path)
    recoverable = ledger.get("status") in {"cleanup_required", "cleanup_running"}
    if not recoverable or ledger.get("cleanup_permitted") is not True:
        raise PermissionError("EXP-076 ledger does not authorize cleanup-only recovery")
    resource = ledger.get("resource", {})
    pod_id = resource.get("pod_id")
    if not isinstance(pod_id, str) or resource.get("pod_name") != POD_NAME:
        raise PermissionError("cleanup ledger lacks exact EXP-076 pod identity")
    cleanup_bound(path, pod_id, str(ledger["terminal_status_before_cleanup"]))
    return read_json(path)
