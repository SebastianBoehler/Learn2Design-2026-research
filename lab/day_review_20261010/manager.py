"""Future-only CPU supervisor; exact gates and one attempt per science job."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as persist
from lab.campaigns.slurm_cli import run_and_record_outcome
from lab.campaigns.slurm_scheduler import SubprocessSlurmScheduler
from .manager_manifest import load_campaign, require_gate


def utc_now():
    return datetime.now(timezone.utc)


def _run_science(item, gates, deadline, now, scheduler_factory):
    row, spec, worker = item
    receipt_path = spec.campaign_dir / "control/manager-dispatch.json"
    started = now()
    record = {"schema": "learn2design.day-review-dispatch.v1", "task_id": spec.task_id,
        "topology_seed": worker["topology_seed"], "optimizer_seed": worker["optimizer_seed"],
        "source_sha256": spec.source_sha256, "script_sha256": spec.script_sha256,
        "controller_dispatch_utc": started.isoformat(), "release_deadline_utc": deadline.isoformat(),
        "dispatch_is_not_actual_release_or_worker_start": True}
    if receipt_path.exists():
        raise FileExistsError(f"science dispatch identity already exists: {receipt_path}")
    dispatched = False
    try:
        if started >= deadline:
            record.update(status="deadline-skipped", submitted=False)
        else:
            witnesses = [require_gate(gates[gate], worker["package_sha256"], worker["sources"]) for gate in row["gate_ids"]]
            if now() >= deadline:
                record.update(status="deadline-skipped", submitted=False, gates=witnesses)
            else:
                # The shared held/persist/readback/release controller is unchanged.
                persist(receipt_path, {**record, "status": "controller-dispatched", "gates": witnesses})
                dispatched = True
                outcome = run_and_record_outcome(Path(row["spec_path"]), Path(row["script_path"]),
                    spec.campaign_dir / "control/outcome.json", scheduler=scheduler_factory(spec))
                record.update(controller_outcome=outcome, status="controller-failed")
                if outcome["status"] == "success":
                    result = json.loads(spec.result_path.read_text())
                    record.update(status="completed" if result.get("status") == "success" else result.get("status", "result-failed"),
                        worker_status=result.get("status"), worker_start_utc=result.get("worker_start_utc"))
                persist(spec.campaign_dir / "control/manager-final.json", record)
                return record
    except Exception as error:
        record.update(status="failed", error_type=type(error).__name__, error=str(error))
    persist(spec.campaign_dir / "control/manager-final.json" if dispatched else receipt_path, record)
    return record


def run_manager(manifest_path, manifest_sha256, job_id, *, now=utc_now, scheduler_factory=None):
    manifest, manager, gates, jobs = load_campaign(manifest_path, manifest_sha256)
    if not str(job_id).isdigit():
        raise ValueError("CPU manager must have its exact numeric Slurm job ID")
    expected = manager.identity(str(job_id))
    observed = json.loads((manager.campaign_dir / "identity.json").read_text())
    if observed != expected:
        raise ValueError("CPU manager durable identity mismatch")
    attempt = {"schema": "learn2design.day-review-manager-attempt.v1", "job_id": str(job_id),
               "manifest_sha256": manifest_sha256, "started_utc": now().isoformat(),
               "science_tasks": [spec.task_id for _, spec, _ in jobs]}
    persist(manager.campaign_dir / "manager-attempt.json", attempt)
    deadline = datetime.fromisoformat(manifest["release_deadline_utc"])
    if scheduler_factory is None:
        scheduler_factory = lambda spec: SubprocessSlurmScheduler(terminal_timeout_seconds=spec.controller_timeout_seconds)
    # Each independent controller waits on its own exact job. Slurm/QOS decides admission.
    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        futures = [pool.submit(_run_science, item, gates, deadline, now, scheduler_factory) for item in jobs]
        outcomes = []
        for item, future in zip(jobs, futures):
            try:
                outcomes.append(future.result())
            except Exception as error:
                outcomes.append({"task_id": item[1].task_id, "status": "failed",
                                 "error_type": type(error).__name__, "error": str(error)})
    result = {**attempt,
              "schema": "learn2design.day-review-manager-result.v1", "finished_utc": now().isoformat(),
              "results": outcomes, "all_success": all(r["status"] == "completed" for r in outcomes)}
    persist(manager.result_path, result)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    result = run_manager(args.manifest, args.manifest_sha256, os.environ["SLURM_JOB_ID"])
    print(json.dumps(result, sort_keys=True), flush=True)
    if not result["all_success"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
