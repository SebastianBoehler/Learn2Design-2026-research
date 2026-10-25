import numpy as np

from lab.mechanism.resonance_census import cavity_rows, summarize


def _kv(r_a, r_b, t_a, t_b):
    return {"'m01'|'reflectivity'": r_a, "'m01'|'tuning'": t_a,
            "'mt11'|'reflectivity'": r_b, "'mt11'|'tuning'": t_b,
            "'m01_mt11'|'length'": 4000.0}


def test_resonant_hr_cavity_has_zero_detuning():
    n_cav, n_hr, rows = cavity_rows(_kv(0.999, 0.999, 90.0, 0.0))
    assert (n_cav, n_hr) == (1, 1)
    assert rows[0] == (0.0, 0.0)


def test_detuning_in_half_linewidths():
    t = 2e-3  # total transmission
    dev = np.rad2deg(0.25 * t)  # one half-linewidth in this convention
    _, _, rows = cavity_rows(_kv(1 - t / 2, 1 - t / 2, dev, 0.0))
    assert np.allclose(rows[0], (1.0, 1.0))


def test_transparent_end_is_not_a_cavity():
    assert cavity_rows(_kv(0.001, 0.999, 0.0, 0.0))[:2] == (0, 0)


def test_summarize_skips_shallow_designs():
    entries = [dict(loss=-0.1, topology_seed=1, kv=_kv(0.999, 0.999, 0.0, 0.0)),
               dict(loss=0.3, topology_seed=2, kv=_kv(0.999, 0.999, 0.0, 0.0))]
    out = summarize(entries)
    assert out["designs"] == 1 and out["hr_cavities"]["median"] == 1.0
