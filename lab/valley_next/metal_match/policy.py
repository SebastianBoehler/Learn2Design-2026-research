"""A matched pool of 256 initial designs and a two-lane search after the cuts."""

from __future__ import annotations

import numpy as np

from lab.valley.lanes import Lane
from lab.valley.starts import orbit, transfer
from lab.valley.step import ValleyStep


def mixed(problem, seed, count):
    """High reflection with transmission-scaled tuning and a 20% light mass component."""
    rng = np.random.default_rng([seed, 0x5EED])
    masses = np.random.default_rng([seed, 0x5A55])
    lo, hi = problem.bounds
    u = rng.uniform(0.001, 0.999, (count, problem.n_params))
    x = lo + (hi - lo) * u
    for j, pair in enumerate(problem.optimization_pairs):
        if not isinstance(pair[0], str) or pair[1] == "length":
            # The stock problem groups some lengths across several paths.
            x[:, j] = 3600 + 399 * u[:, j]
            continue
        component, prop = pair
        if prop == "mass":
            heavy = 180 + 19 * u[:, j]
            x[:, j] = np.where(masses.random(count) < 0.2, 10 ** masses.uniform(-1.95, -0.5, count), heavy)
        elif prop == "db":
            x[:, j] = 9 + u[:, j]
        elif prop == "reflectivity" and component.startswith("m"):
            x[:, j] = 1 - 10 ** (-1 - 3 * u[:, j])
            k = problem.optimization_pairs.index([component, "tuning"])
            x[:, k] = 4 * (u[:, k] - 0.5) * (1 - x[:, j]) * 180 / (8 * np.pi)
    return x


def generate(problem, seed, bank):
    """Share the first 64 starts across methods. Keep the donor-free arm independent of the bank."""
    shared = mixed(problem, seed, 64)
    if bank is None:
        extra = int(np.random.default_rng([seed, 0xF123]).integers(2**62))
        return np.vstack([shared, mixed(problem, extra, 192)])

    orbits = {orbit(entry["topology"]) for entry in bank}
    if len(bank) != 48 or len(orbits) != 48 or orbit(problem.topology_string) in orbits:
        raise ValueError("Expected 48 distinct donor orbits excluding the target")
    rotations = [
        transfer(entry["kv"], problem.optimization_pairs, problem.bounds, turns=k) for entry in bank for k in range(4)
    ]
    return np.vstack([shared, np.stack(rotations)])


def screen(loss, hybrid):
    """Advance eight lanes by initial penalized loss, reserving two fresh lanes in the hybrid."""
    if loss.shape != (256,) or not np.isfinite(loss).all():
        raise ValueError("Expected 256 finite screening losses")
    order = np.argsort(loss, kind="stable")
    if hybrid:
        return np.r_[order[order < 64][:2], order[order >= 64][:6]]
    return order[:8]


def lane(y, number, stream):
    seed = np.random.default_rng(stream).integers(2**62)
    return Lane(number, y.copy(), ValleyStep(len(y), "fresh"), np.random.default_rng(seed), 3e-8)


def branch(parent, seed, index):
    """Restart from the best feasible chart point. The parent keeps its own optimizer state."""
    order = np.argsort(abs(parent.step.eigenvalues))
    basis = parent.step.vectors[:, order[: len(parent.y) // 2]]
    direction = -basis @ (basis.T @ parent.best.gradient)
    norm = np.linalg.norm(direction)
    if not np.isfinite(norm) or norm == 0:
        raise ValueError("Undefined projected downhill direction")
    return lane(parent.best_y + 10 * (direction / norm), 256 + index, [seed, 0xB4A7, index])
