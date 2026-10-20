import numpy as np

from lab.mechanism.bound import cell_widths, coherent_floor, stored_energy


def test_cell_widths_cover_log_grid():
    f = np.logspace(np.log10(20), np.log10(5000), 50)
    w = cell_widths(f)
    assert w.shape == f.shape and np.all(w > 0)
    assert np.allclose(w / f, w[0] / f[0])  # constant in log spacing


def test_coherent_floor_scales_with_energy():
    f = np.logspace(1, 3, 30)
    ref = np.full_like(f, 1e-24)
    a, b = coherent_floor(f, ref, 1e10), coherent_floor(f, ref, 4e10)
    assert np.isclose(a - b, 0.5 * np.log10(4))  # ASD metric: 4x energy is -0.30


def test_stored_energy_fabry_perot_arm():
    spaces = [dict(length=4000.0, ports=[0, 1]), dict(length=1.0, ports=[2, 3])]
    pp = np.array([3e6, 3e6, 10.0, 0.0])
    assert np.isclose(stored_energy(spaces, pp), 3e6 * 4000 + 5.0)
    assert np.isclose(stored_energy(spaces, pp, min_length=10), 3e6 * 4000)
