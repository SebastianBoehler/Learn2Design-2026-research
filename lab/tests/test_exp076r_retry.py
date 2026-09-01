from __future__ import annotations

import json
from pathlib import Path
import subprocess

import pytest

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.resilient_remote_tasks import DurableRemoteWorkerFailed
from lab.experiments.exp076r import ledger, lifecycle, preflight, protocol, provider, setup_runner
from lab.experiments.exp076r.failure_artifacts import bind_failure_artifact
from lab.experiments.exp076r.paths import RUN_ROOT, local_output_path
from lab.experiments.exp076r.resource import POD_NAME


def test_retry_results_are_disjoint_but_keep_frozen_task_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    task = protocol.ordered_stage_a_tasks()[0]
    monkeypatch.setattr(preflight, "sha256", lambda _path: "d" * 64)

    retry = local_output_path(*task)
    frozen = RUN_ROOT.parents[1] / "run_data/exp076_public_naadam/results" / retry.relative_to(
        RUN_ROOT / "results"
    )

    assert retry.is_relative_to(RUN_ROOT / "results")
    assert retry.name == frozen.name
    assert retry != frozen
    assert protocol.task_id(*task) == preflight.build_campaign(
        "a" * 64,
        "b" * 64,
        {"launch_blocking_identity_mismatch": False},
        {"total_exposure": 5.0},
        {"evaluator_fingerprint": "c" * 64},
    )["stage_a_tasks"][0]["task_id"]


def test_setup_failure_durably_preserves_resolver_stdout_and_stderr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    venv = tmp_path / "venv"
    python = venv / "bin/python"
    python.parent.mkdir(parents=True)
    python.touch()
    output = tmp_path / "setup.json"
    monkeypatch.setattr(setup_runner, "require_frozen_source", lambda value: value)
    monkeypatch.setattr(setup_runner, "require_retry_source", lambda value: value)

    def fake_run(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        if command[-1] == "--version":
            return subprocess.CompletedProcess(command, 0, "Python 3.11.13\n", "")
        if "debug" in command:
            return subprocess.CompletedProcess(command, 0, "Compatible tags: cp311-manylinux\n", "")
        if "install" in command:
            return subprocess.CompletedProcess(command, 1, "resolver candidate log\n", "wheel rejected\n")
        raise AssertionError(command)

    monkeypatch.setattr(setup_runner.subprocess, "run", fake_run)

    with pytest.raises(subprocess.CalledProcessError):
        setup_runner.run(output, venv, "a" * 64, "b" * 64, tmp_path)

    row = json.loads(output.read_text(encoding="utf-8"))
    assert row["status"] == "failed"
    assert row["target_venv"] == str(venv)
    assert row["steps"][-1]["label"] == "install-evaluator"
    assert row["steps"][-1]["stdout"] == "resolver candidate log\n"
    assert row["steps"][-1]["stderr"] == "wheel rejected\n"


def test_setup_rejects_non_python311_before_package_install(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    venv = tmp_path / "venv"
    python = venv / "bin/python"
    python.parent.mkdir(parents=True)
    python.touch()
    output = tmp_path / "setup.json"
    monkeypatch.setattr(setup_runner, "require_frozen_source", lambda value: value)
    monkeypatch.setattr(setup_runner, "require_retry_source", lambda value: value)

    monkeypatch.setattr(
        setup_runner.subprocess,
        "run",
        lambda command, **_kwargs: subprocess.CompletedProcess(command, 0, "Python 3.10.12\n", ""),
    )

    with pytest.raises(RuntimeError, match="not Python 3.11"):
        setup_runner.run(output, venv, "a" * 64, "b" * 64, tmp_path)

    row = json.loads(output.read_text(encoding="utf-8"))
    assert row["status"] == "failed"
    assert [step["label"] for step in row["steps"]] == ["target-python"]


def test_setup_recomputes_remote_retry_source_before_commands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = tmp_path / "setup.json"
    monkeypatch.setattr(setup_runner, "require_frozen_source", lambda value: value)
    monkeypatch.setattr(
        setup_runner,
        "require_retry_source",
        lambda _value: (_ for _ in ()).throw(RuntimeError("remote retry source drift")),
    )
    monkeypatch.setattr(
        setup_runner.subprocess,
        "run",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("command must not run")),
    )

    with pytest.raises(RuntimeError, match="remote retry source drift"):
        setup_runner.run(output, tmp_path / "venv", "a" * 64, "b" * 64, tmp_path)

    assert json.loads(output.read_text(encoding="utf-8"))["status"] == "failed"


def test_timeout_preserves_partial_stdout_and_stderr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    venv = tmp_path / "venv"
    python = venv / "bin/python"
    python.parent.mkdir(parents=True)
    python.touch()
    output = tmp_path / "setup.json"
    monkeypatch.setattr(setup_runner, "require_frozen_source", lambda value: value)
    monkeypatch.setattr(setup_runner, "require_retry_source", lambda value: value)

    def timeout(command: list[str], **_kwargs: object):
        raise subprocess.TimeoutExpired(command, 1, output=b"partial out", stderr=b"partial err")

    monkeypatch.setattr(setup_runner.subprocess, "run", timeout)

    with pytest.raises(subprocess.TimeoutExpired):
        setup_runner.run(output, venv, "a" * 64, "b" * 64, tmp_path)

    step = json.loads(output.read_text(encoding="utf-8"))["steps"][0]
    assert step | {"command": []} == {
        "label": "target-python",
        "command": [],
        "returncode": None,
        "timed_out": True,
        "stdout": "partial out",
        "stderr": "partial err",
    }


def test_setup_isolates_public_index_from_hostile_pip_config(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PIP_INDEX_URL", "https://token@example.invalid/simple")
    monkeypatch.setenv("PIP_EXTRA_INDEX_URL", "https://extra.example.invalid/simple")
    monkeypatch.setenv("PIP_CONFIG_FILE", "/tmp/hostile-pip.conf")

    environment = setup_runner._environment()

    assert "PIP_INDEX_URL" not in environment
    assert "PIP_EXTRA_INDEX_URL" not in environment
    assert environment["PIP_CONFIG_FILE"] == setup_runner.os.devnull


def test_fetched_worker_failure_is_manifested_before_exact_cleanup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaign = tmp_path / "campaign.json"
    row = {"status": "failed", "error_type": "RuntimeError", "error": "resolver failed"}
    failure_path = tmp_path / "setup.json"
    write_json_durable(failure_path, row)
    error = DurableRemoteWorkerFailed("resolver failed", row)
    bind_failure_artifact(error, failure_path, "exp076r-setup", tmp_path)
    write_json_durable(
        campaign,
        {"status": "remote_setup_running", "resource": {"pod_id": "pod-r", "pod_name": POD_NAME},
         "failure_artifact_manifest": {}},
    )
    error, permitted = lifecycle.record_failure(campaign, error)
    assert permitted is True

    def delete_exact(pod_id: str) -> None:
        current = ledger.read_json(campaign)
        assert current["failure_artifact_manifest"]["exp076r-setup"]["scientific_success_evidence"] is False
        assert pod_id == "pod-r"

    monkeypatch.setattr(lifecycle.provider, "delete_exact", delete_exact)
    lifecycle.cleanup_bound(campaign, "pod-r", "failed")
    assert ledger.read_json(campaign)["resource_cleanup_confirmed"] is True


def test_result_manifest_conflict_blocks_resume(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    task = protocol.ordered_stage_a_tasks()[0]
    result = tmp_path / "result.json"
    result.write_text('{"status":"success"}', encoding="utf-8")
    monkeypatch.setattr(ledger, "local_output_path", lambda *_task: result)
    monkeypatch.setattr(ledger, "ROOT", tmp_path)
    manifest = ledger.add_manifest_entry({}, task)
    result.write_text('{"status":"success","drift":true}', encoding="utf-8")

    with pytest.raises(ledger.EvidenceConflict, match="differs from durable manifest"):
        ledger.add_manifest_entry({"result_manifest": manifest}, task)


def test_provider_cleanup_uses_exact_id_and_rejects_name_mismatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = []
    observed = iter([{"id": "pod-r", "name": POD_NAME}, None])
    exact_from_all = provider._exact_from_all
    monkeypatch.setattr(provider, "_exact_from_all", lambda _pod_id: next(observed))
    monkeypatch.setattr(provider, "command", lambda command, timeout: calls.append((command, timeout)) or "")

    provider.delete_exact("pod-r")

    assert calls == [(["runpodctl", "pod", "delete", "pod-r"], 120)]
    monkeypatch.setattr(provider, "_exact_from_all", exact_from_all)
    monkeypatch.setattr(provider, "_all_pods", lambda: [{"id": "pod-r", "name": "wrong-name"}])
    with pytest.raises(RuntimeError, match="different name"):
        provider._exact_from_all("pod-r")
