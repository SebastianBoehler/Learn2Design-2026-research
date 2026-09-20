"""Exact allocation budget, replicate-sensitive gates and full-panel admission."""
import copy
import pytest
from lab.correlated_proposals import gates
from lab.correlated_proposals.protocol import assignments, required_seconds, LIMIT


def panel():
    return {index: {lane: dict(assignment=case, loss=.1 if case['method'] == 'C' else .2)
                    for lane, case in assignments(index).items()} for index in range(4, 14)}


def test_budget_and_balanced_replication():
    cases = [case for index in range(14) for case in assignments(index).values()]
    assert sum(case['stop_seconds'] for case in cases) == 84 * 3600
    assert sum(case['stop_seconds'] == 14400 for case in cases) == 20
    assert 2 * LIMIT + 300 < 96 * 3600
    for index in (4, 7):
        assert assignments(index)['a']['method'] == assignments(index + 1)['b']['method']
        assert assignments(index)['a']['optimizer_seed'] == assignments(index + 1)['b']['optimizer_seed']
        assert assignments(index)['a']['proposal_seed'] != assignments(index)['a']['optimizer_seed']
    assert required_seconds(4) == 6 * 15300 + 900
    assert required_seconds(10) == 4 * 15300 + 900
    with pytest.raises(ValueError):
        assignments(14)


def test_full_gates_and_missing_panel():
    rows = panel()
    assert gates.development(rows)['passed']
    assert gates.final(rows)['passed']
    assert not gates.development({})['passed']
    assert not gates.final({})['passed']
    del rows[11]
    assert not gates.final(rows)['passed']


@pytest.mark.parametrize('value', [None, float('nan'), float('inf'), 1.])
def test_no_cherry_picking_or_nonfinite_omission(value):
    rows = panel()
    rows[4]['a']['loss'] = value
    assert not gates.development(rows)['passed']
    assert not gates.final(rows)['passed']


def test_submission_gain_does_not_replace_native_gain():
    rows = panel()
    for lanes in rows.values():
        for row in lanes.values():
            if row['assignment']['method'] == 'N':
                row['loss'] = .05
    assert not gates.development(rows)['passed']


def test_confirmation_must_win_separately():
    rows = panel()
    for index in (10, 12):
        for row in rows[index].values():
            if row['assignment']['method'] == 'C':
                row['loss'] = .201
    assert gates.development(rows)['passed']
    assert not gates.final(rows)['passed']


def diagnostic_rows():
    original = {key: dict(sha256=key) for key in ('donors', 'covariance', 'factor', 'parents', 'original')}
    return {index: {lane: dict(assignment=case, loss=.1, screen_seconds=10.,
                correlation=dict(arrays=dict(copy.deepcopy(original), transformed=dict(sha256=case['method']))))
                for lane, case in assignments(index).items()} for index in range(4)}


def test_diagnostic_rejects_overhead_and_changed_orientation_inputs():
    rows = diagnostic_rows()
    assert gates.diagnostic(rows)['passed']
    rows[1]['a']['screen_seconds'] = 12.
    assert not gates.diagnostic(rows)['passed']
    rows = diagnostic_rows()
    rows[1]['b']['correlation']['arrays']['parents']['sha256'] = 'different'
    assert not gates.diagnostic(rows)['passed']
