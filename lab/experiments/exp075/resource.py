"""Exact secure A100 and hard spend contract for EXP-075."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from . import protocol

GPU_ID = "NVIDIA A100-SXM4-80GB"
GPU_DISPLAY = "A100 SXM"
GPU_RATE = 1.59
POD_NAME = "learn2design-exp075-replicated-parallel8-a100sxm-20260901"
IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
CONTAINER_DISK_GB = 40
POD_WINDOW_SECONDS = 3 * 60 * 60 + 20 * 60
BALANCE_FLOOR = 4.0
MAXIMUM_COST = 5.50
SCORED_SECONDS = len(protocol.ordered_tasks()) * protocol.BUDGET_SECONDS


def _storage_rate() -> float:
    return CONTAINER_DISK_GB * 0.10 / (365.0 * 24 / 12)


def maximum_campaign_cost() -> float:
    return (GPU_RATE + _storage_rate()) * POD_WINDOW_SECONDS / 3600


def hard_deadline(now: datetime | None = None) -> datetime:
    return (now or datetime.now(UTC)) + timedelta(seconds=POD_WINDOW_SECONDS)


def validate_live_gate(user: dict, offers: list[dict], active_pods: list[dict]) -> dict[str, object]:
    maximum = maximum_campaign_cost()
    if maximum > MAXIMUM_COST:
        raise RuntimeError("provider window exceeds the approved $5.50 campaign cap")
    if active_pods:
        identities = [(pod.get("id"), pod.get("name")) for pod in active_pods]
        raise RuntimeError(f"live resource gate requires zero active pods: {identities}")
    balance = float(user["clientBalance"])
    ambient = float(user.get("currentSpendPerHr") or 0.0)
    projected = balance - maximum - ambient * POD_WINDOW_SECONDS / 3600
    if projected < BALANCE_FLOOR:
        raise RuntimeError(f"balance floor failed: balance={balance:.6f} maximum={maximum:.6f} ambient={ambient:.6f}")
    matches = [offer for offer in offers if offer.get("gpuId") == GPU_ID]
    if len(matches) != 1:
        raise RuntimeError("exact A100-SXM4-80GB offer is missing or ambiguous")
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
        raise RuntimeError("exact secure A100 offer failed price or stock gate")
    return {
        "balance": balance,
        "ambient_rate": ambient,
        "active_pod_count": 0,
        "gpu_rate": GPU_RATE,
        "maximum_campaign_cost": maximum,
        "approved_cost_cap": MAXIMUM_COST,
        "projected_balance": projected,
        "balance_floor": BALANCE_FLOOR,
        "available_data_centers": centers,
    }


def create_arguments(deadline: datetime) -> list[str]:
    text = deadline.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    return [
        "runpodctl",
        "pod",
        "create",
        "--name",
        POD_NAME,
        "--cloud-type",
        "SECURE",
        "--gpu-id",
        GPU_ID,
        "--gpu-count",
        "1",
        "--image",
        IMAGE,
        "--container-disk-in-gb",
        str(CONTAINER_DISK_GB),
        "--ports",
        "22/tcp",
        "--terminate-after",
        text,
    ]
