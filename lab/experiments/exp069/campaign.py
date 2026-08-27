"""Frozen resource and cost contract for the EXP-069R live campaign."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

from .io import read_json, write_json
from .protocol import ACTIONS, PREFIX_SECONDS, TAIL_SECONDS, TOPOLOGY_SEEDS


GPU_ID = "NVIDIA A40"
GPU_DISPLAY = "A40"
GPU_RATE = 0.44
POD_NAME = "learn2design-exp068-exp069r-a40-20260827-secure"
IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
ALLOWED_DATA_CENTERS = frozenset({"CA-MTL-1", "EU-SE-1"})
CONTAINER_DISK_GB = 40
CONTAINER_DISK_PRICE_GB_MONTH = 0.10
POD_WINDOW_SECONDS = 14 * 60 * 60
TOPOLOGY_GUARD_SECONDS = 41 * 60
CLEANUP_RESERVE_SECONDS = 3 * 60
USER_COST_CEILING = 6.75
SCORED_SECONDS = len(TOPOLOGY_SEEDS) * (PREFIX_SECONDS + len(ACTIONS) * TAIL_SECONDS)


def projected_cost(rate: float, ambient_rate: float, seconds: int) -> float:
    if min(rate, ambient_rate, seconds) < 0:
        raise ValueError("cost inputs must be non-negative")
    hours_per_month = 365.0 * 24 / 12
    storage = CONTAINER_DISK_GB * CONTAINER_DISK_PRICE_GB_MONTH / hours_per_month
    return (rate + ambient_rate + storage) * seconds / 3600.0


def hard_deadline(now: datetime | None = None) -> str:
    start = now or datetime.now(UTC)
    return (start + timedelta(seconds=POD_WINDOW_SECONDS)).isoformat(timespec="seconds").replace(
        "+00:00", "Z"
    )


def validate_live_gate(user: dict, offers: list[dict]) -> dict[str, object]:
    balance = float(user["clientBalance"])
    ambient = float(user.get("currentSpendPerHr") or 0.0)
    maximum = projected_cost(GPU_RATE, ambient, POD_WINDOW_SECONDS)
    if maximum > USER_COST_CEILING or balance < maximum:
        raise RuntimeError(f"budget gate failed: balance={balance:.6f} projected={maximum:.6f}")
    matches = [row for row in offers if row.get("gpuId") == GPU_ID]
    if len(matches) != 1:
        raise RuntimeError("exact A40 offer is missing or ambiguous")
    offer = matches[0]
    centers = sorted(
        row["dataCenterId"]
        for row in offer.get("dataCenterAvailability", [])
        if row.get("dataCenterId") in ALLOWED_DATA_CENTERS and row.get("stockStatus") not in {None, "none"}
    )
    if (
        offer.get("displayName") != GPU_DISPLAY
        or offer.get("available") is not True
        or offer.get("secureCloud") is not True
        or float(offer.get("securePricePerHr", -1)) != GPU_RATE
        or not centers
    ):
        raise RuntimeError(f"exact A40 offer failed price or stock gate: {offer}")
    return {
        "balance": balance,
        "ambient_rate": ambient,
        "gpu_rate": GPU_RATE,
        "maximum_cost": maximum,
        "scored_gpu_seconds": SCORED_SECONDS,
        "provider_window_seconds": POD_WINDOW_SECONDS,
        "available_data_centers": centers,
    }


def create_arguments(deadline: str) -> list[str]:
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
        deadline,
    ]


def archive_stopped_attempt(run_root: Path, campaign: dict, lookup) -> None:
    resource = campaign.get("resource", {})
    pod_id, pod_name = resource.get("pod_id"), resource.get("pod_name")
    if pod_id is None and pod_name is None:
        return
    if not pod_id or not pod_name:
        raise ValueError("prior attempt has an incomplete resource identity")
    info = lookup(pod_id)
    if info.get("id") != pod_id or info.get("name") != pod_name:
        raise RuntimeError("prior attempt lookup differs from its exact resource")
    if info.get("runtimeStatus") not in {"stopped", "terminated"}:
        raise RuntimeError("prior attempt still owns a live resource")
    destination = Path(run_root) / "attempts" / pod_id / "campaign.json"
    if destination.is_file():
        if read_json(destination) != campaign:
            raise RuntimeError("archived prior attempt differs from the campaign ledger")
        return
    write_json(destination, campaign)
