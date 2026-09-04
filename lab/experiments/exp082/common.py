"""Objective, trace, and identity helpers for EXP-082."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math

import jax
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from .identity import require_control_source


def make_objective(topology: int, optimizer_seed: int, seconds: int, label: str) -> Objective:
    objective = Objective(
        UIFOProblem(topology_seed=topology),
        max_time=seconds,
        save=["batched_loss", "batched_is_feasible"],
        verbose=0,
        display_mode="log",
    )
    objective.set_space_mode(True)
    objective.set_seed(optimizer_seed)
    objective.algorithm_str = label
    return objective


def initial_params(objective: Objective) -> np.ndarray:
    if int(objective.eval_count) != 0:
        raise RuntimeError("initial-state construction must be zero evaluation")
    params = np.asarray(objective.random_params_unbounded(), dtype=np.float64)
    if int(objective.eval_count) != 0:
        raise RuntimeError("initial-state construction evaluated the Objective")
    return params


def array_hash(value: object) -> str:
    array = np.ascontiguousarray(np.asarray(value, dtype=np.float64))
    return hashlib.sha256(array.tobytes()).hexdigest()


def base_hash(objective: Objective) -> str:
    identity = {
        "problem_spec": objective.problem_spec,
        "bounds": np.asarray(objective.bounds, dtype=np.float64).tolist(),
        "optimization_pairs": [list(pair) for pair in objective.optimization_pairs],
    }
    return hashlib.sha256(json.dumps(identity, sort_keys=True, default=str).encode()).hexdigest()


def load_control():
    source = require_control_source()
    spec = importlib.util.spec_from_file_location("exp082_submission48", source)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load exact submission-48 control")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.MyAlgorithm()


def finite_feasible(loss: object, feasible: object) -> tuple[float, bool]:
    value = float(np.asarray(loss).reshape(-1)[-1])
    valid = bool(np.asarray(feasible).reshape(-1)[-1]) and math.isfinite(value)
    return value, valid


def trace(objective: Objective, inherited_best: float = math.inf) -> list[dict]:
    rows, best = [], inherited_best
    for index, (loss_entry, feasible_entry, time_entry) in enumerate(
        zip(objective.loss_history, objective.is_feasible_history, objective.time_steps, strict=True),
        start=1,
    ):
        losses = np.asarray(loss_entry, dtype=np.float64).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        if losses.size != 1 or feasible.size != 1:
            raise RuntimeError("EXP-082 requires scalar trace events")
        value, valid = float(losses[0]), bool(feasible[0]) and math.isfinite(float(losses[0]))
        if valid:
            best = min(best, value)
        rows.append(
            {
                "eval_count": index,
                "elapsed_seconds": float(np.asarray(time_entry).reshape(-1)[-1]),
                "loss": value if math.isfinite(value) else None,
                "feasible": valid,
                "best_feasible_loss": best if math.isfinite(best) else None,
            }
        )
    return rows


def tree_is_finite(value: object) -> bool:
    return all(np.isfinite(np.asarray(leaf)).all() for leaf in jax.tree.leaves(value))
