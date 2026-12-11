"""Donor-free starts for the VALLEY-inspired runner (``--starts uniform``)."""
import numpy as np

from lab.valley.runner import parser
from lab.valley.starts import uniform_starts


def test_uniform_starts_inside_box_and_reproducible():
    bounds = (np.array([-1.0, 0.0, 10.0]), np.array([1.0, 2.0 * np.pi, 20.0]))
    a, lineage, receipt = uniform_starts(bounds, 64, 506450585)
    b, _, _ = uniform_starts(bounds, 64, 506450585)
    c, _, _ = uniform_starts(bounds, 64, 1)
    assert a.shape == (64, 3) and np.array_equal(a, b) and not np.array_equal(a, c)
    assert (a > bounds[0]).all() and (a < bounds[1]).all()
    assert lineage == [] and receipt["kind"] == "uniform"


def test_starts_flag_defaults_to_donors():
    base = ["--topology-seed", "1", "--optimizer-seed", "2", "--budget", "10", "--out", "/tmp/x"]
    assert parser().parse_args(base).starts == "donors"
    assert parser().parse_args(base + ["--starts", "uniform"]).starts == "uniform"
