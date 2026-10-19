"""fastsim v2r as a drop-in evaluation core for dfbench's UIFOProblem / Objective.

Design: the swap happens *below* the Objective.  ``install_fast_core(problem)`` sets an
instance attribute ``problem._eval_core`` (shadowing the class method) with the same
signature and return tuple ``(powers, loss, penalty, violations)`` in bounded x, then
calls ``problem._build_objective_function()``.  That re-creates the problem's own jitted
``objective_function`` / ``objective_function_aux`` (dfbench code, unchanged) around the
fast core.  The Objective is constructed afterwards, so its space mapping, logging,
budget clock, warmup, vmap_* methods, aux histories and ``set_penalty_fn`` (which calls
``_build_objective_function`` again and therefore keeps the fast core) are all dfbench's.

Kinds (``fastsim2``): "root" = v2r (static sparse LU + dense pivoted root block; default),
"sparse" = v2, "dense" = v2d (batched dense LU with partial pivoting: the safe fallback).
``kind="auto"`` runs the build-time health screen (``health.screen``) and uses "dense"
when the static sparse pivots are weak or the ampl/freq sharing check is inconclusive.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "vendor", "fastsim"), os.path.join(HERE, "vendor", "fastsim", "v2")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
os.environ.setdefault("MPLCONFIGDIR", os.path.join(HERE, ".mpl"))

import jax  # noqa: E402
import jax.numpy as jnp  # noqa: E402

jax.config.update("jax_enable_x64", True)

from differometor.utils import calculate_powers, calculate_sensitivities  # noqa: E402

import cidx as C  # noqa: E402
import fastsim2 as F2  # noqa: E402
import linsys as L  # noqa: E402
import objective2 as O2  # noqa: E402
import pipeline2 as P  # noqa: E402

KINDS = ("root", "sparse", "dense")
CARRIER_REFINE = 3  # float64 refinement steps on the carrier solve (0 = bitwise differometor carrier)
CORE_REFINE = 2  # refinement steps on the Schur-core solves (0 = plain v2r; README: weak topology 2140138500)


# ---------------------------------------------------------------- carrier with refinement
# fastsim2.carrier_stage solves the carrier exactly as differometor (one jnp.linalg.solve).
# That solve is norm-wise backward stable, but the loss can hinge on dark-port carrier
# amplitudes ~1e-18 of the largest one, whose componentwise error after plain LU reaches
# O(1) at saturated (high-finesse) points (README: seed 1428616627, loss error 1.5e-3 in
# differometor itself).  A few float64 refinement steps against the same LU fix it (they
# match a double-double-residual truth to 1e-16); cost: 3 triangular solves of N~300.
def carrier_stage(a, optimized_parameters, refine=CARRIER_REFINE):
    from jax import lax, vmap
    from differometor.build import LINKING_FUNCTIONS
    p0 = a["parameters"]
    parameters = C.set_at(p0, L.static(a["optimized_parameter_indices"]),
                          C.take(optimized_parameters, L.static(a["optimized_value_indices"]))[None], 1)
    linked = C.take(parameters[0], L.static(a["linked_indices"]))
    outputs = vmap(lambda i, x: lax.switch(i, LINKING_FUNCTIONS, x))(a["linking_function_indices"], linked)
    parameters = C.set_at(parameters, L.static(a["indices_to_link"]), outputs[None], 1)
    qhd = jnp.exp(1j * jnp.radians(C.take(parameters[0], L.static(a["qhd_parameter_indices"]))))
    parameters = F2._expand(parameters, a["carrier_changing_parameter_indices"], a["carrier_changing_values"])
    cm = L.static(a["carrier_matrix"])
    ep = L.make_entry_plan(a["carrier_function_input_indices"], a["carrier_function_indices"],
                           a["carrier_output_indices"], a["carrier_matrix_indices"], cm.shape,
                           L.static(a["carrier_changing_parameter_indices"]))
    w = P.eval_entries(ep, parameters)
    m = F2._flat_set(jnp.broadcast_to(jnp.asarray(cm), (w.shape[0], *cm.shape)), ep.rows, ep.cols, w)
    if refine <= 0:
        return parameters, qhd, vmap(jnp.linalg.solve)(m[:, :, :-1], m[:, :, -1])

    def refined(trans):
        def run(matvec, r, lu, perm):
            x = F2._lu_solve(lu, perm, r, trans)
            for _ in range(refine):
                x = x + F2._lu_solve(lu, perm, r - matvec(x), trans)
            return x
        return run

    def solve(A, b):
        # one LU (no derivative through it); implicit differentiation by custom_linear_solve:
        # the cotangent goes through the refined transpose solve, as jnp.linalg.solve does
        lu, _, perm = lax.linalg.lu(lax.stop_gradient(A))
        return lax.custom_linear_solve(lambda x: A @ x, b,
                                       solve=lambda mv, r: refined(0)(mv, r, lu, perm),
                                       transpose_solve=lambda vm, r: refined(1)(vm, r, lu, perm))
    return parameters, qhd, vmap(solve)(m[:, :, :-1], m[:, :, -1])


def setup_state(a, x, kind, carrier_refine=CARRIER_REFINE):
    """fastsim2.setup_state with the refined carrier."""
    parameters, qhd, carrier = carrier_stage(a, x, carrier_refine)
    parameters, plan, w = F2.signal_stage(a, parameters, carrier)
    u = P.u_values(plan, w)
    st = dict(a=a, parameters=parameters, qhd=qhd, carrier=carrier, plan=plan, w=w, u=u,
              s=P.s_values(plan, u), b=P.rhs(plan, w), kind=kind)
    st["lu_plan"] = None if kind == "dense" else F2.lu_plan(plan, kind)
    return st


def make_eval_core(problem, kind="root", share_core=None, carrier_refine=CARRIER_REFINE, core_refine=CORE_REFINE):
    """Fast replacement of ``UIFOProblem._eval_core``: x (bounded) -> (powers, loss, penalty, violations).
    Penalty function and targets are read from ``problem`` at trace time, as in dfbench."""
    assert kind in KINDS, kind
    if share_core is None:
        share_core = O2.can_share_core(problem)
    qa, aa, fa = dict(problem._q_arrays), dict(problem._ampl_arrays), dict(problem._freq_arrays)
    qm, am, fm = problem._q_metadata, problem._ampl_metadata, problem._freq_metadata

    import refine

    def eval_core(x):
        with refine.core_refinement(core_refine):  # trace-time swap of fastsim2's core solves
            return _eval(x)

    def _eval(x):
        sq, sa, sf = (setup_state(d, x, kind, carrier_refine) for d in (qa, aa, fa))
        signal_q, noise_q = F2.solve_signal_and_noise(sq, F2.factor(sq))
        if share_core:
            signal_a, signal_f = F2.solve_signals_shared([sa, sf], F2.factor(sa))
        else:
            (signal_a,), (signal_f,) = (F2.solve_signals_shared([s], F2.factor(s)) for s in (sa, sf))
        noise_q = noise_q.squeeze()
        unused = jnp.zeros_like(noise_q)  # ampl/freq noise is never read by sensitivity_qamplfreq_noise
        results = [(sq["carrier"].T, signal_q.T, noise_q, *qm),
                   (sa["carrier"].T, signal_a.T, unused, *am),
                   (sf["carrier"].T, signal_f.T, unused, *fm)]
        sens = calculate_sensitivities(results, problem._sensitivity_function, problem._frequencies,
                                       problem._homodyne, problem._signal_floor)
        powers = calculate_powers(sq["carrier"].T, *qm)
        loss, penalty, violations = problem._calculate_loss(sens, problem._target_sensitivities, powers)
        return powers, loss, penalty, violations

    eval_core.kind, eval_core.share_core, eval_core.carrier_refine = kind, bool(share_core), int(carrier_refine)
    eval_core.core_refine = int(core_refine)
    return eval_core


def install_fast_core(problem, kind="root", share_core=None, screen_kwargs=None, carrier_refine=CARRIER_REFINE,
                      core_refine=CORE_REFINE):
    """Swap the problem's evaluation core in place; returns an info dict (also stored on the problem)."""
    info = {"requested_kind": kind}
    if "_eval_core" in vars(problem):
        raise RuntimeError("fast core already installed on this problem")
    if kind == "auto":
        import health
        rep = health.screen(problem, **(screen_kwargs or {}))
        info["screen"] = rep
        kind = "root" if rep["ok"] else "dense"
        if share_core is None and not rep["share_core"]:
            share_core = False
    core = make_eval_core(problem, kind, share_core, carrier_refine, core_refine)
    info.update(kind=core.kind, share_core=core.share_core, carrier_refine=core.carrier_refine, core_refine=core.core_refine)
    problem._eval_core = core  # instance attribute shadows UIFOProblem._eval_core
    problem._build_objective_function()  # dfbench re-jits objective_function(_aux) around it
    problem._fastsim_info = info
    return info


def make_problem(topology_seed=None, fast=True, kind="root", share_core=None, carrier_refine=CARRIER_REFINE,
                 core_refine=CORE_REFINE, **problem_kwargs):
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    problem_kwargs.setdefault("size", 3)
    prob = UIFOProblem(topology_seed=topology_seed, **problem_kwargs)
    if fast:
        install_fast_core(prob, kind, share_core, carrier_refine=carrier_refine, core_refine=core_refine)
    return prob


def make_fast_objective(topology_seed, kind="root", share_core=None, problem_kwargs=None,
                        carrier_refine=CARRIER_REFINE, core_refine=CORE_REFINE, **objective_kwargs):
    """A genuine ``dfbench.Objective`` over ``UIFOProblem(size=3, topology_seed=...)`` whose
    evaluation core is fastsim v2 (``kind``; "root" = v2r).  ``objective_kwargs`` go to Objective."""
    from dfbench import Objective
    prob = make_problem(topology_seed, True, kind, share_core, carrier_refine, core_refine, **(problem_kwargs or {}))
    return Objective(prob, **objective_kwargs)
