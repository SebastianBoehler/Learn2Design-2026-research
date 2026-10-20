"""S2fTX (fused2/fused_runner.py, unchanged) on a size-N UIFO grid.

fused_runner builds ``differometor_fast.make_fast_objective(...)`` at the fast package's verified
size 3. This wrapper rebinds that factory so the same runner, CLI and result.json schema run at
``--size`` (default 4) with ``allow_unverified=True`` (see the size-4 parity record before trusting
a result), and records ``size`` in result.json. ``--self-check`` stays off: fused_runner's check
rebuilds a size-3 problem; verify size-N designs afterwards with
``parity4.py --designs`` (seed-defined topologies only).

    PYTHONPATH=<differometor-fast>/src python lab/transfer/size4/run_s4.py --size 4 \
        --topology-seed S --optimizer-seed O --budget SECONDS --out DIR \
        [--library run_data/size4/lib/endpoint_library-s4.json] [--band supernova] [--kind dense]
        [--topology AAAB...-SLSS...]   (explicit topology; --topology-seed is then only a label)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
FUSED2 = REPO / ".journal" / "day-review-20261011" / "fused2"


def pop_opt(argv: list[str], flag: str, default=None):
    if flag not in argv:
        return default
    i = argv.index(flag)
    value = argv[i + 1]
    del argv[i:i + 2]
    return value


def main() -> None:
    argv = sys.argv[1:]
    size = int(pop_opt(argv, "--size", 4))
    topology = pop_opt(argv, "--topology")  # explicit topology string (e.g. a dataset.h5 setup)
    if "--self-check" in argv:
        sys.exit("--self-check rebuilds a size-3 problem; use parity4.py --designs instead")
    sys.path.insert(0, str(FUSED2))
    import differometor_fast as dff
    import fused_runner

    orig = dff.make_fast_objective

    def sized(topology_seed, *, problem_kwargs=None, **kw):
        pk = dict(problem_kwargs or {})
        pk["size"] = size
        if topology:
            pk["topology"] = topology
        kw["allow_unverified"] = True
        return orig(None if topology else topology_seed, problem_kwargs=pk, **kw)

    dff.make_fast_objective = sized
    sys.argv = [str(FUSED2 / "fused_runner.py"), *argv]
    try:
        fused_runner.main()
    finally:
        out = Path(argv[argv.index("--out") + 1]) / "result.json"
        if out.exists():  # tag the record (fused_runner writes it with exclusive create)
            res = json.loads(out.read_text())
            res["size"] = size
            if topology:
                res["topology"] = topology
            res["wrapper"] = os.path.relpath(__file__, REPO)
            out.write_text(json.dumps(res))


if __name__ == "__main__":
    main()
