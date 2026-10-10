"""Exact local source, job and qualification evidence for the future manager."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

from lab.campaigns.slurm_spec import SlurmJobSpec
from .specs import AUTHORITY, RELEASE_DEADLINE_UTC


def stream_sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def checked_json(reference):
    path = Path(reference["path"])
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("frozen artifact path must be absolute without traversal")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != reference["sha256"]:
        raise ValueError(f"frozen artifact hash mismatch: {path}")
    value = json.loads(content)
    if not isinstance(value, dict):
        raise ValueError("frozen artifact must be a JSON object")
    return value


def source_manifest(reference):
    value = checked_json(reference)
    if value["schema"] != "learn2design.day-review-sources.v1" or not value["files"]:
        raise ValueError("invalid source closure manifest")
    canonical = json.dumps(value["files"], sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != value["source_sha256"]:
        raise ValueError("source closure identity mismatch")
    for path, sha in value["files"].items():
        path = Path(path)
        if not path.is_absolute() or ".." in path.parts:
            raise ValueError("source closure path must be absolute without traversal")
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"source file hash mismatch: {path}")
    return value


def authority(spec, *, manager=False):
    for field, expected in AUTHORITY.items():
        if getattr(spec, field) != expected:
            raise ValueError(f"campaign {field} mismatch")
    if spec.nodes != 1 or spec.tasks != 1:
        raise ValueError("campaign must use one node and one task")
    expected = (0, 1, "2G", "2-00:00:00", 176400) if manager else (1, 2, "32G", "04:30:00", 172800)
    actual = (spec.gpus, spec.cpus, spec.memory, spec.time_limit, spec.controller_timeout_seconds)
    partitions = {"cpu-galvani", "v100-galvani"} if manager else {"a100-galvani"}
    if actual != expected or spec.partition not in partitions:
        raise ValueError("campaign resource or lifetime mismatch")


def load_campaign(path, sha256):
    manifest = checked_json({"path": str(path), "sha256": sha256})
    if manifest["schema"] != "learn2design.day-review-manager.v1":
        raise ValueError("unsupported manager manifest")
    if manifest["release_deadline_utc"] != RELEASE_DEADLINE_UTC:
        raise ValueError("campaign release deadline differs")
    manager = SlurmJobSpec.from_dict(json.loads(Path(manifest["manager_spec_path"]).read_text()))
    authority(manager, manager=True)
    closure = source_manifest(manifest["source_manifest"])
    if manager.source_sha256 != closure["source_sha256"]:
        raise ValueError("manager source identity mismatch")
    qualification = checked_json(manifest["qualification_manifest"])
    if qualification["schema"] != "learn2design.day-review-qualification.v1":
        raise ValueError("unsupported qualification manifest")
    if qualification["source_manifest_sha256"] != manifest["source_manifest"]["sha256"]:
        raise ValueError("qualification source manifest mismatch")
    gates = {g["gate_id"]: g for g in qualification["gates"]}
    if len(gates) != len(qualification["gates"]) or not gates:
        raise ValueError("qualification gates must have distinct identities")
    if any(g["spec"]["source_sha256"] != closure["source_sha256"] for g in gates.values()):
        raise ValueError("qualification gate source identity mismatch")
    jobs, identities = [], set()
    for row in manifest["science"]:
        spec = SlurmJobSpec.from_dict(json.loads(Path(row["spec_path"]).read_text()))
        authority(spec)
        if spec.source_sha256 != closure["source_sha256"]:
            raise ValueError("science source identity mismatch")
        worker = checked_json({"path": row["worker_manifest_path"], "sha256": row["worker_manifest_sha256"]})
        if worker["task_id"] != spec.task_id or Path(worker["task_dir"]) != spec.campaign_dir:
            raise ValueError("worker task identity differs from scheduler specification")
        if worker["kind"] != "science" or worker["budget_seconds"] != 14400:
            raise ValueError("worker kind or scored budget differs")
        if datetime.fromisoformat(worker["latest_start_utc"].replace("Z", "+00:00")) != datetime.fromisoformat(RELEASE_DEADLINE_UTC):
            raise ValueError("worker scored budget or latest start differs")
        if not worker["sources"] or any(closure["files"].get(p) != sha for p, sha in worker["sources"].items()):
            raise ValueError("worker source files are outside frozen closure")
        batch = Path(row["script_path"]).read_bytes()
        if hashlib.sha256(batch).hexdigest() != spec.script_sha256:
            raise ValueError("science batch hash mismatch")
        if "#SBATCH --exclude=galvani-cn213" not in batch.decode():
            raise ValueError("science batch is missing required cn213 exclusion")
        keys = (spec.task_id, spec.submission_nonce, str(spec.campaign_dir))
        if any(key in identities for key in keys):
            raise ValueError("duplicate science task, nonce or campaign directory")
        identities.update(keys)
        if not row["gate_ids"] or not set(row["gate_ids"]).issubset(gates):
            raise ValueError("science task has missing exact qualification gates")
        applicable = [gates[g] for g in row["gate_ids"]]
        if not any("package_sha256" not in g for g in applicable) or not any(
            g.get("package_sha256") == worker["package_sha256"] for g in applicable):
            raise ValueError("science task needs infrastructure and matching package qualification")
        jobs.append((row, spec, worker))
    if not jobs:
        raise ValueError("science manifest must not be empty")
    return manifest, manager, gates, jobs


def require_gate(gate, package_sha256, sources):
    spec = SlurmJobSpec.from_dict(gate["spec"])
    for field, expected in AUTHORITY.items():
        if getattr(spec, field) != expected:
            raise ValueError(f"gate {field} mismatch")
    expected_wall = "00:45:00" if "package_sha256" in gate else "00:10:00"
    resources = (spec.partition, spec.nodes, spec.tasks, spec.gpus, spec.cpus,
                 spec.memory, spec.time_limit, spec.controller_timeout_seconds)
    if resources != ("a100-galvani", 1, 1, 1, 2, "32G", expected_wall, 7200):
        raise ValueError("qualification gate resource or lifetime mismatch")
    job_id = str(gate["job_id"])
    if not job_id.isdigit():
        raise ValueError("qualification job ID must be numeric")
    expected = spec.identity(job_id)
    root = spec.campaign_dir
    identity = json.loads((root / "identity.json").read_text())
    terminal = json.loads((root / "terminal.json").read_text())
    outcome = json.loads((root / "control/outcome.json").read_text())
    result_bytes = spec.result_path.read_bytes()
    result_sha = hashlib.sha256(result_bytes).hexdigest()
    if identity != expected:
        raise ValueError("qualification durable identity mismatch")
    for field, value in expected.items():
        if field != "schema" and terminal.get(field) != value:
            raise ValueError(f"qualification terminal {field} mismatch")
    if terminal.get("state") != "COMPLETED" or terminal.get("exit_code") != "0:0":
        raise ValueError("qualification did not complete successfully")
    if terminal.get("result_sha256") != result_sha or outcome.get("result_sha256") != result_sha:
        raise ValueError("qualification result hash mismatch")
    for field in ("job_id", "task_id", "submission_nonce", "cluster", "user", "source_sha256", "script_sha256"):
        if outcome.get(field) != expected[field]:
            raise ValueError(f"qualification controller {field} mismatch")
    if outcome.get("status") != "success" or outcome.get("state") != "COMPLETED" or outcome.get("exit_code") != "0:0":
        raise ValueError("qualification controller did not succeed")
    result = json.loads(result_bytes)
    if result.get("status") != "success" or result.get("task_id") != spec.task_id:
        raise ValueError("qualification scientific result did not succeed")
    if "package_sha256" in gate:
        if result.get("kind") != "qualification" or result.get("budget_seconds") != 2100:
            raise ValueError("qualification must use the frozen 2100-second protocol")
        if gate["package_sha256"] != package_sha256 or result.get("package_sha256") != package_sha256:
            raise ValueError("qualification package identity mismatch")
        if result.get("worker_sources") != sources:
            raise ValueError("qualification worker source identity mismatch")
        for name in ("runtime", "history"):
            path = root / ("runtime.json" if name == "runtime" else "history.npz")
            if not path.stat().st_size or stream_sha256(path) != result.get(name + "_sha256"):
                raise ValueError(f"qualification {name} retention mismatch")
    elif result.get("schema") != "learn2design.day-review-infra.v1" or result.get("objective_calls") != 0:
        raise ValueError("infrastructure gate must make zero Objective calls")
    return {"gate_id": gate["gate_id"], "job_id": job_id, "result_sha256": result_sha}
