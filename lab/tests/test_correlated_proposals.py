"""CPU-only proposal invariants; no simulator or GPU evaluations."""
import numpy as np
import pytest
from lab.correlated_proposals.noise import ScreenNoise, geometry


def donors():
    return np.random.default_rng(17).normal(size=(16, 187))


def test_covariance_is_positive_definite_with_unit_marginal_variance():
    values = donors()
    values[:, 3] = 2.
    covariance, factor = geometry(values)
    np.testing.assert_allclose(np.diag(covariance), 1., atol=1e-14)
    np.testing.assert_allclose(factor @ factor.T, covariance, atol=1e-14)
    assert np.linalg.eigvalsh(covariance).min() >= .5 - 1e-13
    np.testing.assert_array_equal(covariance[3], np.eye(187)[3])


def test_constant_donors_have_identity_covariance():
    covariance, factor = geometry(np.ones((16, 5)))
    np.testing.assert_array_equal(covariance, np.eye(5))
    np.testing.assert_array_equal(factor, np.eye(5))


@pytest.mark.parametrize('values', [np.ones((15, 3)), np.ones(16), np.empty((16, 0)),
                                   np.full((16, 3), np.nan), np.full((16, 3), np.inf)])
def test_invalid_donors_fail_without_identity_fallback(values):
    with pytest.raises(ValueError):
        geometry(values)


def test_rng_consumption_and_orientation_control():
    native = np.random.default_rng(19)
    candidate = ScreenNoise(np.random.default_rng(19), donors(), 'C')
    control = ScreenNoise(np.random.default_rng(19), donors(), 'Q')
    for _ in range(3):
        parents = native.integers(0, 16, size=336)
        np.testing.assert_array_equal(candidate.integers(0, 16, size=336), parents)
        np.testing.assert_array_equal(control.integers(0, 16, size=336), parents)
        original = native.standard_normal((336, 187))
        changed = candidate.standard_normal((336, 187))
        rotated = control.standard_normal((336, 187))
        np.testing.assert_array_equal(candidate.original[-1], original)
        np.testing.assert_array_equal(np.abs(changed), np.abs(rotated))
        np.testing.assert_array_equal(np.linalg.norm(changed, axis=1), np.linalg.norm(rotated, axis=1))
        assert not np.array_equal(changed, original)
    assert native.bit_generator.state == candidate.generator.bit_generator.state
    assert native.bit_generator.state == control.generator.bit_generator.state
    assert candidate.arrays()['transformed'].shape == (1008, 187)
    np.testing.assert_array_equal(candidate.arrays()['donors'], donors())


def test_unknown_method_and_incomplete_screen_rejected():
    with pytest.raises(ValueError):
        ScreenNoise(np.random.default_rng(0), donors(), 'R')
    with pytest.raises(ValueError):
        ScreenNoise(np.random.default_rng(0), donors(), 'C').arrays()


def test_frozen_native_source_and_single_screen_change():
    import hashlib
    from pathlib import Path
    from lab.correlated_proposals.policy import load, source_text
    from lab.reset_age.patch import source_text as native
    path = Path('run_data/exp092/reference/rank4_compatible.py')
    original = path.read_text()
    assert hashlib.sha256(original.encode()).hexdigest() == '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'
    for method in ('C', 'Q'):
        changed = source_text(original, method)
        begin = changed.index('        if not hasattr(self, "correlated_screen"):\n')
        end = changed.index('        n = base.shape[1]\n', begin)
        assert changed[:begin] + changed[end:] == native(original, False)
        algorithm = load(path, method)
        assert algorithm.inner.n_chains == 16
        assert algorithm.inner.lr == .2
        assert algorithm.inner.screen_diverse == 64
    with pytest.raises(ValueError):
        source_text(original, 'unknown')


def test_candidate_preserves_centers_and_changes_only_first_screen():
    from pathlib import Path
    from types import SimpleNamespace
    from lab.correlated_proposals.policy import load
    values = donors()
    algorithm = load(Path('run_data/exp092/reference/rank4_compatible.py'), 'C').inner
    algorithm._merit_chunked = lambda objective, candidates: np.zeros(len(candidates))
    objective = SimpleNamespace(time_elapsed=1., eval_count=0)
    initial, _ = algorithm._screen_once(objective, values, np.random.default_rng(21), 1024, (.15, .4, .9))
    np.testing.assert_array_equal(np.asarray(initial)[:16], values)
    assert initial.shape == (1024, 187)
    second, _ = algorithm._screen_once(objective, values, np.random.default_rng(21), 1024, (.15, .4, .9))
    native = load(Path('run_data/exp092/reference/rank4_compatible.py'), 'N').inner
    native._merit_chunked = algorithm._merit_chunked
    expected, _ = native._screen_once(objective, values, np.random.default_rng(21), 1024, (.15, .4, .9))
    np.testing.assert_array_equal(second, expected)
    assert not np.array_equal(initial, second)
