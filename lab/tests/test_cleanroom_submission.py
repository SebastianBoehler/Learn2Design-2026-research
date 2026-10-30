"""Acceptance tests for the clean-room LC16 package (SPEC section 9), CPU only."""
import ast
import importlib.util
import math
from pathlib import Path

import h5py
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
PKG = ROOT / 'run_data/day-review-20261011/cleanroom/package'
if not (PKG).exists():  # local, untracked run_data package
    pytest.skip('needs the untracked package under run_data/', allow_module_level=True)
spec = importlib.util.spec_from_file_location('cleanroom_submission', PKG / 'submission.py')
sub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sub)

T0 = 'CGFBHHFHG-LSSLSSSSDSSL'


class FakeObjective:
    """Scripted clock / progress; no simulator."""

    def __init__(self, prog_step=0.01, time_step=1.0):
        self.prog, self.t, self.prog_step, self.time_step = 0.0, 0.0, prog_step, time_step

    @property
    def budget_exceeded(self):
        return self.prog >= 1.0

    @property
    def budget_progress_fraction(self):
        return min(self.prog, 1.0)

    @property
    def time_elapsed(self):
        return self.t

    def tick(self):
        self.prog += self.prog_step
        self.t += self.time_step


def bare_algorithm(n=4, obj=None, seed=0):
    alg = sub.LC16Cleanroom()
    alg.obj, alg.rng, alg.n = obj or FakeObjective(), np.random.default_rng(seed), n
    alg.lb, alg.ub = np.zeros(n), np.ones(n) * 10
    alg.keys = [f"'c{i}'|'mass'" for i in range(n)]
    alg.notes, alg.best_feasible, alg.cs, alg.vs = [], np.inf, 8, 32
    alg.kick_pool = np.zeros((0, n))
    return alg


def quadratic_grad_eval(obj):
    def grad_eval(z):
        obj.tick()
        loss = np.sum(z ** 2, axis=1)
        return loss, loss.copy(), 2 * z
    return grad_eval


# 1, 2 -------------------------------------------------------------------------
def test_pair_key_and_property_token():
    assert sub.pair_key(('boundary01', 'power')) == "'boundary01'|'power'"
    assert sub.property_token("'boundary01'|'power'") == 'power'
    coupled = [['mr11_ml12', 'length'], ['mr21_ml22', 'length']]
    assert sub.pair_key(coupled) == "['mr11_ml12', 'length']|['mr21_ml22', 'length']"
    assert sub.property_token(sub.pair_key(coupled)) == "['mr21_ml22', 'length']"
    from lab.structgen.library import pair_key
    assert sub.pair_key(coupled) == pair_key(coupled)


def test_transplant_toy():
    keys = ["'a'|'mass'", "'b'|'mass'", "'c'|'reflectivity'", "'d'|'tuning'"]
    donor = {"'a'|'mass'": 5, "'x'|'mass'": 1, "'y'|'mass'": 3, "'c'|'reflectivity'": 12}
    x = sub.transplant(donor, keys, np.zeros(4), np.full(4, 10.0))
    np.testing.assert_allclose(x, [5, 3, 10, 5])


def test_logit_round_trip_keeps_saturated_values():
    u = np.array([0.0, 1e-13, 0.5, 1.0])
    np.testing.assert_allclose(sub.sigmoid(sub.logit_clip(u)), [1e-12, 1e-12, 0.5, 1 - 1e-12], rtol=1e-6)
    assert np.isinf(sub.merit([np.nan], [True], [0.0])[0])
    np.testing.assert_allclose(sub.merit([0.3, 0.3], [True, False], [0.0, 2.5]), [0.3, 1002.5])


# 3 ----------------------------------------------------------------------------
def test_rotation_and_orbit():
    from lab.structgen.symmetry import turn_topology
    assert sub.turn_topology(T0) == 'HDBEEFFEH-SSLSLSSLSDSS' == turn_topology(T0)
    cur = T0
    for _ in range(4):
        cur = sub.turn_topology(cur)
    assert cur == T0
    assert len(sub.own_orbit(T0)) == 4
    assert sub.own_orbit('short') == {'short'}


def _library(n):
    keys = [f"'c{i}'|'mass'" for i in range(n)]
    orbit = sorted(sub.own_orbit(T0))
    other = ['AAAAAAAAA-SSSSSSSSSSSS', 'BBBBBBBBB-LLLLLLLLLLLL']
    topos = orbit + other
    return [dict(topology=t, kv={k: float(j + 1) for k in keys}, loss=-0.5, prior=0.2)
            for j, t in enumerate(topos)]


def test_orbit_excluded_from_audition_and_kick_pool():
    alg = bare_algorithm()
    lib = _library(alg.n)
    orbit = sub.own_orbit(T0)
    pool_u = alg._kick_pool(lib, T0, orbit)
    assert len(pool_u) == 2
    seen = {}

    def run_audition(pool, n_nat, grad_eval, should_stop, rungs):
        seen['pool'] = pool.copy()
        return dict(completed=0, steps=0, best=np.zeros(len(pool)))
    original = sub.run_audition
    sub.run_audition = run_audition
    try:
        natives = np.zeros((16, alg.n))
        alg._initialize_chains(natives, lib, orbit)
    finally:
        sub.run_audition = original
    assert len(seen['pool']) == 16 + 2
    starts = sub.sigmoid(seen['pool'][16:]) * 10
    np.testing.assert_allclose(starts[:, 0], [5.0, 6.0])  # entries 4, 5 (values 5, 6)


# 4 ----------------------------------------------------------------------------
def test_learning_rate_schedules():
    assert [round(sub.main_lr(p), 10) for p in (0, 0.5, 1)] == [0.2, 0.11, 0.02]
    assert [round(sub.audition_lr(s, 90), 10) for s in (1, 45, 90)] == [0.198, 0.11, 0.02]


# 5 ----------------------------------------------------------------------------
def test_audition_successive_halving():
    rng = np.random.default_rng(1)
    z0 = rng.standard_normal((219, 3))
    calls = []

    def grad_eval(z):
        calls.append(len(z))
        return np.sum(z ** 2, axis=1), 2 * z
    out = sub.run_audition(z0, 16, grad_eval, lambda: False, sub.AUDITION_RUNGS)
    assert out['sizes'] == [219, 96, 32]
    assert out['steps'] == 90 and out['completed'] == 3
    assert calls == [219] * 20 + [96] * 30 + [32] * 40
    assert out['alive'][:16].all() and out['alive'].sum() == 32
    assert (out['best'] < np.inf).all()


def test_audition_time_cap_returns_natives():
    obj = FakeObjective(prog_step=0.0, time_step=200.0)
    alg = bare_algorithm(obj=obj)
    alg._grad_eval = quadratic_grad_eval(obj)
    lib = _library(alg.n)
    natives = np.arange(16 * alg.n, dtype=float).reshape(16, alg.n) / 100
    z, _ = alg._initialize_chains(natives, lib, sub.own_orbit(T0))
    np.testing.assert_array_equal(z, natives)
    assert any('no rung' in msg for _, msg in alg.notes)


# 6 ----------------------------------------------------------------------------
def test_admission_walk_fill_and_order():
    merits, priors = [0.1, 0.2, 0.3, 1005, 0.4], [0.05, 0.5, 0.9, 0.9, 0.2]
    order, score = sub.admission_walk_order(merits, priors)
    np.testing.assert_allclose(score, [8.833, 1, -4.592, 4, 7.159], atol=1e-3)
    assert order.tolist() == [2, 1, 3, 4, 0]
    # pool: n0, n1 (natives), lib0..lib4
    best = np.array([0.15, 0.35] + merits)
    pri = [None, None] + priors
    topo = [None, None, 'T1', 'T1', 'T2', 'T3', 'T1']
    is_lib = [False, False] + [True] * 5
    alive = np.ones(7, dtype=bool)
    chosen = sub.admit(best, pri, topo, is_lib, alive, min(16, 6))
    names = ['n0', 'n1', 'lib0', 'lib1', 'lib2', 'lib3', 'lib4']
    assert [names[i] for i in chosen] == ['lib0', 'n0', 'lib1', 'lib2', 'lib4', 'lib3']


# 7 ----------------------------------------------------------------------------
def test_extrapolated_score():
    hist = [(0.1, [1.0]), (0.2, [0.9]), (0.3, [0.8]), (0.4, [0.7]), (0.45, [0.65])]
    hist = [(p, np.array(b)) for p, b in hist]
    assert sub.extrapolated_scores(hist, [0.65], 0.5)[0] == pytest.approx(0.40906, abs=1e-5)
    assert sub.extrapolated_scores(hist[:4], [0.65], 0.5)[0] == 0.65
    assert sub.extrapolated_scores(hist, [0.65], 0.46)[0] == 0.65  # lag drops 0.45 -> 4 points
    assert sub.extrapolated_scores(hist, [1005.0], 0.5)[0] == 1005.0
    assert sub.extrapolated_scores(hist, [0.65], 0.97)[0] == 0.65


# 8 ----------------------------------------------------------------------------
def test_selection_within_demes_and_bookkeeping():
    scores = np.array([0.0, 7, 1, 6, 2, 5, 3, np.nan] + [10, 11, 12, 13, 14, 15, 16, 17], dtype=float)
    demes = [np.arange(8), np.arange(8, 16)]
    last_kick = np.full(16, -1e9)
    last_kick[5] = 0.45  # deme-A loser kicked recently -> protected at 0.5
    pairs = sub.selection_pairs(scores, demes, last_kick, 0.5)
    # deme A order: 0,2,4,6 elites; losers 5,3,1,7(NaN last); 5 protected
    assert pairs[:3] == [(3, 0), (1, 2), (7, 4)]
    assert pairs[3:] == [(12, 8), (13, 9), (14, 10), (15, 11)]
    z, best_z = np.zeros((16, 2)), np.arange(32, dtype=float).reshape(16, 2)
    best = np.arange(16, dtype=float)
    m, v = sub.apply_selection(z, best_z, pairs, np.random.default_rng(0))
    assert not m.any() and not v.any() and m.shape == z.shape
    assert np.abs(z[3] - best_z[0]).max() < 0.5 and not z[5].any() and not z[0].any()
    np.testing.assert_array_equal(best, np.arange(16))


# 9 ----------------------------------------------------------------------------
def test_kick_firing_rules():
    state_b = dict(pending=list(sub.DEME_B_SCHEDULE))
    fires = [p for p in (0.1, 0.31, 0.33, 0.4, 0.53, 0.55) if sub.deme_b_fires(state_b, p)]
    assert fires == [0.33, 0.53]
    state_b = dict(pending=list(sub.DEME_B_SCHEDULE))
    assert [sub.deme_b_fires(state_b, p) for p in (0.33, 0.61)] == [True, False]
    state_a = dict(best=np.inf, last_improve=0.0)
    assert not sub.deme_a_fires(state_a, 1.0, 0.01)  # improvement at 0.01
    assert not sub.deme_a_fires(state_a, 1.0, 0.03)  # 0.02 < patience
    assert sub.deme_a_fires(state_a, 1.0, 0.07)
    assert not sub.deme_a_fires(state_a, 1.0, 0.10)
    assert sub.deme_a_fires(state_a, 1.0 - 1e-7, 0.13)  # sub-tolerance change is no improvement
    state_a = dict(best=1.0, last_improve=0.0)
    assert not sub.deme_a_fires(state_a, 1.0, 0.03)  # never at prog <= 0.03
    state_a = dict(best=1.0, last_improve=0.5)
    assert not sub.deme_a_fires(state_a, 1.0, 0.61)  # never above 0.6
    best = np.array([5, 1, 7, 3, 2, 8, 6, 4] + list(range(8)), dtype=float)
    assert sub.kicked_chains(best, np.arange(8), 3) == [6, 2, 5]
    assert sub.kicked_chains(best, np.arange(8, 16), 3) == [13, 14, 15]


def test_main_loop_scripted_kicks_and_selection():
    obj = FakeObjective(prog_step=0.004)
    alg = bare_algorithm(n=3, obj=obj)
    alg.kick_pool = np.random.default_rng(3).random((10, 3))
    alg._grad_eval = quadratic_grad_eval(obj)
    events = []
    real_kick = alg._kick

    def spy(deme, *args):
        last_kick = args[5]
        before = last_kick.copy()
        real_kick(deme, *args)
        touched = np.flatnonzero(last_kick != before)
        assert len(touched) == 3 and set(touched) <= set(deme)
        events.append((args[6], list(deme)))
    alg._kick = spy
    z0 = np.random.default_rng(4).standard_normal((16, 3))
    alg._main_loop(z0, np.zeros(16))
    b_events = [p for p, d in events if d[0] == 8]
    assert len(b_events) == 2
    assert 0.32 <= b_events[0] < 0.325 and 0.52 <= b_events[1] < 0.525
    assert all(p <= 0.6 for p, _ in events)
    assert any(d[0] == 0 for _, d in events)  # deme A stagnates on a converged quadratic


# 10 ---------------------------------------------------------------------------
def test_kick_diversity_prefers_far_donor():
    pool = np.array([np.full(3, 0.9), np.full(3, 0.1)])
    ref = np.full((13, 3), 0.1) + np.random.default_rng(0).normal(0, 0.01, (13, 3))
    assert sub.assign_kick_donors(pool, ref, 3) == [0, 1, None]


# 11 ---------------------------------------------------------------------------
def test_screening_pool_and_first_native():
    alg = bare_algorithm(n=5)
    base = np.random.default_rng(2).standard_normal((16, 5))
    seen = {}

    def value_eval(z):
        seen['pool'] = z.copy()
        return np.random.default_rng(9).random(len(z))
    alg._value_eval = value_eval
    natives = alg._screen(base)
    pool = seen['pool']
    assert pool.shape == (1024, 5)
    np.testing.assert_array_equal(pool[:16], base)
    merits = value_eval(pool)
    np.testing.assert_array_equal(natives[0], pool[np.argmin(merits)])
    assert len({tuple(r) for r in natives}) == 16


def test_diversity_pick_greedy_maxmin():
    z = np.array([[0.0], [0.1], [5.0], [2.0]])
    assert sub.diversity_pick(z, np.array([0.0, 1, 2, 3]), np.ones(1), 4, 3) == [0, 2, 3]


# 12 ---------------------------------------------------------------------------
def test_library_cap_ordering():
    priors = [0.2, 0.9, 0.9, 0.5, 0.9]
    merits = [0.0, 0.3, 0.1, -1.0, 0.1]
    assert sub.library_cap_order(priors, merits, 4).tolist() == [2, 4, 1, 3]


# dataset index ------------------------------------------------------------------
def test_dataset_index_and_query(tmp_path):
    dt = np.dtype([('topology_string', 'S64'), ('loss', '<f8'), ('param_offset', '<u8'), ('param_length', '<u4')])
    rows = [(b'AB-CD', 0.5, 0, 2), (b'AB-CD', 0.2, 2, 2), (b'AB-CC', 0.2, 4, 2),
            (b'AB-CC', 0.2, 6, 2), (b'ABC-DE', -5.0, 8, 2)]
    with h5py.File(tmp_path / 'd.h5', 'w') as f:
        f['entries'] = np.array(rows, dtype=dt)
        f['bounded_params'] = np.arange(10, dtype=float)
    np.savez(tmp_path / 'i.npz', keys=np.array(["'a'|'x'", "'b'|'y'", "'c'|'z'"]),
             topo_list=np.array(['AB-CC', 'AB-CD', 'ABC-DE']),
             maps=np.array([[0, 1, 0], [2, 1, 0], [0, 0, 0]]), map_len=np.array([1, 2, 2]))
    index = sub.load_dataset_index(tmp_path / 'd.h5', tmp_path / 'i.npz')
    assert index['topologies'] == ['AB-CC', 'AB-CD', 'ABC-DE']
    kvs = list(sub.dataset_donor_kvs(index, 'AB-CD', 5))
    # AB-CD: d 0 + 0.1; AB-CC: d 1 + 0.1; other length excluded; own topology kept
    assert kvs == [{"'c'|'z'": 2.0, "'b'|'y'": 3.0}, {"'a'|'x'": 4.0}]


# package contract -----------------------------------------------------------------
def test_import_instantiation_and_contract():
    from dfbench import OptimizationAlgorithm
    alg = sub.LC16Cleanroom()
    assert isinstance(alg, OptimizationAlgorithm)
    assert sub.TRUNCATE_S is None and sub.USE_NATIVES is True
    with pytest.raises(TypeError):
        alg.optimize(None, foo=1)
    source = (PKG / 'submission.py').read_text()
    classes = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.ClassDef)]
    assert [c.name for c in classes] == ['LC16Cleanroom']
    for banned in ('differometor', 'importlib', '._problem', 'socket', 'urllib', 'subprocess'):
        assert banned not in source
    calls = {n.func.id for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert not calls & {'exec', 'eval', 'compile', '__import__'}
    assert (PKG / 'requirements.txt').read_text().split() == ['optax==0.2.8', 'numpy==2.4.6', 'h5py==3.16.0']
    assert sub.N_CHAINS == 2 * sub.DEME_SIZE and math.isclose(sub.KICK_FRACTION * 8, 2.72)
