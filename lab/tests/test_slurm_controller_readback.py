from __future__ import annotations

import json
from pathlib import Path

import pytest

from lab.campaigns import slurm_controller
from lab.campaigns.slurm_controller import SlurmController
from lab.campaigns.slurm_spec import SlurmJob, SlurmJobSpec
from lab.tests.slurm_fixtures import FakeScheduler, slurm_spec


def test_identity_ledger_is_read_back_before_release(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    scheduler = FakeScheduler(spec.result_path)

    def corrupt_identity(path: Path) -> dict:
        if path.name == "identity.json":
            return {"schema": "corrupt"}
        return json.loads(path.read_text(encoding="utf-8"))

    monkeypatch.setattr(slurm_controller, "_read_json", corrupt_identity)

    with pytest.raises(RuntimeError, match="identity readback mismatch"):
        SlurmController(scheduler).run(spec, batch)

    assert scheduler.cancelled == ["417"]
    assert scheduler.released == []
    failure = json.loads((spec.campaign_dir / "failure.json").read_text(encoding="utf-8"))
    assert failure["phase"] == "before-release"


def test_recovered_identity_is_read_back_before_release(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)

    class CrashAfterAcceptance(FakeScheduler):
        def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
            raise SystemExit("controller process exited after scheduler acceptance")

    with pytest.raises(SystemExit):
        SlurmController(CrashAfterAcceptance(spec.result_path)).run(spec, batch)

    class RecoveryScheduler(FakeScheduler):
        def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]:
            return (self.job,)

    scheduler = RecoveryScheduler(spec.result_path)

    def corrupt_identity(path: Path) -> dict:
        if path.name == "identity.json":
            return {"schema": "corrupt"}
        return json.loads(path.read_text(encoding="utf-8"))

    monkeypatch.setattr(slurm_controller, "_read_json", corrupt_identity)

    with pytest.raises(RuntimeError, match="identity readback mismatch"):
        SlurmController(scheduler).recover(spec, batch)

    assert scheduler.cancelled == ["417"]
    assert scheduler.released == []
    failure = json.loads((spec.campaign_dir / "failure.json").read_text(encoding="utf-8"))
    assert failure["phase"] == "before-release"
