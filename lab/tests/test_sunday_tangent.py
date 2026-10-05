"""Analytic geometry, public callable lifecycle and real-result admission regressions."""
import time
import numpy as np
import pytest
from scipy.special import logit

from lab.sunday_power.tangent import TangentOperator
from lab.sunday_power.tangent_geometry import derivative_check, difference_points, direction
from lab.sunday_power.tangent_verify import validate_tangent


class AnalyticObjective:
    """Instrumented differentiable fixture; no simulator or performance claim."""
    unbounded = True

    def __init__(self, *, infeasible_trials=False, admission=True):
        self.started = time.perf_counter()
        self.logging = True
        self.eval_count = 0
        self.time_steps = []
        self.logged = []
        self.infeasible_trials = infeasible_trials
        self.admission = admission

    @property
    def time_elapsed(self):
        return time.perf_counter()-self.started

    @property
    def budget_exceeded(self):
        return False

    def value_function_aux(self, *, unbounded):
        import jax.numpy as jnp
        assert unbounded is False
        if not self.logging:
            raise RuntimeError('raw callable before logging')

        def raw(x):
            # Both coordinates improve the objective; their sum meets a power wall.
            sensitivity = -2*x[0]-x[1]
            powers = dict(hard=jnp.asarray([x.sum()]), soft=jnp.asarray([.2*x[0]]),
                          detector=jnp.asarray([.3*x[1], .1*x[0]]))
            feasible = x.sum() <= 1
            if self.infeasible_trials:
                feasible &= jnp.max(jnp.abs(x-jnp.asarray([.49, .5]))) < 1e-4
            aux = dict(sensitivity_loss=sensitivity, power_values=powers,
                       is_feasible=feasible, penalty=jnp.asarray(0.))
            return sensitivity, aux
        return raw

    def log_evaluation(self, *, params, loss, aux):
        if self.admission:
            self.eval_count += 1
            self.time_steps.append(self.time_elapsed)
            self.logged.append((np.asarray(params), loss, aux))


def operator():
    return TangentOperator(dict(bounds=[[0., 0.], [1., 1.]],
                                thresholds=dict(hard=1., soft=1., detector=1.)))


def parent():
    return dict(x=logit([.49, .5]), loss=-1.48, slot=0, step=100, seconds=0.)


def test_direction_uses_joint_coordinates_and_respects_active_power():
    jacobian = np.asarray([[-2., -1.], [1., 1.], [0., 0.], [0., 0.], [0., 0.]])
    delta, reason = direction(np.asarray([.5, .5]), np.asarray([1., .2, .1, .1]), jacobian)
    assert reason == 'trial'
    assert delta[0] > 0 and delta[1] < 0
    assert np.max(np.abs(delta)) <= .002
    assert (jacobian[1:]@delta <= .8*(1-np.asarray([1., .2, .1, .1]))+1e-12).all()


def test_difference_check_uses_displacement_after_box_clipping():
    unit, delta = np.asarray([1e-12, .5]), np.asarray([-.002, .002])
    points = difference_points(unit, delta)
    derivative = np.asarray([[3., -2.], [1., 1.]])
    values = points@derivative.T
    good, actual, predicted = derivative_check(points, values, derivative)
    assert good
    np.testing.assert_allclose(actual, predicted, atol=1e-14)
    assert not derivative_check(points, values, derivative*5)[0]


def test_stage_compiles_after_logging_checks_derivatives_and_logs_actual_trial():
    obj = AnalyticObjective()
    child, arrays, record = operator().stage(obj, parent(), 120.)
    assert record['ready'] and record['accepted'] and record['derivative_sanity']
    assert record['finite_trial'] and record['compile_seconds'] >= 0
    assert record['cap_overrun_seconds'] == 0
    assert arrays['derivative'].shape == (5, 2)
    assert child['feasible'] and child['loss'] < parent()['loss']
    assert child['seconds'] in obj.time_steps
    assert obj.eval_count == len(record['calls']) == 5
    assert [c['kind'] for c in record['calls']] == [
        'base', 'derivative', 'finite_difference', 'finite_difference', 'trial']


def test_actual_infeasibility_rejects_linear_model_trials_without_faking_readiness():
    obj = AnalyticObjective(infeasible_trials=True)
    child, _, record = operator().stage(obj, parent(), 120.)
    assert child is None and not record['accepted']
    assert record['ready'] and record['finite_trial']
    assert record['reason'] == 'trial_rejected'
    assert all(not call['feasible'] for call in record['calls'] if call['kind'] == 'trial')


def test_unadmitted_parent_never_produces_a_child_or_ready_mechanics():
    child, _, record = operator().stage(AnalyticObjective(admission=False), parent(), 120.)
    assert child is None and not record['ready']
    assert record['reason'] == 'invalid_parent'


def test_raw_getter_is_never_acquired_before_logging_or_after_allowance():
    obj = AnalyticObjective()
    obj.logging = False
    child, _, record = operator().stage(obj, parent(), 0.)
    assert child is None and record['calls'] == []
    with pytest.raises(RuntimeError, match='before logging'):
        operator().stage(obj, parent(), 120.)


def test_nonfinite_derivative_cannot_reach_trial():
    with pytest.raises(ValueError, match='nonfinite'):
        direction(np.asarray([.5, .5]), np.ones(4), np.full((5, 2), np.nan))


def test_accepted_trial_must_improve_the_archived_parent_too():
    saved = parent()
    saved['loss'] = -10.
    child, _, record = operator().stage(AnalyticObjective(), saved, 120.)
    assert child is None and not record['accepted']
    assert record['ready']


def test_saturated_parent_is_explicitly_interiorized_and_really_rescored():
    saved = parent()
    saved['x'] = np.asarray([40., -40.])
    saved['loss'] = -2.
    child, arrays, record = operator().stage(AnalyticObjective(), saved, 120.)
    assert child is None
    assert record['interior_clipped_coordinates'] == 2
    assert record['calls'][0]['kind'] == 'base' and record['calls'][0]['finite']
    assert np.isfinite(arrays['call_0_x']).all()
    np.testing.assert_array_equal(saved['x'], [40., -40.])


def test_raw_validator_rechecks_readiness_and_actual_accepted_feasibility():
    _, arrays, record = operator().stage(AnalyticObjective(), parent(), 120.)
    assert validate_tangent(record, arrays)['valid']
    arrays['call_4_utilization'][0] = 1.01
    with pytest.raises(ValueError, match='actual feasible improvement'):
        validate_tangent(record, arrays)


def test_raw_validator_rejects_claimed_finite_difference_success():
    _, arrays, record = operator().stage(AnalyticObjective(), parent(), 120.)
    arrays['derivative'] = arrays['derivative'] * 100
    with pytest.raises((ValueError, AssertionError)):
        validate_tangent(record, arrays)
