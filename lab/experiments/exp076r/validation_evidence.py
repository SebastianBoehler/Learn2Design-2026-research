"""Primitive, checkpoint, and trace validation for retry rows."""

import math

from . import protocol


def sha(value: object, label: str) -> str:
    if (not isinstance(value, str) or len(value) != 64
            or any(character not in "0123456789abcdef" for character in value)):
        raise ValueError(f"{label} must be lowercase SHA-256")
    return value


def number(value: object, label: str, minimum: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    if value < minimum:
        raise ValueError(f"{label} is below {minimum}")
    return float(value)


def loss(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return float(value)


def validate_curve(row: dict) -> None:
    expected = {f"{fraction:.2f}" for fraction in protocol.CHECKPOINT_FRACTIONS}
    curve = row.get("feasible_loss_curve")
    if not isinstance(curve, dict) or set(curve) != expected:
        raise ValueError("feasible loss curve is incomplete")
    counts, elapsed, losses, observed_started = [], [], [], False
    evidence = {"best_feasible_loss", "eval_count", "elapsed_seconds"}
    for fraction in protocol.CHECKPOINT_FRACTIONS:
        entry = curve[f"{fraction:.2f}"]
        if not isinstance(entry, dict):
            raise ValueError("feasible loss curve entry must be an object")
        if entry.get("status") == "missed":
            if observed_started or evidence.intersection(entry):
                raise ValueError("missed curve checkpoint carries synthesized evidence")
            continue
        if entry.get("status") != "observed" or not evidence.issubset(entry):
            raise ValueError("feasible loss curve status is invalid")
        observed_started = True
        value = entry["best_feasible_loss"]
        if value is not None:
            loss(value, "curve loss")
        losses.append(value)
        count = entry["eval_count"]
        if not isinstance(count, int) or count <= 0:
            raise ValueError("curve evaluation count is invalid")
        counts.append(count)
        observed = number(entry["elapsed_seconds"], "curve elapsed")
        cutoff = row["scored_seconds"] if fraction == 1.0 else fraction * protocol.BUDGET_SECONDS
        if observed > cutoff:
            raise ValueError("observed curve checkpoint exceeds its scored-time cutoff")
        elapsed.append(observed)
    if counts != sorted(counts) or elapsed != sorted(elapsed):
        raise ValueError("feasible loss curve must be monotonic")
    finite = [float(value) for value in losses if value is not None]
    if any(later > earlier for earlier, later in zip(finite, finite[1:])):
        raise ValueError("best feasible loss curve must be non-increasing")
    terminal = curve["1.00"]
    if terminal.get("status") != "observed" or terminal.get("best_feasible_loss") != row.get("best_feasible_loss"):
        raise ValueError("terminal curve loss mismatch")
    if terminal.get("eval_count") != row.get("recorded_eval_count"):
        raise ValueError("terminal curve evaluation count mismatch")


def validate_trace(row: dict, population: int) -> None:
    trace = row.get("equal_evaluation_trace")
    if not isinstance(trace, list) or any(not isinstance(entry, dict) for entry in trace):
        raise ValueError("equal-evaluation trace is required")
    recorded = row["recorded_eval_count"]
    if [entry.get("eval_count") for entry in trace] != list(protocol.TRACE_EVALUATIONS):
        raise ValueError("equal-evaluation trace indices are incomplete")
    elapsed = []
    evidence = {"elapsed_seconds", "best_feasible_loss", "loss_sha256",
                "feasible_sha256", "params_sha256"}
    for count, entry in zip(protocol.TRACE_EVALUATIONS, trace, strict=True):
        expected = "unreachable" if count % population else "observed" if count <= recorded else "missed"
        if entry.get("status") != expected:
            raise ValueError("equal-evaluation trace status is inconsistent")
        if expected != "observed":
            if evidence.intersection(entry):
                raise ValueError("unobserved trace checkpoint carries evidence")
            continue
        value = entry.get("best_feasible_loss")
        if value is not None:
            loss(value, "trace loss")
        observed = number(entry.get("elapsed_seconds"), "trace elapsed")
        if observed > row["scored_seconds"]:
            raise ValueError("trace elapsed exceeds scored time")
        elapsed.append(observed)
        for field in ("loss_sha256", "feasible_sha256", "params_sha256"):
            sha(entry.get(field), f"trace {field}")
    if elapsed != sorted(elapsed):
        raise ValueError("equal-evaluation trace elapsed time must be monotonic")
