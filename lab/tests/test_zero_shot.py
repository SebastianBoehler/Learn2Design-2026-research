"""Zero-shot no-donor arms (fused2 zero_shot.py, zs_*.py, homotopy_runner.py), Oct 23.

    JAX_PLATFORMS=cpu .venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider lab/tests/test_zero_shot.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / '.journal/day-review-20261011/fused2'
DFF = Path(os.environ.get('DIFFEROMETOR_FAST', Path.home() / 'Documents/GitHub/differometor-fast/src'))
for p in (str(DFF), str(F2)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault('JAX_PLATFORMS', 'cpu')

import s2ft_base as B  # noqa: E402
import zs_samplers as S  # noqa: E402
from zs_audition import median_nn, mlsl_keep, wide_audition  # noqa: E402
from zs_deflate import Archive, bump_grad, bump_value  # noqa: E402
import homotopy_runner as H  # noqa: E402

TOPO_SEED = 734878586  # first pilot topology: EDCDCFHBE-SSSLLLSLDLSL


@pytest.fixture(scope='module')
def problem():
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    p = UIFOProblem(size=3, topology_seed=TOPO_SEED)
    keys = [B.pair_key(q) for q in p.optimization_pairs]
    b = np.asarray(p.bounds, float)
    return keys, b[0], b[1], p.topology_string


# -- defaults --------------------------------------------------------------------------------
def test_runner_defaults_build_plain_s2ftx():
    import fused_runner
    import zs_cli
    from s2ftx import S2fTX
    a = fused_runner.build_parser().parse_args(['--topology-seed', '1', '--optimizer-seed', '2', '--budget', '10',
                                                '--out', 'x'])
    alg, extra = zs_cli.make_algorithm(a, dict(k_steps=a.k_steps, commit_rows_x=a.commit_rows))
    assert type(alg) is S2fTX and extra is None
    a = fused_runner.build_parser().parse_args(['--topology-seed', '1', '--optimizer-seed', '2', '--budget', '10',
                                                '--out', 'x', '--start-sampler', 'physics', '--natives', '200'])
    alg, extra = zs_cli.make_algorithm(a, {})
    assert type(alg).__name__ == 'ZeroShot' and extra['wide'] and extra['natives'] == 200


def test_zero_shot_defaults_inactive():
    from zero_shot import ZeroShot, zero_shot_active
    z = ZeroShot()
    assert not (z.wide or z.deflate or z.allow_own) and z.commit_checks == B.COMMIT_CHECKS
    assert not zero_shot_active() and zero_shot_active(deflate=True) and zero_shot_active(dedup='mlsl')


def _det_run(cls, max_evals=300):
    import differometor_fast as dff
    o = dff.make_fast_objective(1491006541, jit_vmaps=True, max_time=None, max_evals=max_evals, verbose=0,
                                save_batched_params_history=True, save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    alg = cls(k_steps=8, commit_rows_x=2)
    alg.library_cap, alg.rungs = 32, ((512, 2), (40, 2), (32, 2))
    alg.optimize(o, random_seed=3)
    return [np.asarray(lo, float) for lo in o.loss_history if lo is not None], [np.asarray(p) for p in o.params_history]


@pytest.mark.skipif(os.environ.get('ZS_SKIP_SLOW') == '1', reason='slow CPU run')
def test_zero_shot_defaults_bitwise_equal_s2ftx():
    from s2ftx import S2fTX
    from zero_shot import ZeroShot
    l1, p1 = _det_run(S2fTX)
    l2, p2 = _det_run(ZeroShot)
    assert len(l1) == len(l2) and len(p1) == len(p2)
    assert all(np.array_equal(a, b) for a, b in zip(l1, l2))
    assert all(np.array_equal(a, b) for a, b in zip(p1, p2))


# -- samplers --------------------------------------------------------------------------------
def test_physics_sampler_bounds_and_marginals(problem):
    keys, lb, ub, _ = problem
    x = S.physics_x(np.random.default_rng(0), keys, lb, ub, 4000)
    assert np.all(x >= lb) and np.all(x <= ub) and np.isfinite(x).all()
    kind = np.array([S.prop_kind(k) for k in keys])
    refl = x[:, kind == 'reflectivity']
    assert 0.45 < np.mean(1 - refl <= 0.1) < 0.6 and np.mean(refl <= 0.1) > 0.2
    assert np.mean(x[:, kind == 'power']) > 0.7 * 200
    le = x[:, kind == 'length']
    assert 0.3 < np.mean(le < 20) < 0.7  # log-uniform over [0.1, 4000]: median ~20 m
    z = B.bounded_to_z(x, lb, ub)
    assert np.isfinite(z).all() and np.abs(z).max() <= 27.7


def test_resonant_sampler_is_pf1_resonly(problem):
    from nc_sweep import starts
    from pf_sweep import TUNING_SAT
    keys, lb, ub, _ = problem
    x = S.resonant_x(np.random.default_rng(5), keys, lb, ub, 64)
    ref = starts('power', keys, lb, ub, 64, np.random.default_rng(5), 0.02)
    tun = np.array([S.prop_kind(k) == 'tuning' for k in keys])
    assert np.array_equal(x[:, ~tun], ref[:, ~tun]) and np.all(x >= lb) and np.all(x <= ub)
    assert np.allclose(np.abs(x[:, tun]), 360.0 * (1.0 - 2.0 * TUNING_SAT))
    assert 0.3 < np.mean(x[:, tun] > 0) < 0.7


def test_native_slots_flag_builds_wide_zero_shot():
    import fused_runner
    import zs_cli
    from zero_shot import ZeroShot, zero_shot_active
    a = fused_runner.build_parser().parse_args(['--topology-seed', '1', '--optimizer-seed', '2', '--budget', '10',
                                                '--out', 'x', '--start-sampler', 'resonant', '--natives', '200',
                                                '--native-slots', '8'])
    alg, extra = zs_cli.make_algorithm(a, {})
    assert type(alg).__name__ == 'ZeroShot' and extra['wide'] and extra['native_slots'] == 8
    assert extra['start_sampler'] == 'resonant'
    assert zero_shot_active(native_slots=8) and ZeroShot().native_slots == 0
    with pytest.raises(ValueError):
        ZeroShot(native_slots=17)


def test_structure_sampler_rules(problem):
    keys, lb, ub, topo = problem
    rng = np.random.default_rng(1)
    x, roles = S.structure_x(rng, keys, lb, ub, 300, topo)
    assert np.all(x >= lb) and np.all(x <= ub)
    assert roles['circulators'] == 4 and roles['arms'] >= 2 * 300 * 0.9 and roles['light'] > 0
    idx = {k: i for i, k in enumerate(keys)}
    power = [i for i, k in enumerate(keys) if S.prop_kind(k) == 'power']
    assert np.all(x[:, power] >= 0.9 * 200 - 1e-9)
    side_map = S.sides(keys, topo)
    assert all(far != 'm34' for rows in side_map.values() for _, far, _, _ in rows)  # 34 is the detector
    km = np.sum(x[:, [i for i, k in enumerate(keys) if S.prop_kind(k) == 'length']] == 4000.0, axis=1)
    assert np.all(km >= 1)
    light = x[:, [idx[k] for k in keys if k.endswith("sus'|'mass'")]]
    assert np.mean(np.sum(light <= 0.02, axis=1) >= 2) > 0.5  # light-cavity pairs at ~10 g


def test_length_spaces_parsing():
    assert S.length_spaces("'m01_mt11'|'length'") == ['m01_mt11']
    assert S.length_spaces("['mr11_ml12', 'length']|['mr21_ml22', 'length']") == ['mr11_ml12', 'mr21_ml22', 'mr31_ml32']
    assert S.length_spaces("['mt21_mb11', 'length']|['mt22_mb12', 'length']") == ['mt21_mb11', 'mt22_mb12', 'mt23_mb13']


# -- MLSL and deflation ----------------------------------------------------------------------
def test_mlsl_keep_drops_dominated_neighbours():
    u = np.array([[0.1, 0.1], [0.11, 0.1], [0.9, 0.9], [0.5, 0.5]])
    keep = mlsl_keep(u, [1.0, 0.5, 2.0, 3.0], radius=0.05, min_keep=1)
    assert keep.tolist() == [False, True, True, True]
    keep = mlsl_keep(u, [1.0, 0.5, 2.0, 3.0], radius=1.0, min_keep=3)
    assert keep.sum() == 3 and keep[1]
    assert median_nn(u) > 0


def test_wide_audition_rungs_and_dedup():
    rng = np.random.default_rng(0)
    z0 = rng.normal(0, 2, (64, 5))

    def grad_eval(z):
        return np.sum(z ** 2, axis=1), 2 * z

    aud = wide_audition(z0, np.sum(z0 ** 2, axis=1), grad_eval, lambda: False, ((512, 2), (24, 2), (16, 2)), 'mlsl', 16)
    assert aud['completed'] == 3 and aud['alive'].sum() >= 16 and len(aud['dedup_removed']) == 4
    assert aud['sizes'][1] <= 24 and aud['dedup_radii'][1] == pytest.approx(aud['dedup_radii'][0] / 2)


def test_bump_grad_matches_finite_difference():
    rng = np.random.default_rng(2)
    z = rng.normal(0, 1, (3, 6))
    c = [B.sigmoid(z[0] + 0.01), B.sigmoid(rng.normal(0, 1, 6))]
    g = bump_grad(z, c, 0.03, 1.0)
    eps = 1e-6
    for j in range(6):
        dz = np.zeros_like(z); dz[:, j] = eps
        fd = (bump_value(z + dz, c, 0.03, 1.0) - bump_value(z - dz, c, 0.03, 1.0)) / (2 * eps)
        np.testing.assert_allclose(g[:, j], fd, rtol=1e-5, atol=1e-9)
    a = Archive(0.03)
    assert a.add(-0.1, z[0]) and not a.add(-0.2, z[0] + 1e-4) and a.merit == [-0.2] and a.add(0.3, z[1] + 3)


# -- homotopy and self libraries ---------------------------------------------------------------
def _top(keys, topo, n=3):
    return dict(topology=topo, topology_seed=TOPO_SEED, keys=keys,
                designs=[dict(loss=-0.1 * i, x=[0.5] * len(keys)) for i in range(n)])


def test_self_library_loads_and_survives_own_orbit(problem, tmp_path, monkeypatch):
    keys, lb, ub, topo = problem
    lib = H.build_self_library(_top(keys, topo))
    path = tmp_path / 'lib.json'
    path.write_text(json.dumps(lib))
    entries = B.load_library(path)
    assert len(entries) == 3 and all(e['topology'] == topo and len(e['kv']) == len(keys) for e in entries)
    orbit = B.own_orbit(topo)
    assert not [e for e in entries if e['topology'] not in orbit]  # default exclusion drops all of them
    from s2ftx import S2fTX
    from zero_shot import ZeroShot
    seen = []
    monkeypatch.setattr(S2fTX, '_initialize_chains_x', lambda self, library, orb: seen.append(orb))
    monkeypatch.setattr(S2fTX, '_kick_pool', lambda self, library, target, orb: seen.append(orb))
    ZeroShot(allow_own_topology=True)._initialize_chains_x(entries, orbit)
    ZeroShot(allow_own_topology=True)._kick_pool(entries, topo, orbit)
    ZeroShot()._initialize_chains_x(entries, orbit)
    assert seen == [set(), set(), orbit]


def test_homotopy_budget_split_and_schema(problem, tmp_path, monkeypatch):
    keys, _, _, topo = problem
    calls = []

    def fake(cmd, log):
        out = Path(cmd[cmd.index('--out') + 1]); out.mkdir(parents=True)
        budget = float(cmd[cmd.index('--budget') + 1])
        calls.append((budget, cmd))
        phase1 = '--power-margin' in cmd
        if phase1:
            (out / 'top_designs.json').write_text(json.dumps(_top(keys, topo, 4)))
        r = dict(schema='learn2design.ferranti-result.v1', task=out.name, topology_seed=TOPO_SEED, budget=budget,
                 status='success', best=-0.9 if phase1 else -0.2, curve=[[10.0, 0.5], [budget, -0.2]], eval_count=100,
                 evaluations_total=1000, log_call_count=7, best_bounded=[0.5] * len(keys))
        (out / 'result.json').write_text(json.dumps(r))
        return 0, budget + 40.0  # 40 s start-up + compile per phase

    monkeypatch.setattr(H, 'run_phase', fake)
    assert H.main(['--topology-seed', str(TOPO_SEED), '--optimizer-seed', '5', '--budget', '1000', '--out',
                   str(tmp_path / 'z2'), '--', '--k-steps', '32']) == 0
    (b1, c1), (b2, c2) = calls
    assert b1 == pytest.approx(300.0) and b2 == pytest.approx(1000 - 300 - 40)
    assert '--allow-own-topology' in c2 and '--k-steps' in c1 and '--k-steps' in c2
    assert c2[c2.index('--optimizer-seed') + 1] == '6' and c1[c1.index('--library') + 1].endswith('lib-empty.json')
    r = json.loads((tmp_path / 'z2' / 'result.json').read_text())
    assert r['best'] == -0.2 and r['budget'] == 1000 and r['status'] == 'success' and r['task'] == 'z2'
    assert r['eval_count'] == 200 and r['evaluations_total'] == 2000
    assert r['curve'][-1][0] == pytest.approx(1000.0) and r['curve_phase2'][-1][0] == pytest.approx(b2)
    h = r['homotopy']
    assert h['library']['entries'] == 4 and h['phase1_best_at_margin'] == -0.9 and h['overhead1'] == pytest.approx(40)
    assert b1 + b2 + 2 * 40 == pytest.approx(1000 + 40)  # wall = one normal run (B + one start-up)
    import subprocess
    gate = subprocess.run([sys.executable, str(F2 / 'check_result.py'), str(tmp_path / 'z2' / 'result.json')])
    assert gate.returncode == 0
