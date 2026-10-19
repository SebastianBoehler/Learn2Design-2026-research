"""prune.Pruned: identity equals the template; a dump equals explicit deletion; vacfix adds circulator vacuum.

    python -m pytest test_prune.py -q      (CPU, ~2 min)
"""
import os, sys

import jax
jax.config.update('jax_enable_x64', True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prune import Pruned, reflectivities  # noqa: E402
import prune_verify as pv  # noqa: E402

TOPO = 1


@pytest.fixture(scope='module')
def design():
    from dfbench.problems import UIFOProblem
    p = UIFOProblem(size=3, topology_seed=TOPO)
    lo, hi = np.asarray(p.bounds, float)
    x = lo + (hi - lo) / (1 + np.exp(-np.random.default_rng(0).normal(0, 1.5, p.n_params)))
    return p, x


def test_identity(design):
    from dfbench.problems import UIFOProblem
    p, x = design
    a = float(p.objective_function(jnp.asarray(x)))
    b = float(Pruned(UIFOProblem(size=3, topology_seed=TOPO)).objective_function(jnp.asarray(x)))
    assert abs(a - b) < 1e-9


def test_dump_equals_deletion(design):
    p, x = design
    m = sorted(n for n in reflectivities(p, x) if n.startswith('m'))[3]
    row = pv.check(TOPO, x, dump=[m], label='test')
    assert row['abs_diff'] < 1e-6


def test_vacfix_adds_circulator_ports():
    import vacfix
    from differometor.setups import Setup
    s = sys.modules['differometor.simulate']
    g = dict(parameters=[], nodes={
        'c': dict(component='directional_beamsplitter', properties={}),
        'm': dict(component='mirror', properties=dict(loss=0.0, reflectivity=0.5, tuning=0.0))},
        edges={'c_m': dict(properties=dict(length=1.0, refractive_index=1.0), source_port='left', target_port='left')})
    try:
        vacfix.disable(); stock = s.build(Setup.from_data(g))[0][2]
        vacfix.enable(); fixed = s.build(Setup.from_data(g))[0][2]
    finally:
        vacfix.disable()
    assert not any(k.startswith('c.') for k in stock)
    assert {k for k in fixed if k.startswith('c.')} == {'c.right', 'c.top', 'c.bottom'}
