"""The bounded optical chart and its batched JAX pullback."""
from __future__ import annotations

import jax
import jax.numpy as jnp
import numpy as np

SCALE = 10.0
PHASE = np.pi / (2 * SCALE)


class Chart:
    def __init__(self, pairs, bounds, beamsplitter_gamma=np.sqrt(2.0)):
        self.low, self.high = np.asarray(bounds, dtype=np.float64)
        self.width = self.high - self.low
        if not (np.all(self.width > 0) and np.all(np.isfinite(bounds))):
            raise ValueError("the chart requires finite ordered bounds")
        if not 1 <= beamsplitter_gamma <= 4:
            raise ValueError("beamsplitter gamma must be in [1, 4]")
        indices = {tuple(pair): i for i, pair in enumerate(pairs) if isinstance(pair[0], str)}
        is_log = np.array([not isinstance(pair[0], str) or pair[1] in ("length", "mass")
                           for pair in pairs])
        self.logs = np.flatnonzero(is_log)
        self.log_low = np.log(self.low[self.logs])
        self.log_width = np.log(self.high[self.logs]) - self.log_low
        self.optics = self._pairs(indices, "reflectivity", "tuning")
        self.squeezers = self._pairs(indices, "db", "angle")
        self.gamma = np.array([beamsplitter_gamma if name.startswith("center") else 2.
                               for name, _ in self.optics[2]])
        self.batch_forward = jax.jit(jax.vmap(self.forward))

        def pullback(y, gx):
            _, vjp = jax.vjp(self.forward, y)
            return vjp(gx)[0]

        self.batch_pullback = jax.jit(jax.vmap(pullback))

    @staticmethod
    def _pairs(indices, radius, angle):
        matches = [(name, prop) for name, prop in indices
                   if prop == radius and (name, angle) in indices]
        return (np.array([indices[key] for key in matches], dtype=int),
                np.array([indices[name, angle] for name, _ in matches], dtype=int), matches)

    @staticmethod
    def _polar(a, b):
        squared = a * a + b * b
        zero = squared == 0
        # Keep the JAX pullback finite where the polar angle is undefined.
        r = jnp.where(zero, 0., jnp.sqrt(jnp.where(zero, 1., squared)))
        t = jnp.arctan2(b, jnp.where(zero, 1., a))
        return r, t

    def forward(self, y):
        u = jnp.sin(PHASE * y) ** 2
        x = self.low + self.width * u
        x = x.at[self.logs].set(jnp.exp(self.log_low + self.log_width * u[self.logs]))
        for (i, j, _), gamma, is_squeeze in (
            (self.optics, self.gamma, False), (self.squeezers, 2., True)
        ):
            r, t = self._polar(y[i], y[j])
            amplitude = jnp.sin(PHASE * r)
            strength = jnp.abs(amplitude) if is_squeeze else amplitude ** 2
            x = x.at[i].set(self.low[i] + self.width[i] * strength)
            x = x.at[j].set(jnp.rad2deg(t) / gamma)
        return jnp.clip(x, self.low, self.high)

    def inverse(self, x):
        """Map physical parameters to the canonical branch of the chart."""
        x = np.asarray(x, dtype=np.float64)
        u = (np.clip(x, self.low, self.high) - self.low) / self.width
        xc = np.clip(x[..., self.logs], self.low[self.logs], self.high[self.logs])
        u[..., self.logs] = (np.log(xc) - self.log_low) / self.log_width
        u = np.clip(u, 0, 1)
        y = np.arcsin(np.sqrt(u)) / PHASE
        for (i, j, _), gamma, is_squeeze in (
            (self.optics, self.gamma, False), (self.squeezers, 2., True)
        ):
            r = np.arcsin(u[..., i]) / PHASE if is_squeeze else y[..., i].copy()
            theta = np.deg2rad(x[..., j]) * gamma
            y[..., i] = r * np.cos(theta)
            y[..., j] = r * np.sin(theta)
        return y


def chart_uniform(chart, count, seed):
    """Donor-free starts drawn uniformly in chart coordinates (``--starts chart-uniform``; not in the paper).

    Scalars uniform on [0, S], the chart's canonical branch, so each u = sin^2 follows the arcsine law
    (box parameters pile up near their bounds; length and mass do so in log space). Each mirror
    (reflectivity, tuning) and squeezer (db, angle) pair is uniform in radius on [0, S] and in angle."""
    rng = np.random.default_rng([int(seed), 0xC4A7])
    y = rng.uniform(0., SCALE, size=(count, chart.low.size))
    for i, j, _ in (chart.optics, chart.squeezers):
        radius = rng.uniform(0., SCALE, size=(count, len(i)))
        angle = rng.uniform(-np.pi, np.pi, size=(count, len(i)))
        y[:, i], y[:, j] = radius * np.cos(angle), radius * np.sin(angle)
    return y
