"""Run-time numerics of v1's grouped entries and Schur elimination, rewritten with
``cidx`` so that no complex128 scatter appears in the forward or the autodiff graph.

The static plans (``linsys.EntryPlan``, ``schur.SchurPlan``) and their build code are
v1's, unchanged; only the jax side is re-expressed.  Same arithmetic, same order of
operations per entry, so results match v1 to rounding.
"""

from __future__ import annotations

import os
import sys

import jax
import jax.numpy as jnp
import numpy as np
from jax import lax, vmap

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from differometor.components import FUNCTIONS  # noqa: E402

import cidx as C  # noqa: E402
from schur import SchurPlan  # noqa: E402,F401  (v1 plan)

jax.config.update("jax_enable_x64", True)


# ------------------------------------------------------------------ grouped entries
def eval_entries(plan, parameters):
    """As v1 linsys.eval_entries: values (R, M) of the updated entries."""
    r = parameters.shape[0]
    parts = []
    for g, ks, is_dep in plan.groups:
        x = C.take(parameters if is_dep else parameters[:1], plan.fii[ks], 1)
        y = vmap(vmap(FUNCTIONS[g]))(x)
        parts.append(jnp.broadcast_to(y, (r, *y.shape[1:])).reshape(r, -1))
    if not parts:
        return jnp.zeros((r, 0), jnp.complex128)
    return C.take(jnp.concatenate(parts, axis=1), plan.gather, 1)


# ------------------------------------------------------------------ Schur values (R rows)
def u_values(plan: SchurPlan, w):
    r = w.shape[0]
    return jnp.concatenate([jnp.broadcast_to(jnp.asarray(plan.u_static), (r, plan.u_static.size)),
                            C.take(w, plan.a_sel, 1)], 1)


def s_values(plan: SchurPlan, u):
    (dj, ds), (p1, p2, ps) = plan.direct, plan.product
    s = C.add_at(jnp.zeros((u.shape[0], plan.s_rows.size), u.dtype), ds, C.take(u, dj, 1), 1)
    return C.add_at(s, ps, -C.take(u, p1, 1) * C.take(u, p2, 1), 1)


def rhs(plan: SchurPlan, w):
    sel, rows = plan.b_dyn
    b = jnp.broadcast_to(jnp.asarray(plan.b_static), (w.shape[0], plan.n))
    return C.set_at(b, rows, C.take(w, sel, 1), 1) if rows.size else b


def dense_map(plan: SchurPlan):
    """Flat gather map for S^T: position (c, r) -> slot of S[r, c], or the zero pad."""
    nk = plan.keep.size
    m = np.full(nk * nk, plan.s_rows.size, np.int64)
    m[plan.s_cols * nk + plan.s_rows] = np.arange(plan.s_rows.size)
    return m


def dense_schur(plan: SchurPlan, s):
    """Dense S (R, nk, nk) by one gather (stop-gradient).  Built as S^T then swapped so
    LAPACK on CPU gets a column-major operand; on GPU the swap is one transpose."""
    s = lax.stop_gradient(s)
    r, nk = s.shape[0], plan.keep.size
    st = C.take(jnp.concatenate([s, jnp.zeros((r, 1), s.dtype)], 1), dense_map(plan), 1)
    return jnp.swapaxes(st.reshape(r, nk, nk), 1, 2)


# ------------------------------------------------------------------ per sweep row
def rhs_core(plan, u, b):
    j, k, e = plan.ke
    return C.take(b, plan.keep) - C.spmv(k, e, C.take(u, j), b, plan.keep.size)


def _merge(plan, x_k, x_e):
    """Full vector from its K and E parts (a permutation gather, no scatter)."""
    src = np.empty(plan.n, np.int64)
    src[plan.keep] = np.arange(plan.keep.size)
    src[plan.elim] = plan.keep.size + np.arange(plan.elim.size)
    return C.take(jnp.concatenate([x_k, x_e], 0), src)


def _ek_product(rows_e, cols_k, vals, x_k, plan):
    """(A_EK x_K) restricted to E rows, computed directly in E numbering."""
    epos = np.full(plan.n, -1, np.int64)
    epos[plan.elim] = np.arange(plan.elim.size)
    return C.spmv(epos[rows_e], cols_k, vals, x_k, plan.elim.size)


def expand(plan, u, x_k, b):
    """Full x from x_K: x_E = b_E - A_EK x_K."""
    j, e, k = plan.ek
    return _merge(plan, x_k, C.take(b, plan.elim) - _ek_product(e, k, C.take(u, j), x_k, plan))


def rhs_core_h(plan, u, c):
    j, e, k = plan.ek
    return C.take(c, plan.keep) - C.spmv(k, e, jnp.conj(C.take(u, j)), c, plan.keep.size)


def expand_h(plan, u, y_k, c):
    """Full y from y_K: y_E = c_E - A_KE^H y_K."""
    j, k, e = plan.ke
    return _merge(plan, y_k, C.take(c, plan.elim) - _ek_product(e, k, jnp.conj(C.take(u, j)), y_k, plan))
