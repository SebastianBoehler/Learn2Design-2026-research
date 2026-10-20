"""Run a grid of O2 runs (arms x instances x seeds) in a process pool; skips finished result.json.

ceviche solves with SciPy sparse LU on the CPU, so throughput scales with worker processes, not GPUs.

    .venv-o2/bin/python -m lab.transfer.o2_photonics.batch --instances 1250x1310 \
        --arms cold,restarts,library,shuffled --seeds 0-4 --workers 8 \
        --archive lab/transfer/o2_photonics/archive --out lab/transfer/o2_photonics/runs/main
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
from concurrent.futures import ProcessPoolExecutor

# Set before jax loads; spawned workers inherit them. One XLA/BLAS thread per worker, and few glibc
# malloc arenas (ceviche runs inside XLA callback threads, each of which can otherwise get an arena).
for _k, _v in {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
               "MALLOC_ARENA_MAX": "2", "JAX_PLATFORMS": "cpu",
               "XLA_FLAGS": "--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"}.items():
    os.environ.setdefault(_k, _v)

from . import instances as I  # noqa: E402
from . import runner as R  # noqa: E402


def seeds(spec: str) -> list[int]:
    lo, _, hi = spec.partition("-")
    return list(range(int(lo), int(hi or lo) + 1))


def one(job) -> dict:
    arm, lam, seed, settings, archive, out = job
    res = R.run(arm, lam, seed, settings, archive)
    R.write(res, R.result_path(out, arm, lam, seed))
    return {k: res[k] for k in ("arm", "instance", "seed", "best", "lock", "evaluations", "elapsed_s")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", required=True, help="comma list of lam1xlam2, or 'test'")
    ap.add_argument("--arms", default=",".join(R.ARMS))
    ap.add_argument("--seeds", default="0-4")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--archive")
    ap.add_argument("--out", required=True)
    R.add_settings_args(ap)
    a = ap.parse_args()
    settings = R.settings_from(a)
    lams = I.TEST if a.instances == "test" else [I.parse(t) for t in a.instances.split(",")]
    lams = [(float(x), float(y)) for x, y in lams]
    jobs = [(arm, lam, s, settings, a.archive, a.out)
            for s in seeds(a.seeds) for lam in lams for arm in a.arms.split(",")
            if not os.path.exists(R.result_path(a.out, arm, lam, s))]
    print(f"{len(jobs)} runs pending", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers, mp_context=mp.get_context("spawn"),
                             max_tasks_per_child=1) as ex:
        for row in ex.map(one, jobs):
            print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
