"""Fresh-fork invariants for the unchanged role-prior rescue mechanism."""
from types import SimpleNamespace
import numpy as np
from lab.active_trajectory.role_prior import apply_confident_role_prior_rescue, canonical_role_key


def setup():
    objective = SimpleNamespace(bounds=np.array([[0., 0.], [1., 1.]]),
        optimization_pairs=[('lens1', 'x'), ('mirror2', 'y')])
    key = canonical_role_key(objective.optimization_pairs[0])
    artifact = {'local_gate_passed': True, 'config': {'alpha': .5},
                'minimum_role_support': 5, 'maximum_role_q75_error': .1,
                'role_values': {key: .5}, 'role_support': {key: 5}, 'role_q75_error': {key: .05}}
    return objective, artifact


def test_eligible_fixed_point_can_have_zero_changed_coordinates():
    objective, artifact = setup()
    current = np.array([0., 40.])
    result, replay = apply_confident_role_prior_rescue(objective, current, artifact)
    assert replay['authorized_count'] == 1
    assert replay['updated_count'] == 0
    np.testing.assert_array_equal(result, current)


def test_rescue_preserves_ineligible_saturated_coordinate_and_input():
    objective, artifact = setup()
    current = np.array([2., 40.])
    original = current.copy()
    result, replay = apply_confident_role_prior_rescue(objective, current, artifact)
    assert result[0] != current[0]
    assert result[1].tobytes() == current[1].tobytes()
    assert replay['authorized_count'] == replay['updated_count'] == 1
    np.testing.assert_array_equal(current, original)


def test_low_support_is_no_parameter_action():
    objective, artifact = setup()
    artifact['role_support'] = {key: 4 for key in artifact['role_support']}
    current = np.array([2., -40.])
    result, replay = apply_confident_role_prior_rescue(objective, current, artifact)
    assert replay['authorized_count'] == replay['updated_count'] == 0
    np.testing.assert_array_equal(result, current)
