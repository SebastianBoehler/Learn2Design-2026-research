"""Independently validate fetched EXP-082 pairs without loading the evaluator."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from lab.experiments.exp082 import protocol


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _finite(value: object) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _equal(actual: object, expected: float | None, label: str) -> None:
    valid = actual is None if expected is None else (
        _finite(actual) and math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12)
    )
    _require(valid, f"{label}: recorded {actual!r}, recomputed {expected!r}")


def validate_trace(row: dict, budget: int, inherited: float | None = None) -> dict:
    """Reconstruct each incumbent and its first attainment from logged events."""
    events = row.get("trace")
    _require(row.get("status") == "success", "unsuccessful trace")
    _require(isinstance(events, list) and bool(events), "missing trace")
    _require(row.get("budget_seconds") == budget, "budget mismatch")
    _require(row.get("eval_count") == len(events), "trace count mismatch")
    scored = row.get("scored_seconds")
    _require(_finite(scored) and scored >= budget, "incomplete scored clock")
    best, best_time, previous_time = inherited, 0.0 if inherited is not None else None, 0.0
    feasible_count = 0
    for index, event in enumerate(events, 1):
        elapsed = event.get("elapsed_seconds")
        _require(event.get("eval_count") == index, "nonsequential evaluation count")
        _require(_finite(elapsed) and previous_time <= elapsed <= budget, "invalid trace clock")
        _require(type(event.get("feasible")) is bool, "invalid feasibility flag")
        loss = event.get("loss")
        _require(loss is None or _finite(loss), "invalid trace loss")
        if event["feasible"]:
            _require(_finite(loss), "feasible event has no finite loss")
            feasible_count += 1
            if best is None or loss < best:
                best, best_time = loss, elapsed
        _equal(event.get("best_feasible_loss"), best, f"incumbent at evaluation {index}")
        previous_time = elapsed
    _require(best is not None, "no finite feasible incumbent")
    _equal(row.get("best_feasible_loss"), best, "final best")
    return {
        "best_feasible_loss": best,
        "time_to_best_seconds": best_time,
        "eval_count": len(events),
        "feasible_count": feasible_count,
        "last_evaluation_seconds": previous_time,
        "scored_seconds": scored,
    }


def _load_reference(root: Path, reference: dict, filename: str) -> dict:
    _require(Path(reference["path"]).name == filename, "unexpected reference filename")
    data = (root / filename).read_bytes()
    _require(hashlib.sha256(data).hexdigest() == reference["sha256"], f"hash mismatch: {filename}")
    return json.loads(data)


def validate_pair(path: Path, probe: dict, source: str) -> dict:
    pair = json.loads(path.read_bytes())
    for row in (pair, probe):
        _require(row.get("status") == "success", "unsuccessful pair or probe")
        _require(row.get("experiment") == protocol.EXPERIMENT, "experiment mismatch")
        _require(row.get("campaign_source_fingerprint") == source, "source mismatch")
        _require(row.get("evaluator_fingerprint") == protocol.EXPECTED_EVALUATOR, "evaluator mismatch")
    _require(probe.get("objective_evaluations") == 0, "probe evaluated Objective")
    _require(probe.get("control_source_sha256") == protocol.CONTROL_SOURCE_SHA256, "control mismatch")
    topology, seed = pair["topology_seed"], pair["optimizer_seed"]
    full = pair.get("stage") == "four-hour-transfer"
    task_id = protocol.full_id(topology, seed) if full else protocol.pair_id(
        topology, seed, pair["replicate"]
    )
    _require(pair.get("task_id") == task_id, "task identity mismatch")
    identities = [r for r in probe["task_identities"] if
                  (r["topology_seed"], r["optimizer_seed"]) == (topology, seed)]
    _require(len(identities) == 1, "probe identity missing or ambiguous")
    identity = identities[0]
    _require(pair.get("base_hash") == identity["base_hash"], "base mismatch")
    inherited, prefix_metrics = None, None
    if not full:
        prefix = _load_reference(path.parent, pair["prefix"], "prefix.json")
        for key in ("topology_seed", "optimizer_seed", "base_hash", "initial_params_sha256"):
            _require(prefix.get(key) == identity[key], f"prefix {key} mismatch")
        _require(prefix["archive_params_sha256"] == pair["fork_state_fingerprint"], "archive mismatch")
        prefix_metrics = validate_trace(prefix, protocol.PREFIX_SECONDS)
        inherited = prefix_metrics["best_feasible_loss"]
    else:
        _require(pair.get("initial_params_sha256") == identity["initial_params_sha256"], "initial mismatch")
    references = pair["arms"]
    _require(len(references) == 2 and {r["arm"] for r in references} == set(protocol.ARMS), "arm matrix mismatch")
    metrics, rows = {}, {}
    for reference in references:
        arm = reference["arm"]
        row = _load_reference(path.parent, reference, f"{arm}.json")
        for key in ("topology_seed", "optimizer_seed", "base_hash"):
            _require(row.get(key) == pair[key], f"arm {key} mismatch")
        _require(row.get("arm") == arm and row.get("experiment") == protocol.EXPERIMENT, "arm identity mismatch")
        key = "initial_params_sha256" if full else "fork_state_fingerprint"
        _require(row.get(key) == pair[key], f"arm {key} mismatch")
        if not full:
            _equal(row.get("fork_best_feasible_loss"), inherited, "fork loss")
        metrics[arm] = validate_trace(row, protocol.FULL_SECONDS if full else protocol.TAIL_SECONDS, inherited)
        rows[arm] = row
    control, relay = (metrics[arm]["best_feasible_loss"] for arm in protocol.ARMS)
    _equal(pair.get("control_best_feasible_loss"), control, "pair control")
    _equal(pair.get("relay_best_feasible_loss"), relay, "pair relay")
    _equal(pair.get("relay_minus_control"), relay - control, "paired delta")
    relay_row = rows[protocol.RELAY]
    start_best, end_best = relay_row["relay_start_best_feasible_loss"], relay_row["relay_best_feasible_loss"]
    _require(_finite(start_best) and _finite(end_best), "invalid relay phase losses")
    contribution = end_best < start_best
    _require(type(pair.get("relay_new_feasible_best")) is bool and
             pair["relay_new_feasible_best"] == contribution == relay_row["relay_new_feasible_best"],
             "relay contribution mismatch")
    if not full:
        _equal(start_best, inherited, "relay start")
        count = relay_row["relay_eval_count"]
        _require(type(count) is int and 0 <= count <= len(relay_row["trace"]), "relay count mismatch")
        best = inherited
        for event in relay_row["trace"][:count]:
            if event["feasible"]:
                best = min(best, event["loss"])
        _equal(end_best, best, "relay phase best")
    return {
        "task_id": task_id,
        "pair_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "prefix": prefix_metrics,
        "arms": metrics,
        "relay_minus_control": relay - control,
        "relay_new_feasible_best": contribution,
        "scope": "one pair; no campaign completion or cleanup authorization",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", type=Path)
    parser.add_argument("--probe", type=Path, required=True)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    result = validate_pair(args.pair, json.loads(args.probe.read_bytes()), args.source)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
