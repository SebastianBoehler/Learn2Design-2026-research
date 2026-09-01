"""Fail-closed validation of one provenance-bound EXP-075 result row."""

from __future__ import annotations

import math

from lab.campaigns.runtime_provenance import validate_runtime_provenance

from . import protocol


def _sha(value: object, label: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise ValueError(f"{label} must be lowercase SHA-256")
    return value


def _number(value: object, label: str, *, minimum: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    if value < minimum:
        raise ValueError(f"{label} is below {minimum}")
    return float(value)


def _finite_loss(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return float(value)


def _require_nonincreasing(values: list[object], label: str) -> None:
    finite = [_finite_loss(value, label) for value in values if value is not None]
    if any(later > earlier for earlier, later in zip(finite, finite[1:])):
        raise ValueError(f"{label} must be non-increasing")


def _validate_curve_clock_cache(row: dict) -> None:
    expected_keys = {f"{fraction:.2f}" for fraction in protocol.CHECKPOINT_FRACTIONS}
    curve = row.get("feasible_loss_curve")
    if not isinstance(curve, dict) or set(curve) != expected_keys:
        raise ValueError("wall-time feasible-loss curve is incomplete")
    counts, elapsed = [], []
    for fraction in protocol.CHECKPOINT_FRACTIONS:
        entry = curve[f"{fraction:.2f}"]
        if not isinstance(entry, dict):
            raise ValueError("wall-time curve entry must be an object")
        loss = entry.get("best_feasible_loss")
        if loss is not None:
            _finite_loss(loss, "wall-time curve loss")
        count = entry.get("eval_count")
        if not isinstance(count, int) or count < 0:
            raise ValueError("wall-time curve evaluation count is invalid")
        counts.append(count)
        elapsed.append(_number(entry.get("elapsed_seconds"), "wall-time curve elapsed"))
    if counts != sorted(counts) or elapsed != sorted(elapsed):
        raise ValueError("wall-time curve must be monotonic")
    _require_nonincreasing(
        [curve[f"{fraction:.2f}"]["best_feasible_loss"] for fraction in protocol.CHECKPOINT_FRACTIONS],
        "wall-time best feasible loss",
    )
    final = curve["1.00"]
    if final["eval_count"] != row.get("eval_count"):
        raise ValueError("terminal curve evaluation count mismatch")
    if final["best_feasible_loss"] != row.get("best_feasible_loss"):
        raise ValueError("terminal curve loss mismatch")
    scored = _number(row.get("scored_seconds"), "scored seconds")
    wall = _number(row.get("wall_seconds"), "wall seconds")
    difference = _number(row.get("wall_minus_scored_seconds"), "wall minus scored seconds")
    if scored < protocol.BUDGET_SECONDS or wall < scored:
        raise ValueError("scored or wall clock is below the frozen budget")
    if not math.isclose(wall - scored, difference, abs_tol=1e-6):
        raise ValueError("wall-clock decomposition mismatch")
    _number(row.get("feasible_fraction"), "feasible fraction")
    if row["feasible_fraction"] > 1:
        raise ValueError("feasible fraction exceeds one")
    if row.get("compilation_cache_policy") != "fresh_task_id_directory":
        raise ValueError("compilation-cache policy mismatch")
    cache = row.get("compilation_cache_directory")
    if not isinstance(cache, str) or cache.rsplit("/", 1)[-1] != row.get("task_id"):
        raise ValueError("compilation-cache task identity mismatch")


def _validate_diagnostics(row: dict) -> None:
    diagnostics = row.get("algorithm_diagnostics")
    population = 1 if row["arm"] == protocol.CONTROL else 8
    if not isinstance(diagnostics, dict) or diagnostics.get("population_size") != population:
        raise ValueError("algorithm population diagnostics mismatch")
    if diagnostics.get("reset_thresholds") != list(protocol.RESET_THRESHOLDS):
        raise ValueError("reset threshold diagnostics mismatch")
    events = diagnostics.get("reset_events")
    if not isinstance(events, list) or len(events) != len(protocol.RESET_THRESHOLDS):
        raise ValueError("reset event diagnostics mismatch")
    reset_counts, reset_times = [], []
    for event, threshold in zip(events, protocol.RESET_THRESHOLDS, strict=True):
        if not isinstance(event, dict) or event.get("threshold") != threshold:
            raise ValueError("reset event threshold mismatch")
        eval_count = event.get("eval_count_before_reset")
        if not isinstance(eval_count, int) or not 0 < eval_count <= row["eval_count"]:
            raise ValueError("reset event lacks evaluation index")
        reset_counts.append(eval_count)
        reset_time = _number(event.get("scored_seconds"), "reset scored seconds")
        if not threshold * protocol.BUDGET_SECONDS <= reset_time <= row["scored_seconds"]:
            raise ValueError("reset event scored time mismatch")
        reset_times.append(reset_time)
        reanchored = event.get("reanchored_chain_count")
        if isinstance(reanchored, bool) or not isinstance(reanchored, int) or not 0 <= reanchored <= population:
            raise ValueError("reset reanchored-chain count mismatch")
        loss = event.get("best_feasible_loss_before_reset")
        if loss is not None:
            _finite_loss(loss, "reset event archive loss")
    if reset_counts != sorted(reset_counts) or reset_times != sorted(reset_times):
        raise ValueError("reset event identities must be monotonic")
    trace = row.get("equal_evaluation_trace")
    if not isinstance(trace, list):
        raise ValueError("equal-evaluation trace is required")
    if any(not isinstance(entry, dict) for entry in trace):
        raise ValueError("equal-evaluation trace entry must be an object")
    counts = [entry.get("eval_count") for entry in trace]
    expected_counts = [
        count for count in protocol.TRACE_EVALUATIONS if count <= row["eval_count"] and count % population == 0
    ]
    if counts != expected_counts:
        raise ValueError("equal-evaluation trace indices are incomplete")
    trace_elapsed = []
    for entry in trace:
        loss = entry.get("best_feasible_loss")
        if loss is not None:
            _finite_loss(loss, "trace best feasible loss")
        trace_elapsed.append(_number(entry.get("elapsed_seconds"), "trace elapsed seconds"))
        _sha(entry.get("loss_sha256"), "trace loss")
        _sha(entry.get("feasible_sha256"), "trace feasibility")
    if trace_elapsed != sorted(trace_elapsed):
        raise ValueError("equal-evaluation trace elapsed time must be monotonic")
    _require_nonincreasing(
        [entry.get("best_feasible_loss") for entry in trace],
        "trace best feasible loss",
    )


def validate_row(
    row: dict,
    source: str,
    runtime_fingerprint: str,
    evaluator_fingerprint: str,
    *,
    expected_base: str | None = None,
    expected_fork: str | None = None,
) -> tuple[int, int, int, str]:
    key = (row.get("topology_seed"), row.get("optimizer_seed"), row.get("replicate"), row.get("arm"))
    if key not in protocol.ordered_tasks():
        raise ValueError("row is outside the frozen EXP-075 task matrix")
    checks = (
        (row.get("schema_version") == 1, "schema"),
        (row.get("experiment") == protocol.EXPERIMENT, "experiment"),
        (row.get("task_id") == protocol.task_id(*key), "task ID"),
        (row.get("budget_seconds") == protocol.BUDGET_SECONDS, "budget"),
        (row.get("campaign_source_fingerprint") == source, "campaign source"),
        (row.get("scientific_source_fingerprint") == protocol.SCIENTIFIC_SOURCE, "scientific source"),
        (row.get("runtime_fingerprint") == runtime_fingerprint, "runtime fingerprint"),
        (row.get("evaluator_fingerprint") == evaluator_fingerprint, "evaluator fingerprint"),
        (row.get("status") == "success", "lifecycle"),
        (row.get("preclock_eval_count") == 0, "pre-clock evaluation"),
        (row.get("strict_clock_ok") is True, "strict clock"),
        (row.get("retained_finite_feasible") is True, "finite feasible archive"),
    )
    for valid, label in checks:
        if not valid:
            raise ValueError(f"{label} mismatch")
    provenance = row.get("runtime_provenance")
    if not isinstance(provenance, dict):
        raise ValueError("runtime provenance is required")
    validate_runtime_provenance(
        provenance,
        expected_runtime=runtime_fingerprint,
        expected_evaluator=evaluator_fingerprint,
    )
    for field in ("base_hash", "fork_state_fingerprint"):
        _sha(row.get(field), field)
    if expected_base is not None and row.get("base_hash") != expected_base:
        raise ValueError("probe-bound base hash mismatch")
    if expected_fork is not None and row.get("fork_state_fingerprint") != expected_fork:
        raise ValueError("probe-bound fork hash mismatch")
    _finite_loss(row.get("best_feasible_loss"), "best feasible loss")
    if not isinstance(row.get("eval_count"), int) or row["eval_count"] <= 0:
        raise ValueError("evaluation count must be positive")
    _validate_curve_clock_cache(row)
    _validate_diagnostics(row)
    return key
