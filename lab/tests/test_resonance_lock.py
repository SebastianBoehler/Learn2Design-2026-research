import numpy as np

from lab.mechanism import resonance_lock as RL

LB, UB = np.full(2, -360.0), np.full(2, 360.0)
CAV = dict(name="a_b", ends=[dict(sign=1.0, tuning=0, port=0), dict(sign=-1.0, tuning=1, port=1)])


def fake_power(peak, hw):
    """Lorentzian carrier power of CAV around psi = peak (180-periodic)."""
    def carrier_power(X):
        d = RL.wrap90(np.array([RL.psi(x, CAV) for x in X]) - peak)
        p = 1.0 / (1.0 + (d / hw) ** 2)
        return np.stack([p, 0.5 * p], axis=1)
    return carrier_power


def test_wrap90_is_periodic():
    assert np.allclose(RL.wrap90([0.0, 180.0, 91.0, -91.0]), [0.0, 0.0, -89.0, 89.0])


def test_shift_psi_moves_psi_and_stays_in_bounds():
    x = np.array([359.0, -359.0])
    y = RL.shift_psi(x, CAV, 10.0, LB, UB)
    assert np.isclose(RL.wrap90(RL.psi(y, CAV) - RL.psi(x, CAV) - 10.0), 0.0)
    assert np.all(y <= UB) and np.all(y >= LB)


def test_measure_finds_peak_width_and_detuning():
    hw = 1e-3
    x = np.array([0.0, 0.0])
    m = RL.measure(x, CAV, fake_power(peak=0.5 * hw, hw=hw), LB, UB)
    assert m["found"]
    assert np.isclose(m["peak"], 0.5 * hw, rtol=1e-2)
    assert np.isclose(m["hwhm"], hw, rtol=5e-2)
    assert np.isclose(m["delta"], -0.5, atol=0.05)


def test_lock_reaches_detuned_target_from_far_away():
    hw, peak = 2e-4, 37.0
    cp = fake_power(peak, hw)
    x = np.array([10.0, -5.0])
    y, log = RL.lock(x, [CAV], {"a_b": dict(delta=0.58)}, cp, LB, UB)
    assert not any(e["failed"] for e in log)
    assert np.isclose(RL.wrap90(RL.psi(y, CAV) - peak) / hw, 0.58, atol=0.05)


def test_target_of_roundtrip():
    hw, peak = 1e-3, 3.0
    cp = fake_power(peak, hw)
    ref = RL.set_psi(np.zeros(2), CAV, peak - 0.3 * hw, LB, UB)
    tg = RL.target_of(RL.measure(ref, CAV, cp, LB, UB))
    y, _ = RL.lock(np.array([50.0, 1.0]), [CAV], {"a_b": tg}, cp, LB, UB)
    assert np.isclose(RL.wrap90(RL.psi(y, CAV) - peak) / hw, -0.3, atol=0.05)


def test_flat_power_is_not_a_resonance():
    flat = lambda X: np.ones((len(X), 2))
    assert not RL.measure(np.zeros(2), CAV, flat, LB, UB)["found"]
