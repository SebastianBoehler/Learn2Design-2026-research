"""Exact-resource lifecycle and gated orchestration for EXP-074."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from lab.experiments.exp069.io import write_json
from lab.experiments.exp072 import protocol as exp072_protocol
from lab.experiments.exp072.gate import _validate_rows as validate_exp072_rows
from lab.experiments.exp072.identity import require_source as require_source072
from lab.experiments.exp073.identity import require_source as require_source073

from . import protocol
from .execution import RUN_ROOT, run_probe, run_scientific_task, run_setup, seed_remote_control_plane
from .gate import _validate_inherited_control, recovery_gate, scaling_gate
from .identity import ROOT, require_source
from .provider import acquire, delete_exact, live_gate, wait_exact
from .resource import GPU_ID, GPU_RATE, IMAGE, POD_NAME
from .runner import output_path

ATTEMPT1_CAMPAIGN = RUN_ROOT / "campaign.json"
CAMPAIGN = RUN_ROOT / "campaign_retry.json"
INHERITED_CONTROL = (
    ROOT
    / "run_data/exp072_parallel_adam/results/topology319/optimizer72101/"
    "arm-submission48-archive20-archive60.json"
)
STAGE_A = ROOT / "run_data/exp072_parallel_adam/stage_a_summary.json"
CONTROL_SHA256 = "a798c717109f2a6cc3e9ca450b56432acbaeb0af2353ad1c4d686d49080a06ef"
STAGE_A_SHA256 = "82a0bd85f6f1793c0d8d36224f71dc4a9f033779ae128cef497b0b0eb5603000"
ATTEMPT1_SOURCE = "a78f8fa4dc4786c6d06b0627f520638070572004da2593131e5bd741ab93d4c8"
TASK_RECOVERY_BUFFER_SECONDS = 900


def _read(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"JSON object required: {path}")
    return value


def _write(path: Path, value: dict) -> None:
    write_json(path, value)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_prior_evidence() -> dict:
    require_source072(protocol.EXP072_SOURCE)
    require_source073(protocol.EXP073_SOURCE)
    if _sha256(INHERITED_CONTROL) != CONTROL_SHA256 or _sha256(STAGE_A) != STAGE_A_SHA256:
        raise RuntimeError("accepted prior evidence hash mismatch")
    summary, control = _read(STAGE_A), _read(INHERITED_CONTROL)
    if (
        summary.get("decision") != "run_stage_b"
        or summary.get("selected_candidate") != protocol.PARALLEL8
    ):
        raise RuntimeError("Stage-A selection differs from the bound candidate")
    validate_exp072_rows(
        [control],
        protocol.EXP072_SOURCE,
        (protocol.RECOVERY_TOPOLOGY_SEED,),
        (protocol.CONTROL,),
    )
    _validate_inherited_control(control)
    return control


def build_campaign(source: str) -> dict[str, object]:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "prepared",
        "source_sha256": source,
        "exp072_source_sha256": protocol.EXP072_SOURCE,
        "exp073_source_sha256": protocol.EXP073_SOURCE,
        "inherited_control_sha256": CONTROL_SHA256,
        "stage_a_sha256": STAGE_A_SHA256,
        "resource": {"pod_id": None, "pod_name": None},
        "codabench_mutation_authorized": False,
        "wandb_mutation_authorized": False,
        "fresh_topology_launch_authorized": False,
        "four_hour_launch_authorized": False,
    }


def preflight(path: Path = CAMPAIGN) -> dict:
    if path.exists():
        raise RuntimeError("EXP-074 campaign ledger already exists")
    validate_prior_evidence()
    source = require_source()
    campaign = build_campaign(source) | {
        "status": "local_preflight_passed",
        "preflight_at": datetime.now(UTC).isoformat(),
        "local_packages": {name: version(name) for name in ("dfbench", "jax", "optax", "numpy")},
        "live_gate": live_gate(),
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


def adopt_exact_resource(path: Path = CAMPAIGN) -> dict:
    if path.exists():
        raise RuntimeError("EXP-074R campaign ledger already exists")
    previous = _read(ATTEMPT1_CAMPAIGN)
    if (
        previous.get("status") != "failed_zero_evaluation_transport"
        or previous.get("source_sha256") != ATTEMPT1_SOURCE
        or previous.get("resource", {}).get("pod_name") != POD_NAME
    ):
        raise RuntimeError("failed zero-evaluation attempt is not adoptable")
    pod_id = previous["resource"].get("pod_id")
    if not isinstance(pod_id, str):
        raise RuntimeError("failed attempt lacks an exact pod ID")
    validate_prior_evidence()
    source = require_source()
    wait_exact(pod_id)
    campaign = build_campaign(source) | {
        "status": "provisioned",
        "resource": {"pod_id": pod_id, "pod_name": POD_NAME},
        "provider_created_at": previous["provider_created_at"],
        "provider_terminate_after": previous["provider_terminate_after"],
        "adopted_from_source_sha256": ATTEMPT1_SOURCE,
        "adopted_from_campaign": str(ATTEMPT1_CAMPAIGN.relative_to(ROOT)),
        "live_gate_at_adoption": live_gate(),
        "planned_resource": previous["planned_resource"],
    }
    _write(path, campaign)
    return campaign


def _task(info: dict, source: str, *, seed: int, optimizer_seed: int, seconds: int, arm: str) -> dict:
    return run_scientific_task(
        info,
        POD_NAME,
        source,
        topology_seed=seed,
        optimizer_seed=optimizer_seed,
        seconds=seconds,
        arm=arm,
    )


def _scaling_rows() -> list[dict]:
    return [
        _read(output_path(seed, protocol.SCALING_OPTIMIZER_SEED, arm))
        for seed in protocol.SCALING_TOPOLOGY_SEEDS
        for arm in protocol.SCALING_ARMS
    ]


def _require_provider_time(deadline: str, task_seconds: int, now: datetime | None = None) -> None:
    remaining = (datetime.fromisoformat(deadline) - (now or datetime.now(UTC))).total_seconds()
    if remaining < task_seconds + TASK_RECOVERY_BUFFER_SECONDS:
        raise TimeoutError(
            f"provider deadline leaves {remaining:.1f}s for a {task_seconds}s task plus recovery buffer"
        )


def launch(path: Path = CAMPAIGN) -> dict:
    campaign = _read(path)
    source = require_source(campaign["source_sha256"])
    inherited = validate_prior_evidence()
    if path != CAMPAIGN:
        raise PermissionError("EXP-074 launch requires the canonical campaign ledger")
    info, campaign = acquire(path, campaign)
    pod_id, cleanup_permitted = info["id"], True
    provider_created_at = datetime.fromisoformat(campaign["provider_created_at"])
    try:
        deadline = campaign["provider_terminate_after"]
        seed_remote_control_plane(info)
        _write(path, campaign | {"status": "remote_setup_running"})
        _require_provider_time(deadline, 900)
        setup = run_setup(info, POD_NAME, source)
        _require_provider_time(deadline, 300)
        probe = run_probe(info, POD_NAME, source)
        _write(path, _read(path) | {"status": "recovery_candidate_running", "setup": setup, "gpu_preflight": probe})
        _require_provider_time(deadline, protocol.RECOVERY_SECONDS)
        candidate = _task(
            info,
            source,
            seed=protocol.RECOVERY_TOPOLOGY_SEED,
            optimizer_seed=protocol.RECOVERY_OPTIMIZER_SEED,
            seconds=protocol.RECOVERY_SECONDS,
            arm=protocol.PARALLEL8,
        )
        recovery = recovery_gate(candidate, inherited, source, inherited_control=True)
        if recovery["decision"] == "run_matched_control":
            _write(path, _read(path) | {"status": "matched_control_running", "inherited_recovery_gate": recovery})
            _require_provider_time(deadline, protocol.RECOVERY_SECONDS)
            matched = _task(
                info,
                source,
                seed=protocol.RECOVERY_TOPOLOGY_SEED,
                optimizer_seed=protocol.RECOVERY_OPTIMIZER_SEED,
                seconds=protocol.RECOVERY_SECONDS,
                arm=protocol.CONTROL,
            )
            recovery = recovery_gate(candidate, matched, source, inherited_control=False)
        _write(RUN_ROOT / "recovery_summary.json", recovery)
        scaling = None
        if recovery["decision"] == "run_population_scaling":
            _write(path, _read(path) | {"status": "population_scaling_running", "recovery_gate": recovery})
            for seed in protocol.SCALING_TOPOLOGY_SEEDS:
                for arm in protocol.scaling_order(seed):
                    _require_provider_time(deadline, protocol.SCALING_SECONDS)
                    _task(
                        info,
                        source,
                        seed=seed,
                        optimizer_seed=protocol.SCALING_OPTIMIZER_SEED,
                        seconds=protocol.SCALING_SECONDS,
                        arm=arm,
                    )
            scaling = scaling_gate(_scaling_rows(), source)
            _write(RUN_ROOT / "population_scaling_summary.json", scaling)
        elapsed = (datetime.now(UTC) - provider_created_at).total_seconds()
        result = _read(path) | {
            "status": "complete",
            "recovery_gate": recovery,
            "population_scaling_gate": scaling,
            "elapsed_seconds": elapsed,
            "estimated_gpu_cost": GPU_RATE * elapsed / 3600,
        }
        _write(path, result)
        return result
    except BaseException as error:
        cleanup_permitted = getattr(error, "cleanup_permitted", True)
        _write(
            path,
            _read(path)
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "cleanup_permitted": cleanup_permitted,
            },
        )
        raise
    finally:
        if cleanup_permitted:
            try:
                delete_exact(pod_id)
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
        else:
            _write(path, _read(path) | {"resource_cleanup_confirmed": False, "cleanup_skipped_identity_mismatch": True})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "adopt", "launch"))
    parser.add_argument("--campaign", type=Path, default=CAMPAIGN)
    args = parser.parse_args()
    if args.command == "preflight":
        result = preflight(args.campaign)
    elif args.command == "adopt":
        result = adopt_exact_resource(args.campaign)
    else:
        result = launch(args.campaign)
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
