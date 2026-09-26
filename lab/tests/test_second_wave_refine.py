"""Analytic public-API fixtures verify refinement mechanics without task scoring."""
from pathlib import Path
import numpy as np
import pytest
from lab.second_wave import refine
from lab.second_wave import refine_audit as audit

REFERENCE = Path(__file__).resolve().parents[2]/'run_data/exp092/reference/rank4_compatible.py'


class AnalyticObjective:
    """Deterministic calculus fixture; no simulator, topology or donor evaluations."""
    n_params = 3
    bounds = np.array([[0.,0.,0.], [1.,1.,1.]])
    max_time = 14400

    def __init__(self, cap_after=None, chunk_size=8):
        self.eval_count = 0
        self.time_elapsed = 0.
        self.loss_history, self.is_feasible_history, self.time_steps = [], [], []
        self.logged = False
        self.starts = 0
        self.warmed = set()
        self.cap_after = cap_after
        self.chunk_size = chunk_size

    @property
    def budget_exceeded(self):
        return self.eval_count >= 5328

    @property
    def budget_progress_fraction(self):
        return self.time_elapsed / 14400

    def set_space_mode(self, *args, **kwargs):
        assert not self.logged

    def warmup_vmap_value_aux(self, batch_size):
        assert not self.logged
        self.warmed.add(('value', batch_size))

    def warmup_vmap_value_and_grad_aux(self, batch_size):
        assert not self.logged
        if batch_size > self.chunk_size:
            raise MemoryError('analytic shape rejection')
        self.warmed.add(('gradient', batch_size))

    def start_logging(self):
        assert not self.logged and self.eval_count == 0
        self.logged = True
        self.starts += 1

    def calculate(self, points, gradient):
        assert self.logged
        x = np.asarray(points)
        assert ('gradient' if gradient else 'value', len(x)) in self.warmed
        loss = 10. + np.sum(x*x, axis=1)
        flags = np.ones(len(x), dtype=bool)
        aux = dict(is_feasible=flags, penalty=np.zeros(len(x)),
                   power_values=dict(hard=x*x+1, soft=np.abs(x)+2, detector=x*x+3),
                   violations=np.maximum(x, 0))
        self.eval_count += len(x)
        self.time_elapsed += .04
        if self.cap_after and self.eval_count >= self.cap_after:
            self.time_elapsed = 1800.
        self.loss_history.append(loss.copy())
        self.is_feasible_history.append(flags.copy())
        self.time_steps.append(self.time_elapsed)
        return (loss, 2*x, aux) if gradient else (loss, aux)

    def vmap_value_aux(self, points):
        return self.calculate(points, False)

    def vmap_value_and_grad_aux(self, points):
        return self.calculate(points, True)


def prepared(tmp_path):
    row = {}
    algorithm = refine.build(REFERENCE, tmp_path, row, 201108)
    # Only donor/context setup is replaced with deterministic local fixture state.
    # The original source executes its warmup, screen, full acquisition and handoff.
    algorithm.inner.prepare = lambda *args, **kwargs: None
    algorithm.inner._load_index = lambda obj: None
    algorithm.inner._build_starts = lambda *args, **kwargs: np.random.default_rng(7).uniform(.2,.8,(16,3))
    return algorithm, row


def test_complete_acquisition_and_real_native_continuation(tmp_path):
    algorithm, row = prepared(tmp_path)
    objective = AnalyticObjective()
    algorithm.optimize(objective, random_seed=200108)
    assert objective.starts == 1 and objective.eval_count == 5328
    assert row['method_mechanism']['completed_rounds'] == 33
    assert row['method_mechanism']['completed_updates'] == 32
    assert algorithm.correction_age.global_step == 33
    np.testing.assert_array_equal(algorithm.correction_age.ages, 33)
    report = refine.verify(row, tmp_path, pilot=True)
    assert report['passed'] and report['acquisition_evaluations'] == 5312
    with np.load(tmp_path/'handoff-state.npz') as state:
        assert len(set(state['selected_indices'])) == 16
        assert all(np.sum(state['origins'] == origin) >= 4 for origin in (0,1))
        assert np.any(state['m'] != 0.) and np.any(state['v'] != 0.)
        assert not np.array_equal(state['best_x'], state['candidates'])
    with pytest.raises(ValueError, match='single-use'):
        algorithm.optimize(objective)


def test_acquisition_cap_preserves_partial_actual_round_and_never_hands_off(tmp_path):
    algorithm, row = prepared(tmp_path)
    objective = AnalyticObjective(cap_after=1104)
    with pytest.raises(ValueError, match='1800-second'):
        algorithm.optimize(objective, random_seed=200108)
    assert objective.eval_count == 1104 and objective.starts == 1
    record = row['method_mechanism']['records'][-1]
    assert record['name'] == 'round-00' and not record['complete']
    data = audit.load_record(tmp_path, record['artifact'])
    assert data['candidates'].shape == (16,3)
    np.testing.assert_array_equal(data['gradient'], 2*data['candidates'])
    assert 'handoff_state' not in row and 'main_started_seconds' not in row
    with pytest.raises(ValueError, match='incomplete'):
        refine.verify(row, tmp_path)


def test_all_refinement_batches_reuse_only_warmed_native_chunk_shapes(tmp_path):
    algorithm, row = prepared(tmp_path)
    objective = AnalyticObjective(chunk_size=6)
    algorithm.optimize(objective, random_seed=200108)
    assert objective.warmed == {('value',32),('gradient',6),('gradient',4)}
    assert refine.verify(row, tmp_path)['passed']


def test_feasibility_prioritizes_cell_seeds_and_diversity_preserves_quotas():
    origins, clocks = np.repeat([0,1],64), np.arange(128)%2
    scores = np.full(128, 5000.)
    feasible = np.ones(128, dtype=bool)
    scores[0], feasible[0] = -1e6, False
    fp = np.zeros((128,2))
    first = refine.admit(scores, feasible, fp, origins, clocks)
    assert first.tolist() == refine.admit(scores, feasible, fp, origins, clocks).tolist()
    assert 0 not in first[:8]  # Diverse remainder may admit a finite infeasible state.
    assert len(set(first)) == 16
    np.testing.assert_array_equal(clocks[first], np.arange(16)%2)
    assert all(sum(origins[first] == i) >= 4 for i in (0,1))
    with pytest.raises(ValueError, match='origin-clock'):
        refine.admit(np.full(128,np.inf), feasible, fp, origins, clocks)


def test_frozen_source_and_restore_anchors_are_bound():
    source = REFERENCE.read_text()
    transformed = refine.source_text(source)
    assert 'self.correction_age.ages[:] = 32' in transformed
    assert 'self.correction_age.global_step = 32' in transformed
    assert 'step = 32\n        t0' in transformed
    assert transformed.count('self._refine_acquire(') == 1
    with pytest.raises(ValueError, match='frozen'):
        refine.source_text(source+'\n')


def test_handoff_tampering_and_missing_raw_output_fail_validation(tmp_path):
    algorithm, row = prepared(tmp_path)
    algorithm.optimize(AnalyticObjective(), random_seed=200108)
    artifact = tmp_path/'handoff-state.npz'
    payload = bytearray(artifact.read_bytes())
    payload[-20] ^= 1
    artifact.write_bytes(payload)
    with pytest.raises(ValueError, match='identity'):
        refine.verify(row, tmp_path)
