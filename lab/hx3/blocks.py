"""HX3 brief variant V3 ("blocks"): ready-made global-search stages, exposed to candidates as `ctx.blocks`.

The stages are re-expressions of the two known strong early methods in the ctx API (HX1 follow-up rep2-long:
coarse-grid screen of all lock-snapped transplants, then long 10-frequency Adam with periodic full-fidelity steps;
CT1 `global`: steered-r14's 10-frequency racing of library plus fresh resonant starts, then commit and refine).
S2fTX's own committed phase is not reachable through ctx; `refine` is steered-r14's full-fidelity Adam refinement.
Every evaluation goes through ctx, so the harness clock scores a block-built method exactly like free code.

    B = ctx.blocks
    pool = B.pool(B.starts(n_fresh=256))          # library transplants (lock-snapped, deduplicated) + fresh starts
    B.descend(pool, until=0.30)                   # 10-frequency Adam on every row until 30 % of the budget
    B.cut(pool, 192); B.descend(pool, until=0.38); B.cut(pool, 64)
    B.descend(pool, until=1.0, full_every=24, refresh_s=100)   # long low-fi descent, one full step in 24
"""
import numpy as np

TUNING_SAT = 2e-6  # as lab/hx1/context.py
BIG = 1e9


class Pool:
    """Rows in the sigmoid chart with their Adam state and the best merit seen per row (low-fi and full)."""

    def __init__(self, z):
        self.z = np.asarray(z, dtype=np.float64)
        self.m, self.v, self.t = np.zeros_like(self.z), np.zeros_like(self.z), 0
        self.full = np.full(len(self.z), BIG)
        self.low = np.full(len(self.z), BIG)

    @property
    def n(self):
        return len(self.z)

    def take(self, idx):
        idx = np.asarray(idx, dtype=int)
        self.z, self.m, self.v = self.z[idx], self.m[idx], self.v[idx]
        self.full, self.low = self.full[idx], self.low[idx]

    def reset_adam(self):
        self.m, self.v, self.t = np.zeros_like(self.z), np.zeros_like(self.z), 0


class Blocks:
    def __init__(self, ctx):
        self.ctx = ctx

    # ---- time ----
    def frac(self):
        """Fraction of the budget spent (ctx.elapsed() / ctx.budget)."""
        return self.ctx.elapsed() / max(float(self.ctx.budget), 1e-9)

    def lr_global(self, lr0=0.2, lr1=0.02):
        """rep2-long's schedule: linear from lr0 to lr1 over the whole budget."""
        f = min(1.0, self.frac())
        return lr0 * (1 - f) + lr1 * f

    # ---- starting set ----
    def starts(self, n_fresh=0, snap_deg=0.3, dedup=True, max_lib=None):
        """Bounded rows: every library transplant with tunings within snap_deg of a multiple of 180 deg snapped onto
        it (rep2-long), clipped just inside the box, deduplicated; plus n_fresh resonant uniform starts (CT1: uniform
        in the box, every tuning at +-360). max_lib keeps a random subset of the transplants."""
        ctx = self.ctx
        lb, ub, tm = np.asarray(ctx.lb, float), np.asarray(ctx.ub, float), np.asarray(ctx.tuning_mask, bool)
        span = ub - lb
        eps = np.where(tm, 2e-7, 1e-6)
        X = np.asarray(ctx.transplant_all(), float).copy()
        if snap_deg:
            d = np.abs(X - 180.0 * np.round(X / 180.0))
            sn = tm[None, :] & (d < snap_deg)
            X[sn] = 180.0 * np.round(X[sn] / 180.0)
        X = np.clip(X, lb + eps * span, ub - eps * span)
        if dedup:
            _, first = np.unique(np.round(X, 3), axis=0, return_index=True)
            X = X[np.sort(first)]
        if max_lib is not None and len(X) > max_lib:
            X = X[np.sort(ctx.rng.choice(len(X), int(max_lib), replace=False))]
        if n_fresh:
            F = lb + span * ctx.rng.random((int(n_fresh), len(lb)))
            s = np.where(ctx.rng.random((int(n_fresh), int(tm.sum()))) < 0.5, -1.0, 1.0)
            F[:, tm] = s * 360.0 * (1.0 - 2.0 * TUNING_SAT)
            X = np.vstack([X, F])
        return X

    def pool(self, X, pad=64):
        """Pool from bounded rows, padded by repetition to a multiple of `pad` (ctx evaluates 64 rows per call)."""
        z = np.nan_to_num(np.asarray(self.ctx.to_z(np.asarray(X, float)), float))
        r = (-len(z)) % pad if pad else 0
        if r:
            z = np.concatenate([z, z[np.arange(r) % len(z)]], 0)
        return Pool(z)

    # ---- stages ----
    def evaluate(self, pool, nfreq=None):
        """Merits and gradients of every row (nfreq None or 50: full fidelity, scored; 5/10/25: low-fi grid).
        Updates the pool's per-row bests."""
        ctx, fs, gs = self.ctx, [], []
        for i in range(0, pool.n, 64):
            f, g = ctx.eval_z(pool.z[i:i + 64]) if nfreq in (None, 50) else ctx.eval_z_lowfi(pool.z[i:i + 64], nfreq)
            fs.append(np.asarray(f, float))
            gs.append(np.asarray(g, float))
        f = np.concatenate(fs) if fs else np.zeros(0)
        f = np.where(np.isfinite(f), f, BIG)
        g = np.nan_to_num(np.concatenate(gs)) if gs else np.zeros_like(pool.z)
        pool.low = np.minimum(pool.low, f)
        if nfreq in (None, 50):
            pool.full = np.minimum(pool.full, f)
        return f, g

    def step(self, pool, nfreq=10, lr=None, tuning_scale=1.0):
        """One Adam step on every row. lr None: lr_global(). tuning_scale scales tuning updates (0 freezes the
        transplanted lock, 0.3 is steered-r14's refinement damping)."""
        if pool.n == 0:
            raise ValueError("empty pool")
        f, g = self.evaluate(pool, nfreq)
        pool.t += 1
        pool.m, pool.v, d = self.ctx.adam(pool.m, pool.v, g, pool.t)
        d = np.asarray(d, float)
        if tuning_scale != 1.0:
            d = d.copy()
            d[:, np.asarray(self.ctx.tuning_mask, bool)] *= tuning_scale
        pool.z = np.clip(pool.z - (self.lr_global() if lr is None else lr) * d, -14.0, 14.0)
        return f

    def descend(self, pool, until=1.0, nfreq=10, full_every=0, lr=None, tuning_scale=1.0, refresh_s=0.0,
                refresh_n=16, sigma=0.1, max_steps=None):
        """Adam steps until `until` of the budget. With full_every=k, every k-th step is full fidelity (rep2-long:
        24). With refresh_s, every refresh_s seconds the refresh_n worst rows (by full best) restart as noisy copies
        of the refresh_n best (rep2-long: 100 s, 16, sigma 0.1)."""
        ctx, k, last = self.ctx, 0, self.ctx.elapsed()
        while self.frac() < until and (max_steps is None or k < max_steps):
            k += 1
            full = full_every and k % full_every == 0
            self.step(pool, None if full else nfreq, lr, tuning_scale)
            if refresh_s and ctx.elapsed() - last > refresh_s and pool.n >= 2 * refresh_n:
                last = ctx.elapsed()
                self.refresh(pool, refresh_n, sigma)

    def refresh(self, pool, n=16, sigma=0.1):
        key = np.where(pool.full < BIG, pool.full, pool.low + BIG)
        o = np.argsort(key)
        top, bad = o[:n], o[-n:]
        pool.z[bad] = pool.z[top] + sigma * self.ctx.rng.standard_normal((n, pool.z.shape[1]))
        pool.m[bad], pool.v[bad] = 0.0, 0.0
        pool.full[bad], pool.low[bad] = BIG, BIG

    def cut(self, pool, k, by="low"):
        """Keep the k best rows by their low-fi best ('low') or full-fidelity best ('full')."""
        key = pool.low if by == "low" else pool.full
        pool.take(np.argsort(key, kind="stable")[:int(k)])

    def race(self, pool, until=0.5, nfreq=10, rung_steps=50, keep=0.5, floor=128, lr=0.1, tuning_scale=0.0):
        """steered-r14's racing: rungs of rung_steps low-fi Adam steps (fresh Adam state per rung, tunings frozen by
        default), keep the best `keep` fraction by the rung's best merit, down to `floor` rows; then keep descending
        the survivors on the low-fi grid until `until`."""
        while pool.n > floor and self.frac() < until:
            pool.reset_adam()
            pool.low[:] = BIG
            for _ in range(rung_steps):
                self.step(pool, nfreq, lr, tuning_scale)
            self.cut(pool, max(floor, int(pool.n * keep)), by="low")
        self.descend(pool, until, nfreq, lr=lr * 0.6, tuning_scale=tuning_scale)

    def rerank_full(self, pool, keep=64):
        """Evaluate every row once at full fidelity (scored) and keep the `keep` best."""
        pool.full[:] = BIG
        self.evaluate(pool, None)
        self.cut(pool, keep, by="full")

    def refine(self, pool, until=1.0, lr0=0.12, lr1=0.015, tuning_scale=0.3):
        """Commit and refine: full-fidelity Adam on the pool (fresh Adam state), lr linear from lr0 to lr1 over the
        time left until `until`, tuning updates damped (steered-r14's refinement)."""
        ctx = self.ctx
        pool.reset_adam()
        t0, end = ctx.elapsed(), until * float(ctx.budget)
        dur = max(end - t0, 1.0)
        while self.frac() < until:
            f = min((ctx.elapsed() - t0) / dur, 1.0)
            self.step(pool, None, lr0 * (1 - f) + lr1 * f, tuning_scale)
