"""Run frozen-evidence consumers inside an extracted ``git archive HEAD``."""

from __future__ import annotations

import argparse
from io import BytesIO
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile


PYTHON_TESTS = (
    "lab/tests/test_exp067_evidence.py",
    "lab/tests/test_exp067_protocol.py",
    "lab/tests/test_exp067_summary.py",
    "lab/tests/test_exp067_sources.py",
    "lab/tests/test_exp067_policy.py",
    "concept_lab/tests/test_build_data.py",
)
NODE_TESTS = (
    "concept_lab/tests/evidence-plots.test.mjs",
    "concept_lab/tests/state.test.mjs",
)


def run_smoke(repo_root: Path, python: Path) -> None:
    root = Path(repo_root).resolve()
    interpreter = Path(python)
    if not interpreter.is_absolute() or not interpreter.is_file():
        raise ValueError("--python must be an absolute existing interpreter path")
    packed = subprocess.run(
        ["git", "archive", "--format=tar", "HEAD"],
        cwd=root,
        check=True,
        stdout=subprocess.PIPE,
    ).stdout
    with tempfile.TemporaryDirectory(prefix="learn2design-clean-clone-") as directory:
        extracted = Path(directory)
        with tarfile.open(fileobj=BytesIO(packed), mode="r:") as archive:
            archive.extractall(extracted, filter="data")
        environment = {**os.environ, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
        subprocess.run(
            [
                str(interpreter),
                "-m",
                "pytest",
                "-q",
                "-o",
                "addopts=",
                *PYTHON_TESTS,
            ],
            cwd=extracted,
            env=environment,
            check=True,
        )
        subprocess.run(
            ["node", "--test", *NODE_TESTS],
            cwd=extracted,
            env=environment,
            check=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--python", type=Path, required=True)
    args = parser.parse_args()
    run_smoke(args.repo_root, args.python)


if __name__ == "__main__":
    main()
