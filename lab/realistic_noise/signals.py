"""Detector response to many signal injections with one multi-RHS solve per frequency (Oct 21).

Same carrier and signal-matrix assembly as `differometor.simulate.simulate` (differometor's dense solve),
without the quantum-noise solve. Signal amplitudes only enter the right-hand side, so the matrix for a
design is assembled once and solved for K right-hand sides at once: the RHS of one-hot amplitude rows.
"""
from __future__ import annotations

import jax.numpy as jnp
from jax import lax, vmap
from differometor.build import LINKING_FUNCTIONS
from differometor.components import signal_detector
from differometor.simulate import expand_parameters, update


def _signal_system(a, x):
    p = a["parameters"].at[[0], a["optimized_parameter_indices"]].set(x[a["optimized_value_indices"]])
    linked = vmap(lambda i, v: lax.switch(i, LINKING_FUNCTIONS, v))(a["linking_function_indices"],
                                                                   p[0, a["linked_indices"]])
    p = p.at[[0], a["indices_to_link"]].set(linked)
    p = expand_parameters(p, a["carrier_changing_parameter_indices"], a["carrier_changing_values"])
    cm = vmap(update, in_axes=(0, None, None, None, None, None))(
        p, a["carrier_matrix"], a["carrier_function_input_indices"], a["carrier_output_indices"],
        a["carrier_matrix_indices"], a["carrier_function_indices"])
    carrier = vmap(jnp.linalg.solve)(cm[:, :, :-1].astype(jnp.complex128), cm[:, :, -1].astype(jnp.complex128))
    p = expand_parameters(p, a["signal_changing_parameter_indices"], a["signal_changing_values"])
    sm = vmap(update, in_axes=(0, None, None, None, None, None))(
        p, a["signal_matrix"], a["signal_function_input_indices"], a["signal_output_indices"],
        a["signal_matrix_indices"], a["signal_function_indices"])
    r, c = a["signal_carrier_placing_indices"]
    sm = sm.at[:, r, c].set(-sm[:, r, c] * carrier[:, a["signal_carrier_indices"].flatten()])
    n = carrier.shape[1]
    sm = sm.at[:, n:2 * n, n:2 * n].set(jnp.conjugate(sm[:, n:2 * n, n:2 * n]))
    sm = sm.at[:, 2 * n:, :n].set(jnp.conjugate(sm[:, 2 * n:, :n]))
    sm = sm.at[:, n:2 * n, 2 * n:].set(jnp.conjugate(sm[:, n:2 * n, 2 * n:]))
    return carrier, sm.astype(jnp.complex128)


def responses(arrays, xs, detector_indices, homodyne):
    """xs (K, n_params): parameter rows that differ only in signal amplitudes; returns (K, F) complex."""
    carrier, sm = _signal_system(arrays, xs[0])
    rhs = vmap(lambda x: _signal_system(arrays, x)[1][:, :, -1])(xs)  # (K, F, N); cheap fills only
    sol = jnp.linalg.solve(sm[:, :, :-1], jnp.transpose(rhs, (1, 2, 0)))  # (F, N, K)
    det = vmap(lambda s: signal_detector(carrier.T, s.T)[detector_indices], in_axes=2)(sol)  # (K, D, F)
    return (det[:, 0] - det[:, 1]) if homodyne else det[:, 0]
