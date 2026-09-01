"""Exact-ID RunPod lifecycle for the gated EXP-071 stages."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import time

from lab.experiments.exp069.remote import command, pod_get, ssh

from .execution import KEY, prepare_remote, run_pair, sync_seed
from .gate import summarize
from .identity import ROOT, require_source
from .protocol import LONG_TOPOLOGY_SEED, OPTIMIZER_SEED, REPLICATION_TOPOLOGY_SEED
from .runner import RESULTS
from .resource import (
    GPU_ID,
    GPU_RATE,
    IMAGE,
    create_arguments,
    hard_deadline,
    validate_live_gate,
    wave_contract,
)


RUN_ROOT = ROOT / "run_data/exp071_dense_reset"
CAMPAIGN = RUN_ROOT / "campaign.json"
LONG_SUMMARY = RUN_ROOT / "long_summary.json"
FINAL_SUMMARY = RUN_ROOT / "final_summary.json"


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
        "experiment": "EXP-071-four-hour-dense-reset",
        "status": "prepared",
        "source_sha256": source,
        "topology_seeds": [LONG_TOPOLOGY_SEED, REPLICATION_TOPOLOGY_SEED],
        "optimizer_seed": OPTIMIZER_SEED,
        "resource": {"pod_id": None, "pod_name": None},
        "resource_history": [],
        "codabench_mutation_authorized": False,
        "wandb_mutation_authorized": False,
    }


def _live_gate(wave: str) -> dict[str, object]:
    if "--terminate-after" not in command(["runpodctl", "pod", "create", "--help"]):
        raise RuntimeError("runpodctl lacks provider termination deadline support")
    user = json.loads(command(["runpodctl", "user"]))
    offers = json.loads(command(["runpodctl", "gpu", "list", "--include-unavailable"]))
    return validate_live_gate(user, offers, wave=wave)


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
    expected_seed = {
        wave_contract("long")[0]: LONG_TOPOLOGY_SEED,
        wave_contract("replication")[0]: REPLICATION_TOPOLOGY_SEED,
    }.get(pod_name)
    failed_seed = prior.get("failed_topology_seed")
    if failed_seed is not None and failed_seed != expected_seed:
        raise RuntimeError("failed topology seed differs from exact pod stage")
    attempt = path.parent / "attempts" / pod_id
    if failed_seed is not None:
        source_rows = results_root / f"topology{failed_seed}"
        archived_rows = attempt / "results" / source_rows.name
        if source_rows.exists() and archived_rows.exists():
            raise RuntimeError("active and archived failed-pair rows both exist")
        if source_rows.exists():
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
            name: version(name) for name in ("dfbench", "jax", "optax", "numpy")
        },
        "long_live_gate": _live_gate("long"),
        "planned_resources": {
            "long_pod_name": wave_contract("long")[0],
            "replication_pod_name": wave_contract("replication")[0],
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
    raise TimeoutError(f"exact EXP-071 pod did not become SSH-ready: {pod_id}")


def _delete_exact(pod_id: str, pod_name: str) -> None:
    info = pod_get(pod_id)
    if info.get("id") != pod_id or info.get("name") != pod_name:
        raise RuntimeError("refusing to delete a pod that differs from exact campaign identity")
    command(["runpodctl", "pod", "delete", pod_id])


def _provision(path: Path, campaign: dict, wave: str) -> tuple[dict, dict]:
    pod_name, _ = wave_contract(wave)
    gate, deadline = _live_gate(wave), hard_deadline(wave)
    created = json.loads(command(create_arguments(deadline, wave), timeout=120))
    pod_id = created.get("id")
    if not isinstance(pod_id, str) or not pod_id:
        raise RuntimeError("pod creation returned no exact ID")
    history = list(campaign.get("resource_history") or [])
    prior = campaign.get("resource")
    if isinstance(prior, dict) and prior.get("pod_id"):
        history.append(prior)
    updated = campaign | {
        "status": f"{wave}_provisioned",
        "resource": {"pod_id": pod_id, "pod_name": pod_name},
        "resource_history": history,
        f"{wave}_live_gate_at_launch": gate,
        "provider_terminate_after": deadline.isoformat(),
    }
    try:
        _write(path, updated)
        return _wait_exact(pod_id, pod_name), updated
    except BaseException:
        _delete_exact(pod_id, pod_name)
        raise


def _run_stage(path: Path, campaign: dict, wave: str, seed: int) -> dict:
    info, campaign = _provision(path, campaign, wave)
    pod_id, pod_name = info["id"], wave_contract(wave)[0]
    started = time.monotonic()
    try:
        probe = prepare_remote(info, campaign["source_sha256"])
        _write(path, campaign | {"status": f"{wave}_running", "gpu_preflight": probe})
        current_rows = run_pair(info, seed, campaign["source_sha256"])
        if wave == "long":
            rows = current_rows
        else:
            from .runner import output_path
            from .protocol import ARMS

            rows = [_read(output_path(LONG_TOPOLOGY_SEED, arm)) for arm in ARMS] + current_rows
        summary = summarize(rows, campaign["source_sha256"])
        _write(LONG_SUMMARY if wave == "long" else FINAL_SUMMARY, summary)
        status = (
            "long_complete_replication_authorized"
            if summary["decision"] == "run_one_hour_replication"
            else "complete"
        )
        elapsed = time.monotonic() - started
        result = _read(path) | {
            "status": status,
            "elapsed_seconds": float(campaign.get("elapsed_seconds") or 0.0) + elapsed,
            "estimated_gpu_cost": float(campaign.get("estimated_gpu_cost") or 0.0)
            + GPU_RATE * elapsed / 3600,
            f"{wave}_gate": summary,
        }
        _write(path, result)
        return result
    except BaseException as error:
        try:
            sync_seed(info, seed)
        except BaseException:
            pass
        _write(
            path,
            _read(path)
            | {
                "status": "failed",
                "failed_wave": wave,
                "failed_topology_seed": seed,
                "error_type": type(error).__name__,
                "error": str(error),
            },
        )
        raise
    finally:
        _delete_exact(pod_id, pod_name)


def launch(path: Path = CAMPAIGN) -> dict:
    campaign = _read(path)
    require_source(campaign["source_sha256"])
    if campaign.get("status") == "local_preflight_passed":
        campaign = _run_stage(path, campaign, "long", LONG_TOPOLOGY_SEED)
    if campaign.get("status") == "long_complete_replication_authorized":
        return _run_stage(path, campaign, "replication", REPLICATION_TOPOLOGY_SEED)
    if campaign.get("status") == "complete":
        return campaign
    raise PermissionError(f"EXP-071 campaign is not launchable: {campaign.get('status')}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch"))
    parser.add_argument("--campaign", type=Path, default=CAMPAIGN)
    args = parser.parse_args()
    result = preflight(args.campaign) if args.command == "preflight" else launch(args.campaign)
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
