"""Durable CUDA-13 evaluator environment setup for EXP-076."""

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

PACKAGES = (
    "jax[cuda13]==0.9.0.1",
    "dfbench[cuda13]==0.3.3",
    "optax==0.2.8",
    "differometor==0.0.5",
    "h5py==3.16.0",
    "numpy==2.4.6",
)


def run(output: Path, venv: Path, source: str, remote_root: Path) -> dict:
    identity = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "campaign_source_fingerprint": source,
    }
    try:
        python = venv / "bin/python"
        if not python.is_file():
            subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True, timeout=300)
        subprocess.run(
            [
                str(python),
                "-m",
                "pip",
                "install",
                "--disable-pip-version-check",
                "--quiet",
                *PACKAGES,
            ],
            check=True,
            timeout=1_500,
        )
        subprocess.run([str(python), "-m", "pip", "check"], check=True, timeout=120)
        check = (
            "from lab.experiments.exp076.identity import require_source; "
            f"assert require_source({source!r}) == {source!r}"
        )
        subprocess.run(
            [str(python), "-c", check],
            cwd=remote_root,
            env=os.environ | {"PYTHONPATH": str(remote_root), "PYTHONHASHSEED": "0"},
            check=True,
            timeout=120,
        )
        row = identity | {"status": "success", "requested_packages": list(PACKAGES)}
        write_json_durable(output, row)
        return row
    except BaseException as error:
        write_json_durable(
            output,
            identity
            | {
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "traceback": traceback.format_exc(),
            },
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--venv", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--remote-root", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.output, args.venv, args.source, args.remote_root), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
