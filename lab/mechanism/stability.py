"""Optomechanical stability of a UIFO design: count zeros of det M(f) off the real frequency axis.

differometor solves the linear signal system M(f) s = b on real sideband frequencies f; it never asks
whether the free-running system is stable, so an operating point with an anti-damped optical spring
still yields a finite (but unphysical) response. Here M is continued analytically to complex f and the
argument principle counts the zeros inside a rectangle on either side of the real axis:

    N = (1 / 2 pi) * (change of arg det M along the closed contour).

Entries are entire in f except the free-mass susceptibility pole at f = 0, which the rectangles exclude.
Lower-sideband blocks are conj(F(f)) on the real axis; their continuation is conj(F(conj f)), so those
blocks are taken from a second build at conj(f). The `tuning_correction` conj (relative size f/F0 ~ 1e-11)
is the only other non-analytic term. Validation: with all masses rigid, zeros (cavity modes) must lie on
one side only; that side is the stable half-plane of differometor's time convention.

STATUS (Oct 20): NOT VALIDATED. The continuation passes a Cauchy-Riemann check, but on fac1 82486105 the
passive reference (masses 1e30 kg) still shows zeros on both sides, and the design's counts are not
monotone in nested contours and change under refinement (2 -> 10 at the same contour). Do not use these
counts as a stability verdict; see docs/research/2026-10-20-mechanism-analysis.md.
"""

from __future__ import annotations

import numpy as np
import jax
import jax.numpy as jnp
from jax import lax, vmap

from differometor.simulate import LINKING_FUNCTIONS, expand_parameters, solve, update

jax.config.update("jax_enable_x64", True)


def _matrix(a, x, f):
    """Signal system matrix (without RHS) of the q-setup arrays `a` at sideband frequencies f (K,)."""
    p = a["parameters"].at[[0], a["optimized_parameter_indices"]].set(x[a["optimized_value_indices"]])
    out = vmap(lambda i, v: lax.switch(i, LINKING_FUNCTIONS, v))(
        a["linking_function_indices"], p[0, a["linked_indices"]]
    )
    p = p.at[[0], a["indices_to_link"]].set(out)
    pc = expand_parameters(p, a["carrier_changing_parameter_indices"], a["carrier_changing_values"])
    cm = vmap(update, in_axes=(0, None, None, None, None, None))(
        pc,
        a["carrier_matrix"],
        a["carrier_function_input_indices"],
        a["carrier_output_indices"],
        a["carrier_matrix_indices"],
        a["carrier_function_indices"],
    )
    carrier = vmap(solve)(cm[:, :, :-1], cm[:, :, -1])
    vals = jnp.broadcast_to(f.astype(complex), (a["signal_changing_parameter_indices"].shape[0], f.shape[0]))
    ps = expand_parameters(pc.astype(complex), a["signal_changing_parameter_indices"], vals)
    sm = vmap(update, in_axes=(0, None, None, None, None, None))(
        ps,
        a["signal_matrix"].astype(complex),
        a["signal_function_input_indices"],
        a["signal_output_indices"],
        a["signal_matrix_indices"],
        a["signal_function_indices"],
    )
    i0, i1 = a["signal_carrier_placing_indices"]
    sm = sm.at[:, i0, i1].set(-sm[:, i0, i1] * carrier[:, a["signal_carrier_indices"].flatten()])
    return sm[:, :, :-1], carrier.shape[1]


def make_det(problem):
    """f (K,) complex -> (sign phase, log|det|) of the analytically continued signal matrix."""
    a = problem._q_arrays

    @jax.jit
    def det(x, f):
        m1, cs = _matrix(a, x, f)
        m2, _ = _matrix(a, x, jnp.conj(f))
        m = m1
        for r, c in (
            (slice(cs, 2 * cs), slice(cs, 2 * cs)),
            (slice(2 * cs, None), slice(0, cs)),
            (slice(cs, 2 * cs), slice(2 * cs, None)),
        ):
            m = m.at[:, r, c].set(jnp.conj(m2[:, r, c]))
        sign, logabs = jnp.linalg.slogdet(m)
        return jnp.angle(sign), logabs

    return det


def _contour(fmax, gmin, gmax, side, n):
    """Counter-clockwise rectangle Re f in [-fmax, fmax], side*Im f in [gmin, gmax]."""
    lo, hi = side * gmin, side * gmax
    xs = np.linspace(-fmax, fmax, n)
    ys = np.linspace(lo, hi, max(n // 8, 16))
    pts = np.r_[xs + 1j * lo, fmax + 1j * ys[1:], xs[::-1][1:] + 1j * hi, -fmax + 1j * ys[::-1][1:]]
    return pts if side > 0 else pts[::-1]


def winding(det, x, fmax=2e4, gmin=1e-3, gmax=5e3, side=1, n=2048, chunk=64, max_refine=6):
    """Zeros of det inside the rectangle on `side` (+1: Im f > 0, -1: Im f < 0), by phase unwrapping
    with adaptive refinement where consecutive samples differ by more than 0.5 rad."""

    def ev(f):
        ph, la = [], []
        for i in range(0, len(f), chunk):
            blk = f[i : i + chunk]
            m = len(blk)
            blk = np.r_[blk, np.repeat(blk[-1:], chunk - m)]
            a, b = det(x, jnp.asarray(blk))
            ph.append(np.asarray(a)[:m])
            la.append(np.asarray(b)[:m])
        return np.concatenate(ph), np.concatenate(la)

    pts = _contour(fmax, gmin, gmax, side, n)
    pts = np.r_[pts, pts[:1]]
    ph, la = ev(pts)
    for _ in range(max_refine):  # refine on phase steps and on log|det| steps (near-contour zeros alias)
        d = np.abs(np.angle(np.exp(1j * np.diff(ph))))
        bad = np.where((d > 0.5) | (np.abs(np.diff(la)) > 0.5))[0]
        if not len(bad):
            break
        mids = 0.5 * (pts[bad] + pts[bad + 1])
        mp, ml = ev(mids)
        pts, ph, la = np.insert(pts, bad + 1, mids), np.insert(ph, bad + 1, mp), np.insert(la, bad + 1, ml)
    total = np.sum(np.angle(np.exp(1j * np.diff(ph))))
    return dict(
        zeros=float(total / (2 * np.pi)),
        points=len(pts),
        unresolved=int(np.sum(np.abs(np.angle(np.exp(1j * np.diff(ph)))) > 0.5)),
    )
