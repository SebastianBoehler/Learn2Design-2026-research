"""Choose the final replicate policy from the six complete planned C/R/U arms."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean

from lab.campaigns.durable_json import write_json_durable as save


TIE_ORDER = ('R', 'C', 'U')
BUDGET = 14400


def _number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{label} must be finite and numeric')
    return value


def _budget(value, label):
    if _number(value, label) != BUDGET:
        raise ValueError(f'{label} must equal {BUDGET}')


def _planned_arms(plan):
    contexts = plan['contexts'][:2]
    cases = {row['case']: row for row in contexts}
    if len(cases) != 2:
        raise ValueError('selection requires two distinct predeclared contexts')
    arms = [arm for arm in plan['arms'] if arm['wave'] in (3, 4)]
    expected = {(case, method) for case in cases for method in TIE_ORDER}
    if (len(arms) != 6 or len({arm['index'] for arm in arms}) != 6
            or {(arm['case'], arm['method']) for arm in arms} != expected):
        raise ValueError('selection plan must contain exactly C/R/U once on each context')
    for arm in arms:
        case = cases[arm['case']]
        _budget(arm['scored_seconds'], 'planned scored_seconds')
        if any(arm[field] != case[field] for field in ('topology_seed', 'optimizer_seed')):
            raise ValueError('selection arm differs from its predeclared context')
    return cases, arms


def _score(record, arm, case):
    result, horizon = record['result'], record['horizon']
    if result['execution']['status'] != 'returned':
        raise ValueError(f"arm {arm['index']} did not finish successfully; retain its evidence")
    if result['evidence']['status'] != 'recorded':
        raise ValueError(f"arm {arm['index']} has incomplete endpoint evidence")
    if result['policy_execution']['status'] != 'as_declared':
        raise ValueError(f"arm {arm['index']} did not execute its declared policy; retain its endpoint")
    parameters, identity = result['parameters'], result['identity']
    if parameters['method'] != arm['method']:
        raise ValueError('observed method differs from planned arm')
    if any(identity[field] != case[field] for field in ('topology_seed', 'base_hash')):
        raise ValueError('observed topology/base differs from planned context')
    if identity['optimizer_seed'] != arm['optimizer_seed']:
        raise ValueError('observed optimizer seed differs from planned arm')
    for value, label in (
            (result['budget_seconds'], 'requested budget'),
            (parameters['stop_seconds'], 'requested stop'),
            (horizon['nominal_seconds'], 'nominal horizon'),
            (horizon['requested_stop_seconds'], 'horizon stop')):
        _budget(value, label)
    actual = _number(horizon['actual_scored_seconds'], 'actual scored seconds')
    if actual != _number(result['scored_seconds'], 'scored_seconds'):
        raise ValueError('actual horizon differs from recorded scored seconds')
    if horizon['kind'] != 'full' or actual < BUDGET:
        raise ValueError('selection requires a completed full-budget arm, not a prefix')
    endpoint = result['endpoint']
    _budget(endpoint['budget_seconds'], 'endpoint budget')
    if endpoint != horizon['endpoint']:
        raise ValueError('full-horizon endpoint differs from recorded result')
    if endpoint['status'] not in ('feasible', 'organizer_baseline'):
        raise ValueError('selection requires every planned endpoint; no missing-case replacement')
    return _number(endpoint['score'], 'endpoint score')


def select_challenger(plan, records):
    """Return W using full endpoints only; input records and failures are untouched.

    records maps the six planned integer arm indices to result/horizon JSON pairs.
    There is one planned optimizer seed per selection context. The later replicate
    is deliberately excluded: it confirms the choice and must not choose itself.
    No score margin, win-count, harm or optional mechanism diagnostic veto applies.
    """
    try:
        cases, arms = _planned_arms(plan)
        if set(records) != {arm['index'] for arm in arms}:
            raise ValueError('selection requires exactly all six planned C/R/U records')
        scores = {method: {} for method in TIE_ORDER}
        for arm in arms:
            scores[arm['method']][arm['case']] = _score(
                records[arm['index']], arm, cases[arm['case']])
        means = {method: mean(values.values()) for method, values in scores.items()}
        winner = min(TIE_ORDER, key=means.__getitem__)
        return dict(selected_method=winner, equal_case_means=means, case_scores=scores,
                    tie_order=list(TIE_ORDER), budget_seconds=BUDGET,
                    arm_indices=sorted(records), cases=list(cases),
                    selection_scope='two complete contexts; replicate not used for selection')
    except (KeyError, TypeError) as error:
        raise ValueError(f'incomplete or malformed selection evidence: {error}') from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True, type=Path)
    parser.add_argument('--result', required=True, nargs=2, action='append',
                        metavar=('ARM_INDEX', 'RESULT_JSON'))
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    records = {}
    for raw_index, raw_path in args.result:
        index, path = int(raw_index), Path(raw_path)
        if index in records:
            parser.error(f'duplicate result for arm {index}')
        records[index] = dict(result=json.loads(path.read_text()),
                              horizon=json.loads(path.with_name('horizon.json').read_text()))
    decision = select_challenger(json.loads(args.plan.read_text()), records)
    save(args.output, decision)
    print(json.dumps(decision, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
