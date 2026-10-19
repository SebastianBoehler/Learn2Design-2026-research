"""High-accuracy ("truth") UIFO loss: the reference pipeline with every dense solve done
by iterative refinement whose residual b - A x is computed in double-double (Ogita-Rump-
Oishi Dot2 with Dekker TwoProduct, vectorised numpy), corrections in float64.  Converges
to the solution of the float64-stored systems whenever cond(A) * eps < ~1, unlike plain
float64 refinement (the 'refined reference'), whose residual has the same rounding as LU.

Value and gradient (custom_vjp around jax.pure_callback).  Used to adjudicate points where fast/ref and the
refined reference disagree.

    python truth.py SEED POINT_TAG [POINT_TAG ...]   (parity tags: rand0, edge0, design:TASK; or "designs")
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fastobj  # noqa: E402,F401

import jax  # noqa: E402
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

_SPLIT = 134217729.0  # 2^27 + 1


def _two_sum(a, b):
    s = a + b
    z = s - a
    return s, (a - (s - z)) + (b - z)


def _two_prod(a, b):
    p = a * b
    ah = _SPLIT * a; ah = ah - (ah - a); al = a - ah  # noqa: E702
    bh = _SPLIT * b; bh = bh - (bh - b); bl = b - bh  # noqa: E702
    return p, al * bl - (((p - ah * bh) - al * bh) - ah * bl)


def _dot2_residual(A, b, x):
    """b - A @ x for real A (N,M), b (N,K), x (M,K) in double-double, rounded."""
    s, c = b.copy(), np.zeros_like(b)
    for j in np.nonzero(np.any(A != 0, axis=0))[0]:
        p, e = _two_prod(np.broadcast_to(-A[:, j][:, None], b.shape), np.broadcast_to(x[j][None, :], b.shape))
        s, f = _two_sum(s, p)
        c += f + e
    return s + c


def residual(A, b, x):
    """complex b - A x in double-double (real embedding)."""
    ar, ai, xr, xi = A.real, A.imag, x.real, x.imag
    rr = _dot2_residual(np.concatenate([ar, -ai], 1), b.real, np.concatenate([xr, xi]))
    ri = _dot2_residual(np.concatenate([ai, ar], 1), b.imag, np.concatenate([xr, xi]))
    return rr + 1j * ri


def solve_np(A, B, iters=4):
    A, B = np.asarray(A, np.complex128), np.asarray(B, np.complex128)
    Af = A.reshape(-1, *A.shape[-2:])
    vec = B.ndim == A.ndim - 1
    Bf = B.reshape(-1, B.shape[-1]) if vec else B.reshape(-1, *B.shape[-2:])
    out = np.empty_like(Bf)
    for k in range(Af.shape[0]):
        a, bk = Af[k], Bf[k]
        cols = bk[:, None] if vec else bk
        xs = np.linalg.solve(a, cols)
        for _ in range(iters):
            r = residual(a, cols, xs)
            xs = xs + np.linalg.solve(a, r)
        out[k] = xs[:, 0] if vec else xs
    return out.reshape(B.shape)


def _truth_call(m, r):
    shape = jax.ShapeDtypeStruct(r.shape, jnp.complex128)
    return jax.pure_callback(solve_np, shape, m, r, vmap_method="broadcast_all")


@jax.custom_vjp
def truth_solve(matrix, rhs):
    """A^{-1} b with the double-double-residual solver; reverse mode through the adjoint
    system A^T bbar = ct solved the same way (JAX's convention for complex-linear maps:
    vjp = transpose of the jvp, no conjugation), Abar = -bbar x^T."""
    m, r = matrix.astype(jnp.complex128), rhs.astype(jnp.complex128)
    assert m.ndim == 2, m.shape  # differometor calls solve under vmap: (N, N) and (N,) / (N, K)
    return _truth_call(m, r)


def _ts_fwd(matrix, rhs):
    x = truth_solve(matrix, rhs)
    return x, (matrix.astype(jnp.complex128), x, jnp.zeros((), rhs.dtype), jnp.zeros((), matrix.dtype))


def _ts_bwd(res, ct):
    m, x, bdt, mdt = res
    bbar = _truth_call(m.T, ct.astype(jnp.complex128))
    abar = -(bbar[:, None] * x[None, :] if x.ndim == 1 else bbar @ x.T)
    return abar.astype(mdt.dtype), bbar.astype(bdt.dtype)


truth_solve.defvjp(_ts_fwd, _ts_bwd)


def truth_objective(prob):
    """x (bounded) -> (loss, aux) with every differometor solve replaced by truth_solve."""
    simmod = sys.modules["differometor.simulate"]

    def g(x):
        orig = simmod.solve
        simmod.solve = truth_solve
        try:
            powers, loss, pen, viol = type(prob)._eval_core(prob, x)
        finally:
            simmod.solve = orig
        return loss + pen, prob._build_aux(powers, loss, pen, viol)
    return jax.jit(jax.value_and_grad(g, has_aux=True))


def main():
    import differometor.simulate  # noqa: F401
    import parity
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    seed, tags = int(sys.argv[1]), sys.argv[2:]
    prob = UIFOProblem(size=3, topology_seed=seed)
    designs = [json.loads(l) for l in open(os.path.join(HERE, "designs", "designs.jsonl")) if l.strip()]
    designs = [d for d in designs if int(d["topology_seed"]) == seed]
    pts = {t: x for t, x, _ in parity.points_for(seed, prob, 2, 1, designs)}
    fns = parity.x_functions(prob, ["ref", "refin", "fast", "fastr"])
    tf = truth_objective(prob)
    if tags == ["designs"]:
        tags = [t for t in pts if t.startswith("design:")]
    for t in tags:
        x = jnp.asarray(pts[t])
        (lt, at), gt = jax.device_get(tf(x))
        row = dict(seed=seed, point=t, loss_truth=float(lt), feasible_truth=bool(at["is_feasible"]))
        for k, f in fns.items():
            (l, a), g = jax.device_get(f(x))
            row[f"{k}_vs_truth.loss_rel"] = float(abs(l - lt) / abs(lt))
            row[f"{k}_vs_truth.grad_rel"] = float(np.linalg.norm(g - gt) / np.linalg.norm(gt))
            row[f"{k}_vs_truth.feasible_equal"] = bool(a["is_feasible"] == at["is_feasible"])
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
