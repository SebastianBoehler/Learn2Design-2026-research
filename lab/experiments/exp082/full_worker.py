"""Run one paired official-horizon EXP-082 transfer task."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
import traceback

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import collect_runtime_provenance

from . import protocol
from .common import array_hash, base_hash, initial_params, load_control, make_objective, trace
from .identity import require_source
from .optimizers import run_full_relay
from .runtime import validate_execution_runtime
from .worker_common import load_probe, probe_identity, require_complete_trace, sha256


def _arm(arm: str, topology: int, optimizer_seed: int, initial, identity: dict, output: Path) -> dict:
    objective = make_objective(topology, optimizer_seed, protocol.FULL_SECONDS, f"exp082-full-{arm}")
    if base_hash(objective) != identity["base_hash"] or array_hash(initial) != identity["initial_params_sha256"]:
        raise RuntimeError("probe-bound full-run identity drift")
    started = time.monotonic()
    if arm == protocol.CONTROL:
        load_control().optimize(objective, init_params=initial, random_seed=optimizer_seed)
        metadata = {}
    elif arm == protocol.RELAY:
        metadata = run_full_relay(objective, initial)
    else:
        raise ValueError(f"unknown EXP-082 arm: {arm}")
    rows = trace(objective)
    best = rows[-1]["best_feasible_loss"] if rows else None
    row = {
        "schema_version": 1,
        "status": "success",
        "experiment": protocol.EXPERIMENT,
        "stage": "four-hour-transfer",
        "topology_seed": topology,
        "optimizer_seed": optimizer_seed,
        "arm": arm,
        "budget_seconds": protocol.FULL_SECONDS,
        "base_hash": identity["base_hash"],
        "initial_params_sha256": identity["initial_params_sha256"],
        "best_feasible_loss": best,
        "eval_count": int(objective.eval_count),
        "scored_seconds": float(objective.time_elapsed),
        "wall_seconds": time.monotonic() - started,
        "trace": rows,
        "submission_mutation_authorized": False,
        **{key: value for key, value in metadata.items() if key != "best_feasible_loss"},
    }
    require_complete_trace(row, protocol.FULL_SECONDS)
    write_json_durable(output, row)
    return row


def run(topology: int, optimizer_seed: int, source: str, probe_path: Path, output: Path) -> dict:
    task = protocol.full_id(topology, optimizer_seed)
    source = require_source(source)
    probe = load_probe(probe_path, source)
    task_identity = probe_identity(probe, topology, optimizer_seed)
    if output.exists():
        existing = json.loads(output.read_text(encoding="utf-8"))
        if existing.get("status") == "success" and existing.get("task_id") == task:
            return existing
        raise RuntimeError("existing four-hour pair is not reusable")
    output.parent.mkdir(parents=True, exist_ok=True)
    runtime = collect_runtime_provenance()
    validate_execution_runtime(runtime)
    identity_objective = make_objective(topology, optimizer_seed, 1, "exp082-full-identity")
    initial = initial_params(identity_objective)
    try:
        arms, manifest = {}, []
        for arm in protocol.arm_order(topology, optimizer_seed):
            path = output.parent / f"{arm}.json"
            arms[arm] = _arm(arm, topology, optimizer_seed, initial.copy(), task_identity, path)
            manifest.append({"arm": arm, "path": str(path), "sha256": sha256(path)})
        row = {
            "schema_version": 1,
            "status": "success",
            "experiment": protocol.EXPERIMENT,
            "stage": "four-hour-transfer",
            "task_id": task,
            "topology_seed": topology,
            "optimizer_seed": optimizer_seed,
            "campaign_source_fingerprint": source,
            "evaluator_fingerprint": protocol.EXPECTED_EVALUATOR,
            "probe_runtime_fingerprint": probe["runtime_fingerprint"],
            "runtime_fingerprint": runtime["runtime_fingerprint"],
            "runtime_matches_probe": runtime["runtime_fingerprint"] == probe["runtime_fingerprint"],
            "runtime_provenance": runtime,
            "base_hash": task_identity["base_hash"],
            "initial_params_sha256": task_identity["initial_params_sha256"],
            "arms": manifest,
            "control_best_feasible_loss": arms[protocol.CONTROL]["best_feasible_loss"],
            "relay_best_feasible_loss": arms[protocol.RELAY]["best_feasible_loss"],
            "relay_minus_control": arms[protocol.RELAY]["best_feasible_loss"]
            - arms[protocol.CONTROL]["best_feasible_loss"],
            "relay_new_feasible_best": arms[protocol.RELAY]["relay_new_feasible_best"],
            "submission_mutation_authorized": False,
        }
        write_json_durable(output, row)
        return row
    except BaseException as error:
        write_json_durable(
            output,
            {
                "schema_version": 1,
                "status": "failed",
                "experiment": protocol.EXPERIMENT,
                "stage": "four-hour-transfer",
                "task_id": task,
                "topology_seed": topology,
                "optimizer_seed": optimizer_seed,
                "campaign_source_fingerprint": source,
                "error_type": type(error).__name__,
                "error": str(error),
                "traceback": traceback.format_exc(),
                "submission_mutation_authorized": False,
            },
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--probe-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    row = run(**vars(parser.parse_args()))
    print(json.dumps({"status": row["status"], "task_id": row["task_id"]}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
