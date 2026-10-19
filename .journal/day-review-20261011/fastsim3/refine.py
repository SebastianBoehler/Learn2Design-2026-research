"""Optional iterative refinement of fastsim2's Schur-core solves (S x = b, S^H y = c).

``core_refinement(steps)`` is a context manager that, while a fast eval_core is being
traced, swaps ``fastsim2.core_solve`` / ``core_solve_h`` for versions whose ``solve`` and
``transpose_solve`` run ``steps`` float64 refinement steps x += LU^{-1}(b - S x), using the
sparse matvec that ``lax.custom_linear_solve`` hands them (so the implicit-diff transposes
are refined too).  It corrects the static-pivot / root-LU solve error; it cannot correct
the rounding in *forming* S (the exact unit-pivot Schur products), which acts like an
O(eps) perturbation of S.
"""
from __future__ import annotations

import contextlib

import jax.numpy as jnp
from jax import lax

import cidx as C
import fastsim2 as F2


def _refined(sol, steps):
    def solve(matvec, b):
        x = sol(b)
        for _ in range(steps):
            x = x + sol(b - matvec(x))
        return x
    return solve


def make_core_solves(steps):
    def core_solve(st, f, s, b_k):
        plan = st["plan"]
        return lax.custom_linear_solve(
            lambda x: C.spmv(plan.s_rows, plan.s_cols, s, x, plan.keep.size), b_k,
            solve=_refined(F2._solver(st, f, 0), steps), transpose_solve=_refined(F2._solver(st, f, 1), steps))

    def core_solve_h(st, f, s, c_k):
        plan = st["plan"]
        conj_t = (lambda x: jnp.conj(F2._solver(st, f, 0)(jnp.conj(x))))
        return lax.custom_linear_solve(
            lambda x: C.spmv(plan.s_cols, plan.s_rows, jnp.conj(s), x, plan.keep.size), c_k,
            solve=_refined(F2._solver(st, f, 2), steps), transpose_solve=_refined(conj_t, steps))

    return core_solve, core_solve_h


@contextlib.contextmanager
def core_refinement(steps):
    if steps <= 0:
        yield
        return
    saved = F2.core_solve, F2.core_solve_h
    F2.core_solve, F2.core_solve_h = make_core_solves(steps)
    try:
        yield
    finally:
        F2.core_solve, F2.core_solve_h = saved
