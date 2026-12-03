"""Build a standalone candidate by changing only the fresh starts of frozen BASE."""

import argparse
import hashlib
import inspect
from pathlib import Path

import numpy as np

from lab.agentkit.paths import BASE_METHOD


BASE_SHA = "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f"
START_LINE = "    X = np.asarray(ctx.transplant_all(), float)\n"


def cavity_starts(ctx, starts):
    """Use half the fresh draws to sample mirror transmission over five decades."""
    first_fresh = len(ctx.library)
    first_changed = first_fresh + (len(starts) - first_fresh) // 2
    mirrors = np.array([
        kind == "reflectivity" and "center" not in str(key).lower()
        for key, kind in zip(ctx.keys, ctx.kinds)
    ], dtype=bool)
    if first_changed >= len(starts) or not np.any(mirrors):
        raise ValueError("cavity starts require fresh rows and mirror reflectivities")

    lower = np.asarray(ctx.lb)[mirrors]
    upper = np.asarray(ctx.ub)[mirrors]
    uniform = (starts[first_changed:, mirrors] - lower) / (upper - lower)
    # BASE draws these coordinates uniformly in the box. Reuse those same
    # draws and consume no RNG draws before BASE selects its starting pool.
    transmission = 10.0 ** (-5.0 * uniform)
    starts[first_changed:, mirrors] = upper - (upper - lower) * transmission
    ctx.log("cavity starts:", len(starts) - first_changed, "rows,", int(mirrors.sum()), "mirrors")


def build(output):
    source = BASE_METHOD.read_bytes()
    if hashlib.sha256(source).hexdigest() != BASE_SHA:
        raise ValueError("unexpected BASE source hash")
    base = source.decode()
    if base.count(START_LINE) != 1:
        raise ValueError("expected one BASE start-pool statement")
    candidate = base.replace(START_LINE, START_LINE + "    cavity_starts(ctx, X)\n")
    candidate += "\n\n" + inspect.getsource(cavity_starts)
    with output.open("x") as handle:
        handle.write(candidate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
