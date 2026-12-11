import jax
import numpy as np

from lab.valley.chart import Chart

jax.config.update("jax_enable_x64", True)


def chart_fixture():
    pairs = [("m11", "reflectivity"), ("m11", "tuning"), ("center11", "reflectivity"),
             ("center11", "tuning"), ("m11sus", "mass"), [["m11_m12", "length"]],
             ("boundary10", "db"), ("boundary10", "angle"), ("boundary12", "power")]
    low = np.array([1e-12, -360, 1e-12, -360, .01, .1, 0, -360, 0])
    high = np.array([1 - 1e-12, 360, 1 - 1e-12, 360, 200, 4000, 10, 360, 200])
    return Chart(pairs, [low, high])


def test_chart_round_trip_modulo_optical_periods():
    chart = chart_fixture()
    x = np.array([[.91, 359, .35, 275, .014, 3999, 6, 290, 100],
                  [.04, -91, .99, -360, 200, .1, 10, -178, 200]])
    bounded = np.asarray(chart.batch_forward(chart.inverse(x)))
    angular = [1, 3, 7]
    period = 360 / np.array([2, np.sqrt(2.), 2])
    np.testing.assert_allclose((bounded[:, angular] - x[:, angular]) / period,
                               np.rint((bounded[:, angular] - x[:, angular]) / period), atol=1e-13)
    indices = [i for i in range(x.shape[1]) if i not in angular]
    np.testing.assert_allclose(bounded[:, indices], x[:, indices], rtol=1e-12, atol=1e-13)


def test_chart_bounds_and_log_midpoints():
    chart = chart_fixture()
    y = np.random.default_rng(42).uniform(-350, 350, size=(100, 9))
    bounded = np.asarray(chart.batch_forward(y))
    assert np.all(bounded >= chart.low) and np.all(bounded <= chart.high)
    x = np.asarray(chart.forward(np.full(9, 5.)))
    np.testing.assert_allclose(x[[4, 5]], np.sqrt(chart.low[[4, 5]] * chart.high[[4, 5]]))


def test_chart_pullback_matches_directional_difference():
    chart = chart_fixture()
    rng = np.random.default_rng(421)
    y, direction, gx = rng.uniform(.2, 4, size=(3, 9))
    grad = np.asarray(chart.batch_pullback(y[None], gx[None]))[0]
    h = 2e-6
    numerical = gx @ (chart.forward(y + h * direction) - chart.forward(y - h * direction)) / (2 * h)
    np.testing.assert_allclose(grad @ direction, numerical, rtol=1e-8)
    assert np.isfinite(chart.batch_pullback(np.zeros((1, 9)), gx[None])).all()
