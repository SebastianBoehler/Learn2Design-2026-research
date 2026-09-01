from __future__ import annotations

import json
from pathlib import Path
import subprocess

import pytest

from lab.experiments.exp076 import protocol
from lab.experiments.exp076.runner import output_path as frozen_output_path
from lab.experiments.exp076r import preflight, setup_runner
from lab.experiments.exp076r.paths import RUN_ROOT, local_output_path


def test_retry_results_are_disjoint_but_keep_frozen_task_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    task = protocol.ordered_stage_a_tasks()[0]
    monkeypatch.setattr(preflight, "sha256", lambda _path: "d" * 64)

    retry = local_output_path(*task)

    assert retry.is_relative_to(RUN_ROOT / "results")
    assert retry.name == frozen_output_path(*task).name
    assert retry != frozen_output_path(*task)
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
