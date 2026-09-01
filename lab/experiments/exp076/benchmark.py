"""Zero-evaluation UIFO construction and state identity helpers."""

from __future__ import annotations

import hashlib
import json

import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem


def canonical_sha256(value: object) -> str:
    payload = json.dumps(value, allow_nan=False, separators=(",", ":"), sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()


def array_sha256(value: object) -> str:
    array = np.ascontiguousarray(np.asarray(value))
    digest = hashlib.sha256()
    digest.update(array.dtype.str.encode())
    digest.update(b"\0")
    digest.update(json.dumps(list(array.shape), separators=(",", ":")).encode())
    digest.update(b"\0")
    digest.update(array.tobytes())
    return digest.hexdigest()


def make_objective(topology_seed: int, seconds: int) -> Objective:
    return Objective(
        UIFOProblem(topology_seed=topology_seed),
        max_time=seconds,
        save=["batched_loss", "batched_is_feasible"],
        save_params_history=True,
        save_batched_params_history=True,
        verbose=0,
        display_mode="log",
    )


def base_hash(objective: Objective) -> str:
    return canonical_sha256(
        {
            "problem_spec": objective.problem_spec,
            "bounds": np.asarray(objective.bounds, dtype=np.float64).tolist(),
            "optimization_pairs": [list(pair) for pair in objective.optimization_pairs],
        }
    )


def initial_params(objective: Objective, optimizer_seed: int) -> np.ndarray:
    objective.set_space_mode(True)
    objective.set_seed(optimizer_seed)
    return np.asarray(objective.random_params_unbounded())


def task_identity(topology_seed: int, optimizer_seed: int, seconds: int) -> dict[str, object]:
    objective = make_objective(topology_seed, seconds)
    initial = initial_params(objective, optimizer_seed)
    if objective.eval_count != 0:
        raise RuntimeError("task identity probe evaluated the Objective")
    return {
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "base_hash": base_hash(objective),
        "fork_state_fingerprint": array_sha256(initial),
        "initial_shape": list(initial.shape),
        "initial_dtype": str(initial.dtype),
        "preclock_eval_count": int(objective.eval_count),
    }
