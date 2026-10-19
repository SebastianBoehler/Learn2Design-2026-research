"""Exact block elimination of unit-pivot rows, then one dense LU of the Schur complement.

Every interferometer row reads ``x_i - sum_j t_ij x_j = b_i`` (static unit diagonal).
A set E of rows whose block A_EE is the identity (static unit diagonal, no static or
dynamic coupling between E rows) is eliminated without any division:

    A = [[A_KK, A_KE], [A_EK, I]]
    S = A_KK - A_KE A_EK,        S x_K = b_K - A_KE b_E,     x_E = b_E - A_EK x_K
    S^H y_K = c_K - A_EK^H c_E,  y_E = c_E - A_KE^H y_K               (adjoint)

Source rows (x_s = b_s) are the special case A_EK = 0.  S keeps its sparse
description (entries s, positions s_rows/s_cols) for the implicit-diff matvec and
is assembled densely only as the (stop-gradient) LU input.
"""

from __future__ import annotations

from dataclasses import dataclass

import jax
import jax.numpy as jnp
import numpy as np
from jax import lax
from jax._src.lax.linalg import lu_solve as _lu_solve

from linsys import spmv

jax.config.update("jax_enable_x64", True)


@dataclass(frozen=True)
class SchurPlan:
    n: int
    keep: np.ndarray  # K (original indices)
    elim: np.ndarray  # E
    u_static: np.ndarray  # static nonzero values of A (first part of u)
    a_sel: np.ndarray  # dynamic A entries: indices into w (second part of u)
    s_rows: np.ndarray  # Schur entries (K numbering)
    s_cols: np.ndarray
    direct: tuple  # (u_idx, s_slot)
    product: tuple  # (u_idx_KE, u_idx_EK, s_slot): s -= u1 * u2
    ke: tuple  # (u_idx, k (K numbering), e (full))
    ek: tuple  # (u_idx, e (full), k (K numbering))
    b_static: np.ndarray
    b_dyn: tuple  # (w_idx, row)


def make_plan(static_aug, d_rows, d_cols, eliminate=True):
    st = np.array(static_aug, dtype=np.complex128)
    n = st.shape[0]
    st[d_rows, d_cols] = 0
    sa = st[:, :n]
    in_a = d_cols < n
    sr, sc = np.nonzero(sa)
    a_sel = np.nonzero(in_a)[0]
    u_rows = np.concatenate([sr, d_rows[a_sel]])
    u_cols = np.concatenate([sc, d_cols[a_sel]])
    structure = np.zeros((n, n), bool)
    structure[u_rows, u_cols] = True
    dyn_diag = np.zeros(n, bool)
    dyn_diag[d_rows[a_sel][d_rows[a_sel] == d_cols[a_sel]]] = True
    off = structure.copy()
    np.fill_diagonal(off, False)
    cand = [i for i in range(n) if eliminate and sa[i, i] == 1 and not dyn_diag[i]]
    cand.sort(key=lambda i: (off[i].any(), i))  # pure source rows first
    in_e = np.zeros(n, bool)
    for i in cand:
        if not (off[i, in_e].any() or off[in_e, i].any()):
            in_e[i] = True
    keep, elim = np.nonzero(~in_e)[0], np.nonzero(in_e)[0]
    kpos = np.full(n, -1)
    kpos[keep] = np.arange(keep.size)
    rk, ck = ~in_e[u_rows], ~in_e[u_cols]
    j_kk, j_ke, j_ek = np.nonzero(rk & ck)[0], np.nonzero(rk & ~ck)[0], np.nonzero(~rk & ck)[0]
    p1, p2 = [], []
    for e in elim:  # pairs (k, e) x (e, k')
        a = j_ke[u_cols[j_ke] == e]
        b = j_ek[u_rows[j_ek] == e]
        p1.extend(np.repeat(a, b.size))
        p2.extend(np.tile(b, a.size))
    p1, p2 = np.array(p1, np.int64), np.array(p2, np.int64)
    targets = np.concatenate([np.stack([kpos[u_rows[j_kk]], kpos[u_cols[j_kk]]], 1),
                              np.stack([kpos[u_rows[p1]], kpos[u_cols[p2]]], 1)]).reshape(-1, 2)
    slots, slot_of = np.unique(targets, axis=0, return_inverse=True)
    slot_of = slot_of.ravel()
    b_sel = np.nonzero(~in_a)[0]
    return SchurPlan(
        n, keep, elim, sa[sr, sc], a_sel, slots[:, 0], slots[:, 1],
        (j_kk, slot_of[: j_kk.size]), (p1, p2, slot_of[j_kk.size:]),
        (j_ke, kpos[u_rows[j_ke]], u_cols[j_ke]), (j_ek, u_rows[j_ek], kpos[u_cols[j_ek]]),
        st[:, n], (b_sel, d_rows[b_sel]),
    )


# ------------------------------------------------------------------ batched values (R rows)
def u_values(plan: SchurPlan, w):
    r = w.shape[0]
    return jnp.concatenate([jnp.broadcast_to(jnp.asarray(plan.u_static), (r, plan.u_static.size)), w[:, plan.a_sel]], 1)


def s_values(plan: SchurPlan, u):
    (dj, ds), (p1, p2, ps) = plan.direct, plan.product
    s = jnp.zeros((u.shape[0], plan.s_rows.size), u.dtype).at[:, ds].add(u[:, dj])
    return s.at[:, ps].add(-u[:, p1] * u[:, p2])


def rhs(plan: SchurPlan, w):
    sel, rows = plan.b_dyn
    return jnp.broadcast_to(jnp.asarray(plan.b_static), (w.shape[0], plan.n)).at[:, rows].set(w[:, sel])


def dense_schur(plan: SchurPlan, s):
    """Dense S (R, nk, nk), stop-gradient.  Point scatter into S^T + axis swap gives
    LAPACK its column-major operand without batch-minor relayout copies on XLA:CPU."""
    s = lax.stop_gradient(s)
    r, nk = s.shape[0], plan.keep.size
    bidx = np.repeat(np.arange(r), plan.s_rows.size)
    st = jnp.zeros((r, nk, nk), s.dtype)
    st = st.at[bidx, np.tile(plan.s_cols, r), np.tile(plan.s_rows, r)].set(s.reshape(-1))
    return jnp.swapaxes(st, 1, 2)


def factor(plan: SchurPlan, s):
    lu, _, perm = lax.linalg.lu(dense_schur(plan, s))
    return lu, perm


# ------------------------------------------------------------------ per sweep row
def rhs_core(plan, u, b):
    """b_K - A_KE b_E   (b: (n,) or (n, k))."""
    j, k, e = plan.ke
    return b[plan.keep] - spmv(k, e, u[j], b, plan.keep.size)


def expand(plan, u, x_k, b):
    """Full x from x_K: x_E = b_E - A_EK x_K."""
    j, e, k = plan.ek
    x = jnp.zeros((plan.n, *x_k.shape[1:]), x_k.dtype).at[plan.keep].set(x_k)
    return x.at[plan.elim].set(b[plan.elim] - spmv(e, k, u[j], x_k, plan.n)[plan.elim])


def core_solve(plan, lu, perm, s, b_k):
    return lax.custom_linear_solve(
        lambda x: spmv(plan.s_rows, plan.s_cols, s, x, plan.keep.size), b_k,
        solve=lambda _, x: _lu_solve(lu, perm, x, 0),
        transpose_solve=lambda _, x: _lu_solve(lu, perm, x, 1))


def rhs_core_h(plan, u, c):
    """c_K - A_EK^H c_E."""
    j, e, k = plan.ek
    return c[plan.keep] - spmv(k, e, jnp.conj(u[j]), c, plan.keep.size)


def expand_h(plan, u, y_k, c):
    """Full y from y_K: y_E = c_E - A_KE^H y_K."""
    j, k, e = plan.ke
    y = jnp.zeros((plan.n, *y_k.shape[1:]), y_k.dtype).at[plan.keep].set(y_k)
    return y.at[plan.elim].set(c[plan.elim] - spmv(e, k, jnp.conj(u[j]), y_k, plan.n)[plan.elim])


def core_solve_h(plan, lu, perm, s, c_k):
    return lax.custom_linear_solve(
        lambda x: spmv(plan.s_cols, plan.s_rows, jnp.conj(s), x, plan.keep.size), c_k,
        solve=lambda _, x: _lu_solve(lu, perm, x, 2),
        transpose_solve=lambda _, x: jnp.conj(_lu_solve(lu, perm, jnp.conj(x), 0)))
