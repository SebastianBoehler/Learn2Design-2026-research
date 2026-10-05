"""Restrict a public Objective to two physical coordinates without bypassing it."""
import hashlib

import jax.numpy as jnp
import numpy as np


class SliceObjective:
    """All evaluations use the wrapped, logged, bounded competition Objective."""

    def __init__(self, objective, fixed, indices):
        self.objective = objective
        self.fixed = jnp.asarray(fixed)
        self.indices = jnp.asarray(indices)
        if len(indices) != 2 or len(set(indices)) != 2:
            raise ValueError('slice needs two distinct coordinates')
        if self.fixed.shape != (objective.n_params,):
            raise ValueError('fixed design shape differs from Objective')
        self.bounds = objective.bounds[:, self.indices]
        self.n_params = 2
        self.optimization_pairs = [objective.optimization_pairs[i] for i in indices]
        self.unbounded = False
        self.mapping = lambda z: 1 / (1 + jnp.exp(-z))
        self.inverse = lambda u: jnp.log(u / (1 - u))

    def __getattr__(self, name):
        return getattr(self.objective, name)

    def warmup_vmap_value_aux(self, batch_size):
        if batch_size > 8:
            raise MemoryError('local preview admits at most eight full UIFO designs per batch')
        return self.objective.warmup_vmap_value_aux(batch_size=batch_size)

    def warmup_vmap_value_and_grad_aux(self, batch_size):
        if batch_size > 8:
            raise MemoryError('local preview admits at most eight full UIFO designs per batch')
        return self.objective.warmup_vmap_value_and_grad_aux(batch_size=batch_size)

    @property
    def problem_spec(self):
        spec = self.objective.problem_spec
        spec['visualization_slice'] = dict(indices=self.indices.tolist(),
            fixed_sha256=hashlib.sha256(np.asarray(self.fixed).tobytes()).hexdigest(),
            scope='two free physical coordinates; other coordinates fixed')
        return spec

    def set_space_mode(self, unbounded, unit_mapping=None, inverse_unit_mapping=None):
        self.objective.set_space_mode(False)
        if (unit_mapping is None) != (inverse_unit_mapping is None):
            raise ValueError('coordinate mapping needs its inverse')
        self.unbounded = unbounded
        if unit_mapping is not None:
            self.mapping, self.inverse = unit_mapping, inverse_unit_mapping

    def physical(self, params):
        p = jnp.asarray(params)
        if self.unbounded:
            return self.bounds[0] + (self.bounds[1]-self.bounds[0])*self.mapping(p)
        return p

    def full(self, params):
        physical = self.physical(params)
        if physical.ndim == 1:
            return self.fixed.at[self.indices].set(physical)
        full = jnp.broadcast_to(self.fixed, (len(physical), len(self.fixed)))
        return full.at[:, self.indices].set(physical)

    def _gradient(self, params, gradient):
        gradient = gradient[..., self.indices]
        if self.unbounded:
            # Both frozen policies use the sigmoid forward map.
            s = self.mapping(jnp.asarray(params))
            gradient *= (self.bounds[1]-self.bounds[0])*s*(1-s)
        return gradient

    def value_aux(self, params):
        return self.objective.value_aux(self.full(params))

    def value_and_grad_aux(self, params):
        value, gradient, aux = self.objective.value_and_grad_aux(self.full(params))
        return value, self._gradient(params, gradient), aux

    def vmap_value_aux(self, params):
        return self.objective.vmap_value_aux(self.full(params))

    def vmap_value_and_grad_aux(self, params):
        value, gradient, aux = self.objective.vmap_value_and_grad_aux(self.full(params))
        return value, self._gradient(params, gradient), aux

    def random_params_unbounded(self, n_samples=1, rng_key=None):
        bounded = self.objective.random_params_bounded(n_samples=n_samples, rng_key=rng_key)
        selected = bounded[..., self.indices]
        u = (selected-self.bounds[0])/(self.bounds[1]-self.bounds[0])
        return self.inverse(jnp.clip(u, 1e-12, 1-1e-12))

    def random_params_bounded(self, n_samples=1, rng_key=None):
        return self.objective.random_params_bounded(n_samples=n_samples, rng_key=rng_key)[..., self.indices]

    def random_params(self, n_samples=1, rng_key=None):
        method = self.random_params_unbounded if self.unbounded else self.random_params_bounded
        return method(n_samples=n_samples, rng_key=rng_key)
