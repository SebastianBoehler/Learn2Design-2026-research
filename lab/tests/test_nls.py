import numpy as np

from lab.nls import ils
from lab.nls.phase import ChainRecorder, PhaseObjective

PAIRS = ([['m1', 'reflectivity'], ['m1', 'tuning'], ['m2', 'reflectivity'], ['m2', 'tuning'],
          ['s1', 'db'], ['s1', 'angle'], ['l1', 'power'], ['m1sus', 'mass']])


class FakeObjective:
    """Logit-space objective: penalised distance to a target, infeasible when power is high."""

    def __init__(self, max_calls=60):
        self.optimization_pairs = PAIRS
        self.bounds = (np.array([0, -360, 0, -360, 0, -360, 0, 0.01]),
                       np.array([1, 360, 1, 360, 10, 360, 200, 200]))
        self.calls, self.max_calls, self.time_elapsed, self.logged = 0, max_calls, 0.0, []
        self.target = np.array([0.9, 0.5, 0.1, 0.5, 0.99, 0.6, 0.3, 0.9])

    @property
    def budget_exceeded(self):
        return self.calls >= self.max_calls

    def _f(self, Z):
        U = 1 / (1 + np.exp(-np.asarray(Z, float)))
        loss = np.sum((U - self.target) ** 2, axis=1)
        grad = 2 * (U - self.target) * U * (1 - U)
        feasible = U[:, 6] < 0.5
        return loss, grad, dict(is_feasible=feasible, penalty=np.where(feasible, 0.0, 1.0))

    def vmap_value_and_grad_aux(self, Z):
        self.calls += 1
        self.time_elapsed += 1.0
        loss, grad, aux = self._f(Z)
        self.logged.append(loss)
        return loss, grad, aux

    def vmap_value_aux(self, Z):
        self.calls += 1
        loss, _, aux = self._f(Z)
        return loss, aux

    def start_logging(self):
        self.started = True


def test_phase_objective_ends_early_and_forwards_writes():
    real = FakeObjective(max_calls=1000)
    rec = ChainRecorder(16)
    phase = PhaseObjective(real, 3.0, rec)
    assert not phase.budget_exceeded
    phase.start_logging()
    phase.algorithm_str = 'x'
    assert real.algorithm_str == 'x'
    Z = np.zeros((8, 8))
    for _ in range(3):
        phase.vmap_value_and_grad_aux(Z)
    assert phase.budget_exceeded and not real.budget_exceeded
    assert phase.budget_progress_fraction == 1.0 and phase.max_time == 3.0
    assert rec.calls == 3 and all(z is not None for z in rec.best_z)


def test_recorder_maps_chunks_to_chains():
    rec = ChainRecorder(16)
    aux = dict(is_feasible=np.ones(8, bool), penalty=np.zeros(8))
    rec.record(np.full((8, 2), 1.0), np.arange(8.0), aux)
    rec.record(np.full((8, 2), 2.0), np.arange(8.0) - 10, aux)
    parents, merits = rec.parents(3)
    assert merits == [-10.0, -9.0, -8.0] and np.allclose(parents[0], 2.0)


def test_ils_accepts_only_improvements_and_stops_on_budget():
    obj = FakeObjective(max_calls=80)
    rng = np.random.default_rng(1)
    parents = rng.normal(0, 1, (8, 8))
    parents[:, 6] = -2.0  # feasible power
    start = obj._f(parents)[0]
    out = ils.run(obj, list(parents), list(start), seed=0, steps=10)
    assert obj.budget_exceeded and out['rounds'] >= 1
    assert np.all(np.asarray(out['final_parent_merits']) <= start + 1e-12)
    assert sum(v['tried'] for v in out['moves'].values()) == 8 * out['rounds']


def test_moves_unfreeze_and_flip():
    layout = ils.Layout(PAIRS, *FakeObjective().bounds)
    rng = np.random.default_rng(0)
    z = np.full(8, 27.6)
    child, _ = ils.perturb(rng, layout, z, sigma=0.0)
    assert np.all(np.abs(child[layout.free]) <= ils.FROZEN + 1e-12)
    phases = [j for j in range(8) if j not in layout.free]
    assert np.all(child[phases] == 27.6)  # resonance-parked phases stay untouched
    flipped, _ = ils.flip(rng, layout, z)
    assert np.sum(flipped == -ils.FROZEN) == 1
    X = ils.squeeze_candidates(rng, layout, np.zeros(8))
    assert np.allclose(X[:, 4], ils.FROZEN) and len(set(np.round(X[:, 5], 6))) == 8
