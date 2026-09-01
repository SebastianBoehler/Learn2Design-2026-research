"""Execute and durably persist one frozen EXP-072 task."""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from pathlib import Path

import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from . import protocol
from .identity import ROOT, require_source, sha256_bytes
from .optimizer import make_algorithm

RESULTS = ROOT / "run_data/exp072_parallel_adam/results"


def validate_task_identity(topology_seed: int, optimizer_seed: int, arm: str, seconds: int) -> None:
    stage = protocol.stage_for_seed(topology_seed)
    allowed = protocol.ARMS if stage == "A" else (protocol.CONTROL,) + protocol.CANDIDATES
    if not (
        optimizer_seed == protocol.OPTIMIZER_SEED and arm in allowed and seconds == protocol.task_seconds(topology_seed)
    ):
        raise ValueError("task is outside the frozen task matrix")


def finite_feasible_summary(loss_history, feasible_history) -> tuple[float | None, int, int]:
    best, feasible_count, recorded_count = math.inf, 0, 0
    for loss_entry, feasible_entry in zip(loss_history, feasible_history, strict=True):
        losses = np.asarray(loss_entry, dtype=np.float64).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        valid = np.isfinite(losses) & feasible
        feasible_count += int(valid.sum())
        recorded_count += int(losses.size)
        if valid.any():
            best = min(best, float(losses[valid].min()))
    return (best if math.isfinite(best) else None), feasible_count, recorded_count


def feasible_loss_curve(loss_history, feasible_history, time_steps, seconds: int) -> dict:
    events, best = [], math.inf
    for loss_entry, feasible_entry, time_entry in zip(loss_history, feasible_history, time_steps, strict=True):
        losses = np.asarray(loss_entry, dtype=np.float64).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        valid = np.isfinite(losses) & feasible
        if valid.any():
            best = min(best, float(losses[valid].min()))
        events.append((float(np.asarray(time_entry).reshape(-1)[-1]), best))
    curve = {}
    for fraction in protocol.CHECKPOINT_FRACTIONS:
        cutoff = math.inf if fraction == 1.0 else fraction * seconds
        eligible = [value for elapsed, value in events if elapsed <= cutoff]
        value = eligible[-1] if eligible else math.inf
        curve[f"{fraction:.2f}"] = value if math.isfinite(value) else None
    return curve


def _objective(topology_seed: int, seconds: int) -> Objective:
    return Objective(
        UIFOProblem(topology_seed=topology_seed),
        max_time=seconds,
        save=["batched_loss", "batched_is_feasible"],
        verbose=0,
        display_mode="log",
    )


def _base_hash(objective: Objective) -> str:
    identity = {
        "problem_spec": objective.problem_spec,
        "bounds": np.asarray(objective.bounds, dtype=np.float64).tolist(),
        "optimization_pairs": [list(pair) for pair in objective.optimization_pairs],
    }
    return sha256_bytes(json.dumps(identity, sort_keys=True, default=str).encode())


def _initial_params(objective: Objective, optimizer_seed: int) -> np.ndarray:
    objective.set_space_mode(True)
    objective.set_seed(optimizer_seed)
    return np.asarray(objective.random_params_unbounded(), dtype=np.float64)


def output_path(topology_seed: int, arm: str) -> Path:
    return RESULTS / f"topology{topology_seed}" / f"optimizer{protocol.OPTIMIZER_SEED}" / f"arm-{arm}.json"


def write_json_durable(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def run(topology_seed: int, optimizer_seed: int, seconds: int, arm: str) -> dict:
    validate_task_identity(topology_seed, optimizer_seed, arm, seconds)
    source = require_source()
    destination = output_path(topology_seed, arm)
    if destination.is_file():
        existing = json.loads(destination.read_text(encoding="utf-8"))
        if existing.get("campaign_source_fingerprint") != source:
            raise RuntimeError("existing result belongs to a different source")
        return existing
    identity = {
        "experiment": protocol.EXPERIMENT,
        "stage": protocol.stage_for_seed(topology_seed),
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "arm": arm,
        "budget_seconds": seconds,
        "campaign_source_fingerprint": source,
    }
    try:
        objective = _objective(topology_seed, seconds)
        initial = _initial_params(objective, optimizer_seed)
        algorithm = make_algorithm(arm)
        base_hash = _base_hash(objective)
        fork_hash = sha256_bytes(np.ascontiguousarray(initial).tobytes())
        started = time.monotonic()
        algorithm.optimize(objective, init_params=initial, random_seed=optimizer_seed)
        wall_seconds = time.monotonic() - started
        loss, feasible_count, recorded_count = finite_feasible_summary(
            objective.loss_history, objective.is_feasible_history
        )
        diagnostics = dict(algorithm.diagnostics)
        scored = float(objective.time_elapsed)
        row = identity | {
            "status": "success",
            "base_hash": base_hash,
            "fork_state_fingerprint": fork_hash,
            "preclock_eval_count": diagnostics.pop("preclock_eval_count"),
            "strict_clock_ok": scored >= seconds,
            "best_feasible_loss": loss,
            "retained_finite_feasible": loss is not None,
            "eval_count": int(objective.eval_count),
            "feasible_fraction": feasible_count / recorded_count if recorded_count else 0.0,
            "scored_seconds": scored,
            "wall_seconds": wall_seconds,
            "feasible_loss_curve": feasible_loss_curve(
                objective.loss_history, objective.is_feasible_history, objective.time_steps, seconds
            ),
            "algorithm_diagnostics": diagnostics,
            "accelerator": str(__import__("jax").devices()[0]),
            "publication_phase": "not_yet_published_post_score",
        }
        write_json_durable(destination, row)
        return row
    except BaseException as error:
        write_json_durable(
            destination,
            identity | {"status": "failed", "error_type": type(error).__name__, "error": str(error)},
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--seconds", type=int, required=True)
    parser.add_argument("--arm", choices=protocol.ARMS, required=True)
    print(json.dumps(run(**vars(parser.parse_args())), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
