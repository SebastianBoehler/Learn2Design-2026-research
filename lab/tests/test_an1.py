import numpy as np

from lab.analysis import an1_core as C
from lab.analysis.an1_points import best_at


def test_share_distance_and_valleys():
    diags = [dict(hard_MW=[["a", 3.5], ["b", 3.5]]), dict(hard_MW=[["a", 3.4], ["b", 3.0]]),
             dict(hard_MW=[["c", 3.5]]), None]
    S, comps = C.share_vectors(diags)
    assert comps == ["a", "b", "c"]
    Dm = C.share_distance(S)
    assert abs(Dm[0, 0]) < 1e-12 and abs(Dm[0, 2] - 1) < 1e-12
    assert np.isnan(Dm[3, 3])
    lab, reps = C.valleys(np.array([-0.5, -0.7, -0.6, -0.9]), Dm)
    # deepest diagnosed design (index 1) founds valley 0; index 0 joins it; index 2 is its own valley; no diag -> -1
    assert lab.tolist() == [0, 0, 1, -1] and reps == [1, 2]


def test_physics_features_periodic_and_logit():
    keys = ["'m1'|'reflectivity'", "'m1'|'tuning'", "'m1sus'|'mass'", "['a_b', 'length']"]
    b = [[1e-12, -360.0, 0.01, 0.1], [1 - 1e-12, 360.0, 200.0, 4000.0]]
    F = C.physics_features([[0.5, 0.0, 0.01, 4000.0], [1 - 1e-12, 180.0, 200.0, 0.1], [0.5, -360.0, 1.0, 1.0]],
                           keys, b)
    assert F.shape == (3, 5)
    assert abs(F[0, 0]) < 1e-12 and abs(F[1, 0] - 1) < 1e-3
    assert np.allclose(F[0, 1:3], F[1, 1:3]) and np.allclose(F[0, 1:3], F[2, 1:3])  # 0°, 180°, -360° coincide
    assert abs(F[0, 3]) < 1e-12 and abs(F[1, 3] - 1) < 1e-12 and abs(F[0, 4] - 1) < 1e-12


def test_mds_recovers_line():
    x = np.array([0.0, 1.0, 3.0])
    xy, ev = C.mds(np.abs(x[:, None] - x[None]))
    d = np.abs(xy[:, 0][:, None] - xy[:, 0][None])
    assert np.allclose(d, np.abs(x[:, None] - x[None]), atol=1e-9) and ev[0] > 0.999


def test_best_at():
    t = [10.0, 20.0, 30.0]
    assert best_at(t, None, 5) is None and best_at(t, None, 20) == 1 and best_at(t, None, 100) == 2
