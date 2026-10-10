from datetime import datetime, timezone
import json
from pathlib import Path
from threading import Barrier

import pytest

from lab.day_review_20261010.manager import run_manager
from lab.day_review_20261010.manager_manifest import load_campaign, require_gate
from lab.day_review_20261010.specs import freeze_job, infra_spec, qualification_spec
from lab.tests.day_review_manager_fixtures import CampaignScheduler, campaign, save

NOW = datetime(2026, 10, 10, 8, 0, tzinfo=timezone.utc)


def test_frozen_science_and_cpu_specs_have_exact_resources_and_no_gpu_manager(tmp_path):
    _, _, manager, specs, _ = campaign(tmp_path)
    assert (manager.gpus, manager.cpus, manager.memory, manager.time_limit) == (0, 1, "2G", "2-00:00:00")
    assert manager.controller_timeout_seconds == 176400
    for spec in specs:
        assert (spec.gpus, spec.cpus, spec.memory, spec.time_limit) == (1, 2, "32G", "04:30:00")
        assert spec.controller_timeout_seconds == 172800
        script = (spec.campaign_dir / "control/job.sbatch").read_bytes()
        assert b"#SBATCH --exclude=galvani-cn213" in script
        assert b"export JAX_PLATFORMS=cuda" in script
        assert f"#SBATCH --comment={spec.submission_nonce}".encode() in script
        with pytest.raises(FileExistsError):
            freeze_job(spec, script)


def test_gate_specs_pin_entrypoints_cuda_and_exact_short_resources(tmp_path):
    common = dict(task_id="gate", nonce="day-gate", campaign_dir=tmp_path,
                  source_sha256="c" * 64, python="/usr/bin/python", repo=tmp_path)
    qualification, batch = qualification_spec(**common,
        worker_manifest_path=tmp_path / "worker.json", worker_manifest_sha256="a" * 64)
    assert b"lab.day_review_20261010.entry" in batch
    assert (qualification.time_limit, qualification.controller_timeout_seconds) == ("00:45:00", 7200)
    infra, batch = infra_spec(**common, manifest_path=tmp_path / "infra.json", manifest_sha256="b" * 64)
    assert b"lab.day_review_20261010.infra" in batch
    assert (infra.time_limit, infra.controller_timeout_seconds) == ("00:10:00", 7200)
    assert (infra.gpus, infra.cpus, infra.memory) == (1, 2, "32G")
    assert b"export JAX_PLATFORMS=cuda" in batch
    assert b"#SBATCH --exclude=galvani-cn213" in batch


def test_failed_controller_keeps_successful_sibling_and_exact_failures(tmp_path, monkeypatch):
    monkeypatch.setenv("WORK", str(tmp_path))
    path, sha, manager, specs, _ = campaign(tmp_path)
    schedulers = {s.task_id: CampaignScheduler(s, fail=s is specs[0]) for s in specs}
    result = run_manager(path, sha, "800", now=lambda: NOW,
                         scheduler_factory=lambda s: schedulers[s.task_id])
    assert [r["status"] for r in result["results"]] == ["controller-failed", "completed"]
    assert result["all_success"] is False
    assert manager.result_path.exists()
    assert all(s.submissions == 1 and len(s.released) == 1 and not s.cancelled for s in schedulers.values())
    failed = json.loads((specs[0].campaign_dir / "control/outcome.json").read_text())
    assert failed["status"] == "failed"
    assert (specs[0].campaign_dir / "control/manager-final.json").exists()
    with pytest.raises(FileExistsError):
        run_manager(path, sha, "800", now=lambda: NOW, scheduler_factory=lambda s: schedulers[s.task_id])
    assert all(s.submissions == 1 for s in schedulers.values())


def test_six_controllers_are_not_silently_limited_to_four_lanes(tmp_path, monkeypatch):
    monkeypatch.setenv("WORK", str(tmp_path))
    path, sha, _, specs, _ = campaign(tmp_path, count=6)
    barrier = Barrier(6)
    schedulers = {s.task_id: CampaignScheduler(s, barrier=barrier) for s in specs}
    result = run_manager(path, sha, "800", now=lambda: NOW,
                         scheduler_factory=lambda s: schedulers[s.task_id])
    assert result["all_success"]
    assert all(len(s.released) == 1 for s in schedulers.values())


def test_cutoff_skips_without_constructing_scheduler_or_submitting(tmp_path):
    path, sha, _, specs, _ = campaign(tmp_path)
    def forbidden(_):
        raise AssertionError("deadline-skipped task must not construct its scheduler")
    cutoff = datetime(2026, 10, 10, 14, 15, tzinfo=timezone.utc)
    result = run_manager(path, sha, "800", now=lambda: cutoff, scheduler_factory=forbidden)
    assert all(r["status"] == "deadline-skipped" and r["submitted"] is False for r in result["results"])
    assert all(not (s.campaign_dir / "attempt.json").exists() for s in specs)


def test_corrupt_gate_result_rejects_dispatch_but_preserves_manager_verdict(tmp_path):
    path, sha, manager, specs, gates = campaign(tmp_path)
    gate_root = gates[1]["spec"]["campaign_dir"]
    save(Path(gate_root) / "result.json", {"status": "success", "package_sha256": "c" * 64})
    def forbidden(_):
        raise AssertionError("unqualified task must not construct its scheduler")
    result = run_manager(path, sha, "800", now=lambda: NOW, scheduler_factory=forbidden)
    assert all(r["status"] == "failed" and "hash mismatch" in r["error"] for r in result["results"])
    assert manager.result_path.exists()
    assert all(not (s.campaign_dir / "attempt.json").exists() for s in specs)


def test_source_mutation_and_duplicate_task_manifest_are_rejected(tmp_path):
    path, sha, _, _, _ = campaign(tmp_path)
    (tmp_path / "source.txt").write_text("different executed source\n")
    with pytest.raises(ValueError, match="source file hash mismatch"):
        load_campaign(path, sha)
    other = tmp_path / "other"
    path, _, _, _, _ = campaign(other)
    value = json.loads(path.read_text())
    value["science"].append(value["science"][0])
    reference = save(path, value)
    with pytest.raises(ValueError, match="duplicate science"):
        load_campaign(path, reference["sha256"])


def test_gate_with_different_identity_or_failed_terminal_cannot_qualify(tmp_path):
    path, sha, _, _, gates = campaign(tmp_path)
    _, _, _, jobs = load_campaign(path, sha)
    worker = jobs[0][2]
    gate = gates[1]
    root = Path(gate["spec"]["campaign_dir"])
    value = json.loads((root / "terminal.json").read_text())
    value["job_id"] = "999"
    save(root / "terminal.json", value)
    with pytest.raises(ValueError, match="terminal job_id mismatch"):
        require_gate(gate, worker["package_sha256"], worker["sources"])


def test_error_after_dispatch_keeps_original_error_and_exclusive_receipt(tmp_path, monkeypatch):
    path, sha, _, specs, _ = campaign(tmp_path)
    def fail_after_dispatch(*args, **kwargs):
        raise RuntimeError("observer transport disconnected after dispatch")
    monkeypatch.setattr("lab.day_review_20261010.manager.run_and_record_outcome", fail_after_dispatch)
    result = run_manager(path, sha, "800", now=lambda: NOW, scheduler_factory=lambda spec: object())
    for spec, row in zip(specs, result["results"]):
        assert row["status"] == "failed" and row["error_type"] == "RuntimeError"
        assert row["error"] == "observer transport disconnected after dispatch"
        dispatch = json.loads((spec.campaign_dir / "control/manager-dispatch.json").read_text())
        terminal = json.loads((spec.campaign_dir / "control/manager-final.json").read_text())
        assert dispatch["status"] == "controller-dispatched"
        assert terminal["error"] == row["error"]


def test_gate_history_hash_streams_and_still_rejects_changed_bytes(tmp_path, monkeypatch):
    path, sha, _, _, gates = campaign(tmp_path)
    _, _, _, jobs = load_campaign(path, sha)
    worker = jobs[0][2]
    original = Path.read_bytes
    def no_whole_history_read(path):
        if path.name == 'history.npz':
            raise AssertionError('history retention must be hashed in bounded chunks')
        return original(path)
    monkeypatch.setattr(Path, 'read_bytes', no_whole_history_read)
    require_gate(gates[1], worker['package_sha256'], worker['sources'])
    history = Path(gates[1]['spec']['campaign_dir']) / 'history.npz'
    with history.open('ab') as stream:
        stream.write(b'changed')
    with pytest.raises(ValueError, match='history retention mismatch'):
        require_gate(gates[1], worker['package_sha256'], worker['sources'])
