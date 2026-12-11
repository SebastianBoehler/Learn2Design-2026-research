"""Exact first and second derivatives of the sensitivity loss and the port powers in chart coordinates.

The VALLEY-inspired runner sees one scalar: sensitivity loss plus the squashed power penalty. The
evaluator also returns every port power, and JAX differentiates the fast core twice (a
Hessian-vector product costs about two gradient queries). This oracle exposes, at a chart point y:

  s(y)        sensitivity loss                         g = grad s
  c_k(y)      log(P_k / limit_k) for every port        feasible iff all c_k <= 0
  J           Jacobian of the K largest c_k
  H           Hessian of s + sum_k lam_k c_k           (the Lagrangian of  min s  s.t.  c <= 0)

It calls the problem's raw function, so nothing is logged or clocked: offline analysis only.
"""
from __future__ import annotations

import jax
import jax.numpy as jnp
import numpy as np

from lab.valley.chart import Chart
from lab.valley.evaluator import make_objective

TOP = 32  # ports carried with derivatives; fixed so that JAX compiles once


class Oracle:
    def __init__(self, topology_seed, core="difo", gamma=np.sqrt(2.), hvp_chunk=16):
        self.obj, self.identity = make_objective(topology_seed, core, 50, None, None, 1.)
        self.chart = Chart(self.obj.optimization_pairs, self.obj.bounds, gamma)
        raw = self.obj._problem.objective_function_aux
        limits = self.obj.power_thresholds
        chart = self.chart

        def fields(y):
            _, aux = raw(chart.forward(y))
            p = aux["power_values"]
            ratio = jnp.concatenate([p["hard"].reshape(-1) / limits["hard"],
                                     p["detector"].reshape(-1) / limits["detector"],
                                     p["soft"].reshape(-1) / limits["soft"]])
            return aux["sensitivity_loss"], ratio, aux["is_feasible"]

        def top_logs(y, index):
            return jnp.log(fields(y)[1][index])

        def lagrangian(y, index, lam):
            s, ratio, _ = fields(y)
            return s + lam @ jnp.log(ratio[index])

        def hvps(y, index, lam, vectors):
            grad = lambda z: jax.grad(lagrangian)(z, index, lam)
            return jax.vmap(lambda v: jax.jvp(grad, (y,), (v,))[1])(vectors)

        self._values = jax.jit(jax.vmap(fields))
        self._grad = jax.jit(jax.grad(lambda y: fields(y)[0]))
        self._jac = jax.jit(jax.jacrev(top_logs))
        self._hvps = jax.jit(hvps)
        self.hvp_chunk = hvp_chunk
        self.calls = dict(values=0, gradients=0, jacobian_rows=0, hvps=0)

    @property
    def dimension(self):
        return len(self.obj.bounds[0])

    def to_chart(self, bounded):
        return self.chart.inverse(np.asarray(bounded, dtype=np.float64))

    def to_bounded(self, y):
        return np.asarray(self.chart.forward(jnp.asarray(y)))

    def values(self, ys):
        """Sensitivity loss, power ratios P/limit (n, ports) and the hard feasibility flag for a batch."""
        ys = np.atleast_2d(ys)
        s, ratio, feasible = self._values(jnp.asarray(ys))
        self.calls["values"] += len(ys)
        return np.asarray(s), np.asarray(ratio), np.asarray(feasible)

    def gradient(self, y):
        self.calls["gradients"] += 1
        return np.asarray(self._grad(jnp.asarray(y)))

    def top_ports(self, ratio):
        return np.argsort(-ratio)[:TOP]

    def jacobian(self, y, index):
        """Rows: d log(P_k / limit_k) / dy for the ports in index (length TOP)."""
        self.calls["jacobian_rows"] += len(index)
        return np.asarray(self._jac(jnp.asarray(y), jnp.asarray(index)))

    def hessian(self, y, index=None, lam=None):
        """Hessian of s + lam . c[index]; the plain sensitivity Hessian without multipliers."""
        d = len(y)
        index = np.zeros(TOP, dtype=int) if index is None else np.asarray(index)
        lam = np.zeros(TOP) if lam is None else np.asarray(lam, dtype=np.float64)
        basis = np.eye(d)
        rows = []
        for start in range(0, d, self.hvp_chunk):
            block = basis[start:start + self.hvp_chunk]
            if len(block) < self.hvp_chunk:  # pad the last block: one compiled shape
                block = np.vstack([block, np.zeros((self.hvp_chunk - len(block), d))])
            rows.append(np.asarray(self._hvps(jnp.asarray(y), jnp.asarray(index), jnp.asarray(lam), jnp.asarray(block))))
        self.calls["hvps"] += d
        H = np.vstack(rows)[:d]
        return .5 * (H + H.T)
