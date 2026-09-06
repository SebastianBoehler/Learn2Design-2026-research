"""Run one fingerprinted EXP-078 topology through the public Objective API."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import time
import traceback

import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.active_trajectory.role_prior import apply_confident_role_prior_rescue, array_hash
from lab.campaigns.clock import start_strict_clock
from lab.campaigns.durable_json import write_json_durable

from .gates import check_center_replay
from .identity import problem_hash, public_contract_hash, require_source
from .landscape import action_point, simplex_grid
from .protocol import EXPERIMENT, MAX_SECONDS, OPTIMIZER_SEED, row


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_inputs(root: Path, topology_seed: int) -> tuple[dict, np.ndarray, np.ndarray, np.ndarray]:
    directory = root / f"topology{topology_seed}" / f"optimizer{OPTIMIZER_SEED}" / "fork_state"
    manifest = json.loads((directory / "manifest.json").read_text())
    expected = row(topology_seed)
    if (manifest.get("topology_seed"), manifest.get("optimizer_seed")) != (topology_seed, OPTIMIZER_SEED):
        raise RuntimeError("fork seed identity mismatch")
    if manifest.get("base_hash") != expected["base_hash"]:
        raise RuntimeError("fork base identity mismatch")
    entries = {item["name"]: item for item in manifest["files"]}
    arrays = []
    for name in ("params.npy", "archive_params.npy", "grad.npy"):
        path = directory / name
        entry = entries[name]
        if _sha(path) != entry["sha256"]:
            raise RuntimeError(f"fork file hash mismatch: {name}")
        value = np.load(path, allow_pickle=False)
        if list(value.shape) != entry["shape"] or str(value.dtype) != entry["dtype"]:
            raise RuntimeError(f"fork array contract mismatch: {name}")
        arrays.append(np.asarray(value, dtype=np.float64).reshape(-1))
    if len({value.shape for value in arrays}) != 1:
        raise RuntimeError("fork arrays differ in shape")
    return manifest, arrays[0], arrays[1], arrays[2]


def _objective(topology_seed: int) -> Objective:
    objective = Objective(UIFOProblem(topology_seed=topology_seed), max_time=MAX_SECONDS,
                          save=["batched_loss", "batched_is_feasible"], verbose=0,
                          display_mode="log")
    objective.set_space_mode(True)
    objective.algorithm_str = EXPERIMENT
    objective.set_seed(OPTIMIZER_SEED)
    return objective


def _evaluate(objective: Objective, params: np.ndarray) -> tuple[float, np.ndarray, bool]:
    before = len(objective.loss_history)
    loss, grad = objective.value_and_grad(params)
    if len(objective.loss_history) != before + 1:
        raise RuntimeError("Objective failed to record exactly one evaluation")
    feasible = bool(np.asarray(objective.is_feasible_history[-1]).reshape(-1)[-1])
    return float(np.asarray(loss)), np.asarray(grad, dtype=np.float64).reshape(-1), feasible


def run(topology_seed: int, source: str, input_root: Path, artifact_path: Path,
        output: Path) -> dict:
    identity = {"schema_version": 1, "experiment": EXPERIMENT,
                "topology_seed": topology_seed, "optimizer_seed": OPTIMIZER_SEED,
                "campaign_source_fingerprint": source}
    observations: list[dict] = []
    try:
        require_source(source)
        manifest, current, archive, archived_grad = _load_inputs(input_root, topology_seed)
        artifact = json.loads(artifact_path.read_text())
        objective = _objective(topology_seed)
        if problem_hash(objective) != manifest["problem_spec_sha256"]:
            raise RuntimeError("problem specification drift")
        if public_contract_hash(objective) != manifest["public_contract_sha256"]:
            raise RuntimeError("public Objective contract drift")
        rescue, rescue_replay = apply_confident_role_prior_rescue(objective, current, artifact)
        expected = row(topology_seed)
        if array_hash(rescue) != expected["expected_rescue_hash"]:
            raise RuntimeError("role-prior rescue identity drift")
        replay_objective = _objective(topology_seed)
        if (problem_hash(replay_objective), public_contract_hash(replay_objective)) != (
            manifest["problem_spec_sha256"], manifest["public_contract_sha256"]
        ):
            raise RuntimeError("independent replay Objective identity drift")
        replay_clock = start_strict_clock(replay_objective)
        replay_loss, replay_grad, replay_feasible = _evaluate(replay_objective, current)
        clock = start_strict_clock(objective)
        started = time.monotonic()
        for index, (alpha, beta) in enumerate(simplex_grid()):
            params = action_point(current, archive, rescue, alpha=alpha, beta=beta)
            loss, grad, feasible = _evaluate(objective, params)
            observations.append({"index": index, "alpha_archive": alpha, "beta_rescue": beta,
                                 "weight_current": 1.0 - alpha - beta, "loss": loss,
                                 "delta_from_center": loss - replay_loss,
                                 "feasible": feasible, "gradient_l2": float(np.linalg.norm(grad)),
                                 "params_sha256": array_hash(params), "gradient_sha256": array_hash(grad)})
            if index == 0:
                check_center_replay(observed_loss=loss, observed_feasible=feasible,
                                    observed_grad=grad, expected_loss=replay_loss,
                                    expected_feasible=replay_feasible, expected_grad=replay_grad)
        if int(objective.eval_count) != len(observations) or len(observations) != 15:
            raise RuntimeError("incomplete landscape grid")
        result = identity | {"status": "success", "base_hash": manifest["base_hash"],
                             "fork_state_fingerprint": manifest["state_fingerprint"],
                             "problem_spec_sha256": manifest["problem_spec_sha256"],
                             "public_contract_sha256": manifest["public_contract_sha256"],
                             "artifact_sha256": _sha(artifact_path),
                             "archived_gradient_sha256": array_hash(archived_grad),
                             "rescue_replay": rescue_replay,
                             "independent_center_replay": {"loss": replay_loss,
                                 "feasible": replay_feasible,
                                 "gradient_sha256": array_hash(replay_grad),
                                 "preclock_eval_count": replay_clock.preclock_eval_count,
                                 "clock_events": list(replay_clock.events)},
                             "preclock_eval_count": clock.preclock_eval_count,
                             "clock_events": list(clock.events), "eval_count": int(objective.eval_count),
                             "scored_seconds": float(objective.time_elapsed),
                             "wall_seconds": time.monotonic() - started,
                             "observations": observations,
                             "submission_mutation_authorized": False,
                             "selector_training_authorized": False}
        write_json_durable(output, result)
        return result
    except BaseException as error:
        failed = identity | {"status": "failed", "observations": observations,
                             "error_type": type(error).__name__, "error": str(error),
                             "traceback": traceback.format_exc(),
                             "submission_mutation_authorized": False}
        write_json_durable(output, failed)
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--artifact-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(**vars(args)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
