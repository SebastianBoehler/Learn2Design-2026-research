"""Candidate C source isolation, fake-clock invariance and observed displacement."""
import ast
import copy
import hashlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from lab.next_wave import cooling, portfolio

REFERENCE = Path(__file__).resolve().parents[2] / 'run_data/exp092/reference/rank4_compatible.py'


def test_source_changes_only_the_single_learning_rate_assignment():
    original = REFERENCE.read_text()
    p, c = portfolio.source_text(original), cooling.source_text(original)
    assert c.replace(cooling.C_ASSIGNMENT, cooling.LR_ASSIGNMENT, 1) == p
    assert hashlib.sha256(c.encode()).hexdigest() == cooling.FORK_SHA256
    assert hashlib.sha256(p.encode()).hexdigest() == cooling.P_FORK_SHA256
    with pytest.raises(ValueError, match='registered'):
        cooling.source_text(original + '\n')


@pytest.mark.parametrize('k,expected', [(0, .2), (3500, .11), (7000, .02), (9000, .02)])
def test_full_schedule_and_floor(k, expected):
    assert cooling.alpha(k) == pytest.approx(expected, abs=1e-16)


@pytest.mark.parametrize('k', [-1, 1.2, True])
def test_invalid_update_indices_fail(k):
    with pytest.raises(ValueError, match='integer'):
        cooling.alpha(k)


def actual_rate_kernel():
    tree = ast.parse(cooling.source_text(REFERENCE.read_text()))
    assignments = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            assignments.setdefault(ast.unparse(node.targets[0]), []).append(node)
    prog = next(n for n in assignments['prog'] if ast.unparse(n.value) == 'obj.budget_progress_fraction')
    q = assignments['q'][0]
    lr = assignments['lr_t'][0]
    return compile(ast.Module(body=[prog, q, lr], type_ignores=[]), 'actual-cooling-rate', 'exec')


def test_actual_source_uses_update_index_under_different_fake_clocks():
    class Clock:
        def __init__(self, seconds):
            self.seconds = seconds
        @property
        def budget_progress_fraction(self):
            return self.seconds / 14400
        def evaluate(self, *args, **kwargs):
            raise AssertionError('zero Objective evaluations permitted')
    rates = []
    for seconds in (0., 1098.9, 7200., 14399.):
        row = {}
        self = SimpleNamespace(decay_onset=0., _cooling_rate=cooling.Schedule(row))
        env = dict(self=self, obj=Clock(seconds), step=1)
        exec(actual_rate_kernel(), env)
        assert row['cooling']['trace'] == [[0, .2, seconds / 14400]]
        rates.append(env['lr_t'])
    assert rates == [.2] * 4


def test_real_build_keeps_p_isolated_and_preserves_optimizer_configuration(tmp_path):
    baseline_row, changed_row = {}, {}
    baseline = portfolio.build(REFERENCE, tmp_path, baseline_row, 201108)
    before = type(baseline.inner).optimize
    changed = cooling.build(REFERENCE, tmp_path, changed_row, 201108)
    assert type(baseline.inner).optimize is before
    assert type(changed.inner) is not type(baseline.inner)
    assert type(changed.inner).optimize is not before
    assert '_cooling_rate' not in baseline.inner.__dict__
    for name in ('lr', 'lr_final_frac', 'n_chains', 'grad_clip', 'noise0', 'noise_final',
                 'select_keep_moments', 'select_fracs', 'deme2_kick_schedule',
                 'deme2_frac', 'deme_select', 'kick_mode', 'kick_sigma'):
        assert getattr(changed.inner, name) == getattr(baseline.inner, name)
    assert changed_row['method_mechanism']['method'] == cooling.METHOD
    assert changed_row['algorithm_source']['fork_sha256'] == cooling.FORK_SHA256
    assert changed_row['algorithm_source']['portfolio_fork_sha256'] == cooling.P_FORK_SHA256
    assert changed_row['portfolio_semantics'] == baseline_row['portfolio_semantics']
    assert cooling.verify_trace(dict(cooling.specification(), trace=[[0, .2, .1]])) == 1


def states():
    g = np.array([[2., -1., 0.], [.0001, -.02, 1.]])
    x = np.ones_like(g)
    clipped = g * np.minimum(1., 1. / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
    first = dict(step=np.array(1), x=x, grad=g, m=np.zeros_like(g), v=np.zeros_like(g),
                 age=np.zeros(2), lineage=np.arange(2))
    second = dict(step=np.array(2), x=x-.2*clipped/(np.abs(clipped)+1e-8), lineage=np.arange(2))
    return first, second


def test_actual_displacement_validator_rejects_wall_clock_rate_even_with_honest_metadata():
    first, second = states()
    cooling.verify_first_update(first, second)
    second['x'] = first['x'] + (second['x']-first['x']) * (.1873/.2)
    with pytest.raises(AssertionError, match='displacement'):
        cooling.verify_first_update(first, second)


@pytest.mark.parametrize('change', ['alpha', 'index', 'clock', 'specification', 'missing'])
def test_trace_validator_rejects_silent_drift(change):
    row = {}
    schedule = cooling.Schedule(row)
    schedule(0, .1); schedule(1, .2)
    record = copy.deepcopy(row['cooling'])
    assert cooling.verify_trace(record) == 2
    if change == 'alpha':
        record['trace'][1][1] += .001
    elif change == 'index':
        record['trace'][1][0] = 2
    elif change == 'clock':
        record['trace'][1][2] = .09
    elif change == 'specification':
        record['decay_waves'] = 7001
    else:
        record['trace'] = []
    with pytest.raises(ValueError, match='cooling'):
        cooling.verify_trace(record)


def test_trace_recorder_rejects_skipped_and_repeated_updates():
    schedule = cooling.Schedule({})
    schedule(0, .1)
    with pytest.raises(ValueError, match='sequence'):
        schedule(2, .2)
    with pytest.raises(ValueError, match='sequence'):
        schedule(0, .2)
    with pytest.raises(ValueError, match='backwards'):
        schedule(1, .05)


def test_verify_hook_checks_source_trace_and_retained_displacement(tmp_path, monkeypatch):
    from lab.public_reference.screen_audit import retain
    first, second = states()
    records = [dict(kind='evaluated-before-update', **retain(tmp_path/f'state-{i}.npz', state))
               for i, state in enumerate((first, second))]
    row = dict(method_mechanism=dict(method=cooling.METHOD), portfolio_audit=dict(states=records),
        algorithm_source=dict(portfolio_fork_sha256=cooling.P_FORK_SHA256,
            fork_sha256=cooling.FORK_SHA256, learning_rate_schedule=cooling.specification()))
    schedule = cooling.Schedule(row)
    schedule(0, .1); schedule(1, .2)
    def check_parent(parent, directory, pilot):
        assert parent['method_mechanism']['method'] == 'PORTFOLIO'
        assert directory == tmp_path and pilot
        return dict(valid=True)
    monkeypatch.setattr(portfolio, 'verify', check_parent)
    result = cooling.verify(row, tmp_path, pilot=True)
    assert result['updates_checked'] == 2 and result['first_update_reconstructed']
    row['algorithm_source']['fork_sha256'] = cooling.P_FORK_SHA256
    with pytest.raises(ValueError, match='source identity'):
        cooling.verify(row, tmp_path, pilot=True)
