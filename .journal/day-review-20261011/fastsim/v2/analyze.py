"""Sparsity analysis of the v1 Schur systems S (q and ampl) for one topology:
frequency dependence, fill/flops/levels of static orderings, and the static-pivot
sparse LU vs a refined dense solve.  Usage: python analyze.py [SEED]  -> results_analyze_SEED.json"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.dirname(HERE))
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(HERE), ".mpl"))
import numpy as np, jax, jax.numpy as jnp, scipy.linalg as sl, scipy.sparse as sp
from scipy.sparse.csgraph import reverse_cuthill_mckee
from differometor.utils import sigmoid_bounding
from dfbench.problems.uifo.uifo_problem import UIFOProblem
import fastsim as F  # v1
import sparselu as SL

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1491006541
prob = UIFOProblem(size=3, topology_seed=seed)
rng = np.random.default_rng(0)
rep = dict(seed=seed)
for name, a in (("q", prob._q_arrays), ("ampl", prob._ampl_arrays)):
    x = sigmoid_bounding(jnp.asarray(rng.normal(0, 2, prob.n_params)), prob.bounds)
    st = F.setup_state(dict(a), x)
    plan = st["plan"]
    nk = plan.keep.size
    sv = np.asarray(st["s"])
    fdep = np.abs(sv - sv[:1]).max(0) > 0
    pat = np.zeros((nk, nk), bool); pat[plan.s_rows, plan.s_cols] = True; np.fill_diagonal(pat, True)
    d = dict(n_full=plan.n, nk=nk, s_entries=int(sv.shape[1]), density=float(pat.mean()),
             fdep_entries=int(fdep.sum()),
             fdep_rows_or_cols=int(np.union1d(plan.s_rows[fdep], plan.s_cols[fdep]).size),
             dense_lu_cmuladds=int(nk**3 / 3))
    orders = {"natural": np.arange(nk), "rcm": reverse_cuthill_mckee(sp.csr_matrix(pat | pat.T), symmetric_mode=True)}
    for oname, o in orders.items():
        f = SL.symbolic_fill(pat[np.ix_(o, o)])
        d[oname] = dict(nnz_lu=int(f.sum()), cmuladds=SL.lu_flops(f))
    t = time.perf_counter(); lp = SL.make_lu_plan(nk, plan.s_rows, plan.s_cols); d["build_s"] = time.perf_counter() - t
    d["mindeg"] = dict(nnz_lu=lp.nnz, cmuladds=lp.flops, levels=lp.n_levels,
                       update_ops=int(sum(fl[2].size for fl in lp.factor_levels)))
    lu = jax.jit(jax.vmap(lambda v: SL.factor(lp, v)))(st["s"])
    piv, growth = SL.pivot_stats(lp, lu, st["s"])
    S = np.asarray(F.SC.dense_schur(plan, st["s"]))
    b = rng.normal(size=(nk,)) + 1j * rng.normal(size=(nk,))
    errs = {"sparse": [], "sparse_h": [], "dense": []}
    xs = jax.vmap(lambda l: SL.solve(lp, l, jnp.asarray(b)))(lu)
    xh = jax.vmap(lambda l: SL.solve(lp, l, jnp.asarray(b), trans=2))(lu)
    for fq in range(S.shape[0]):
        A = S[fq]
        for M, key, xx in ((A, "sparse", xs[fq]), (A.conj().T, "sparse_h", xh[fq])):
            xr = sl.solve(M, b)
            for _ in range(3): xr = xr + sl.solve(M, b - M @ xr)
            errs[key].append(np.linalg.norm(np.asarray(xx) - xr) / np.linalg.norm(xr))
            if key == "sparse":
                errs["dense"].append(np.linalg.norm(sl.solve(A, b) - xr) / np.linalg.norm(xr))
    d.update({f"{k}_err_max": float(max(v)) for k, v in errs.items()},
             min_pivot_rel=float(piv.min()), growth_max=float(growth.max()),
             cond_max=float(max(np.linalg.cond(S[i]) for i in (0, 25, 49))))
    rep[name] = d
    print(name, json.dumps(d), flush=True)
with open(os.path.join(HERE, f"results_analyze_{seed}.json"), "w") as fh:
    json.dump(rep, fh, indent=1)
