"""One O2 run: arm x instance x optimizer seed at a fixed evaluation budget -> result.json.

Arms (equal evaluation budget; audition evaluations count against it):
  cold      `parallel` chains from the default near-grey start, budget split evenly, no audition
  restarts  successive-halving audition over `candidates` random grey starts, then refine survivors
  library   audition over the `candidates` prior-nearest donors (mirror-augmented archive)
  shuffled  as library, but each donor's free pixels permuted (same values, structure destroyed)

    .venv-o2/bin/python -m lab.transfer.o2_photonics.runner --arm library --instance 1250x1310 \
        --seed 0 --archive lab/transfer/o2_photonics/archive --out DIR
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import platform
import time

import jax
import numpy as np

from . import chains as C
from . import instances as I
from . import library as L
from . import problem as P

ARMS = ("cold", "restarts", "library", "shuffled")
INIT_NOISE = 0.2  # latent std of a grey start (sigmoid ~ 0.5 +- 0.05, like invrs noisy init)


def grey_starts(n: int, seed: int, shape) -> list:
    """Counter-based split: the first k starts are the same for any n >= k, so the restarts pool
    contains the cold arm's starts for the same seed (common random numbers for paired tests)."""
    keys = jax.random.split(jax.random.PRNGKey(seed), n)
    return [INIT_NOISE * jax.random.normal(k, shape) for k in keys]


def build_chains(arm: str, lam, seed: int, s: C.Settings, sd, archive: str | None):
    shape = sd.array.shape
    meta = {}
    if arm == "cold":
        return [C.Chain(t, f"grey:{i}") for i, t in enumerate(grey_starts(s.parallel, seed, shape))], meta
    if arm == "restarts":
        return [C.Chain(t, f"grey:{i}") for i, t in enumerate(grey_starts(s.candidates, seed, shape))], meta
    rows = L.load_archive(archive)
    bad = {tuple(r["shape"]) for r in rows} - {tuple(shape)}
    if bad:  # donors must be solved on the target's design grid
        raise ValueError(f"archive design shapes {sorted(bad)} do not match target {tuple(shape)}")
    lib = L.entries(rows, mirror=True)
    if arm == "shuffled":
        lib = L.shuffled(lib, sd)
    pool = L.ranked(lib, lam)[: s.candidates]
    meta = {"library_sha": L.library_sha(rows), "archive_rows": len(rows),
            "candidates": [e["label"] for e in pool]}
    # Optimizer seed breaks ties only through a small latent jitter, so donor content is unchanged.
    jit = grey_starts(len(pool), seed, shape)
    return [C.Chain(P.theta_from_design(e["rho"]) + 0.1 * j, e["label"]) for e, j in zip(pool, jit)], meta


def run(arm: str, lam, seed: int, s: C.Settings, archive: str | None = None) -> dict:
    vg, sd = P.value_and_grad_fn(*lam, s.grid_nm)
    tr = C.Tracker(s, lam)
    pool, meta = build_chains(arm, lam, seed, s, sd, archive)
    if arm == "cold":
        survivors = pool
        for ch in survivors:
            C.binary_check(ch, tr, sd)
    else:
        survivors = C.audition(pool, tr, vg, sd)
    C.run_lockstep(survivors, tr, vg, sd)
    for ch in survivors:  # final binary check of the end states (if budget remains)
        C.binary_check(ch, tr, sd)
    elapsed = time.time() - tr.t0
    return {
        "arm": arm, "instance": I.tag(lam), "lam_nm": list(lam), "seed": seed,
        "best": tr.best_metric, "lock": tr.best_metric >= 0, "best_loss": tr.best_loss,
        "best_label": tr.best_label, "first_lock": tr.first_lock,
        "evaluations": tr.evals, "rounds": round(tr.rounds, 2), "elapsed_s": round(elapsed, 2),
        "s_per_eval": round(elapsed / max(tr.evals, 1), 4),
        "curve_columns": ["elapsed_s", "evaluations", "rounds", "best_metric"], "curve": tr.curve,
        "survivors": [c.label for c in survivors], "nonfinite_grads": tr.nonfinite_grads,
        "design_hex": P.pack(tr.best_design) if tr.best_design is not None else None,
        "shape": list(tr.best_design.shape) if tr.best_design is not None else None,
        "settings": dataclasses.asdict(s), **meta,
        "env": {"python": platform.python_version(), "jax": jax.__version__, "host": platform.node(),
                "machine": platform.machine()},
    }


def settings_from(a) -> C.Settings:
    return C.Settings(budget=a.budget, parallel=a.parallel, lr=a.lr, check_every=a.check_every,
                      candidates=a.candidates, rungs=tuple(int(x) for x in a.rungs.split(",")),
                      nominal_steps=a.nominal_steps, beta_frac=a.beta_frac, beta0=a.beta0, beta_max=a.beta_max,
                      grid_nm=a.grid_nm)


def add_settings_args(ap: argparse.ArgumentParser):
    d = C.Settings()
    ap.add_argument("--budget", type=int, default=d.budget)
    ap.add_argument("--parallel", type=int, default=d.parallel)
    ap.add_argument("--lr", type=float, default=d.lr)
    ap.add_argument("--check-every", type=int, default=d.check_every)
    ap.add_argument("--candidates", type=int, default=d.candidates)
    ap.add_argument("--rungs", default=",".join(str(r) for r in d.rungs))
    ap.add_argument("--nominal-steps", type=int, default=d.nominal_steps)
    ap.add_argument("--beta-frac", type=float, default=d.beta_frac)
    ap.add_argument("--beta0", type=float, default=d.beta0)
    ap.add_argument("--beta-max", type=float, default=d.beta_max)
    ap.add_argument("--grid-nm", type=int, default=d.grid_nm, help="simulation grid (40 = invrs lightweight)")


def result_path(out: str, arm: str, lam, seed: int) -> str:
    return os.path.join(out, f"{I.tag(lam)}_{arm}_s{seed}", "result.json")


def write(res: dict, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(res, fh, indent=1)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=ARMS, required=True)
    ap.add_argument("--instance", required=True, help="lam1xlam2 in nm, e.g. 1250x1310")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--archive", help="archive JSONL or directory (library and shuffled arms)")
    ap.add_argument("--out", required=True)
    add_settings_args(ap)
    a = ap.parse_args()
    lam = I.parse(a.instance)
    res = run(a.arm, lam, a.seed, settings_from(a), a.archive)
    path = result_path(a.out, a.arm, lam, a.seed)
    write(res, path)
    print(json.dumps({k: res[k] for k in ("arm", "instance", "seed", "best", "lock", "evaluations", "elapsed_s")}))


if __name__ == "__main__":
    main()
