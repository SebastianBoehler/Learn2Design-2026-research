"""Execute and durably preserve one provenance-bound EXP-075 task."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time

import numpy as np

from lab.campaigns.runtime_provenance import (
    collect_runtime_provenance,
    validate_runtime_provenance,
)
from lab.experiments.exp072.optimizer import make_algorithm
from lab.experiments.exp072.runner import (
    _base_hash,
    _initial_params,
    _objective,
    finite_feasible_summary,
    write_json_durable,
)

from . import protocol
from .identity import ROOT, require_source

RESULTS = ROOT / "run_data/exp075_replicated_parallel8/results"


def output_path(topology_seed: int, optimizer_seed: int, replicate: int, arm: str) -> Path:
    protocol.validate_task(topology_seed, optimizer_seed, replicate, arm)
    return (
        RESULTS
        / f"topology{topology_seed}"
        / f"optimizer{optimizer_seed}"
        / f"replicate{replicate}"
        / f"arm-{arm}.json"
    )


def _array_sha256(value, dtype) -> str:
    array = np.ascontiguousarray(np.asarray(value, dtype=dtype))
    return hashlib.sha256(array.tobytes()).hexdigest()


def _events(objective) -> list[dict]:
    events, count, best = [], 0, math.inf
    for loss_entry, feasible_entry, elapsed in zip(
        objective.loss_history,
        objective.is_feasible_history,
        objective.time_steps,
        strict=True,
    ):
        losses = np.asarray(loss_entry, dtype=np.float64).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        count += int(losses.size)
        valid = feasible & np.isfinite(losses)
        if valid.any():
            best = min(best, float(losses[valid].min()))
        events.append(
            {
                "elapsed_seconds": float(np.asarray(elapsed).reshape(-1)[-1]),
                "eval_count": count,
                "best_feasible_loss": best if math.isfinite(best) else None,
                "loss_sha256": _array_sha256(losses, np.float64),
                "feasible_sha256": _array_sha256(feasible, np.bool_),
            }
        )
    return events


def _curve(events: list[dict]) -> dict[str, dict]:
    curve = {}
    for fraction in protocol.CHECKPOINT_FRACTIONS:
        cutoff = math.inf if fraction == 1.0 else fraction * protocol.BUDGET_SECONDS
        eligible = [event for event in events if event["elapsed_seconds"] <= cutoff]
        event = eligible[-1] if eligible else None
        curve[f"{fraction:.2f}"] = {
            "best_feasible_loss": event["best_feasible_loss"] if event else None,
            "eval_count": event["eval_count"] if event else 0,
            "elapsed_seconds": event["elapsed_seconds"] if event else 0.0,
        }
    return curve


def _equal_evaluation_trace(events: list[dict]) -> list[dict]:
    return [event for event in events if event["eval_count"] in protocol.TRACE_EVALUATIONS]


def _enrich_diagnostics(diagnostics: dict, events: list[dict]) -> dict:
    enriched = dict(diagnostics)
    reset_events = []
    for reset in diagnostics.get("reset_events", []):
        prior = [event for event in events if event["elapsed_seconds"] <= reset["scored_seconds"]]
        if not prior:
            raise RuntimeError("reset occurred before a recorded evaluation")
        reset_events.append(
            reset
            | {
                "eval_count_before_reset": prior[-1]["eval_count"],
                "best_feasible_loss_before_reset": prior[-1]["best_feasible_loss"],
            }
        )
    enriched["reset_events"] = reset_events
    return enriched


def _existing(
    path: Path,
    source: str,
    runtime_fingerprint: str,
    evaluator_fingerprint: str,
    task_id: str,
) -> dict | None:
    if not path.is_file():
        return None
    row = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "campaign_source_fingerprint": source,
        "runtime_fingerprint": runtime_fingerprint,
        "evaluator_fingerprint": evaluator_fingerprint,
        "task_id": task_id,
        "status": "success",
    }
    if any(row.get(field) != value for field, value in required.items()):
        raise RuntimeError("existing result belongs to a different task or runtime")
    return row


def run(
    topology_seed: int,
    optimizer_seed: int,
    replicate: int,
    arm: str,
    expected_runtime: str,
    expected_evaluator: str,
    expected_base: str,
    expected_fork: str,
) -> dict:
    protocol.validate_task(topology_seed, optimizer_seed, replicate, arm)
    source = require_source()
    task = protocol.task_id(topology_seed, optimizer_seed, replicate, arm)
    destination = output_path(topology_seed, optimizer_seed, replicate, arm)
    existing = _existing(destination, source, expected_runtime, expected_evaluator, task)
    if existing is not None:
        return existing
    identity = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "task_id": task,
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "replicate": replicate,
        "arm": arm,
        "budget_seconds": protocol.BUDGET_SECONDS,
        "campaign_source_fingerprint": source,
        "scientific_source_fingerprint": protocol.SCIENTIFIC_SOURCE,
    }
    try:
        cache_text = os.environ.get("JAX_COMPILATION_CACHE_DIR")
        if not cache_text or Path(cache_text).name != task:
            raise RuntimeError("task-local compilation cache identity mismatch")
        cache = Path(cache_text)
        if cache.exists() and any(cache.iterdir()):
            raise RuntimeError("task-local compilation cache is not fresh")
        cache.mkdir(parents=True, exist_ok=True)
        provenance = collect_runtime_provenance()
        validate_runtime_provenance(
            provenance,
            expected_runtime=expected_runtime,
            expected_evaluator=expected_evaluator,
        )
        objective = _objective(topology_seed, protocol.BUDGET_SECONDS)
        initial = _initial_params(objective, optimizer_seed)
        algorithm = make_algorithm(arm)
        base_hash = _base_hash(objective)
        fork_hash = _array_sha256(initial, np.float64)
        if base_hash != expected_base or fork_hash != expected_fork:
            raise RuntimeError("probe-bound Objective or initial-state identity drift")
        started = time.monotonic()
        algorithm.optimize(objective, init_params=initial, random_seed=optimizer_seed)
        wall_seconds = time.monotonic() - started
        scored = float(objective.time_elapsed)
        loss, feasible_count, recorded_count = finite_feasible_summary(
            objective.loss_history, objective.is_feasible_history
        )
        events = _events(objective)
        diagnostics = dict(algorithm.diagnostics)
        row = identity | {
            "status": "success",
            "runtime_fingerprint": provenance["runtime_fingerprint"],
            "evaluator_fingerprint": provenance["evaluator_fingerprint"],
            "runtime_provenance": provenance,
            "base_hash": base_hash,
            "fork_state_fingerprint": fork_hash,
            "preclock_eval_count": diagnostics.pop("preclock_eval_count"),
            "strict_clock_ok": scored >= protocol.BUDGET_SECONDS,
            "best_feasible_loss": loss,
            "retained_finite_feasible": loss is not None,
            "eval_count": int(objective.eval_count),
            "feasible_fraction": feasible_count / recorded_count if recorded_count else 0.0,
            "scored_seconds": scored,
            "wall_seconds": wall_seconds,
            "wall_minus_scored_seconds": wall_seconds - scored,
            "feasible_loss_curve": _curve(events),
            "equal_evaluation_trace": _equal_evaluation_trace(events),
            "algorithm_diagnostics": _enrich_diagnostics(diagnostics, events),
            "accelerator": provenance["jax"]["devices"][0],
            "compilation_cache_policy": "fresh_task_id_directory",
            "compilation_cache_directory": os.environ.get("JAX_COMPILATION_CACHE_DIR"),
            "publication_phase": "round_1_results_published_before_run",
        }
        write_json_durable(destination, row)
        return row
    except BaseException as error:
        write_json_durable(
            destination,
            identity | {"status": "failed", "error_type": type(error).__name__, "error": str(error)},
        )
        raise


def run_main(**task: object) -> None:
    row = run(**task)
    from .gate import _validate_row

    _validate_row(
        row,
        require_source(),
        str(task["expected_runtime"]),
        str(task["expected_evaluator"]),
    )
    sys.stdout.write(json.dumps(row, allow_nan=False, sort_keys=True) + "\n")
    sys.stdout.flush()
    os._exit(0)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--replicate", type=int, required=True)
    parser.add_argument("--arm", choices=protocol.ARMS, required=True)
    parser.add_argument("--expected-runtime", required=True)
    parser.add_argument("--expected-evaluator", required=True)
    parser.add_argument("--expected-base", required=True)
    parser.add_argument("--expected-fork", required=True)
    run_main(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()
