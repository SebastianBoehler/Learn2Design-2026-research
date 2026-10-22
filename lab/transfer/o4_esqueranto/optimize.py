"""Batched Adam (box clip / phase wrap), successive halving and budget accounting.

Budget unit: one candidate evaluation (a value, or a value+gradient, of one parameter
vector). Every arm spends the same number of evaluations. Adam runs in jitted
`lax.scan` chunks of CHUNK steps; the tracker replays the per-step losses, so
evaluation counts and best parameters are exact while curve times carry the
chunk-end clock (same for every arm). Same structure as the O3 testbed.

The lock threshold is per instance (relative to the best known loss), so the tracker
stores a dense curve: a point whenever the best loss falls by >= CURVE_STEP relative,
and time/evaluations to any threshold are read from it afterwards (`first_hit`).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from functools import lru_cache

import jax
import jax.numpy as jnp
import numpy as np

from .objective import Template, compiled

CHUNK = 50
CURVE_STEP = 0.01


@dataclass
class Tracker:
    budget: int
    evals: int = 0
    best_loss: float = np.inf
    best_x: np.ndarray | None = None
    curve: list = field(default_factory=list)   # (time_s, evals, best_loss)
    t0: float = field(default_factory=time.perf_counter)

    def observe(self, losses: np.ndarray, best_x: np.ndarray) -> None:
        """losses: [steps, batch] in evaluation order; best_x: the batch's best-so-far point."""
        losses = np.atleast_2d(losses)
        now = time.perf_counter() - self.t0
        improved = False
        for row in losses:
            self.evals += len(row)
            low = float(np.min(row))
            if not low < self.best_loss:
                continue
            self.best_loss, improved = low, True
            last = self.curve[-1][2] if self.curve else np.inf
            if low <= (1.0 - CURVE_STEP) * last:
                self.curve.append((now, self.evals, low))
        if improved:
            self.best_x = np.array(best_x)

    def finish(self) -> float:
        wall = time.perf_counter() - self.t0
        if self.curve and self.curve[-1][2] > self.best_loss:
            self.curve.append((wall, self.evals, self.best_loss))
        return wall

    @property
    def remaining(self) -> int:
        return self.budget - self.evals


def first_hit(curve, threshold: float) -> dict | None:
    """First curve point with best loss <= threshold (curve rows: dicts or tuples)."""
    for row in curve:
        t, e, loss = (row["time_s"], row["evals"], row["best_loss"]) if isinstance(row, dict) else row
        if loss <= threshold:
            return {"time_s": t, "evals": e}
    return None


@lru_cache(maxsize=None)
def _adam_scan(tpl: Template, pattern: tuple[int, ...], length: int):
    _, vg = compiled(tpl, pattern)
    b1, b2, eps = 0.9, 0.999, 1e-8

    def body(carry, _):
        x, m, v, t, best_l, best_x, lr, target = carry
        (loss, _aux), g = vg(x, target)
        g = jnp.where(jnp.isfinite(g), g, 0.0)
        loss = jnp.where(jnp.isfinite(loss), loss, jnp.inf)
        better = loss < best_l
        best_l = jnp.where(better, loss, best_l)
        best_x = jnp.where(better[:, None], x, best_x)
        t = t + 1.0
        m = b1 * m + (1 - b1) * g
        v = b2 * v + (1 - b2) * g * g
        step = lr[:, None] if lr.ndim == 1 else lr  # per-chain step sizes (depth stages) or one scalar
        x = tpl.project(x - step * (m / (1 - b1**t)) / (jnp.sqrt(v / (1 - b2**t)) + eps))
        return (x, m, v, t, best_l, best_x, lr, target), loss

    @jax.jit
    def run(carry):
        return jax.lax.scan(body, carry, None, length=length)

    return run


class Engine:
    """Batched loss for one (template, herald pattern, target); compiled once per batch shape."""

    def __init__(self, tpl: Template, pattern: tuple[int, ...], target, lr: float = 0.03):
        self.tpl, self.pattern, self.lr = tpl, tuple(pattern), lr
        self.target = jnp.asarray(target, dtype=jnp.complex128)
        self._value = compiled(tpl, self.pattern)[0]
        self._seen: set[tuple[int, int]] = set()
        self.compile_s = 0.0

    def value(self, x):
        loss, (fid, prob) = self._value(jnp.asarray(x), self.target)
        return np.asarray(loss), np.asarray(fid), np.asarray(prob)

    def _carry(self, x):
        inf = jnp.full(x.shape[0], jnp.inf)
        return (x, jnp.zeros_like(x), jnp.zeros_like(x), jnp.asarray(0.0), inf, x,
                jnp.asarray(self.lr), self.target)

    def _ensure_compiled(self, batch: int, tracker: Tracker, length: int = 0) -> None:
        """Compile an unseen (batch, scan length) outside the timed region (shifts the tracker
        clock); length 0 = the value function. Compiled lazily: a run without a tail never
        compiles the length-1 scan."""
        if (batch, length) in self._seen:
            return
        t = time.perf_counter()
        x = jnp.asarray(self.tpl.random(np.random.default_rng(0), batch))
        if length:
            jax.block_until_ready(_adam_scan(self.tpl, self.pattern, length)(self._carry(x)))
        else:
            jax.block_until_ready(self._value(x, self.target))
        dt = time.perf_counter() - t
        self._seen.add((batch, length))
        self.compile_s += dt
        tracker.t0 += dt

    def score(self, x: np.ndarray, tracker: Tracker) -> np.ndarray:
        self._ensure_compiled(len(x), tracker)
        losses = self.value(x)[0]
        losses = np.where(np.isfinite(losses), losses, np.inf)
        tracker.observe(losses[None], np.asarray(self.tpl.project(x[int(np.argmin(losses))])))
        return losses

    def adam_carry(self, carry, steps: int, tracker: Tracker, lr_rows=None):
        """Continue Adam from a full carry (moments kept) for up to `steps` steps; lr_rows(frac) -> per-chain step
        sizes, set before every chunk. Returns (carry, per-chain best loss). Used by the depth stages."""
        batch = carry[0].shape[0]
        done = 0
        while done < steps:
            n = min(CHUNK, steps - done, tracker.remaining // batch)
            if n <= 0:
                break
            length = CHUNK if n == CHUNK else 1
            if lr_rows is not None:
                carry = carry[:6] + (jnp.asarray(lr_rows(tracker.evals / tracker.budget)),) + carry[7:]
            self._ensure_compiled(batch, tracker, length)
            carry, losses = _adam_scan(self.tpl, self.pattern, length)(carry)
            tracker.observe(np.asarray(losses), np.asarray(carry[5])[int(np.argmin(np.asarray(carry[4])))])
            done += length
        return carry, np.asarray(carry[4])

    def adam(self, x: np.ndarray, steps: int, tracker: Tracker, stop_at: float | None = None):
        """Up to `steps` Adam steps on the batch (fewer if the budget ends); returns (x, last losses)."""
        batch = len(x)
        carry = self._carry(jnp.asarray(x, dtype=jnp.float64))
        done, last = 0, np.full(batch, np.inf)
        while done < steps:
            n = min(CHUNK, steps - done, tracker.remaining // batch)
            if n <= 0:
                break
            length = CHUNK if n == CHUNK else 1
            self._ensure_compiled(batch, tracker, length)
            carry, losses = _adam_scan(self.tpl, self.pattern, length)(carry)
            losses = np.asarray(losses)
            best_l = np.asarray(carry[4])
            tracker.observe(losses, np.asarray(carry[5])[int(np.argmin(best_l))])
            last, done = losses[-1], done + length
            if stop_at is not None and tracker.best_loss <= stop_at:
                break
        return np.asarray(carry[0]), last, np.asarray(carry[4])


def successive_halving(engine: Engine, pool: np.ndarray, tracker: Tracker, rounds: int,
                       steps0: int, keep: int, stop_at: float | None = None) -> np.ndarray:
    """Audition: run all candidates, keep the better half (by best loss), double the steps."""
    x, steps = pool, steps0
    for _ in range(rounds):
        if len(x) <= keep or tracker.remaining < len(x):
            break
        x, _, best = engine.adam(x, steps, tracker, stop_at)
        x = x[np.argsort(best)[: max(keep, len(x) // 2)]]
        steps *= 2
        if stop_at is not None and tracker.best_loss <= stop_at:
            break
    return x[:keep]


def shuffle_same_type(tpl: Template, x: np.ndarray, rng) -> np.ndarray:
    """Permute a donor's values among keys of the same type (r*, sph*, t*, p*, amp*, aph*)."""
    out = np.array(x, copy=True)
    groups: dict[str, list[int]] = {}
    for i, n in enumerate(tpl.names):
        groups.setdefault(tpl.group_of(n), []).append(i)
    for idx in groups.values():
        idx = np.array(idx)
        out[idx] = out[idx[rng.permutation(len(idx))]]
    return out
