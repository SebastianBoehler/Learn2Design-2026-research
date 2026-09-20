"""Frozen practical guards; topology weighting never depends on replicate count."""
import math
from .protocol import FRESH_SEEDS, PUBLIC


def mean(values):
    if not values or any(value is None or not math.isfinite(value) for value in values):
        raise ValueError('missing or nonfinite outcome')
    return sum(values) / len(values)


def diagnostic(rows):
    try:
        grouped = {PUBLIC[case][0]: {method: [] for method in ('N', 'C', 'Q')} for case in (3, 8)}
        for index in range(4):
            for row in rows[index].values():
                case = row['assignment']
                grouped[case['topology_seed']][case['method']].append(row)
        harms, ratios = [], []
        for methods in grouped.values():
            if {method: len(values) for method, values in methods.items()} != {'N': 2, 'C': 1, 'Q': 1}:
                raise ValueError('incomplete diagnostic')
            reference = mean([row['loss'] for row in methods['N']])
            candidate, control = methods['C'][0], methods['Q'][0]
            harms.append(mean([candidate['loss']]) - reference)
            ratios.append(candidate['screen_seconds'] / mean([row['screen_seconds'] for row in methods['N']]))
            left, right = candidate['correlation']['arrays'], control['correlation']['arrays']
            if any(left[key] != right[key] for key in ('donors', 'covariance', 'factor', 'parents', 'original')):
                raise ValueError('orientation control input mismatch')
            if left['transformed'] == right['transformed']:
                raise ValueError('orientation control is identity')
        return dict(passed=mean(harms) <= .10 and max(harms) <= .20 and max(ratios) <= 1.15,
                    harms=harms, screen_overhead_ratios=ratios)
    except (KeyError, ValueError, ZeroDivisionError) as error:
        return dict(passed=False, reason=str(error))


def panel(rows, seeds, omitted=None):
    grouped = {seed: {method: [] for method in ('C', 'N', 'S', 'R')} for seed in seeds}
    for index, lanes in rows.items():
        if index < 4 or index == omitted:
            continue
        for row in lanes.values():
            case = row['assignment']
            if case['topology_seed'] in grouped:
                grouped[case['topology_seed']][case['method']].append(row['loss'])
    result = {}
    for seed, methods in grouped.items():
        expected = {'C': 2, 'N': 2, 'S': 1, 'R': 1} if seed in FRESH_SEEDS[:2] else dict.fromkeys(methods, 1)
        if omitted is not None and rows[omitted]['a']['assignment']['topology_seed'] == seed:
            expected.update(C=1, N=1)
        if any(len(values) != expected[method] for method, values in methods.items()):
            raise ValueError('incomplete full panel')
        means = {method: mean(values) for method, values in methods.items()}
        result[seed] = dict(values=methods, means=means,
                            deltas={method: means['C'] - means[method] for method in ('N', 'R', 'S')})
    return result


def development(rows):
    try:
        result = panel(rows, FRESH_SEEDS[:2])
        deltas = {method: mean([row['deltas'][method] for row in result.values()]) for method in ('N', 'R', 'S')}
        leave_pair = [mean([row['deltas']['N'] for row in panel(rows, FRESH_SEEDS[:2], index).values()])
                      for index in (4, 5, 7, 8)]
        nominal = deltas['N'] <= -.02 and deltas['R'] < 0 and deltas['S'] < 0
        nominal = nominal and max(row['deltas']['N'] for row in result.values()) <= .10
        sensitive = max(leave_pair) >= 0
        return dict(passed=nominal and not sensitive, inconclusive=nominal and sensitive,
                    panel=result, deltas=deltas, leave_pair_out=leave_pair)
    except (KeyError, ValueError) as error:
        return dict(passed=False, reason=str(error))


def final(rows):
    try:
        result = panel(rows, FRESH_SEEDS)
        native = [row['deltas']['N'] for row in result.values()]
        confirmation = mean([result[seed]['deltas']['N'] for seed in FRESH_SEEDS[2:]])
        leave_topology = [mean(native[:index] + native[index + 1:]) for index in range(4)]
        passed = development(rows)['passed'] and confirmation < 0 and mean(native) <= -.02
        passed = passed and max(native) <= .10 and max(leave_topology) <= 0
        passed = passed and all(mean([row['deltas'][method] for row in result.values()]) < 0 for method in ('S', 'R'))
        return dict(passed=passed, panel=result, confirmation_native_delta=confirmation,
                    mean_native_delta=mean(native), leave_topology_out=leave_topology)
    except (KeyError, ValueError) as error:
        return dict(passed=False, reason=str(error))
