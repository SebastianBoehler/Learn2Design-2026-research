"""Exact acquisition, submitted-kernel preservation and protected restart ancestry."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from lab.second_wave import portfolio
from lab.second_wave.portfolio_audit import Audit
from lab.reset_age.mixed import source_text as submitted_source
from lab.cma_population import policy as baseline
from lab.cma_population.population import Population

REFERENCE = Path(__file__).resolve().parents[2]/'run_data/exp092/reference/rank4_compatible.py'


class Objective:
    bounds = np.array([[-1.]*4, [1.]*4])
    budget_exceeded = False
    def __init__(self):
        self.loss_history = []; self.is_feasible_history = []; self.time_elapsed = 0.
    @property
    def eval_count(self):
        return sum(len(value) for value in self.loss_history)
    def evaluate(self, points):
        values = np.sum(points*points, axis=1)
        self.loss_history.append(values.copy())
        self.is_feasible_history.append(np.ones(len(points), bool))
        self.time_elapsed += len(points)*.01
        return values, points.copy()


class Algorithm:
    def __init__(self, module):
        self.inner = SimpleNamespace(_merit_chunked=self.merit)
        self._screen_once = self.screen
        self._chunked_vg_aux = self.gradient
    def gradient(self, obj, points):
        values, _ = obj.evaluate(points)
        return values, 2*points, np.ones(len(points), bool), np.zeros(len(points))
    def screen(self, obj):
        points = np.random.default_rng(18).normal(size=(1024, 4))
        merit, fingerprints = obj.evaluate(points)
        return points, merit, fingerprints
    def merit(self, obj, points, collect_fp):
        assert collect_fp
        return obj.evaluate(points)


def test_source_changes_only_admission_and_observation():
    class RemoveAudit(ast.NodeTransformer):
        def visit_Expr(self, node):
            if isinstance(node.value, ast.Call) and ast.unparse(node.value.func).startswith('self._portfolio.'):
                return None
            return self.generic_visit(node)
        def visit_Assign(self, node):
            if isinstance(node.value, ast.Call) and ast.unparse(node.value.func) == 'self._portfolio_admission':
                return None
            return self.generic_visit(node)
    original = REFERENCE.read_text()
    changed = RemoveAudit().visit(ast.parse(portfolio.source_text(original)))
    assert ast.dump(changed) == ast.dump(ast.parse(submitted_source(original)))
    compile(portfolio.source_text(original), 'portfolio', 'exec')


def test_admission_preserves_four_best_per_source_and_stable_distinct_slots():
    x = np.random.default_rng(17).normal(size=(9216, 3))
    merits = np.ones(9216)
    fp = np.zeros((9216, 2))
    selected = portfolio.select(x, merits, fp)
    np.testing.assert_array_equal(selected, np.r_[np.arange(8), np.arange(1024, 1032)])
    merits[:1017] = np.inf
    with pytest.raises(ValueError, match='fewer than eight'):
        portfolio.select(x, merits, fp)


@pytest.fixture
def built(tmp_path, monkeypatch):
    module = SimpleNamespace(source_fork={'test': 'same'})
    class Submitted(Algorithm):
        def __init__(self, module):
            super().__init__(module)
            for name, value in dict(n_chains=16, deme2_frac=.5, deme_select='within', crossover_frac=0.,
                es_frac=0., polyak_ema=0., kick_mode='donor', kick_diverse=True,
                select_keep_moments=False, polish_start=0.).items():
                setattr(self.inner, name, value)
    class FixedPopulation(Population):
        def __init__(self, means, method, seed):
            assert method == 'U'
            self.method = method; self.means = np.asarray(means).copy()
            self.rng = [np.random.RandomState(seed+i) for i in range(4)]
            self.strategies = []; self.pending = {}
    monkeypatch.setattr(portfolio, 'load', lambda path: module)
    monkeypatch.setattr(portfolio, 'FreshAlgorithm', Submitted)
    monkeypatch.setattr(baseline, 'native', lambda path, corrected: module)
    monkeypatch.setattr(baseline, 'FreshAlgorithm', Algorithm)
    monkeypatch.setattr(portfolio, 'Population', FixedPopulation)
    monkeypatch.setattr(baseline, 'Population', FixedPopulation)
    row, obj = {}, Objective()
    alg = portfolio.build(None, tmp_path, row, 201108)
    return alg, row, obj


def test_exact_fixed_u_acquisition_and_true_protected_admission(tmp_path, built):
    alg, row, obj = built
    pool, merit, fp = alg._screen_once(obj)
    other = tmp_path/'U'; other.mkdir()
    urow, uobj = {}, Objective()
    control = baseline.build(None, 'U', other, urow, 201108)
    control._screen_once(uobj)
    for filename in ('initial-screen.npz', 'proposals.npz'):
        with np.load(tmp_path/filename) as actual, np.load(other/filename) as expected:
            for name in actual.files:
                np.testing.assert_array_equal(actual[name], expected[name])
    keep = alg.inner._portfolio_admission(obj, pool, merit, fp)
    assert np.all(keep[:8] < 1024) and np.all(keep[8:] >= 1024)
    result = alg._chunked_vg_aux(obj, pool[keep])
    loss, grad, flags, penalty = result
    alg.inner._portfolio.evaluated(1, obj, pool[keep], np.zeros((16, 4)), np.zeros((16, 4)),
        np.zeros(16, int), pool[keep], np.full(16, np.inf), loss, grad, flags, penalty)
    (tmp_path/'curve.json').write_text(json.dumps([dict(losses=loss.tolist(), feasible=flag.tolist())
        for loss, flag in zip(obj.loss_history, obj.is_feasible_history, strict=True)]))
    assert portfolio.verify(row, tmp_path, pilot=True)['admission_counts'] == [8, 8]
    with pytest.raises(ValueError, match='schedule'):
        portfolio.verify(row, tmp_path, pilot=False)
    with pytest.raises(ValueError, match='lifecycle'):
        alg.inner._portfolio_admission(obj, pool, merit, fp)


def test_best_archive_parent_identity_and_donor_resets_are_distinct(tmp_path):
    row = {}; audit = Audit(tmp_path, row)
    audit.best_ids[0] = 0
    audit.donor(10, 0, ('public-topology', 2., -.1, 75))
    audit.selection(11, [1], [0])
    events = row['portfolio_audit']['events']
    assert events[0]['lineage'] == 16 and events[0]['donor']['entry_index'] == 75
    assert events[1]['parent_lineage'] == 0
    assert audit.ids[0] == 16 and audit.ids[1] == 17
    with pytest.raises(ValueError, match='crossed'):
        audit.selection(12, [8], [0])


def test_recorded_evaluated_state_precedes_update(tmp_path):
    row = {}; audit = Audit(tmp_path, row)
    x = np.ones((16, 3)); m = np.full_like(x, .2); v = np.full_like(x, .04)
    audit.evaluation_counts = (0, 16)
    audit.evaluated(1, SimpleNamespace(time_elapsed=123.), x, m, v, np.full(16, 7),
        x, np.full(16, np.inf), np.arange(16), 2*x, np.ones(16, bool), np.zeros(16))
    x[:] = 99; m[:] = 99; v[:] = 99
    with np.load(tmp_path/row['portfolio_audit']['states'][0]['file']) as state:
        np.testing.assert_array_equal(state['x'], 1.)
        np.testing.assert_array_equal(state['m'], .2)
        np.testing.assert_array_equal(state['v'], .04)
        np.testing.assert_array_equal(state['age'], 7)


def test_real_submitted_configuration_keeps_four_clocks_in_each_source(tmp_path):
    row = {}
    alg = portfolio.build(REFERENCE, tmp_path, row, 201108)
    assert alg.inner.deme_select == 'within' and alg.inner.deme2_frac == .5
    assert alg.inner.deme2_kick_schedule == (.32, .52)
    assert row['portfolio_semantics']['corrected_slots'] == list(range(0, 16, 2))
    assert row['algorithm_source']['submitted_fork_sha256'] == 'aa26cd2561287bffca3846822af56312620cdf7553486047d667777796405c71'


def test_partial_final_gradient_is_not_labeled_fully_evaluated(tmp_path):
    row = {}; audit = Audit(tmp_path, row)
    audit.evaluation_counts = (100, 104)
    x = np.zeros((16, 3))
    audit.evaluated(50, SimpleNamespace(time_elapsed=14_400.01), x, x, x, np.zeros(16),
        x, np.full(16, np.inf), np.ones(16), x, np.ones(16, bool), np.zeros(16))
    assert row['portfolio_audit']['states'][0]['kind'] == 'incomplete-return-before-update'
