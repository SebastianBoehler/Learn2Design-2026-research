"""GX1 run: CT1's runner (lab/ct1/runner.py, unchanged; fused2/fused_runner.py underneath) with the algorithm
replaced by GX1 (gx1_algo.py). GX1 flags are consumed here, everything else goes to CT1's runner.

    CT1_HX1_DIR=<hx1> PYTHONPATH=<dff>/src:<fused2> python gx1_runner.py [--draw D] [--pe-lambda L] [--split] \
        --policy global --global-frac 0.40 --threshold -0.3 --steered <steered-r14.py> <CT1/S2fTX flags>
The result.json `ct1` record gains `gx1` (draw, seeds used, PE hand-over/commit records, SPLIT halves) and the
GX1 source hashes.
"""
import argparse
import hashlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CT1 = Path(os.environ.get("GX1_CT1_DIR", HERE.parent / "ct1"))
GX1_SOURCES = ("gx1_algo.py", "gx1_pe.py", "gx1_clock.py", "gx1_runner.py")


def parse(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--draw", type=int, default=1)
    ap.add_argument("--pe-lambda", type=float, default=None)
    ap.add_argument("--split", action="store_true")
    g, rest = ap.parse_known_args(argv)
    if g.draw < 1:
        ap.error("--draw >= 1")
    return g, rest


def main(argv=None):
    g, rest = parse(sys.argv[1:] if argv is None else argv)
    sys.path.insert(0, str(CT1))
    sys.path.insert(0, str(HERE))
    import algo
    import gx1_algo

    hashes = {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in GX1_SOURCES}

    def make(**kw):
        alg = gx1_algo.GX1(draw=g.draw, pe_lambda=g.pe_lambda, split=g.split, **kw)
        alg.gx1["sources_sha256"] = hashes
        return alg

    algo.CT1 = make  # ct1/runner.py does `from algo import CT1` inside main()
    import runner
    runner.main(rest)


if __name__ == "__main__":
    main()
