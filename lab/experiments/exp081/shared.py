"""Zero-evaluation Objective and identity helpers shared by EXP-081 tasks."""

from __future__ import annotations

import hashlib
import json

import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.campaigns.runtime_provenance import validate_runtime_provenance

from . import protocol


def make_objective() -> Objective:
    return Objective(
        UIFOProblem(topology_seed=protocol.TOPOLOGY_SEED),
        max_time=protocol.BUDGET_SECONDS,
        save=["batched_loss", "batched_is_feasible"],
        verbose=0,
        display_mode="log",
    )


def initial_params(objective: Objective) -> np.ndarray:
    if int(objective.eval_count) != 0:
        raise RuntimeError("Objective was evaluated before initial-state construction")
    objective.set_space_mode(True)
    objective.set_seed(protocol.OPTIMIZER_SEED)
    params = np.asarray(objective.random_params_unbounded(), dtype=np.float64)
    if int(objective.eval_count) != 0:
        raise RuntimeError("initial-state construction performed an Objective evaluation")
    return params


def base_hash(objective: Objective) -> str:
    identity = {
        "problem_spec": objective.problem_spec,
        "bounds": np.asarray(objective.bounds, dtype=np.float64).tolist(),
        "optimization_pairs": [list(pair) for pair in objective.optimization_pairs],
    }
    encoded = json.dumps(identity, sort_keys=True, default=str).encode()
    return hashlib.sha256(encoded).hexdigest()


def array_hash(value: object) -> str:
    array = np.ascontiguousarray(np.asarray(value, dtype=np.float64))
    return hashlib.sha256(array.tobytes()).hexdigest()


def objective_identity() -> tuple[Objective, np.ndarray, str, str]:
    objective = make_objective()
    params = initial_params(objective)
    return objective, params, base_hash(objective), array_hash(params)


def validate_execution_runtime(runtime: dict) -> None:
    """Validate the scientific runtime class without binding one physical GPU."""
    if not isinstance(runtime, dict):
        raise ValueError("EXP-081 runtime provenance must be an object")
    validate_runtime_provenance(runtime, expected_evaluator=protocol.EXPECTED_EVALUATOR)
    devices = runtime.get("jax", {}).get("devices", [])
    if (
        runtime.get("jax", {}).get("default_backend") != "gpu"
        or len(devices) != 1
        or devices[0].get("device_kind") != protocol.EXPECTED_DEVICE_KIND
    ):
        raise RuntimeError("EXP-081 requires one exact A100-PCIE-40GB GPU")
