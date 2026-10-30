"""Can a design be re-tuned for a different optical loss? Local gradient re-optimisation (Oct 21).

    PYTHONPATH=.:<differometor-fast>/src .venv/bin/python -m lab.realistic_noise.retune \
        --id ftl-c2-2026101701 --losses 5e-6 1e-5 3e-5 --steps 400 --out FILE.json

Starts from the stored design, sets every mirror/beamsplitter loss to L and runs Adam on all design
parameters (sigmoid-unbounded, as in differometor's optimisers) against the dfbench objective at that
loss: mean log10(S/S_ref) + the problem's power penalty (hard caps unchanged). The 5 ppm run is the
control: it measures how much a local optimiser finds without any change of loss. Reported losses are
against the fixed competition reference and against Voyager at the same loss (not re-tuned).
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np
import jax
import jax.numpy as jnp

from lab.realistic_noise import model as M
from lab.realistic_noise.run import design_set, problem_for
from lab.realistic_noise.sweep import sens


def tails_for(m, loss):
    return tuple(
        jnp.asarray(m._vec(b, np.zeros(b.n_base), amps=m.sign if k == 0 else None, loss=loss)[b.n_base :])
        for k, b in enumerate(m.b)
    )


def objective(m, p):
    from differometor.utils import calculate_sensitivities, calculate_powers

    lo, hi = (jnp.asarray(v) for v in np.asarray(p.bounds))

    def f(u, tails):
        x = lo + (hi - lo) * jax.nn.sigmoid(u)
        runs = []
        for b, tail in zip(m.b, tails):
            c, s, n = M.simulate(**{**b.arrays, "optimized_parameters": jnp.concatenate([x, tail])})
            runs.append((c, s, n, *b.meta))
        sv = calculate_sensitivities(runs, p._sensitivity_function, p._frequencies, p._homodyne, p._signal_floor)
        powers = calculate_powers(runs[0][0], *m.b[0].meta)
        l, pen, _ = p._calculate_loss(sv, p._target_sensitivities, powers)
        return jnp.squeeze(l) + jnp.squeeze(pen), (jnp.squeeze(l), jnp.squeeze(pen))

    return jax.jit(jax.value_and_grad(f, has_aux=True)), lo, hi


def adam(fg, u, tails, steps, lr=0.05):
    m1, m2 = jnp.zeros_like(u), jnp.zeros_like(u)
    best, hist = (np.inf, None), []
    for t in range(1, steps + 1):
        (val, (l, pen)), g = fg(u, tails)
        val, l, pen = float(val), float(l), float(pen)
        if pen < 1e-9 and l < best[0]:
            best = (l, np.asarray(u))
        hist.append((t, l, pen))
        g = jnp.nan_to_num(g)
        m1 = 0.9 * m1 + 0.1 * g
        m2 = 0.999 * m2 + 0.001 * g * g
        u = u - lr * (m1 / (1 - 0.9**t)) / (jnp.sqrt(m2 / (1 - 0.999**t)) + 1e-12)
    return best, hist


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--losses", nargs="+", type=float, required=True)
    ap.add_argument("--steps", type=int, default=400)
    ap.add_argument("--lr", type=float, default=0.05)
    ap.add_argument("--save-dir", help="also store the re-tuned designs as run.py outputs (all variants)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d = {r["id"]: r for r in design_set()}[a.id]
    p = problem_for(d["topology_seed"], d["band"])
    m = M.for_problem(p)
    vm = M.for_voyager(p._frequencies)
    x0 = np.asarray(d["x"], float)
    comp_ref = np.asarray(p._target_sensitivities).squeeze()
    out = []
    fg, lo, hi = objective(m, p)
    for loss in a.losses:
        t0 = time.time()
        frac = np.clip((x0 - np.asarray(lo)) / (np.asarray(hi) - np.asarray(lo)), 1e-15, 1 - 1e-15)
        u0 = jnp.asarray(np.log(frac / (1 - frac)))
        (best, u_best), hist = adam(fg, u0, tails_for(m, loss), a.steps, a.lr)
        start = hist[0][1]
        x_best = np.asarray(lo + (hi - lo) * jax.nn.sigmoid(jnp.asarray(u_best))) if u_best is not None else x0
        s_ref = sens(vm.evaluate(np.zeros(0), loss=loss))
        s_best = sens(m.evaluate(x_best, loss=loss))
        row = dict(
            id=a.id,
            loss=loss,
            steps=a.steps,
            start_vs_comp=start,
            best_vs_comp=float(best),
            best_vs_same_ref=float(np.mean(np.log10(s_best / s_ref))),
            ref_vs_comp=float(np.mean(np.log10(s_ref / comp_ref))),
            history=hist[::10],
            x_best=list(map(float, x_best)),
            seconds=time.time() - t0,
        )
        out.append(row)
        if a.save_dir and u_best is not None:
            from pathlib import Path
            from lab.realistic_noise.run import evaluate, save

            rid = f"{a.id}@retuned{loss * 1e6:g}ppm"
            meta = dict(
                id=rid,
                group=f"retuned{loss * 1e6:g}ppm",
                band=d["band"],
                topology_seed=d["topology_seed"],
                stored=d["stored"],
                plain=float(best),
                topology=p.topology_string,
                x=row["x_best"],
            )
            save(Path(a.save_dir) / rid, m, x_best, evaluate(m, x_best), meta)
        print(
            f"{a.id} loss {loss * 1e6:.1f} ppm: start {start:+.3f} -> best feasible {best:+.3f} "
            f"(vs same-loss Voyager {row['best_vs_same_ref']:+.3f}) {row['seconds']:.0f}s",
            flush=True,
        )
        with open(a.out, "w") as fh:
            json.dump(out, fh)


if __name__ == "__main__":
    main()
