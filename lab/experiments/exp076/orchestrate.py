"""Exact-resource, resumable, staged orchestration for EXP-076."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from . import protocol, provider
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
from .gate import summarize_stage_a, summarize_stage_b
from .identity import require_source
from .lifecycle import cleanup_bound, record_failure, recover_cleanup
from .ledger import (
    add_manifest_entry,
    local_manifested_success,
    manifested_rows,
    read_json,
    sha256,
    write_json,
)
from .preflight import AUDIT, CAMPAIGN, STAGE_A_GATE, STAGE_B_GATE, preflight
from .resource import GPU_RATE, POD_NAME, storage_rate
from .safety import (
    probe_identities,
    require_operation_time,
    require_scientific_time,
    require_stage_b_time,
)

RESUMABLE_STATUSES = {
    "provisioned",
    "remote_seed_running",
    "remote_setup_running",
    "runtime_probe_running",
    "stage_a_running",
    "stage_b_running",
    "recovery_required",
}


def _centers(campaign: dict) -> frozenset[str]:
    gate = campaign.get("live_gate_at_launch") or campaign.get("live_gate") or {}
    centers = gate.get("available_data_centers")
    if not isinstance(centers, list) or not centers:
        raise PermissionError("campaign ledger lacks launch data-center identity")
    return frozenset(str(center) for center in centers)


def _acquire(path: Path, campaign: dict) -> tuple[dict, dict]:
    if campaign.get("status") == "local_preflight_passed":

        def bind(record: dict[str, object]) -> None:
            write_json(
                path,
                campaign
                | {
                    "status": "provisioned",
                    "resource": {"pod_id": record["pod_id"], "pod_name": POD_NAME},
                    **record,
                },
            )

        info, _record = provider.create_exact(on_created=bind)
        return info, read_json(path)
    if campaign.get("status") not in RESUMABLE_STATUSES:
        raise PermissionError("EXP-076 campaign is not launchable or resumable")
    resource = campaign.get("resource")
    if not isinstance(resource, dict) or resource.get("pod_name") != POD_NAME:
        raise PermissionError("resumable campaign lacks exact pod identity")
    pod_id = resource.get("pod_id")
    if not isinstance(pod_id, str) or not pod_id:
        raise PermissionError("resumable campaign lacks exact pod ID")
    return provider.adopt_exact(pod_id, _centers(campaign)), campaign


def _run_tasks(
    path: Path,
    info: dict,
    centers: frozenset[str],
    tasks: tuple[tuple[int, int, int, str, int], ...],
    source: str,
    runtime: str,
    evaluator: str,
    identities: dict[tuple[int, int], dict],
    stage: str,
) -> None:
    deadline = read_json(path)["provider_terminate_after"]
    for index, task in enumerate(tasks):
        identity = identities[(task[0], task[1])]
        ledger = read_json(path)
        if local_manifested_success(task, ledger, source, runtime, evaluator, identity):
            continue
        pending = sum(
            not local_manifested_success(
                candidate,
                ledger,
                source,
                runtime,
                evaluator,
                identities[(candidate[0], candidate[1])],
            )
            for candidate in tasks[index:]
        )
        require_scientific_time(deadline, pending)
        task_id = protocol.task_id(*task)
        write_json(
            path,
            ledger
            | {
                "status": f"stage_{stage.lower()}_running",
                "current_task_index": index,
                "current_task_id": task_id,
            },
        )
        run_scientific_task(info, centers, source, runtime, evaluator, identity, task)
        ledger = read_json(path)
        manifest = add_manifest_entry(ledger, task)
        write_json(
            path,
            ledger
            | {
                "result_manifest": manifest,
                "completed_task_count": len(manifest),
                "current_task_id": None,
            },
        )


def launch(path: Path = CAMPAIGN) -> dict:
    if path != CAMPAIGN:
        raise PermissionError("EXP-076 launch requires the canonical campaign ledger")
    campaign = read_json(path)
    source = require_source(campaign["campaign_source_fingerprint"])
    if campaign.get("authority_audit_sha256") != sha256(AUDIT):
        raise RuntimeError("authority audit bytes differ from the campaign ledger")
    info = None
    cleanup_permitted = False
    try:
        info, campaign = _acquire(path, campaign)
        centers = _centers(campaign)
        deadline = campaign["provider_terminate_after"]
        require_operation_time(deadline, SEED_DEADLINE_SECONDS, "remote-seeding")
        write_json(path, read_json(path) | {"status": "remote_seed_running"})
        seed_remote_control_plane(info, centers)
        require_operation_time(deadline, SETUP_DEADLINE_SECONDS, "remote-setup")
        write_json(path, read_json(path) | {"status": "remote_setup_running"})
        setup = run_setup(info, centers, source)
        require_operation_time(deadline, PROBE_DEADLINE_SECONDS, "runtime-probe")
        write_json(path, read_json(path) | {"status": "runtime_probe_running", "remote_setup": setup})
        probe = run_probe(info, centers, source)
        identities = probe_identities(probe)
        runtime, evaluator = probe["runtime_fingerprint"], probe["evaluator_fingerprint"]
        ledger = read_json(path)
        for field, observed in (
            ("remote_runtime_fingerprint", runtime),
            ("remote_evaluator_fingerprint", evaluator),
        ):
            if ledger.get(field) not in (None, observed):
                raise RuntimeError(f"resumed campaign {field} drift")
        write_json(
            path,
            ledger
            | {
                "status": "stage_a_running",
                "remote_runtime_fingerprint": runtime,
                "remote_evaluator_fingerprint": evaluator,
                "runtime_probe_sha256": sha256(RUN_ROOT / "infrastructure/runtime_probe.json"),
                "runtime_host_match": probe["runtime_host_match"],
            },
        )
        stage_a_tasks = protocol.ordered_stage_a_tasks()
        _run_tasks(path, info, centers, stage_a_tasks, source, runtime, evaluator, identities, "A")
        stage_a_rows = manifested_rows(stage_a_tasks, read_json(path), source, runtime, evaluator, identities)
        stage_a = summarize_stage_a(stage_a_rows) | {
            "campaign_source_fingerprint": source,
            "runtime_fingerprint": runtime,
            "evaluator_fingerprint": evaluator,
        }
        write_json(STAGE_A_GATE, stage_a)
        write_json(path, read_json(path) | {"stage_a_gate_sha256": sha256(STAGE_A_GATE)})
        stage_b = None
        if stage_a["stage_b_authorized"]:
            try:
                require_stage_b_time(deadline)
            except TimeoutError as error:
                stage_b = {
                    "schema_version": 1,
                    "experiment": protocol.EXPERIMENT,
                    "stage": "B",
                    "decision": "not_run_provider_time_gate",
                    "reason": str(error),
                    "population_tasks_started": 0,
                    "submission_promotion_authorized": False,
                }
            else:
                selected = str(stage_a["selected_arm"])
                stage_b_tasks = protocol.ordered_stage_b_tasks(selected)
                _run_tasks(path, info, centers, stage_b_tasks, source, runtime, evaluator, identities, "B")
                stage_b_rows = manifested_rows(stage_b_tasks, read_json(path), source, runtime, evaluator, identities)
                stage_b = summarize_stage_b(stage_a_rows, stage_b_rows, selected) | {
                    "campaign_source_fingerprint": source,
                    "runtime_fingerprint": runtime,
                    "evaluator_fingerprint": evaluator,
                }
            write_json(STAGE_B_GATE, stage_b)
        created = datetime.fromisoformat(campaign["provider_created_at"])
        elapsed = (datetime.now(UTC) - created).total_seconds()
        decision = stage_b["decision"] if stage_b else stage_a["decision"]
        result = read_json(path) | {
            "status": "complete",
            "decision": decision,
            "stage_b_gate_sha256": sha256(STAGE_B_GATE) if STAGE_B_GATE.is_file() else None,
            "elapsed_seconds": elapsed,
            "estimated_provider_cost": (GPU_RATE + storage_rate()) * elapsed / 3600,
            "submission_mutation_authorized": False,
        }
        write_json(path, result)
        cleanup_permitted = True
    except BaseException as error:
        error, cleanup_permitted = record_failure(path, error)
        raise error
    finally:
        ledger = read_json(path)
        resource = ledger.get("resource", {})
        pod_id = resource.get("pod_id")
        exact_resource = isinstance(pod_id, str) and resource.get("pod_name") == POD_NAME
        if cleanup_permitted and exact_resource and ledger.get("resource_cleanup_confirmed") is not True:
            terminal = ledger.get("terminal_status_before_cleanup", ledger.get("status"))
            try:
                cleanup_bound(path, pod_id, terminal)
            except BaseException as cleanup_error:
                write_json(
                    path,
                    read_json(path)
                    | {
                        "status": "cleanup_required",
                        "terminal_status_before_cleanup": terminal,
                        "cleanup_error_type": type(cleanup_error).__name__,
                        "cleanup_error": str(cleanup_error),
                        "resource_cleanup_confirmed": False,
                    },
                )
                raise
    return read_json(path)


def cleanup(path: Path = CAMPAIGN) -> dict:
    return recover_cleanup(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("preflight", "launch", "cleanup", "status"))
    command_name = parser.parse_args().command
    result = {
        "preflight": preflight,
        "launch": launch,
        "cleanup": cleanup,
        "status": lambda: read_json(CAMPAIGN),
    }[command_name]()
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
