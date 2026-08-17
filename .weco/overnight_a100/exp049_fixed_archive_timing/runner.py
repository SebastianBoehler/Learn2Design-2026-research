"""Run one isolated EXP-049 arm and durably persist strict raw JSON."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import time

import numpy as np

from dependency_loader import EXP046, add_exp046_dependencies
from fixed_timing_optimizer import make_algorithm
from protocol import ARMS, LEARNING_RATE, OPTIMIZER_SEED, SECONDS, TOPOLOGY_SEEDS
from strict_schema import strict_success_schema
from timing_validation import validate_result

add_exp046_dependencies()

from evidence_validation import load_json_strict


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MANIFEST_PATH = HERE / "expected_source.sha256"
CANONICAL_RESULTS_ROOT = HERE / "results"
SOURCE_PATHS = (
    HERE / "protocol.py",
    HERE / "dependency_loader.py",
    HERE / "fixed_timing_optimizer.py",
    HERE / "runner.py",
    HERE / "strict_schema.py",
    HERE / "summarize.py",
    HERE / "timing_validation.py",
    HERE / "validate_result.py",
    HERE / "run_arm.sh",
    HERE / "run_campaign.sh",
    EXP046 / "state_tools.py",
    EXP046 / "objective_factory.py",
    EXP046 / "evidence_validation.py",
    EXP046 / "gate_validation.py",
    HERE.parent / "runtime_metrics.py",
)


def campaign_source_fingerprint() -> str:
    digest = hashlib.sha256()
    for path in sorted(SOURCE_PATHS, key=str):
        if not path.is_file():
            raise RuntimeError(f"campaign source missing: {path}")
        digest.update(path.relative_to(REPO).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def frozen_source_fingerprint() -> str:
    value = MANIFEST_PATH.read_text(encoding="utf-8").strip()
    if len(value) != 64 or any(char not in "0123456789abcdef" for char in value):
        raise RuntimeError("frozen manifest is malformed")
    return value


def require_expected_fingerprint(caller_expected: str | None = None) -> str:
    expected = frozen_source_fingerprint()
    if caller_expected is not None and caller_expected != expected:
        raise RuntimeError("caller fingerprint differs from frozen manifest")
    actual = campaign_source_fingerprint()
    if actual != expected:
        raise RuntimeError(f"source differs from frozen manifest: {expected=} {actual=}")
    return actual


def validate_task_identity(*, topology_seed: int, optimizer_seed: int, arm: str, seconds: int) -> None:
    if not (
        topology_seed in TOPOLOGY_SEEDS
        and optimizer_seed == OPTIMIZER_SEED
        and arm in ARMS
        and seconds == SECONDS
    ):
        raise ValueError("task is outside the frozen task matrix")


def require_canonical_results_root(results_root: Path) -> Path:
    resolved = results_root.resolve()
    if resolved != CANONICAL_RESULTS_ROOT.resolve():
        raise ValueError("results root is outside the frozen canonical path")
    return resolved


def write_json_durable(output: Path, payload: dict) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.{os.getpid()}.tmp")
    try:
        with temporary.open("w", encoding="utf-8") as stream:
            json.dump(payload, stream, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, output)
    finally:
        if temporary.exists():
            temporary.unlink()


def output_path(root: Path, topology_seed: int, optimizer_seed: int, arm: str) -> Path:
    return root / f"topology{topology_seed}" / f"optimizer{optimizer_seed}" / f"arm-{arm}.json"


def _finite_feasible_summary(objective) -> tuple[float | None, int, int]:
    best = math.inf
    feasible_count = recorded_count = 0
    for loss_entry, feasible_entry in zip(
        objective.loss_history, objective.is_feasible_history, strict=True
    ):
        losses = np.asarray(loss_entry, dtype=float).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        valid = np.isfinite(losses) & feasible
        feasible_count += int(valid.sum())
        recorded_count += losses.size
        if valid.any():
            best = min(best, float(losses[valid].min()))
    return (best if math.isfinite(best) else None), feasible_count, recorded_count


def run(*, topology_seed: int, optimizer_seed: int, seconds: int, arm: str, results_root: Path) -> dict:
    validate_task_identity(
        topology_seed=topology_seed,
        optimizer_seed=optimizer_seed,
        arm=arm,
        seconds=seconds,
    )
    root = require_canonical_results_root(results_root)
    expected = frozen_source_fingerprint()
    actual = require_expected_fingerprint()
    output = output_path(root, topology_seed, optimizer_seed, arm)
    if output.is_file():
        row = load_json_strict(output)
        if not strict_success_schema(row):
            raise RuntimeError("existing result violates strict EXP-049 schema")
        validate_result(row, topology_seed=topology_seed, arm=arm, expected=expected)
        return row

    identity = {
        "experiment": "EXP-049-fixed-archive-timing",
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "arm": arm,
        "budget_seconds": seconds,
        "campaign_source_fingerprint": actual,
        "expected_source_fingerprint": expected,
    }
    try:
        from objective_factory import build_objective, feasible_loss_curve
        from runtime_metrics import accelerator_memory_metrics

        objective = build_objective(topology_seed, seconds)
        algorithm = make_algorithm(arm)
        started = time.monotonic()
        algorithm.optimize(objective, optimizer_seed=optimizer_seed, learning_rate=LEARNING_RATE)
        wall_seconds = time.monotonic() - started
        loss, feasible_count, recorded_count = _finite_feasible_summary(objective)
        scored = float(objective.time_elapsed)
        archive_loss = algorithm.best_feasible_loss if math.isfinite(algorithm.best_feasible_loss) else None
        result = {
            **identity,
            "status": "success",
            "evidence_class": "submission-clock fresh-topology fixed timing screen",
            "learning_rate": LEARNING_RATE,
            "space": "unbounded-sigmoid",
            "strict_clock_valid": algorithm.clock_events
            == [
                "problem_independent_transform",
                "fixed_space_configuration",
                "start_logging",
                "target_base_generation",
                "target_state_initialization",
            ],
            "clock_events": algorithm.clock_events,
            "base_hash": algorithm.base_hash,
            "best_feasible_loss": loss,
            "retained_finite_feasible": loss is not None,
            "archive_best_feasible_loss": archive_loss,
            "archive_hash": algorithm.best_feasible_hash,
            "archive_matches_history": loss == archive_loss,
            "eval_count": int(objective.eval_count),
            "feasible_fraction": feasible_count / recorded_count if recorded_count else 0.0,
            "scored_seconds": scored,
            "wall_seconds": wall_seconds,
            "evals_per_scored_second": int(objective.eval_count) / scored if scored else 0.0,
            "feasible_loss_curve": feasible_loss_curve(
                objective.loss_history,
                objective.is_feasible_history,
                objective.time_steps,
                seconds,
            ),
            "reset_events": algorithm.reset_events,
            "diagnostic_trace": algorithm.trace,
            **accelerator_memory_metrics(),
        }
        write_json_durable(output, result)
        return result
    except Exception as exc:
        write_json_durable(
            output,
            {**identity, "status": "failed", "error_type": type(exc).__name__, "error": str(exc)},
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--seconds", type=int, required=True)
    parser.add_argument("--arm", choices=ARMS, required=True)
    parser.add_argument("--results-root", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(**vars(args)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
