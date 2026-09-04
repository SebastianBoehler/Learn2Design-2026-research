import jax
import numpy as np

from lab.basin_proposals import paired_proposals


def test_unmatched_random_coordinates_remain_bit_identical_even_at_saturation():
    class Context:
        eval_count = 0
        bounds = np.array([[0., 0.], [1., 1.]])
        optimization_pairs = [['a', 'x'], ['b', 'x']]

        def set_space_mode(self, mode):
            assert mode is True

        def random_params_unbounded(self, rng_key):
            return np.array([int(np.asarray(rng_key)[0]) % 100 / 10, 40.0001])

    artifact = {'topologies': [{'bounds': [[0.], [1.]], 'roles': [['a', 'x']]}],
                'donors': [{'hash': str(i), 'root': str(i), 'stored_loss': -1.,
                            'topology_id': 0, 'bounded_values': [v], 'correction': {}}
                           for i, v in enumerate([.1, .3, .6, .9])]}
    with jax.enable_x64(True):
        random, corpus, record = paired_proposals(Context(), 84101, artifact)
        repeated, _, _ = paired_proposals(Context(), 84101, artifact)
    np.testing.assert_array_equal(random, repeated)
    np.testing.assert_array_equal(random[:, 1], corpus[:, 1])
    assert np.any(random[:, 0] != corpus[:, 0])
    assert record['objective_evaluations'] == 0
    assert len({r['root'] for r in record['proposals']}) == 4
