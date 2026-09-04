"""Create the pinned EXP-081 runtime and execute its zero-evaluation probe."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback

from lab.campaigns.durable_json import write_json_durable

from . import protocol
from .identity import require_source

PACKAGES = (
    "jax[cuda13]==0.9.0.1",
    "dfbench[cuda13]==0.3.3",
    "differometor==0.0.5",
    "optax==0.2.8",
    "numpy==2.4.6",
    "h5py==3.16.0",
)


def bootstrap(venv: Path, output: Path, source: str) -> None:
    source = require_source(source)
    if venv.exists():
        raise RuntimeError("EXP-081 runtime path must be fresh")
    try:
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        python = venv / "bin/python"
        subprocess.run(
            [
                str(python),
                "-m",
                "pip",
                "install",
                "--disable-pip-version-check",
                "--no-input",
                "--only-binary=:all:",
                *PACKAGES,
            ],
            check=True,
        )
        environment = dict(os.environ)
        environment.update(
            {
                "JAX_ENABLE_X64": "1",
                "PYTHONHASHSEED": "0",
            }
        )
        subprocess.run(
            [
                str(python),
                "-m",
                "lab.experiments.exp081.probe",
                "--output",
                str(output),
                "--source",
                source,
            ],
            check=True,
            env=environment,
        )
    except BaseException as error:
        if not output.exists():
            write_json_durable(
                output,
                {
                    "schema_version": 1,
                    "experiment": protocol.EXPERIMENT,
                    "stage": "runtime-probe",
                    "status": "failed",
                    "campaign_source_fingerprint": source,
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "traceback": traceback.format_exc(),
                    "objective_evaluations": 0,
                    "performance_promotion_authorized": False,
                    "submission_mutation_authorized": False,
                },
            )
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--venv", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    bootstrap(**vars(args))
    print(json.dumps({"status": "success", "objective_evaluations": 0}), flush=True)


if __name__ == "__main__":
    main()
