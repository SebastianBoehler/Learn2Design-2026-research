"""CPU tests for skeleton_moves.py move generation and greedy Adam helper (run: pytest -q test_skeleton_moves.py)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton_moves as S  # noqa: E402

KEYS = ["'m1'|'reflectivity'", "'m1'|'tuning'", "'m1sus'|'mass'", "['a', 'b']|'length'", "'l1'|'power'", "'s1'|'db'",
        "'m2'|'reflectivity'"]
LB = np.array([1e-12, -360, 0.01, 0.1, 0, 0, 1e-12])
UB = np.array([1 - 1e-12, 360, 200, 4000, 200, 10, 1 - 1e-12])


def test_moves_flip_each_discrete_element_once():
    x = np.array([1 - 1e-12, 10, 0.01, 4000, 200, 0.0, 0.5])
    mv = dict(S.moves(x, KEYS, LB, UB))
    assert sorted(mv) == sorted(["'m1'|'reflectivity':open", "'m1'|'reflectivity':coupler", "'m1sus'|'mass':hi",
                                 "['a', 'b']|'length':lo", "'l1'|'power':lo", "'s1'|'db':hi",
                                 "'m2'|'reflectivity':wall", "'m2'|'reflectivity':open"])
    y = mv["'m1sus'|'mass':hi"]
    assert y[2] == 200 and np.array_equal(np.delete(y, 2), np.delete(x, 2))  # one coordinate changes
    assert mv["'m1'|'reflectivity':coupler"][0] == S.COUPLER_R


def test_adam_returns_running_best():
    def grad_eval(z):
        return (z ** 2).sum(axis=1), 2 * z
    z0 = np.array([[1.0, -1.0], [3.0, 0.0]])
    best, best_z = S.adam(z0, grad_eval, 40, 0.05, 0.005)
    assert np.all(best < (z0 ** 2).sum(axis=1)) and np.allclose(best, (best_z ** 2).sum(axis=1))
