from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

import pytest

from lab.experiments.exp076 import authority, protocol, runner, setup_runner
from lab.experiments.exp076 import audit as exp076_audit
from lab.experiments.exp076.benchmark import task_identity
from lab.experiments.exp076.identity import EXPECTED, require_source, source_fingerprint
from lab.experiments.exp076.runner import write_json_durable

ROOT = Path(__file__).resolve().parents[2]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_official_and_submission_authorities_are_exact_and_explicit() -> None:
    result = authority.verify_local_authorities()

    assert result["objective_evaluations"] == 0
    assert result["upstream_head"] == "39c337214a5e8452578e4945296d40e3cf9a1fb9"
    assert result["official_naadam_sha256"] == _sha(ROOT / "learn2design/example_algorithms/na_adam_gd.py")
    assert result["public_recipe_sha256"] == _sha(ROOT / "learn2design/scripts/uifo_na_adam_gd.py")
    assert result["submission48_sha256"] == _sha(
        ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"
    )
    assert result["organizer_0590_invocation_proven"] is False
    assert result["claim"] == "source_pinned_public_recipe_h100_gpu_matched_screen"
    assert result["invocation"] == {
        "learning_rate": 0.1,
        "patience": None,
        "noise_std_start": 0.3,
        "noise_std_end": 0.0,
        "noise_schedule": "exponential",
        "noise_injection": "update",
        "noise_clip_norm": None,
        "noise_anneal_iters": 5000,
        "noise_anneal_budget_fraction": 0.5,
        "noise_cap_relative_to_update": 0.25,
        "noise_cap_start_iter": 500,
    }


def test_frozen_zero_evaluation_audit_bound_h100_spec_and_fresh_topologies() -> None:
    snapshot = ROOT / "research_artifact/evidence/raw_snapshot.zip"
    with zipfile.ZipFile(snapshot) as archive:
        result = json.loads(
            archive.read("run_data/exp076r_public_naadam/authority_audit.json")
        )

    assert result["objective_evaluations"] == 0
    assert result["prior_result_rows"] == []
    assert result["launch_blocking_identity_mismatch"] is False
    assert result["exact_organizer_runtime_proven"] is False
    assert result["official_hardware"]["ram_gib"] == 128
    assert result["source_git_identity"]["official_naadam"]["blob"] == authority.OFFICIAL_NAADAM_BLOB
    assert result["source_git_identity"]["public_recipe"]["blob"] == authority.PUBLIC_RECIPE_BLOB


def test_untouched_topology_scan_includes_exp076_and_malformed_result_bytes(
    tmp_path: Path,
) -> None:
    result = tmp_path / "run_data/exp076_public_naadam/results/topology328/broken.json"
    result.parent.mkdir(parents=True)
    result.write_bytes(b'[{"topology_seed": 328}')

    assert exp076_audit._filesystem_rows((tmp_path / "run_data",)) == [f"filesystem:{result.as_posix()}"]
    assert exp076_audit._seed_hit("anything/results/row.json", b'[{"topology_seed":329}]')


def test_campaign_source_fingerprint_binds_every_scientific_authority(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    baseline = source_fingerprint()
    assert len(baseline) == 64

    drifted = tmp_path / "uifo_na_adam_gd.py"
    drifted.write_bytes(authority.PUBLIC_RECIPE.read_bytes() + b"\n# drift\n")
    monkeypatch.setattr(authority, "PUBLIC_RECIPE", drifted)
    with pytest.raises(RuntimeError, match="authority byte drift"):
        source_fingerprint()


def test_campaign_source_fingerprint_is_frozen_and_self_verifying() -> None:
    frozen = EXPECTED.read_text(encoding="utf-8").strip()

    assert frozen == source_fingerprint()
    assert require_source() == frozen


def test_setup_result_uses_the_frozen_experiment_identity(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    venv = tmp_path / "venv"
    python = venv / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text("", encoding="utf-8")
    monkeypatch.setattr(setup_runner.subprocess, "run", lambda *_args, **_kwargs: None)
    output = tmp_path / "setup.json"

    row = setup_runner.run(output, venv, "a" * 64, ROOT)

    assert row["experiment"] == protocol.EXPERIMENT
    assert json.loads(output.read_text(encoding="utf-8"))["experiment"] == protocol.EXPERIMENT


def test_task_identity_is_zero_evaluation_and_separates_seed_roles() -> None:
    first = task_identity(328, 76_101, 270)
    repeated = task_identity(328, 76_101, 270)
    other_optimizer = task_identity(328, 76_102, 270)

    assert first == repeated
    assert first["preclock_eval_count"] == 0
    assert first["base_hash"] == other_optimizer["base_hash"]
    assert first["fork_state_fingerprint"] != other_optimizer["fork_state_fingerprint"]


def test_durable_writer_replaces_atomically_and_rejects_nan(tmp_path: Path) -> None:
    path = tmp_path / "row.json"
    write_json_durable(path, {"status": "success", "value": 1})
    assert json.loads(path.read_text()) == {"status": "success", "value": 1}

    with pytest.raises(ValueError):
        write_json_durable(path, {"status": "failed", "value": float("nan")})

    assert json.loads(path.read_text()) == {"status": "success", "value": 1}


def test_runner_preserves_structured_failure_before_nonzero_exit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(runner, "RESULTS", tmp_path)

    def drifted_source(*_args, **_kwargs):
        raise RuntimeError("source drift before Objective construction")

    monkeypatch.setattr(runner, "require_source", drifted_source)
    with pytest.raises(RuntimeError, match="source drift"):
        runner.run(
            topology_seed=328,
            optimizer_seed=76_101,
            replicate=0,
            arm="submission48",
            population_size=1,
            expected_runtime="a" * 64,
            expected_evaluator="b" * 64,
            expected_base="c" * 64,
            expected_fork="d" * 64,
        )

    path = runner.output_path(328, 76_101, 0, "submission48", 1)
    row = json.loads(path.read_text())
    assert row["status"] == "failed"
    assert row["task_id"] == "exp076-t328-o76101-r0-submission48-p1"
    assert row["error_type"] == "RuntimeError"
    assert "source drift" in row["error"]


def test_start_logging_audit_captures_the_actual_preclock_evaluation_count() -> None:
    class Objective:
        eval_count = 0

        def start_logging(self) -> None:
            self.started = True

    objective = Objective()
    observed = runner._install_start_logging_audit(objective)
    objective.eval_count = 1
    with pytest.raises(RuntimeError, match="before Objective.start_logging"):
        objective.start_logging()

    assert observed == {"eval_count": 1}
    assert not hasattr(objective, "started")
