"""Exact RunPod and spend contract for EXP-073."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

GPU_ID = "NVIDIA A100-SXM4-80GB"
GPU_DISPLAY = "A100 SXM"
GPU_RATE = 1.59
POD_NAME = "learn2design-exp073-resume-scale-a100sxm-20260901"
IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
CONTAINER_DISK_GB = 40
POD_WINDOW_SECONDS = 7 * 60 * 60
BALANCE_FLOOR = 4.0
MAXIMUM_COST = 12.0
SCORED_SECONDS = 7 * 1200 + 2 * 3600 + 6 * 600


def _storage_rate() -> float:
    return CONTAINER_DISK_GB * 0.10 / (365.0 * 24 / 12)


def maximum_campaign_cost() -> float:
    return (GPU_RATE + _storage_rate()) * POD_WINDOW_SECONDS / 3600


def hard_deadline(now: datetime | None = None) -> datetime:
    return (now or datetime.now(UTC)) + timedelta(seconds=POD_WINDOW_SECONDS)


def validate_live_gate(user: dict, offers: list[dict]) -> dict[str, object]:
    maximum = maximum_campaign_cost()
    if maximum > MAXIMUM_COST:
        raise RuntimeError("frozen provider window exceeds the approved campaign cap")
    balance = float(user["clientBalance"])
    ambient = float(user.get("currentSpendPerHr") or 0.0)
    projected = balance - maximum - ambient * POD_WINDOW_SECONDS / 3600
    if projected < BALANCE_FLOOR:
        raise RuntimeError(f"balance floor failed: balance={balance:.6f} maximum={maximum:.6f}")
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
        raise RuntimeError("exact A100 SXM offer failed price or stock gate")
    return {
        "balance": balance,
        "ambient_rate": ambient,
        "gpu_rate": GPU_RATE,
        "maximum_campaign_cost": maximum,
        "approved_cost_cap": MAXIMUM_COST,
        "projected_balance": projected,
        "available_data_centers": centers,
    }


def create_arguments(deadline: datetime) -> list[str]:
    text = deadline.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    return [
        "runpodctl", "pod", "create", "--name", POD_NAME, "--cloud-type", "SECURE",
        "--gpu-id", GPU_ID, "--gpu-count", "1", "--image", IMAGE,
        "--container-disk-in-gb", str(CONTAINER_DISK_GB), "--ports", "22/tcp",
        "--terminate-after", text,
    ]
