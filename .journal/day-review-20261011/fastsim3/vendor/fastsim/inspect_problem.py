"""Measure the reference workload: system sizes, sweep rows, updated entries, the
switch waste, LU sizes before/after elimination, and the cost of the reference
`update` (all-branch switch) vs grouped evaluation.  Usage: python inspect_problem.py [SEED]"""
import json, os, statistics, sys, time
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
import differometor.simulate  # noqa: F401
S = sys.modules["differometor.simulate"]
from differometor.components import FUNCTIONS
from differometor.utils import sigmoid_bounding
from dfbench.problems.uifo.uifo_problem import UIFOProblem
import fastsim as F, linsys as L


def timed(f, *a, reps=5):
    c = jax.jit(f).lower(*a).compile()
    jax.block_until_ready(c(*a)); ts = []
    for _ in range(reps):
        t = time.perf_counter(); jax.block_until_ready(c(*a)); ts.append(time.perf_counter() - t)
    ca = c.cost_analysis(); ca = ca[0] if isinstance(ca, (list, tuple)) else ca
    return statistics.median(ts), float(ca.get("flops", 0)), float(ca.get("bytes accessed", 0))


seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1491006541
prob = UIFOProblem(size=3, topology_seed=seed)
x = sigmoid_bounding(jnp.asarray(np.random.default_rng(0).normal(0, 2, prob.n_params)), prob.bounds)
report = dict(seed=seed, n_params=prob.n_params, n_frequencies=int(prob._frequencies.size), n_functions=len(FUNCTIONS),
              closure_type=type(prob._q_arrays["signal_function_indices"]).__name__)
for name, a in (("q", prob._q_arrays), ("ampl", prob._ampl_arrays), ("freq", prob._freq_arrays)):
    st = F.setup_state(dict(a), x)
    plan = st["plan"]
    d = dict(
        carrier_N=int(a["carrier_matrix"].shape[0]), carrier_rows=int(a["carrier_changing_values"].shape[1]),
        signal_N=int(a["signal_matrix"].shape[0]), signal_rows=int(st["w"].shape[0]),
        signal_component_evals=int(a["signal_function_indices"].shape[0]),
        signal_entries_updated=int(a["signal_matrix_indices"].shape[1]),
        signal_entries_carrier_scaled=int(a["signal_carrier_placing_indices"].shape[1]),
        signal_dynamic_entries=int(st["w"].shape[1]),
        signal_frequency_dependent_evals=int(np.isin(np.asarray(a["signal_function_input_indices"]),
                                                     np.asarray(a["signal_changing_parameter_indices"])).any(1).sum()),
        noise_entries=int(a["noise_system_matrix_indices"].shape[1]),
        eliminated_rows=int(plan.elim.size), schur_N=int(plan.keep.size), schur_nnz=int(plan.s_rows.size),
        function_counts={int(k): int(v) for k, v in zip(*np.unique(np.asarray(a["signal_function_indices"]), return_counts=True))},
    )
    d["switch_branch_evals_ref"] = d["signal_rows"] * d["signal_component_evals"] * len(FUNCTIONS)
    d["grouped_evals_fast"] = d["signal_frequency_dependent_evals"] * d["signal_rows"] + (d["signal_component_evals"] - d["signal_frequency_dependent_evals"])
    report[name] = d
    if name == "q":  # reference `update` (vmap over rows of vmap(switch)) vs grouped evaluation
        params = F._expand(F.carrier_stage(dict(a), x)[0], a["signal_changing_parameter_indices"], a["signal_changing_values"])
        ref_upd = lambda p: jax.vmap(S.update, in_axes=(0, None, None, None, None, None))(
            p, a["signal_matrix"], a["signal_function_input_indices"], a["signal_output_indices"],
            a["signal_matrix_indices"], a["signal_function_indices"])
        ep = L.make_entry_plan(a["signal_function_input_indices"], a["signal_function_indices"], a["signal_output_indices"],
                               a["signal_matrix_indices"], a["signal_matrix"].shape, F._changing(a))
        report["update_ref_s_flops_bytes"] = timed(ref_upd, params)
        report["update_ref_vjp_s_flops_bytes"] = timed(lambda p: jax.grad(lambda q: jnp.sum(jnp.abs(ref_upd(q)) ** 2).real)(p), params)
        report["update_grouped_s_flops_bytes"] = timed(lambda p: L.eval_entries(ep, p), params)
        report["update_grouped_vjp_s_flops_bytes"] = timed(lambda p: jax.grad(lambda q: jnp.sum(jnp.abs(L.eval_entries(ep, q)) ** 2).real)(p), params)
print(json.dumps(report, indent=1))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"results_inspect_{seed}.json"), "w") as fh:
    json.dump(report, fh, indent=1)
