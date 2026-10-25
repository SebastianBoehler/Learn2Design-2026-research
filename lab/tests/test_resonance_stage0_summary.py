import numpy as np

from lab.mechanism.resonance_stage0_summary import boot_ci, state, wilson


def test_boot_ci_brackets_mean_and_drops_nan():
    out = boot_ci([1.0, 2.0, 3.0, np.nan])
    assert out["n"] == 3 and out["mean"] == 2.0
    assert out["ci95"][0] <= 2.0 <= out["ci95"][1]


def test_wilson_interval():
    out = wilson(5, 10)
    assert out["share"] == 0.5 and 0.2 < out["ci95"][0] < 0.5 < out["ci95"][1] < 0.8
    assert wilson(0, 0) == dict(k=0, n=0)


def test_state_classes():
    assert state(dict(found=False)) == "no_peak"
    assert state(dict(found=True, delta=0.05)) == "resonant"
    assert state(dict(found=True, delta=-0.6)) == "detuned"
    assert state(dict(found=True, delta=40.0)) == "off_peak"
