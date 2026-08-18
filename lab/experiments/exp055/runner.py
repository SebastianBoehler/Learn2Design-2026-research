"""Run one fail-closed EXP-055 prefix or common-state tail."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import time

import jax
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.campaigns.rows import RowExpectation, validate_row

from .checkpoint import array_hash, load, save
from .identity import require_expected_fingerprint, write_json
from .optimizer import make_transform, run_prefix, run_tail
from .protocol import (
    ARMS, CHECKPOINT_FRACTIONS, EXPERIMENT, OPTIMIZER_SEED, PREFIX_SECONDS,
    TAIL_SECONDS, TOPOLOGY_SEEDS, validate_task,
)
from .selector import select_action


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / ".weco/overnight_a100/exp055_selector_fork/results"


def _objective(topology_seed: int, seconds: int) -> Objective:
    return Objective(
        UIFOProblem(topology_seed=topology_seed), max_time=seconds,
        save=["batched_loss", "batched_is_feasible"], verbose=0, display_mode="log",
    )


def _configure_and_start(objective: Objective, optimizer_seed: int, algorithm: str) -> None:
    objective.set_space_mode(True)
    objective.algorithm_str = algorithm
    objective.set_seed(optimizer_seed)
    objective.start_logging()


def _curve(trace: list[dict], seconds: int, initial: float | None = None) -> dict:
    curve = {}
    for fraction in CHECKPOINT_FRACTIONS:
        cutoff = math.inf if fraction == 1.0 else fraction * seconds
        eligible = [
            row.get("best_feasible_loss")
            for row in trace if row["elapsed"] <= cutoff and row.get("best_feasible_loss") is not None
        ]
        value = eligible[-1] if eligible else initial
        curve[f"{fraction:.2f}"] = float(value) if value is not None else None
    return curve


def _finite_summary(objective: Objective) -> tuple[int, int]:
    feasible_count = recorded_count = 0
    for loss_entry, feasible_entry in zip(
        objective.loss_history, objective.is_feasible_history, strict=True
    ):
        losses = np.asarray(loss_entry, dtype=float).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        feasible_count += int((np.isfinite(losses) & feasible).sum())
        recorded_count += losses.size
    return feasible_count, recorded_count


def prefix_path(seed: int) -> Path:
    return RESULTS / f"topology{seed}" / f"optimizer{OPTIMIZER_SEED}" / "prefix.json"


def tail_path(seed: int, arm: str) -> Path:
    return prefix_path(seed).parent / f"tail-{arm}.json"


def _manifest(seed: int) -> dict:
    path = prefix_path(seed).parent / "fork_state/manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _expected(seed: int, arm: str | None, manifest: dict) -> RowExpectation:
    source = require_expected_fingerprint()
    spec = __import__("lab.campaigns.spec", fromlist=["ExperimentSpec"]).ExperimentSpec(
        experiment=EXPERIMENT, topology_seeds=TOPOLOGY_SEEDS, optimizer_seed=OPTIMIZER_SEED,
        arms=ARMS, prefix_seconds=PREFIX_SECONDS, tail_seconds=TAIL_SECONDS,
        expected_source_fingerprint=source,
    )
    if arm is None:
        return RowExpectation(
            experiment=EXPERIMENT, stage="prefix", topology_seed=seed,
            optimizer_seed=OPTIMIZER_SEED, arm=None, prefix_seconds=PREFIX_SECONDS,
            tail_seconds=None, campaign_source_fingerprint=source,
            base_hash=manifest["base_hash"],
            fork_state_fingerprint=manifest["state_fingerprint"],
        )
    return RowExpectation.for_tail(
        spec, topology_seed=seed, arm=arm, base_hash=manifest["base_hash"],
        fork_state_fingerprint=manifest["state_fingerprint"],
    )


def _load_reusable(path: Path, expected: RowExpectation) -> dict:
    row = json.loads(path.read_text(encoding="utf-8"))
    validate_row(row, expected)
    return row


def run_prefix_stage(seed: int, optimizer_seed: int) -> dict:
    validate_task(seed, optimizer_seed, ARMS[0])
    source = require_expected_fingerprint()
    output = prefix_path(seed)
    if output.is_file():
        return _load_reusable(output, _expected(seed, None, _manifest(seed)))
    objective = _objective(seed, PREFIX_SECONDS)
    _configure_and_start(objective, optimizer_seed, "exp055-incumbent-prefix")
    params = objective.random_params_unbounded(rng_key=jax.random.PRNGKey(optimizer_seed))
    base_hash = array_hash(params)
    started = time.monotonic()
    fork, trace = run_prefix(
        objective, params, source=source, topology_seed=seed,
        optimizer_seed=optimizer_seed, base_hash=base_hash,
    )
    manifest = save(output.parent / "fork_state", fork)
    feasible_count, recorded_count = _finite_summary(objective)
    expected = _expected(seed, None, manifest)
    row = expected.as_dict() | {
        "status": "success", "best_feasible_loss": float(fork.archive_loss),
        "strict_clock_ok": True, "clock_events": [
            "fixed_space_configuration", "start_logging", "target_base_generation",
            "target_state_initialization", "archive20_action", "fork_serialized",
        ],
        "eval_count": int(objective.eval_count),
        "feasible_fraction": feasible_count / recorded_count if recorded_count else 0.0,
        "scored_seconds": float(objective.time_elapsed),
        "wall_seconds": time.monotonic() - started,
        "fork_features": fork.features,
        "selector_action": select_action(fork.features),
        "feasible_loss_curve": _curve(trace, PREFIX_SECONDS, float(fork.archive_loss)),
        "diagnostic_trace": trace,
    }
    validate_row(row, expected)
    write_json(output, row)
    return row


def run_tail_stage(seed: int, optimizer_seed: int, arm: str) -> dict:
    validate_task(seed, optimizer_seed, arm)
    source = require_expected_fingerprint()
    manifest = _manifest(seed)
    expected = _expected(seed, arm, manifest)
    output = tail_path(seed, arm)
    if output.is_file():
        return _load_reusable(output, expected)
    objective = _objective(seed, TAIL_SECONDS)
    _configure_and_start(objective, optimizer_seed, f"exp055-{arm}")
    params = np.load(output.parent / "fork_state/params.npy", allow_pickle=False)
    fork = load(output.parent / "fork_state", make_transform().init(params))
    if fork.fingerprint != manifest["state_fingerprint"] or fork.campaign_source_fingerprint != source:
        raise RuntimeError("fork identity changed before tail execution")
    started = time.monotonic()
    tail, trace = run_tail(objective, fork, arm)
    feasible_count, recorded_count = _finite_summary(objective)
    row = expected.as_dict() | tail | {
        "status": "success", "strict_clock_ok": True,
        "clock_events": ["fixed_space_configuration", "start_logging", "fork_state_loaded"],
        "effective_budget_seconds": PREFIX_SECONDS + TAIL_SECONDS,
        "eval_count": int(objective.eval_count),
        "feasible_fraction": feasible_count / recorded_count if recorded_count else 0.0,
        "scored_seconds": float(objective.time_elapsed),
        "wall_seconds": time.monotonic() - started,
        "feasible_loss_curve": _curve(trace, TAIL_SECONDS, float(fork.archive_loss)),
        "diagnostic_trace": trace,
    }
    validate_row(row, expected)
    write_json(output, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prefix", "tail"))
    parser.add_argument("--topology-seed", type=int, choices=TOPOLOGY_SEEDS, required=True)
    parser.add_argument("--optimizer-seed", type=int, default=OPTIMIZER_SEED)
    parser.add_argument("--arm", choices=ARMS)
    args = parser.parse_args()
    if args.stage == "prefix":
        row = run_prefix_stage(args.topology_seed, args.optimizer_seed)
    else:
        if args.arm is None:
            parser.error("tail stage requires --arm")
        row = run_tail_stage(args.topology_seed, args.optimizer_seed, args.arm)
    print(json.dumps(row, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
