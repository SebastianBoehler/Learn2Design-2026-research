"""Run one frozen EXP-051 arm and persist authoritative strict-clock JSON."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import time

import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from optimizer import make_algorithm
from protocol import ARMS, CHECKPOINT_FRACTIONS, OPTIMIZER_SEED, SECONDS, TOPOLOGY_SEEDS


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RESULTS = HERE / "results"
MANIFEST = HERE / "expected_source.sha256"
SOURCE_PATHS = tuple(sorted(HERE.glob("*.py"))) + tuple(sorted(HERE.glob("*.sh"))) + (
    HERE / "preregistration_snapshot.md",
    HERE.parent / "submission_candidate_archive20_archive60" / "submission.py",
)


def campaign_source_fingerprint() -> str:
    digest = hashlib.sha256()
    for path in sorted(SOURCE_PATHS, key=str):
        relative = path.relative_to(REPO).as_posix()
        digest.update(relative.encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def require_expected_fingerprint() -> str:
    expected = MANIFEST.read_text(encoding="utf-8").strip()
    actual = campaign_source_fingerprint()
    if expected != actual:
        raise RuntimeError(f"source fingerprint mismatch: expected={expected} actual={actual}")
    return actual


def validate_task_identity(*, topology_seed: int, optimizer_seed: int, arm: str, seconds: int) -> None:
    if not (
        topology_seed in TOPOLOGY_SEEDS
        and optimizer_seed == OPTIMIZER_SEED
        and arm in ARMS
        and seconds == SECONDS
    ):
        raise ValueError("task is outside the frozen task matrix")


def feasible_loss_curve(loss_history, feasible_history, time_steps, budget_seconds: float) -> dict:
    events: list[tuple[float, float]] = []
    best = math.inf
    for losses_entry, feasible_entry, time_entry in zip(
        loss_history, feasible_history, time_steps, strict=True
    ):
        losses = np.asarray(losses_entry, dtype=float).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        valid = np.isfinite(losses) & feasible
        if valid.any():
            best = min(best, float(losses[valid].min()))
        events.append((float(np.asarray(time_entry).reshape(-1)[-1]), best))
    curve = {}
    for fraction in CHECKPOINT_FRACTIONS:
        cutoff = math.inf if fraction >= 1.0 else fraction * budget_seconds
        eligible = [value for elapsed, value in events if elapsed <= cutoff]
        value = eligible[-1] if eligible else math.inf
        curve[f"{fraction:.2f}"] = value if math.isfinite(value) else None
    return curve


def finite_feasible_summary(objective) -> tuple[float | None, int, int]:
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


def output_path(topology_seed: int, arm: str) -> Path:
    return RESULTS / f"topology{topology_seed}" / f"optimizer{OPTIMIZER_SEED}" / f"arm-{arm}.json"


def write_json_durable(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def run(*, topology_seed: int, optimizer_seed: int, seconds: int, arm: str) -> dict:
    validate_task_identity(
        topology_seed=topology_seed, optimizer_seed=optimizer_seed, arm=arm, seconds=seconds
    )
    fingerprint = require_expected_fingerprint()
    output = output_path(topology_seed, arm)
    if output.is_file():
        return json.loads(output.read_text(encoding="utf-8"))
    identity = {
        "experiment": "EXP-051-submission-vs-adam",
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "arm": arm,
        "budget_seconds": seconds,
        "campaign_source_fingerprint": fingerprint,
    }
    try:
        objective = Objective(
            UIFOProblem(topology_seed=topology_seed),
            max_time=seconds,
            save=["batched_loss", "batched_is_feasible"],
            verbose=0,
            display_mode="log",
        )
        algorithm = make_algorithm(arm)
        started = time.monotonic()
        algorithm.optimize(objective, random_seed=optimizer_seed)
        wall_seconds = time.monotonic() - started
        loss, feasible_count, recorded_count = finite_feasible_summary(objective)
        scored = float(objective.time_elapsed)
        row = {
            **identity,
            "status": "success",
            "best_feasible_loss": loss,
            "retained_finite_feasible": loss is not None,
            "eval_count": int(objective.eval_count),
            "feasible_fraction": feasible_count / recorded_count if recorded_count else 0.0,
            "scored_seconds": scored,
            "wall_seconds": wall_seconds,
            "feasible_loss_curve": feasible_loss_curve(
                objective.loss_history, objective.is_feasible_history, objective.time_steps, seconds
            ),
            "publication_phase": "not_yet_published_post_score",
        }
        write_json_durable(output, row)
        return row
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
    args = parser.parse_args()
    print(json.dumps(run(**vars(args)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
