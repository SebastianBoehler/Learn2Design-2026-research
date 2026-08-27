"""One-pod exact-ID lifecycle for the approved EXP-068/069S GPU campaign."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
import shutil
import time

from lab.experiments.exp068.preflight import run_preflight

from .campaign import (
    ALLOWED_DATA_CENTERS,
    CLEANUP_RESERVE_SECONDS,
    GPU_ID,
    GPU_RATE,
    IMAGE,
    POD_NAME,
    POD_WINDOW_SECONDS,
    TOPOLOGY_GUARD_SECONDS,
    archive_stopped_attempt,
    create_arguments,
    hard_deadline,
    validate_live_gate,
)
from .execution import KEY, prepare_remote, run_gpu_preflight, run_seed, sync_results
from .identity import ROOT, require_source, sha256_file, source_fingerprint
from .io import read_json, write_json
from .protocol import ARTIFACT_SHA256, DATASET_SHA256, EXPERIMENT, TOPOLOGY_SEEDS
from .remote import command, launch_stop_watchdog, pod_get, ssh
from .runner import ARTIFACT, RESULTS
from .summary import summarize_campaign


ARTIFACT_SOURCE = ROOT / "run_data/exp065_role_prior_action_labels/frozen_exp060_role_prior.json"
RUN_ROOT = ROOT / "run_data/exp069s_action_viability"
DEFAULT_CAMPAIGN = RUN_ROOT / "campaign.json"
ATTEMPT = RUN_ROOT / "active_attempt.json"
WATCHDOG_LOG = RUN_ROOT / "watchdog.log"
SUMMARY = RUN_ROOT / "wave_a_summary.json"


def build_campaign(
    source_sha256: str,
    artifact_sha256: str = ARTIFACT_SHA256,
    dataset_sha256: str = DATASET_SHA256,
    *,
    pod_id: str | None = None,
    pod_name: str | None = None,
) -> dict[str, object]:
    for value, field in (
        (source_sha256, "source_sha256"),
        (artifact_sha256, "artifact_sha256"),
        (dataset_sha256, "dataset_sha256"),
    ):
        if len(value) != 64 or any(character not in "0123456789abcdef" for character in value):
            raise ValueError(f"{field} must be lowercase SHA-256")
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
        "resource": {"pod_id": pod_id, "pod_name": pod_name},
        "codabench_mutation_authorized": False,
    }


def validate_launch_target(pod_id: str, pod_name: str, campaign: dict) -> None:
    resource = campaign.get("resource")
    if (
        not isinstance(resource, dict)
        or resource.get("pod_id") != pod_id
        or resource.get("pod_name") != pod_name
    ):
        raise ValueError("target differs from the exact approved pod")
    if not pod_id or not pod_name:
        raise ValueError("approved pod ID and name must be non-empty")


def _freeze_artifact() -> None:
    if sha256_file(ARTIFACT_SOURCE) != ARTIFACT_SHA256:
        raise RuntimeError("source role-prior artifact changed")
    ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    if ARTIFACT.exists():
        if sha256_file(ARTIFACT) != ARTIFACT_SHA256:
            raise RuntimeError("frozen EXP-069 role-prior artifact is dirty")
        return
    temporary = ARTIFACT.with_name(f".{ARTIFACT.name}.tmp")
    shutil.copyfile(ARTIFACT_SOURCE, temporary)
    if sha256_file(temporary) != ARTIFACT_SHA256:
        temporary.unlink(missing_ok=True)
        raise RuntimeError("role-prior artifact changed while freezing")
    temporary.replace(ARTIFACT)


def _live_gate() -> dict[str, object]:
    help_text = command(["runpodctl", "pod", "create", "--help"])
    if "--terminate-after" not in help_text:
        raise RuntimeError("runpodctl lacks the provider termination deadline")
    user = json.loads(command(["runpodctl", "user"]))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"]))
    return validate_live_gate(user, offers)


def preflight(path: Path) -> dict:
    _freeze_artifact()
    source = source_fingerprint()
    existing = read_json(path) if path.is_file() else None
    if existing:
        archive_stopped_attempt(RUN_ROOT, existing, pod_get)
    local_probe = run_preflight(
        ROOT / "run_data/exp068_active_trajectory_preflight/preregistration.json"
    )
    if local_probe.get("objective_evaluations") != 0:
        raise RuntimeError("EXP-068 local preflight evaluated the Objective")
    gate = _live_gate()
    campaign = build_campaign(source) | {
        "status": "local_preflight_passed",
        "planned_resource": {
            "pod_name": POD_NAME,
            "gpu_id": GPU_ID,
            "secure_cloud": True,
            "gpu_rate": GPU_RATE,
            "image": IMAGE,
        },
        "live_gate": gate,
        "local_exp068_preflight": local_probe,
    }
    write_json(path, campaign)
    return campaign


def _stop_exact(pod_id: str) -> None:
    info = pod_get(pod_id)
    if info.get("runtimeStatus") in {"stopped", "terminated"}:
        return
    command(["runpodctl", "pod", "stop", pod_id])
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        if pod_get(pod_id).get("runtimeStatus") in {"stopped", "terminated"}:
            return
        time.sleep(3)
    raise TimeoutError(f"exact pod did not stop: {pod_id}")


def _wait_exact(pod_id: str, deadline: str) -> dict:
    stop_at = time.monotonic() + 600
    while time.monotonic() < stop_at:
        info = pod_get(pod_id)
        if info.get("runtimeStatus") == "running" and info.get("ssh", {}).get("ip"):
            gpu = ssh(
                info,
                KEY,
                "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits",
            )
            name, memory = [part.strip() for part in gpu.split(",")]
            machine = info.get("machine") or {}
            center = info.get("dataCenterId") or machine.get("dataCenterId")
            expected = {"id": pod_id, "name": POD_NAME, "gpuCount": 1, "imageName": IMAGE}
            if (
                all(info.get(key) == value for key, value in expected.items())
                and center in ALLOWED_DATA_CENTERS
                and name == GPU_ID
                and int(memory) >= 45_000
                and float(info.get("costPerHr", -1)) == GPU_RATE
            ):
                return info
            raise RuntimeError(f"created pod differs from exact contract: {info}; gpu={gpu}")
        time.sleep(5)
    raise TimeoutError(f"exact pod did not become ready before {deadline}: {pod_id}")


def _provision(path: Path, campaign: dict) -> tuple[dict, dict]:
    require_source(campaign["source_sha256"])
    gate = _live_gate()
    deadline = hard_deadline()
    created = json.loads(command(create_arguments(deadline), timeout=120))
    pod_id = created.get("id")
    if not isinstance(pod_id, str) or not pod_id:
        raise RuntimeError("pod creation returned no exact ID")
    updated = campaign | {
        "status": "provisioned",
        "resource": {"pod_id": pod_id, "pod_name": POD_NAME},
        "provider_terminate_after": deadline,
        "live_gate_at_launch": gate,
    }
    write_json(path, updated)
    write_json(ATTEMPT, {"status": "provisioned", "pod_id": pod_id, "pod_name": POD_NAME})
    launch_stop_watchdog(pod_id, POD_WINDOW_SECONDS, WATCHDOG_LOG)
    try:
        return _wait_exact(pod_id, deadline), updated
    except BaseException:
        _stop_exact(pod_id)
        raise


def _load_exact(path: Path) -> tuple[dict, dict]:
    campaign = read_json(path)
    require_source(campaign["source_sha256"])
    resource = campaign.get("resource", {})
    validate_launch_target(resource.get("pod_id"), resource.get("pod_name"), campaign)
    info = pod_get(resource["pod_id"])
    if info.get("name") != resource["pod_name"] or info.get("runtimeStatus") != "running":
        raise RuntimeError("exact campaign pod is not running")
    return campaign, info


def _run(path: Path, campaign: dict, info: dict) -> dict:
    source = campaign["source_sha256"]
    started = time.monotonic()
    deadline = datetime.fromisoformat(
        campaign["provider_terminate_after"].replace("Z", "+00:00")
    )
    try:
        prepare_remote(info, source)
        local_probe = campaign["local_exp068_preflight"]
        gpu_probe = run_gpu_preflight(
            info, local_probe["source_sha256"], local_probe["weight_sha256"]
        )
        for field in ("source_sha256", "weight_sha256"):
            if gpu_probe.get(field) != local_probe.get(field):
                raise RuntimeError(f"GPU EXP-068 preflight {field} differs from local bytes")
        write_json(path, campaign | {"status": "running", "gpu_exp068_preflight": gpu_probe})
        completed = (
            set(sync_results(info, source).get("complete_topology_seeds", []))
            if RESULTS.exists()
            else set()
        )
        for seed in TOPOLOGY_SEEDS:
            if seed in completed:
                continue
            remaining = (deadline - datetime.now(UTC)).total_seconds()
            remaining_seeds = len([value for value in TOPOLOGY_SEEDS if value not in completed])
            if remaining < remaining_seeds * TOPOLOGY_GUARD_SECONDS + CLEANUP_RESERVE_SECONDS:
                raise TimeoutError("provider window cannot complete the frozen remaining matrix")
            run_seed(info, seed, source, TOPOLOGY_GUARD_SECONDS)
            completed.add(seed)
        prefixes = [read_json(file) for file in RESULTS.glob("topology*/optimizer*/prefix.json")]
        tails = [read_json(file) for file in RESULTS.glob("topology*/optimizer*/tail-*.json")]
        summary = summarize_campaign(prefixes, tails)
        write_json(SUMMARY, summary)
        elapsed = time.monotonic() - started
        final = read_json(path) | {
            "status": "complete",
            "elapsed_seconds": elapsed,
            "estimated_gpu_cost": GPU_RATE * elapsed / 3600,
            "wave_a_gate": summary,
        }
        write_json(path, final)
        return final
    except BaseException as error:
        failed = read_json(path) | {
            "status": "failed",
            "elapsed_seconds": time.monotonic() - started,
            "error_type": type(error).__name__,
            "error": str(error),
        }
        write_json(path, failed)
        raise
    finally:
        _stop_exact(info["id"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch", "resume", "sync", "stop"))
    parser.add_argument("--campaign", type=Path, default=DEFAULT_CAMPAIGN)
    args = parser.parse_args()
    if args.command == "preflight":
        result = preflight(args.campaign)
    elif args.command == "launch":
        campaign = read_json(args.campaign)
        if campaign.get("status") != "local_preflight_passed":
            raise PermissionError("campaign did not pass the local preflight")
        info, campaign = _provision(args.campaign, campaign)
        result = _run(args.campaign, campaign, info)
    else:
        campaign, info = _load_exact(args.campaign)
        if args.command == "resume":
            result = _run(args.campaign, campaign, info)
        elif args.command == "sync":
            result = sync_results(info, campaign["source_sha256"])
        else:
            _stop_exact(info["id"])
            result = {"status": "stopped", "pod_id": info["id"]}
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
