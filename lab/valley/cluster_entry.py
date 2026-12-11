"""Cluster entry for the VALLEY-inspired runner as a lab `runner` method (lab/agentkit/*/job.sbatch).

The job runs this file from `$R/fused2` with `LAB_SRC=$R/src`. The package is deployed to `$R/src/pkg/lab/valley`
(project.json `deploy`), the engine tree with `symmetry.py` is the working directory, and the donor library is
`$R/libs/lib-v6.json` unless `VALLEY_LIBRARY` names another file. The job script appends the S2fTX flags
`--library assets/lib-v5.json`; that library is replaced here, because the VALLEY runner's starts use lib-v6 and
submit.sh accepts no path-valued flags besides the library form.
"""
import os
import sys
from pathlib import Path


def rewrite(argv, library):
    out, skip = [], False
    for i, token in enumerate(argv):
        if skip:
            skip = False
            continue
        if token == "--library":
            skip = True
            continue
        if token.startswith("--library="):
            continue
        out.append(token)
    return out + ["--library", str(library)]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    here = Path.cwd()
    os.environ.setdefault("VALLEY_FUSED", str(here))
    src = os.environ.get("LAB_SRC")
    if not src:
        raise SystemExit("LAB_SRC is unset; run through lab/agentkit/*/job.sbatch")
    sys.path.insert(0, str(Path(src) / "pkg"))
    library = Path(os.environ.get("VALLEY_LIBRARY", here.parent / "libs/lib-v6.json"))
    if not library.is_file():
        raise SystemExit(f"donor library missing: {library}")
    from lab.valley.runner import main as run

    return run(rewrite(argv, library))


if __name__ == "__main__":
    raise SystemExit(main())
