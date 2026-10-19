"""Build-time health screen for the static-pivot sparse LU (v2r) on one topology.

v2r never re-pivots the sparse part of S (only the dense root block is partially
pivoted), so its accuracy rests on the matrix family.  ``screen`` evaluates
``objective2.pivot_health`` (kind "root") at random, saturated (near-bound / near-resonance)
and optional caller-supplied bounded points, and the ampl/freq core-sharing guard.

Decision (used by ``fastobj.install_fast_core(kind="auto")``):
  ok  <=>  backward <= BACKWARD_MAX  and  growth max|L\\U| / max|S| <= GROWTH_MAX
           (over every setup, sweep row and screened point) and everything finite.
  backward: the direct stability test.  S x = b (random b, every sweep row) solved with the
           static-pivot v2r factors; normwise backward error ||S x - b|| / (||S|| ||x|| + ||b||)
           (a stable pivoted LU gives ~1e-16; static pivoting fails exactly by inflating it).
           Also reported: forward difference to a partially pivoted dense LU of the same S
           (not gated: it also contains the dense LU's own cond(S) * eps error).
           The min-pivot ratio is reported but not gated: it is
           scale-dependent (rows of S differ by orders of magnitude) and values ~1e-10
           occur at saturated points with fully accurate results.
  not ok -> kind "dense" (v2d: batched dense LU with partial pivoting; same schedule,
           slower than v2r (CPU batch 8: 4.0 s vs 0.33 s; GPU: bench_fast.py) but pivoted).
The sharing guard needs no fallback: when it fails, ampl and freq are factorised
separately (exact either way); it only costs one extra factorisation.

Thresholds (calibrated on the parity set, README): without core refinement the v2r loss
error tracks ~eps * growth (topology 2140138500: growth 2.5e7 -> 5e-9, 6.9e9 -> 1.8e-7);
with the default 2 core-refinement steps the error stays at the refined-reference level up
to the largest growth seen (6.9e9).  GROWTH_MAX = 1e8 is therefore a conservative gate
(it flags 2140138500, the only topology of 35 screened above it); BACKWARD_MAX = 1e-12
(~10^4 eps) catches a static-pivot breakdown directly.  The screen samples 16 points plus
any given designs; it cannot cover an optimizer's whole trajectory, which is why the
default engine also refines every evaluation (fastobj.CORE_REFINE).
"""
from __future__ import annotations

import numpy as np

PIV_MIN = 0.0  # reported, not gated (see above)
GROWTH_MAX = 1e8
BACKWARD_MAX = 1e-12


def probe(problem):
    """jit-able z -> {setup: (max backward error of v2r, max ||x_v2r - x_dense|| / ||x_dense||)} over rows."""
    import jax
    import jax.numpy as jnp
    from jax import vmap

    import fastsim2 as F2
    import pipeline2 as P
    import sparselu as SL
    from differometor.utils import sigmoid_bounding

    bounds = problem.bounds
    setups = (("q", problem._q_arrays), ("ampl", problem._ampl_arrays), ("freq", problem._freq_arrays))

    def f(z):
        x = sigmoid_bounding(z, bounds)
        out = {}
        for name, a in setups:
            st = F2.setup_state(dict(a), x, "root")
            n = st["plan"].keep.size
            key = jax.random.PRNGKey(n)
            b = jax.random.normal(key, (n,)) + 1j * jax.random.normal(jax.random.split(key)[0], (n,))
            fac = F2.factor(st)
            xs = vmap(lambda fr: SL.solve(st["lu_plan"], fr, b, 0, F2.MODES["root"]))(fac)
            S = P.dense_schur(st["plan"], st["s"])
            xd = vmap(lambda m: jnp.linalg.solve(m, b))(S)
            res = jnp.einsum("rij,rj->ri", S, xs) - b
            snorm = jnp.max(jnp.sum(jnp.abs(S), axis=-1), axis=-1)  # inf-norm per row
            bwd = jnp.max(jnp.abs(res), axis=-1) / (snorm * jnp.max(jnp.abs(xs), axis=-1) + jnp.max(jnp.abs(b)))
            fwd = jnp.linalg.norm(xs - xd, axis=-1) / jnp.linalg.norm(xd, axis=-1)
            out[name] = (jnp.max(bwd), jnp.max(fwd))
        return out

    return f


def screen(problem, n_random=8, n_edge=8, x_points=None, seed=0, piv_min=PIV_MIN, growth_max=GROWTH_MAX,
           backward_max=BACKWARD_MAX):
    import jax
    import jax.numpy as jnp

    import fastobj  # noqa: F401  (paths, x64)
    import objective2 as O2

    rng = np.random.default_rng(seed)
    n = problem.n_params
    zs = [rng.normal(0, 2, n) for _ in range(n_random)]
    for _ in range(n_edge):
        z = rng.normal(0, 2, n)
        m = rng.random(n) < 0.5
        z[m] = rng.choice([-1, 1], m.sum()) * rng.uniform(15, 27, m.sum())
        zs.append(z)
    if x_points is not None:
        lo, hi = np.asarray(problem.bounds[0]), np.asarray(problem.bounds[1])
        for x in np.atleast_2d(np.asarray(x_points, float)):
            s = np.clip((x - lo) / (hi - lo), 1e-300, 1 - 1e-16)
            zs.append(np.log(s) - np.log1p(-s))
    f = jax.jit(O2.pivot_health(problem, "root"))
    pr = jax.jit(probe(problem))
    piv, growth, per, bwd, fwd = np.inf, 0.0, {}, 0.0, 0.0
    for z in zs:
        for b_, f_ in jax.device_get(pr(jnp.asarray(z))).values():
            bwd, fwd = max(bwd, float(b_)), max(fwd, float(f_))
        h = jax.device_get(f(jnp.asarray(z)))
        for k, (p, g) in h.items():
            p, g = float(p), float(g)
            piv, growth = min(piv, p), max(growth, g)
            q = per.setdefault(k, [np.inf, 0.0])
            q[0], q[1] = min(q[0], p), max(q[1], g)
    share = bool(O2.can_share_core(problem))
    ok = bool(np.isfinite(piv) and np.isfinite(growth) and np.isfinite(bwd) and piv >= piv_min
              and growth <= growth_max and bwd <= backward_max)
    return dict(ok=ok, share_core=share, min_rel_pivot=piv, max_growth=growth, backward=bwd, forward_vs_dense=fwd,
                per_setup=per, n_points=len(zs), piv_min=piv_min, growth_max=growth_max, backward_max=backward_max)
