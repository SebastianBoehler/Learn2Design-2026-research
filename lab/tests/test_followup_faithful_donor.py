"""Future-only faithful donor fork preserves P except the planned birth branch."""
import hashlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from lab.followup_wave import faithful_donor, portfolio


REFERENCE = Path(__file__).resolve().parents[2] / 'run_data/exp092/reference/rank4_compatible.py'


def test_source_anchor_and_fork_change_only_birth_and_observer():
    original = REFERENCE.read_text()
    changed = faithful_donor.modified_source(original)
    parent, fork = portfolio.source_text(original), portfolio.source_text(changed)
    assert changed.replace(faithful_donor.BIRTH_REPLACEMENT, faithful_donor.DONOR_BIRTH).replace(
        faithful_donor.OBSERVE_REPLACEMENT, faithful_donor.OBSERVE) == original
    assert changed.count('_faithful_birth(') == changed.count('_faithful_observe(') == 1
    assert fork.count('self._portfolio.donor(step, ci, cand_donors[pick])') == 1
    assert fork.count('rng.standard_normal(n)') == parent.count('rng.standard_normal(n)')
    compile(fork, str(REFERENCE), 'exec')
    assert hashlib.sha256(fork.encode()).hexdigest() != hashlib.sha256(parent.encode()).hexdigest()
    with pytest.raises(ValueError, match='source anchor'):
        faithful_donor.modified_source(original.replace('self._ksig(j) * rng.standard_normal(n)', '0.'))


def test_actual_births_alternate_and_preserve_rng_stream(tmp_path):
    inner = SimpleNamespace(_portfolio=SimpleNamespace(ids=np.arange(16)))
    row = {}
    tickets = faithful_donor.Tickets(inner, tmp_path, row)
    rng, parent_rng = np.random.default_rng(42), np.random.default_rng(42)
    base = np.array([-2., 0., 3.])
    obj = SimpleNamespace(time_elapsed=100., eval_count=16, time_steps=[101.])
    for ordinal in range(4):
        draw = rng.standard_normal(3)
        np.testing.assert_array_equal(draw, parent_rng.standard_normal(3))
        donor = ('topology', 0.1, 2., ordinal)
        actual = tickets.birth(10 + ordinal, ordinal, donor, base, draw, .7, obj)
        np.testing.assert_array_equal(actual, base if ordinal % 2 == 0 else base + .7 * draw)
        data = np.load(tmp_path / row['faithful_donor']['tickets'][-1]['artifact']['file'])
        np.testing.assert_array_equal(data['would_perturb'], base + .7 * draw)
    assert rng.standard_normal() == parent_rng.standard_normal()
    assert row['faithful_donor']['simulator_evaluations_added'] == 0


def test_returns_use_only_existing_evaluations(tmp_path):
    inner = SimpleNamespace(_portfolio=SimpleNamespace(ids=np.arange(16)))
    row = {}
    tickets = faithful_donor.Tickets(inner, tmp_path, row)
    obj = SimpleNamespace(time_elapsed=10., eval_count=16, time_steps=[10.5, 11.])
    tickets.birth(10, 0, ('t', .1, 1., 2), np.array([1.]), np.array([2.]), .7, obj)
    tickets.birth(10, 8, ('t', .1, 1., 3), np.array([1.]), np.array([2.]), .7, obj)
    values, flags = np.full(16, 5.), np.ones(16, dtype=bool)
    values[0] = .8
    tickets.observe(11, obj, values, flags)
    item = row['faithful_donor']['tickets'][0]['returns'][0]
    assert item == dict(age=1, eval_index=0, seconds=10.5, feasible=True,
                        loss=.8, best_feasible=.8)
    assert row['faithful_donor']['tickets'][1]['returns'][0]['seconds'] == 11.
    inner._portfolio.ids[0] = 100
    obj.eval_count = 32
    tickets.observe(42, obj, values, flags)
    assert len(row['faithful_donor']['tickets'][0]['returns']) == 1


def test_build_uses_isolated_fork_and_original_asset_location(tmp_path):
    baseline_row, changed_row = {}, {}
    baseline = portfolio.build(REFERENCE, tmp_path, baseline_row, 201108)
    changed = faithful_donor.build(REFERENCE, tmp_path, changed_row, 201108)
    assert type(changed.inner) is not type(baseline.inner)
    assert changed.module.__file__ == str(REFERENCE)
    assert changed_row['algorithm_source']['parent_fork_sha256'] == baseline_row['algorithm_source']['fork_sha256']
    assert changed_row['method_mechanism']['method'] == 'FAITHFUL_DONOR'
    assert changed_row['portfolio_semantics'] == baseline_row['portfolio_semantics']
    for name in ('n_chains', 'deme2_frac', 'deme_select', 'select_keep_moments',
                 'kick_mode', 'kick_diverse', 'kick_sigma', 'lr'):
        assert getattr(changed.inner, name) == getattr(baseline.inner, name)
