"""Execute and durably persist one frozen EXP-074 task."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.experiments.exp072.optimizer import make_algorithm as make_recovery_algorithm
from lab.experiments.exp072.runner import (
    _base_hash,
    _initial_params,
    feasible_loss_curve,
    finite_feasible_summary,
    write_json_durable,
)
from lab.experiments.exp073.optimizer import PopulationArchiveAdam

from . import protocol
from .identity import ROOT, require_source

RESULTS = ROOT / "run_data/exp074_detached_recovery/results"


def validate_task_identity(topology_seed: int, optimizer_seed: int, arm: str, seconds: int) -> str:
    recovery = (
        topology_seed == protocol.RECOVERY_TOPOLOGY_SEED
        and optimizer_seed == protocol.RECOVERY_OPTIMIZER_SEED
        and arm in (protocol.CONTROL, protocol.PARALLEL8)
        and seconds == protocol.RECOVERY_SECONDS
    )
    scaling = (
        topology_seed in protocol.SCALING_TOPOLOGY_SEEDS
        and optimizer_seed == protocol.SCALING_OPTIMIZER_SEED
        and arm in protocol.SCALING_ARMS
        and seconds == protocol.SCALING_SECONDS
    )
    if recovery:
        return protocol.RECOVERY_STAGE
    if scaling:
        return protocol.SCALING_STAGE
    raise ValueError("task is outside the frozen task matrix")


def output_path(topology_seed: int, optimizer_seed: int, arm: str) -> Path:
    return RESULTS / f"topology{topology_seed}" / f"optimizer{optimizer_seed}" / f"arm-{arm}.json"


def _objective(topology_seed: int, seconds: int) -> Objective:
    return Objective(
        UIFOProblem(topology_seed=topology_seed),
        max_time=seconds,
        save=["batched_loss", "batched_is_feasible"],
        verbose=0,
        display_mode="log",
    )


def _algorithm(stage: str, arm: str):
    if stage == protocol.RECOVERY_STAGE:
        return make_recovery_algorithm(arm)
    return PopulationArchiveAdam(protocol.population_for_arm(arm))


def run(topology_seed: int, optimizer_seed: int, seconds: int, arm: str) -> dict:
    stage = validate_task_identity(topology_seed, optimizer_seed, arm, seconds)
    source = require_source()
    destination = output_path(topology_seed, optimizer_seed, arm)
    if destination.is_file():
        existing = json.loads(destination.read_text(encoding="utf-8"))
        if existing.get("campaign_source_fingerprint") != source:
            raise RuntimeError("existing result belongs to a different source")
        return existing
    identity = {
        "experiment": protocol.EXPERIMENT,
        "stage": stage,
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "arm": arm,
        "budget_seconds": seconds,
        "campaign_source_fingerprint": source,
        "scientific_source_fingerprint": protocol.scientific_source_for_stage(stage),
    }
    try:
        objective = _objective(topology_seed, seconds)
        initial = _initial_params(objective, optimizer_seed)
        algorithm = _algorithm(stage, arm)
        base_hash = _base_hash(objective)
        fork_hash = hashlib.sha256(np.ascontiguousarray(initial).tobytes()).hexdigest()
        started = time.monotonic()
        algorithm.optimize(objective, init_params=initial, random_seed=optimizer_seed)
        wall_seconds = time.monotonic() - started
        loss, feasible_count, recorded_count = finite_feasible_summary(
            objective.loss_history, objective.is_feasible_history
        )
        diagnostics, scored = dict(algorithm.diagnostics), float(objective.time_elapsed)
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
                objective.loss_history,
                objective.is_feasible_history,
                objective.time_steps,
                seconds,
            ),
            "algorithm_diagnostics": diagnostics,
            "accelerator": str(__import__("jax").devices()[0]),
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
    from .gate import _validate_task_row

    _validate_task_row(row, require_source())
    sys.stdout.write(json.dumps(row, allow_nan=False, sort_keys=True) + "\n")
    sys.stdout.flush()
    os._exit(0)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--seconds", type=int, required=True)
    parser.add_argument("--arm", required=True)
    run_main(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()
