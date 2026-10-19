"""Mirror-tuning chart (S2fTC) for S2fTX / polish: host (numpy) and device (jnp) versions.

Port of run_data/day-review-20261011/crlean-s2ftc/package/submission.py (build: debate7/build_s2ftc.py).
Mirror tunings (property 'tuning' on a non-'center*' component whose box holds [-90, 90] deg) are
optimised in w with t = CHART_D0 * sinh(w), wrapped into [-90, 90] deg around the nearest 180-deg
resonance multiple; every other parameter stays in the Objective's z = logit((x - lb) / span).
Internal coordinates are called y. The numpy functions are line-for-line S2fTC; the jnp functions
repeat the same float operations inside the fused kernel.

index="s2ftc" is S2fTC's set, which also contains the balanced-homodyne beamsplitter tuning
('boundaryNNbhbs'). That tuning is NOT 180/360-deg periodic (topology 1491006541, S2fTX CPU endpoint:
+180 deg on boundary20bhbs changes the loss by +0.114, +360 by +0.015; real mirrors change by <= 7e-8),
so S2fTC's wrap moves that coordinate to a different design. index="mirrors" keeps only components whose
name starts with 'm' (the mirrors), which are periodic to roundoff.
"""
from __future__ import annotations

import jax.numpy as jnp
import numpy as np

import s2ft_base as B
from s2ft_base import LOGIT_CLIP, adam_direction, audition_lr, bounded_to_z, cut_alive, logit_clip, property_token, sanitize_grad

CHART_INDEX = ("s2ftc", "mirrors")
CHART_D0 = 1e-10  # deg; resolution scale of the mirror-tuning chart
MIRROR_PERIOD = 180.0  # deg; mirror tunings are exactly periodic in this


def mirror_tuning_index(keys) -> np.ndarray:
    """Indices of mirror tunings: property 'tuning' on a component that is not a beamsplitter ('center*')."""
    return np.array([i for i, k in enumerate(keys) if property_token(k) == "tuning"
                     and not k.split("|", 1)[0].strip("'").startswith("center")], dtype=int)


def chart_from_x(x):
    """Bounded mirror tuning (deg) -> chart coordinate w (wrapped to the nearest resonance multiple)."""
    t = np.asarray(x, dtype=np.float64)
    return np.arcsinh((t - MIRROR_PERIOD * np.round(t / MIRROR_PERIOD)) / CHART_D0)


def chart_to_x(w):
    """Chart coordinate w -> mirror tuning in [-90, 90] deg."""
    return CHART_D0 * np.sinh(np.asarray(w, dtype=np.float64))


class Chart:
    """Coordinate maps for one problem. ``Chart.off(n)`` (no chart indices) makes every map the identity."""

    def __init__(self, keys, lb, ub, enabled: bool = True, index: str = "s2ftc"):
        if index not in CHART_INDEX:
            raise ValueError(f"chart index {index!r} not in {CHART_INDEX}")
        self.lb, self.ub = np.asarray(lb, dtype=np.float64), np.asarray(ub, dtype=np.float64)
        ci = mirror_tuning_index(keys) if enabled else np.zeros(0, dtype=int)
        if index == "mirrors":
            ci = np.array([i for i in ci if keys[i].split("|", 1)[0].strip("'").startswith("m")], dtype=int)
        self.ci = ci[(self.lb[ci] <= -0.5 * MIRROR_PERIOD) & (self.ub[ci] >= 0.5 * MIRROR_PERIOD)]
        self.c_lb, self.c_span = self.lb[self.ci], self.ub[self.ci] - self.lb[self.ci]

    def __len__(self):
        return len(self.ci)

    # -- host (S2fTC methods) -----------------------------------------------
    def to_z(self, y):
        """Internal coordinates (w for mirror tunings, z otherwise) -> Objective z."""
        z = np.array(y, dtype=np.float64)
        if len(self.ci):
            z[..., self.ci] = logit_clip((chart_to_x(z[..., self.ci]) - self.c_lb) / self.c_span)
        return z

    def from_x(self, x):
        """Bounded parameters -> internal coordinates."""
        y = bounded_to_z(x, self.lb, self.ub)
        if len(self.ci):
            y[..., self.ci] = chart_from_x(np.asarray(x, dtype=np.float64)[..., self.ci])
        return y

    def from_z(self, z):
        """Objective z -> internal coordinates: non-chart entries are copied exactly (no logit clip),
        chart entries go z -> bounded tuning -> w."""
        y = np.array(z, dtype=np.float64)
        if len(self.ci):
            y[..., self.ci] = chart_from_x(self.c_lb + self.c_span * B.sigmoid(y[..., self.ci]))
        return y

    def wrap(self, y):
        """Re-anchor mirror tunings that left [-90, 90] deg at the equivalent resonance multiple (in place)."""
        if len(self.ci):
            w = y[..., self.ci]
            out = np.abs(chart_to_x(w)) > 0.5 * MIRROR_PERIOD
            if out.any():
                y[..., self.ci] = np.where(out, chart_from_x(chart_to_x(w)), w)
        return y

    def grad(self, y, gz):
        """dL/dz -> dL/dy by the chain rule w -> x -> z for mirror tunings."""
        g = np.array(gz, dtype=np.float64)
        if len(self.ci):
            w = np.asarray(y, dtype=np.float64)[..., self.ci]
            u = (chart_to_x(w) - self.c_lb) / self.c_span
            g[..., self.ci] = g[..., self.ci] * CHART_D0 * np.cosh(w) / (self.c_span * u * (1.0 - u))
        return g

    # -- device (same float ops, for the fused kernel; rows x n arrays) -------
    def jnp_to_z(self, y):
        w = y[:, self.ci]
        u = jnp.clip((CHART_D0 * jnp.sinh(w) - self.c_lb) / self.c_span, LOGIT_CLIP, 1.0 - LOGIT_CLIP)
        return y.at[:, self.ci].set(jnp.log(u / (1.0 - u)))

    def jnp_grad(self, y, gz):
        w = y[:, self.ci]
        u = (CHART_D0 * jnp.sinh(w) - self.c_lb) / self.c_span
        return gz.at[:, self.ci].set(gz[:, self.ci] * CHART_D0 * jnp.cosh(w) / (self.c_span * u * (1.0 - u)))

    def jnp_wrap(self, y):
        w = y[:, self.ci]
        t = CHART_D0 * jnp.sinh(w)
        back = jnp.arcsinh((t - MIRROR_PERIOD * jnp.round(t / MIRROR_PERIOD)) / CHART_D0)
        return y.at[:, self.ci].set(jnp.where(jnp.abs(t) > 0.5 * MIRROR_PERIOD, back, w))


def run_audition_w(z0, n_natives: int, grad_eval, should_stop, rungs, wrap) -> dict:
    """s2ft_base.run_audition with S2fTC's wrap after each update (S2fTC run_audition(..., wrap))."""
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    alive = np.ones(len(z), dtype=bool)
    total, s, completed, sizes = sum(steps for _, steps in rungs), 0, 0, []
    for r, (target, steps) in enumerate(rungs):
        if r > 0:
            alive = cut_alive(alive, best, n_natives, target)
        sizes.append(int(alive.sum()))
        ran = 0
        for _ in range(steps):
            if should_stop():
                break
            idx = np.flatnonzero(alive)
            merits, grads = grad_eval(z[idx])
            better = merits < best[idx]
            best[idx[better]] = merits[better]
            best_z[idx[better]] = z[idx[better]]
            s += 1
            m[idx], v[idx], step = adam_direction(m[idx], v[idx], sanitize_grad(grads), s)
            z[idx] -= audition_lr(s, total) * step
            wrap(z)
            ran += 1
        if ran < steps:
            break
        completed += 1
    return dict(best=best, best_z=best_z, alive=alive, completed=completed, steps=s, sizes=sizes)
