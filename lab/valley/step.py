"""Step rules for the paired VALLEY-inspired and clipped Adam arms."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from lab.valley.secular import rank_one_eigh

KAPPA = .05
PRIOR = 1e-3
FORGETTING = .01
SR1_SKIP = 1e-8
CURVATURE_FLOOR = 1e-12
RADIUS_INITIAL = .1
ACCEPTANCE = 1e-4
ADAM_LRS = (.003, .01, .03)
ADAM_MODES = ("plain", "trust")


def saddle_free_step(vectors, values, gradient, radius):
    g = vectors.T @ gradient
    diagonal = np.maximum(np.abs(values), CURVATURE_FLOOR)

    def at(mu):
        direction = g / (diagonal + mu)
        return -direction / (1 + (g @ direction) / KAPPA)

    unconstrained = vectors @ at(0.)
    if np.linalg.norm(unconstrained) <= radius:
        return unconstrained, 0.
    if radius <= 0.:
        return np.zeros_like(gradient), 0.
    low, high = 0., np.linalg.norm(gradient) / radius
    hi_step = at(high)
    while np.linalg.norm(hi_step) > radius:
        high *= 2.
        hi_step = at(high)

    # Root search in eigen-coordinates, with one final rotation back.
    for _ in range(160):
        mu = low + (high - low) / 2.
        if mu == low or mu == high or high - low <= 8 * np.finfo(float).eps * high:
            break
        candidate = at(mu)
        if np.linalg.norm(candidate) <= radius:
            high, hi_step = mu, candidate
        else:
            low = mu
    step = vectors @ hi_step
    norm = np.linalg.norm(step)
    if norm > radius:  # final orthogonal multiplication can round up
        step *= np.nextafter(radius, 0.) / norm
    return step, high


@dataclass
class Proposal:
    step: np.ndarray
    shift: float
    prediction: float

    @classmethod
    def from_trial(cls, step, gradient, shift):
        return cls(step, shift, .5 * (-gradient @ step + shift * (step @ step)))

    def radius_after(self, rho, radius, length=None):
        length = np.linalg.norm(self.step) if length is None else length
        if rho < .25:
            return .7 * min(radius, length)
        if rho > .75 and length >= .8 * radius:
            return min(100., 4 * radius)
        return radius


class ValleyStep:
    def __init__(self, dimension, eig_update="secular"):
        self.vectors = np.eye(dimension)
        self.eigenvalues = np.full(dimension, PRIOR)
        self.eig_update = eig_update

    def propose(self, gradient, radius):
        step, shift = saddle_free_step(self.vectors, self.eigenvalues, gradient, radius)
        return Proposal.from_trial(step, gradient, shift)

    def forget(self):
        self.eigenvalues = (1 - FORGETTING) * self.eigenvalues + FORGETTING * PRIOR

    def observe(self, origin_grad, trial_grad, step):
        if np.isfinite(trial_grad).all() and np.isfinite(origin_grad).all():
            projected_step = self.vectors.T @ step
            residual = self.vectors.T @ (trial_grad - origin_grad) - self.eigenvalues * projected_step
            divisor = residual @ projected_step
            if abs(divisor) > SR1_SKIP * np.linalg.norm(residual) * np.linalg.norm(step):
                eigenvalues, rotation = rank_one_eigh(self.eigenvalues, residual, 1 / divisor, self.eig_update)
                self.eigenvalues = eigenvalues
                self.vectors = self.vectors @ rotation
        self.forget()


class AdamStep:
    """Clipped Adam. Table 2 replaces the whole VALLEY step ("SR1 step in VALLEY's
    framework" is a separate row), so the default "plain" mode moves on every
    finite trial with no radius; "trust" keeps the VALLEY acceptance and radius."""

    def __init__(self, dimension, lr, clip, mode="plain"):
        if mode not in ADAM_MODES:
            raise ValueError(f"unknown Adam mode {mode!r}")
        self.lr, self.clip = lr, clip
        self.accept_all = mode == "plain"
        self.first = np.zeros(dimension)
        self.second = np.zeros(dimension)
        self.iterations = 0

    def propose(self, gradient, radius):
        norm = np.linalg.norm(gradient)
        g = gradient * min(1., self.clip / norm) if norm > 0 else gradient
        self.iterations += 1
        self.first = .9 * self.first + .1 * g
        self.second = .999 * self.second + .001 * g ** 2
        m = self.first / (1 - .9 ** self.iterations)
        v = self.second / (1 - .999 ** self.iterations)
        step = -self.lr * m / (np.sqrt(v) + 1e-8)
        length = np.linalg.norm(step)
        if not self.accept_all and length > radius:
            step *= radius / length
        return Proposal.from_trial(step, gradient, 0.)

    def forget(self):
        pass

    def observe(self, origin_grad, trial_grad, step):
        pass
