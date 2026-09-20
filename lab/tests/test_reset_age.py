"""Reset correction follows moment lifetime without resetting the global clock."""
import numpy as np
import pytest
from lab.reset_age.state import CorrectionAge


def test_reset_restarts_correction_without_resetting_other_chains():
    state = CorrectionAge(3, corrected=True)
    for step in range(1, 101):
        state.advance(step)
    state.clear('kick', [0, 2], 100, .32)
    np.testing.assert_array_equal(state.advance(101), [[1], [101], [1]])
    assert state.global_step == 101
    assert state.events[0]['ages_before'] == [100, 100]


def test_instrumented_native_keeps_global_correction_after_clear():
    state = CorrectionAge(2, corrected=False)
    assert state.advance(1) == 1
    state.clear('selection', [0, 1], 1, .5)
    state.clear('kick', [1], 1, .5)
    assert state.advance(2) == 2
    np.testing.assert_array_equal(state.ages, [1, 1])


def test_no_reset_correction_and_constant_gradient_post_reset():
    from lab.reset_age.patch import source_text
    from lab.public_reference.identity import ASSETS
    native = (ASSETS/'rank4_compatible.py').read_text()
    a, b = source_text(native, False), source_text(native, True)
    assert a.replace('corrected=False', 'corrected=True', 1) == b
    state = CorrectionAge(2, corrected=True)
    for step in range(1, 101):
        age = state.advance(step)
        np.testing.assert_allclose(1 - .9 ** age, 1 - .9 ** step, rtol=1e-14)
        np.testing.assert_allclose(1 - .99 ** age, 1 - .99 ** step, rtol=1e-14)
    state.clear('kick', [0], 100, .32)
    m = v = 0.
    for step in range(101, 114):
        age = state.advance(step)
        m, v = .9*m+.1, .99*v+.01
        corrected = (m/(1-.9**age[0,0])) / np.sqrt(v/(1-.99**age[0,0]))
        assert corrected == pytest.approx(1., abs=1e-14)
    assert m/np.sqrt(v) == pytest.approx(2.131078349376523)


def test_invalid_resume_and_clear_rejected():
    state = CorrectionAge(2, corrected=True)
    with pytest.raises(ValueError, match='resumed'): state.advance(10)
    state.advance(1)
    with pytest.raises(ValueError, match='slot'): state.clear('kick', [2], 1, .32)
