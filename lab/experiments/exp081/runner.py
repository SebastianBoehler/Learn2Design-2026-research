"""Run the frozen EXP-081 probe and three repeats in fresh processes."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback

from lab.campaigns.durable_json import write_json_durable

from . import protocol
from .analysis import summarize_rows
from .identity import require_source


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_module(module: str, arguments: list[str], environment: dict | None = None) -> None:
    subprocess.run(
        [sys.executable, "-m", module, *arguments],
        check=True,
        env=environment,
    )


def run(output: Path, source: str, probe_path: Path | None = None, raw_dir: Path | None = None) -> dict:
    source = require_source(source)
    probe_path = probe_path or output.parent / "runtime_probe.json"
    raw_dir = raw_dir or output.parent / "raw"
    if not probe_path.exists():
        _run_module(
            "lab.experiments.exp081.probe",
            ["--output", str(probe_path), "--source", source],
        )
    probe = json.loads(probe_path.read_text(encoding="utf-8"))
    rows, row_manifest = [], []
    for replicate in protocol.REPLICATES:
        task = protocol.task_id(replicate)
        destination = raw_dir / f"repeat{replicate}.json"
        environment = dict(os.environ)
        environment["JAX_COMPILATION_CACHE_DIR"] = str(raw_dir / "jax-cache" / task)
        _run_module(
            "lab.experiments.exp081._worker",
            [
                "--replicate",
                str(replicate),
                "--output",
                str(destination),
                "--probe",
                str(probe_path),
                "--source",
                source,
            ],
            environment,
        )
        rows.append(json.loads(destination.read_text(encoding="utf-8")))
        row_manifest.append({"replicate": replicate, "path": str(destination), "sha256": _sha256(destination)})
    summary = summarize_rows(rows, probe, source) | {
        "runtime_probe": {"path": str(probe_path), "sha256": _sha256(probe_path)},
        "raw_rows": row_manifest,
        "execution_isolation": (
            "one_allocation; sequential fresh Python process and fresh task-local JAX cache per repeat"
        ),
    }
    write_json_durable(output, summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--probe", dest="probe_path", type=Path)
    parser.add_argument("--raw-dir", type=Path)
    args = parser.parse_args()
    try:
        summary = run(**vars(args))
    except BaseException as error:
        if not args.output.exists():
            write_json_durable(
                args.output,
                {
                    "schema_version": 1,
                    "experiment": protocol.EXPERIMENT,
                    "status": "failed",
                    "campaign_source_fingerprint": args.source,
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "traceback": traceback.format_exc(),
                    "performance_promotion_authorized": False,
                    "e1_launch_authorized": False,
                    "submission_mutation_authorized": False,
                },
            )
        raise
    print(
        json.dumps(
            {"status": summary["status"], "decision": summary["decision"], "repeats": 3},
            sort_keys=True,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
