from __future__ import annotations

import os
from pathlib import Path

import pytest

from lab.campaigns.slurm_control_store import reserve_nonce
from lab.campaigns.slurm_controller import DuplicateSubmission, SlurmController
from lab.campaigns.slurm_records import attempt_row
from lab.tests.slurm_fixtures import FakeScheduler, slurm_spec


class _NoSchedulerCalls(FakeScheduler):
    def live_cluster(self) -> str:
        raise AssertionError("invalid private storage must fail before Slurm calls")


def test_relative_control_root_is_rejected() -> None:
    with pytest.raises(ValueError, match="control_root"):
        SlurmController(_NoSchedulerCalls(Path("/tmp/result.json")), control_root=Path("relative"))


def test_symlink_control_root_fails_before_scheduler_calls(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    target = tmp_path / "target"
    target.mkdir(mode=0o700)
    control_root = tmp_path / "control"
    control_root.symlink_to(target, target_is_directory=True)

    with pytest.raises(RuntimeError, match="real directory"):
        SlurmController(_NoSchedulerCalls(spec.result_path), control_root=control_root).run(spec, batch)


def test_owned_staged_campaign_permissions_are_tightened(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    spec.campaign_dir.mkdir(parents=True, mode=0o755)
    os.chmod(spec.campaign_dir, 0o755)

    SlurmController(FakeScheduler(spec.result_path), control_root=tmp_path / "control").run(spec, batch)

    assert spec.campaign_dir.stat().st_mode & 0o777 == 0o700


def test_an_exact_existing_reservation_never_authorizes_a_new_submit(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = slurm_spec(tmp_path, batch)
    control_root = tmp_path / "control"
    reserve_nonce(control_root, spec, attempt_row(spec))
    scheduler = FakeScheduler(spec.result_path)

    with pytest.raises(DuplicateSubmission, match="reserved"):
        SlurmController(scheduler, control_root=control_root).run(spec, batch)

    assert scheduler.submissions == 0
