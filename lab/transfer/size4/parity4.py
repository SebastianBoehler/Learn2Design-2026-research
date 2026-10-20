"""Size-4 CPU parity of differometor-fast against plain differometor.

Reuses differometor-fast's own harness (scripts/parity.py), whose run_topology builds
size-3 problems; we rebind its make_uifo_problem so the same protocol runs at ``--size``.

    ~/Documents/GitHub/differometor-fast/.venv/bin/python lab/transfer/size4/parity4.py \
        --grid gravitune:supernova --random-seeds 4 --out run_data/size4/parity_supernova.jsonl
"""
from __future__ import annotations

import os
import sys

import differometor_fast as dff

FAST_REPO = os.path.expanduser("~/Documents/GitHub/differometor-fast")
sys.path.insert(0, os.path.join(FAST_REPO, "scripts"))
import parity  # noqa: E402  (differometor-fast/scripts/parity.py)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    size = 4
    if "--size" in argv:
        i = argv.index("--size")
        size = int(argv[i + 1])
        del argv[i:i + 2]
    orig = dff.make_uifo_problem

    def sized(grid, **kw):
        kw["size"] = size
        return orig(grid, **kw)

    parity.dff = type(sys)("dff_sized")  # module proxy: everything from dff except the sized builder
    parity.dff.__dict__.update(dff.__dict__)
    parity.dff.make_uifo_problem = sized
    return parity.main(argv)


if __name__ == "__main__":
    main()
