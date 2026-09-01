"""Fail-closed operational pod identity for EXP-076."""

from __future__ import annotations

from collections.abc import Collection

from .resource import CONTAINER_DISK_GB, GPU_ID, GPU_RATE, IMAGE, POD_NAME


class PodContractIncomplete(RuntimeError):
    """The provider response cannot prove the operational contract."""


class PodContractMismatch(RuntimeError):
    """The provider response proves a difference from the bound pod."""


def _required(value: dict, field: str) -> object:
    if field not in value:
        raise PodContractIncomplete(f"pod response lacks {field}")
    return value[field]


def require_exact_running_pod(
    info: dict,
    pod_id: str,
    allowed_data_centers: Collection[str] | None = None,
) -> None:
    if not isinstance(info, dict):
        raise PodContractIncomplete("pod response is not an object")
    expected = {
        "id": pod_id,
        "name": POD_NAME,
        "gpuCount": 1,
        "imageName": IMAGE,
        "costPerHr": GPU_RATE,
        "containerDiskInGb": CONTAINER_DISK_GB,
        "volumeInGb": 0,
        "volumeMountPath": "/workspace",
        "runtimeStatus": "running",
        "desiredStatus": "RUNNING",
    }
    mismatches = {}
    for field, expected_value in expected.items():
        actual = _required(info, field)
        if actual != expected_value:
            mismatches[field] = (actual, expected_value)
    machine = _required(info, "machine")
    if not isinstance(machine, dict):
        raise PodContractIncomplete("pod response lacks machine identity")
    for field, expected_value in {"gpuId": GPU_ID, "secureCloud": True}.items():
        actual = _required(machine, field)
        if actual != expected_value:
            mismatches[f"machine.{field}"] = (actual, expected_value)
    center = _required(machine, "dataCenterId")
    if not isinstance(center, str) or not center:
        raise PodContractIncomplete("pod response lacks machine.dataCenterId")
    if allowed_data_centers is not None and center not in allowed_data_centers:
        mismatches["machine.dataCenterId"] = (center, sorted(allowed_data_centers))
    ports = _required(info, "ports")
    if not isinstance(ports, list):
        raise PodContractIncomplete("pod response lacks port identity")
    if "22/tcp" not in ports:
        mismatches["ports"] = (ports, ["22/tcp"])
    ssh = _required(info, "ssh")
    if not isinstance(ssh, dict):
        raise PodContractIncomplete("pod response lacks SSH identity")
    for field, expected_value in (("id", pod_id), ("name", POD_NAME)):
        actual = _required(ssh, field)
        if actual != expected_value:
            mismatches[f"ssh.{field}"] = (actual, expected_value)
    if not isinstance(_required(ssh, "ip"), str) or not isinstance(_required(ssh, "port"), int):
        raise PodContractIncomplete("pod response has incomplete SSH endpoint")
    if mismatches:
        raise PodContractMismatch(f"exact EXP-076 pod contract mismatch: {mismatches}")
