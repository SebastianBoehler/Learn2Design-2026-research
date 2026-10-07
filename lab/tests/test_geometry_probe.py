import numpy as np
import pytest

jax = pytest.importorskip('jax')
jax.config.update('jax_enable_x64', True)
import jax.numpy as jnp  # noqa: E402

from lab.geometry.hessian_probe import probe  # noqa: E402

TH = dict(hard=10.0, soft=10.0, detector=10.0)


class Toy:
    """Box [0,1]^4: saddle in x1, x3 at its lower bound, x2 pushed onto a power limit."""
    bounds = (np.zeros(4), np.ones(4))
    power_thresholds = TH

    @staticmethod
    def objective_function_aux(x):
        s = (x[0] - 0.5) ** 2 - (x[1] - 0.5) ** 2 - x[2] + 0.2 * x[3]
        hard = jnp.stack([TH['hard'] * x[2] / 0.4])[:, None]
        zero = jnp.zeros((1, 1))
        feasible = hard[0, 0] <= TH['hard']
        return s, dict(sensitivity_loss=s, is_feasible=feasible,
                       power_values=dict(hard=hard, soft=zero, detector=zero))


def test_probe_finds_saddle_multiplier_and_bounds():
    rep = probe(Toy(), np.array([0.5, 0.5, 0.4, 0.0]), line_k=2)
    assert set(rep.pop('_arrays')) >= {'Hr', 'Z', 'eig'}
    assert rep['n_at_lower'] == 1 and rep['n_kkt_bad'] == 0
    assert rep['n_active_power'] == 1
    assert rep['multipliers'] == pytest.approx([0.4], abs=1e-6)
    assert rep['tangent_dim'] == 2  # x0, x1 (x2 fixed by the power constraint)
    assert rep['n_negative'] == 1 and rep['eig_min'] == pytest.approx(-2.0)
    assert rep['best_line_gain'] < -1e-3  # the saddle direction is verified downhill


def test_probe_strict_minimum_has_no_gain():
    rep = probe(Toy(), np.array([0.5, 0.0, 0.4, 0.0]), line_k=2)
    # x1 at its lower bound with g = +1 (moving up hurts), so only x0 is free: a strict minimum.
    assert rep['n_negative'] == 0 and rep['tangent_dim'] == 1
    assert rep['best_line_gain'] >= 0.0


class Ring:
    """A narrow periodic resonance in a tuning that local search cannot see from far away."""
    bounds = (np.array([-360.0, 1e-12]), np.array([360.0, 1 - 1e-12]))
    optimization_pairs = [['m1', 'tuning'], ['m1', 'reflectivity']]

    @staticmethod
    def objective_function_aux(x):
        loss = 1.0 - 0.8 / (1.0 + 400.0 * jnp.sin(jnp.deg2rad(x[0] - 37.0)) ** 2) - 0.1 * x[1]
        return loss, dict(is_feasible=jnp.asarray(True))


def test_coord_scan_finds_distant_resonance():
    from lab.geometry.coord_scan import scan
    rep = scan(Ring(), np.array([120.0, 0.5]), coarse=91, chunk=4)
    top = rep['rows'][0]
    assert top['property'] == 'tuning' and top['gain'] < -0.7
    assert abs(((top['best_value'] - 37.0 + 90) % 180) - 90) < 1.0


class Route:
    """Squeezing helps only when mirror m1 is opened (routing) and the angle is right."""
    bounds = (np.array([1e-12, 0.0, -360.0]), np.array([1 - 1e-12, 10.0, 360.0]))
    optimization_pairs = [['m1', 'reflectivity'], ['sq', 'db'], ['sq', 'angle']]

    @staticmethod
    def objective_function(x):
        coupling = 1.0 - x[0]
        return 0.5 - 0.05 * x[1] * coupling * jnp.cos(jnp.deg2rad(2 * (x[2] - 30.0)))

    @classmethod
    def objective_function_aux(cls, x):
        return cls.objective_function(x), dict(is_feasible=jnp.asarray(True))


def test_squeeze_route_needs_routing_and_angle():
    from lab.geometry.coord_scan import squeeze_route
    rep = squeeze_route(Route(), np.array([1 - 1e-12, 0.0, 0.0]), chunk=4)
    row = rep['rows'][0]
    assert row['alone'] > -1e-6  # closed mirror: no coupling, squeezing cannot help
    assert row['mirror'] == 'm1' and row['level'] < 1e-6 and row['best_gain'] < -0.45
    assert abs(row['angle'] - 30.0) < 8.0
