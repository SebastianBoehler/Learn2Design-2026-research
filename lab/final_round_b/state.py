"""Portable complete state; paused rows are never reset or overwritten."""
from dataclasses import dataclass

import jax
import numpy as np

from .kernel import advance


@dataclass
class State:
    x: np.ndarray
    m: np.ndarray
    v: np.ndarray
    count: np.ndarray
    keys: np.ndarray
    best_x: np.ndarray
    best_loss: np.ndarray
    active_seconds: np.ndarray

    @classmethod
    def create(cls, x, seed):
        x = np.asarray(x, dtype=np.float64).copy()
        if x.ndim != 2 or x.shape[0] != 32 or not np.isfinite(x).all():
            raise ValueError('B requires32 finite initial states')
        key = jax.random.PRNGKey(seed)
        keys = np.asarray(jax.vmap(lambda i: jax.random.fold_in(key, i))(np.arange(32))).copy()
        return cls(x, np.zeros_like(x), np.zeros_like(x), np.zeros(32, np.int64),
                   keys, x.copy(), np.full(32, np.inf), np.zeros(32))

    def arrays(self):
        return {name: np.asarray(getattr(self, name)).copy() for name in self.__dataclass_fields__}

    def observe(self, ids, loss, feasible, points):
        ids = np.asarray(ids, dtype=np.int64)
        loss, feasible = np.asarray(loss), np.asarray(feasible, dtype=bool)
        if loss.shape != ids.shape or feasible.shape != ids.shape:
            raise ValueError('B observations differ from chain IDs')
        improved = feasible & np.isfinite(loss) & (loss < self.best_loss[ids])
        chosen = ids[improved]
        self.best_loss[chosen] = loss[improved]
        self.best_x[chosen] = np.asarray(points)[improved]

    def update(self, ids, gradient, lr, sigma, config):
        ids = np.asarray(ids, dtype=np.int64)
        gradient = np.asarray(gradient)
        if (ids.ndim != 1 or len(np.unique(ids)) != len(ids) or np.any(ids < 0)
                or np.any(ids >= 32) or gradient.shape != (len(ids), self.x.shape[1])):
            raise ValueError('B update IDs or gradient shape differ')
        result = advance(self.x[ids], self.m[ids], self.v[ids], self.count[ids],
                         self.keys[ids], gradient, lr, sigma, *config)
        values = [np.asarray(value) for value in result]
        if not all(np.isfinite(value).all() for value in values[:3]):
            raise FloatingPointError('B update produced nonfinite state')
        names = ('x', 'm', 'v', 'count', 'keys')
        if any(value.shape != getattr(self, name)[ids].shape
               for name, value in zip(names, values, strict=True)):
            raise ValueError('B update result shapes differ')
        if not np.array_equal(values[3], self.count[ids] + 1):
            raise ValueError('B update count transition differs')
        for name, value in zip(('x', 'm', 'v', 'count', 'keys'), values, strict=True):
            getattr(self, name)[ids] = value
