"""Exact H100, image, deadline, and spend contract for EXP-076."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

GPU_ID = "NVIDIA H100 80GB HBM3"
GPU_DISPLAY = "H100 SXM"
GPU_RATE = 3.29
POD_NAME = "learn2design-exp076-naadam-h100sxm-20260901"
IMAGE_SOURCE = "runpod/base"
IMAGE_DIGEST = "sha256:994db8991ce40574f9ca83d24bb88c5b1fabb0581fd6fea62254e3762306e980"
IMAGE = f"{IMAGE_SOURCE}@{IMAGE_DIGEST}"
MIN_CUDA_VERSION = "13.0"
CONTAINER_DISK_GB = 40
POD_WINDOW_SECONDS = 5_700
BALANCE_FLOOR = 4.0
MAXIMUM_COST = 5.50


def storage_rate() -> float:
    return CONTAINER_DISK_GB * 0.10 / (365.0 * 24 / 12)


def maximum_campaign_cost() -> float:
    return (GPU_RATE + storage_rate()) * POD_WINDOW_SECONDS / 3600


def hard_deadline(now: datetime | None = None) -> datetime:
    return (now or datetime.now(UTC)) + timedelta(seconds=POD_WINDOW_SECONDS)


def _active_pods(all_pods: list[dict]) -> list[dict]:
    inactive_runtime = {"exited", "stopped", "terminated"}
    inactive_desired = {"EXITED", "TERMINATED"}
    active = []
    for pod in all_pods:
        runtime = str(pod.get("runtimeStatus") or "").lower()
        desired = str(pod.get("desiredStatus") or "").upper()
        if runtime in inactive_runtime:
            continue
        if not runtime and desired in inactive_desired:
            continue
        active.append(pod)
    return active


def _stocked_centers(offer: dict) -> list[str]:
    centers = []
    for item in offer.get("dataCenterAvailability") or []:
        status = str(item.get("stockStatus") or "none").lower()
        center = item.get("dataCenterId")
        if status != "none" and isinstance(center, str) and center:
            centers.append(center)
    return sorted(set(centers))


def validate_live_gate(user: dict, offers: list[dict], all_pods: list[dict]) -> dict[str, object]:
    maximum = maximum_campaign_cost()
    if maximum > MAXIMUM_COST:
        raise RuntimeError("provider window exceeds the approved $5.50 campaign cap")
    reused = [(pod.get("id"), pod.get("name")) for pod in all_pods if pod.get("name") == POD_NAME]
    if reused:
        raise RuntimeError(f"reserved pod name already exists: {reused}")
    active = _active_pods(all_pods)
    if active:
        identities = [(pod.get("id"), pod.get("name")) for pod in active]
        raise RuntimeError(f"live resource gate requires zero active pods: {identities}")
    balance = float(user["clientBalance"])
    ambient = float(user.get("currentSpendPerHr") or 0.0)
    ambient_cost = ambient * POD_WINDOW_SECONDS / 3600
    total_exposure = maximum + ambient_cost
    if total_exposure > MAXIMUM_COST:
        raise RuntimeError(f"total exposure exceeds the approved $5.50 campaign cap: {total_exposure:.6f}")
    projected = balance - total_exposure
    if projected < BALANCE_FLOOR:
        raise RuntimeError(f"balance floor failed: balance={balance:.6f} maximum={maximum:.6f} ambient={ambient:.6f}")
    matches = [offer for offer in offers if offer.get("gpuId") == GPU_ID]
    if len(matches) != 1:
        raise RuntimeError("exact H100-SXM offer is missing or ambiguous")
    offer = matches[0]
    centers = _stocked_centers(offer)
    if (
        offer.get("displayName") != GPU_DISPLAY
        or offer.get("available") is not True
        or offer.get("secureCloud") is not True
        or float(offer.get("securePricePerHr", -1)) != GPU_RATE
        or not centers
    ):
        raise RuntimeError("exact secure H100 offer failed price or stock gate")
    return {
        "balance": balance,
        "ambient_rate": ambient,
        "ambient_window_cost": ambient_cost,
        "active_pod_count": 0,
        "gpu_rate": GPU_RATE,
        "storage_rate": storage_rate(),
        "maximum_campaign_cost": maximum,
        "total_exposure": total_exposure,
        "approved_cost_cap": MAXIMUM_COST,
        "projected_balance": projected,
        "balance_floor": BALANCE_FLOOR,
        "available_data_centers": centers,
    }


def create_arguments(deadline: datetime, data_centers: list[str] | tuple[str, ...]) -> list[str]:
    centers = sorted(set(data_centers))
    if not centers:
        raise ValueError("creation requires at least one live stocked data center")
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
        "--min-cuda-version",
        MIN_CUDA_VERSION,
        "--container-disk-in-gb",
        str(CONTAINER_DISK_GB),
        "--volume-in-gb",
        "0",
        "--ports",
        "22/tcp",
        "--data-center-ids",
        ",".join(centers),
        "--terminate-after",
        text,
    ]
