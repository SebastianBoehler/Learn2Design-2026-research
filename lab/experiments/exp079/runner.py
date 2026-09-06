"""Execute one topology's five EXP-079 dynamic action-response tasks."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import time
import traceback

import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.active_trajectory.role_prior import apply_confident_role_prior_rescue, array_hash
from lab.campaigns.clock import start_strict_clock
from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance_v2 import (
    collect_runtime_provenance_v2,
    validate_runtime_provenance_v2,
)
from lab.experiments.exp078.landscape import action_point

from .features import directional_derivative, feasibility_boundary_distance
from .identity import public_contract_hash, require_source
from .inputs import load_exp078, load_fork, sha256_file
from .protocol import (
    ARTIFACT_SHA256, BUDGET_SECONDS, EXPERIMENT, LEARNING_RATE, OPTIMIZER_SEED,
    STARTS, TOPOLOGY_SEEDS, task_id,
)


def _objective(topology_seed: int, start_name: str) -> Objective:
    objective = Objective(UIFOProblem(topology_seed=topology_seed), max_time=BUDGET_SECONDS,
                          save=["batched_loss", "batched_is_feasible"], verbose=0,
                          display_mode="log")
    objective.set_space_mode(True)
    objective.algorithm_str = f"{EXPERIMENT}-{start_name}"
    objective.set_seed(OPTIMIZER_SEED)
    return objective


def _evaluate(objective: Objective, params: object):
    before = len(objective.loss_history)
    loss, grad = objective.value_and_grad(params)
    if len(objective.loss_history) == before:
        return None
    if len(objective.loss_history) != before + 1:
        raise RuntimeError("Objective did not record exactly one evaluation")
    feasible = bool(np.asarray(objective.is_feasible_history[-1]).reshape(-1)[-1])
    return float(np.asarray(loss)), jnp.asarray(grad), feasible, float(objective.time_elapsed)


def _static_observation(landscape: dict, alpha: float, beta: float) -> dict:
    return next(item for item in landscape["observations"]
                if item["alpha_archive"] == alpha and item["beta_rescue"] == beta)


def _run_start(
    topology_seed: int, start, source: str, landscape: dict, manifest: dict,
    current: np.ndarray, archive: np.ndarray, rescue: np.ndarray,
    runtime: dict, output: Path,
) -> dict:
    task = task_id(topology_seed, start.name)
    identity = {"schema_version": 1, "experiment": EXPERIMENT, "task_id": task,
                "topology_seed": topology_seed, "optimizer_seed": OPTIMIZER_SEED,
                "start_name": start.name, "budget_seconds": BUDGET_SECONDS,
                "campaign_source_fingerprint": source}
    trace: list[dict] = []
    try:
        params = jnp.asarray(action_point(current, archive, rescue,
                                          alpha=start.alpha_archive,
                                          beta=start.beta_rescue))
        static = _static_observation(landscape, start.alpha_archive, start.beta_rescue)
        if array_hash(params) != static["params_sha256"]:
            raise RuntimeError("start parameter identity mismatch")
        objective = _objective(topology_seed, start.name)
        if public_contract_hash(objective) != landscape["public_contract_sha256"]:
            raise RuntimeError("public Objective contract drift")
        transform = optax.chain(optax.clip_by_global_norm(1.0), optax.adam(LEARNING_RATE))
        state = transform.init(params)
        clock = start_strict_clock(objective)
        started = time.monotonic()
        best, first_feasible, start_features = math.inf, None, None
        while not objective.budget_exceeded:
            evaluated = _evaluate(objective, params)
            if evaluated is None:
                break
            loss, grad, feasible, elapsed = evaluated
            if not trace:
                if not math.isclose(loss, static["loss"], rel_tol=1e-8, abs_tol=1e-9):
                    raise RuntimeError("start loss replay mismatch")
                if feasible is not static["feasible"]:
                    raise RuntimeError("start feasibility replay mismatch")
                start_features = {
                    "loss": loss, "feasible": feasible,
                    "gradient_l2": float(np.linalg.norm(np.asarray(grad))),
                    "derivative_toward_archive": directional_derivative(grad, params, archive),
                    "derivative_toward_rescue": directional_derivative(grad, params, rescue),
                    "sampled_boundary_distance": feasibility_boundary_distance(
                        landscape["observations"], alpha_archive=start.alpha_archive,
                        beta_rescue=start.beta_rescue),
                }
            if feasible and math.isfinite(loss):
                best = min(best, loss)
                if first_feasible is None:
                    first_feasible = elapsed
            trace.append({"eval_count": int(objective.eval_count), "elapsed_seconds": elapsed,
                          "loss": loss if math.isfinite(loss) else None, "feasible": feasible,
                          "best_feasible_loss": best if math.isfinite(best) else None,
                          "params_sha256": array_hash(params)})
            updates, state = transform.update(grad, state, params)
            params = optax.apply_updates(params, updates)
        scored = float(objective.time_elapsed)
        if scored < BUDGET_SECONDS or int(objective.eval_count) != len(trace) or not trace:
            raise RuntimeError("incomplete equal-budget continuation")
        row = identity | {"status": "success", "base_hash": manifest["base_hash"],
                          "fork_state_fingerprint": manifest["state_fingerprint"],
                          "exp078_result_sha256": sha256_file(Path(landscape["_path"])),
                          "runtime_fingerprint": runtime["runtime_fingerprint"],
                          "evaluator_fingerprint": runtime["evaluator_fingerprint"],
                          "start_weights": {"current": 1-start.alpha_archive-start.beta_rescue,
                                            "archive": start.alpha_archive,
                                            "rescue": start.beta_rescue},
                          "start_features": start_features,
                          "preclock_eval_count": clock.preclock_eval_count,
                          "clock_events": list(clock.events), "eval_count": int(objective.eval_count),
                          "scored_seconds": scored, "wall_seconds": time.monotonic()-started,
                          "best_feasible_loss": best if math.isfinite(best) else None,
                          "time_to_first_feasible_seconds": first_feasible, "trace": trace,
                          "selector_training_authorized": False,
                          "submission_mutation_authorized": False}
        write_json_durable(output, row)
        return row
    except BaseException as error:
        failed = identity | {"status": "failed", "trace": trace,
                             "error_type": type(error).__name__, "error": str(error),
                             "traceback": traceback.format_exc(),
                             "submission_mutation_authorized": False}
        write_json_durable(output, failed)
        raise


def run_topology(topology_seed: int, source: str, fork_root: Path, exp078_root: Path,
                 artifact_path: Path, output_root: Path) -> list[dict]:
    if topology_seed not in TOPOLOGY_SEEDS:
        raise ValueError("topology is outside the frozen EXP-079 matrix")
    require_source(source)
    if sha256_file(artifact_path) != ARTIFACT_SHA256:
        raise RuntimeError("role-prior artifact fingerprint mismatch")
    path = exp078_root / f"topology{topology_seed}" / f"optimizer{OPTIMIZER_SEED}" / "landscape.json"
    landscape = load_exp078(path, topology_seed) | {"_path": str(path)}
    manifest, current, archive = load_fork(fork_root, topology_seed, landscape)
    probe = _objective(topology_seed, "identity-probe")
    rescue, replay = apply_confident_role_prior_rescue(
        probe, current, json.loads(artifact_path.read_text())
    )
    if array_hash(rescue) != landscape["rescue_replay"]["candidate_params_hash"]:
        raise RuntimeError("role-prior rescue identity drift")
    runtime = collect_runtime_provenance_v2()
    validate_runtime_provenance_v2(runtime)
    output_root.mkdir(parents=True, exist_ok=True)
    write_json_durable(output_root / "runtime.json", runtime | {"host_validation":
                       validate_runtime_provenance_v2(runtime)})
    return [_run_start(topology_seed, start, source, landscape, manifest, current, archive,
                       rescue, runtime, output_root / f"{start.name}.json") for start in STARTS]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--fork-root", type=Path, required=True)
    parser.add_argument("--exp078-root", type=Path, required=True)
    parser.add_argument("--artifact-path", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run_topology(**vars(args)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
