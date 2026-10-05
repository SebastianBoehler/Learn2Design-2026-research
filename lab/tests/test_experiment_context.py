"""Public context must not inherit historical power, donor or native-S gates."""
from types import SimpleNamespace

import jax
import numpy as np
import pytest

from lab.experiment_context import prepare, public_context, sample_panel


def test_roles_include_large_and_empty_power_subspaces():
    pairs = [[f'boundary{i}', 'power'] for i in range(10)]
    pairs += [[['a', 'power'], ['b', 'power']], ['c', 'tuning']]
    obj = SimpleNamespace(bounds=np.array([[0] * 12, [1] * 12]), n_params=12,
                          optimization_pairs=pairs, problem_spec={'type': 'test'})
    context = public_context(obj)
    assert context['source_power_indices'] == list(range(11))
    assert context['source_power_count'] == 11
    obj.optimization_pairs = [['c', 'tuning']]
    obj.bounds = np.array([[0], [1]])
    obj.n_params = 1
    assert public_context(obj)['source_power_indices'] == []


def test_real_previously_excluded_ten_power_case_is_unscored(tmp_path):
    obj, identity = prepare(143798382, 71, 60, checkpoint_dir=tmp_path)
    assert identity['source_power_count'] == 10
    assert identity['problem_spec']['params']['size'] == 3
    assert identity['problem_spec']['params']['topology'] == 'BDDDGCAAB-LLLLLLLLLSHL'
    assert identity['topology_seed'] == 143798382
    assert identity['optimizer_seed'] == 71
    assert not obj.unbounded
    assert obj.eval_count == 0
    assert not list(tmp_path.iterdir())
    assert not {'population_sha256', 'fork_fingerprints', 'proposal_seed'} & identity.keys()


@pytest.mark.parametrize(('topology', 'power_count'), [
    ('AAAAAAAAA-SSSSSSSSSSDH', 0),
    ('ABBGDGBEA-SLLLSDSLSLSL', 6),  # Public donor corpus row 0.
])
def test_real_zero_power_and_donor_topologies_are_accepted(topology, power_count):
    from dfbench import Objective
    from dfbench.problems import UIFOProblem

    obj = Objective(UIFOProblem(size=3, topology=topology))
    context = public_context(obj)
    assert context['source_power_count'] == power_count
    assert obj.eval_count == 0


def test_setup_keeps_optimizer_rng_and_method_setters_available(tmp_path):
    obj, identity = prepare(143798382, 23, 60, checkpoint_dir=tmp_path)
    first = np.asarray(obj.random_params_bounded(3))
    obj.set_seed(23)
    np.testing.assert_array_equal(first, obj.random_params_bounded(3))
    obj.set_seed(24)
    assert not np.array_equal(first, obj.random_params_bounded(3))
    obj.set_space_mode(True, unit_mapping=jax.nn.sigmoid,
                       inverse_unit_mapping=lambda x: jax.numpy.log(x / (1 - x)))
    assert obj.unbounded
    assert identity['base_hash'] == public_context(obj)['base_hash']
    assert obj.eval_count == 0


def test_real_panel_preserves_repeated_ten_power_seed():
    rows = sample_panel([(143798382, 3), (143798382, 4), (143798382, 3)])
    assert [row['optimizer_seed'] for row in rows] == [3, 4, 3]
    assert len({row['base_hash'] for row in rows}) == 1
    assert all(row['source_power_count'] == 10 for row in rows)


def test_prepare_does_not_require_float64(tmp_path):
    from dfbench import Objective

    with jax.enable_x64(False):
        obj, identity = prepare(143798382, 6, 60, checkpoint_dir=tmp_path,
                                objective_factory=Objective)
        assert not jax.config.jax_enable_x64
        assert obj.random_params_bounded().dtype == np.dtype('float32')
        assert identity['source_power_count'] == 10
        assert obj.eval_count == 0


@pytest.mark.parametrize('seconds', [0, -1, float('nan'), float('inf')])
def test_invalid_budget_fails_before_constructing_an_objective(seconds):
    with pytest.raises(ValueError, match='finite and positive'):
        prepare(7, 9, seconds)
