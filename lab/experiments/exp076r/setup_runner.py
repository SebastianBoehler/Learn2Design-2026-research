"""Durable Python 3.11 environment setup with complete resolver diagnostics."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback

from lab.campaigns.durable_json import write_json_durable
from lab.experiments.exp076.setup_runner import PACKAGES

EXPERIMENT = "EXP-076R-infrastructure-retry"
UV_VERSION = "0.9.5"
PUBLIC_INDEX = "https://pypi.org/simple"


def _environment() -> dict[str, str]:
    blocked = {"PIP_INDEX_URL", "PIP_EXTRA_INDEX_URL", "UV_INDEX", "UV_DEFAULT_INDEX"}
    return {key: value for key, value in os.environ.items() if key not in blocked} | {
        "PYTHONHASHSEED": "0"
    }


def _step(logs: list[dict], label: str, command: list[str], **kwargs: object) -> str:
    result = subprocess.run(
        command,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=_environment(),
        **kwargs,
    )
    logs.append(
        {
            "label": label,
            "command": command,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    )
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, command, result.stdout, result.stderr)
    return result.stdout


def run(output: Path, venv: Path, source: str, retry_source: str, remote_root: Path) -> dict:
    disk = shutil.disk_usage(venv.parent)
    row = {
        "schema_version": 1,
        "experiment": EXPERIMENT,
        "campaign_source_fingerprint": source,
        "retry_source_fingerprint": retry_source,
        "base_interpreter": {"executable": sys.executable, "version": sys.version},
        "target_venv": str(venv),
        "public_index": PUBLIC_INDEX,
        "disk_free_bytes_before": disk.free,
        "steps": [],
    }
    try:
        logs = row["steps"]
        if not (venv / "bin/python").is_file():
            _step(
                logs,
                "install-uv",
                [sys.executable, "-m", "pip", "install", "--index-url", PUBLIC_INDEX, f"uv=={UV_VERSION}"],
                timeout=300,
            )
            _step(
                logs,
                "create-python311-venv",
                [sys.executable, "-m", "uv", "venv", "--python", "3.11", "--managed-python", "--seed", str(venv)],
                timeout=600,
            )
        python = venv / "bin/python"
        target_version = _step(logs, "target-python", [str(python), "--version"], timeout=60).strip()
        if not target_version.startswith("Python 3.11."):
            raise RuntimeError(f"target interpreter is not Python 3.11: {target_version}")
        _step(logs, "pip-debug", [str(python), "-m", "pip", "debug", "--verbose"], timeout=120)
        _step(
            logs,
            "install-evaluator",
            [str(python), "-m", "pip", "install", "--index-url", PUBLIC_INDEX, *PACKAGES],
            timeout=1_500,
        )
        _step(logs, "pip-check", [str(python), "-m", "pip", "check"], timeout=120)
        freeze = _step(logs, "pip-freeze", [str(python), "-m", "pip", "freeze", "--all"], timeout=120)
        check = (
            "from lab.experiments.exp076.identity import require_source; "
            f"assert require_source({source!r}) == {source!r}"
        )
        _step(
            logs,
            "scientific-source-check",
            [str(python), "-c", check],
            cwd=remote_root,
            timeout=120,
        )
        row |= {
            "status": "success",
            "target_python_version": target_version,
            "requested_packages": list(PACKAGES),
            "installed_packages": freeze.splitlines(),
            "disk_free_bytes_after": shutil.disk_usage(venv.parent).free,
        }
        write_json_durable(output, row)
        return row
    except BaseException as error:
        row |= {
            "status": "failed",
            "error_type": type(error).__name__,
            "error": str(error),
            "traceback": traceback.format_exc(),
            "disk_free_bytes_after": shutil.disk_usage(venv.parent).free,
        }
        write_json_durable(output, row)
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--venv", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--retry-source", required=True)
    parser.add_argument("--remote-root", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(**vars(args)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
