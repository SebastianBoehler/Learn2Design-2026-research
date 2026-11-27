"""Thresholdout (Dwork, Feldman, Hardt, Pitassi, Reingold, Roth, Science 2015) for HX2's hidden validation cases.

A query is a candidate's advantage over the library control: on the development cases (the training set S) and on the
hidden cases (H). If the hidden advantage is worse than the development advantage by more than T plus Laplace noise,
the answer is "does not generalise" and one unit of the overfitting budget is spent; otherwise "generalises". Only
this bit leaves the hidden set (agents never see hidden scores). One-sided: a hidden advantage larger than the
development one is not flagged. State (noise draws, budget) is persisted so the answers are reproducible.
"""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Thresholdout:
    T: float = 0.10       # threshold on (hidden advantage - development advantage), merit units
    sigma: float = 0.03   # Laplace scale of the answer noise; the threshold noise has scale 2 * sigma
    budget: int = 20      # over-threshold answers allowed; afterwards the hidden set is reported as exhausted
    seed: int = 20261127
    log: list = field(default_factory=list)

    def __post_init__(self):
        self.rng = np.random.default_rng(self.seed)
        self.T_hat = self.T + self.rng.laplace(0, 2 * self.sigma)

    @property
    def spent(self):
        return sum(1 for r in self.log if r["over"])

    def query(self, name, adv_dev, adv_hidden):
        """adv_*: candidate minus control mean merit (negative = deeper than the control). Returns True if the
        candidate generalises, False if not, None if the budget is exhausted or the query is undefined."""
        if adv_dev is None or adv_hidden is None:
            self.log.append(dict(name=name, answer=None, over=False, reason="undefined"))
            return None
        if self.spent >= self.budget:
            self.log.append(dict(name=name, answer=None, over=False, reason="budget exhausted"))
            return None
        gap = adv_hidden - adv_dev
        eta = self.rng.laplace(0, 4 * self.sigma)
        over = gap > self.T_hat + eta
        if over:  # Thresholdout redraws the threshold noise after each over-threshold answer
            self.T_hat = self.T + self.rng.laplace(0, 2 * self.sigma)
        self.log.append(dict(name=name, answer=not over, over=bool(over), gap=float(gap)))
        return not over

    def state(self):
        return dict(T=self.T, sigma=self.sigma, budget=self.budget, seed=self.seed, spent=self.spent, log=self.log)

    @classmethod
    def replay(cls, state):
        """Rebuild from a saved state by re-asking the logged queries in order (same seed -> same noise)."""
        t = cls(T=state["T"], sigma=state["sigma"], budget=state["budget"], seed=state["seed"])
        for r in state["log"]:
            t.query(r["name"], 0.0 if "gap" in r else None, r.get("gap"))
        return t
