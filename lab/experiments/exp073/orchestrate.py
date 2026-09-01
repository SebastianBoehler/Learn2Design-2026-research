"""Exact-ID, gate-bound lifecycle for the EXP-072 continuation and EXP-073 screen."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from lab.experiments.exp069.io import write_json
from lab.experiments.exp069.remote import command, pod_get, ssh
from lab.experiments.exp072 import protocol as exp072_protocol
from lab.experiments.exp072.gate import summarize_stage_b, summarize_stage_c
from lab.experiments.exp072.identity import require_source as require_source072
from lab.experiments.exp072.runner import output_path as exp072_output_path

from . import protocol
from .continuation import selected_candidate, stage_b_tasks, stage_c_tasks
from .execution import KEY, prepare_remote, run_resume_task, run_scaling_task, sync_all
from .gate import summarize
from .identity import ROOT, require_source
from .resource import GPU_ID, GPU_RATE, IMAGE, POD_NAME, create_arguments, hard_deadline, validate_live_gate
from .runner import output_path

RUN_ROOT = ROOT / "run_data/exp073_parallel_scale"
CAMPAIGN = RUN_ROOT / "campaign.json"
EXP072_ROOT = ROOT / "run_data/exp072_parallel_adam"
EXP072_SOURCE = "301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70"
STAGE_A_SHA256 = "82a0bd85f6f1793c0d8d36224f71dc4a9f033779ae128cef497b0b0eb5603000"
CONTROL_319_SHA256 = "a798c717109f2a6cc3e9ca450b56432acbaeb0af2353ad1c4d686d49080a06ef"


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, value: dict) -> None:
    write_json(path, value)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_prior_evidence() -> tuple[str, set[tuple[int, str]]]:
    source = require_source072(EXP072_SOURCE)
    stage_a_path = EXP072_ROOT / "stage_a_summary.json"
    control_path = exp072_output_path(319, exp072_protocol.CONTROL)
    if _sha256(stage_a_path) != STAGE_A_SHA256 or _sha256(control_path) != CONTROL_319_SHA256:
        raise RuntimeError("accepted EXP-072 evidence hash mismatch")
    candidate = selected_candidate(_read(stage_a_path))
    row = _read(control_path)
    from .resume_runner import _validate

    _validate(row, 319, exp072_protocol.OPTIMIZER_SEED, 1200, exp072_protocol.CONTROL)
    return candidate, {(319, exp072_protocol.CONTROL)}


def build_campaign(source: str) -> dict[str, object]:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "prepared",
        "source_sha256": source,
        "exp072_source_sha256": EXP072_SOURCE,
        "resource": {"pod_id": None, "pod_name": None},
        "codabench_mutation_authorized": False,
        "wandb_mutation_authorized": False,
        "fresh_topology_launch_authorized": False,
        "four_hour_launch_authorized": False,
    }


def _live_gate() -> dict[str, object]:
    if "--terminate-after" not in command(["runpodctl", "pod", "create", "--help"]):
        raise RuntimeError("runpodctl lacks provider termination deadline support")
    user = json.loads(command(["runpodctl", "user"]))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"]))
    return validate_live_gate(user, offers)


def preflight(path: Path = CAMPAIGN) -> dict:
    if path.exists():
        raise RuntimeError("EXP-073 campaign ledger already exists")
    candidate, completed = validate_prior_evidence()
    source = require_source()
    campaign = build_campaign(source) | {
        "status": "local_preflight_passed",
        "preflight_at": datetime.now(UTC).isoformat(),
        "selected_exp072_candidate": candidate,
        "accepted_exp072_tasks": [list(task) for task in sorted(completed)],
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


def _wait_exact(pod_id: str) -> dict:
    stop_at = time.monotonic() + 600
    while time.monotonic() < stop_at:
        info = pod_get(pod_id)
        if info.get("runtimeStatus") == "running" and (info.get("ssh") or {}).get("ip"):
            gpu = ssh(info, KEY, "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits")
            name, memory = [part.strip() for part in gpu.split(",")]
            exact = {"id": pod_id, "name": POD_NAME, "gpuCount": 1, "imageName": IMAGE}
            if (
                all(info.get(field) == value for field, value in exact.items())
                and name == GPU_ID
                and int(memory) >= 79_000
                and float(info.get("costPerHr", -1)) == GPU_RATE
            ):
                return info
            raise RuntimeError(f"created pod differs from exact contract: {info}; gpu={gpu}")
        time.sleep(5)
    raise TimeoutError(f"exact EXP-073 pod did not become SSH-ready: {pod_id}")


def _delete_exact(pod_id: str) -> None:
    info = pod_get(pod_id)
    if info.get("id") != pod_id or info.get("name") != POD_NAME:
        raise RuntimeError("refusing to delete a pod that differs from exact campaign identity")
    command(["runpodctl", "pod", "delete", pod_id])
    stop_at = time.monotonic() + 180
    while time.monotonic() < stop_at:
        live = json.loads(command(["runpodctl", "pod", "list"]))
        if not any(row.get("id") == pod_id for row in live):
            return
        time.sleep(3)
    raise TimeoutError("exact EXP-073 pod deletion was not confirmed")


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
        return _wait_exact(pod_id), updated
    except BaseException as error:
        cleanup = False
        cleanup_error = None
        try:
            _delete_exact(pod_id)
            cleanup = True
        except BaseException as deletion_error:
            cleanup_error = {
                "error_type": type(deletion_error).__name__,
                "error": str(deletion_error),
            }
        try:
            _write(
                path,
                updated
                | {
                    "status": "failed",
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "resource_cleanup_confirmed": cleanup,
                    "resource_cleanup_error": cleanup_error,
                },
            )
        except BaseException:
            pass
        raise


def _exp072_rows(seeds: tuple[int, ...], candidate: str) -> list[dict]:
    return [
        _read(exp072_output_path(seed, arm))
        for seed in seeds
        for arm in (exp072_protocol.CONTROL, candidate)
    ]


def _scaling_rows() -> list[dict]:
    return [_read(output_path(seed, arm)) for seed in protocol.TOPOLOGY_SEEDS for arm in protocol.ARMS]


def launch(path: Path = CAMPAIGN) -> dict:
    campaign = _read(path)
    require_source(campaign["source_sha256"])
    candidate, completed = validate_prior_evidence()
    if campaign.get("status") != "local_preflight_passed" or candidate != campaign.get("selected_exp072_candidate"):
        raise PermissionError("EXP-073 campaign is not launchable")
    info, campaign = _provision(path, campaign)
    pod_id, started = info["id"], time.monotonic()
    try:
        probe = prepare_remote(info, campaign["source_sha256"], EXP072_SOURCE)
        _write(path, campaign | {"status": "exp072_stage_b_running", "gpu_preflight": probe})
        for seed, arm in stage_b_tasks(completed, candidate):
            run_resume_task(info, seed, arm, EXP072_SOURCE)
        summary_b = summarize_stage_b(
            _exp072_rows(exp072_protocol.FRESH_TOPOLOGY_SEEDS, candidate), EXP072_SOURCE, candidate
        )
        _write(RUN_ROOT / "exp072_stage_b_summary.json", summary_b)
        summary_c = None
        if summary_b["decision"] == "run_stage_c":
            _write(path, _read(path) | {"status": "exp072_stage_c_running", "exp072_stage_b_gate": summary_b})
            for seed, arm in stage_c_tasks(candidate):
                run_resume_task(info, seed, arm, EXP072_SOURCE)
            summary_c = summarize_stage_c(
                _exp072_rows(exp072_protocol.REPLICATION_TOPOLOGY_SEEDS, candidate), EXP072_SOURCE, candidate
            )
            _write(RUN_ROOT / "exp072_stage_c_summary.json", summary_c)
        _write(
            path,
            _read(path)
            | {
                "status": "population_scaling_running",
                "exp072_stage_b_gate": summary_b,
                "exp072_stage_c_gate": summary_c,
            },
        )
        for seed in protocol.TOPOLOGY_SEEDS:
            for arm in protocol.arm_order(seed):
                run_scaling_task(info, seed, arm, campaign["source_sha256"])
        scaling = summarize(_scaling_rows(), campaign["source_sha256"])
        _write(RUN_ROOT / "population_scaling_summary.json", scaling)
        elapsed = time.monotonic() - started
        result = _read(path) | {
            "status": "complete",
            "exp072_stage_b_gate": summary_b,
            "exp072_stage_c_gate": summary_c,
            "population_scaling_gate": scaling,
            "elapsed_seconds": elapsed,
            "estimated_gpu_cost": GPU_RATE * elapsed / 3600,
        }
        _write(path, result)
        return result
    except BaseException as error:
        _write(
            path,
            _read(path)
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "result_sync_errors": sync_all(info),
            },
        )
        raise
    finally:
        try:
            _delete_exact(pod_id)
            _write(path, _read(path) | {"resource_cleanup_confirmed": True})
        except BaseException as cleanup_error:
            _write(
                path,
                _read(path)
                | {
                    "resource_cleanup_confirmed": False,
                    "cleanup_error_type": type(cleanup_error).__name__,
                    "cleanup_error": str(cleanup_error),
                },
            )
            raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch"))
    parser.add_argument("--campaign", type=Path, default=CAMPAIGN)
    args = parser.parse_args()
    result = preflight(args.campaign) if args.command == "preflight" else launch(args.campaign)
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
