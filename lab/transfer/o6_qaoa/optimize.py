"""Batched Adam (angle wrap), successive halving and budget accounting for O6.

Budget unit: one candidate evaluation (a value, or a value+gradient, of one angle vector at
the target depth). Evaluations at a lower depth q (INTERP ladder) cost q/p units, the ratio
of simulation work. Adam runs in jitted `lax.scan` chunks; the tracker replays per-step
losses, so evaluation counts and best angles are exact. Same structure as O3/O4.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from functools import lru_cache

import jax
import jax.numpy as jnp
import numpy as np

from .qaoa import kernels, random_angles, wrap_jax

CHUNK = 50
CURVE_STEP = 0.002   # curve point at every >= 0.2 % relative fall of the best loss


@dataclass
class Tracker:
    budget: float
    evals: float = 0.0
    best_loss: float = np.inf
    best_x: np.ndarray | None = None
    curve: list = field(default_factory=list)   # (time_s, evals, best_loss)
    t0: float = field(default_factory=time.perf_counter)

    def observe(self, losses: np.ndarray, best_x: np.ndarray | None, weight: float = 1.0) -> None:
        """losses: [steps, batch] in evaluation order; best_x: the batch's best-so-far point (target depth only:
        lower-depth evaluations pass best_x=None and only count cost)."""
        losses = np.atleast_2d(losses)
        now = time.perf_counter() - self.t0
        improved = False
        for row in losses:
            self.evals += weight * len(row)
            if best_x is None:
                continue
            low = float(np.min(row))
            if not low < self.best_loss:
                continue
            self.best_loss, improved = low, True
            last = self.curve[-1][2] if self.curve else np.inf
            if low <= (1.0 - CURVE_STEP) * last:
                self.curve.append((now, round(self.evals, 3), low))
        if improved:
            self.best_x = np.array(best_x)

    def finish(self) -> float:
        wall = time.perf_counter() - self.t0
        if self.curve and self.curve[-1][2] > self.best_loss:
            self.curve.append((wall, round(self.evals, 3), self.best_loss))
        return wall

    @property
    def remaining(self) -> float:
        return self.budget - self.evals


def first_hit(curve, threshold: float) -> dict | None:
    for row in curve:
        t, e, loss = (row["time_s"], row["evals"], row["best_loss"]) if isinstance(row, dict) else row
        if loss <= threshold:
            return {"time_s": t, "evals": e}
    return None


@lru_cache(maxsize=None)
def _adam_scan(n: int, p: int, length: int):
    _, vg = kernels(n, p)
    b1, b2, eps = 0.9, 0.999, 1e-8

    def body(carry, _):
        x, m, v, t, best_l, best_x, lr, c, cmax = carry
        loss, g = vg(x, c, cmax)
        g = jnp.where(jnp.isfinite(g), g, 0.0)
        loss = jnp.where(jnp.isfinite(loss), loss, jnp.inf)
        better = loss < best_l
        best_l = jnp.where(better, loss, best_l)
        best_x = jnp.where(better[:, None], x, best_x)
        t = t + 1.0
        m = b1 * m + (1 - b1) * g
        v = b2 * v + (1 - b2) * g * g
        x = wrap_jax(x - lr * (m / (1 - b1**t)) / (jnp.sqrt(v / (1 - b2**t)) + eps), p)
        return (x, m, v, t, best_l, best_x, lr, c, cmax), loss

    @jax.jit
    def run(carry):
        return jax.lax.scan(body, carry, None, length=length)

    return run


class Engine:
    """Batched loss on one graph at depth p; `weight` = cost of one evaluation in budget units."""

    def __init__(self, inst: dict, p: int, lr: float = 0.01, weight: float = 1.0):
        self.n, self.p, self.lr, self.weight = inst["n"], p, lr, weight
        self.c = jnp.asarray(inst["cut"], dtype=jnp.float64)
        self.cmax = float(inst["maxcut"])
        self._value = kernels(self.n, p)[0]
        self._seen: set[tuple[int, int]] = set()
        self.compile_s = 0.0
        self.target_depth = weight == 1.0

    def value(self, x) -> np.ndarray:
        return np.asarray(self._value(jnp.asarray(x, dtype=jnp.float64), self.c, self.cmax))

    def _carry(self, x):
        inf = jnp.full(x.shape[0], jnp.inf)
        return (x, jnp.zeros_like(x), jnp.zeros_like(x), jnp.asarray(0.0), inf, x,
                jnp.asarray(self.lr), self.c, jnp.asarray(self.cmax))

    def _ensure_compiled(self, batch: int, tracker: Tracker, length: int = 0) -> None:
        """Compile an unseen (batch, scan length) outside the timed region; length 0 = value function."""
        if (batch, length) in self._seen:
            return
        t = time.perf_counter()
        x = jnp.asarray(random_angles(np.random.default_rng(0), batch, self.p))
        if length:
            jax.block_until_ready(_adam_scan(self.n, self.p, length)(self._carry(x)))
        else:
            jax.block_until_ready(self._value(x, self.c, self.cmax))
        dt = time.perf_counter() - t
        self._seen.add((batch, length))
        self.compile_s += dt
        tracker.t0 += dt

    def score(self, x: np.ndarray, tracker: Tracker) -> np.ndarray:
        self._ensure_compiled(len(x), tracker)
        losses = self.value(x)
        losses = np.where(np.isfinite(losses), losses, np.inf)
        bx = np.asarray(x[int(np.argmin(losses))]) if self.target_depth else None
        tracker.observe(losses[None], bx, self.weight)
        return losses

    def adam(self, x: np.ndarray, steps: int, tracker: Tracker):
        """Up to `steps` Adam steps on the batch (fewer if the budget ends); returns (x, last, per-chain best)."""
        batch = len(x)
        carry = self._carry(jnp.asarray(x, dtype=jnp.float64))
        done, last = 0, np.full(batch, np.inf)
        while done < steps:
            n = min(CHUNK, steps - done, int(tracker.remaining // (batch * self.weight)))
            if n <= 0:
                break
            length = CHUNK if n == CHUNK else 1
            self._ensure_compiled(batch, tracker, length)
            carry, losses = _adam_scan(self.n, self.p, length)(carry)
            losses = np.asarray(losses)
            best_l = np.asarray(carry[4])
            bx = np.asarray(carry[5])[int(np.argmin(best_l))] if self.target_depth else None
            tracker.observe(losses, bx, self.weight)
            last, done = losses[-1], done + length
        return np.asarray(carry[0]), last, np.asarray(carry[4]), np.asarray(carry[5])


def successive_halving(engine: Engine, pool: np.ndarray, tracker: Tracker, rounds: int,
                       steps0: int, keep: int) -> np.ndarray:
    """Audition: run all candidates, keep the better half (by best loss), double the steps."""
    x, steps = pool, steps0
    for _ in range(rounds):
        if len(x) <= keep or tracker.remaining < len(x):
            break
        x, _, best, _ = engine.adam(x, steps, tracker)
        x = x[np.argsort(best)[: max(keep, len(x) // 2)]]
        steps *= 2
    return x[:keep]
