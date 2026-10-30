"""CR-lean package: contract, dead-code audit, variant patch tool and equivalence with
the clean-room package run with USE_NATIVES=False. CPU only, no simulator."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
PKG = ROOT / 'run_data/day-review-20261011/crlean/package'
CLEANROOM = ROOT / 'run_data/day-review-20261011/cleanroom/package'
PATCH_TOOL = ROOT / '.journal/day-review-20261011/init/crlean_patch.py'
if not (PKG).exists():  # local, untracked run_data package
    pytest.skip('needs the untracked package under run_data/', allow_module_level=True)
T0 = 'CGFBHHFHG-LSSLSSSSDSSL'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sub = load(PKG / 'submission.py', 'crlean_submission')
SOURCE = (PKG / 'submission.py').read_text()
TREE = ast.parse(SOURCE)


class SimObjective:
    """Deterministic stand-in for the Objective API: synthetic loss, scripted clock
    (dt seconds per evaluated row), digest of every evaluated batch."""

    def __init__(self, topology, pairs, bounds, max_time=3000.0, dt_grad=0.1, dt_value=0.02):
        self.problem_spec = dict(params=dict(topology=topology))
        self.optimization_pairs, self.bounds = pairs, np.asarray(bounds, dtype=float)
        self.max_time, self.dt_grad, self.dt_value, self.t = max_time, dt_grad, dt_value, 0.0
        self.c = np.random.default_rng(7).random(len(pairs))
        self.calls = []

    def set_space_mode(self, unbounded, **kw):
        pass

    def set_seed(self, seed):
        pass

    def warmup_vmap_value_and_grad_aux(self, batch_size):
        pass

    def warmup_vmap_value_aux(self, batch_size):
        pass

    def start_logging(self):
        self.t = 0.0

    @property
    def time_elapsed(self):
        return self.t

    @property
    def budget_progress_fraction(self):
        return min(self.t / self.max_time, 1.0)

    @property
    def budget_exceeded(self):
        return self.t >= self.max_time

    def _eval(self, z, kind, dt):
        z = np.asarray(z)
        self.calls.append((kind, len(z), hashlib.sha1(z.tobytes()).hexdigest()))
        self.t += dt * len(z)
        u = 1.0 / (1.0 + np.exp(-z))
        loss = 10.0 * np.mean((u - self.c) ** 2, axis=1) - 1.0
        aux = dict(is_feasible=u[:, 0] < 0.9, penalty=u[:, 0])
        return loss, u, aux

    def vmap_value_aux(self, z):
        loss, _, aux = self._eval(z, 'v', self.dt_value)
        return loss, aux

    def vmap_value_and_grad_aux(self, z):
        loss, u, aux = self._eval(z, 'g', self.dt_grad)
        grad = 20.0 * (u - self.c) * u * (1.0 - u) / u.shape[1]
        return loss, grad, aux


def library_problem():
    """Target = a library topology; pairs / bounds rebuilt from that entry's keys."""
    entry = json.loads((PKG / 'assets/endpoint_library.json').read_text())['entries'][0]
    keys = sorted(entry['kv'])
    pairs = [[ast.literal_eval(h) for h in k.split('|', 1)] for k in keys]
    vals = np.array([entry['kv'][k] for k in keys])
    return entry['topology'], pairs, [np.minimum(vals, 0) - 1, np.maximum(vals, 0) + 1]


def run(module, max_time=3000.0, seed=0, problem=None):
    obj = SimObjective(*(problem or library_problem()), max_time=max_time)
    alg = [v for v in vars(module).values() if isinstance(v, type) and v.__module__ == module.__name__][0]()
    alg.optimize(obj, random_seed=seed)
    return list(alg.phase_log), obj.calls


# contract and dead-code audit -------------------------------------------------
def test_single_algorithm_class_and_contract():
    from dfbench import OptimizationAlgorithm
    classes = [n for n in ast.walk(TREE) if isinstance(n, ast.ClassDef)]
    assert [c.name for c in classes] == ['LC16Cleanroom']
    subclasses = [v for v in vars(sub).values() if isinstance(v, type) and issubclass(v, OptimizationAlgorithm)
                  and v is not OptimizationAlgorithm]
    assert subclasses == [sub.LC16Cleanroom]
    alg = sub.LC16Cleanroom()
    assert alg.phase_log == []
    with pytest.raises(TypeError):
        alg.optimize(None, foo=1)
    for banned in ('differometor', 'importlib', '._problem', 'socket', 'urllib', 'subprocess', 'h5py'):
        assert banned not in SOURCE
    calls = {n.func.id for n in ast.walk(TREE) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert not calls & {'exec', 'eval', 'compile', '__import__'}
    assert (PKG / 'requirements.txt').read_text().split() == ['optax==0.2.8', 'numpy==2.4.6']
    assert sorted(p.name for p in (PKG / 'assets').iterdir()) == ['endpoint_library.json']


def test_removed_names_absent():
    for name in ('USE_NATIVES', 'TRUNCATE_S', 'dataset', 'canonical', 'DATASET_PATH', 'N_DATASET_DONORS',
                 'load_dataset_index', 'dataset_donor_kvs', '_open_index', '_warm_starts', 'tie_by_topology',
                 '_PHASE_LOG', 'LIBRARY_SLOTS', 'donors_ok', 'truncated'):
        assert name not in SOURCE, name


def test_every_module_function_and_constant_is_referenced():
    defined = {n.name for n in TREE.body if isinstance(n, ast.FunctionDef)}
    defined |= {t.id for n in TREE.body if isinstance(n, ast.Assign) for t in ast.walk(n) if isinstance(t, ast.Name)
                and isinstance(t.ctx, ast.Store)}
    methods = {f.name for c in TREE.body if isinstance(c, ast.ClassDef) for f in c.body
               if isinstance(f, ast.FunctionDef) and f.name not in ('__init__', 'optimize')}
    loads = {n.id for n in ast.walk(TREE) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    attrs = {n.attr for n in ast.walk(TREE) if isinstance(n, ast.Attribute)}
    assert not (defined - loads), defined - loads
    assert not (methods - attrs), methods - attrs


# variant patch tool -------------------------------------------------------------
def test_patch_tool_single_stop_and_zip(tmp_path):
    tool = load(PATCH_TOOL, 'crlean_patch')
    src = tool.patch_source(SOURCE, truncate=3600)
    assert src.count('_el = obj.time_elapsed') == 1 and src.count('truncated at') == 1
    assert tool.patch_source(SOURCE) == SOURCE
    with pytest.raises(AssertionError):
        tool.patch_source(SOURCE + '\n' + tool.ANCHOR)
    with pytest.raises(ValueError):
        tool.stop_block(factory_stop=100.0)
    lib = tmp_path / 'lib.json'
    lib.write_text(json.dumps(dict(entries=[])))
    r = tool.build_variant(PKG, tmp_path / 'v', factory_stop=5400, nolock=1800, library=lib)
    patched = (tmp_path / 'v/package/submission.py').read_text()
    ast.parse(patched)
    assert patched.count('_el = obj.time_elapsed') == 1 and patched.count('break') == SOURCE.count('break') + 2
    assert 'not self.best_feasible < 0' in patched
    assert (tmp_path / 'v/package/assets/endpoint_library.json').read_text() == lib.read_text()
    import zipfile
    names = zipfile.ZipFile(tmp_path / 'v/package.zip').namelist()
    assert sorted(names) == ['assets/endpoint_library.json', 'requirements.txt', 'submission.py']
    assert r['zip_sha256'] == hashlib.sha256((tmp_path / 'v/package.zip').read_bytes()).hexdigest()


def test_truncate_variant_stops_main_loop(tmp_path):
    tool = load(PATCH_TOOL, 'crlean_patch')
    tool.build_variant(PKG, tmp_path / 't', truncate=1500)
    log, calls = run(load(tmp_path / 't/package/submission.py', 'crlean_trunc'))
    assert log[-2].startswith('truncated at 15') and log[-1].startswith('done:')


# library and orbit ----------------------------------------------------------------
def test_library_loading():
    lib = sub.load_library(sub.LIBRARY_PATH)
    assert len(lib) == 800 and all(len(e['topology']) == 22 for e in lib)
    assert all(0 < e['prior'] < 1 and isinstance(e['kv'], dict) and np.isfinite(e['loss']) for e in lib)
    alg = sub.LC16Cleanroom()
    alg.notes = []
    original = sub.LIBRARY_PATH
    sub.LIBRARY_PATH = Path('/nonexistent/endpoint_library.json')
    try:
        assert alg._open_library() == [] and alg.notes[0][0] == 'failure'
    finally:
        sub.LIBRARY_PATH = original


def test_rotation_and_own_orbit_exclusion():
    from lab.structgen.symmetry import turn_topology
    assert sub.turn_topology(T0) == 'HDBEEFFEH-SSLSLSSLSDSS' == turn_topology(T0)
    assert len(sub.own_orbit(T0)) == 4 and sub.own_orbit('short') == {'short'}
    orbit = sorted(sub.own_orbit(T0))
    keys = [f"'c{i}'|'mass'" for i in range(4)]
    lib = [dict(topology=t, kv={k: float(j + 1) for k in keys}, loss=-0.5, prior=0.2)
           for j, t in enumerate(orbit + ['AAAAAAAAA-SSSSSSSSSSSS', 'BBBBBBBBB-LLLLLLLLLLLL'])]
    alg = sub.LC16Cleanroom()
    alg.keys, alg.lb, alg.ub, alg.n = keys, np.zeros(4), np.full(4, 10.0), 4
    assert len(alg._kick_pool(lib, T0, set(orbit))) == 2
    assert sub.rank_donors(['AB', 'AC', 'XYZ', 'AB'], [0.0, -5.0, 0.0, 0.0], 'AB') == [0, 3, 1]


# ported spec acceptance tests (SPEC section 9) -------------------------------------
def test_keys_transplant_and_mappings():
    assert sub.pair_key(('boundary01', 'power')) == "'boundary01'|'power'"
    assert sub.property_token("'boundary01'|'power'") == 'power'
    from lab.structgen.library import pair_key
    coupled = [['mr11_ml12', 'length'], ['mr21_ml22', 'length']]
    assert sub.pair_key(coupled) == pair_key(coupled)
    keys = ["'a'|'mass'", "'b'|'mass'", "'c'|'reflectivity'", "'d'|'tuning'"]
    donor = {"'a'|'mass'": 5, "'x'|'mass'": 1, "'y'|'mass'": 3, "'c'|'reflectivity'": 12}
    np.testing.assert_allclose(sub.transplant(donor, keys, np.zeros(4), np.full(4, 10.0)), [5, 3, 10, 5])
    u = np.array([0.0, 1e-13, 0.5, 1.0])
    np.testing.assert_allclose(sub.sigmoid(sub.logit_clip(u)), [1e-12, 1e-12, 0.5, 1 - 1e-12], rtol=1e-6)
    np.testing.assert_allclose(sub.merit([0.3, 0.3, np.nan], [True, False, True], [0, 2.5, 0]), [0.3, 1002.5, np.inf])
    assert [round(sub.main_lr(p), 10) for p in (0, 0.5, 1)] == [0.2, 0.11, 0.02]
    assert [round(sub.audition_lr(s, 90), 10) for s in (1, 45, 90)] == [0.198, 0.11, 0.02]


def test_audition_successive_halving_and_time_cap():
    z0 = np.random.default_rng(1).standard_normal((219, 3))
    calls = []

    def grad_eval(z):
        calls.append(len(z))
        return np.sum(z ** 2, axis=1), 2 * z
    out = sub.run_audition(z0, 16, grad_eval, lambda: False, sub.AUDITION_RUNGS)
    assert out['sizes'] == [219, 96, 32] and out['steps'] == 90 and out['completed'] == 3
    assert calls == [219] * 20 + [96] * 30 + [32] * 40 and out['alive'][:16].all()
    out = sub.run_audition(z0, 16, grad_eval, lambda: len(calls) > 95, sub.AUDITION_RUNGS)
    assert out['completed'] == 0


def test_admission_extrapolation_selection():
    merits, priors = [0.1, 0.2, 0.3, 1005, 0.4], [0.05, 0.5, 0.9, 0.9, 0.2]
    order, score = sub.admission_walk_order(merits, priors)
    np.testing.assert_allclose(score, [8.833, 1, -4.592, 4, 7.159], atol=1e-3)
    assert order.tolist() == [2, 1, 3, 4, 0]
    chosen = sub.admit(np.array([0.15, 0.35] + merits), [None, None] + priors,
                       [None, None, 'T1', 'T1', 'T2', 'T3', 'T1'], [False, False] + [True] * 5, np.ones(7, bool), 6)
    assert chosen == [2, 0, 3, 4, 6, 5]
    hist = [(p, np.array([b])) for p, b in [(0.1, 1.0), (0.2, 0.9), (0.3, 0.8), (0.4, 0.7), (0.45, 0.65)]]
    assert sub.extrapolated_scores(hist, [0.65], 0.5)[0] == pytest.approx(0.40906, abs=1e-5)
    assert sub.extrapolated_scores(hist[:4], [0.65], 0.5)[0] == 0.65
    assert sub.extrapolated_scores(hist, [1005.0], 0.5)[0] == 1005.0
    scores = np.array([0.0, 7, 1, 6, 2, 5, 3, np.nan] + list(range(10, 18)), dtype=float)
    last_kick = np.full(16, -1e9)
    last_kick[5] = 0.45
    pairs = sub.selection_pairs(scores, [np.arange(8), np.arange(8, 16)], last_kick, 0.5)
    assert pairs == [(3, 0), (1, 2), (7, 4), (12, 8), (13, 9), (14, 10), (15, 11)]
    z, best_z = np.zeros((16, 2)), np.arange(32, dtype=float).reshape(16, 2)
    m, v = sub.apply_selection(z, best_z, pairs, np.random.default_rng(0))
    assert not m.any() and not v.any() and not z[5].any() and np.abs(z[3] - best_z[0]).max() < 0.5


def test_kick_rules_and_diversity():
    state_b = dict(pending=list(sub.DEME_B_SCHEDULE))
    assert [p for p in (0.1, 0.31, 0.33, 0.4, 0.53, 0.55) if sub.deme_b_fires(state_b, p)] == [0.33, 0.53]
    state_b = dict(pending=list(sub.DEME_B_SCHEDULE))
    assert [sub.deme_b_fires(state_b, p) for p in (0.33, 0.61)] == [True, False]
    state_a = dict(best=np.inf, last_improve=0.0)
    fires = [sub.deme_a_fires(state_a, b, p) for b, p in [(1.0, 0.01), (1.0, 0.03), (1.0, 0.07), (1.0, 0.10),
                                                          (1.0 - 1e-7, 0.13)]]
    assert fires == [False, False, True, False, True]
    assert not sub.deme_a_fires(dict(best=1.0, last_improve=0.5), 1.0, 0.61)
    best = np.array([5, 1, 7, 3, 2, 8, 6, 4] + list(range(8)), dtype=float)
    assert sub.kicked_chains(best, np.arange(8), 3) == [6, 2, 5]
    pool = np.array([np.full(3, 0.9), np.full(3, 0.1)])
    ref = np.full((13, 3), 0.1) + np.random.default_rng(0).normal(0, 0.01, (13, 3))
    assert sub.assign_kick_donors(pool, ref, 3) == [0, 1, None]


def test_screening_pool_and_diversity_pick():
    rng = np.random.default_rng(2)
    base = rng.standard_normal((16, 5))
    pool = sub.build_screen_pool(base, rng, sub.SCREEN_SIGMAS, sub.SCREEN_ROWS_PER_SIGMA)
    assert pool.shape == (1024, 5)
    np.testing.assert_array_equal(pool[:16], base)
    z = np.array([[0.0], [0.1], [5.0], [2.0]])
    assert sub.diversity_pick(z, np.array([0.0, 1, 2, 3]), np.ones(1), 4, 3) == [0, 2, 3]
    assert sub.library_cap_order([0.2, 0.9, 0.9, 0.5, 0.9], [0.0, 0.3, 0.1, -1.0, 0.1], 4).tolist() == [2, 4, 1, 3]


# behavioural equivalence with the clean-room package (natives off) ----------------
def test_equivalent_to_cleanroom_without_natives():
    ref = load(CLEANROOM / 'submission.py', 'cleanroom_nonatives')
    ref.USE_NATIVES = False  # in-memory module only; the package file is untouched
    log_ref, calls_ref = run(ref)
    log, calls = run(sub)
    assert calls == calls_ref
    assert log == log_ref
    assert any(line.startswith('admission: 16 from library') for line in log)
    orbit = sub.own_orbit(library_problem()[0])
    admitted = [line.split()[1] for line in log if line.startswith('  admitted')]
    assert len(admitted) == 16 and not set(admitted) & orbit
    assert sum(line.startswith('kick') for line in log) >= 3 and sum(line.startswith('selection') for line in log) == 2
