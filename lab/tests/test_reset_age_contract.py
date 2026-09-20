"""A prefix cannot become confirmation, and controlled arms start identically."""
from types import SimpleNamespace
import copy
import numpy as np
import pytest
from lab.reset_age.protocol import Contract
from lab.reset_age.analysis import advancement, validate_observations


def test_registered_stages_keep_seeds_and_nominal_horizon_separate():
    a = Contract('diagnostic')
    assert a.NOMINAL_SECONDS == 14400 and a.SECONDS == 5400
    assert a.seeds(383) == (92301, 92401)
    assert a.run_methods(383) == ('rank4_reset_age', 'rank4')
    assert a.run_methods(384) == ('rank4', 'rank4_reset_age')
    b = Contract('development')
    assert b.seeds(385) == (92109, 92209) and b.SECONDS == 14400
    with pytest.raises(ValueError): b.seeds(1000001)
    c = Contract('confirmation')
    assert c.seeds(1000005) == (93105, 93205)
    with pytest.raises(ValueError): c.run_methods(1000001)


def test_prefix_expires_at_90_minutes_with_four_hour_progress():
    from lab.reset_age.objective import PrefixObjective
    obj = PrefixObjective.__new__(PrefixObjective)
    obj._start_time, obj._time_offset = None, 5400.
    obj._max_time, obj._max_evals = 14400., None
    obj._evals_exceeded = False
    assert obj.budget_exceeded
    assert obj.budget_progress_fraction == .375
    assert obj.time_left == 9000
    assert obj.max_time == 14400


def test_full_gates_reject_mixed_or_single_hero_results():
    assert advancement([-.021, -.020], 'development')
    assert not advancement([-.2, .001], 'development')
    assert not advancement([-.009, -.009], 'development')
    assert advancement([-.03]*5, 'confirmation')
    assert not advancement([-.20, -.001, -.001, -.001, .03], 'confirmation')
    with pytest.raises(ValueError): advancement([-.5, -.5], 'diagnostic')


def test_age_report_reconstructs_clear_masks_and_rejects_corruption():
    from lab.reset_age.state import CorrectionAge
    state = CorrectionAge(16, True)
    for step in range(1, 202):
        state.advance(step)
        state.observe(np.ones((16, 3)), np.ones((16, 3)), np.ones(16),
                      np.ones(16, bool), .32, step)
        if step == 100: state.clear('kick', [8, 9], step, .32)
    row = dict(age_stage='diagnostic', nominal_seconds=14400, stop_seconds=5400,
               method='rank4_reset_age', correction_age=state.report(), numerical_probe={'passed':True})
    assert validate_observations(row, Contract('diagnostic'))['passed']
    corrupted = copy.deepcopy(row)
    corrupted['correction_age']['samples'][0]['ages'][8] = 101
    with pytest.raises(ValueError, match='sample age'): validate_observations(corrupted, Contract('diagnostic'))
    with pytest.raises(ValueError, match='clock'): validate_observations(row, Contract('development'))
    corrupted = copy.deepcopy(row)
    corrupted['correction_age']['samples'][0]['finite_update'][0] = False
    with pytest.raises(ValueError, match='nonfinite'): validate_observations(corrupted, Contract('diagnostic'))


def test_no_moment_reset_for_sanitized_nonfinite_gradient():
    from lab.reset_age.state import CorrectionAge
    s = CorrectionAge(2, True)
    s.advance(1)
    assert s.advance(2).tolist() == [[2], [2]]
    s.clear('selection', [0, 1], 2, .5)
    s.clear('kick', [1], 2, .5)
    assert s.advance(3).tolist() == [[1], [1]]


def test_every_optimize_call_uses_fresh_native_deme_state():
    from lab.reset_age.algorithm import FreshAlgorithm
    from lab.reset_age.patch import load
    from lab.public_reference.identity import ASSETS
    module = load(ASSETS/'rank4_compatible.py', True)
    algo = FreshAlgorithm(module)
    class BoundaryReached(Exception): pass
    class ObjectiveBoundary:
        def set_space_mode(self, *a, **k): raise BoundaryReached()
    with pytest.raises(BoundaryReached): algo.optimize(ObjectiveBoundary(), random_seed=1)
    first = algo.inner
    first._kick_sched_idx_d2 = 2
    with pytest.raises(BoundaryReached): algo.optimize(ObjectiveBoundary(), random_seed=2)
    assert algo.inner is not first
    assert algo.inner._kick_sched_idx_d2 == 0
