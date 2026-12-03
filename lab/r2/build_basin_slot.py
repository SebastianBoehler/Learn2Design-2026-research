"""Build a standalone runner that reserves at most one competitive basin slot."""

import argparse
import inspect
from pathlib import Path

import numpy as np

from lab.r2 import valley_runner
from lab.r2.valley_runner import sigmoid


def protect_slot(best, best_z, rows):
    if len(rows) != 4:
        return rows
    unit = sigmoid(best_z)
    protected = rows[:3]
    if np.min(np.sqrt(np.mean((unit[rows[-1]] - unit[protected]) ** 2, axis=1))) >= 0.45:
        return rows

    for candidate in np.argsort(best, kind="stable"):
        merit = best[candidate]
        if not np.isfinite(merit) or merit >= 0 or merit > best[rows[-1]] + 0.10:
            break
        distances = np.sqrt(np.mean((unit[candidate] - unit[protected]) ** 2, axis=1))
        if np.min(distances) >= 0.45:
            print(f"basin-slot: {rows[-1]} -> {candidate}, merit {merit:.6f}", flush=True)
            return [*protected, int(candidate)]
    return rows


def install():
    import algo

    base_commit = algo.commit_rows

    def commit(best, best_z, k, min_u):
        rows = base_commit(best, best_z, k, min_u)
        return protect_slot(best, best_z, rows) if k == 4 else rows

    algo.commit_rows = commit


def build(output):
    source = inspect.getsource(valley_runner)
    imports = source[source.index("import base64"):source.index("LINEAGE_U =")]
    main = source[source.index("def main()"):]
    main = main.replace("    valley_u, argv = pop_flags(sys.argv[1:])", "    argv = sys.argv[1:]")
    main = main.replace("    install(valley_u)", "    install()")
    main = "\n".join(line for line in main.splitlines() if 'print(f"valley_runner:' not in line)
    replacement = inspect.getsource(protect_slot) + "\n\n" + inspect.getsource(install) + "\n\n"
    with output.open("x") as handle:
        handle.write('"""BASE with one competitive basin protected at commit."""\n' + imports + "\n\n"
                     + inspect.getsource(sigmoid) + "\n\n" + replacement + main + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
