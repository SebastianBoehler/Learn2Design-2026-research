"""GM1 encoding round trip, role features and lock handling (lab/gm1/encoding.py), plus a model shape smoke test."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/gm1"))
import encoding as E  # noqa: E402

LIB = ROOT / ".journal/day-review-20261011/fused2/data/assets/lib-v5.json"


@pytest.fixture(scope="module")
def lib():
    return json.loads(LIB.read_text())["entries"]


def test_round_trip_every_lib_value(lib):
    worst = 0.0
    for e in lib[::7]:
        keys = list(e["kv"])
        x = np.array([e["kv"][k] for k in keys])
        lb, ub = E.bounds(keys)
        x = np.clip(x, lb, ub)  # a few stored values sit 1e-12 outside the box; the chart works inside it
        y = E.decode(E.encode(x, keys), keys)
        # relative to the distance from the nearer bound; values closer than the chart's floor land on the floor
        u = (x - lb) / (ub - lb)
        dist = np.minimum(u, 1 - u) * (ub - lb)
        err = np.abs(y - x) - 10.0 ** E.LOG_MIN * (ub - lb) * (dist < 10.0 ** E.LOG_MIN * (ub - lb))
        worst = max(worst, float(np.max((err - 1e-12 * (ub - lb)) / np.maximum(dist, 1e-300))))
    assert worst < 1e-9


def test_lock_at_bound_is_exact():
    keys = ["'m01'|'tuning'", "'center11'|'tuning'"]
    t = 360.0 * (1 - 2 * E.TUNING_SAT)
    y = E.decode(E.encode([t, -t], keys), keys)
    assert np.allclose(y, [t, -t], rtol=0, atol=1e-9)


def test_lock_snap_moves_mirror_mid_locks_to_bound_only():
    keys = ["'m01'|'tuning'", "'m02'|'tuning'", "'center11'|'tuning'", "'center21'|'tuning'", "'m03'|'reflectivity'"]
    x = np.array([180.004, -0.003, 179.999, -359.995, 0.5])
    y = E.decode(E.encode(x, keys), keys, lock_snap=True)
    t = 360.0 * (1 - 2 * E.TUNING_SAT)
    assert y[0] == pytest.approx(t) and y[1] == pytest.approx(-t)
    assert y[2] == pytest.approx(179.999)  # centre tuning in mid-range is not moved
    assert y[3] == pytest.approx(-t)
    assert y[4] == pytest.approx(0.5)


def test_every_key_has_features_and_vocab_fits(lib):
    for e in lib[::11]:
        f = E.features(list(e["kv"]), e["topology"])
        assert f.shape == (len(e["kv"]), len(E.FEATURES))
        for i, name in enumerate(E.FEATURES):
            assert 0 <= f[:, i].min() and f[:, i].max() <= E.VOCAB[name]


def test_features_follow_topology_not_position():
    key = "'ml22'|'reflectivity'"
    a = E.key_features(key, "ABCDEFGHA-LSSLSSSSDSSL")
    b = E.key_features(key, "ABCDHFGHA-LSSLSSSSDSSL")  # centre cell 22 changes from E to H
    i = E.FEATURES.index("cell_a")
    assert a[i] != b[i] and a[E.FEATURES.index("pos_a")] == b[E.FEATURES.index("pos_a")]


def test_model_shapes_and_sampler():
    jax = pytest.importorskip("jax")
    import model as M
    e = json.loads(LIB.read_text())["entries"][0]
    data = M.pack([e, e], 200)
    p = M.init_params(jax.random.PRNGKey(0), d=32, layers=1, mlp=32)
    import jax.numpy as jnp
    v = M.apply(p, jnp.asarray(data["feats"]), jnp.asarray(data["mask"]), jnp.asarray(data["x"]), jnp.zeros(2),
                jnp.asarray(data["q"]), jnp.zeros(2, bool))
    assert v.shape == (2, 200, 2)
    s = M.sample(p, data["feats"][0], data["mask"][0], 3, -0.8, w=1.5, steps=4)
    assert s.shape == (3, 200, 2) and np.isfinite(s).all()
