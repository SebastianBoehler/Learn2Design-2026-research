"""Run an unchanged optimizer for only part of the scored clock and record its chains.

PhaseObjective forwards everything to the real Objective (all evaluations are
logged and scored there) but reports the budget as exhausted after `seconds`, and
maps its progress fraction onto that shorter phase so schedules complete.
"""
from __future__ import annotations

import numpy as np


def merits(loss, aux):
    loss = np.asarray(loss, float)
    feasible = np.asarray(aux['is_feasible'], bool)
    penalty = np.asarray(aux['penalty'], float)
    m = np.where(feasible, loss, 1e3 + penalty)
    return np.where(np.isfinite(m), m, np.inf), feasible & np.isfinite(loss)


class ChainRecorder:
    """Per-chain best states from gradient calls issued in fixed chain order."""

    def __init__(self, chains=16):
        self.chains, self.calls = chains, 0
        self.best_merit = np.full(chains, np.inf)
        self.best_z = [None] * chains

    def record(self, X, loss, aux):
        X = np.asarray(X, float)
        m, _ = merits(loss, aux)
        offset = (self.calls * len(X)) % self.chains
        self.calls += 1
        for i in range(len(X)):
            c = (offset + i) % self.chains
            if m[i] < self.best_merit[c]:
                self.best_merit[c], self.best_z[c] = float(m[i]), X[i].copy()

    def parents(self, count):
        order = [c for c in np.argsort(self.best_merit) if self.best_z[c] is not None]
        return [self.best_z[c] for c in order[:count]], [float(self.best_merit[c]) for c in order[:count]]


class PhaseObjective:
    def __init__(self, real, seconds, recorder):
        object.__setattr__(self, '_real', real)
        object.__setattr__(self, '_seconds', float(seconds))
        object.__setattr__(self, '_recorder', recorder)
        object.__setattr__(self, '_started', False)

    def start_logging(self):
        object.__setattr__(self, '_started', True)
        return self._real.start_logging()

    @property
    def budget_exceeded(self):
        if self._real.budget_exceeded:
            return True
        return self._started and self._real.time_elapsed >= self._seconds

    @property
    def budget_progress_fraction(self):
        if not self._started:
            return 0.0
        return min(1.0, self._real.time_elapsed / self._seconds)

    @property
    def max_time(self):
        return self._seconds

    def vmap_value_and_grad_aux(self, X):
        loss, grad, aux = self._real.vmap_value_and_grad_aux(X)
        self._recorder.record(X, loss, aux)
        return loss, grad, aux

    def __getattr__(self, name):
        return getattr(self._real, name)

    def __setattr__(self, name, value):
        setattr(self._real, name, value)
