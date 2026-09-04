"""Run one common-prefix EXP-082 short pair."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import time
import traceback

import numpy as np

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import collect_runtime_provenance

from . import protocol
from .common import array_hash, base_hash, initial_params, load_control, make_objective, trace
from .identity import require_source
from .optimizers import run_adam_tail, run_relay_tail
from .runtime import validate_execution_runtime
from .worker_common import load_probe, probe_identity, require_complete_trace, sha256


def _prefix(topology: int, optimizer_seed: int, identity: dict, output: Path) -> tuple[dict, np.ndarray]:
    objective = make_objective(topology, optimizer_seed, protocol.PREFIX_SECONDS, "exp082-shared-prefix")
    initial = initial_params(objective)
    if base_hash(objective) != identity["base_hash"] or array_hash(initial) != identity["initial_params_sha256"]:
        raise RuntimeError("probe-bound prefix identity drift")
    started = time.monotonic()
    load_control().optimize(objective, init_params=initial, random_seed=optimizer_seed)
    rows = trace(objective)
    best = rows[-1]["best_feasible_loss"] if rows else None
    archive = objective.best_params
    row = {
        "schema_version": 1,
        "status": "success",
        "experiment": protocol.EXPERIMENT,
        "topology_seed": topology,
        "optimizer_seed": optimizer_seed,
        "budget_seconds": protocol.PREFIX_SECONDS,
        "base_hash": identity["base_hash"],
        "initial_params_sha256": identity["initial_params_sha256"],
        "archive_params_sha256": array_hash(archive) if archive is not None else None,
        "best_feasible_loss": best,
        "eval_count": int(objective.eval_count),
        "scored_seconds": float(objective.time_elapsed),
        "wall_seconds": time.monotonic() - started,
        "trace": rows,
    }
    require_complete_trace(row, protocol.PREFIX_SECONDS)
    if archive is None or not math.isfinite(float(best)):
        raise RuntimeError("prefix produced no finite feasible archive")
    write_json_durable(output, row)
    return row, np.asarray(archive, dtype=np.float64)


def _tail(arm: str, topology: int, optimizer_seed: int, prefix: dict, archive: np.ndarray, output: Path) -> dict:
    objective = make_objective(topology, optimizer_seed, protocol.TAIL_SECONDS, f"exp082-{arm}")
    started = time.monotonic()
    if arm == protocol.CONTROL:
        outcome = run_adam_tail(objective, archive, float(prefix["best_feasible_loss"]))
    elif arm == protocol.RELAY:
        outcome = run_relay_tail(objective, archive, float(prefix["best_feasible_loss"]))
    else:
        raise ValueError(f"unknown EXP-082 arm: {arm}")
    rows = trace(objective, inherited_best=float(prefix["best_feasible_loss"]))
    row = {
        "schema_version": 1,
        "status": "success",
        "experiment": protocol.EXPERIMENT,
        "topology_seed": topology,
        "optimizer_seed": optimizer_seed,
        "arm": arm,
        "budget_seconds": protocol.TAIL_SECONDS,
        "base_hash": prefix["base_hash"],
        "fork_state_fingerprint": prefix["archive_params_sha256"],
        "fork_best_feasible_loss": prefix["best_feasible_loss"],
        "best_feasible_loss": outcome["best_feasible_loss"],
        "eval_count": int(objective.eval_count),
        "scored_seconds": float(objective.time_elapsed),
        "wall_seconds": time.monotonic() - started,
        "trace": rows,
        "submission_mutation_authorized": False,
        **{key: value for key, value in outcome.items() if key != "best_feasible_loss"},
    }
    require_complete_trace(row, protocol.TAIL_SECONDS)
    write_json_durable(output, row)
    return row


def run(topology: int, optimizer_seed: int, replicate: int, source: str, probe_path: Path, output: Path) -> dict:
    task = protocol.pair_id(topology, optimizer_seed, replicate)
    source = require_source(source)
    probe = load_probe(probe_path, source)
    task_identity = probe_identity(probe, topology, optimizer_seed)
    if output.exists():
        existing = json.loads(output.read_text(encoding="utf-8"))
        if existing.get("status") == "success" and existing.get("task_id") == task:
            return existing
        raise RuntimeError("existing short pair is not reusable")
    output.parent.mkdir(parents=True, exist_ok=True)
    runtime = collect_runtime_provenance()
    validate_execution_runtime(runtime)
    prefix_path = output.parent / "prefix.json"
    try:
        prefix, archive = _prefix(topology, optimizer_seed, task_identity, prefix_path)
        arms, manifest = {}, []
        for arm in protocol.arm_order(topology, optimizer_seed, replicate):
            path = output.parent / f"{arm}.json"
            arms[arm] = _tail(arm, topology, optimizer_seed, prefix, archive, path)
            manifest.append({"arm": arm, "path": str(path), "sha256": sha256(path)})
        row = {
            "schema_version": 1,
            "status": "success",
            "experiment": protocol.EXPERIMENT,
            "task_id": task,
            "topology_seed": topology,
            "optimizer_seed": optimizer_seed,
            "replicate": replicate,
            "campaign_source_fingerprint": source,
            "evaluator_fingerprint": protocol.EXPECTED_EVALUATOR,
            "probe_runtime_fingerprint": probe["runtime_fingerprint"],
            "runtime_fingerprint": runtime["runtime_fingerprint"],
            "runtime_matches_probe": runtime["runtime_fingerprint"] == probe["runtime_fingerprint"],
            "runtime_provenance": runtime,
            "base_hash": prefix["base_hash"],
            "fork_state_fingerprint": prefix["archive_params_sha256"],
            "prefix": {"path": str(prefix_path), "sha256": sha256(prefix_path)},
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
                "task_id": task,
                "topology_seed": topology,
                "optimizer_seed": optimizer_seed,
                "replicate": replicate,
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
    parser.add_argument("--replicate", type=int, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--probe-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    row = run(**vars(parser.parse_args()))
    print(json.dumps({"status": row["status"], "task_id": row["task_id"]}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
