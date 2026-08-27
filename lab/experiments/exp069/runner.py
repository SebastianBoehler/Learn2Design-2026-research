"""Run one strict-clock shared prefix or action tail for EXP-069."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import time

import jax
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.active_trajectory.checkpoint import (
    array_hash,
    load_checkpoint,
    save_checkpoint,
)
from lab.active_trajectory.protocol import ARCHIVE_RESET, ROLE_PRIOR_RESCUE
from lab.active_trajectory.role_prior import (
    apply_confident_role_prior_rescue,
    array_hash as replay_hash,
)
from lab.active_trajectory.runtime import (
    make_transform,
    run_action_window,
    run_archive_refinement,
    run_prefix,
)
from lab.campaigns.clock import start_strict_clock

from .cache import configure as configure_cache
from .evidence import load_artifact, load_prefix, require_duration, require_existing_tail
from .identity import problem_hash, public_contract_hash, require_source, sha256_file
from .io import read_json, write_json
from .protocol import (
    ARTIFACT_SHA256,
    DATASET_SHA256,
    EXPERIMENT,
    MICRO_WINDOW_SECONDS,
    OPTIMIZER_SEED,
    PREFIX_SECONDS,
    TAIL_SECONDS,
    TOTAL_SECONDS,
    arm_order,
    trajectory_for_arm,
    validate_task,
)
from .validation import validate_tail_replay


ROOT = Path(__file__).resolve().parents[3]
RUN_ROOT = ROOT / "run_data/exp069s_action_viability"
ARTIFACT = RUN_ROOT / "frozen_exp060_role_prior.json"
RESULTS = RUN_ROOT / "results"
CACHE = RUN_ROOT / "jax_compilation_cache"


def _artifact() -> dict:
    return load_artifact(ARTIFACT, sha256_file)


def _objective(seed: int, seconds: int, algorithm: str) -> Objective:
    objective = Objective(
        UIFOProblem(topology_seed=seed),
        max_time=seconds,
        save=["batched_loss", "batched_is_feasible"],
        verbose=0,
        display_mode="log",
    )
    objective.set_space_mode(True)
    objective.algorithm_str = algorithm
    objective.set_seed(OPTIMIZER_SEED)
    return objective


def _directory(seed: int) -> Path:
    return RESULTS / f"topology{seed}" / f"optimizer{OPTIMIZER_SEED}"


def _identity(seed: int, source: str, manifest: dict, objective: object) -> dict:
    return {
        "experiment": EXPERIMENT,
        "topology_seed": seed,
        "optimizer_seed": OPTIMIZER_SEED,
        "campaign_source_fingerprint": source,
        "artifact_sha256": ARTIFACT_SHA256,
        "dataset_sha256": DATASET_SHA256,
        "problem_spec_sha256": problem_hash(objective),
        "public_contract_sha256": public_contract_hash(objective),
        "base_hash": manifest["base_hash"],
        "fork_state_fingerprint": manifest["state_fingerprint"],
    }


def run_prefix_stage(seed: int, source: str) -> dict:
    validate_task(seed, OPTIMIZER_SEED)
    cache = configure_cache(CACHE)
    source = require_source(source)
    _artifact()
    directory = _directory(seed)
    fork_path = directory / "fork_state"
    if (directory / "prefix.json").is_file():
        manifest = read_json(fork_path / "manifest.json")
        params = np.load(fork_path / "params.npy", allow_pickle=False)
        load_checkpoint(fork_path, make_transform().init(params))
        return load_prefix(directory / "prefix.json", source, manifest)
    if directory.exists():
        raise RuntimeError("result directory exists without a validated prefix")
    objective = _objective(seed, PREFIX_SECONDS, f"{EXPERIMENT}-prefix")
    params = objective.random_params_unbounded(rng_key=jax.random.PRNGKey(OPTIMIZER_SEED))
    base_hash = array_hash(params)
    warmup_started = time.monotonic()
    clock = start_strict_clock(objective)
    warmup_seconds = time.monotonic() - warmup_started
    scored_started = time.monotonic()
    checkpoint, trace = run_prefix(
        objective,
        params,
        source=source,
        topology_seed=seed,
        optimizer_seed=OPTIMIZER_SEED,
        base_hash=base_hash,
        total_scored_seconds=TOTAL_SECONDS,
    )
    directory.parent.mkdir(parents=True, exist_ok=True)
    temporary = directory.parent / f".{directory.name}.prefix-{os.getpid()}"
    temporary.mkdir(exist_ok=False)
    try:
        manifest = save_checkpoint(temporary / "fork_state", checkpoint)
        identity = _identity(seed, source, manifest, objective)
        row = identity | {
            "stage": "prefix",
            "arm": None,
            "status": "success",
            "strict_clock_ok": clock.preclock_eval_count == 0,
            "preclock_eval_count": clock.preclock_eval_count,
            "prefix_seconds": PREFIX_SECONDS,
            "tail_seconds": None,
            "best_feasible_loss": float(checkpoint.archive_loss),
            "scored_seconds": float(objective.time_elapsed),
            "wall_seconds_after_clock_start": time.monotonic() - scored_started,
            "warmup_wall_seconds": warmup_seconds,
            "eval_count": int(objective.eval_count),
            "clock_events": [*clock.events, "scored_prefix", "fork_serialized"],
            "fork_features": checkpoint.features,
            "jax_compilation_cache": cache,
            "trace_points": len(trace),
            "dfbench_version": importlib.metadata.version("dfbench"),
        }
        require_duration(row, PREFIX_SECONDS)
        write_json(temporary / "prefix.json", row)
        os.replace(temporary, directory)
        return row
    except BaseException:
        shutil.rmtree(temporary, ignore_errors=True)
        raise


def _tail_identity(seed: int, source: str, objective: object) -> tuple[dict, dict, object]:
    directory = _directory(seed)
    manifest = read_json(directory / "fork_state/manifest.json")
    prefix = load_prefix(directory / "prefix.json", source, manifest)
    if problem_hash(objective) != prefix["problem_spec_sha256"] or (
        public_contract_hash(objective) != prefix["public_contract_sha256"]
    ):
        raise RuntimeError("tail public contract differs from the shared prefix")
    params = np.load(directory / "fork_state/params.npy", allow_pickle=False)
    checkpoint = load_checkpoint(directory / "fork_state", make_transform().init(params))
    if checkpoint.fingerprint != manifest["state_fingerprint"]:
        raise RuntimeError("fork identity changed before tail execution")
    return prefix, manifest, checkpoint


def run_tail_stage(seed: int, arm: str, source: str) -> dict:
    validate_task(seed, OPTIMIZER_SEED, arm)
    configure_cache(CACHE)
    source = require_source(source)
    artifact = _artifact()
    output = _directory(seed) / f"tail-{arm}.json"
    objective = _objective(seed, TAIL_SECONDS, f"{EXPERIMENT}-{arm}")
    prefix, manifest, checkpoint = _tail_identity(seed, source, objective)
    if output.is_file():
        row = read_json(output)
        expected = _identity(seed, source, manifest, objective) | {"stage": "tail", "arm": arm}
        require_existing_tail(row, expected, TAIL_SECONDS)
        validate_tail_replay(row, arm)
        return row
    source_current = replay_hash(checkpoint.params)
    inherited_archive = replay_hash(checkpoint.archive_params)
    warmup_started = time.monotonic()
    clock = start_strict_clock(objective)
    warmup_seconds = time.monotonic() - warmup_started
    scored_started = time.monotonic()
    rescue, replay = (None, {"updated_count": 0})
    if arm == ROLE_PRIOR_RESCUE:
        rescue, replay = apply_confident_role_prior_rescue(objective, checkpoint.params, artifact)
    start_params = checkpoint.archive_params if arm == ARCHIVE_RESET else (
        rescue if arm == ROLE_PRIOR_RESCUE else checkpoint.params
    )
    action = run_action_window(
        objective,
        checkpoint,
        trajectory=trajectory_for_arm(arm),
        micro_window_seconds=MICRO_WINDOW_SECONDS,
        total_scored_seconds=TOTAL_SECONDS,
        global_offset_seconds=PREFIX_SECONDS,
        rescue_params=rescue,
    )
    action_finished = float(objective.time_elapsed)
    final = run_archive_refinement(
        objective,
        action.checkpoint,
        total_scored_seconds=TOTAL_SECONDS,
        global_offset_seconds=PREFIX_SECONDS,
    )
    identity = _identity(seed, source, manifest, objective)
    row = identity | {
        "stage": "tail",
        "arm": arm,
        "status": "success",
        "strict_clock_ok": clock.preclock_eval_count == 0,
        "preclock_eval_count": clock.preclock_eval_count,
        "prefix_seconds": PREFIX_SECONDS,
        "tail_seconds": TAIL_SECONDS,
        "best_feasible_loss": float(final.archive_loss),
        "scored_seconds": float(objective.time_elapsed),
        "wall_seconds_after_clock_start": time.monotonic() - scored_started,
        "warmup_wall_seconds": warmup_seconds,
        "effective_budget_seconds": TOTAL_SECONDS,
        "eval_count": int(objective.eval_count),
        "clock_events": [*clock.events, "action_replay", "scored_tail"],
        "exploration_fraction": action.exploration_fraction,
        "scheduled_exploration_fraction": 0.4,
        "scheduled_terminal_refinement_fraction": 0.4,
        "exploration_boundary": action.exploration_boundary,
        "terminal_refinement_fraction": (
            float(objective.time_elapsed) - action_finished
        ) / TOTAL_SECONDS,
        "retained_feasible_archive": final.archive_loss <= checkpoint.archive_loss,
        "fallback_reason": action.fallback_reason,
        "decision_records": list(action.decisions),
        "action_replay": {
            "source_current_params_hash": source_current,
            "inherited_archive_params_hash": inherited_archive,
            "start_params_hash": replay_hash(start_params),
            "updated_count": int(replay["updated_count"]),
        },
    }
    require_duration(row, TAIL_SECONDS)
    write_json(output, row)
    return row


def run_topology(seed: int, source: str) -> dict:
    prefix = run_prefix_stage(seed, source)
    tails = {arm: run_tail_stage(seed, arm, source) for arm in arm_order(seed)}
    return {"prefix": prefix, "tails": tails}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prefix", "tail", "topology"))
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--arm")
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    if args.stage == "prefix":
        result = run_prefix_stage(args.topology_seed, args.source)
    elif args.stage == "tail":
        if args.arm is None:
            parser.error("tail stage requires --arm")
        result = run_tail_stage(args.topology_seed, args.arm, args.source)
    else:
        result = run_topology(args.topology_seed, args.source)
    print(json.dumps(result, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
