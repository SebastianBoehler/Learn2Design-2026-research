"""Exact-ID RunPod lifecycle for both conditionally gated EXP-070 waves."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import time

from lab.experiments.exp069.remote import command, pod_get, ssh

from .execution import KEY, prepare_remote, run_task, setup_command, sync_wave
from .gate import summarize_pairs
from .identity import ROOT, require_source
from .protocol import (
    ALL_TOPOLOGY_SEEDS,
    EXTENSION_TOPOLOGY_SEEDS,
    INITIAL_TOPOLOGY_SEEDS,
    OPTIMIZER_SEED,
    arm_order,
)
from .resource import (
    GPU_ID,
    GPU_RATE,
    IMAGE,
    WAVE_A_POD_NAME,
    WAVE_B_POD_NAME,
    create_arguments,
    hard_deadline,
    validate_live_gate,
)
from .runner import RESULTS, output_path


RUN_ROOT = ROOT / "run_data/exp070_restart_cma"
CAMPAIGN = RUN_ROOT / "campaign.json"
WAVE_A_SUMMARY = RUN_ROOT / "wave_a_summary.json"
FINAL_SUMMARY = RUN_ROOT / "final_summary.json"


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, value: dict) -> None:
    from lab.experiments.exp069.io import write_json

    write_json(path, value)


def build_campaign(
    source: str, *, pod_id: str | None = None, pod_name: str | None = None
) -> dict[str, object]:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")
    if (pod_id is None) != (pod_name is None):
        raise ValueError("pod ID and name must be provided together")
    return {
        "schema_version": 1,
        "experiment": "EXP-070-restart-cma-basin-screen",
        "status": "prepared",
        "source_sha256": source,
        "topology_seeds": list(ALL_TOPOLOGY_SEEDS),
        "optimizer_seed": OPTIMIZER_SEED,
        "resource": {"pod_id": pod_id, "pod_name": pod_name},
        "resource_history": [],
        "codabench_mutation_authorized": False,
        "wandb_mutation_authorized": False,
    }


def validate_launch_target(campaign: dict, pod_id: str, pod_name: str) -> None:
    resource = campaign.get("resource")
    if not isinstance(resource, dict) or resource != {"pod_id": pod_id, "pod_name": pod_name}:
        raise ValueError("target differs from the exact approved pod")


def next_wave(summary: dict) -> tuple[int, ...] | None:
    decision = summary.get("decision")
    if decision == "stop_futility_0_of_4":
        return None
    if decision == "extend_to_eight":
        return EXTENSION_TOPOLOGY_SEEDS
    raise ValueError(f"unknown Wave A decision: {decision}")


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
    if not isinstance(pod_id, str) or not pod_id:
        raise RuntimeError("failed campaign has no exact pod ID")
    live = json.loads(command(["runpodctl", "pod", "list"]))
    if any(row.get("id") == pod_id for row in live):
        raise RuntimeError("failed campaign still owns a provider resource")
    pod_name = resource.get("pod_name")
    wave_seeds = {
        WAVE_A_POD_NAME: INITIAL_TOPOLOGY_SEEDS,
        WAVE_B_POD_NAME: EXTENSION_TOPOLOGY_SEEDS,
    }.get(pod_name)
    if wave_seeds is None:
        raise RuntimeError("failed campaign pod name is outside EXP-070")
    attempt = path.parent / "attempts" / pod_id
    for seed in wave_seeds:
        source_rows = results_root / f"topology{seed}"
        if not source_rows.exists():
            continue
        for result_path in source_rows.rglob("*.json"):
            if _read(result_path).get("campaign_source_fingerprint") != prior.get("source_sha256"):
                raise RuntimeError("failed-wave row source differs from campaign source")
        archived_rows = attempt / "results" / source_rows.name
        if archived_rows.exists():
            raise RuntimeError("active and archived failed-wave rows both exist")
        archived_rows.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source_rows), str(archived_rows))
    destination = attempt / "campaign.json"
    if destination.is_file() and _read(destination) != prior:
        raise RuntimeError("archived attempt differs from failed campaign ledger")
    if not destination.is_file():
        _write(destination, prior)


def preflight(path: Path = CAMPAIGN) -> dict:
    _archive_failed_attempt(path)
    source = require_source()
    campaign = build_campaign(source) | {
        "status": "local_preflight_passed",
        "preflight_at": datetime.now(UTC).isoformat(),
        "local_packages": {
            name: version(name) for name in ("dfbench", "jax", "optax", "cma", "numpy")
        },
        "live_gate": _live_gate(),
        "planned_resources": {
            "wave_a_pod_name": WAVE_A_POD_NAME,
            "wave_b_pod_name": WAVE_B_POD_NAME,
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
    raise TimeoutError(f"exact EXP-070 pod did not become SSH-ready: {pod_id}")


def _delete_exact(pod_id: str, pod_name: str) -> None:
    info = pod_get(pod_id)
    if info.get("id") != pod_id or info.get("name") != pod_name:
        raise RuntimeError("refusing to delete a pod that differs from exact campaign identity")
    command(["runpodctl", "pod", "delete", pod_id])


def _provision(path: Path, campaign: dict, pod_name: str) -> tuple[dict, dict]:
    gate, deadline = _live_gate(), hard_deadline()
    created = json.loads(command(create_arguments(deadline, pod_name), timeout=120))
    pod_id = created.get("id")
    if not isinstance(pod_id, str) or not pod_id:
        raise RuntimeError("pod creation returned no exact ID")
    prior = campaign.get("resource")
    history = list(campaign.get("resource_history") or [])
    if isinstance(prior, dict) and prior.get("pod_id"):
        history.append(prior)
    updated = campaign | {
        "status": "provisioned",
        "resource": {"pod_id": pod_id, "pod_name": pod_name},
        "resource_history": history,
        "provider_terminate_after": deadline.isoformat(),
        "live_gate_at_launch": gate,
    }
    try:
        _write(path, updated)
        return _wait_exact(pod_id, pod_name), updated
    except BaseException:
        _delete_exact(pod_id, pod_name)
        raise


def _rows(seeds: tuple[int, ...]) -> list[dict]:
    rows = []
    for seed in seeds:
        for arm in arm_order(seed):
            path = output_path(seed, arm)
            if not path.is_file():
                raise RuntimeError(f"frozen result row is missing: {path}")
            rows.append(_read(path))
    return rows


def _run_wave(path: Path, campaign: dict, seeds: tuple[int, ...], pod_name: str) -> dict:
    info, campaign = _provision(path, campaign, pod_name)
    pod_id, started = info["id"], time.monotonic()
    try:
        probe = prepare_remote(info, campaign["source_sha256"])
        _write(path, campaign | {"status": "running", "gpu_preflight": probe})
        for seed in seeds:
            for arm in arm_order(seed):
                run_task(info, seed, arm, campaign["source_sha256"])
        all_seeds = INITIAL_TOPOLOGY_SEEDS if seeds == INITIAL_TOPOLOGY_SEEDS else ALL_TOPOLOGY_SEEDS
        summary = summarize_pairs(_rows(all_seeds), campaign["source_sha256"])
        _write(WAVE_A_SUMMARY if seeds == INITIAL_TOPOLOGY_SEEDS else FINAL_SUMMARY, summary)
        elapsed = time.monotonic() - started
        prior_cost = float(campaign.get("estimated_gpu_cost") or 0.0)
        if seeds == INITIAL_TOPOLOGY_SEEDS:
            status = (
                "wave_a_complete_stopped"
                if next_wave(summary) is None
                else "wave_a_complete_extend_authorized"
            )
        else:
            status = "complete"
        result = _read(path) | {
            "status": status,
            "elapsed_seconds": float(campaign.get("elapsed_seconds") or 0.0) + elapsed,
            "estimated_gpu_cost": prior_cost + GPU_RATE * elapsed / 3600,
            "wave_a_gate" if seeds == INITIAL_TOPOLOGY_SEEDS else "final_gate": summary,
        }
        _write(path, result)
        return result
    except BaseException as error:
        try:
            sync_wave(info, seeds)
        except BaseException:
            pass
        _write(
            path,
            _read(path)
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "elapsed_seconds": time.monotonic() - started,
            },
        )
        raise
    finally:
        _delete_exact(pod_id, pod_name)


def launch(path: Path = CAMPAIGN) -> dict:
    campaign = _read(path)
    require_source(campaign["source_sha256"])
    if campaign.get("status") == "local_preflight_passed":
        campaign = _run_wave(path, campaign, INITIAL_TOPOLOGY_SEEDS, WAVE_A_POD_NAME)
    if campaign.get("status") == "wave_a_complete_extend_authorized":
        return _run_wave(path, campaign, EXTENSION_TOPOLOGY_SEEDS, WAVE_B_POD_NAME)
    if campaign.get("status") == "wave_a_complete_stopped":
        return campaign
    raise PermissionError(f"EXP-070 campaign is not launchable: {campaign.get('status')}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch"))
    parser.add_argument("--campaign", type=Path, default=CAMPAIGN)
    args = parser.parse_args()
    result = preflight(args.campaign) if args.command == "preflight" else launch(args.campaign)
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
