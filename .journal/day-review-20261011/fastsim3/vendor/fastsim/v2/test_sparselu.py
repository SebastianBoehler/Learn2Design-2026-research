"""Unit test of sparselu on random sparse, diagonally weighted complex systems."""
import numpy as np, jax, jax.numpy as jnp
import sparselu as SL


def run(n=120, density=0.03, seed=0):
    rng = np.random.default_rng(seed)
    pat = rng.random((n, n)) < density
    np.fill_diagonal(pat, True)
    r, c = np.nonzero(pat)
    vals = rng.normal(size=r.size) + 1j * rng.normal(size=r.size)
    vals[r == c] += 4.0
    A = np.zeros((n, n), complex); A[r, c] = vals
    b = rng.normal(size=(n, 3)) + 1j * rng.normal(size=(n, 3))
    worst = 0.0
    for root in (None, 0, 30):
      for mode in ("concat", "elementwise"):
        plan = SL.make_lu_plan(n, r, c, root=root)
        f = jax.jit(lambda v: SL.factor(plan, v, mode))(jnp.asarray(vals))
        f0 = jax.jit(lambda v: SL.factor(plan, v, "concat"))(jnp.asarray(vals))
        assert all(np.array_equal(np.asarray(p), np.asarray(q)) for p, q in zip(f, f0)), "modes differ"
        for trans, M in ((0, A), (1, A.T), (2, A.conj().T)):
            for rhs in (b, b[:, 0]):
                x = np.asarray(SL.solve(plan, f, jnp.asarray(rhs), trans, mode))
                err = np.linalg.norm(x - np.linalg.solve(M, rhs)) / np.linalg.norm(np.linalg.solve(M, rhs))
                worst = max(worst, err)
        print(f"mode={mode} root={root} n0={plan.n0} levels={plan.n_levels} nnz={plan.nnz} flops={plan.flops}")
    print("worst rel err", worst)
    assert worst < 1e-12


if __name__ == "__main__":
    run(); run(n=200, density=0.015, seed=1)
