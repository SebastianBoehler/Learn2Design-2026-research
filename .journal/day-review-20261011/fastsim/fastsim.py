"""Fast, numerically equivalent replacement for ``differometor.simulate.simulate``.

Changes against differometor 0.0.5 (same maths, different schedule):

1. Static grouping of component functions.  The reference evaluates
   ``vmap(lambda i, x: lax.switch(i, FUNCTIONS, x))`` with a *batched* index,
   which lowers to all 19 branches per entry per frequency plus a select.  Here
   ``function_indices`` are concrete numpy constants: each function runs only on
   its own entries, and entries that do not read a swept column are evaluated once.
2. No dense matrix rebuilds: [A | b] is described as static + sparse dynamic
   entries; carrier scaling and sideband conjugation are applied per entry.
3. Rows with an identity diagonal block (all source rows and a maximal set of
   mutually uncoupled propagation rows) are eliminated exactly, without division
   (``schur.py``); only the Schur complement is factorised.  One LU per system is
   reused for the signal solve, the adjoint A^H noise-weight solve and the noise
   covariance solve (stacked with the signal right-hand side).
4. Implicit differentiation through ``lax.custom_linear_solve`` with a sparse
   matvec: reverse mode yields cotangents only at dynamic entries, never dense
   N x N outer products per frequency.

``fast_simulate`` has the inputs and outputs of the reference ``simulate``; its
index/static arrays must be concrete (true in dfbench, which closes over them).
"""

from __future__ import annotations

import jax
import jax.numpy as jnp
import numpy as np
from jax import lax, vmap

from differometor.build import LINKING_FUNCTIONS
from differometor.components import F0, H_PLANCK, UNIT_VACUUM

import linsys as L
import schur as SC

jax.config.update("jax_enable_x64", True)


def _expand(array, indices, values):
    """Identical to differometor.simulate.expand_parameters."""
    tiled = jnp.tile(array, (values.shape[1], 1))
    row_indices = jnp.repeat(jnp.arange(values.shape[1]), len(indices))
    column_indices = jnp.tile(indices, values.shape[1])
    return tiled.at[row_indices, column_indices].set(values.T.flatten())


def _conj_mask(rows, cols, c):
    """Sideband blocks conjugated by the reference (applied after carrier scaling)."""
    b1 = (rows >= c) & (rows < 2 * c) & (cols >= c) & (cols < 2 * c)
    b2 = (rows >= 2 * c) & (cols < c)
    b3 = (rows >= c) & (rows < 2 * c) & (cols >= 2 * c)
    return b1 | b2 | b3


def _changing(a):
    return np.concatenate([L.static(a["carrier_changing_parameter_indices"]).ravel(),
                           L.static(a["signal_changing_parameter_indices"]).ravel()])


# --------------------------------------------------------------------------- stages
def carrier_stage(a, optimized_parameters):
    parameters = a["parameters"].at[[0], a["optimized_parameter_indices"]].set(
        optimized_parameters[a["optimized_value_indices"]])
    linked = parameters[0, a["linked_indices"]]
    outputs = vmap(lambda i, x: lax.switch(i, LINKING_FUNCTIONS, x))(a["linking_function_indices"], linked)
    parameters = parameters.at[[0], a["indices_to_link"]].set(outputs)
    qhd = jnp.exp(1j * jnp.radians(parameters[0, a["qhd_parameter_indices"]]))

    parameters = _expand(parameters, a["carrier_changing_parameter_indices"], a["carrier_changing_values"])
    cm = L.static(a["carrier_matrix"])
    ep = L.make_entry_plan(a["carrier_function_input_indices"], a["carrier_function_indices"],
                           a["carrier_output_indices"], a["carrier_matrix_indices"], cm.shape,
                           L.static(a["carrier_changing_parameter_indices"]))
    # The carrier system is small (one sweep row): assemble it densely and use the
    # reference solver so carrier powers (aux) match the reference bit for bit.
    w = L.eval_entries(ep, parameters)
    m = jnp.broadcast_to(jnp.asarray(cm), (w.shape[0], *cm.shape)).at[:, ep.rows, ep.cols].set(w)
    carrier = vmap(jnp.linalg.solve)(m[:, :, :-1], m[:, :, -1])
    return parameters, qhd, carrier


def signal_stage(a, parameters, carrier):
    """Returns expanded parameters, the reduced signal plan and dynamic values w (R, Mdyn)."""
    parameters = _expand(parameters, a["signal_changing_parameter_indices"], a["signal_changing_values"])
    sm = L.static(a["signal_matrix"])
    n, ncol = sm.shape
    ep = L.make_entry_plan(a["signal_function_input_indices"], a["signal_function_indices"],
                           a["signal_output_indices"], a["signal_matrix_indices"], sm.shape, _changing(a))
    place = L.static(a["signal_carrier_placing_indices"])
    p_rows, p_cols = place[0] % n, place[1] % ncol
    cidx = L.static(a["signal_carrier_indices"]).ravel()
    key = {(int(r), int(c)): i for i, (r, c) in enumerate(zip(ep.rows, ep.cols))}
    assert len(key) == len(ep.rows), "duplicate updated positions"
    extra = []
    for r, c in zip(p_rows, p_cols):
        if (int(r), int(c)) not in key:
            key[(int(r), int(c))] = len(ep.rows) + len(extra)
            extra.append((int(r), int(c)))
    extra = np.array(extra, dtype=np.int64).reshape(-1, 2)
    d_rows = np.concatenate([ep.rows, extra[:, 0]])
    d_cols = np.concatenate([ep.cols, extra[:, 1]])
    slot = np.array([key[(int(r), int(c))] for r, c in zip(p_rows, p_cols)], dtype=np.int64)
    assert np.unique(slot).size == slot.size, "duplicate placing positions"

    v = L.eval_entries(ep, parameters)
    rows = parameters.shape[0]
    w = jnp.concatenate([v, jnp.broadcast_to(jnp.asarray(sm[extra[:, 0], extra[:, 1]]), (rows, len(extra)))], 1)
    w = w.at[:, slot].set(-w[:, slot] * carrier[:, cidx])
    c = carrier.shape[1]
    conj = np.nonzero(_conj_mask(d_rows, d_cols, c))[0]
    w = w.at[:, conj].set(jnp.conj(w[:, conj]))
    rr, cc = np.meshgrid(np.arange(n), np.arange(ncol), indexing="ij")
    static = np.where(_conj_mask(rr, cc, c), np.conj(sm), sm)
    return parameters, SC.make_plan(static, d_rows, d_cols), w


def selections(a, qhd, carrier, rows):
    """Detector selection vectors with carrier weighting, (D, R, N) - as the reference."""
    nsv = lax.scatter_mul(
        a["noise_selection_vectors"], a["qhd_placing_indices"].reshape(-1, 3), qhd,
        lax.ScatterDimensionNumbers(update_window_dims=(), inserted_window_dims=(0, 1, 2),
                                    scatter_dims_to_operand_dims=(0, 1, 2)),
        unique_indices=True)
    nsv = jnp.tile(nsv, (1, carrier.shape[0], 1))
    cs = carrier.shape[1]
    upper = nsv.at[:, :, :cs].set(nsv[:, :, :cs] * carrier)
    lower = jnp.conjugate(upper[:, :, cs:2 * cs] * carrier)
    sel = upper.at[:, :, cs:2 * cs].set(lower)
    return jnp.broadcast_to(sel, (sel.shape[0], rows, sel.shape[2]))


def setup_state(a, optimized_parameters):
    """Everything up to (but excluding) the signal-system factorisation."""
    parameters, qhd, carrier = carrier_stage(a, optimized_parameters)
    parameters, plan, w = signal_stage(a, parameters, carrier)
    u = SC.u_values(plan, w)
    return dict(a=a, parameters=parameters, qhd=qhd, carrier=carrier, plan=plan, w=w,
                u=u, s=SC.s_values(plan, u), b=SC.rhs(plan, w))


def factor(state):
    return SC.factor(state["plan"], state["s"])


def solve_signal_and_noise(st, lu, perm):
    """Signal (R, N) and quantum noise (D, R) with one LU: one A^H solve for the
    detector weights, then one A solve stacking [signal rhs | noise sources]."""
    a, plan = st["a"], st["plan"]
    sel = selections(a, st["qhd"], st["carrier"], st["w"].shape[0])  # (D, R, N)
    nm = L.static(a["noise_matrix"])
    ep = L.make_entry_plan(a["noise_function_input_indices"], a["noise_function_indices"],
                           a["noise_output_indices"], a["noise_system_matrix_indices"], nm.shape, _changing(a))
    ns = np.array(nm, dtype=np.complex128)
    ns[ep.rows, ep.cols] = 0
    sr, sc = np.nonzero(ns)
    nv = L.eval_entries(ep, st["parameters"])  # (R, Mn) noise-source matrix entries

    def row(l, p, u, s, b, selr, nvr):
        c = selr.T  # (N, D)
        y_k = SC.core_solve_h(plan, l, p, s, SC.rhs_core_h(plan, u, c))
        weights = SC.expand_h(plan, u, y_k, c)
        sources = L.spmv(sr, sc, ns[sr, sc], weights, plan.n) + L.spmv(ep.rows, ep.cols, nvr, weights, plan.n)
        rhs = jnp.concatenate([b[:, None], sources], axis=1)  # (N, 1 + D)
        x = SC.expand(plan, u, SC.core_solve(plan, l, p, s, SC.rhs_core(plan, u, rhs)), rhs)
        return x[:, 0], x[:, 1:]

    signal, cov = vmap(row)(lu, perm, st["u"], st["s"], st["b"], jnp.swapaxes(sel, 0, 1), nv)
    tmp = jnp.sum(jnp.real(jnp.transpose(cov, (2, 0, 1)) * jnp.conjugate(sel)), axis=2)
    return signal, jnp.sqrt(2 * tmp * UNIT_VACUUM * H_PLANCK * F0 * 0.25)


def solve_signals_shared(states, lu, perm):
    """Signal solutions of several setups whose Schur block S is identical: one LU,
    one stacked solve.  Each setup keeps its own couplings A_KE / A_EK and rhs."""
    p0 = states[0]["plan"]

    def row(l, p, us, s0, bs):
        cols = [SC.rhs_core(st["plan"], u, b) for st, u, b in zip(states, us, bs)]
        x_k = SC.core_solve(p0, l, p, s0, jnp.stack(cols, axis=1))
        return [SC.expand(st["plan"], u, x_k[:, i], b) for i, (st, u, b) in enumerate(zip(states, us, bs))]

    return vmap(row)(lu, perm, [st["u"] for st in states], states[0]["s"], [st["b"] for st in states])


def simulate_arrays(a, optimized_parameters):
    """(carrier.T, signal.T, noise) for one built setup."""
    st = setup_state(a, optimized_parameters)
    lu, perm = factor(st)
    signal, noise = solve_signal_and_noise(st, lu, perm)
    return st["carrier"].T, signal.T, noise.squeeze()


def fast_simulate(**kwargs):
    """Drop-in for differometor.simulate.simulate: same keyword inputs, same outputs."""
    opt = kwargs.pop("optimized_parameters")
    return simulate_arrays(kwargs, opt)
