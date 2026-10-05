"""Logit derivative repair and adaptive physical-acceptance regression tests."""
from types import SimpleNamespace
import numpy as np
import pytest
from scipy.special import logit
from lab.tests.test_sunday_tangent import AnalyticObjective as BoundedFixture
from lab.night_refine.coupled import CoupledOperator
from lab.night_refine.coupled_verify import validate_coupled
from lab.night_refine.geometry import derivative_check, difference_points, next_radius


class Objective(BoundedFixture):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._refinement = SimpleNamespace(observe=lambda *args: None)

    def value_function_aux(self, *, unbounded):
        import jax
        assert unbounded is True
        bounded = super().value_function_aux(unbounded=False)
        return lambda x: bounded(jax.nn.sigmoid(x))


def run(**kwargs):
    obj = Objective(**kwargs)
    operator = CoupledOperator(dict(thresholds=dict(hard=1., soft=1., detector=1.)))
    child, arrays, record = operator.stage(obj, dict(x=logit([.49, .5]), loss=-1.48), 240.)
    validate_coupled(record, arrays)
    assert obj.eval_count == sum(c['admitted'] for c in record['calls'])
    return child, arrays, record


def test_coupled_joint_trials_have_logged_actual_gain_and_adaptive_radius():
    child, arrays, record = run()
    assert record['ready'] and record['accepted'] and child['loss'] < -1.48
    assert len(record['steps']) == 4
    assert all(s['derivative_sanity'] for s in record['steps'])
    assert record['steps'][0]['next_radius'] > record['steps'][0]['radius']
    arrays['call_4_utilization'][0] = 1.1
    with pytest.raises(ValueError):
        validate_coupled(record, arrays)


def test_actual_constraint_miss_shrinks_radius_without_admitting_infeasible_points():
    child, _, record = run(infeasible_trials=True)
    assert record['ready'] and not record['steps'][0]['accepted']
    assert record['steps'][0]['next_radius'] < record['steps'][0]['radius']
    assert all(s['actual_feasible'] for s in record['steps'] if s['accepted'])


def test_unlogged_response_cannot_qualify():
    child, _, record = run(admission=False)
    assert child is None and not record['ready']


def test_symmetric_logit_difference_does_not_clip_saturated_coordinates():
    x, delta = np.array([-40., 40., 0.]), np.array([.02, -.02, .01])
    points = difference_points(x, delta)
    np.testing.assert_allclose(points.mean(axis=0), x, rtol=0, atol=1e-15)
    jac = np.array([[1., 2., 3.]])
    assert derivative_check(points, points @ jac.T, jac)[0]
    assert not derivative_check(points, points @ jac.T, jac*10)[0]
    assert next_radius(.02, False, 1.) == .005
