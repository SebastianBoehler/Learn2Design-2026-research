"""Execute and durably preserve one provenance-bound EXP-076 task."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time
import traceback

import numpy as np

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance_v2 import (
    collect_runtime_provenance_v2,
    validate_runtime_provenance_v2,
)

from . import protocol
from .authority import PUBLIC_INVOCATION, verify_local_authorities
from .benchmark import array_sha256, base_hash, initial_params, make_objective
from .identity import ROOT, require_source
from .optimizer import make_algorithm

RESULTS = ROOT / "run_data/exp076_public_naadam/results"


def output_path(topology: int, optimizer: int, replicate: int, arm: str, population: int) -> Path:
    protocol.task_id(topology, optimizer, replicate, arm, population)
    return (
        RESULTS
        / f"topology{topology}"
        / f"optimizer{optimizer}"
        / f"replicate{replicate}"
        / f"arm-{arm}-p{population}.json"
    )


def _sha(value: object, dtype: object) -> str:
    array = np.ascontiguousarray(np.asarray(value, dtype=dtype))
    return hashlib.sha256(array.tobytes()).hexdigest()


def _events(objective) -> list[dict[str, object]]:
    events, count, best = [], 0, math.inf
    histories = zip(
        objective.loss_history,
        objective.is_feasible_history,
        objective.time_steps,
        objective.params_history,
        strict=True,
    )
    for losses_raw, feasible_raw, elapsed_raw, params_raw in histories:
        losses = np.asarray(losses_raw, dtype=np.float64).reshape(-1)
        feasible = np.asarray(feasible_raw, dtype=bool).reshape(-1)
        count += int(losses.size)
        valid = feasible & np.isfinite(losses)
        if valid.any():
            best = min(best, float(losses[valid].min()))
        events.append(
            {
                "elapsed_seconds": float(np.asarray(elapsed_raw).reshape(-1)[-1]),
                "eval_count": count,
                "best_feasible_loss": best if math.isfinite(best) else None,
                "loss_sha256": _sha(losses, np.float64),
                "feasible_sha256": _sha(feasible, np.bool_),
                "params_sha256": array_sha256(params_raw),
            }
        )
    return events


def _curve(events: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    curve = {}
    for fraction in protocol.CHECKPOINT_FRACTIONS:
        cutoff = math.inf if fraction == 1.0 else fraction * protocol.BUDGET_SECONDS
        eligible = [event for event in events if float(event["elapsed_seconds"]) <= cutoff]
        event = eligible[-1] if eligible else None
        if event is None:
            curve[f"{fraction:.2f}"] = {"status": "missed"}
        else:
            curve[f"{fraction:.2f}"] = {
                "status": "observed",
                "best_feasible_loss": event["best_feasible_loss"],
                "eval_count": event["eval_count"],
                "elapsed_seconds": event["elapsed_seconds"],
            }
    return curve


def equal_evaluation_trace(events: list[dict[str, object]], population: int) -> list[dict[str, object]]:
    """Represent every frozen checkpoint as observed, unreachable, or missed."""
    observed = {event["eval_count"]: event for event in events}
    trace = []
    for count in protocol.TRACE_EVALUATIONS:
        if count % population:
            trace.append({"eval_count": count, "status": "unreachable"})
        elif count in observed:
            trace.append(observed[count] | {"status": "observed"})
        else:
            trace.append({"eval_count": count, "status": "missed"})
    return trace


def _base_diagnostics(arm: str, population: int, events: list[dict], preclock: int) -> dict:
    return {
        "preclock_eval_count": preclock,
        "population_size": population,
        "generation_count": len(events),
        "evaluations_per_chain": events[-1]["eval_count"] / population if events else 0,
        "reset_thresholds": list(protocol.RESET_THRESHOLDS) if arm == protocol.RESET_NAADAM else [],
        "reset_events": [],
        "noise_schedule_reset": False,
        "reset_rng_draws": 0,
    }


def _install_start_logging_audit(objective) -> dict[str, int]:
    observed: dict[str, int] = {}
    original = objective.start_logging

    def audited_start_logging() -> None:
        if observed:
            raise RuntimeError("Objective logging was started more than once")
        observed["eval_count"] = int(objective.eval_count)
        if observed["eval_count"] != 0:
            raise RuntimeError("work before Objective.start_logging performed an evaluation")
        original()

    objective.start_logging = audited_start_logging
    return observed


def _existing(path: Path, task_id: str, source: str) -> dict | None:
    if not path.is_file():
        return None
    row = json.loads(path.read_text(encoding="utf-8"))
    if row.get("task_id") != task_id or row.get("campaign_source_fingerprint") != source:
        raise RuntimeError("existing result belongs to a different task or source")
    if row.get("status") != "success":
        raise RuntimeError("existing durable task result is a terminal failure")
    return row


def _feasible_summary(objective) -> tuple[float | None, int, int]:
    best, feasible_count, recorded_count = math.inf, 0, 0
    for losses_raw, feasible_raw in zip(objective.loss_history, objective.is_feasible_history, strict=True):
        losses = np.asarray(losses_raw, dtype=np.float64).reshape(-1)
        feasible = np.asarray(feasible_raw, dtype=bool).reshape(-1)
        valid = feasible & np.isfinite(losses)
        recorded_count += int(losses.size)
        feasible_count += int(valid.sum())
        if valid.any():
            best = min(best, float(losses[valid].min()))
    return (best if math.isfinite(best) else None), feasible_count, recorded_count


def run(
    topology_seed: int,
    optimizer_seed: int,
    replicate: int,
    arm: str,
    population_size: int,
    expected_runtime: str,
    expected_evaluator: str,
    expected_base: str,
    expected_fork: str,
) -> dict:
    task = protocol.task_id(topology_seed, optimizer_seed, replicate, arm, population_size)
    destination = output_path(topology_seed, optimizer_seed, replicate, arm, population_size)
    identity = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "task_id": task,
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "replicate": replicate,
        "arm": arm,
        "population_size": population_size,
        "budget_seconds": protocol.BUDGET_SECONDS,
    }
    try:
        source = require_source()
        existing = _existing(destination, task, source)
        if existing is not None:
            return existing
        cache_text = os.environ.get("JAX_COMPILATION_CACHE_DIR")
        if not cache_text or Path(cache_text).name != task:
            raise RuntimeError("task-local compilation cache identity mismatch")
        cache = Path(cache_text)
        if cache.exists() and any(cache.iterdir()):
            raise RuntimeError("task-local compilation cache is not fresh")
        cache.mkdir(parents=True, exist_ok=True)
        authority = verify_local_authorities()
        provenance = collect_runtime_provenance_v2()
        host_report = validate_runtime_provenance_v2(
            provenance,
            expected_runtime=expected_runtime,
            expected_evaluator=expected_evaluator,
        )
        objective = make_objective(topology_seed, protocol.BUDGET_SECONDS)
        initial = initial_params(objective, optimizer_seed)
        observed_base, observed_fork = base_hash(objective), array_sha256(initial)
        if observed_base != expected_base or observed_fork != expected_fork:
            raise RuntimeError("probe-bound Objective or fork identity drift")
        logging_audit = _install_start_logging_audit(objective)
        algorithm = make_algorithm(arm, population_size=population_size)
        kwargs = dict(PUBLIC_INVOCATION) if arm != protocol.CONTROL else {}
        started = time.monotonic()
        algorithm.optimize(objective, init_params=initial, random_seed=optimizer_seed, **kwargs)
        if logging_audit.get("eval_count") != 0:
            raise RuntimeError("Objective.start_logging audit was not observed")
        wall_seconds = time.monotonic() - started
        scored = float(objective.time_elapsed)
        events = _events(objective)
        best, feasible_count, recorded_count = _feasible_summary(objective)
        preclock = logging_audit["eval_count"]
        diagnostics = _base_diagnostics(arm, population_size, events, preclock)
        diagnostics.update(getattr(algorithm, "diagnostics", {}))
        row = identity | {
            "status": "success",
            "campaign_source_fingerprint": source,
            "scientific_authority": authority,
            "invocation": dict(PUBLIC_INVOCATION) if arm != protocol.CONTROL else None,
            "runtime_fingerprint": provenance["runtime_fingerprint"],
            "evaluator_fingerprint": provenance["evaluator_fingerprint"],
            "runtime_provenance": provenance,
            "runtime_host_match": host_report,
            "base_hash": observed_base,
            "fork_state_fingerprint": observed_fork,
            "preclock_eval_count": preclock,
            "strict_clock_ok": scored >= protocol.BUDGET_SECONDS,
            "best_feasible_loss": best,
            "retained_finite_feasible": best is not None,
            "eval_count": int(objective.eval_count),
            "recorded_eval_count": recorded_count,
            "feasible_fraction": feasible_count / recorded_count if recorded_count else 0.0,
            "scored_seconds": scored,
            "wall_seconds": wall_seconds,
            "wall_minus_scored_seconds": wall_seconds - scored,
            "feasible_loss_curve": _curve(events),
            "equal_evaluation_trace": equal_evaluation_trace(events, population_size),
            "algorithm_diagnostics": diagnostics,
            "accelerator": provenance["jax"]["devices"][0],
            "compilation_cache_policy": "fresh_task_id_directory",
            "compilation_cache_directory": cache_text,
            "organizer_0590_reproduction_claimed": False,
            "submission_mutation_authorized": False,
        }
        write_json_durable(destination, row)
        return row
    except BaseException as error:
        write_json_durable(
            destination,
            identity
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "traceback": traceback.format_exc(),
            },
        )
        raise


def run_main(**task: object) -> None:
    row = run(**task)
    print(json.dumps(row, allow_nan=False, sort_keys=True), flush=True)
    sys.stdout.flush()
    os._exit(0)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--replicate", type=int, required=True)
    parser.add_argument("--arm", choices=protocol.STAGE_A_ARMS, required=True)
    parser.add_argument("--population-size", type=int, required=True)
    parser.add_argument("--expected-runtime", required=True)
    parser.add_argument("--expected-evaluator", required=True)
    parser.add_argument("--expected-base", required=True)
    parser.add_argument("--expected-fork", required=True)
    run_main(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()


__all__ = ["equal_evaluation_trace", "output_path", "run", "write_json_durable"]
