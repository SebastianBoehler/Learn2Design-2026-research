"""Reference and fast UIFO objectives in dfbench's unbounded (sigmoid) space.

``reference_objective(problem)`` is exactly what ``dfbench.core.objective.Objective``
evaluates in its default unbounded mode: ``problem.objective_function_aux``
applied to ``sigmoid_bounding(z, problem.bounds)``.

``fast_objective(problem)`` mirrors ``UIFOProblem._eval_core`` + ``_build_aux``
with ``fastsim.simulate_arrays``.  When the amplitude- and frequency-modulation
setups provably share their core signal matrix, one LU serves both.
"""

from __future__ import annotations

import jax
import jax.numpy as jnp
import numpy as np

from differometor.utils import calculate_powers, calculate_sensitivities, sigmoid_bounding

import fastsim as F

jax.config.update("jax_enable_x64", True)


def reference_objective(problem):
    bounds = problem.bounds

    def f(z):
        return problem.objective_function_aux(sigmoid_bounding(z, bounds))

    return f


def _core_signature(arrays, x):
    st = F.setup_state(dict(arrays), x)
    return st["plan"], np.asarray(jax.device_get(F.SC.dense_schur(st["plan"], st["s"])))


def can_share_core(problem, n_checks=3, seed=12345):
    """ampl/freq Schur blocks: identical structure and bitwise-identical values at random points."""
    rng = np.random.default_rng(seed)
    bounds = problem.bounds
    for _ in range(n_checks):
        x = sigmoid_bounding(jnp.asarray(rng.normal(0.0, 2.0, problem.n_params)), bounds)
        pa, ma = _core_signature(problem._ampl_arrays, x)
        pf, mf = _core_signature(problem._freq_arrays, x)
        same_plan = (pa.n == pf.n and np.array_equal(pa.keep, pf.keep)
                     and np.array_equal(pa.s_rows, pf.s_rows) and np.array_equal(pa.s_cols, pf.s_cols))
        if not (same_plan and np.array_equal(ma, mf)):
            return False
    return True


def fast_objective(problem, share_core=None):
    if share_core is None:
        share_core = can_share_core(problem)
    bounds = problem.bounds
    qa, aa, fa = dict(problem._q_arrays), dict(problem._ampl_arrays), dict(problem._freq_arrays)
    qm, am, fm = problem._q_metadata, problem._ampl_metadata, problem._freq_metadata

    def eval_core(x):
        sq, sa, sf = F.setup_state(qa, x), F.setup_state(aa, x), F.setup_state(fa, x)
        signal_q, noise_q = F.solve_signal_and_noise(sq, *F.factor(sq))
        if share_core:
            signal_a, signal_f = F.solve_signals_shared([sa, sf], *F.factor(sa))
        else:
            (signal_a,), (signal_f,) = (F.solve_signals_shared([s], *F.factor(s)) for s in (sa, sf))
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

    def f(z):
        powers, loss, penalty, violations = eval_core(sigmoid_bounding(z, bounds))
        return loss + penalty, problem._build_aux(powers, loss, penalty, violations)

    f.share_core = share_core
    return f


def refined_reference_objective(problem, steps=3):
    """Reference pipeline with ``steps`` rounds of float64 iterative refinement on every
    dense solve: same model, smaller rounding error.  Used as the accuracy yardstick."""
    import sys

    import differometor.simulate  # noqa: F401
    sim = sys.modules["differometor.simulate"]
    original = sim.solve
    bounds = problem.bounds

    def refined_solve(matrix, rhs):
        a, b = matrix.astype(jnp.complex128), rhs.astype(jnp.complex128)
        x = jnp.linalg.solve(a, b)
        for _ in range(steps):
            x = x + jnp.linalg.solve(a, b - a @ x)
        return x

    def f(z):
        sim.solve = refined_solve  # patched only while tracing this function
        try:
            powers, loss, penalty, violations = problem._eval_core(sigmoid_bounding(z, bounds))
        finally:
            sim.solve = original
        return loss + penalty, problem._build_aux(powers, loss, penalty, violations)

    return f
