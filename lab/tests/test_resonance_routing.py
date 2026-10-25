import numpy as np

from lab.mechanism import resonance_lock as RL
from lab.mechanism.resonance_routing import moved


def test_common_mode_keeps_psi_and_bounds():
    cav = dict(ends=[dict(sign=1.0, tuning=0), dict(sign=-1.0, tuning=1)])
    lb, ub = np.full(2, -360.0), np.full(2, 360.0)
    x = np.array([350.0, -10.0])
    d = np.array([cav["ends"][0]["sign"], -cav["ends"][1]["sign"]])
    y = moved(x, d, 45.0, lb, ub)
    assert np.isclose(RL.wrap90(RL.psi(y, cav) - RL.psi(x, cav)), 0.0)
    assert np.all(y <= ub) and np.all(y >= lb)
