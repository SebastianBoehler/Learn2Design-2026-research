"""Fidelity and gradient checks for the O2 photonics family (run before any depth claim).

1. Gradients: finite at random starts; autodiff directional derivative vs central finite difference.
2. Mirror symmetry: a design mirrored across the input axis, evaluated on the swapped channel pair,
   must reproduce the transmissions with ports 2 and 3 exchanged (independent consistency check).
3. Resolution: binary designs re-simulated at 20 nm and 10 nm (nearest-neighbour upsampled) against
   the 40 nm grid used for optimisation; a lock that disappears on refinement is a grid artefact.

    .venv-o2/bin/python -m lab.transfer.o2_photonics.fidelity --out FILE.json [--designs ARCHIVE.jsonl]
"""
from __future__ import annotations

import argparse
import json
import time

import jax
import jax.numpy as jnp
import numpy as np

from . import problem as P


def gradient_check(lams, seeds, beta=8.0, h=1e-2) -> list:
    rows = []
    for lam in lams:
        vg, sd = P.value_and_grad_fn(*lam)
        f = lambda th: float(vg(th, beta)[0])
        for seed in seeds:
            k1, k2 = jax.random.split(jax.random.PRNGKey(seed))
            theta = 0.5 * jax.random.normal(k1, sd.array.shape)
            d = jax.random.normal(k2, sd.array.shape)
            d = d / jnp.linalg.norm(d)
            t = time.time()
            loss, g = vg(theta, beta)
            dt = time.time() - t
            ad = float(jnp.vdot(g, d))
            fd = (f(theta + h * d) - f(theta - h * d)) / (2 * h)
            rows.append({
                "lam": list(lam), "seed": seed, "loss": float(loss),
                "finite": bool(np.isfinite(float(loss)) and jnp.all(jnp.isfinite(g))),
                "grad_norm": float(jnp.linalg.norm(g)), "dir_autodiff": ad, "dir_fd": fd,
                "rel_err": abs(ad - fd) / max(abs(fd), 1e-12), "value_grad_s": round(dt, 3),
            })
    return rows


def mirror_check(designs) -> list:
    rows = []
    for lam, rho in designs:
        a = P.evaluate_design(rho, *lam)
        b = P.evaluate_design(P.mirror(rho), lam[1], lam[0])
        ta, tb = np.asarray(a["transmission_db"]), np.asarray(b["transmission_db"])
        # Swapped instance: wavelength order reversed and output ports exchanged.
        tb_mapped = tb[::-1][:, [0, 2, 1]]
        rows.append({"lam": list(lam), "metric": a["eval_metric"], "metric_mirrored": b["eval_metric"],
                     "max_abs_db_diff": float(np.max(np.abs(ta - tb_mapped)))})
    return rows


def resolution_check(designs, grids=(40, 20, 10)) -> list:
    rows = []
    for lam, rho in designs:
        row = {"lam": list(lam)}
        for g in grids:
            factor = P.BASE_GRID_NM // g
            t = time.time()
            out = P.evaluate_design(P.upsample(rho, factor), *lam, grid_nm=g)
            row[f"g{g}"] = {**out, "seconds": round(time.time() - t, 2)}
        row["lock_40"] = row["g40"]["eval_metric"] >= 0
        row["lock_fine"] = row[f"g{grids[-1]}"]["eval_metric"] >= 0
        rows.append(row)
    return rows


def load_designs(path: str, limit: int) -> list:
    from .library import load_archive
    rows = sorted(load_archive(path), key=lambda r: -r["best_metric"])  # best (locked) designs first
    return [((r["lam1_nm"], r["lam2_nm"]), P.unpack(r["design_hex"], r["shape"])) for r in rows[:limit]]


def random_designs(lams, seed=0) -> list:
    sd = P.seed_density(P.challenge(*lams[0]))
    rng = np.random.default_rng(seed)
    out = []
    for lam in lams:
        theta = jnp.asarray(rng.normal(size=sd.array.shape) * 2.0, jnp.float32)
        out.append((lam, P.binarize(theta, 16.0, sd)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--designs", help="archive JSONL with optimised designs (else random binaries)")
    ap.add_argument("--limit", type=int, default=6)
    ap.add_argument("--grad-seeds", type=int, default=3)
    ap.add_argument("--grids", default="40,20,10")
    a = ap.parse_args()
    lams = [(1270.0, 1290.0), (1330.0, 1290.0)]
    designs = load_designs(a.designs, a.limit) if a.designs else random_designs(lams)
    report = {
        "gradient": gradient_check(lams, range(a.grad_seeds)),
        "mirror": mirror_check(designs[:3]),
        "resolution": resolution_check(designs, tuple(int(g) for g in a.grids.split(","))),
        "design_source": a.designs or "random binary",
    }
    g = report["gradient"]
    report["summary"] = {
        "all_finite": all(r["finite"] for r in g),
        "max_grad_rel_err": max(r["rel_err"] for r in g),
        "max_mirror_db_diff": max(r["max_abs_db_diff"] for r in report["mirror"]),
        "locks_40": sum(r["lock_40"] for r in report["resolution"]),
        "locks_survive_fine": sum(r["lock_40"] and r["lock_fine"] for r in report["resolution"]),
    }
    with open(a.out, "w") as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps(report["summary"]))


if __name__ == "__main__":
    main()
