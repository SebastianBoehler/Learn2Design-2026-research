"""Descriptive paired endpoint analysis; sampled checkpoints remain bounds."""
from collections import defaultdict
from math import isfinite, sqrt
from statistics import mean, median, stdev


def paired_summary(a, b):
    """Compare equal-weight same-case endpoints; never silently intersect cases."""
    if set(a) != set(b) or len(a) < 2:
        raise ValueError('Require the same complete case set and at least two cases')
    differences = {case: a[case] - b[case] for case in sorted(a)}
    if not all(isfinite(v) for v in differences.values()):
        raise ValueError('Endpoint differences must be finite')
    values = list(differences.values())
    loo = {str(case): mean(v for key, v in differences.items() if key != case)
           for case in differences}
    influential = max(differences, key=lambda k: abs(loo[str(k)] - mean(values)))
    return dict(mean_a_minus_b=mean(values), sample_std=stdev(values),
                descriptive_sem=stdev(values) / sqrt(len(values)), median=median(values),
                a_wins=sum(v < 0 for v in values), ties=sum(v == 0 for v in values),
                cases=len(values), differences=differences, leave_one_case_out=loo,
                loo_min=min(loo.values()), loo_max=max(loo.values()),
                most_influential_case=influential,
                rank_prediction_or_causal_estimate=False)


def topology_average(rows):
    """Average optimizer repeats within topology before any topology mean."""
    grouped = defaultdict(list)
    identities = set()
    for row in rows:
        identity = (row['topology'], row['optimizer_seed'])
        if identity in identities:
            raise ValueError('Duplicate topology/optimizer observation')
        identities.add(identity)
        grouped[row['topology']].append(float(row['loss']))
    return {topology: mean(values) for topology, values in grouped.items()}


def checkpoint_gain_bound(checkpoint, endpoint, is_exact):
    """Published conservative checkpoint minus exact endpoint bounds actual gain."""
    if checkpoint is None:
        return dict(gain=None, interpretation='unavailable')
    if checkpoint < endpoint:
        raise ValueError('Best-so-far checkpoint cannot beat final endpoint')
    return dict(gain=checkpoint - endpoint,
                interpretation='exact_gain' if is_exact else 'upper_bound_on_gain')
