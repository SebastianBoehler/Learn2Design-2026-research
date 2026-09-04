"""Execute the frozen staged EXP-082 campaign in isolated subprocesses."""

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
from .analysis import summarize_full, summarize_short, summarize_stage_a
from .identity import require_source


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run(module: str, arguments: list[str], cache: Path) -> None:
    environment = dict(os.environ)
    environment["JAX_COMPILATION_CACHE_DIR"] = str(cache)
    subprocess.run([sys.executable, "-m", module, *arguments], check=True, env=environment)


def _load_or_run_short(task: tuple[int, int, int], raw_dir: Path, probe: Path, source: str) -> dict:
    topology, optimizer_seed, replicate = task
    task_id = protocol.pair_id(*task)
    root = raw_dir / "short" / task_id
    output = root / "pair.json"
    if not output.exists():
        _run(
            "lab.experiments.exp082.pair_worker",
            [
                "--topology", str(topology),
                "--optimizer-seed", str(optimizer_seed),
                "--replicate", str(replicate),
                "--source", source,
                "--probe-path", str(probe),
                "--output", str(output),
            ],
            raw_dir / "jax-cache" / task_id,
        )
    return json.loads(output.read_text(encoding="utf-8"))


def _load_or_run_full(task: tuple[int, int], raw_dir: Path, probe: Path, source: str) -> dict:
    topology, optimizer_seed = task
    task_id = protocol.full_id(*task)
    root = raw_dir / "full" / task_id
    output = root / "pair.json"
    if not output.exists():
        _run(
            "lab.experiments.exp082.full_worker",
            [
                "--topology", str(topology),
                "--optimizer-seed", str(optimizer_seed),
                "--source", source,
                "--probe-path", str(probe),
                "--output", str(output),
            ],
            raw_dir / "jax-cache" / task_id,
        )
    return json.loads(output.read_text(encoding="utf-8"))


def _manifest(rows: list[dict], raw_dir: Path) -> list[dict]:
    manifest = []
    for row in rows:
        stage = "full" if row.get("stage") == "four-hour-transfer" else "short"
        path = raw_dir / stage / row["task_id"] / "pair.json"
        manifest.append({"task_id": row["task_id"], "path": str(path), "sha256": _sha256(path)})
    return manifest


def run(output: Path, raw_dir: Path, probe: Path, source: str) -> dict:
    source = require_source(source)
    if output.exists():
        existing = json.loads(output.read_text(encoding="utf-8"))
        if existing.get("status") == "complete" and existing.get("campaign_source_fingerprint") == source:
            return existing
        raise RuntimeError("existing EXP-082 summary is not reusable")
    stage_a_rows = [_load_or_run_short(task, raw_dir, probe, source) for task in protocol.stage_a_matrix()]
    stage_a = summarize_stage_a(stage_a_rows, source)
    stage_a_path = output.parent / "stage_a_summary.json"
    write_json_durable(stage_a_path, stage_a)
    if not stage_a["continue_campaign"]:
        final = {
            "schema_version": 1,
            "experiment": protocol.EXPERIMENT,
            "status": "complete",
            "campaign_source_fingerprint": source,
            "decision": stage_a["decision"],
            "stage_a": {"path": str(stage_a_path), "sha256": _sha256(stage_a_path)},
            "short_rows": _manifest(stage_a_rows, raw_dir),
            "four_hour_pairs_run": 0,
            "submission_mutation_authorized": False,
        }
        write_json_durable(output, final)
        return final
    stage_b_rows = [_load_or_run_short(task, raw_dir, probe, source) for task in protocol.stage_b_matrix()]
    short_rows = stage_a_rows + stage_b_rows
    short = summarize_short(short_rows, source)
    short_path = output.parent / "short_summary.json"
    write_json_durable(short_path, short)
    full_rows = []
    if short["stage_c_eligible"]:
        full_rows = [_load_or_run_full(task, raw_dir, probe, source) for task in protocol.full_matrix()]
        full = summarize_full(full_rows, source)
        full_path = output.parent / "four_hour_summary.json"
        write_json_durable(full_path, full)
        decision = full["decision"]
        full_reference = {"path": str(full_path), "sha256": _sha256(full_path)}
    else:
        decision = short["decision"]
        full_reference = None
    final = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "complete",
        "campaign_source_fingerprint": source,
        "decision": decision,
        "stage_a": {"path": str(stage_a_path), "sha256": _sha256(stage_a_path)},
        "short": {"path": str(short_path), "sha256": _sha256(short_path)},
        "four_hour": full_reference,
        "short_rows": _manifest(short_rows, raw_dir),
        "four_hour_rows": _manifest(full_rows, raw_dir),
        "four_hour_pairs_run": len(full_rows),
        "performance_promotion_authorized": False,
        "submission_mutation_authorized": False,
    }
    write_json_durable(output, final)
    return final


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--probe", type=Path, required=True)
    parser.add_argument("--source", required=True)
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
                    "submission_mutation_authorized": False,
                },
            )
        raise
    print(json.dumps({"status": summary["status"], "decision": summary["decision"]}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
