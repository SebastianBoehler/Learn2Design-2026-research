"""Exact-target EXP-069 campaign manifest and orchestration entrypoint."""

from __future__ import annotations

import json
from pathlib import Path

from .protocol import (
    ARTIFACT_SHA256,
    DATASET_SHA256,
    EXPERIMENT,
    OPTIMIZER_SEED,
    PREFIX_SECONDS,
    TAIL_SECONDS,
    TOPOLOGY_SEEDS,
)


def _sha(value: str, field: str) -> str:
    if len(value) != 64 or any(character not in "0123456789abcdef" for character in value):
        raise ValueError(f"{field} must be lowercase SHA-256")
    return value


def build_campaign(
    source_sha256: str,
    artifact_sha256: str = ARTIFACT_SHA256,
    dataset_sha256: str = DATASET_SHA256,
    *,
    pod_id: str | None = None,
    pod_name: str | None = None,
) -> dict[str, object]:
    _sha(source_sha256, "source_sha256")
    _sha(artifact_sha256, "artifact_sha256")
    _sha(dataset_sha256, "dataset_sha256")
    if (pod_id is None) != (pod_name is None):
        raise ValueError("pod ID and name must be provided together")
    return {
        "schema_version": 1,
        "experiment": EXPERIMENT,
        "status": "prepared",
        "source_sha256": source_sha256,
        "artifact_sha256": artifact_sha256,
        "dataset_sha256": dataset_sha256,
        "topology_seeds": list(TOPOLOGY_SEEDS),
        "optimizer_seed": OPTIMIZER_SEED,
        "prefix_seconds": PREFIX_SECONDS,
        "tail_seconds": TAIL_SECONDS,
        "resource": {"pod_id": pod_id, "pod_name": pod_name},
        "codabench_mutation_authorized": False,
    }


def validate_launch_target(pod_id: str, pod_name: str, campaign: dict) -> None:
    resource = campaign.get("resource")
    if not isinstance(resource, dict) or resource.get("pod_id") != pod_id or resource.get("pod_name") != pod_name:
        raise ValueError("target differs from the exact approved pod")
    if not pod_id or not pod_name:
        raise ValueError("approved pod ID and name must be non-empty")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch", "resume", "sync", "stop"))
    parser.add_argument("--campaign", type=Path, required=True)
    args = parser.parse_args()
    campaign = json.loads(args.campaign.read_text(encoding="utf-8"))
    resource = campaign.get("resource", {})
    validate_launch_target(resource.get("pod_id"), resource.get("pod_name"), campaign)
    if args.command != "preflight":
        raise RuntimeError(f"{args.command} is unavailable until the remote transport is frozen")
    print(json.dumps(campaign, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
