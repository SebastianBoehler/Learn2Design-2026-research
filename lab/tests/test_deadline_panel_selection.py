"""Bookkeeping checks for the six-arm endpoint selector; no simulated physics."""
from copy import deepcopy

import pytest

from lab.deadline_panel.selection import select_challenger


@pytest.fixture
def panel():
    contexts = [dict(case=f'G{i}', topology_seed=100 + i, optimizer_seed=200 + i,
                     base_hash=f'base-{i}') for i in (1, 2)]
    plan, records = dict(contexts=contexts, arms=[]), {}
    for case_index, context in enumerate(contexts):
        for method_index, method in enumerate(('C', 'R', 'U')):
            index = 6 + 3 * case_index + method_index
            arm = dict(index=index, case=context['case'], method=method,
                       topology_seed=context['topology_seed'],
                       optimizer_seed=context['optimizer_seed'],
                       wave=3 + case_index, scored_seconds=14400)
            plan['arms'].append(arm)
            endpoint = dict(status='feasible', score=0.0, budget_seconds=14400)
            result = dict(parameters=dict(method=method, stop_seconds=14400),
                          identity={key: context[key] for key in
                                    ('topology_seed', 'optimizer_seed', 'base_hash')},
                          budget_seconds=14400, scored_seconds=14400.1,
                          execution=dict(status='returned'), evidence=dict(status='recorded'),
                          policy_execution=dict(status='as_declared', failures=[]),
                          endpoint=endpoint)
            horizon = dict(nominal_seconds=14400, requested_stop_seconds=14400,
                           actual_scored_seconds=14400.1,
                           kind='full', endpoint=deepcopy(endpoint))
            records[index] = dict(result=result, horizon=horizon)
    return plan, records


def set_scores(plan, records, values):
    for arm in plan['arms']:
        score = values[arm['method']][int(arm['case'][1:]) - 1]
        for target in ('result', 'horizon'):
            records[arm['index']][target]['endpoint']['score'] = score


def test_equal_case_endpoints_choose_winner_and_preserve_inputs(panel):
    plan, records = panel
    set_scores(plan, records, {'C': [-.4, .2], 'R': [0., 0.], 'U': [-.5, .4]})
    before = deepcopy((plan, records))
    decision = select_challenger(plan, records)
    assert decision['selected_method'] == 'C'
    assert decision['equal_case_means'] == pytest.approx({'C': -.1, 'R': 0., 'U': -.05})
    assert (plan, records) == before  # Harm or lost win count is not a hidden veto.


def test_exact_tie_order_is_r_then_c_then_u(panel):
    plan, records = panel
    assert select_challenger(plan, records)['selected_method'] == 'R'
    set_scores(plan, records, {'C': [-.2, .2], 'R': [.01, .01], 'U': [-.4, .4]})
    assert select_challenger(plan, records)['selected_method'] == 'C'
    set_scores(plan, records, {'C': [0., 0.], 'R': [0., 0.], 'U': [-1e-12, -1e-12]})
    assert select_challenger(plan, records)['selected_method'] == 'U'


@pytest.mark.parametrize('change', ['missing', 'extra', 'wrong_case', 'wrong_method', 'duplicate_case'])
def test_exact_planned_grid_required(panel, change):
    plan, records = panel
    if change == 'missing':
        records.pop(6)
    elif change == 'extra':
        records[12] = deepcopy(records[6])
    elif change == 'wrong_case':
        plan['arms'][0]['case'] = 'G3'
    elif change == 'wrong_method':
        plan['arms'][0]['method'] = 'S'
    else:
        plan['arms'][3] = deepcopy(plan['arms'][0])
    with pytest.raises(ValueError):
        select_challenger(plan, records)


@pytest.mark.parametrize(('field', 'value'), [
    ('topology_seed', 428), ('optimizer_seed', 999), ('base_hash', 'different'),
])
def test_mismatched_identity_rejected(panel, field, value):
    plan, records = panel
    records[6]['result']['identity'][field] = value
    with pytest.raises(ValueError, match='differs'):
        select_challenger(plan, records)


@pytest.mark.parametrize(('path', 'value'), [
    (('result', 'execution', 'status'), 'failed'),
    (('result', 'evidence', 'status'), 'failed'),
    (('result', 'parameters', 'method'), 'R'),
    (('result', 'parameters', 'stop_seconds'), 600),
    (('result', 'budget_seconds'), 2700),
    (('result', 'scored_seconds'), 14399),
    (('horizon', 'kind'), 'mechanics_prefix'),
    (('horizon', 'requested_stop_seconds'), 600),
    (('horizon', 'actual_scored_seconds'), 14399),
    (('horizon', 'nominal_seconds'), 2700),
    (('result', 'endpoint', 'status'), 'missing_organizer_baseline'),
    (('result', 'endpoint', 'score'), None),
    (('result', 'endpoint', 'score'), float('nan')),
])
def test_failed_missing_or_partial_endpoint_cannot_select(panel, path, value):
    plan, records = panel
    target = records[6]
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    before = deepcopy(records)
    with pytest.raises(ValueError):
        select_challenger(plan, records)
    # Retained failed evidence is not removed by the selector.
    assert set(records) == set(before)
    assert records[6]['result']['execution'] == before[6]['result']['execution']


def test_final_replicate_cannot_change_its_own_selection(panel):
    plan, records = panel
    plan['arms'].append(dict(index=14, case='G1', method='W', wave=5,
                             topology_seed=101, optimizer_seed=999, scored_seconds=14400))
    assert select_challenger(plan, records)['selected_method'] == 'R'
    records[14] = deepcopy(records[6])
    with pytest.raises(ValueError, match='exactly all six'):
        select_challenger(plan, records)


@pytest.mark.parametrize('status', ['method_failed', None])
def test_declared_policy_required_without_erasing_valid_endpoint(panel, status):
    plan, records = panel
    result = records[6]['result']
    if status is None:
        result.pop('policy_execution')
    else:
        result['policy_execution'] = dict(status=status, failures=['index_load_failed'])
    before = deepcopy(records)
    with pytest.raises(ValueError):
        select_challenger(plan, records)
    assert records == before
    assert result['endpoint']['status'] == 'feasible'
    assert result['execution']['status'] == 'returned'
