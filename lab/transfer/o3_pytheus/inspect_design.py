"""Physicality and independent-evaluation checks for a best design.

- support: edges with |w| > prune_tol; dynamic range of the kept weights;
  number saturated at the PyTheus bound |w| = 1.
- pruned fidelity: the design with sub-tolerance edges removed (a design that
  relies on many tiny edges is fragile and not what an experiment would build).
- noise robustness: mean fidelity under 1 % multiplicative weight noise.
- independent evaluation: PyTheus' own fidelity on the pruned sparse graph
  (its perfect-matching enumeration, not our recursion), when pytheus is importable.
"""

from __future__ import annotations

import contextlib
import io

import jax.numpy as jnp
import numpy as np

from .objective import Vocabulary, compiled


def pytheus_sparse_fidelity(vocab: Vocabulary, weights: np.ndarray, target: np.ndarray) -> float | None:
    """PyTheus' own perfect-matching enumeration and loss string on the sparse support.

    Uses pytheus.theseus directly: Graph.getStateCatalog in pytheus 1.2.21 fails on
    non-complete graphs (ragged catalog tensor). Mirrors lossfunctions.fidelity.
    """
    try:
        import pytheus.fancy_classes as fc
        import pytheus.theseus as th
    except ImportError:
        return None
    keep = np.flatnonzero(weights != 0)
    edges = [vocab.edges[i] for i in keep]
    nz = np.flatnonzero(np.abs(target) > 1e-12)
    kets = [tuple((v, int(c)) for v, c in enumerate(np.unravel_index(i, (vocab.d,) * vocab.n))) for i in nz]
    catalog = th.stateCatalog(th.findPerfectMatchings(edges))
    if not catalog:
        return 0.0
    for ket in kets:  # unreachable target kets contribute zero overlap; an empty entry encodes that
        catalog.setdefault(ket, [])  # (pytheus' ignore_missing_kets path indexes the catalog anyway)
    state = fc.State(kets, amplitudes=[float(target[i]) for i in nz])
    with contextlib.redirect_stdout(io.StringIO()):
        target_eq = th.targetEquation(state.kets, amplitudes=state.amplitudes, state_catalog=catalog,
                                      ignore_missing_kets=True)
        func, _ = th.buildLossString(f"1-{target_eq}/(0+{th.writeNorm(catalog)})", th.stringEdges(edges))
    return 1.0 - float(func([float(weights[i]) for i in keep]))


def inspect(vocab: Vocabulary, weights, target, prune_tol: float = 1e-3, noise: float = 0.01,
            samples: int = 64, seed: int = 0, independent: bool = True) -> dict:
    w = np.asarray(weights, dtype=float)
    raw = compiled(vocab)[0]
    tgt = jnp.asarray(target)

    def value(x):
        return raw(jnp.asarray(x), tgt)

    full = 1.0 - float(value(w[None])[0])
    pruned = np.where(np.abs(w) > prune_tol, w, 0.0)
    kept = np.abs(pruned[pruned != 0])
    rng = np.random.default_rng(seed)
    noisy = w[None] * (1 + noise * rng.standard_normal((samples, w.size)))
    noisy_f = 1.0 - np.asarray(value(noisy))
    out = {
        "fidelity": full,
        "support_edges": int(kept.size),
        "dynamic_range": float(kept.max() / kept.min()) if kept.size else None,
        "saturated_edges": int(np.sum(np.abs(w) >= 1.0 - 1e-9)),
        "pruned_fidelity": 1.0 - float(value(pruned[None])[0]),
        "noise_mean_fidelity": float(noisy_f.mean()),
        "noise_min_fidelity": float(noisy_f.min()),
        "prune_tol": prune_tol,
        "noise": noise,
    }
    if independent:
        out["pytheus_pruned_fidelity"] = pytheus_sparse_fidelity(vocab, pruned, np.asarray(target))
    return out
