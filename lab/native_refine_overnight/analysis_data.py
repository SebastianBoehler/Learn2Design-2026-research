"""Pure cutoff features, frozen baseline statistics and grouped diagnostics."""
from collections import defaultdict
import math

CUTOFFS = (3600, 7200, 10800)
HORIZON = 14400
RULES = ("zero", "recent_rate", "cohort_mean")
THRESHOLDS = (.001, .01, .05)


def finite_loss(value):
    if value is None or (isinstance(value, str) and value in ("Infinity", "-Infinity")):
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("loss must be numeric, null or a canonical signed infinity")
    return float(value) if math.isfinite(value) else None


def prefix_features(trace, cutoff):
    """Return five features using the prefix only; missing feasibility is explicit."""
    prefix = [row for row in trace if row["seconds"] <= cutoff]
    best, past, count, feasible_count = math.inf, math.inf, 0, 0
    previous = -1.0
    for row in prefix:
        seconds = row["seconds"]
        if not math.isfinite(seconds) or seconds < previous:
            raise ValueError("nonmonotone or nonfinite prefix time")
        previous = seconds
        for loss, feasible in zip(row["losses"], row["feasible"], strict=True):
            value = finite_loss(loss)
            if seconds > cutoff - 900:
                count += 1
                feasible_count += int(feasible is True)
            if feasible is True and value is not None:
                best = min(best, value)
                if seconds <= cutoff - 900:
                    past = min(past, value)
    if not math.isfinite(best) or not math.isfinite(past) or not count:
        return None
    return dict(best_feasible_loss=best, improvement_previous_900s=past - best,
        feasible_fraction_previous_900s=feasible_count / count,
        evaluations_per_second_previous_900s=count / 900,
        remaining_fraction=(HORIZON - cutoff) / HORIZON)


def verify_prefix_invariance(trace, cutoff):
    original = prefix_features(trace, cutoff)
    truncated = prefix_features([r for r in trace if r["seconds"] <= cutoff], cutoff)
    poisoned = [r for r in trace if r["seconds"] <= cutoff]
    poisoned.append(dict(seconds=cutoff + .1, losses=[-1e100], feasible=[True]))
    if original != truncated or original != prefix_features(poisoned, cutoff):
        raise ValueError("future events changed cutoff features")
    return original


def timely_minimum(trace):
    values = []
    for row in trace:
        if row["seconds"] > HORIZON:
            continue
        for loss, feasible in zip(row["losses"], row["feasible"], strict=True):
            value = finite_loss(loss)
            if feasible is True and value is not None:
                values.append(value)
    return min(values) if values else None


def flatten(manifest):
    rows = []
    for run in manifest["admitted"]:
        for label in run["labels"]:
            features, target = label["features"], label["target_additional_gain"]
            if (label["cutoff_seconds"] not in CUTOFFS or target < 0
                    or not math.isfinite(target)
                    or not all(math.isfinite(v) for v in features.values())):
                raise ValueError("invalid frozen cutoff label")
            rows.append(dict(cohort=run["cohort"], group=run["base_hash"],
                run=run["raw"], cutoff_seconds=label["cutoff_seconds"],
                features=features, target=target))
    counts = {name: (len([r for r in rows if r["cohort"] == name]),
                    len({r["group"] for r in rows if r["cohort"] == name}))
              for name in ("historical_rank4", "current_N")}
    if counts != {"historical_rank4": (18, 6), "current_N": (15, 3)}:
        raise ValueError("frozen cohort counts differ")
    if len({(r["run"], r["cutoff_seconds"]) for r in rows}) != len(rows):
        raise ValueError("duplicate frozen labels")
    return rows


def cutoff_mean(rows, cohort, cutoff, excluded_group=None):
    groups = defaultdict(list)
    for row in rows:
        if (row["cohort"] == cohort and row["cutoff_seconds"] == cutoff
                and row["group"] != excluded_group):
            groups[row["group"]].append(row["target"])
    if not groups:
        raise ValueError("no calibration base groups")
    return sum(sum(v) / len(v) for v in groups.values()) / len(groups)


def predict(features, cutoff, mean):
    if features is None:
        return None
    return dict(zero=0.0, recent_rate=max(0., features["improvement_previous_900s"])
                * (HORIZON - cutoff) / 900, cohort_mean=mean)


def retrospective(rows):
    return [dict(row, predictions=predict(row["features"], row["cutoff_seconds"],
        cutoff_mean(rows, row["cohort"], row["cutoff_seconds"], row["group"])),
        status="evaluated", evaluation="leave_complete_base_out") for row in rows]


def grouped_average(rows, function):
    groups = defaultdict(list)
    for row in rows:
        groups[row["group"]].append(function(row))
    return sum(sum(v) / len(v) for v in groups.values()) / len(groups)


def metrics(rows):
    usable = [r for r in rows if r.get("target") is not None and r.get("predictions") is not None]
    summaries = []
    for cohort in sorted({r["cohort"] for r in usable}):
        for cutoff in CUTOFFS:
            selected = [r for r in usable if r["cohort"] == cohort and r["cutoff_seconds"] == cutoff]
            if not selected:
                continue
            for rule in RULES:
                error = lambda r: r["predictions"][rule] - r["target"]
                diagnostics = []
                for threshold in THRESHOLDS:
                    positives = [r for r in selected if r["target"] >= threshold]
                    negatives = [r for r in selected if r["target"] < threshold]
                    misses = [r for r in positives if r["predictions"][rule] < threshold]
                    false_positives = [r for r in negatives if r["predictions"][rule] >= threshold]
                    plateaus = [r for r in positives if r["features"]["improvement_previous_900s"] <= 1e-6]
                    diagnostics.append(dict(threshold=threshold,
                        false_negatives=len(misses), positive_rows=len(positives),
                        false_positives=len(false_positives), negative_rows=len(negatives),
                        missed_groups=len({r["group"] for r in misses}),
                        missed_gain_sum_rows=sum(r["target"] for r in misses),
                        plateau_positive_rows=len(plateaus),
                        plateau_false_negatives=sum(r["predictions"][rule] < threshold for r in plateaus)))
                summaries.append(dict(cohort=cohort, cutoff_seconds=cutoff, rule=rule,
                    rows=len(selected), topology_groups=len({r["group"] for r in selected}),
                    mae=grouped_average(selected, lambda r: abs(error(r))),
                    rmse=math.sqrt(grouped_average(selected, lambda r: error(r) ** 2)),
                    bias=grouped_average(selected, error), thresholds=diagnostics))
    return summaries
