"""Static plans for grouped component evaluation, plus a sparse matvec helper.

Used by ``fastsim.py`` and ``schur.py``.  All index bookkeeping is numpy (trace-time constants);
all numerics are jax complex128.
"""

from __future__ import annotations

from dataclasses import dataclass

import jax
import jax.numpy as jnp
import numpy as np
from jax import lax, vmap

from differometor.components import FUNCTIONS

jax.config.update("jax_enable_x64", True)


def static(x, name="array"):
    try:
        return np.asarray(x)
    except Exception as exc:  # TracerArrayConversionError
        raise TypeError(f"fastsim needs concrete `{name}`: close over the built arrays") from exc


# --------------------------------------------------------------------------- grouped entries
@dataclass(frozen=True)
class EntryPlan:
    groups: tuple  # ((function_index, entry_ids, depends_on_swept_column), ...)
    gather: np.ndarray  # (M,) flat position of output m among concatenated group outputs
    fii: np.ndarray
    rows: np.ndarray
    cols: np.ndarray


def make_entry_plan(fii, fidx, out, mat, shape, changing):
    """Group the K component evaluations by function index (and by sweep dependence)."""
    fii, fidx, out, mat = (static(v) for v in (fii, fidx, out, mat))
    fidx = np.clip(fidx, 0, len(FUNCTIONS) - 1)  # lax.switch clamps
    dep = np.isin(fii, np.asarray(changing).ravel()).any(axis=1) if fii.size else np.zeros(len(fidx), bool)
    groups, offset, slot = [], 0, np.full((len(fidx), 4), -1)
    for g in np.unique(fidx):
        for is_dep in (False, True):
            ks = np.nonzero((fidx == g) & (dep == is_dep))[0]
            if ks.size:
                groups.append((int(g), ks, is_dep))
                slot[ks] = offset + 4 * np.arange(ks.size)[:, None] + np.arange(4)
                offset += 4 * ks.size
    gather = slot[out[0], out[1]] if out.size else np.zeros(0, np.int64)
    assert (gather >= 0).all()
    return EntryPlan(tuple(groups), gather, fii, mat[0] % shape[0], mat[1] % shape[1])


def eval_entries(plan: EntryPlan, parameters):
    """Values (R, M) of the updated entries. Sweep-independent groups use row 0 only."""
    r = parameters.shape[0]
    parts = []
    for g, ks, is_dep in plan.groups:
        x = (parameters if is_dep else parameters[:1])[:, plan.fii[ks]]
        y = vmap(vmap(FUNCTIONS[g]))(x)
        parts.append(jnp.broadcast_to(y, (r, *y.shape[1:])).reshape(r, -1))
    if not parts:
        return jnp.zeros((r, 0), jnp.complex128)
    return jnp.concatenate(parts, axis=1)[:, plan.gather]


def spmv(rows, cols, vals, x, n_out):
    """y = S x for sparse S given by (rows, cols, vals); x is (n,) or (n, k)."""
    vals = jnp.reshape(vals, vals.shape + (1,) * (x.ndim - 1))
    return jnp.zeros((n_out, *x.shape[1:]), x.dtype).at[rows].add(vals * x[cols])
