"""Durable, failure-reporting remote environment setup for EXP-075."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback

PACKAGES = (
    "jax[cuda12]==0.9.0.1",
    "optax==0.2.8",
    "dfbench==0.3.3",
    "differometor==0.0.5",
    "h5py==3.16.0",
    "numpy==2.4.6",
)


def _write_durable(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(payload, stream, allow_nan=False, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    descriptor = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def run(output: Path, venv: Path, source: str, remote_root: Path) -> dict:
    identity = {
        "schema_version": 1,
        "experiment": "EXP-075-replicated-parallel8",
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
            "from lab.experiments.exp075.identity import require_source; "
            f"assert require_source({source!r}) == {source!r}"
        )
        subprocess.run(
            [str(python), "-c", check],
            cwd=remote_root,
            env=os.environ | {"PYTHONPATH": str(remote_root), "PYTHONHASHSEED": "0"},
            check=True,
            timeout=120,
        )
        row = identity | {"status": "success", "packages": list(PACKAGES)}
        _write_durable(output, row)
        return row
    except BaseException as error:
        _write_durable(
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
    result = run(args.output, args.venv, args.source, args.remote_root)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
