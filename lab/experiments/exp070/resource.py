"""Exact RunPod resource and spend contract for the initial EXP-070 wave."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from .protocol import ARMS, BUDGET_SECONDS, INITIAL_TOPOLOGY_SEEDS


GPU_ID = "NVIDIA A100-SXM4-80GB"
GPU_DISPLAY = "A100 SXM"
GPU_RATE = 1.59
WAVE_A_POD_NAME = "learn2design-exp070-wave-a-a100sxm-20260831"
WAVE_B_POD_NAME = "learn2design-exp070-wave-b-a100sxm-20260831"
POD_NAME = WAVE_A_POD_NAME
IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
CONTAINER_DISK_GB = 40
POD_WINDOW_SECONDS = 3 * 60 * 60 + 50 * 60
BALANCE_FLOOR = 4.0
SCORED_SECONDS = len(INITIAL_TOPOLOGY_SEEDS) * len(ARMS) * BUDGET_SECONDS


def hard_deadline(now: datetime | None = None) -> datetime:
    return (now or datetime.now(UTC)) + timedelta(seconds=POD_WINDOW_SECONDS)


def _deadline_text(deadline: datetime) -> str:
    return deadline.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def projected_cost(ambient_rate: float) -> float:
    if ambient_rate < 0:
        raise ValueError("ambient rate must be non-negative")
    storage_rate = CONTAINER_DISK_GB * 0.10 / (365.0 * 24 / 12)
    return (GPU_RATE + ambient_rate + storage_rate) * POD_WINDOW_SECONDS / 3600


def validate_live_gate(user: dict, offers: list[dict]) -> dict[str, object]:
    balance = float(user["clientBalance"])
    ambient = float(user.get("currentSpendPerHr") or 0.0)
    maximum = projected_cost(ambient)
    projected_balance = balance - maximum
    if projected_balance < BALANCE_FLOOR:
        raise RuntimeError(
            f"balance floor failed: balance={balance:.6f} maximum={maximum:.6f}"
        )
    matches = [offer for offer in offers if offer.get("gpuId") == GPU_ID]
    if len(matches) != 1:
        raise RuntimeError("exact A100 SXM offer is missing or ambiguous")
    offer = matches[0]
    centers = sorted(
        item["dataCenterId"]
        for item in offer.get("dataCenterAvailability", [])
        if item.get("stockStatus") not in {None, "none"}
    )
    if (
        offer.get("displayName") != GPU_DISPLAY
        or offer.get("available") is not True
        or offer.get("secureCloud") is not True
        or float(offer.get("securePricePerHr", -1)) != GPU_RATE
        or not centers
    ):
        raise RuntimeError(f"exact A100 SXM offer failed price or stock gate: {offer}")
    return {
        "balance": balance,
        "ambient_rate": ambient,
        "gpu_rate": GPU_RATE,
        "maximum_cost": maximum,
        "projected_balance": projected_balance,
        "available_data_centers": centers,
    }


def create_arguments(deadline: datetime, pod_name: str = POD_NAME) -> list[str]:
    return [
        "runpodctl", "pod", "create", "--name", pod_name, "--cloud-type", "SECURE",
        "--gpu-id", GPU_ID, "--gpu-count", "1", "--image", IMAGE,
        "--container-disk-in-gb", str(CONTAINER_DISK_GB), "--ports", "22/tcp",
        "--terminate-after", _deadline_text(deadline),
    ]
