"""GM1 fresh check: the fresh arm reproduces BASE's fresh_starts with hx5_runner's optimizer-seed fold."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/hx1"))
sys.path.insert(0, str(ROOT / "lab/ct1"))


def test_fresh_arm_matches_base_fresh_starts():
    import global_phase
    from lab.gm1 import fresh_check as FC
    lb, ub = np.array([0.0, -360.0, 0.0, -360.0]), np.array([1.0, 360.0, 2.0, 360.0])
    tm = np.array([False, True, False, True])
    seed = 543716173
    ours = FC.fresh(8, lb, ub, tm, seed)
    base = global_phase.fresh_starts(8, lb, ub, tm, seed + (1 << 32))
    assert np.array_equal(ours, base)
    import context
    assert FC.SAT == context.TUNING_SAT
