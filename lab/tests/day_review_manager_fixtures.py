"""Local scheduler fixtures only; never used by campaign code."""
import hashlib
import json
from pathlib import Path

from lab.campaigns.slurm_spec import SlurmJob, SlurmTerminal
from lab.day_review_20261010.specs import freeze_job, infra_spec, manager_spec, qualification_spec, science_spec
from lab.tests.slurm_fixtures import FakeScheduler


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True))
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def campaign(tmp_path, count=2):
    tmp_path.mkdir(parents=True, exist_ok=True)
    source = tmp_path / "source.txt"
    source.write_text("fixture closure\n")
    sources = {str(source): hashlib.sha256(source.read_bytes()).hexdigest()}
    source_sha = hashlib.sha256(json.dumps(sources, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    source_ref = save(tmp_path / "sources.json", {"schema": "learn2design.day-review-sources.v1",
                      "files": sources, "source_sha256": source_sha})
    gates = []
    for name, package in (("infrastructure", None), ("package", "b" * 64)):
        directory = tmp_path / "gates" / name
        common = dict(task_id=name, nonce="gate-" + name, campaign_dir=directory,
                      source_sha256=source_sha, python="/usr/bin/python", repo=tmp_path)
        if package:
            spec, _ = qualification_spec(**common, worker_manifest_path=directory / "worker.json",
                                         worker_manifest_sha256="a" * 64)
        else:
            spec, _ = infra_spec(**common, manifest_path=directory / "infra.json", manifest_sha256="a" * 64)
        identity = spec.identity("900" if package is None else "901")
        result = {"status": "success", "task_id": name, "package_sha256": package, "worker_sources": sources}
        if package:
            runtime = save(directory / "runtime.json", {"status": "success"})
            directory.joinpath("history.npz").write_bytes(b"fixture history bytes")
            result.update(kind="qualification", budget_seconds=2100, runtime_sha256=runtime["sha256"],
                history_sha256=hashlib.sha256(directory.joinpath("history.npz").read_bytes()).hexdigest())
        else:
            result.update(schema="learn2design.day-review-infra.v1", objective_calls=0)
        result_ref = save(spec.result_path, result)
        save(directory / "identity.json", identity)
        terminal = {**identity, "schema": "learn2design.slurm-terminal.v1",
                    "state": "COMPLETED", "exit_code": "0:0", "elapsed": "00:10:00",
                    "result_sha256": result_ref["sha256"]}
        save(directory / "terminal.json", terminal)
        save(directory / "control/outcome.json", {**terminal, "status": "success"})
        gate = {"gate_id": name, "job_id": identity["job_id"], "spec": spec.as_dict()}
        if package:
            gate["package_sha256"] = package
        gates.append(gate)
    qualification_ref = save(tmp_path / "qualification.json", {
        "schema": "learn2design.day-review-qualification.v1",
        "source_manifest_sha256": source_ref["sha256"], "gates": gates})
    jobs, specifications = [], []
    for i in range(count):
        directory = tmp_path / "tasks" / f"science-{i}"
        worker = {"schema": "learn2design.day-review-worker.v1", "kind": "science",
                  "task_id": f"science-{i}", "task_dir": str(directory),
                  "topology_seed": i + 1, "optimizer_seed": 2026101001,
                  "budget_seconds": 14400, "latest_start_utc": "2026-10-10T14:15:00Z",
                  "package_sha256": "b" * 64, "sources": sources}
        worker_ref = save(directory / "worker.json", worker)
        spec, batch = science_spec(task_id=worker["task_id"], nonce=f"day-science-{i}",
            campaign_dir=directory, source_sha256=source_sha, python="/usr/bin/python", repo=tmp_path,
            worker_manifest_path=worker_ref["path"], worker_manifest_sha256=worker_ref["sha256"])
        spec_path, script_path = freeze_job(spec, batch)
        specifications.append(spec)
        jobs.append({"spec_path": str(spec_path), "script_path": str(script_path),
                     "worker_manifest_path": worker_ref["path"], "worker_manifest_sha256": worker_ref["sha256"],
                     "gate_ids": ["infrastructure", "package"]})
    manager_dir = tmp_path / "tasks/manager"
    manager_spec_path = manager_dir / "control/spec.json"
    manifest = {"schema": "learn2design.day-review-manager.v1", "manager_spec_path": str(manager_spec_path),
                "source_manifest": source_ref, "qualification_manifest": qualification_ref,
                "release_deadline_utc": "2026-10-10T14:15:00+00:00", "science": jobs}
    reference = save(tmp_path / "manager.json", manifest)
    manager, batch = manager_spec(task_id="manager", nonce="day-manager", campaign_dir=manager_dir,
        source_sha256=source_sha, python="/usr/bin/python", repo=tmp_path,
        manager_partition="v100-galvani", manifest_path=reference["path"], manifest_sha256=reference["sha256"])
    freeze_job(manager, batch)
    save(manager_dir / "identity.json", manager.identity("800"))
    return Path(reference["path"]), reference["sha256"], manager, specifications, gates


class CampaignScheduler(FakeScheduler):
    def __init__(self, spec, *, fail=False, barrier=None):
        super().__init__(spec.result_path)
        self.fail, self.barrier = fail, barrier
        job_id = str(1000 + int(spec.task_id.rsplit("-", 1)[1]))
        self.job = SlurmJob(job_id=job_id, job_name=spec.job_name, cluster=spec.cluster,
            user=spec.user, account=spec.account, partition=spec.partition, qos=spec.qos,
            comment=spec.submission_nonce, state="PENDING", held=True, nodes=1, tasks=1,
            cpus=spec.cpus, gpus=spec.gpus, memory=spec.memory, time_limit=spec.time_limit,
            stdout_path=str(spec.stdout_path).replace("%j", job_id),
            stderr_path=str(spec.stderr_path).replace("%j", job_id), work_dir=str(spec.campaign_dir))

    def live_cluster(self):
        return self.job.cluster

    def live_user(self):
        return self.job.user

    def submit_held(self, spec, batch):
        self.submissions += 1
        return self.job.job_id

    def inspect(self, job_id):
        assert job_id == self.job.job_id
        return self.job

    def release(self, job_id):
        if self.barrier:
            self.barrier.wait(timeout=5)
        self.released.append(job_id)
        save(self.result_path, {"status": "success", "worker_start_utc": "2026-10-10T08:00:00Z"})

    def terminal(self, job_id):
        return SlurmTerminal(job_id, "OUT_OF_MEMORY" if self.fail else "COMPLETED",
                             "1:0" if self.fail else "0:0", "00:00:03")
