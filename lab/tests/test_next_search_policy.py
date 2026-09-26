"""Acquisition equivalence and an audited native admission hook, without scoring."""
from types import SimpleNamespace
import numpy as np
import pytest
from lab.next_search import policy
from lab.cma_population import policy as baseline
from lab.cma_population.population import Population


class Objective:
    bounds = np.array([[-1.]*4, [1.]*4])
    budget_exceeded = False
    def __init__(self):
        self.loss_history = []; self.is_feasible_history = []; self.time_elapsed = 0.
        self.time_steps = []
    @property
    def eval_count(self):
        return sum(len(value) for value in self.loss_history)
    def evaluate(self, x):
        values = np.sum(x*x, axis=1)
        self.loss_history.append(values.copy()); self.is_feasible_history.append(np.ones(len(x), bool))
        self.time_elapsed += len(x)*.01
        self.time_steps.append(self.time_elapsed)
        return values, x.copy()


class Algorithm:
    def __init__(self, module):
        self.inner = SimpleNamespace(_merit_chunked=self.merit)
        self._screen_once = self.screen
        self._chunked_vg_aux = self.gradient
    def gradient(self, obj, points):
        values, _ = obj.evaluate(points)
        return values, 2*points, np.ones(len(points), bool), np.zeros(len(points))
    def screen(self, obj):
        x = np.random.default_rng(18).normal(size=(1024, 4))
        merit, fp = obj.evaluate(x)
        return x, merit, fp
    def merit(self, obj, x, collect_fp):
        assert collect_fp
        return obj.evaluate(x)


@pytest.fixture
def builders(monkeypatch):
    module = SimpleNamespace(source_fork={'test': 'shared'})
    monkeypatch.setattr(policy, 'load', lambda path: module)
    monkeypatch.setattr(policy, 'FreshAlgorithm', Algorithm)
    monkeypatch.setattr(baseline, 'native', lambda path, corrected: module)
    monkeypatch.setattr(baseline, 'FreshAlgorithm', Algorithm)
    # Actual fixed-U random streams; avoid requiring a CMA package for a non-CMA policy test.
    class FixedPopulation(Population):
        def __init__(self, means, method, seed):
            assert method == 'U'
            self.method = method; self.means = np.asarray(means).copy()
            self.rng = [np.random.RandomState(seed+i) for i in range(4)]
            self.strategies = []; self.pending = {}
    monkeypatch.setattr(policy, 'Population', FixedPopulation)
    monkeypatch.setattr(baseline, 'Population', FixedPopulation)


def test_q_and_u_evaluate_identical_complete_populations_and_preserve_merits(tmp_path, builders):
    rows, algorithms, objects, pools = {}, {}, {}, {}
    for method in ('Q', 'U'):
        directory = tmp_path/method; directory.mkdir()
        row, obj = {}, Objective()
        alg = policy.build(None, method, directory, row, 17)
        pools[method] = alg._screen_once(obj)
        rows[method], algorithms[method], objects[method] = row, alg, obj
    for name in ('initial-screen.npz', 'proposals.npz'):
        with np.load(tmp_path/'Q'/name) as q, np.load(tmp_path/'U'/name) as u:
            assert set(q.files) == set(u.files)
            for key in q.files:
                np.testing.assert_array_equal(q[key], u[key])
    assert len(objects['Q'].loss_history) == len(objects['U'].loss_history) == 257
    assert rows['Q']['proposal']['evaluations'] == 8192
    qx, qm, qfp = pools['Q']
    np.testing.assert_array_equal(qm, np.sum(qx*qx, axis=1))
    positions = algorithms['Q'].inner._quota_admission(objects['Q'], qx, qm, qfp)
    algorithms['Q']._chunked_vg_aux(objects['Q'], qx[positions])
    assert rows['Q']['quota_admission_called'] == 1
    with np.load(tmp_path/'Q'/'quota-selection.npz') as choice:
        assert choice['selected_origins'].tolist() == [-1, 0, 1, 2, 3]*3+[-1]
        np.testing.assert_array_equal(choice['selected_merits'], qm[positions])
    with np.load(tmp_path/'Q'/'selected-starts.npz') as saved:
        np.testing.assert_array_equal(saved['candidates'], qx[positions])


def test_admission_rejects_any_score_change_before_native_search(tmp_path, builders):
    alg = policy.build(None, 'Q', tmp_path, {}, 17); obj = Objective()
    x, merit, fp = alg._screen_once(obj)
    changed = merit.copy(); changed[0] -= .01
    with pytest.raises(AssertionError):
        alg.inner._quota_admission(obj, x, changed, fp)


def test_gradient_requires_admission_and_exact_chosen_starts(tmp_path, builders):
    alg = policy.build(None, 'Q', tmp_path, {}, 17); obj = Objective()
    x, merit, fp = alg._screen_once(obj)
    with pytest.raises(ValueError, match='audited'):
        alg._chunked_vg_aux(obj, x[:16])
    positions = alg.inner._quota_admission(obj, x, merit, fp)
    wrong = x[positions].copy(); wrong[0, 0] += .01
    with pytest.raises(AssertionError):
        alg._chunked_vg_aux(obj, wrong)


def test_control_methods_delegate_unchanged(monkeypatch):
    calls = []
    monkeypatch.setattr(policy, 'reference', lambda *args: calls.append(args) or 'exact-control')
    monkeypatch.setattr(policy, 'sampled', lambda algorithm, directory, row: algorithm)
    for method in ('N', 'U', 'S'):
        assert policy.build('path', method, 'directory', {}, 1) == 'exact-control'
    assert [args[1] for args in calls] == ['N', 'U', 'S']
    with pytest.raises(ValueError):
        policy.build('path', 'unknown', 'directory', {}, 1)


def test_source_hook_replaces_only_admission_after_existing_age_patch(monkeypatch):
    original = 'prefix\n'+policy.ADMISSION_ANCHOR+'\nsuffix'
    monkeypatch.setattr(policy, 'source_text', lambda source, corrected: source)
    changed = policy.quota_source(original)
    assert changed.replace('            keep = self._quota_admission(obj, C, merits, fps)\n', '') == original
    with pytest.raises(ValueError, match='anchor'):
        policy.quota_source(original+original)


def test_sparse_snapshots_bind_the_evaluated_points_and_gradient_without_mutation(tmp_path):
    algorithm, obj, row = Algorithm(None), Objective(), {}
    wrapped = policy.sampled(algorithm, tmp_path, row)
    points = np.arange(64, dtype=float).reshape(16, 4)
    for wave in range(1, 52):
        evaluated = points + wave
        answer = wrapped._chunked_vg_aux(obj, evaluated)
        np.testing.assert_array_equal(answer[1], 2*evaluated)
    assert len(row['trajectory_samples']['samples']) == 2
    for wave in (1, 50):
        with np.load(tmp_path/f'trajectory-{wave:06d}.npz') as sample:
            np.testing.assert_array_equal(sample['points'], points+wave)
            np.testing.assert_array_equal(sample['grad'], 2*(points+wave))
            assert sample['eval_count_after']-sample['eval_count_before'] == 16
            assert sample['logged_seconds'] <= sample['completed_seconds']
    assert row['trajectory_samples']['recording_seconds'] >= 0
