"""Run one isolated, provenance-bound EXP-081 control repeat."""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import time
import traceback

import numpy as np

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import collect_runtime_provenance

from . import protocol
from .identity import require_control_source, require_source
from .shared import objective_identity, validate_execution_runtime


def _load_control():
    source = require_control_source()
    spec = importlib.util.spec_from_file_location("exp081_exact_submission48", source)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load exact submission-48 control")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.MyAlgorithm()


def _trace(objective) -> list[dict]:
    trace, best = [], math.inf
    for index, (loss_entry, feasible_entry, time_entry) in enumerate(
        zip(
            objective.loss_history,
            objective.is_feasible_history,
            objective.time_steps,
            strict=True,
        ),
        start=1,
    ):
        losses = np.asarray(loss_entry, dtype=np.float64).reshape(-1)
        feasible = np.asarray(feasible_entry, dtype=bool).reshape(-1)
        if losses.size != 1 or feasible.size != 1:
            raise RuntimeError("submission-48 control must record one scalar evaluation per event")
        loss = float(losses[0])
        is_feasible = bool(feasible[0]) and math.isfinite(loss)
        if is_feasible:
            best = min(best, loss)
        trace.append(
            {
                "eval_count": index,
                "elapsed_seconds": float(np.asarray(time_entry).reshape(-1)[-1]),
                "loss": loss if math.isfinite(loss) else None,
                "feasible": is_feasible,
                "best_feasible_loss": best if math.isfinite(best) else None,
            }
        )
    return trace


def _load_probe(path: Path, source: str) -> dict:
    row = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "experiment": protocol.EXPERIMENT,
        "status": "success",
        "objective_evaluations": 0,
        "campaign_source_fingerprint": source,
        "control_source_sha256": protocol.CONTROL_SOURCE_SHA256,
        "evaluator_fingerprint": protocol.EXPECTED_EVALUATOR,
        "base_hash": protocol.EXPECTED_BASE_HASH,
        "fork_state_fingerprint": protocol.EXPECTED_FORK_STATE,
    }
    if any(row.get(key) != value for key, value in required.items()):
        raise RuntimeError("runtime probe does not match the frozen EXP-081 protocol")
    runtime = row.get("runtime_provenance")
    validate_execution_runtime(runtime)
    if row.get("runtime_fingerprint") != runtime.get("runtime_fingerprint"):
        raise RuntimeError("runtime probe fingerprint is inconsistent")
    return row


def run(replicate: int, output: Path, probe: Path, source: str) -> dict:
    task = protocol.task_id(replicate)
    source = require_source(source)
    probed = _load_probe(probe, source)
    identity = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "task_id": task,
        "topology_seed": protocol.TOPOLOGY_SEED,
        "optimizer_seed": protocol.OPTIMIZER_SEED,
        "replicate": replicate,
        "control": protocol.CONTROL,
        "budget_seconds": protocol.BUDGET_SECONDS,
        "campaign_source_fingerprint": source,
        "control_source_sha256": protocol.CONTROL_SOURCE_SHA256,
        "probe_runtime_fingerprint": probed["runtime_fingerprint"],
        "evaluator_fingerprint": probed["evaluator_fingerprint"],
        "base_hash": probed["base_hash"],
        "fork_state_fingerprint": probed["fork_state_fingerprint"],
    }
    if output.exists():
        existing = json.loads(output.read_text(encoding="utf-8"))
        if existing.get("status") == "success" and all(existing.get(key) == value for key, value in identity.items()):
            return existing
        raise RuntimeError(f"existing repeat is not reusable: {output}")
    runtime = None
    try:
        cache_text = os.environ.get("JAX_COMPILATION_CACHE_DIR")
        if not cache_text or Path(cache_text).name != task:
            raise RuntimeError("repeat-local compilation cache identity mismatch")
        cache = Path(cache_text)
        if cache.exists() and any(cache.iterdir()):
            raise RuntimeError("repeat-local compilation cache is not fresh")
        cache.mkdir(parents=True, exist_ok=True)
        runtime = collect_runtime_provenance()
        validate_execution_runtime(runtime)
        objective, initial, base, fork = objective_identity()
        if base != probed["base_hash"] or fork != probed["fork_state_fingerprint"]:
            raise RuntimeError("probe-bound base or initial-state identity drift")
        entry_eval_count = int(objective.eval_count)
        started = time.monotonic()
        _load_control().optimize(
            objective,
            init_params=initial,
            random_seed=protocol.OPTIMIZER_SEED,
        )
        wall_seconds = time.monotonic() - started
        trace = _trace(objective)
        scored = float(objective.time_elapsed)
        if entry_eval_count != 0 or int(objective.eval_count) != len(trace) or not trace:
            raise RuntimeError("control repeat violated the full-trace contract")
        if scored < protocol.BUDGET_SECONDS:
            raise RuntimeError("control repeat ended before the scored budget")
        best = trace[-1]["best_feasible_loss"]
        if best is None:
            raise RuntimeError("control repeat retained no finite feasible evaluation")
        row = identity | {
            "status": "success",
            "runtime_fingerprint": runtime["runtime_fingerprint"],
            "runtime_matches_probe": runtime["runtime_fingerprint"] == probed["runtime_fingerprint"],
            "runtime_provenance": runtime,
            "entry_eval_count": entry_eval_count,
            "strict_clock_ok": True,
            "eval_count": int(objective.eval_count),
            "scored_seconds": scored,
            "wall_seconds": wall_seconds,
            "best_feasible_loss": best,
            "trace": trace,
            "isolation": "fresh_python_process_and_task_local_jax_cache",
            "decision": protocol.DECISION,
            "performance_promotion_authorized": False,
            "submission_mutation_authorized": False,
        }
        write_json_durable(output, row)
        return row
    except BaseException as error:
        runtime_fields = {"runtime_provenance": runtime} if isinstance(runtime, dict) else {}
        runtime_fingerprint = runtime.get("runtime_fingerprint") if isinstance(runtime, dict) else None
        if isinstance(runtime_fingerprint, str):
            runtime_fields |= {
                "runtime_fingerprint": runtime_fingerprint,
                "runtime_matches_probe": runtime_fingerprint == probed["runtime_fingerprint"],
            }
        write_json_durable(
            output,
            identity
            | runtime_fields
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "traceback": traceback.format_exc(),
                "performance_promotion_authorized": False,
                "submission_mutation_authorized": False,
            },
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicate", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--probe", type=Path, required=True)
    parser.add_argument("--source", required=True)
    row = run(**vars(parser.parse_args()))
    print(json.dumps({"status": row["status"], "task_id": row["task_id"]}, sort_keys=True))
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
