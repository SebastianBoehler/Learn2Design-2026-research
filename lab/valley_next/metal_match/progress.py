"""Donor-free allocation experiment. Compare two continuations from a shared prefix."""

from collections import defaultdict, deque
from time import perf_counter

import numpy as np

from lab.valley_next.metal_match.benchmark import Search
from lab.valley_next.metal_match.policy import lane


def panel_starts(problem, seed):
    """Two starts each with narrow tuning, scaled tuning, mixed masses or rerouted mirrors."""
    lo, hi = problem.bounds
    u = np.random.default_rng(seed).uniform(0.001, 0.999, (8, problem.n_params))
    x = lo + (hi - lo) * u
    pairs = problem.optimization_pairs
    for j, pair in enumerate(pairs):
        component, prop = pair[:2]
        if hi[j] == 4000:
            x[:, j] = 3600 + 399 * u[:, j]
        elif prop == "mass":
            x[:, j] = 180 + 19 * u[:, j]
        elif prop == "reflectivity" and component.startswith("m"):
            x[:, j] = 1 - 10 ** (-1 - 3 * u[:, j])
        elif prop == "db":
            x[:, j] = 9 + u[:, j]

    # Scale the tuning before flipping reflectivities in the routing arm.
    for j, pair in enumerate(pairs):
        component, prop = pair[:2]
        if prop == "tuning" and component.startswith("m"):
            k = pairs.index([component, "reflectivity"])
            x[:, j] = 4 * (u[:, j] - 0.5)
            x[::4, j] *= 0.0025
            for arm in (1, 2, 3):
                x[arm::4, j] *= (1 - x[arm::4, k]) * 180 / (8 * np.pi)

    rng = np.random.default_rng(seed)
    for j, pair in enumerate(pairs):
        component, prop = pair[:2]
        if prop == "mass":
            masses = np.where(rng.random(8) < 0.2, 10 ** rng.uniform(-1.95, -0.5, 8), x[:, j])
            x[2::4, j] = masses[2::4]
        elif prop == "reflectivity" and component.startswith("m") and len(component) == 4:
            flipped = np.where(rng.random(8) < 0.35, 1 - x[:, j], x[:, j])
            x[3::4, j] = flipped[3::4]
    return x


def progress_score(best_feasible, history):
    """Project one more 64-query drop. A stalled lane keeps its best observation."""
    if len(history) < 65:
        raise ValueError("Progress needs at least 65 observations")
    drop = max(0.0, history[-65] - history[-1])
    return min(best_feasible, history[-1] - drop)


class ProgressSearch(Search):
    """Run one eight-start panel. Keep paused lanes and their own optimizers intact."""

    def __init__(self, problem, solver, seed, budget):
        super().__init__(problem, solver, seed, budget)
        self.history = defaultdict(lambda: deque(maxlen=65))

    def evaluate(self, x, active=None, *, offset=0):
        value, admitted = super().evaluate(x, active, offset=offset)
        if admitted and active is not None:
            for path in active[0]:
                self.history[path.number].append(path.current.loss)
        return value, admitted

    def panel(self, starts, *, dynamic):
        if len(starts) != 8 or self.record.attempted:
            raise ValueError("Expected eight starts and a fresh search")
        self.start = perf_counter()
        paths = [lane(y, i, [self.seed, i]) for i, y in enumerate(self.chart.inverse(starts))]
        if not self.advance(paths, 128):
            return False
        if not dynamic:
            keep = sorted(paths, key=lambda p: (p.best_loss, p.number))[:2]
            return self.advance(keep, 384)

        def rank(path):
            return progress_score(path.best_loss, self.history[path.number]), path.number

        for _ in range(12):
            pair = sorted(paths, key=rank)[:2]
            self.record.events.append((perf_counter() - self.start, "progress", [p.number for p in pair]))
            if not self.advance(pair, 32):
                return False
        return True
