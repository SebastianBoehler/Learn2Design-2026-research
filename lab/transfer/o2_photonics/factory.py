"""Archive factory: solve archive instances from cold start and append one JSONL row per instance.

Each instance gets the `restarts` pipeline at the archive budget (cold starts plus audition: the
archive is built without any donor), and its best binary design is stored even when it misses
the spec, with `best_metric` so the library can filter or rank by it.

    .venv-o2/bin/python -m lab.transfer.o2_photonics.factory --instances 0-7 \
        --out lab/transfer/o2_photonics/archive/shard0.jsonl --workers 8 --budget 2400
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
from concurrent.futures import ProcessPoolExecutor

from . import instances as I
from . import runner as R


def select(spec: str) -> list:
    """'0-7' / '3' / 'all' indices into ARCHIVE, or explicit '1230x1250,1250x1220'."""
    if spec == "all":
        return list(I.ARCHIVE)
    if "x" in spec:
        return [I.parse(t) for t in spec.split(",")]
    out = []
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        out += I.ARCHIVE[int(lo): int(hi or lo) + 1]
    return out


def solve(args) -> dict:
    lam, seed, settings = args
    res = R.run("restarts", (float(lam[0]), float(lam[1])), seed, settings)
    return {
        "lam1_nm": float(lam[0]), "lam2_nm": float(lam[1]), "grid_nm": settings.grid_nm,
        "best_metric": res["best"], "lock": res["lock"], "best_loss": res["best_loss"],
        "design_hex": res["design_hex"], "shape": res["shape"], "seed": seed,
        "evaluations": res["evaluations"], "elapsed_s": res["elapsed_s"],
        "first_lock": res["first_lock"], "settings": res["settings"], "source": "o2 factory restarts",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", default="all")
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", required=True)
    R.add_settings_args(ap)
    a = ap.parse_args()
    settings = R.settings_from(a)
    lams = select(a.instances)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    done = set()
    if os.path.exists(a.out):
        with open(a.out) as fh:
            done = {(r["lam1_nm"], r["lam2_nm"]) for r in map(json.loads, fh)}
    todo = [(lam, a.seed, settings) for lam in lams if (float(lam[0]), float(lam[1])) not in done]
    with ProcessPoolExecutor(max_workers=a.workers, mp_context=mp.get_context("spawn")) as ex:
        for row in ex.map(solve, todo):
            with open(a.out, "a") as fh:
                fh.write(json.dumps(row) + "\n")
            print(json.dumps({k: row[k] for k in ("lam1_nm", "lam2_nm", "best_metric", "lock", "elapsed_s")}), flush=True)


if __name__ == "__main__":
    main()
