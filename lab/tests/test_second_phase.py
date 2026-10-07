import numpy as np
import pytest

jax = pytest.importorskip('jax')
jax.config.update('jax_enable_x64', True)
import jax.numpy as jnp  # noqa: E402

from lab.geometry import second_phase as sp  # noqa: E402

TH = dict(hard=3.5e6, soft=1e9, detector=1e9)
SCALE = jnp.array([1.0, 1e4, 1e-2, 3.0])  # ill-conditioned (stiff "resonance" + flat coordinate)


class FakeObj:
    """N-like Objective in logit space: coordinate 0 is a laser (ratio = x0 / 100)."""
    optimization_pairs = [['laser', 'power'], ['m1', 'tuning'], ['m2', 'mass'], ['m3', 'length']]
    bounds = (np.array([0.0, -360.0, 0.01, 0.1]), np.array([200.0, 360.0, 200.0, 4000.0]))
    power_thresholds = TH

    def __init__(self, budget=400):
        self.calls, self.budget = 0, budget

    @staticmethod
    def _f(z):
        x0 = 200.0 / (1 + jnp.exp(-z[0]))
        ratio = x0 / 100.0
        relu = jnp.maximum(ratio - 1, 0)
        q = jnp.sum(SCALE * (z - jnp.array([0.0, 0.3, -1.0, 2.0])) ** 2 * jnp.array([0, 1, 1, 1]))
        return q - 0.1 * ratio + relu / (1 + relu)

    @property
    def budget_exceeded(self):
        return self.calls >= self.budget

    def value_function(self, unbounded=True):
        return self._f

    def vmap_value_and_grad_aux(self, Z):
        self.calls += 1
        Z = jnp.asarray(Z)
        loss, grad = jax.vmap(jax.value_and_grad(self._f))(Z)
        x0 = 200.0 / (1 + jnp.exp(-Z[:, 0]))
        hard = (x0 * TH['hard'] / 100.0)[:, None, None]
        zero = jnp.zeros((len(Z), 1, 1))
        aux = dict(is_feasible=x0 <= 100.0, penalty=jnp.maximum(x0 / 100 - 1, 0),
                   power_values=dict(hard=hard, soft=zero, detector=zero))
        return loss, grad, aux


def start():
    return np.tile(np.array([-1.0, 0.0, 0.0, 0.0]), (8, 1)) + 0.01 * np.arange(8)[:, None]


def test_lasers_project_onto_power_limit():
    obj = FakeObj()
    Z = start()
    _, _, aux = obj.vmap_value_and_grad_aux(Z)
    lasers = sp.Lasers(obj, eps=2e-3)
    Zp = lasers.project(Z, lasers.ratio(aux))
    _, _, aux_p = obj.vmap_value_and_grad_aux(Zp)
    assert np.allclose(lasers.ratio(aux_p), 1 - 2e-3, atol=1e-9)


@pytest.mark.parametrize('method', ['newton', 'linewidth'])
def test_curvature_methods_solve_ill_conditioned_quadratic(method):
    obj = FakeObj(budget=150)
    f0 = float(np.min(obj.vmap_value_and_grad_aux(start())[0]))
    out = sp.METHODS[method](obj, start())
    assert out['evals'] > 0 and min(out['best']) < f0 - 0.5  # stiff coordinate alone holds ~900
    assert min(out['best']) < -0.09  # near the optimum (-0.1 at the power limit)


def test_pwall_reaches_boundary_and_control_runs():
    proj = sp.METHODS['pwall'](FakeObj(budget=60), start())
    ctrl = sp.METHODS['adam'](FakeObj(budget=60), start())
    assert proj['projected'] and not ctrl['projected'] and ctrl['final_ratio'] is None
    assert np.allclose(proj['final_ratio'], 1 - 2e-3, atol=1e-6)  # every chain on the limit


def test_steihaug_respects_radius_and_negative_curvature():
    H = np.diag([1.0, -2.0])
    p, Hp = sp.steihaug(lambda Z, V: V @ H.T, np.zeros((1, 2)), np.array([[1.0, 0.1]]), np.array([0.5]))
    assert np.linalg.norm(p) == pytest.approx(0.5) and np.allclose(Hp, p @ H.T)
