"""The `ctx` a candidate's search(ctx) receives, and the harness-side clock that scores it.

Engine-agnostic: `vg_chunk(z)` takes exactly `chunk` rows in the sigmoid chart and returns (merit, grad_z) as
numpy arrays. Merit is the official loss when feasible and MERIT_OFFSET + penalty otherwise. The clock sees every
evaluated row, so the score is the harness's, never the candidate's.
"""
import json, time

import numpy as np

MERIT_OFFSET = 1000.0
TUNING_SAT = 2e-6  # PF1's resonant tunings: +-360 * (1 - 2 * TUNING_SAT)
MARKS_S = (300, 600, 900, 1200, 1800)
LOWFI_NFREQ = (5, 10, 25)
ADAM_B1, ADAM_B2, ADAM_EPS, GRAD_CLIP, GRAD_CLIP_EPS = 0.9, 0.999, 1e-8, 1.0, 1e-12  # as s2ft_base
LR, LR_FINAL_FRACTION = 0.2, 0.1


class BudgetExhausted(BaseException):
    """Raised by ctx evaluations once the wall-clock budget is spent (BaseException: `except Exception` won't eat it)."""


class Clock:
    def __init__(self, t0, budget, trace_path=None):
        self.t0, self.budget, self.trace_path = t0, budget, trace_path
        self.best, self.best_z, self.trace, self.evals = np.inf, None, [], 0
        self.first_eval_s = None

    def elapsed(self):
        return time.time() - self.t0

    def out(self):
        return self.elapsed() >= self.budget

    def see(self, merits, z):
        t = round(self.elapsed(), 2)
        if self.first_eval_s is None:
            self.first_eval_s = t
        self.evals += len(merits)
        ok = np.where(merits < MERIT_OFFSET, merits, np.inf)
        j = int(np.argmin(ok))
        if ok[j] < self.best:
            self.best, self.best_z = float(ok[j]), np.array(z[j], dtype=np.float64)
            self.trace.append((t, self.best, self.evals))
            if self.trace_path:
                with open(self.trace_path, "a") as fh:
                    fh.write(json.dumps(self.trace[-1]) + "\n")

    def marks(self):
        return {str(s): min([b for t, b, _ in self.trace if t <= s], default=None) for s in MARKS_S
                if s <= self.budget}


def sigmoid(z):
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(-np.abs(z))
    return np.where(z >= 0, 1.0 / (1.0 + e), e / (1.0 + e))


class Context:
    """What search(ctx) may use. Attributes are plain data; methods evaluate through the clock."""

    def __init__(self, vg_chunk, chunk, clock, keys, kinds, roles, lb, ub, topology, library, transplant, seed,
                 lowfi_factory=None, prepared=None):
        self.vg, self.chunk, self.clock = vg_chunk, chunk, clock
        self.lowfi_factory, self.lowfi_cache, self.lowfi_evals = lowfi_factory, {}, 0
        self.prepared = prepared  # whatever the candidate's optional prepare(train) returned
        self.keys, self.kinds, self.roles = list(keys), list(kinds), list(roles)
        self.lb, self.ub = np.asarray(lb, float), np.asarray(ub, float)
        self.dim, self.topology, self.library = len(self.keys), topology, library
        self.transplant_fn = transplant
        self.rng = np.random.default_rng([20261126, seed])
        self.budget = clock.budget
        self.tuning_mask = np.array([k == "tuning" for k in self.kinds])
        self.MERIT_OFFSET, self.LR, self.LR_FINAL_FRACTION = MERIT_OFFSET, LR, LR_FINAL_FRACTION

    # --- clock ---
    def elapsed(self):
        return self.clock.elapsed()

    def remaining(self):
        return max(0.0, self.budget - self.clock.elapsed())

    def best(self):
        """(best feasible merit so far, its bounded vector) as recorded by the harness; (inf, None) if none."""
        z = self.clock.best_z
        return self.clock.best, (None if z is None else self.to_x(z[None])[0])

    # --- charts ---
    def to_z(self, X):
        u = np.clip((np.asarray(X, float) - self.lb) / (self.ub - self.lb), 1e-12, 1 - 1e-12)
        return np.log(u / (1 - u))

    def to_x(self, Z):
        return self.lb + (self.ub - self.lb) * sigmoid(Z)

    # --- evaluation ---
    def eval_z(self, Z):
        """Merits (n,) and gradients (n, dim) for n rows in the sigmoid chart. Rows are padded to a multiple of chunk."""
        Z = np.atleast_2d(np.asarray(Z, dtype=np.float64))
        n = len(Z)
        if Z.shape[1] != self.dim:
            raise ValueError(f"expected {self.dim} columns, got {Z.shape[1]}")
        Z = np.where(np.isfinite(Z), np.clip(Z, -40.0, 40.0), 0.0)
        merits, grads = np.empty(n), np.empty((n, self.dim))
        for i in range(0, n, self.chunk):
            if self.clock.out():
                raise BudgetExhausted()
            part = Z[i:i + self.chunk]
            pad = self.chunk - len(part)
            zz = np.concatenate([part, np.repeat(part[-1:], pad, axis=0)]) if pad else part
            m, g = self.vg(zz)
            m, g = np.asarray(m, float)[:len(part)], np.asarray(g, float)[:len(part)]
            m = np.where(np.isfinite(m), m, np.inf)
            self.clock.see(m, part)
            merits[i:i + len(part)], grads[i:i + len(part)] = m, np.where(np.isfinite(g), g, 0.0)
        return merits, grads

    def eval_z_lowfi(self, Z, nfreq):
        """Approximate merits and gradients on a coarse grid of nfreq in LOWFI_NFREQ frequencies over the same band.
        Never scored. The first call per nfreq builds and compiles a second engine inside the budget (minutes)."""
        if nfreq not in LOWFI_NFREQ or self.lowfi_factory is None:
            raise ValueError(f"nfreq must be one of {LOWFI_NFREQ}")
        if self.clock.out():
            raise BudgetExhausted()
        if nfreq not in self.lowfi_cache:
            self.lowfi_cache[nfreq] = self.lowfi_factory(nfreq)
        vg = self.lowfi_cache[nfreq]
        Z = np.atleast_2d(np.asarray(Z, dtype=np.float64))
        Z = np.where(np.isfinite(Z), np.clip(Z, -40.0, 40.0), 0.0)
        merits, grads = np.empty(len(Z)), np.empty((len(Z), self.dim))
        for i in range(0, len(Z), self.chunk):
            if self.clock.out():
                raise BudgetExhausted()
            part = Z[i:i + self.chunk]
            pad = self.chunk - len(part)
            m, g = vg(np.concatenate([part, np.repeat(part[-1:], pad, axis=0)]) if pad else part)
            merits[i:i + len(part)] = np.where(np.isfinite(m[:len(part)]), m[:len(part)], np.inf)
            grads[i:i + len(part)] = np.where(np.isfinite(g[:len(part)]), g[:len(part)], 0.0)
            self.lowfi_evals += len(part)
        return merits, grads

    def eval_x(self, X):
        """Merits (n,) and gradients in the sigmoid chart for bounded rows X."""
        return self.eval_z(self.to_z(X))

    # --- helpers ---
    def transplant(self, entry):
        """Bounded vector for this target from a library entry (positional transplant, S2fT's rule)."""
        return np.asarray(self.transplant_fn(entry["kv"], self.keys, self.lb, self.ub), float)

    def transplant_all(self):
        return np.array([self.transplant(e) for e in self.library])

    def resonate(self, X, signs=None):
        """Copy of X with every tuning written to resonance at the bound (+-360 deg, PF1's resonly).
        signs: array of +-1 per (row, tuning) or None to keep each value's sign (random where it is 0)."""
        X = np.array(X, dtype=np.float64, copy=True)
        X2 = np.atleast_2d(X)
        t = self.tuning_mask
        if signs is None:
            s = np.sign(X2[:, t])
            s = np.where(s == 0, np.where(self.rng.random(s.shape) < 0.5, 1.0, -1.0), s)
        else:
            s = np.broadcast_to(np.asarray(signs, float), X2[:, t].shape)
        X2[:, t] = s * 360.0 * (1.0 - 2.0 * TUNING_SAT)
        return X2.reshape(X.shape)

    @staticmethod
    def adam(m, v, g, t):
        """S2fT's Adam with per-row gradient clipping: returns (m, v, direction); step is z -= lr * direction."""
        g = np.where(np.isfinite(g), g, 0.0)
        g = g * np.minimum(1.0, GRAD_CLIP / (np.linalg.norm(g, axis=-1, keepdims=True) + GRAD_CLIP_EPS))
        m = ADAM_B1 * m + (1 - ADAM_B1) * g
        v = ADAM_B2 * v + (1 - ADAM_B2) * g * g
        return m, v, (m / (1 - ADAM_B1 ** t)) / (np.sqrt(v / (1 - ADAM_B2 ** t)) + ADAM_EPS)

    @staticmethod
    def lr(s, total):
        """S2fT's audition schedule: linear from LR to LR * LR_FINAL_FRACTION over `total` steps."""
        return LR * (LR_FINAL_FRACTION + (1 - LR_FINAL_FRACTION) * (1 - min(max(s / total, 0.0), 1.0)))

    def log(self, *msg):
        print(f"[{self.elapsed():7.1f}s]", *msg, flush=True)
