"""v2 fast UIFO objective (dfbench unbounded space); mirrors v1 ``fast_objective``.

Reference, refined reference and the ampl/freq sharing guard are imported from v1.
"""

from __future__ import annotations

import os
import sys

import jax
import jax.numpy as jnp

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from differometor.utils import calculate_powers, calculate_sensitivities, sigmoid_bounding  # noqa: E402

import fastsim2 as F2  # noqa: E402
import objective as O1  # noqa: E402
from objective import reference_objective, refined_reference_objective  # noqa: E402,F401

jax.config.update("jax_enable_x64", True)


def can_share_core(problem):
    """v1's build-time guard (structure + bitwise S at 3 points), cached per problem."""
    if not hasattr(problem, "_fastsim_share_core"):
        problem._fastsim_share_core = O1.can_share_core(problem)
    return problem._fastsim_share_core


def fast_objective(problem, share_core=None):
    """v1 objective (with the cached sharing guard)."""
    return O1.fast_objective(problem, can_share_core(problem) if share_core is None else share_core)


def fast_objective_v2(problem, kind="sparse", share_core=None):
    if share_core is None:
        share_core = can_share_core(problem)
    bounds = problem.bounds
    qa, aa, fa = dict(problem._q_arrays), dict(problem._ampl_arrays), dict(problem._freq_arrays)
    qm, am, fm = problem._q_metadata, problem._ampl_metadata, problem._freq_metadata

    def eval_core(x):
        sq, sa, sf = (F2.setup_state(d, x, kind) for d in (qa, aa, fa))
        signal_q, noise_q = F2.solve_signal_and_noise(sq, F2.factor(sq))
        if share_core:
            signal_a, signal_f = F2.solve_signals_shared([sa, sf], F2.factor(sa))
        else:
            (signal_a,), (signal_f,) = (F2.solve_signals_shared([s], F2.factor(s)) for s in (sa, sf))
        noise_q = noise_q.squeeze()
        unused = jnp.zeros_like(noise_q)
        results = [(sq["carrier"].T, signal_q.T, noise_q, *qm),
                   (sa["carrier"].T, signal_a.T, unused, *am),
                   (sf["carrier"].T, signal_f.T, unused, *fm)]
        sens = calculate_sensitivities(results, problem._sensitivity_function, problem._frequencies,
                                       problem._homodyne, problem._signal_floor)
        powers = calculate_powers(sq["carrier"].T, *qm)
        loss, penalty, violations = problem._calculate_loss(sens, problem._target_sensitivities, powers)
        return powers, loss, penalty, violations

    def f(z):
        powers, loss, penalty, violations = eval_core(sigmoid_bounding(z, bounds))
        return loss + penalty, problem._build_aux(powers, loss, penalty, violations)

    f.share_core = share_core
    f.kind = kind
    return f


def fast_objective_v2d(problem, share_core=None):
    return fast_objective_v2(problem, "dense", share_core)


def fast_objective_v2r(problem, share_core=None):
    return fast_objective_v2(problem, "root", share_core)


def fast_objective_v2c(problem, share_core=None):
    return fast_objective_v2(problem, "sparse_c", share_core)


def fast_objective_v2e(problem, share_core=None):
    return fast_objective_v2(problem, "sparse_e", share_core)


# v2 / v2r choose the sparse level form by backend (GPU: elementwise, CPU: concat);
# v2c / v2e force concat / elementwise.
IMPLS = {"reference": reference_objective, "v1": fast_objective, "v2": fast_objective_v2,
         "v2d": fast_objective_v2d, "v2r": fast_objective_v2r, "v2c": fast_objective_v2c, "v2e": fast_objective_v2e}


def pivot_health(problem, kind="sparse"):
    """jit-able z -> {setup: (min |u_kk| / max|S|, growth max|LU| / max|S|)} over all sweep rows."""
    bounds = problem.bounds
    setups = (("q", problem._q_arrays), ("ampl", problem._ampl_arrays), ("freq", problem._freq_arrays))

    def f(z):
        x = sigmoid_bounding(z, bounds)
        out = {}
        for name, a in setups:
            st = F2.setup_state(dict(a), x, kind)
            piv, growth = F2.SL.pivot_stats(st["lu_plan"], F2.factor(st), st["s"])
            out[name] = (jnp.min(piv), jnp.max(growth))
        return out

    return f
