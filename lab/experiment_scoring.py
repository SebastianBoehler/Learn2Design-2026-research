"""Future-run endpoints and equal-case comparisons, separate from research gates.

Only Objective-admitted histories are inputs, never optimizer return values or
auxiliary snapshots. Results are JSON-safe: null losses denote NaN, and signed
infinities use strings. A null score always has an explicit explanatory status.
"""
from collections.abc import Mapping
import math
from statistics import mean

import numpy as np


def _number(value):
    if value is None:
        return math.inf  # Official scoring coerces NaN to positive infinity.
    if isinstance(value, str) and value in ("Infinity", "-Infinity"):
        return float(value)
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.number)):
        raise ValueError("loss must be numeric, null (NaN), or a signed infinity")
    result = float(value)
    return math.inf if math.isnan(result) else result


def _finite_or_none(value):
    return value if value is not None and math.isfinite(value) else None


def _infinity(value):
    if value is None or math.isfinite(value) or math.isnan(value):
        return None
    return "Infinity" if value > 0 else "-Infinity"


def objective_trace(objective):
    """Read public histories saved with batched_loss and batched_is_feasible.

    Total logged losses remain the scoring values even with a custom penalty;
    physical feasibility must come from the Objective's independent bool flags.
    Missing flags and mismatched batches remain explicit for endpoint validation;
    exporting the evidence must not fail before the caller can persist it.
    """
    trace = []
    histories = (objective.time_steps, objective.loss_history, objective.is_feasible_history)
    if len({len(values) for values in histories}) != 1:
        raise ValueError("Objective time/loss/feasibility histories are not aligned")
    for seconds, losses, flags in zip(*histories, strict=True):
        losses = np.asarray(losses).reshape(-1)
        if flags is None:
            flags = [None] * len(losses)
        else:
            flags = np.asarray(flags).reshape(-1).tolist()
        encoded = [None if np.isnan(value) else
                   _infinity(float(value)) or float(value) for value in losses]
        trace.append(dict(seconds=float(seconds), losses=encoded, feasible=flags))
    return trace


def endpoint(trace, *, budget_seconds, organizer_baseline=None):
    """Extract the timely feasible minimum; no call-count or runtime-completion gate.

    organizer_baseline, when supplied, is the organizer's exact same-case random
    search replacement, not a locally invented penalty. Its provenance belongs
    in the caller's case record. Missing replacement leaves the score unresolved.
    """
    if not math.isfinite(budget_seconds) or budget_seconds <= 0:
        raise ValueError("budget_seconds must be finite and positive")
    baseline = None if organizer_baseline is None else _number(organizer_baseline)
    if baseline is not None and not math.isfinite(baseline):
        raise ValueError("organizer baseline must be a finite feasible loss")
    last, best, best_seconds = -1.0, math.inf, None
    feasible_count = value_count = excluded_count = derivative_count = 0
    for row in trace:
        seconds = row["seconds"]
        if not math.isfinite(seconds) or seconds < 0 or seconds < last:
            raise ValueError("Objective timestamps must be finite, nonnegative and ordered")
        last = seconds
        losses = np.asarray(row["losses"], dtype=object).reshape(-1)
        flags = np.asarray(row["feasible"], dtype=object).reshape(-1)
        if len(losses) != len(flags):
            raise ValueError("Objective batch losses and feasibility are not aligned")
        for loss, flag in zip(losses, flags, strict=True):
            value = _number(loss)
            if flag is None:
                if loss is not None and not (isinstance(loss, float) and math.isnan(loss)):
                    raise ValueError("value-bearing Objective entry lacks feasibility")
                derivative_count += 1
                continue
            if not isinstance(flag, (bool, np.bool_)):
                raise ValueError("physical feasibility must be a boolean")
            if seconds > budget_seconds:
                excluded_count += 1
                continue
            value_count += 1
            if flag:
                feasible_count += 1
                if best_seconds is None or value < best:
                    best, best_seconds = value, seconds
    score = best if feasible_count else baseline
    status = ("feasible" if math.isfinite(best) else "nonfinite_feasible") if feasible_count else (
        "organizer_baseline" if baseline is not None else "missing_organizer_baseline")
    return dict(status=status, score=_finite_or_none(score), nonfinite_score=_infinity(score),
                best_feasible_loss=_finite_or_none(best) if feasible_count else None,
                best_seconds=best_seconds, budget_seconds=float(budget_seconds),
                feasible_samples=feasible_count, value_samples=value_count,
                excluded_late_samples=excluded_count, derivative_placeholders=derivative_count)


def _score(row):
    if row["status"] == "missing_organizer_baseline":
        return None
    if row["status"] == "nonfinite_feasible":
        if row.get("nonfinite_score") not in ("Infinity", "-Infinity"):
            raise ValueError("nonfinite endpoint needs an explicit signed infinity")
        return _number(row["nonfinite_score"])
    if row["status"] not in ("feasible", "organizer_baseline") or row.get("score") is None:
        raise ValueError("panel expects an endpoint() result")
    value = _number(row["score"])
    if not math.isfinite(value):
        raise ValueError("finite endpoint status has a nonfinite score")
    return value


def _case_scores(results, expected):
    if set(results) - set(expected):
        raise ValueError("unexpected case outside the declared panel")
    scores, records = {}, {}
    for case, repeats in expected.items():
        repeats = tuple(repeats)
        if isinstance(expected[case], str) or not repeats or len(set(repeats)) != len(repeats):
            raise ValueError("each case needs distinct expected replicate IDs")
        observed = results.get(case, {})
        if set(observed) - set(repeats):
            raise ValueError("unexpected replicate outside the declared panel")
        values, missing, budgets = [], [], set()
        for repeat in repeats:
            if repeat in observed:
                budget = observed[repeat].get("budget_seconds")
                if (isinstance(budget, (bool, np.bool_))
                        or not isinstance(budget, (int, float, np.number))
                        or not math.isfinite(budget) or budget <= 0):
                    raise ValueError("panel endpoints require finite positive budget_seconds")
                budgets.add(float(budget))
            value = _score(observed[repeat]) if repeat in observed else None
            if value is None:
                missing.append(repeat)
            else:
                values.append(value)
        score = sum(values) / len(values) if not missing else None
        scores[case] = score
        records[case] = dict(expected_replicates=len(repeats), scored_replicates=len(values),
                             missing_replicates=missing, mean=_finite_or_none(score),
                             nonfinite_mean=_infinity(score),
                             mean_defined=score is not None and not math.isnan(score),
                             budgets_seconds=sorted(budgets))
    return scores, records


def compare_panel(reference, candidate, *, expected_reference, expected_candidate):
    """Average planned repeats within cases, then cases equally; lower is better.

    Inputs map case IDs to {replicate_id: endpoint_result}. Expected plans map
    case IDs to replicate-ID sequences, allowing unequal planned repeat counts.
    Missing repeats or organizer replacements leave panel means unresolved.
    Risk diagnostics describe outcomes and never veto an improved mean.
    comparison_defined describes the arithmetic; candidate_better additionally
    requires a shared requested budget. Early return is not a shorter budget.
    """
    if not isinstance(expected_reference, Mapping) or not expected_reference:
        raise ValueError("a nonempty explicit panel is required")
    if set(expected_reference) != set(expected_candidate):
        raise ValueError("reference and candidate must cover the same planned cases")
    ref, ref_records = _case_scores(reference, expected_reference)
    cand, cand_records = _case_scores(candidate, expected_candidate)
    complete = all(value is not None for value in (*ref.values(), *cand.values()))
    ref_budgets = sorted({budget for case in ref_records.values() for budget in case["budgets_seconds"]})
    cand_budgets = sorted({budget for case in cand_records.values() for budget in case["budgets_seconds"]})
    equal_horizons = complete and len(ref_budgets) == 1 and ref_budgets == cand_budgets
    deltas = {case: cand[case] - ref[case] if cand[case] is not None and ref[case] is not None
              else None for case in ref}
    reference_mean = sum(ref.values()) / len(ref) if complete else None
    candidate_mean = sum(cand.values()) / len(cand) if complete else None
    delta = candidate_mean - reference_mean if complete else None
    defined = complete and delta is not None and not math.isnan(delta)
    finite_deltas = [value for value in deltas.values() if value is not None and math.isfinite(value)]
    risks = None
    if complete and len(finite_deltas) == len(deltas):
        risks = dict(wins=sum(value < 0 for value in finite_deltas),
                     ties=sum(value == 0 for value in finite_deltas),
                     harms=sum(value > 0 for value in finite_deltas),
                     worst_delta=max(finite_deltas), best_delta=min(finite_deltas),
                     leave_one_out_deltas=[mean(finite_deltas[:i] + finite_deltas[i+1:])
                                           for i in range(len(deltas))] if len(deltas) > 1 else [])
    return dict(complete=complete, comparison_defined=defined,
                reference_budgets_seconds=ref_budgets, candidate_budgets_seconds=cand_budgets,
                equal_horizons=equal_horizons,
                reference=ref_records, candidate=cand_records,
                missing_cases=[case for case in ref if ref[case] is None or cand[case] is None],
                reference_mean=_finite_or_none(reference_mean),
                candidate_mean=_finite_or_none(candidate_mean),
                delta=_finite_or_none(delta), nonfinite_delta=_infinity(delta),
                nonfinite_reference_mean=_infinity(reference_mean),
                nonfinite_candidate_mean=_infinity(candidate_mean),
                case_deltas={case: _finite_or_none(value) for case, value in deltas.items()},
                nonfinite_case_deltas={case: _infinity(value) for case, value in deltas.items()
                                      if value is not None and not math.isfinite(value)},
                candidate_better=delta < 0 if defined and equal_horizons else None,
                risk_diagnostics=risks)
