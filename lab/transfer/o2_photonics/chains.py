"""Budgeted Adam chains and successive-halving audition for the O2 photonics testbed.

Every simulation call (value+grad or a forward-only binary check) costs one evaluation. A run holds
`parallel` chains; `rounds` counts lock-step rounds of `parallel` simultaneous evaluations, the
wall-clock proxy for one worker per chain. Elapsed seconds are recorded as well (sequential here).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import jax.numpy as jnp
import numpy as np

from . import problem as P


@dataclass
class Settings:
    budget: int = 4800           # total evaluations for the run (all chains, audition included)
    parallel: int = 4            # chains refined in parallel after audition
    lr: float = 0.1
    beta0: float = 4.0
    beta_max: float = 48.0
    check_every: int = 5         # binary spec check cadence (costs one evaluation)
    nominal_steps: int = 0       # beta-schedule horizon per chain; 0 -> beta_frac * budget // parallel
    beta_frac: float = 0.6       # pilot: reaching beta_max early, then refining binary, locks closer
    candidates: int = 12         # audition pool size
    rungs: tuple = (0, 8, 16)    # Adam steps given to the survivors of each rung before halving
    grid_nm: int = P.BASE_GRID_NM


@dataclass
class Chain:
    theta: jnp.ndarray
    label: str
    step: int = 0
    m: jnp.ndarray = None
    v: jnp.ndarray = None
    loss: float = float("inf")
    best_metric: float = -float("inf")
    best_design: np.ndarray = None

    def __post_init__(self):
        self.m = jnp.zeros_like(self.theta)
        self.v = jnp.zeros_like(self.theta)


@dataclass
class Tracker:
    """Shared budget, best-so-far and (elapsed, evals, rounds, best) curve."""
    settings: Settings
    lam: tuple
    t0: float = field(default_factory=time.time)
    evals: int = 0
    rounds: float = 0.0
    best_metric: float = -float("inf")
    best_loss: float = float("inf")
    best_design: np.ndarray = None
    best_label: str = ""
    curve: list = field(default_factory=list)
    first_lock: dict = None
    nonfinite_grads: int = 0

    def left(self) -> int:
        return self.settings.budget - self.evals

    def charge(self, n: int = 1):
        self.evals += n
        self.rounds += n / self.settings.parallel

    def note(self, metric: float, design: np.ndarray, label: str):
        if metric > self.best_metric:
            self.best_metric, self.best_design, self.best_label = metric, design, label
            point = [round(time.time() - self.t0, 3), self.evals, round(self.rounds, 2), metric]
            self.curve.append(point)
            if metric >= 0 and self.first_lock is None:
                self.first_lock = {"elapsed_s": point[0], "evals": point[1], "rounds": point[2]}


def beta_at(step: int, s: Settings) -> float:
    horizon = s.nominal_steps or max(1, int(s.beta_frac * s.budget / s.parallel))
    frac = min(1.0, step / horizon)
    return float(s.beta0 * (s.beta_max / s.beta0) ** frac)


def binary_check(ch: Chain, tr: Tracker, sd) -> float:
    if tr.left() <= 0:
        return ch.best_metric
    rho = P.binarize(ch.theta, beta_at(ch.step, tr.settings), sd)
    out = P.evaluate_design(rho, *tr.lam, tr.settings.grid_nm)
    tr.charge()
    if out["eval_metric"] > ch.best_metric:
        ch.best_metric, ch.best_design = out["eval_metric"], rho
    tr.note(out["eval_metric"], rho, ch.label)
    return out["eval_metric"]


def adam_step(ch: Chain, tr: Tracker, vg, sd) -> bool:
    """One value+grad evaluation and Adam update; returns False when the budget is spent."""
    if tr.left() <= 0:
        return False
    s = tr.settings
    loss, g = vg(ch.theta, beta_at(ch.step, s))
    tr.charge()
    loss = float(loss)
    if not np.isfinite(loss) or not bool(jnp.all(jnp.isfinite(g))):
        tr.nonfinite_grads += 1
        g = jnp.nan_to_num(g, nan=0.0, posinf=0.0, neginf=0.0)
    ch.loss = loss
    tr.best_loss = min(tr.best_loss, loss) if np.isfinite(loss) else tr.best_loss
    b1, b2, eps = 0.9, 0.999, 1e-8
    t = ch.step + 1
    ch.m = b1 * ch.m + (1 - b1) * g
    ch.v = b2 * ch.v + (1 - b2) * g * g
    ch.theta = ch.theta - s.lr * (ch.m / (1 - b1 ** t)) / (jnp.sqrt(ch.v / (1 - b2 ** t)) + eps)
    ch.step = t
    if t % s.check_every == 0:
        binary_check(ch, tr, sd)
    return True


def run_lockstep(chains: list, tr: Tracker, vg, sd, steps: int | None = None):
    """Advance all chains one step per round until `steps` rounds or the budget runs out."""
    n = 0
    while chains and tr.left() > 0 and (steps is None or n < steps):
        for ch in chains:
            if not adam_step(ch, tr, vg, sd):
                return
        n += 1


def audition(chains: list, tr: Tracker, vg, sd) -> list:
    """Successive halving: rung 0 scores each candidate by one binary check of its start design;
    later rungs give survivors Adam steps and rank by best binary metric, then continuous loss."""
    s = tr.settings
    for ch in chains:
        binary_check(ch, tr, sd)
    pool = chains
    for steps in s.rungs:
        if steps:
            run_lockstep(pool, tr, vg, sd, steps)
        pool.sort(key=lambda c: (-c.best_metric, c.loss))
        keep = max(s.parallel, len(pool) // 2)
        pool = pool[:keep]
        if len(pool) <= s.parallel:
            break
    return pool[: s.parallel]
