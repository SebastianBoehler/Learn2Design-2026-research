"""Run the eight frozen EXP-080 action/state tasks sequentially."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import time
import traceback

import jax
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.active_trajectory.checkpoint import array_hash
from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import (
    canonical_fingerprint,
    collect_runtime_provenance,
    validate_runtime_provenance,
)

from .identity import require_source
from .inputs import load_historical_inputs, make_transform
from .protocol import (
    BUDGET_SECONDS,
    EXPERIMENT,
    FORK_MANIFEST_SHA256,
    HISTORICAL_TAIL_SHA256,
    OPTIMIZER_SEED,
    task_id,
    task_matrix,
)


EXPECTED_GPU = "NVIDIA A100-SXM4-80GB"


def _tree_hash(tree: object) -> str:
    leaves = []
    for value in jax.tree.leaves(tree):
        array = np.ascontiguousarray(np.asarray(value))
        leaves.append({
            "dtype": str(array.dtype), "shape": list(array.shape),
            "sha256": hashlib.sha256(array.tobytes()).hexdigest(),
        })
    return canonical_fingerprint(leaves)


def _validate_a100_runtime(runtime: dict) -> dict:
    validate_runtime_provenance(runtime)
    jax_row = runtime["jax"]
    devices = jax_row.get("devices", [])
    errors = []
    if jax_row.get("default_backend") != "gpu":
        errors.append("default_backend")
    if jax_row.get("enable_x64") is not True:
        errors.append("jax_enable_x64")
    if len(devices) != 1 or devices[0].get("device_kind") != EXPECTED_GPU:
        errors.append("gpu_device")
    if not str(runtime.get("nvidia_smi", "")).startswith(EXPECTED_GPU + ", GPU-"):
        errors.append("nvidia_smi")
    if errors:
        raise RuntimeError(f"EXP-080 requires one exact x64 A100 runtime: {errors}")
    return {"expected_gpu": EXPECTED_GPU, "blocking_match": True}


def _objective(topology: int, action: str, state_mode: str) -> Objective:
    objective = Objective(
        UIFOProblem(topology_seed=topology), max_time=BUDGET_SECONDS,
        save=["batched_loss", "batched_is_feasible"], verbose=0, display_mode="log",
    )
    objective.set_space_mode(True)
    objective.set_seed(OPTIMIZER_SEED)
    objective.algorithm_str = f"{EXPERIMENT}-{action}-{state_mode}"
    return objective


def _start_clock(objective: Objective) -> tuple[int, tuple[str, str]]:
    if objective.eval_count != 0:
        raise RuntimeError("pre-clock evaluation count must start at zero")
    objective.warmup_value_and_grad_aux()
    if objective.eval_count != 0:
        raise RuntimeError("public aux warmup performed an evaluation")
    objective.start_logging()
    return 0, ("objective_aux_warmup", "start_logging")


def _evaluate(objective: Objective, params: object) -> tuple[float, jax.Array, bool] | None:
    before = len(objective.loss_history)
    loss, grad, aux = objective.value_and_grad_aux(params)
    if len(objective.loss_history) == before:
        return None
    if len(objective.loss_history) != before + 1:
        raise RuntimeError("Objective did not record exactly one evaluation")
    feasible = bool(np.asarray(aux["is_feasible"]).reshape(-1)[-1])
    return float(np.asarray(loss)), jnp.asarray(grad), feasible


def _existing(path: Path, identity: dict) -> dict | None:
    if not path.is_file():
        return None
    row = json.loads(path.read_text())
    if row.get("status") != "success" or any(row.get(key) != value for key, value in identity.items()):
        raise RuntimeError(f"existing task is not reusable: {path}")
    return row


def _run_task(
    topology: int, action: str, state_mode: str, source: str, runtime: dict,
    inputs: dict, output: Path,
) -> dict:
    task = task_id(topology, action, state_mode)
    identity = {
        "schema_version": 1, "experiment": EXPERIMENT, "task_id": task,
        "topology_seed": topology, "optimizer_seed": OPTIMIZER_SEED,
        "action": action, "state_mode": state_mode,
        "budget_seconds": BUDGET_SECONDS, "campaign_source_fingerprint": source,
    }
    previous = _existing(output, identity)
    if previous is not None:
        return previous
    trace: list[dict] = []
    try:
        params = jnp.asarray(inputs["action_params"][action])
        transform = make_transform()
        fork_state = inputs["optimizer_state"]
        state = transform.init(params) if state_mode == "reset" else fork_state
        fork_state_hash, initial_state_hash = _tree_hash(fork_state), _tree_hash(state)
        if state_mode == "reset" and initial_state_hash == fork_state_hash:
            raise RuntimeError("reset state unexpectedly equals retained fork state")
        if state_mode == "retained" and initial_state_hash != fork_state_hash:
            raise RuntimeError("retained state differs from the fork state")
        objective = _objective(topology, action, state_mode)
        preclock, clock_events = _start_clock(objective)
        started = time.monotonic()
        best = float(inputs["archive_loss"])
        tail_best = math.inf
        first_postfork_best = None
        while not objective.budget_exceeded:
            evaluated = _evaluate(objective, params)
            if evaluated is None:
                break
            loss, grad, feasible = evaluated
            finite_feasible = feasible and math.isfinite(loss)
            if finite_feasible:
                tail_best = min(tail_best, loss)
                if loss < best:
                    best = loss
                    if first_postfork_best is None:
                        first_postfork_best = float(objective.time_elapsed)
            trace.append({
                "eval_count": int(objective.eval_count),
                "elapsed_seconds": float(objective.time_elapsed),
                "loss": loss if math.isfinite(loss) else None,
                "feasible": finite_feasible,
                "best_feasible_loss": best,
                "params_sha256": array_hash(params),
            })
            if not all(np.isfinite(np.asarray(leaf)).all() for leaf in jax.tree.leaves(grad)):
                raise RuntimeError("non-finite gradient")
            updates, state = transform.update(grad, state, params)
            params = optax.apply_updates(params, updates)
        scored = float(objective.time_elapsed)
        if scored < BUDGET_SECONDS or int(objective.eval_count) != len(trace) or not trace:
            raise RuntimeError("incomplete equal-budget task")
        row = identity | {
            "status": "success", "base_hash": inputs["manifest"]["base_hash"],
            "fork_state_fingerprint": inputs["fork_state_fingerprint"],
            "fork_manifest_sha256": FORK_MANIFEST_SHA256[topology],
            "historical_tail_sha256": HISTORICAL_TAIL_SHA256[(topology, action)],
            "historical_best_feasible_loss": inputs["historical_best_losses"][action],
            "action_params_sha256": inputs["action_params_hashes"][action],
            "fork_optimizer_state_sha256": fork_state_hash,
            "initial_optimizer_state_sha256": initial_state_hash,
            "runtime_fingerprint": runtime["runtime_fingerprint"],
            "evaluator_fingerprint": runtime["evaluator_fingerprint"],
            "preclock_eval_count": preclock, "clock_events": list(clock_events),
            "eval_count": int(objective.eval_count), "scored_seconds": scored,
            "wall_seconds": time.monotonic() - started,
            "fork_best_feasible_loss": inputs["archive_loss"],
            "tail_best_feasible_loss": tail_best if math.isfinite(tail_best) else None,
            "best_feasible_loss": best,
            "post_fork_new_best": best < inputs["archive_loss"],
            "time_to_first_postfork_best_seconds": first_postfork_best,
            "trace": trace, "selector_training_authorized": False,
            "submission_mutation_authorized": False,
        }
        write_json_durable(output, row)
        return row
    except BaseException as error:
        failed = identity | {
            "status": "failed", "trace": trace, "error_type": type(error).__name__,
            "error": str(error), "traceback": traceback.format_exc(),
            "submission_mutation_authorized": False,
        }
        write_json_durable(output, failed)
        raise


def run(source: str, output_root: Path) -> list[dict]:
    source = require_source(source)
    runtime = collect_runtime_provenance()
    host_validation = _validate_a100_runtime(runtime)
    write_json_durable(output_root / "runtime.json", runtime | {"host_validation": host_validation})
    rows = []
    cached_inputs = {topology: load_historical_inputs(topology) for topology in (174, 176)}
    for topology, action, state_mode in task_matrix():
        directory = output_root / f"topology{topology}" / f"optimizer{OPTIMIZER_SEED}"
        rows.append(_run_task(
            topology, action, state_mode, source, runtime, cached_inputs[topology],
            directory / f"{action}-{state_mode}.json",
        ))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    rows = run(args.source, args.output_root)
    print(json.dumps({"status": "success", "tasks": len(rows)}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
