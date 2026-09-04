"""File interface for the detached ML Cloud Slurm controller."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Protocol

from .durable_artifacts import write_json_durable_no_clobber
from .slurm_controller import Scheduler, SlurmController
from .slurm_scheduler import SubprocessSlurmScheduler
from .slurm_spec import SlurmJobSpec, SlurmTerminal


class Controller(Protocol):
    def run(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal: ...
    def recover(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal: ...


def run_from_files(
    spec_path: Path,
    batch_path: Path,
    scheduler: Scheduler | None = None,
    *,
    recover: bool = False,
) -> SlurmTerminal:
    value = json.loads(spec_path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError("Slurm specification must be a JSON object")
    spec = SlurmJobSpec.from_dict(value)
    batch = batch_path.read_bytes()
    if scheduler is None:
        scheduler = SubprocessSlurmScheduler(terminal_timeout_seconds=spec.controller_timeout_seconds)
    controller = SlurmController(scheduler)
    return controller.recover(spec, batch) if recover else controller.run(spec, batch)


def run_and_record_outcome(
    spec_path: Path,
    batch_path: Path,
    outcome_path: Path,
    scheduler: Scheduler | None = None,
    *,
    recover: bool = False,
) -> dict[str, object]:
    """Persist one terminal controller acknowledgement for detached observers."""
    identity: dict[str, object] = {}
    try:
        value = json.loads(spec_path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise TypeError("Slurm specification must be a JSON object")
        spec = SlurmJobSpec.from_dict(value)
        identity = {
            "task_id": spec.task_id,
            "experiment": spec.experiment,
            "submission_nonce": spec.submission_nonce,
            "cluster": spec.cluster,
            "user": spec.user,
            "source_sha256": spec.source_sha256,
            "script_sha256": spec.script_sha256,
        }
        terminal = run_from_files(spec_path, batch_path, scheduler, recover=recover)
        terminal_row = json.loads((spec.campaign_dir / "terminal.json").read_text(encoding="utf-8"))
        row: dict[str, object] = {
            "schema": "learn2design.slurm-controller-outcome.v1",
            **identity,
            "status": "success",
            "job_id": terminal.job_id,
            "state": terminal.state,
            "exit_code": terminal.exit_code,
            "elapsed": terminal.elapsed,
            "result_sha256": terminal_row["result_sha256"],
        }
    except Exception as error:
        row = {
            "schema": "learn2design.slurm-controller-outcome.v1",
            **identity,
            "status": "failed",
            "error_type": type(error).__name__,
            "error": str(error),
        }
    write_json_durable_no_clobber(outcome_path, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("run", "recover"))
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--script", type=Path, required=True)
    parser.add_argument("--outcome", type=Path, required=True)
    args = parser.parse_args()
    outcome = run_and_record_outcome(
        args.spec,
        args.script,
        args.outcome,
        recover=args.action == "recover",
    )
    print(json.dumps(outcome, sort_keys=True), flush=True)
    if outcome["status"] != "success":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
