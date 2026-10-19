"""fastsim v2: v1's schedule, GPU-safe indexing, and a choice of core factorisation.

Same model and schedule as v1 (grouped entries, sparse [A | b], exact unit-pivot
elimination to the Schur system S, one factorisation reused by three solves,
ampl/freq core sharing, implicit differentiation with a sparse matvec).  Changes:

1. No complex128 scatter anywhere, forward or autodiff (``cidx``): XLA:GPU turns
   scatters of >64-bit elements into a serial loop over the indices, which is what
   made v1 slow on GPU (its dense-S assembly alone scattered 69k points one by one).
2. ``kind`` selects the factorisation of S:
   * "dense"  - batched dense LU with partial pivoting (cuSOLVER/LAPACK getrf), as v1;
   * "sparse" - static-pattern sparse LU (``sparselu``): min-degree order computed once
     per topology, level-scheduled numeric phase, no pivoting, no custom calls;
   * "root"   - sparse levels plus a dense, partially pivoted LU of the fully filled
     root separator block (fewer sequential levels).
   "sparse_c"/"sparse_e" force the level form of ``sparselu`` (concat / elementwise);
   "sparse" and "root" pick elementwise on GPU and concat on CPU.
"""

from __future__ import annotations

import os
import sys

import jax
import jax.numpy as jnp
import numpy as np
from jax import lax, vmap
from jax._src.lax.linalg import lu_solve as _lu_solve

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from differometor.build import LINKING_FUNCTIONS  # noqa: E402
from differometor.components import F0, H_PLANCK, UNIT_VACUUM  # noqa: E402

import cidx as C  # noqa: E402
import fastsim as F1  # noqa: E402  (v1: static helpers only)
import linsys as L  # noqa: E402
import pipeline2 as P  # noqa: E402
import schur as SC  # noqa: E402
import sparselu as SL  # noqa: E402

jax.config.update("jax_enable_x64", True)
KINDS = ("dense", "sparse", "root", "sparse_c", "sparse_e")
MODES = {"sparse": "auto", "root": "auto", "sparse_c": "concat", "sparse_e": "elementwise"}
_LU_PLANS = {}


def _flat_set(m, rows, cols, vals):
    """m (R, a, b) with m[:, rows, cols] = vals (last write wins on duplicates)."""
    r, a, b = m.shape
    flat = np.asarray(rows) * b + np.asarray(cols)
    _, last = np.unique(flat[::-1], return_index=True)
    keep = np.sort(flat.size - 1 - last)
    return C.set_at(m.reshape(r, a * b), flat[keep], C.take(vals, keep, 1), 1).reshape(r, a, b)


def _expand(array, indices, values):
    """differometor.simulate.expand_parameters without scatter."""
    tiled = jnp.tile(array, (values.shape[1], 1))
    return C.set_at(tiled, L.static(indices), values.T, 1)


# --------------------------------------------------------------------------- stages
def carrier_stage(a, optimized_parameters):
    p0 = a["parameters"]
    parameters = C.set_at(p0, L.static(a["optimized_parameter_indices"]),
                          C.take(optimized_parameters, L.static(a["optimized_value_indices"]))[None], 1)
    linked = C.take(parameters[0], L.static(a["linked_indices"]))
    outputs = vmap(lambda i, x: lax.switch(i, LINKING_FUNCTIONS, x))(a["linking_function_indices"], linked)
    parameters = C.set_at(parameters, L.static(a["indices_to_link"]), outputs[None], 1)
    qhd = jnp.exp(1j * jnp.radians(C.take(parameters[0], L.static(a["qhd_parameter_indices"]))))
    parameters = _expand(parameters, a["carrier_changing_parameter_indices"], a["carrier_changing_values"])
    cm = L.static(a["carrier_matrix"])
    ep = L.make_entry_plan(a["carrier_function_input_indices"], a["carrier_function_indices"],
                           a["carrier_output_indices"], a["carrier_matrix_indices"], cm.shape,
                           L.static(a["carrier_changing_parameter_indices"]))
    w = P.eval_entries(ep, parameters)
    m = _flat_set(jnp.broadcast_to(jnp.asarray(cm), (w.shape[0], *cm.shape)), ep.rows, ep.cols, w)
    carrier = vmap(jnp.linalg.solve)(m[:, :, :-1], m[:, :, -1])  # as the reference
    return parameters, qhd, carrier


def signal_stage(a, parameters, carrier):
    parameters = _expand(parameters, a["signal_changing_parameter_indices"], a["signal_changing_values"])
    sm = L.static(a["signal_matrix"])
    n, ncol = sm.shape
    ep = L.make_entry_plan(a["signal_function_input_indices"], a["signal_function_indices"],
                           a["signal_output_indices"], a["signal_matrix_indices"], sm.shape, F1._changing(a))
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
    v = P.eval_entries(ep, parameters)
    rows = parameters.shape[0]
    w = jnp.concatenate([v, jnp.broadcast_to(jnp.asarray(sm[extra[:, 0], extra[:, 1]]), (rows, len(extra)))], 1)
    w = C.set_at(w, slot, -C.take(w, slot, 1) * C.take(carrier, cidx, 1), 1)
    c = carrier.shape[1]
    conj = np.nonzero(F1._conj_mask(d_rows, d_cols, c))[0]
    w = C.set_at(w, conj, jnp.conj(C.take(w, conj, 1)), 1)
    rr, cc = np.meshgrid(np.arange(n), np.arange(ncol), indexing="ij")
    static = np.where(F1._conj_mask(rr, cc, c), np.conj(sm), sm)
    return parameters, SC.make_plan(static, d_rows, d_cols), w


def selections(a, qhd, carrier, rows):
    """Detector selection vectors with carrier weighting, (D, R, N), as the reference."""
    nsv = a["noise_selection_vectors"]
    pl = L.static(a["qhd_placing_indices"]).reshape(-1, 3)
    flat = np.ravel_multi_index(pl.T, nsv.shape)
    factor = C.set_at(jnp.ones(nsv.size, jnp.result_type(nsv, qhd)), flat, qhd).reshape(nsv.shape)
    nsv = jnp.tile(nsv * factor, (1, carrier.shape[0], 1))
    cs = carrier.shape[1]
    upper0 = nsv[:, :, :cs] * carrier
    lower = jnp.conjugate(nsv[:, :, cs:2 * cs] * carrier)
    sel = jnp.concatenate([upper0, lower, nsv[:, :, 2 * cs:]], axis=2)
    return jnp.broadcast_to(sel, (sel.shape[0], rows, sel.shape[2]))


def lu_plan(plan, kind):
    kind = "root" if kind == "root" else "sparse"
    key = (kind, plan.keep.size, plan.s_rows.tobytes(), plan.s_cols.tobytes())
    if key not in _LU_PLANS:
        _LU_PLANS[key] = SL.make_lu_plan(plan.keep.size, plan.s_rows, plan.s_cols, root=None if kind == "root" else 0)
    return _LU_PLANS[key]


def setup_state(a, optimized_parameters, kind="sparse"):
    parameters, qhd, carrier = carrier_stage(a, optimized_parameters)
    parameters, plan, w = signal_stage(a, parameters, carrier)
    u = P.u_values(plan, w)
    st = dict(a=a, parameters=parameters, qhd=qhd, carrier=carrier, plan=plan, w=w, u=u,
              s=P.s_values(plan, u), b=P.rhs(plan, w), kind=kind)
    st["lu_plan"] = None if kind == "dense" else lu_plan(plan, kind)
    return st


# --------------------------------------------------------------------------- factor / solve
def factor(st):
    """Per sweep row factors of S (stop-gradient input)."""
    if st["kind"] == "dense":
        lu, _, perm = lax.linalg.lu(P.dense_schur(st["plan"], st["s"]))
        return lu, perm
    lp = st["lu_plan"]
    mode = MODES[st["kind"]]
    return vmap(lambda v: SL.factor(lp, v, mode))(lax.stop_gradient(st["s"]))


def _solver(st, f, trans):
    if st["kind"] == "dense":
        return lambda x: _lu_solve(f[0], f[1], x, trans)
    return lambda x: SL.solve(st["lu_plan"], f, x, trans, MODES[st["kind"]])


def core_solve(st, f, s, b_k):
    plan = st["plan"]
    return lax.custom_linear_solve(
        lambda x: C.spmv(plan.s_rows, plan.s_cols, s, x, plan.keep.size), b_k,
        solve=lambda _, x: _solver(st, f, 0)(x), transpose_solve=lambda _, x: _solver(st, f, 1)(x))


def core_solve_h(st, f, s, c_k):
    plan = st["plan"]
    return lax.custom_linear_solve(
        lambda x: C.spmv(plan.s_cols, plan.s_rows, jnp.conj(s), x, plan.keep.size), c_k,
        solve=lambda _, x: _solver(st, f, 2)(x),
        transpose_solve=lambda _, x: jnp.conj(_solver(st, f, 0)(jnp.conj(x))))


def solve_signal_and_noise(st, fac):
    """One A^H solve for detector weights, one A solve with [signal | noise sources]."""
    a, plan = st["a"], st["plan"]
    sel = selections(a, st["qhd"], st["carrier"], st["w"].shape[0])
    nm = L.static(a["noise_matrix"])
    ep = L.make_entry_plan(a["noise_function_input_indices"], a["noise_function_indices"],
                           a["noise_output_indices"], a["noise_system_matrix_indices"], nm.shape, F1._changing(a))
    ns = np.array(nm, dtype=np.complex128)
    ns[ep.rows, ep.cols] = 0
    sr, sc = np.nonzero(ns)
    nv = P.eval_entries(ep, st["parameters"])

    def row(f, u, s, b, selr, nvr):
        c = selr.T
        y_k = core_solve_h(st, f, s, P.rhs_core_h(plan, u, c))
        weights = P.expand_h(plan, u, y_k, c)
        sources = C.spmv(sr, sc, ns[sr, sc], weights, plan.n) + C.spmv(ep.rows, ep.cols, nvr, weights, plan.n)
        rhs = jnp.concatenate([b[:, None], sources], axis=1)
        x = P.expand(plan, u, core_solve(st, f, s, P.rhs_core(plan, u, rhs)), rhs)
        return x[:, 0], x[:, 1:]

    signal, cov = vmap(row)(fac, st["u"], st["s"], st["b"], jnp.swapaxes(sel, 0, 1), nv)
    tmp = jnp.sum(jnp.real(jnp.transpose(cov, (2, 0, 1)) * jnp.conjugate(sel)), axis=2)
    return signal, jnp.sqrt(2 * tmp * UNIT_VACUUM * H_PLANCK * F0 * 0.25)


def solve_signals_shared(states, fac):
    """Several setups with identical S: one factorisation, one stacked solve."""
    s0 = states[0]

    def row(f, us, s, bs):
        cols = [P.rhs_core(st["plan"], u, b) for st, u, b in zip(states, us, bs)]
        x_k = core_solve(s0, f, s, jnp.stack(cols, axis=1))
        return [P.expand(st["plan"], u, x_k[:, i], b) for i, (st, u, b) in enumerate(zip(states, us, bs))]

    return vmap(row)(fac, [st["u"] for st in states], s0["s"], [st["b"] for st in states])


def simulate_arrays(a, optimized_parameters, kind="sparse"):
    st = setup_state(a, optimized_parameters, kind)
    signal, noise = solve_signal_and_noise(st, factor(st))
    return st["carrier"].T, signal.T, noise.squeeze()


def fast_simulate(kind="sparse", **kwargs):
    """Drop-in for differometor.simulate.simulate (concrete index arrays required)."""
    opt = kwargs.pop("optimized_parameters")
    return simulate_arrays(kwargs, opt, kind)
