"""Batched projected Adam, successive-halving audition and budget accounting.

Budget unit: one candidate evaluation (a value, or a value+gradient, of one weight
vector). Every arm spends the same number of evaluations. Weights are projected
onto PyTheus' box [-1, 1] after each step. Adam runs in jitted `lax.scan` chunks of
CHUNK steps; the tracker then replays the per-step losses, so evaluation counts and
best weights are exact while curve times carry the chunk-end clock (an upper bound
by at most one chunk, identical for every arm).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from functools import lru_cache

import jax
import jax.numpy as jnp
import numpy as np

from .objective import Vocabulary, compiled

CHUNK = 50


THRESHOLDS = (0.99, 0.999, 0.9999)


@dataclass
class Tracker:
    """Exact evaluation count, best fidelity/weights and first hits of THRESHOLDS.

    The stored curve is thinned: a point is kept when the loss 1 - F falls by at least
    `curve_step` (relative) since the last kept point, at every threshold hit, and at the end.
    """

    budget: int
    threshold: float
    curve_step: float = 0.05
    evals: int = 0
    best_fidelity: float = -np.inf
    best_weights: np.ndarray | None = None
    curve: list = field(default_factory=list)
    hits: dict = field(default_factory=dict)
    t0: float = field(default_factory=time.perf_counter)

    def observe(self, losses: np.ndarray, best_weights: np.ndarray) -> None:
        """losses: [steps, batch] in evaluation order; best_weights: the batch's best-so-far weights."""
        losses = np.atleast_2d(losses)
        now = time.perf_counter() - self.t0
        improved = False
        for row in losses:
            self.evals += len(row)
            fid = 1.0 - float(np.min(row))
            if fid <= self.best_fidelity:
                continue
            self.best_fidelity, improved = fid, True
            new_hit = False
            for th in (*THRESHOLDS, self.threshold):
                if th not in self.hits and fid >= th:
                    self.hits[th] = {"time_s": now, "evals": self.evals}
                    new_hit = True
            last = 1.0 - self.curve[-1][2] if self.curve else np.inf
            if new_hit or 1.0 - fid <= (1.0 - self.curve_step) * last:
                self.curve.append((now, self.evals, fid))
        if improved:
            self.best_weights = np.array(best_weights)

    def finish(self) -> float:
        wall = time.perf_counter() - self.t0
        if self.curve and self.curve[-1][2] < self.best_fidelity:
            self.curve.append((wall, self.evals, self.best_fidelity))
        return wall

    @property
    def hit(self) -> dict | None:
        return self.hits.get(self.threshold)

    @property
    def remaining(self) -> int:
        return self.budget - self.evals


@lru_cache(maxsize=None)
def _adam_scan(vocab: Vocabulary, length: int):
    _, vg = compiled(vocab)
    b1, b2, eps = 0.9, 0.999, 1e-8

    def body(carry, _):
        w, m, v, t, best_l, best_w, lr, target = carry
        loss, g = vg(w, target)
        g = jnp.where(jnp.isfinite(g), g, 0.0)
        better = loss < best_l
        best_l = jnp.where(better, loss, best_l)
        best_w = jnp.where(better[:, None], w, best_w)
        t = t + 1.0
        m = b1 * m + (1 - b1) * g
        v = b2 * v + (1 - b2) * g * g
        mh, vh = m / (1 - b1**t), v / (1 - b2**t)
        w = jnp.clip(w - lr * mh / (jnp.sqrt(vh) + eps), -1.0, 1.0)
        return (w, m, v, t, best_l, best_w, lr, target), loss

    @jax.jit
    def run(carry):
        return jax.lax.scan(body, carry, None, length=length)

    return run


class Engine:
    """Batched loss for one target (compiled once per vocabulary and batch shape)."""

    def __init__(self, vocab: Vocabulary, target, lr: float = 0.02):
        self.vocab, self.lr = vocab, lr
        self.target = jnp.asarray(target)
        self._value = compiled(vocab)[0]
        self._seen: set[int] = set()
        self.compile_s = 0.0

    def value(self, w):
        return self._value(w, self.target)

    def _carry(self, w):
        inf = jnp.full(w.shape[0], jnp.inf)
        t0 = jnp.asarray(0.0, dtype=w.dtype)
        lr = jnp.asarray(self.lr, dtype=w.dtype)
        return (w, jnp.zeros_like(w), jnp.zeros_like(w), t0, inf, w, lr, self.target)

    def _ensure_compiled(self, batch: int, tracker: Tracker) -> None:
        """Compile an unseen batch shape outside the timed region (shifts the tracker clock)."""
        if batch in self._seen:
            return
        t = time.perf_counter()
        w = jnp.zeros((batch, self.vocab.num_edges), dtype=self.target.dtype) + 0.1
        for length in (CHUNK, 1):
            jax.block_until_ready(_adam_scan(self.vocab, length)(self._carry(w)))
        jax.block_until_ready(self.value(w))
        dt = time.perf_counter() - t
        self._seen.add(batch)
        self.compile_s += dt
        tracker.t0 += dt

    def score(self, weights: np.ndarray, tracker: Tracker) -> np.ndarray:
        self._ensure_compiled(len(weights), tracker)
        losses = np.asarray(self.value(jnp.asarray(weights)))
        tracker.observe(losses[None], weights[int(np.argmin(losses))])
        return losses

    def adam(self, weights: np.ndarray, steps: int, tracker: Tracker, stop_at: float | None = None):
        """Up to `steps` Adam steps on the batch (fewer if the budget ends); returns (weights, last losses)."""
        batch = len(weights)
        self._ensure_compiled(batch, tracker)
        carry = self._carry(jnp.asarray(weights, dtype=self.target.dtype))
        done, last = 0, np.full(batch, np.inf)
        while done < steps:
            n = min(CHUNK, steps - done, tracker.remaining // batch)
            if n <= 0:
                break
            length = CHUNK if n == CHUNK else 1
            carry, losses = _adam_scan(self.vocab, length)(carry)
            losses = np.asarray(losses)
            best_l = np.asarray(carry[4])
            tracker.observe(losses, np.asarray(carry[5])[int(np.argmin(best_l))])
            last, done = losses[-1], done + length
            if stop_at is not None and tracker.best_fidelity >= stop_at:
                break
        return np.asarray(carry[0]), last


def successive_halving(engine: Engine, pool: np.ndarray, tracker: Tracker, rounds: int,
                       steps0: int, keep: int, stop_at: float | None = None) -> np.ndarray:
    """Audition: run all candidates, keep the better half, double the steps; repeat.

    Returns the `keep` survivors, which the caller refines with the remaining budget.
    Adam moments restart each round (survivors are re-seeded from their weights).
    """
    w, steps = pool, steps0
    for _ in range(rounds):
        if len(w) <= keep or tracker.remaining < len(w):
            break
        w, losses = engine.adam(w, steps, tracker, stop_at)
        order = np.argsort(losses)
        w = w[order[: max(keep, len(w) // 2)]]
        steps *= 2
        if stop_at is not None and tracker.best_fidelity >= stop_at:
            break
    return w[:keep]


def shuffle_same_type(vocab: Vocabulary, weights: np.ndarray, rng) -> np.ndarray:
    """Permute a donor's values among edges of the same color pair (ci, cj) across vertex pairs."""
    mats = weights.reshape(len(vocab.pairs), vocab.d, vocab.d).copy()
    for a in range(vocab.d):
        for b in range(vocab.d):
            mats[:, a, b] = mats[rng.permutation(len(vocab.pairs)), a, b]
    return mats.reshape(-1)
