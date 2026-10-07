import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from lab.r3_replay import diag, plan, variants
from lab.r3_replay.seeds import R3_FINALS, R3_SEEDS

RANK4 = Path(__file__).resolve().parents[2] / 'run_data/r3diag-20261006/stage/assets/rank4_compatible.py'


def test_published_tables_are_aligned():
    assert len(R3_SEEDS) == 10
    assert all(len(v) == 10 for v in R3_FINALS.values())
    assert abs(np.mean(R3_FINALS['judewallis']) + 0.540) < 1e-3


def test_triangle_map_round_trips_and_never_saturates():
    import jax
    import jax.numpy as jnp
    jax.config.update('jax_enable_x64', True)
    obj = SimpleNamespace(optimization_pairs=[['m1', 'tuning'], ['m1', 'reflectivity'], ['s1', 'angle']])
    forward, inverse, _ = variants.triangle_maps(obj)
    for u in (0.0, 0.3, 0.999, 1.0):
        x = jnp.array([u, 0.5, u])
        assert np.allclose(forward(inverse(x)), x, atol=1e-9)
        slope = np.diag(np.asarray(jax.jacfwd(forward)(inverse(x))))
        assert abs(abs(slope[0]) - 0.25) < 1e-12 and abs(abs(slope[2]) - 0.25) < 1e-12
    z = jnp.linspace(-50, 50, 1001)
    u = np.asarray([forward(jnp.array([q, 0.0, q]))[0] for q in z])
    assert u.min() >= 0 and u.max() <= 1 and np.max(np.abs(np.diff(u))) < 0.03  # continuous


def test_variant_sources_patch_exactly():
    if not RANK4.exists():
        pytest.skip('frozen rank4 asset not staged locally')
    from lab.reset_age.patch import source_text
    base = source_text(RANK4.read_text(), False)
    assert variants.source_for(base, 'N') == base
    loose = variants.source_for(base, 'loose')
    assert loose.count(variants.TIGHT) == 0 and 'triangle_maps' not in loose
    tri = variants.source_for(base, 'triangle')
    assert tri.count('triangle_maps') == 2 and tri.count('_to_z(u)') == 1
    for text in (loose, tri):
        compile(text, 'variant', 'exec')
    with pytest.raises(ValueError):
        variants.source_for(base, 'unknown')


def test_best_feasible_uses_each_batch_member():
    obj = SimpleNamespace(
        loss_history=[np.array([0.5, -0.2]), np.array([-0.9, 0.1]), None],
        is_feasible_history=[np.array([True, True]), np.array([False, True]), None],
        params_history=[np.zeros((2, 3)), np.ones((2, 3)), None], time_steps=[1.0, 2.0, 3.0])
    loss, params, t = diag.best_feasible(obj)
    assert loss == -0.2 and t == 1.0 and params.shape == (3,)
    assert diag.curve(obj) == [(1.0, -0.2)]


def test_plan_renders_controller_specs(tmp_path):
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets,
                     [('diag', 0, 'triangle', 60), ('polish', 0, 'w1-c0-N', 60)], '00:30:00', 'tq')
    assert [r['task'] for r in rows] == ['tq-c0-triangle', 'tq-w1-c0-N']
    spec = json.loads((tmp_path / 'out/tasks/tq-w1-c0-N/control/spec.json').read_text())
    batch = (tmp_path / 'out/tasks/tq-w1-c0-N/control/job.sbatch').read_text()
    assert spec['partition'] == 'a100-galvani' and spec['gpus'] == 1
    assert '/mnt/x/root/tasks/w1-c0-N/result.json' in batch and batch.count('--method') == 2


def test_plan_renders_coordinate_scan(tmp_path):
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets, [('cscan', 0, 'w5-c0-N', 0)], '01:30:00', 'g1')
    assert rows[0]['task'] == 'g1-cscan-w5-c0-N'
    batch = (tmp_path / 'out/tasks/g1-cscan-w5-c0-N/control/job.sbatch').read_text()
    assert 'lab.geometry.coord_scan /mnt/x/root/starts/w5-c0-N.json' in batch
    assert '--result /mnt/x/root/tasks/g1-cscan-w5-c0-N/result.json' in batch


def test_sqz10_pins_squeezing_and_otherwise_matches_n():
    import jax
    import jax.numpy as jnp
    jax.config.update('jax_enable_x64', True)
    obj = SimpleNamespace(optimization_pairs=[['s', 'db'], ['s', 'angle'], ['m', 'tuning']])
    forward, inverse, _ = variants.squeeze_maps(obj)
    out = np.asarray(forward(inverse(jnp.array([0.0, 0.25, 0.75]))))
    assert np.allclose(out, [1.0, 0.25, 0.75])
    if RANK4.exists():
        from lab.reset_age.patch import source_text
        text = variants.source_for(source_text(RANK4.read_text(), False), 'sqz10')
        assert text.count(variants.TIGHT) == 2 and text.count('squeeze_maps') == 2


def test_sqzloose_combines_pinned_squeezing_with_loose_clip():
    if not RANK4.exists():
        pytest.skip('frozen rank4 asset not staged locally')
    from lab.reset_age.patch import source_text
    text = variants.source_for(source_text(RANK4.read_text(), False), 'sqzloose')
    assert text.count(variants.TIGHT) == 0 and 'squeeze_maps(obj, clip=1e-4)' in text
    compile(text, 'sqzloose', 'exec')


def test_review_pairs_average_seeds_within_case():
    from lab.r3_replay.review import paired
    rows = [dict(method='A', case=1, final=0.1), dict(method='A', case=1, final=0.3),
            dict(method='N', case=1, final=0.25), dict(method='A', case=2, final=0.5)]
    assert paired(rows, 'A', 'N') == [(1, pytest.approx(-0.05))]  # case 2 has no N, so it is skipped


def test_plan_renders_geometry_arm(tmp_path):
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets, [('geo', 8, 'newton', 3600)], '01:30:00', 'g2')
    assert rows[0]['task'] == 'g2-c8-newton'
    batch = (tmp_path / 'out/tasks/g2-c8-newton/control/job.sbatch').read_text()
    assert 'lab.geometry.geo_arm --case 8 --method newton --split 0.25 --seconds 3600' in batch
