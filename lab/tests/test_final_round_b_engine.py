"""Public logging/clock contracts under controlled Objective test fixtures."""
from pathlib import Path
from types import SimpleNamespace
import zipfile

import jax
import numpy as np
import pytest

from lab.final_round_b.algorithm import fork_text
from lab.final_round_b.checkpoint import read_checkpoint
from lab.final_round_b.engine import evaluate, rates, run
from lab.final_round_b.selection import select_starts
from lab.final_round_b.state import State

jax.config.update('jax_enable_x64', True)


class LoggedObjective:
    """Deterministic contract fixture, not physics or a qualification score."""
    def __init__(self, *, fail=False):
        self.time_elapsed = 10.
        self.max_time = 14400.
        self.log_call_count = 0
        self.time_steps = []
        self.fail = fail
        self.n_params = 3
        self.problem_spec = {'type': 'contract_fixture'}
        self.optimization_pairs = [('component', 'angle')] * 3
        self.bounds = ([-1.] * 3, [1.] * 3)

    @property
    def budget_exceeded(self):
        return self.time_elapsed >= self.max_time

    @property
    def budget_progress_fraction(self):
        return min(1., self.time_elapsed/self.max_time)

    def vmap_value_and_grad_aux(self, points):
        if self.fail and self.log_call_count == 3:
            raise RuntimeError('explicit fixture failure')
        self.time_elapsed += 3.
        if not self.budget_exceeded:
            self.log_call_count += 1
            self.time_steps.append(self.time_elapsed)
        values = np.asarray(points)
        return np.sum(values**2, axis=1), 2*values, {'is_feasible': np.ones(8, bool)}


def inner(directory):
    return SimpleNamespace(n_chains=16, phase_log=[], b_controller_horizon=600.,
        b_screen_end_seconds=10.,
        b_qualification=True, b_directory=directory, b_source_fork={'method': 'B'},
        b_selected_pool_ids=np.arange(32), b_screen_feasible=np.ones(1024, bool),
        b_screen_candidates=np.ones((1024, 3)), b_screen_merits=np.arange(1024)/10,
        b_screen_times=np.full(1024, 9.), b_screen_loss=np.arange(1024)/10,
        b_failures=[], b1=.9, b2=.99, eps=1e-8, grad_clip=1., decay_onset=0.,
        lr=.2, lr_final_frac=.1, noise0=0., noise_final=0., noise_decay_prog=.8)


def test_full_controller_qualification_all_states_and_failure_safe_checkpoint(tmp_path):
    algorithm = inner(tmp_path)
    obj = LoggedObjective()
    run(algorithm, obj, np.arange(96).reshape(32, 3)/100, 8, 19)
    assert algorithm.b_schedule.epochs_entered == list(range(8))
    assert np.all(algorithm.b_state.count > 0)
    assert sum(algorithm.b_state.active_seconds) == pytest.approx(16*(obj.time_elapsed-10))
    state, metadata = read_checkpoint(tmp_path)
    assert metadata['status'] == 'returned' and metadata['qualification']
    assert metadata['global_horizon_seconds'] == 14400.
    assert metadata['controller']['horizon'] == 600.
    assert metadata['public_context']['n_params'] == 3
    assert state.x.shape == (32, 3)


def test_failure_keeps_last_state_and_explicit_reason(tmp_path):
    algorithm = inner(tmp_path)
    with pytest.raises(RuntimeError, match='explicit fixture failure'):
        run(algorithm, LoggedObjective(fail=True), np.ones((32, 3)), 8, 19)
    state, metadata = read_checkpoint(tmp_path)
    assert metadata['status'] == 'failed'
    assert 'explicit fixture failure' in metadata['failures'][0]
    assert state.count.sum() > 0


def test_late_returned_values_cannot_become_protection_scores():
    obj = LoggedObjective()
    obj.time_elapsed = 14398.
    s = State.create(np.ones((32, 3)), 19)
    assert evaluate(obj, s, np.arange(16), 14400.) is None
    assert np.isinf(s.best_loss).all()


def test_qualification_rotation_does_not_rescale_global_lr():
    a = inner(None)
    lr, sigma = rates(a, 300/14400)
    assert lr == pytest.approx(.2*(.1+.9*(1-300/14400)))
    assert lr != rates(a, .5)[0]
    assert sigma == 0.


def test_execution_uses_wall_clock_instead_of_evaluation_budget_fraction(monkeypatch):
    objective = LoggedObjective()
    monkeypatch.setattr(LoggedObjective, 'budget_progress_fraction', property(lambda _: .9))
    algorithm = inner(None)
    progress = []
    def capture(a, p):
        progress.append(p)
        return rates(a, p)
    monkeypatch.setattr('lab.final_round_b.engine.rates', capture)
    run(algorithm, objective, np.ones((32, 3)), 8, 19)
    assert progress[0] == pytest.approx(16/14400)
    assert max(progress) < 600/14400


def test_coincident_screen_candidates_still_select_unique_stable_ids():
    selected = select_starts(np.zeros((1024, 3)), np.zeros(1024), None,
                             ([-1]*3, [1]*3), 64, '')
    assert selected.tolist() == list(range(32))


def test_patch_preserves_native_pool_construction_and_routes_new_engine():
    root = Path(__file__).resolve().parents[2]
    package = root/'run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip'
    with zipfile.ZipFile(package) as archive:
        original = archive.read('assets/rank4_compatible.py').decode()
    fork = fork_text(original)
    assert fork.count('return run(self, obj, X, cs, random_seed)') == 1
    assert 'self.b_selected_pool_ids = keep.copy()' in fork
    assert 'starts_b = self._build_starts(obj, sub, ws=ws_index)' in fork
    compile(fork, '<B-qualified-source>', 'exec')
