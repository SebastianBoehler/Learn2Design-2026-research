"""Parity and gradient checks of the JAX objective against PyTheus (needs .venv-o3).

    .venv-o3/bin/python -m lab.transfer.o3_pytheus.check_pytheus --out <report.json>

For each (n, d) and target: random dense graphs, random sparse graphs, and the
planted graph itself. Reports max |loss_jax - loss_pytheus|, JAX-gradient versus
central finite differences of the PyTheus loss, and gradient finiteness at random
starts. Exit status 1 if any tolerance is violated.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys

import jax
import numpy as np

from .instances import planted_graph, target_state
from .objective import Vocabulary, make_loss, use_float64

CASES = [
    (4, 2, ["ghz", "w", "planted:k=2:seed=1"]),
    (4, 3, ["ghz", "planted:k=3:seed=2"]),
    (6, 2, ["ghz", "w", "dicke:k=3", "planted:k=4:seed=3"]),
    (6, 3, ["ghz", "ghz:levels=2", "planted:k=4:seed=4"]),
    (8, 2, ["ghz", "planted:k=4:seed=5"]),
]
# n = 8, d = 3 (the campaign vocabulary) is too large for PyTheus' complete-graph loss string;
# every campaign design is instead re-evaluated by PyTheus on its pruned support (inspect_design).


def pytheus_loss(vocab: Vocabulary, target: np.ndarray):
    import pytheus.fancy_classes as fc
    import pytheus.lossfunctions as lf

    graph = fc.Graph("full", dimensions=[vocab.d] * vocab.n)
    assert list(graph.edges) == vocab.edges, "edge order differs from PyTheus buildAllEdges"
    nz = np.flatnonzero(np.abs(target) > 1e-12)
    kets = [tuple((v, int(c)) for v, c in enumerate(np.unravel_index(i, (vocab.d,) * vocab.n))) for i in nz]
    state = fc.State(kets, amplitudes=[float(target[i]) for i in nz])
    with contextlib.redirect_stdout(io.StringIO()):
        func = lf.fidelity(graph, state, {"heralding_out": False, "imaginary": False})
    return lambda w: float(func(list(w)))


def check_case(vocab: Vocabulary, spec: str, rng, n_random: int, fd_edges: int) -> dict:
    target = target_state(vocab, spec)
    ref = pytheus_loss(vocab, target)
    loss = jax.jit(make_loss(vocab, target))
    grad = jax.jit(jax.grad(make_loss(vocab, target)))
    points = [rng.uniform(-1, 1, vocab.num_edges) for _ in range(n_random)]
    for _ in range(n_random):
        w = rng.uniform(-1, 1, vocab.num_edges)
        w[rng.random(vocab.num_edges) < 0.6] = 0.0
        points.append(w)
    if spec.startswith("planted"):
        _, k, s = spec.split(":")
        points.append(planted_graph(vocab, int(k[2:]), int(s[5:])))
    loss_err, grad_err, nonfinite, skipped = 0.0, 0.0, 0, 0
    for w in points:
        try:
            loss_err = max(loss_err, abs(float(loss(w)) - ref(w)))
        except ZeroDivisionError:  # sparse draw without a perfect matching: state is zero
            skipped += 1
    for w in points[:n_random]:
        g = np.asarray(grad(w))
        nonfinite += int(np.sum(~np.isfinite(g)))
        h = 1e-6
        for e in rng.choice(vocab.num_edges, size=min(fd_edges, vocab.num_edges), replace=False):
            wp, wm = w.copy(), w.copy()
            wp[e] += h
            wm[e] -= h
            fd = (ref(wp) - ref(wm)) / (2 * h)
            grad_err = max(grad_err, abs(fd - g[e]))
    planted_loss = float(loss(points[-1])) if spec.startswith("planted") else None
    return {"n": vocab.n, "d": vocab.d, "target": spec, "points": len(points),
            "max_abs_loss_diff": loss_err, "max_abs_grad_fd_diff": grad_err,
            "nonfinite_grad_entries": nonfinite, "zero_state_points_skipped": skipped,
            "planted_loss": planted_loss}


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--random", type=int, default=4)
    p.add_argument("--fd-edges", type=int, default=6)
    p.add_argument("--loss-tol", type=float, default=1e-10)
    p.add_argument("--grad-tol", type=float, default=1e-6)
    a = p.parse_args(argv)
    use_float64()
    rng = np.random.default_rng(20261020)
    rows = []
    for n, d, specs in CASES:
        vocab = Vocabulary(n, d)
        for spec in specs:
            rows.append(check_case(vocab, spec, rng, a.random, a.fd_edges))
            print(json.dumps(rows[-1]), flush=True)
    ok = all(r["max_abs_loss_diff"] <= a.loss_tol and r["max_abs_grad_fd_diff"] <= a.grad_tol
             and r["nonfinite_grad_entries"] == 0
             and (r["planted_loss"] is None or r["planted_loss"] < 1e-12) for r in rows)
    with open(a.out, "w") as f:
        json.dump({"ok": ok, "loss_tol": a.loss_tol, "grad_tol": a.grad_tol, "cases": rows}, f, indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
