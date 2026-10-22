"""Batched Adam, successive-halving audition and evaluation accounting for F2.

One evaluation = one train-objective call for one parameter vector (value, or value+gradient). Every arm
spends exactly `budget` evaluations. Test-set evaluations of the train-selected best (for curves) are
reporting only and are not counted.
"""
import math
import time

import numpy as np
import jax
import jax.numpy as jnp

B1, B2, ADAM_EPS = 0.9, 0.999, 1e-8


def lr_at(frac, lr0, lr_floor=0.1):
    return lr0 * (lr_floor + (1 - lr_floor) * 0.5 * (1 + math.cos(math.pi * min(frac, 1.0))))


class Engine:
    """Holds the jitted train objective, the evaluation counter, the running best and the curve."""

    def __init__(self, loss_train, loss_test, ref_test, budget, lr0=0.05, ckpt=1000):
        self.loss_train, self.budget, self.lr0, self.ckpt = loss_train, int(budget), lr0, ckpt
        self._value = jax.jit(loss_train)
        self._test = jax.jit(loss_test)
        self.ref_test = float(ref_test)

        def adam(Z, m, v, t, lr):
            def tot(X):
                l = loss_train(X)
                return l.sum(), l
            (_, loss), g = jax.value_and_grad(tot, has_aux=True)(Z)
            g = jnp.where(jnp.isfinite(g), g, 0.0)
            m = B1 * m + (1 - B1) * g
            v = B2 * v + (1 - B2) * g * g
            mh, vh = m / (1 - B1 ** t[:, None]), v / (1 - B2 ** t[:, None])
            return Z - lr * mh / (jnp.sqrt(vh) + ADAM_EPS), m, v, t + 1, loss, g
        self._adam = jax.jit(adam)
        self.evals, self.best, self.best_z, self.curve = 0, np.inf, None, []
        self.n_nonfinite, self._next_ckpt, self.t0 = 0, 0, time.time()

    def skill(self, z):
        """Out-of-sample skill: J_test(z) / J_test(reference); 1 = reference, 0 = flat."""
        return float(self._test(jnp.asarray(z)[None])[0]) / self.ref_test

    def _observe(self, Z, losses):
        losses = np.asarray(losses)
        self.n_nonfinite += int((~np.isfinite(losses)).sum())
        i = int(np.nanargmin(np.where(np.isfinite(losses), losses, np.inf)))
        if losses[i] < self.best:
            self.best, self.best_z = float(losses[i]), np.asarray(Z[i]).copy()
        self.evals += len(losses)
        while self.evals >= self._next_ckpt and self.best_z is not None:
            self.curve.append(dict(evals=self.evals, sec=round(time.time() - self.t0, 3),
                                   best_train=self.best, skill_test=self.skill(self.best_z)))
            self._next_ckpt += self.ckpt

    def screen(self, Z):
        losses = self._value(jnp.asarray(Z))
        self._observe(Z, losses)
        return np.asarray(losses)

    def run(self, Z, steps, state=None, lr_scale=None):
        """Adam on a batch of chains for `steps` steps (stops at the budget). Returns state and per-chain best.
        lr_scale(frac) -> per-chain multipliers of the schedule's step size (None = 1 for every chain)."""
        Z = jnp.asarray(Z)
        n = Z.shape[0]
        m, v, t = state if state is not None else (jnp.zeros_like(Z), jnp.zeros_like(Z), jnp.ones(n))
        chain_best = np.full(n, np.inf)
        for _ in range(steps):
            if self.evals + n > self.budget:
                break
            frac = self.evals / self.budget
            lr = lr_at(frac, self.lr0)
            lr = jnp.float32(lr) if lr_scale is None else jnp.asarray(lr * lr_scale(frac), jnp.float32)[:, None]
            Znew, m, v, t, loss, _ = self._adam(Z, m, v, t, lr)
            self._observe(Z, loss)
            chain_best = np.minimum(chain_best, np.where(np.isfinite(loss), np.asarray(loss), np.inf))
            Z = Znew
        return (Z, (m, v, t)), chain_best

    def result(self):
        return dict(best_train=self.best, best_test_skill=self.skill(self.best_z), evals=self.evals,
                    best=np.asarray(self.best_z).tolist(), curve=self.curve, nonfinite=self.n_nonfinite,
                    sec=round(time.time() - self.t0, 3))


def take(state, idx):
    Z, (m, v, t) = state
    return Z[idx], (m[idx], v[idx], t[idx])


def audition(eng, cands, chains, rounds=((4, 25), (2, 50))):
    """Screen all candidates (1 eval each), then successive halving: the best k*chains get s Adam steps
    per round (ranked by best loss seen), ending with `chains` survivors that continue with their Adam state."""
    losses = eng.screen(cands)
    order = np.argsort(losses)
    keep = order[:min(len(order), rounds[0][0] * chains)]
    state, _ = eng.run(cands[keep], 0)
    for i, (k, s) in enumerate(rounds):
        state, cb = eng.run(state[0], s, state[1])
        nxt = rounds[i + 1][0] * chains if i + 1 < len(rounds) else chains
        state = take(state, np.argsort(cb)[:min(nxt, len(cb))])
    return state


def refine(eng, state, chains):
    """Main phase: parallel Adam on the surviving chains (normally `chains`) until the budget is spent."""
    steps = max(0, (eng.budget - eng.evals) // max(1, len(state[0])))
    state, _ = eng.run(state[0], steps, state[1])
    return state


COMMIT_AT, SOLO_AT, TAIL_END = 0.33, 0.75, 0.1


def refine_depth(eng, state, chains, commit_at=COMMIT_AT, solo_at=SOLO_AT, tail_end=TAIL_END):
    """The UIFO method's depth stages instead of `refine`: parallel Adam until `commit_at` of the budget; then the two
    chains with the best loss in that phase continue alone with fresh Adam moments; from `solo_at` the better of the two
    continues on the main schedule beside a copy of itself whose step size falls linearly to `tail_end` x the main
    schedule's final step size. Returns (state, metadata)."""
    def run_until(state, frac, lr_scale=None):
        n = len(state[0])
        steps = max(0, (int(frac * eng.budget) - eng.evals) // n)
        if steps == 0:  # stage point already passed (small budgets): rank the chains by one evaluation each
            Z = jnp.asarray(state[0])
            fresh = (jnp.zeros_like(Z), jnp.zeros_like(Z), jnp.ones(n))
            ranks = eng.screen(Z) if eng.evals + n <= eng.budget else np.zeros(n)
            return (Z, state[1] if state[1] is not None else fresh), ranks
        return eng.run(state[0], steps, state[1], lr_scale)

    state, cb = run_until(state, commit_at)
    top = np.argsort(cb)[:min(2, len(cb))]
    meta = dict(commit_evals=eng.evals, commit_chain_best=[float(cb[i]) for i in top])
    state, cb = run_until((state[0][top], None), solo_at)
    lead = int(np.argmin(cb))
    meta.update(solo_evals=eng.evals, solo_best=float(cb[lead]))
    state = take(state, np.array([lead, lead]))
    l0, l_end = lr_at(solo_at, eng.lr0), tail_end * lr_at(1.0, eng.lr0)

    def scale(frac):
        u = min(1.0, max(0.0, (frac - solo_at) / (1.0 - solo_at)))
        return np.array([1.0, (l0 + (l_end - l0) * u) / lr_at(frac, eng.lr0)])

    state, cb = run_until(state, 1.0, scale)
    meta.update(leader_best=float(cb[0]), copy_best=float(cb[1]))
    return state, meta
