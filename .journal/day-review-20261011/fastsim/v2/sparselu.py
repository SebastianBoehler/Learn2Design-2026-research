"""Static-pattern sparse LU with a level-scheduled numeric phase and a dense root block.

Build time (numpy, once per topology): a fill-reducing elimination order from the
sparsity pattern (minimum degree on the symmetrised graph), the exact structural fill
of P A P^T under that order, and a level schedule: pivot k depends on j < k when
L[k, j] or U[j, k] is structurally nonzero.  Pivots of one level are independent.
The trailing block that the fill makes completely dense (the root separator, m x m)
is split off: eliminating it pivot by pivot would add m sequential levels.

Run time (jax, fixed shapes, no data-dependent control flow): the sparse values live
in one flat vector over the filled pattern.  Each sparse level is one divide (L
columns by their pivot) and one scatter-add of rank-1 updates; the root block then
holds its Schur complement and gets a dense LU with partial pivoting.  Triangular
solves are level-scheduled pushes along L/U columns (rows for the transpose) around
one dense root solve.

Sparse pivots are static (never re-pivoted), so stability rests on this matrix family;
``pivot_stats`` reports the smallest |u_kk| and the growth.
"""

from __future__ import annotations

from dataclasses import dataclass

import jax
import jax.numpy as jnp
import numpy as np
from jax import lax
from jax._src.lax.linalg import lu_solve as _lu_solve


jax.config.update("jax_enable_x64", True)


# ------------------------------------------------------------------ symbolic phase
def min_degree_order(pattern):
    """Greedy minimum-degree order on the symmetrised graph (ties: lowest index)."""
    n = pattern.shape[0]
    g = pattern | pattern.T
    np.fill_diagonal(g, False)
    alive = np.ones(n, bool)
    order = []
    for _ in range(n):
        v = int(np.argmin(np.where(alive, g.sum(1), n + 1)))
        order.append(v)
        nb = np.nonzero(g[v])[0]
        g[np.ix_(nb, nb)] = True
        g[nb, nb] = False
        g[v, :] = False
        g[:, v] = False
        alive[v] = False
    return np.array(order, np.int64)


def symbolic_fill(pattern):
    """Structural fill of LU without pivoting (pattern already permuted, diagonal set)."""
    a = pattern.copy()
    for k in range(a.shape[0]):
        r = np.nonzero(a[k + 1:, k])[0] + k + 1
        c = np.nonzero(a[k, k + 1:])[0] + k + 1
        if r.size and c.size:
            a[np.ix_(r, c)] = True
    return a


def lu_flops(filled, upto=None):
    """Complex multiply-adds of eliminating pivots < upto (divides counted as 1)."""
    upto = filled.shape[0] if upto is None else upto
    return int(sum(filled[k + 1:, k].sum() * (1 + filled[k, k + 1:].sum()) for k in range(upto)))


def dense_tail(filled):
    """Largest m such that the trailing m x m block of the filled pattern is dense."""
    n, m = filled.shape[0], 1
    while m < n and filled[n - m - 1:, n - m - 1:].all():
        m += 1
    return m


@dataclass(frozen=True)
class LUPlan:
    n: int
    order: np.ndarray  # permuted position p holds original unknown order[p]
    nnz: int  # slots of the filled pattern
    entry_slot: np.ndarray  # slot of each input entry
    diag: np.ndarray  # (n,) slot of u_pp
    n0: int  # sparse pivots 0..n0-1, dense root n0..n-1
    root_slots: np.ndarray  # (m, m)
    factor_levels: tuple  # per level: (l_slots, l_pivot_diag, upd_target, upd_l, upd_u)
    fwd: tuple  # per level, L columns: (src, dst, slot)             L y = b
    bwd: tuple  # U12 push, then levels descending: (piv, src, dst, slot)   U x = y
    fwd_t: tuple  # per level, U rows: (piv, src, dst, slot)         U^T z = b
    bwd_t: tuple  # L21^T push, then levels descending: (src, dst, slot)    L^T x = z
    n_levels: int
    flops: int  # sparse phase + dense root (m^3/3)
    entry_map: np.ndarray = None  # (nnz+2,) slot -> input entry (pads: zero, one)
    ffactor: tuple = ()  # fused levels: (l_num, l_den, t_slot, t_l, t_d, t_u, out_map)
    fsolve: dict = None  # trans -> (pre ops, post ops); op: (piv, piv_d, dst, src, sl, sd, out_map)
    efactor: tuple = ()  # elementwise levels: (den, TL, TD, TU), each over all nnz+2 slots
    esolve: dict = None  # trans -> (pre, post); op: (pdiv, TS, CI) over all n+1 rows
    scoef: dict = None  # trans -> (TL, TD, offsets): all solve coefficients lu[TL] / lu[TD]


def _cat(v):
    return np.concatenate(v) if v else np.zeros(0, np.int64)


def make_lu_plan(n, rows, cols, order=None, root=None):
    """rows/cols: positions (original numbering) of the input entries (unique).
    root: dense root size (None = the fully filled trailing block, 0 = none)."""
    rows, cols = np.asarray(rows), np.asarray(cols)
    pat = np.zeros((n, n), bool)
    pat[rows, cols] = True
    np.fill_diagonal(pat, True)
    order = min_degree_order(pat) if order is None else np.asarray(order)
    pos = np.empty(n, np.int64)
    pos[order] = np.arange(n)
    filled = symbolic_fill(pat[np.ix_(order, order)])
    m = dense_tail(filled) if root is None else root
    m = m if m > 1 else 0
    n0 = n - m
    filled[n0:, n0:] = True
    slot = np.full((n, n), -1, np.int64)
    fr, fc = np.nonzero(filled)
    slot[fr, fc] = np.arange(fr.size)
    level = np.zeros(n, np.int64)
    for k in range(n0):
        dep = np.nonzero(filled[k, :k] | filled[:k, k])[0]
        level[k] = 1 + (level[dep].max() if dep.size else 0)
    n_levels = int(level.max()) if n0 else 0
    lower, upper = fr > fc, fr < fc
    in_root = (fr >= n0) & (fc >= n0)
    factor_levels, fwd, bwd, fwd_t, bwd_t = [], [], [], [], []
    for t in range(1, n_levels + 1):
        piv = np.nonzero((level == t) & (np.arange(n) < n0))[0]
        lm = lower & np.isin(fc, piv)
        l_slots = slot[fr[lm], fc[lm]]
        tg, ls, us, ds = [], [], [], []
        for j in piv:
            r = np.nonzero(filled[j + 1:, j])[0] + j + 1
            c = np.nonzero(filled[j, j + 1:])[0] + j + 1
            if r.size and c.size:
                rr, cc = np.repeat(r, c.size), np.tile(c, r.size)
                tg.append(slot[rr, cc]); ls.append(slot[rr, j]); us.append(slot[j, cc])
                ds.append(np.full(rr.size, slot[j, j]))
        factor_levels.append((l_slots, slot[fc[lm], fc[lm]], _cat(tg), _cat(ls), _cat(us), _cat(ds)))
        fwd.append((fc[lm], fr[lm], l_slots))
        um = upper & np.isin(fc, piv)
        bwd.append((piv, fc[um], fr[um], slot[fr[um], fc[um]]))
        ur = upper & np.isin(fr, piv)
        fwd_t.append((piv, fr[ur], fc[ur], slot[fr[ur], fc[ur]]))
        lr = lower & np.isin(fr, piv)
        bwd_t.append((fr[lr], fc[lr], slot[fr[lr], fc[lr]]))
    u12 = upper & (fc >= n0) & ~in_root
    l21 = lower & (fr >= n0) & ~in_root
    bwd.append((np.zeros(0, np.int64), fc[u12], fr[u12], slot[fr[u12], fc[u12]]))
    bwd_t.append((fr[l21], fc[l21], slot[fr[l21], fc[l21]]))
    entry_slot = slot[pos[rows], pos[cols]]
    assert (entry_slot >= 0).all()
    ridx = np.arange(n0, n)
    nnz, diag = int(fr.size), slot[np.arange(n), np.arange(n)]
    entry_map = np.full(nnz + 2, rows.size, np.int64)
    entry_map[entry_slot] = np.arange(rows.size)
    entry_map[nnz + 1] = rows.size + 1
    ff = tuple(_fuse_factor(nnz, *lv) for lv in factor_levels)
    bwd, bwd_t = bwd[::-1], bwd_t[::-1]
    lo, up = (lambda src, dst, sl: _fuse_solve(n, nnz, None, n0, src, dst, sl)), \
        (lambda src, dst, sl: _fuse_solve(n, nnz, diag, n0, src, dst, sl))
    fs = {0: ([lo(src, dst, sl) for src, dst, sl in fwd], [up(src, dst, sl) for _, src, dst, sl in bwd]),
          1: ([up(src, dst, sl) for _, src, dst, sl in fwd_t], [lo(src, dst, sl) for src, dst, sl in bwd_t])}
    ef = tuple(_full_factor(nnz, op) for op in ff)
    sco, es = {}, {}
    for k, (pre, post) in fs.items():
        ops = list(pre) + list(post)
        offs = np.cumsum([1] + [op[2].size for op in ops])  # coef[0] = 0 / 1 is the pad
        sco[k] = (_cat([[nnz]] + [op[2].ravel() for op in ops]), _cat([[nnz + 1]] + [op[3].ravel() for op in ops]), offs)
        full = [_full_solve(n, nnz, op, offs[i], 0) for i, op in enumerate(ops)]
        es[k] = (tuple(full[:len(pre)]), tuple(full[len(pre):]))
    return LUPlan(n, order, nnz, entry_slot, diag, n0, slot[np.ix_(ridx, ridx)], tuple(factor_levels),
                  tuple(fwd), tuple(bwd), tuple(fwd_t), tuple(bwd_t), n_levels,
                  lu_flops(filled, n0) + m**3 // 3, entry_map, ff, fs, ef, es, sco)


# ------------------------------------------------------------------ fused (gather-only) levels
def _ell(dst, cols, pads):
    """Group contributions by destination: unique dst (T,) and (T, K) padded columns."""
    dst = np.asarray(dst, np.int64)
    if dst.size == 0:
        return dst, [np.zeros((0, 1), np.int64) for _ in cols]
    u, inv, cnt = np.unique(dst, return_inverse=True, return_counts=True)
    srt = np.argsort(inv, kind="stable")
    rank = np.arange(dst.size) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    out = []
    for c, p in zip(cols, pads):
        mat = np.full((u.size, cnt.max()), p, np.int64)
        mat[inv[srt], rank] = np.asarray(c, np.int64)[srt]
        out.append(mat)
    return u, out


def _out_map(size, *written):
    m, off = np.arange(size), size
    for w in written:
        m[w] = off + np.arange(w.size)
        off += w.size
    return m


def _fuse_factor(nnz, l_slots, l_diag, tg, ls, us, ds):
    zero, one = nnz, nnz + 1
    t, (tl, td, tu) = _ell(tg, (ls, ds, us), (zero, one, zero))
    return l_slots, l_diag, t, tl, td, tu, _out_map(nnz + 2, l_slots, t)


def _fuse_solve(n, nnz, diag, n0, src, dst, sl):
    """x[dst] -= sum coef * x[src], coef = lu[sl] / d.  L pushes (diag None): d = 1.
    U pushes: d = u_dst,dst for sparse destinations (x is pre-scaled by 1/u there), so
    no level divides: U x = y  <=>  x_r = y_r / u_rr - sum_c (u_rc / u_rr) x_c."""
    dst = np.asarray(dst, np.int64)
    sd = np.full(dst.size, nnz + 1) if diag is None else np.where(dst < n0, diag[np.minimum(dst, n - 1)], nnz + 1)
    t, (ts, tl, td) = _ell(dst, (src, sl, sd), (n, nnz, nnz + 1))
    return t, ts, tl, td, _out_map(n + 1, t)


def _full_factor(nnz, op):
    """The fused level as one elementwise pass over all slots: a <- a / a[den] - sum a[TL] / a[TD] * a[TU]."""
    l_num, l_den, t, tl, td, tu, _ = op
    size, zero, one = nnz + 2, nnz, nnz + 1
    den = np.full(size, one, np.int32)
    den[l_num] = l_den
    k = tl.shape[1]
    TL, TD, TU = (np.full((size, k), p, np.int32) for p in (zero, one, zero))
    TL[t], TD[t], TU[t] = tl, td, tu
    return den, TL, TD, TU


def _full_solve(n, nnz, op, off, pad):
    """x <- x - sum coef[CI] * x[TS] over all n+1 rows (coef[pad] = 0)."""
    t, ts, tl, td, _ = op
    k = ts.shape[1]
    TS, CI = np.full((n + 1, k), n, np.int32), np.full((n + 1, k), pad, np.int32)
    TS[t] = ts
    CI[t] = off + np.arange(tl.size).reshape(tl.shape)
    return TS, CI


# ------------------------------------------------------------------ numeric phase (one matrix)
# Two equivalent level forms (identical arithmetic per written slot; unwritten slots get
# x / 1 - 0 = x exactly):
# * "concat": gather the T written slots, compute, and re-gather [old | new] (work ~ T K);
# * "elementwise": one pass over all slots with padded tables (work ~ nnz K, a single
#   loop fusion per level: preferred on GPU, where launches, not flops, dominate).
# "auto" picks elementwise on GPU, concat elsewhere.
def _mode(mode):
    return ("elementwise" if jax.default_backend() == "gpu" else "concat") if mode == "auto" else mode

# Each level is one gather-only pass: the new packed vector is gathered from
# [old | new values of this level], so XLA emits one fused kernel per level and no
# scatter.  Slot nnz holds 0 and slot nnz+1 holds 1 (padding).
def factor(plan: LUPlan, values, mode="auto"):
    """values (m_in,) -> (packed L\\U (nnz+2,), root LU (m, m), root perm (m,)).  vmap for batches."""
    v = jnp.concatenate([values, jnp.zeros(1, values.dtype), jnp.ones(1, values.dtype)])
    a = v[plan.entry_map]
    if _mode(mode) == "elementwise":
        for den, tl, td, tu in plan.efactor:
            a = a / a[den] - jnp.sum(a[tl] / a[td] * a[tu], axis=-1)
    else:
        for l_num, l_den, t, tl, td, tu, out in plan.ffactor:
            lv = a[l_num] / a[l_den]
            tv = a[t] - jnp.sum(a[tl] / a[td] * a[tu], axis=-1)
            a = jnp.concatenate([a, lv, tv])[out]
    if plan.root_slots.size:
        rlu, _, rperm = lax.linalg.lu(a[plan.root_slots])
    else:
        rlu, rperm = jnp.zeros((0, 0), a.dtype), jnp.zeros(0, jnp.int32)
    return a, rlu, rperm


def _run_e(ops, lu, coef, x, _offs=None, _base=0):
    for ts, ci in ops:
        x = x - jnp.sum(coef[ci][..., None] * x[ts], axis=1)
    return x


def _run(ops, lu, coef, x, offs, base):
    """x: (n+1, k) with a zero last row; coef: all coefficients, op i at offs[base+i]."""
    for i, (t, ts, tl, td, out) in enumerate(ops):
        c = coef[offs[base + i]:offs[base + i + 1]].reshape(tl.shape)
        tv = x[t] - jnp.sum(c[..., None] * x[ts], axis=1)
        x = jnp.concatenate([x, tv], 0)[out]
    return x


def solve(plan: LUPlan, factors, b, trans=0, mode="auto"):
    """Solve A x = b (trans 0), A^T x = b (1) or A^H x = b (2).  b: (n,) or (n, k)."""
    lu, rlu, rperm = factors
    lu = jnp.conj(lu) if trans == 2 else lu
    vec = b.ndim == 1
    x = b[plan.order][:, None] if vec else b[plan.order]
    x = jnp.concatenate([x, jnp.zeros((1, x.shape[1]), x.dtype)], 0)
    ew = _mode(mode) == "elementwise"
    pre, post = (plan.esolve if ew else plan.fsolve)[min(trans, 1)]
    tl, td, offs = plan.scoef[min(trans, 1)]
    coef = lu[tl] / lu[td]  # every L/U ratio of this solve, divided once
    run = _run_e if ew else _run
    n0, n = plan.n0, plan.n
    scale = np.full(n + 1, plan.nnz + 1, np.int32)
    scale[:n0] = plan.diag[:n0]
    if trans:  # U^T first: pre-scale sparse rows by 1/u_rr
        x = x / lu[scale][:, None]
    x = run(pre, lu, coef, x, offs, 0)
    if n0 < n:
        x = jnp.concatenate([x[:n0], _lu_solve(rlu, rperm, x[n0:n], trans), x[n:]], 0)
    if not trans:  # U last
        x = x / lu[scale][:, None]
    x = run(post, lu, coef, x, offs, len(pre))[np.argsort(plan.order)]
    return x[:, 0] if vec else x


def pivot_stats(plan: LUPlan, factors, values):
    """Static-pivot health: min |u_kk| / max|A| over sparse and root pivots, and
    growth max(|L\\U|) / max|A|."""
    lu, rlu, _ = factors
    amax = jnp.max(jnp.abs(values), axis=-1)
    piv = jnp.abs(lu[..., plan.diag[: plan.n0]])
    big = jnp.max(jnp.abs(lu[..., : plan.nnz]), axis=-1)
    if plan.n0 < plan.n:
        rd = jnp.abs(jnp.diagonal(rlu, axis1=-2, axis2=-1))
        piv = jnp.concatenate([piv, rd], axis=-1)
        big = jnp.maximum(big, jnp.max(jnp.abs(rlu), axis=(-2, -1)))
    return jnp.min(piv, axis=-1) / amax, big / amax
