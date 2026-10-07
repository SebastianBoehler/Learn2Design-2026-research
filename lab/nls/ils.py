"""Structural iterated local search on the incumbent designs, in N's logit space.

Each round gives every parent one structural move, runs a short batched Adam
local search from the eight children, and accepts a child only if its best merit
beats its parent.  Moves: squeezer to 10 dB with an eight-angle scan, mirror
open/close flip, and a perturbation that also unfreezes saturated coordinates.
"""
from __future__ import annotations

import time

import numpy as np

from .phase import merits

MOVABLE = 1e-4                 # moved coordinates land at |z| <= 9.2, where Adam can act
FROZEN = float(np.log((1 - MOVABLE) / MOVABLE))


def logit(u):
    c = np.clip(u, MOVABLE, 1 - MOVABLE)
    return np.log(c / (1 - c))


def sigmoid(z):
    return 1 / (1 + np.exp(-np.asarray(z, float)))


class Layout:
    def __init__(self, pairs, lb, ub):
        self.names = [q[1] if isinstance(q[0], str) else q[0][1] for q in pairs]
        comps = [q[0] if isinstance(q[0], str) else q[0][0] for q in pairs]
        self.lb, self.ub = np.asarray(lb, float), np.asarray(ub, float)
        self.reflect = [j for j, n in enumerate(self.names) if n == 'reflectivity']
        db = {comps[j]: j for j, n in enumerate(self.names) if n == 'db'}
        ang = {comps[j]: j for j, n in enumerate(self.names) if n == 'angle'}
        self.squeezers = [(db[c], ang.get(c)) for c in db]
        self.free = [j for j, n in enumerate(self.names) if n not in ('tuning', 'angle')]

    def angle_u(self, j, degrees):
        return (np.asarray(degrees) - self.lb[j]) / (self.ub[j] - self.lb[j])


def flip(rng, layout, z):
    child = z.copy()
    j = rng.choice(layout.reflect)
    child[j] = -FROZEN if sigmoid(z[j]) > 0.5 else FROZEN
    return child, 'flip'


def perturb(rng, layout, z, fraction=0.1, sigma=0.3):
    child = z.copy()
    # Unfreeze saturated non-phase coordinates only: clipping a tuning parked at
    # +-360 degrees to |z|=9.2 would detune it by ~0.07 degrees, beyond a cavity linewidth.
    child[layout.free] = np.clip(child[layout.free], -FROZEN, FROZEN)
    k = max(1, int(fraction * len(layout.free)))
    idx = rng.choice(layout.free, size=k, replace=False)
    child[idx] += sigma * rng.standard_normal(k)
    return child, 'perturb'


def squeeze_candidates(rng, layout, z):
    kd, ka = layout.squeezers[rng.integers(len(layout.squeezers))]
    X = np.repeat(z[None], 8, 0)
    X[:, kd] = FROZEN  # 10 dB within the movable range
    if ka is not None:
        X[:, ka] = logit(layout.angle_u(ka, np.linspace(-90, 90, 8, endpoint=False)))
    return X


def propose(rng, layout, obj, parents):
    children, kinds = [], []
    for z in parents:
        r = rng.random()
        if layout.squeezers and r < 0.35:
            X = squeeze_candidates(rng, layout, z)
            loss, aux = obj.vmap_value_aux(X)
            m, _ = merits(loss, aux)
            children.append(X[int(np.argmin(m))]); kinds.append('squeeze')
        elif r < 0.7:
            c, k = flip(rng, layout, z); children.append(c); kinds.append(k)
        elif r < 0.85:
            c, k = perturb(rng, layout, z); children.append(c); kinds.append(k)
        else:  # control: same local search without a structural move
            children.append(np.asarray(z, float).copy()); kinds.append('none')
    return np.stack(children), kinds


def local_search(obj, Z, steps, lr0=0.05, lr1=0.01, clip=1.0):
    """Batched Adam from Z; returns per-row best merit and point along the path."""
    best_m = np.full(len(Z), np.inf)
    best_z = Z.copy()
    m = np.zeros_like(Z); v = np.zeros_like(Z)
    for step in range(1, steps + 1):
        if obj.budget_exceeded:
            break
        loss, grad, aux = obj.vmap_value_and_grad_aux(Z)
        mer, _ = merits(loss, aux)
        better = mer < best_m
        best_m[better], best_z[better] = mer[better], Z[better]
        g = np.asarray(grad, float)
        g = np.where(np.isfinite(g), g, 0.0)
        g *= np.minimum(1.0, clip / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
        m = 0.9 * m + 0.1 * g
        v = 0.99 * v + 0.01 * g * g
        lr = lr0 + (lr1 - lr0) * (step - 1) / max(1, steps - 1)
        Z = Z - lr * (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.99 ** step)) + 1e-8)
    return best_m, best_z


def run(obj, parents, parent_merits, seed, steps=80, log=None):
    rng = np.random.default_rng(seed)
    layout = Layout(obj.optimization_pairs, *obj.bounds)
    P = np.stack([np.asarray(p, float) for p in parents])
    pm = np.asarray(parent_merits, float)
    stats = {k: dict(tried=0, accepted=0, gain=0.0) for k in ('squeeze', 'flip', 'perturb', 'none')}
    rounds = 0
    while not obj.budget_exceeded:
        children, kinds = propose(rng, layout, obj, P)
        cm, cz = local_search(obj, children, steps)
        rounds += 1
        accepted = []
        for i, k in enumerate(kinds):
            stats[k]['tried'] += 1
            accepted.append(bool(cm[i] < pm[i] - 1e-9))
            if accepted[-1]:
                stats[k]['accepted'] += 1
                stats[k]['gain'] += float(pm[i] - cm[i]) if np.isfinite(pm[i]) and pm[i] < 1e3 else 0.0
                P[i], pm[i] = cz[i], cm[i]
        if log is not None:
            log(dict(round=rounds, t=time.time(), best=float(pm.min()), kinds=kinds, accepted=accepted))
    return dict(rounds=rounds, moves=stats, final_parent_merits=pm.tolist())
