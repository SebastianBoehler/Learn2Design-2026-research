"""Exact-resource, resumable, preregistered orchestration for EXP-075."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from . import protocol
from .execution import (
    PROBE_DEADLINE_SECONDS,
    RUN_ROOT,
    SEED_DEADLINE_SECONDS,
    SETUP_DEADLINE_SECONDS,
    run_probe,
    run_scientific_task,
    run_setup,
    seed_remote_control_plane,
)
from .gate import summarize
from .identity import require_source
from .ledger import (
    add_manifest_entry,
    all_rows,
    local_manifested_success,
    read_json as _read,
    sha256 as _sha256,
    write_json as _write,
)
from .preflight import AUDIT, CAMPAIGN, GATE, preflight
from .provider import acquire, delete_exact
from .resource import GPU_RATE, POD_NAME
from .safety import probe_identities, require_operation_time, require_scientific_time


def launch(path: Path = CAMPAIGN) -> dict:
    if path != CAMPAIGN:
        raise PermissionError("EXP-075 launch requires the canonical campaign ledger")
    campaign = _read(path)
    source = require_source(campaign["campaign_source_fingerprint"])
    if campaign.get("control_divergence_audit_sha256") != _sha256(AUDIT):
        raise RuntimeError("historical audit bytes differ from the preflight ledger")
    audit = _read(AUDIT)
    if audit.get("launch_blocking_identity_mismatch") is not False:
        raise RuntimeError("historical identity mismatch blocks provider creation")
    status = campaign.get("status")
    explicit_recovery = status == "recovery_required"
    implicit_recovery = status in {"remote_setup_running", "runtime_probe_running"} or (
        status == "scientific_matrix_running" and campaign.get("current_task_id") is not None
    )
    recovering = explicit_recovery or implicit_recovery
    recovery_stage = campaign.get("recovery_stage") if explicit_recovery else status
    recovery_task_id = campaign.get("recovery_task_id") if explicit_recovery else campaign.get("current_task_id")
    allowed_recovery = {"remote_setup_running", "runtime_probe_running", "scientific_matrix_running"}
    if recovering and recovery_stage not in allowed_recovery:
        raise PermissionError("recovery ledger lacks an exact unresolved stage")
    if recovering and recovery_stage == "scientific_matrix_running" and not recovery_task_id:
        raise PermissionError("scientific recovery ledger lacks an exact task ID")
    info, campaign = acquire(path, campaign)
    pod_id, cleanup_permitted = info["id"], not recovering
    current_task: tuple[int, int, int, str] | None = None
    recovery_attempt_active = False
    try:
        deadline = campaign["provider_terminate_after"]
        require_operation_time(deadline, SEED_DEADLINE_SECONDS, "remote-seeding")
        _write(path, _read(path) | {"status": "remote_seed_running"})
        seed_remote_control_plane(info, POD_NAME)
        require_operation_time(deadline, SETUP_DEADLINE_SECONDS, "remote-setup")
        _write(path, _read(path) | {"status": "remote_setup_running"})
        recovery_attempt_active = recovering and recovery_stage == "remote_setup_running"
        setup = run_setup(info, POD_NAME, source)
        if recovery_attempt_active:
            recovering, cleanup_permitted = False, True
        recovery_attempt_active = False
        require_operation_time(deadline, PROBE_DEADLINE_SECONDS, "runtime-probe")
        _write(path, _read(path) | {"status": "runtime_probe_running", "remote_setup": setup})
        recovery_attempt_active = recovering and recovery_stage == "runtime_probe_running"
        probe = run_probe(info, POD_NAME, source)
        if recovery_attempt_active:
            recovering, cleanup_permitted = False, True
        recovery_attempt_active = False
        identities = probe_identities(probe)
        runtime = probe["runtime_fingerprint"]
        evaluator = probe["evaluator_fingerprint"]
        _write(
            path,
            _read(path)
            | {
                "status": "scientific_matrix_running",
                "remote_runtime_fingerprint": runtime,
                "remote_evaluator_fingerprint": evaluator,
                "runtime_probe_sha256": _sha256(RUN_ROOT / "infrastructure/runtime_probe.json"),
            },
        )
        tasks = protocol.ordered_tasks()
        if recovering:
            recovery_index = [protocol.task_id(*task) for task in tasks].index(recovery_task_id)
            ledger = _read(path)
            for prior in tasks[:recovery_index]:
                identity = identities[(prior[0], prior[1])]
                if not local_manifested_success(prior, ledger, source, runtime, evaluator, identity):
                    raise RuntimeError("recovery ledger lacks a prior manifested success row")
        for index, current_task in enumerate(tasks):
            topology_seed, optimizer_seed, replicate, arm = current_task
            identity = identities[(topology_seed, optimizer_seed)]
            task_id = protocol.task_id(*current_task)
            ledger = _read(path)
            force_remote = recovering and task_id == recovery_task_id
            if not force_remote and local_manifested_success(
                current_task, ledger, source, runtime, evaluator, identity
            ):
                continue
            pending = sum(
                not local_manifested_success(
                    task,
                    ledger,
                    source,
                    runtime,
                    evaluator,
                    identities[(task[0], task[1])],
                )
                for task in tasks[index:]
            )
            require_scientific_time(deadline, pending)
            _write(
                path,
                _read(path)
                | {
                    "status": "scientific_matrix_running",
                    "current_task_index": index,
                    "current_task_id": task_id,
                },
            )
            recovery_attempt_active = force_remote
            run_scientific_task(
                info,
                POD_NAME,
                source,
                runtime,
                evaluator,
                identity["base_hash"],
                identity["fork_state_fingerprint"],
                topology_seed=topology_seed,
                optimizer_seed=optimizer_seed,
                replicate=replicate,
                arm=arm,
            )
            if recovery_attempt_active:
                recovering, cleanup_permitted = False, True
            recovery_attempt_active = False
            ledger = _read(path)
            manifest = add_manifest_entry(ledger, current_task)
            _write(
                path,
                ledger
                | {
                    "result_manifest": manifest,
                    "completed_task_count": len(manifest),
                    "current_task_id": None,
                },
            )
        if recovering:
            raise RuntimeError("unresolved recovery task was not reconciled")
        summary = summarize(all_rows(), source, runtime, evaluator, identities)
        _write(GATE, summary)
        created_at = datetime.fromisoformat(campaign["provider_created_at"])
        elapsed = (datetime.now(UTC) - created_at).total_seconds()
        result = _read(path) | {
            "status": "complete",
            "decision": summary["decision"],
            "gate_summary_sha256": _sha256(GATE),
            "elapsed_seconds": elapsed,
            "estimated_gpu_cost": GPU_RATE * elapsed / 3600,
            "four_hour_launch_authorized": False,
            "submission_mutation_authorized": False,
        }
        _write(path, result)
        return result
    except BaseException as error:
        error_cleanup = getattr(error, "cleanup_permitted", True)
        cleanup_permitted = error_cleanup if recovery_attempt_active else cleanup_permitted and error_cleanup
        ledger = _read(path)
        failed_stage = ledger.get("status")
        failed_task_id = ledger.get("current_task_id")
        if failed_stage == "scientific_matrix_running" and failed_task_id is None and current_task:
            failed_task_id = protocol.task_id(*current_task)
        unresolved_stage = recovery_stage if recovering else failed_stage
        unresolved_task_id = recovery_task_id if recovering else failed_task_id
        _write(
            path,
            ledger
            | {
                "status": "failed" if cleanup_permitted else "recovery_required",
                "error_type": type(error).__name__,
                "error": str(error),
                "cleanup_permitted": cleanup_permitted,
                "recovery_stage": unresolved_stage if not cleanup_permitted else None,
                "recovery_task_id": unresolved_task_id if not cleanup_permitted else None,
            },
        )
        raise
    finally:
        if cleanup_permitted:
            ledger = _read(path)
            terminal_status = ledger.get("terminal_status_before_cleanup", ledger.get("status"))
            _write(
                path,
                ledger
                | {
                    "status": "cleanup_running",
                    "terminal_status_before_cleanup": terminal_status,
                    "cleanup_permitted": True,
                    "resource_cleanup_confirmed": False,
                },
            )
            try:
                delete_exact(pod_id)
                _write(
                    path,
                    _read(path)
                    | {
                        "status": terminal_status,
                        "resource_cleanup_confirmed": True,
                        "cleanup_confirmed_at": datetime.now(UTC).isoformat(),
                    },
                )
            except BaseException as cleanup_error:
                ledger = _read(path)
                _write(
                    path,
                    ledger
                    | {
                        "status": "cleanup_required",
                        "terminal_status_before_cleanup": terminal_status,
                        "cleanup_permitted": True,
                        "resource_cleanup_confirmed": False,
                        "cleanup_error_type": type(cleanup_error).__name__,
                        "cleanup_error": str(cleanup_error),
                    },
                )
                raise
        else:
            _write(path, _read(path) | {"resource_cleanup_confirmed": False})


def cleanup(path: Path = CAMPAIGN) -> dict:
    if path != CAMPAIGN:
        raise PermissionError("EXP-075 cleanup requires the canonical campaign ledger")
    ledger = _read(path)
    if (
        ledger.get("status") not in {"cleanup_running", "cleanup_required"}
        or ledger.get("cleanup_permitted") is not True
    ):
        raise PermissionError("EXP-075 ledger does not authorize cleanup-only recovery")
    identity = ledger.get("resource")
    if not isinstance(identity, dict) or identity.get("pod_name") != POD_NAME:
        raise PermissionError("cleanup ledger lacks the exact EXP-075 pod identity")
    pod_id = identity.get("pod_id")
    if not isinstance(pod_id, str) or not pod_id:
        raise PermissionError("cleanup ledger lacks the exact EXP-075 pod ID")
    delete_exact(pod_id)
    result = ledger | {
        "status": ledger["terminal_status_before_cleanup"],
        "resource_cleanup_confirmed": True,
        "cleanup_confirmed_at": datetime.now(UTC).isoformat(),
    }
    _write(path, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch", "cleanup", "status"))
    args = parser.parse_args()
    if args.command == "preflight":
        result = preflight()
    elif args.command == "launch":
        result = launch()
    elif args.command == "cleanup":
        result = cleanup()
    else:
        result = _read(CAMPAIGN)
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
