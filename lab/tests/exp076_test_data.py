"""Shared provider fixtures for EXP-076 tests."""

from __future__ import annotations

from lab.experiments.exp076 import resource


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def offer() -> dict:
    return {
        "gpuId": resource.GPU_ID,
        "displayName": resource.GPU_DISPLAY,
        "available": True,
        "secureCloud": True,
        "securePricePerHr": resource.GPU_RATE,
        "dataCenterAvailability": [
            {"dataCenterId": "EUR-IS-3", "stockStatus": "Low"},
            {"dataCenterId": "US-CA-2", "stockStatus": "none"},
        ],
    }


def pod(
    pod_id: str = "pod-exp076",
    *,
    runtime: str = "running",
    name: str = resource.POD_NAME,
) -> dict:
    desired = "RUNNING" if runtime == "running" else "EXITED"
    return {
        "id": pod_id,
        "name": name,
        "gpuCount": 1,
        "imageName": resource.IMAGE,
        "costPerHr": resource.GPU_RATE,
        "containerDiskInGb": resource.CONTAINER_DISK_GB,
        "volumeInGb": 0,
        "volumeMountPath": "/workspace",
        "runtimeStatus": runtime,
        "desiredStatus": desired,
        "machine": {
            "gpuId": resource.GPU_ID,
            "secureCloud": True,
            "dataCenterId": "EUR-IS-3",
        },
        "ports": ["22/tcp"],
        "ssh": {"id": pod_id, "name": name, "ip": "127.0.0.1", "port": 22},
    }
