"""Which carrier is right at ill-conditioned (saturated) points: LU, or LU + float64 refinement?

Ground truth: iterative refinement whose residual b - A x is computed EXACTLY (Python
Fractions from the float64 entries), corrections solved in float64.  This converges to the
solution of the float64-stored system whenever cond(A) * eps < ~1.
Reports cond(A) and the relative error of: jnp.linalg.solve (reference & fastsim carrier),
3-step float64 refinement (the 'refined reference'), vs the exact-residual truth, and the
resulting relative power errors (|carrier|^2).

    python carrier_truth.py SEED POINT_TAG [--parity runs/....jsonl]   (POINT_TAG e.g. edge0)
"""
import argparse
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fastobj  # noqa: E402,F401

import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

import cidx as C  # noqa: E402
import fastsim2 as F2  # noqa: E402
import linsys as L  # noqa: E402
import pipeline2 as P  # noqa: E402
import parity  # noqa: E402


def carrier_system(a, x):
    """F2.carrier_stage up to the dense [A | b] (rows R)."""
    from jax import lax, vmap
    from differometor.build import LINKING_FUNCTIONS
    p0 = a["parameters"]
    parameters = C.set_at(p0, L.static(a["optimized_parameter_indices"]),
                          C.take(x, L.static(a["optimized_value_indices"]))[None], 1)
    linked = C.take(parameters[0], L.static(a["linked_indices"]))
    outputs = vmap(lambda i, v: lax.switch(i, LINKING_FUNCTIONS, v))(a["linking_function_indices"], linked)
    parameters = C.set_at(parameters, L.static(a["indices_to_link"]), outputs[None], 1)
    parameters = F2._expand(parameters, a["carrier_changing_parameter_indices"], a["carrier_changing_values"])
    cm = L.static(a["carrier_matrix"])
    ep = L.make_entry_plan(a["carrier_function_input_indices"], a["carrier_function_indices"],
                           a["carrier_output_indices"], a["carrier_matrix_indices"], cm.shape,
                           L.static(a["carrier_changing_parameter_indices"]))
    w = P.eval_entries(ep, parameters)
    m = F2._flat_set(jnp.broadcast_to(jnp.asarray(cm), (w.shape[0], *cm.shape)), ep.rows, ep.cols, w)
    m = np.asarray(m)
    return m[:, :, :-1], m[:, :, -1]


def exact_residual(A, b, x):
    n = A.shape[0]
    Ar, Ai = [[Fraction(v) for v in row] for row in A.real], [[Fraction(v) for v in row] for row in A.imag]
    xr, xi = [Fraction(v) for v in x.real], [Fraction(v) for v in x.imag]
    nz = [np.nonzero(A[i])[0] for i in range(n)]
    out = np.empty(n, complex)
    for i in range(n):
        rr, ri = Fraction(b[i].real), Fraction(b[i].imag)
        for j in nz[i]:
            ar, ai = Ar[i][j], Ai[i][j]
            rr -= ar * xr[j] - ai * xi[j]
            ri -= ar * xi[j] + ai * xr[j]
        out[i] = complex(float(rr), float(ri))
    return out


def truth(A, b, iters=8):
    x = np.linalg.solve(A, b)
    for _ in range(iters):
        r = exact_residual(A, b, x)
        x = x + np.linalg.solve(A, r)
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("seed", type=int)
    ap.add_argument("point")
    a = ap.parse_args()
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    prob = UIFOProblem(size=3, topology_seed=a.seed)
    pts = {t: x for t, x, _ in parity.points_for(a.seed, prob, 2, 1, [])}
    x = jnp.asarray(pts[a.point])
    res = dict(seed=a.seed, point=a.point)
    for name, arr in (("q", prob._q_arrays), ("ampl", prob._ampl_arrays)):
        A, b = carrier_system(dict(arr), x)
        A, b = A[0], b[0]
        xs = np.asarray(jnp.linalg.solve(jnp.asarray(A), jnp.asarray(b)))
        xr = xs.copy()
        for _ in range(3):
            xr = xr + np.asarray(jnp.linalg.solve(jnp.asarray(A), jnp.asarray(b - A @ xr)))
        xt = truth(A, b)
        nt = np.linalg.norm(xt)
        pw = lambda v: np.abs(v) ** 2  # noqa: E731
        big = pw(xt) > 1e-6 * pw(xt).max()
        res[name] = dict(cond=float(np.linalg.cond(A)), n=A.shape[0],
                         lu_err=float(np.linalg.norm(xs - xt) / nt), refined_err=float(np.linalg.norm(xr - xt) / nt),
                         lu_power_rel_max=float(np.max(np.abs(pw(xs) - pw(xt))[big] / pw(xt)[big])),
                         refined_power_rel_max=float(np.max(np.abs(pw(xr) - pw(xt))[big] / pw(xt)[big])),
                         truth_backward=float(np.linalg.norm(exact_residual(A, b, xt)) / (np.linalg.norm(A) * nt)))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
