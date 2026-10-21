"""Fidelity gate for one design: does the heralded state survive an independent evaluation?

Reported for parameters x on instance `spec`:

- fidelity, herald probability, penalised loss at the campaign cutoff C;
- the same at cutoff C + EXTRA (esQueranto, same target zero-padded) — truncation check;
- fidelity and probability from `reference.heralded` (dense NumPy/SciPy, per-mode cutoff
  REF_LEVELS, no esQueranto code) — independent check;
- fidelity at detector efficiency ETA (esQueranto's inefficient PNR) — loss robustness;
- mean / min fidelity under 1 % multiplicative parameter noise (16 draws);
- keys saturated at a box bound (amp, r, t).

A design is `faithful` when |F_C - F_ref| <= FAITHFUL_TOL and |F_C - F_{C+EXTRA}| <= FAITHFUL_TOL.
"""

from __future__ import annotations

from dataclasses import replace

import jax.numpy as jnp
import numpy as np

from . import reference
from .instances import pattern_of, target_state
from .objective import Template, compiled, output_dim

EXTRA, REF_LEVELS, ETA, FAITHFUL_TOL = 8, 30, 0.95, 1e-3


def _eval(tpl: Template, spec: str, x: np.ndarray, target: np.ndarray):
    """Evaluate with the campaign target zero-padded to this template's output levels."""
    pattern = pattern_of(spec)
    padded = np.zeros(output_dim(tpl, pattern), complex)
    padded[: len(target)] = target
    value, _ = compiled(tpl, pattern)
    loss, (fid, prob) = value(jnp.asarray(np.atleast_2d(x)), jnp.asarray(padded))
    return np.asarray(loss), np.asarray(fid), np.asarray(prob)


def inspect(tpl: Template, x, spec: str, seed: int = 0, independent: bool = True) -> dict:
    x = np.asarray(tpl.project(np.asarray(x, dtype=float)))
    target = target_state(tpl, spec)
    loss, fid, prob = (float(v[0]) for v in _eval(tpl, spec, x, target))
    big = replace(tpl, cutoff=tpl.cutoff + EXTRA)
    _, fid_big, prob_big = (float(v[0]) for v in _eval(big, spec, x, target))
    out = {"loss": loss, "fidelity": fid, "prob": prob,
           "fidelity_cutoff_plus": fid_big, "prob_cutoff_plus": prob_big}
    if independent:
        state, p_ref = reference.heralded(tpl, x, pattern_of(spec), levels=REF_LEVELS)
        out["fidelity_reference"] = reference.fidelity(state, target)
        out["prob_reference"] = p_ref
    lossy = replace(tpl, efficiency=ETA)
    out[f"fidelity_eta{ETA}"] = float(_eval(lossy, spec, x, target)[1][0])
    rng = np.random.default_rng(seed)
    noisy = x[None] * (1 + 0.01 * rng.standard_normal((16, x.size)))
    f_noisy = _eval(tpl, spec, np.asarray(tpl.project(noisy)), target)[1]
    out["fidelity_noise_mean"], out["fidelity_noise_min"] = float(f_noisy.mean()), float(f_noisy.min())
    lo, hi, per = tpl.bounds
    sat = [n for n, v, a, b, q in zip(tpl.names, x, lo, hi, per) if not q and (v <= a + 1e-9 or v >= b - 1e-9)]
    out["saturated"] = sat
    ref_ok = (not independent) or abs(fid - out["fidelity_reference"]) <= FAITHFUL_TOL
    out["faithful"] = bool(ref_ok and abs(fid - fid_big) <= FAITHFUL_TOL)
    return out
