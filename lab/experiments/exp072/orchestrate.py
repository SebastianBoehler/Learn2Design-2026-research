"""Exact-ID, gate-bound RunPod lifecycle for EXP-072."""

from __future__ import annotations

import argparse
import json
import shutil
import time
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from lab.experiments.exp069.remote import command, pod_get, ssh

from . import protocol
from .execution import KEY, prepare_remote, run_task, sync_seed
from .gate import summarize_stage_a, summarize_stage_b, summarize_stage_c
from .identity import ROOT, require_source
from .resource import (
    GPU_ID,
    GPU_RATE,
    IMAGE,
    POD_NAME,
    create_arguments,
    hard_deadline,
    validate_live_gate,
)
from .runner import RESULTS, output_path

RUN_ROOT = ROOT / "run_data/exp072_parallel_adam"
CAMPAIGN = RUN_ROOT / "campaign.json"


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, value: dict) -> None:
    from lab.experiments.exp069.io import write_json

    write_json(path, value)


def build_campaign(source: str) -> dict[str, object]:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "prepared",
        "source_sha256": source,
        "topology_seeds": list(protocol.ALL_TOPOLOGY_SEEDS),
        "optimizer_seed": protocol.OPTIMIZER_SEED,
        "resource": {"pod_id": None, "pod_name": None},
        "codabench_mutation_authorized": False,
        "wandb_mutation_authorized": False,
        "four_hour_launch_authorized": False,
    }


def next_stage(summary: dict) -> str | None:
    decision = summary.get("decision")
    if decision in {
        "stop_stage_a",
        "stop_stage_b",
        "reject_after_stage_c",
        "retain_for_separately_approved_four_hour_confirmation",
    }:
        return None
    if decision == "run_stage_b":
        return "B"
    if decision == "run_stage_c":
        return "C"
    raise ValueError(f"unknown gate decision: {decision}")


def _live_gate() -> dict[str, object]:
    if "--terminate-after" not in command(["runpodctl", "pod", "create", "--help"]):
        raise RuntimeError("runpodctl lacks provider termination deadline support")
    user = json.loads(command(["runpodctl", "user"]))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"]))
    return validate_live_gate(user, offers)


def _archive_failed_attempt(path: Path, *, results_root: Path = RESULTS) -> None:
    if not path.is_file():
        return
    prior = _read(path)
    if prior.get("status") != "failed":
        raise RuntimeError(f"refusing to replace non-failed campaign: {prior.get('status')}")
    resource = prior.get("resource") or {}
    pod_id = resource.get("pod_id")
    if not isinstance(pod_id, str) or not pod_id or resource.get("pod_name") != POD_NAME:
        raise RuntimeError("failed campaign lacks the exact EXP-072 pod identity")
    live = json.loads(command(["runpodctl", "pod", "list"]))
    if any(row.get("id") == pod_id for row in live):
        raise RuntimeError("failed campaign still owns a provider resource")
    attempt = path.parent / "attempts" / pod_id
    archived_campaign = attempt / "campaign.json"
    if archived_campaign.is_file() and _read(archived_campaign) != prior:
        raise RuntimeError("archived campaign differs from failed campaign ledger")
    if results_root.exists():
        for row_path in results_root.rglob("*.json"):
            if _read(row_path).get("campaign_source_fingerprint") != prior.get("source_sha256"):
                raise RuntimeError("failed-campaign row source differs from campaign source")
        destination = attempt / "results"
        if destination.exists():
            raise RuntimeError("failed-attempt results archive already exists")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(results_root), str(destination))
    if not archived_campaign.is_file():
        _write(archived_campaign, prior)


def preflight(path: Path = CAMPAIGN) -> dict:
    _archive_failed_attempt(path)
    source = require_source()
    campaign = build_campaign(source) | {
        "status": "local_preflight_passed",
        "preflight_at": datetime.now(UTC).isoformat(),
        "local_packages": {name: version(name) for name in ("dfbench", "jax", "optax", "numpy")},
        "live_gate": _live_gate(),
        "planned_resource": {
            "pod_name": POD_NAME,
            "gpu_id": GPU_ID,
            "gpu_rate": GPU_RATE,
            "image": IMAGE,
            "provider_termination_required": True,
        },
    }
    _write(path, campaign)
    return campaign


def _wait_exact(pod_id: str, pod_name: str) -> dict:
    stop_at = time.monotonic() + 600
    while time.monotonic() < stop_at:
        info = pod_get(pod_id)
        if info.get("runtimeStatus") == "running" and (info.get("ssh") or {}).get("ip"):
            gpu = ssh(
                info,
                KEY,
                "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits",
            )
            name, memory = [part.strip() for part in gpu.split(",")]
            expected = {"id": pod_id, "name": pod_name, "gpuCount": 1, "imageName": IMAGE}
            if (
                all(info.get(field) == value for field, value in expected.items())
                and name == GPU_ID
                and int(memory) >= 79_000
                and float(info.get("costPerHr", -1)) == GPU_RATE
            ):
                return info
            raise RuntimeError(f"created pod differs from exact contract: {info}; gpu={gpu}")
        time.sleep(5)
    raise TimeoutError(f"exact EXP-072 pod did not become SSH-ready: {pod_id}")


def _delete_exact(pod_id: str, pod_name: str) -> None:
    info = pod_get(pod_id)
    if info.get("id") != pod_id or info.get("name") != pod_name:
        raise RuntimeError("refusing to delete a pod that differs from exact campaign identity")
    command(["runpodctl", "pod", "delete", pod_id])


def _provision(path: Path, campaign: dict) -> tuple[dict, dict]:
    gate, deadline = _live_gate(), hard_deadline()
    created = json.loads(command(create_arguments(deadline), timeout=120))
    pod_id = created.get("id")
    if not isinstance(pod_id, str) or not pod_id:
        raise RuntimeError("pod creation returned no exact ID")
    updated = campaign | {
        "status": "provisioned",
        "resource": {"pod_id": pod_id, "pod_name": POD_NAME},
        "provider_terminate_after": deadline.isoformat(),
        "live_gate_at_launch": gate,
    }
    try:
        _write(path, updated)
        return _wait_exact(pod_id, POD_NAME), updated
    except BaseException as error:
        cleanup_confirmed = False
        cleanup_error = None
        try:
            _delete_exact(pod_id, POD_NAME)
            cleanup_confirmed = True
        except Exception as deletion_error:  # noqa: BLE001 - preserve exact cleanup failure
            cleanup_error = {
                "error_type": type(deletion_error).__name__,
                "error": str(deletion_error),
            }
        _write(
            path,
            updated
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "resource_cleanup_confirmed": cleanup_confirmed,
                "resource_cleanup_error": cleanup_error,
            },
        )
        raise


def _stage_rows(seeds: tuple[int, ...], arms: tuple[str, ...]) -> list[dict]:
    return [_read(output_path(seed, arm)) for seed in seeds for arm in arms]


def _run_stage(info: dict, stage: str, candidate: str | None, source: str) -> dict:
    if stage == "A":
        for seed in protocol.DIAGNOSTIC_TOPOLOGY_SEEDS:
            for arm in protocol.stage_a_order(seed):
                run_task(info, seed, arm, source)
        return summarize_stage_a(_stage_rows(protocol.DIAGNOSTIC_TOPOLOGY_SEEDS, protocol.ARMS), source)
    if candidate not in protocol.CANDIDATES:
        raise ValueError("paired stage requires the selected candidate")
    seeds = protocol.FRESH_TOPOLOGY_SEEDS if stage == "B" else protocol.REPLICATION_TOPOLOGY_SEEDS
    for seed in seeds:
        for arm in protocol.pair_order(seed, candidate):
            run_task(info, seed, arm, source)
    rows = _stage_rows(seeds, (protocol.CONTROL, candidate))
    return summarize_stage_b(rows, source, candidate) if stage == "B" else summarize_stage_c(rows, source, candidate)


def launch(path: Path = CAMPAIGN) -> dict:
    campaign = _read(path)
    require_source(campaign["source_sha256"])
    if campaign.get("status") != "local_preflight_passed":
        raise PermissionError(f"EXP-072 campaign is not launchable: {campaign.get('status')}")
    info, campaign = _provision(path, campaign)
    pod_id, started = info["id"], time.monotonic()
    try:
        probe = prepare_remote(info, campaign["source_sha256"])
        _write(path, campaign | {"status": "stage_a_running", "gpu_preflight": probe})
        summary_a = _run_stage(info, "A", None, campaign["source_sha256"])
        _write(RUN_ROOT / "stage_a_summary.json", summary_a)
        selected, final_summary = summary_a.get("selected_candidate"), summary_a
        if next_stage(summary_a) == "B":
            _write(path, _read(path) | {"status": "stage_b_running", "stage_a_gate": summary_a})
            summary_b = _run_stage(info, "B", selected, campaign["source_sha256"])
            _write(RUN_ROOT / "stage_b_summary.json", summary_b)
            final_summary = summary_b
            if next_stage(summary_b) == "C":
                _write(path, _read(path) | {"status": "stage_c_running", "stage_b_gate": summary_b})
                final_summary = _run_stage(info, "C", selected, campaign["source_sha256"])
                _write(RUN_ROOT / "stage_c_summary.json", final_summary)
        elapsed = time.monotonic() - started
        result = _read(path) | {
            "status": "complete",
            "selected_candidate": selected,
            "final_gate": final_summary,
            "elapsed_seconds": elapsed,
            "estimated_gpu_cost": GPU_RATE * elapsed / 3600,
        }
        _write(path, result)
        return result
    except BaseException as error:
        sync_errors = []
        for seed in protocol.ALL_TOPOLOGY_SEEDS:
            try:
                sync_seed(info, seed)
            except Exception as sync_error:  # noqa: BLE001 - best-effort failure evidence sync
                sync_errors.append(
                    {
                        "topology_seed": seed,
                        "error_type": type(sync_error).__name__,
                        "error": str(sync_error),
                    }
                )
        _write(
            path,
            _read(path)
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "result_sync_errors": sync_errors,
            },
        )
        raise
    finally:
        _delete_exact(pod_id, POD_NAME)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch"))
    parser.add_argument("--campaign", type=Path, default=CAMPAIGN)
    args = parser.parse_args()
    result = preflight(args.campaign) if args.command == "preflight" else launch(args.campaign)
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
