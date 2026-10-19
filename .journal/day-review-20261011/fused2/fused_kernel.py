"""Fused post-commit Adam kernel for S2fTX: K S2fT Adam steps per device dispatch.

Per step and row (identical math to s2ft_base._main_loop after the commit):
  (loss, aux), g = value_and_grad(value_function_aux)(z)
  merit = feasible ? loss : 1000 + penalty   (non-finite -> inf)
  best/best_z updated with the pre-step z when merit < best
  g sanitised (non-finite -> 0, L2 clip to 1), Adam(b1 .9, b2 .99, eps 1e-8)
  z -= lr_row * m_hat / (sqrt(v_hat) + eps)
A row whose new z or whose loss is non-finite is frozen ("dead") for the rest of the
dispatch; the host rescues it exactly as S2fT's _rescue does. Bias corrections
1 - b^t are computed on the host in Python floats (same as S2fT) and scanned in: shape (K,)
(one step count for all rows, S2fTX) or (K, R) (per-row step counts, polish).

With ``chart`` (chart.Chart), z is the internal coordinate y of S2fTC: the value function
sees chart.to_z(y), the gradient is mapped by S2fTC's chain rule and y is wrapped after
each update (S2fTC: z = self._wrap(z - lr * step)). chart=None traces the S2fTX graph.
"""
from __future__ import annotations

import jax
import jax.numpy as jnp
import numpy as np

from s2ft_base import ADAM_B1, ADAM_B2, ADAM_EPS, GRAD_CLIP, GRAD_CLIP_EPS, MERIT_OFFSET


def build_fused_step(value_fn_aux, chart=None):
    """jit(fused(state, lr, bc1, bc2)) -> state.  state = (z, m, v, best, best_z, dead);
    lr: (R,) per-row LR held constant in the dispatch; bc1/bc2: (K,) bias corrections."""
    vg = jax.vmap(jax.value_and_grad(value_fn_aux, has_aux=True))
    use_chart = chart is not None and len(chart) > 0

    def body(carry, x):
        z, m, v, best, best_z, dead, lr = carry
        bc1, bc2 = x
        if use_chart:
            (loss, aux), g = vg(chart.jnp_to_z(z))
            g = chart.jnp_grad(z, g)
        else:
            (loss, aux), g = vg(z)
        feas = jnp.asarray(aux["is_feasible"]).astype(bool)
        mer = jnp.where(feas, loss, MERIT_OFFSET + aux["penalty"])
        mer = jnp.where(jnp.isfinite(mer), mer, jnp.inf)
        better = (mer < best) & ~dead
        best = jnp.where(better, mer, best)
        best_z = jnp.where(better[:, None], z, best_z)
        g = jnp.where(jnp.isfinite(g), g, 0.0)
        norm = jnp.sqrt(jnp.sum(g * g, axis=1, keepdims=True))
        g = g * jnp.minimum(1.0, GRAD_CLIP / (norm + GRAD_CLIP_EPS))
        m2 = ADAM_B1 * m + (1.0 - ADAM_B1) * g
        v2 = ADAM_B2 * v + (1.0 - ADAM_B2) * g * g
        if bc1.ndim == 1:  # per-row step counts
            bc1, bc2 = bc1[:, None], bc2[:, None]
        step = (m2 / bc1) / (jnp.sqrt(v2 / bc2) + ADAM_EPS)
        z2 = z - lr[:, None] * step
        if use_chart:
            z2 = chart.jnp_wrap(z2)
        broken = ~jnp.all(jnp.isfinite(z2), axis=1) | ~jnp.isfinite(loss)
        live = ~dead[:, None]
        z, m, v = (jnp.where(live, new, old) for new, old in ((z2, z), (m2, m), (v2, v)))
        return (z, m, v, best, best_z, dead | broken, lr), None

    @jax.jit
    def fused(state, lr, bc1, bc2):
        carry, _ = jax.lax.scan(body, (*state, lr), (bc1, bc2))
        return carry[:6]

    return fused


def build_value_batch(value_fn_aux):
    """Objective-z evaluation (callers map internal y -> z on the host first)."""
    return jax.jit(jax.vmap(value_fn_aux))


def bias_corrections(t0: int, k: int):
    """Python-float 1 - b^t for t = t0 .. t0 + k - 1 (S2fT's adam_direction)."""
    ts = range(t0, t0 + k)
    return (np.array([1.0 - ADAM_B1 ** t for t in ts]), np.array([1.0 - ADAM_B2 ** t for t in ts]))


def row_bias_corrections(t_rows, k: int):
    """(K, R) Python-float 1 - b^t for per-row step counts t_rows (each row's own Adam clock)."""
    cols = [bias_corrections(int(t), k) for t in t_rows]
    return np.stack([c[0] for c in cols], axis=1), np.stack([c[1] for c in cols], axis=1)


def init_state(z, best, best_z):
    z = np.asarray(z, dtype=np.float64)
    return (z, np.zeros_like(z), np.zeros_like(z), np.asarray(best, dtype=np.float64),
            np.asarray(best_z, dtype=np.float64).copy(), np.zeros(len(z), dtype=bool))


def pad_rows(state, rows: int):
    """Pad every state array to ``rows`` by repeating row 0 (padded rows are ignored)."""
    n = len(state[0])
    if n == rows:
        return state
    idx = np.r_[np.arange(n), np.zeros(rows - n, dtype=int)]
    return tuple(np.asarray(a)[idx] for a in state)
