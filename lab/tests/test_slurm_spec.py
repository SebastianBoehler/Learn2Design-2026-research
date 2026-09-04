from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from lab.tests.slurm_fixtures import slurm_spec as _spec


@pytest.mark.parametrize(
    "campaign",
    (
        Path("/"),
        Path("/work/bad campaign"),
        Path("/work/bad\n#SBATCH --exclusive"),
        Path("/work/../campaign"),
    ),
)
def test_spec_rejects_unsafe_scheduler_campaign_paths(tmp_path: Path, campaign: Path) -> None:
    spec = _spec(tmp_path, b"#!/bin/bash\n")
    unsafe = replace(
        spec,
        campaign_dir=campaign,
        stdout_path=campaign / "logs/%j.out",
        stderr_path=campaign / "logs/%j.err",
        result_path=campaign / "result.json",
    )

    with pytest.raises(ValueError, match="campaign_dir"):
        unsafe.validate()


@pytest.mark.parametrize(
    ("field", "relative_path"),
    (
        ("stdout_path", "bad logs/%j.out"),
        ("stderr_path", "logs/%j.err\n#SBATCH --exclusive"),
        ("result_path", "results/../result.json"),
    ),
)
def test_spec_rejects_unsafe_job_output_paths(
    tmp_path: Path,
    field: str,
    relative_path: str,
) -> None:
    spec = _spec(tmp_path, b"#!/bin/bash\n")
    unsafe = replace(spec, **{field: spec.campaign_dir / relative_path})

    with pytest.raises(ValueError, match=field):
        unsafe.validate()


@pytest.mark.parametrize(
    ("field", "relative_path"),
    (
        ("stdout_path", "logs/job.out"),
        ("stderr_path", "logs/%j/%j.err"),
    ),
)
def test_spec_requires_one_job_placeholder_in_each_log_path(
    tmp_path: Path,
    field: str,
    relative_path: str,
) -> None:
    spec = _spec(tmp_path, b"#!/bin/bash\n")
    invalid = replace(spec, **{field: spec.campaign_dir / relative_path})

    with pytest.raises(ValueError, match=field):
        invalid.validate()


def test_spec_requires_distinct_job_output_paths(tmp_path: Path) -> None:
    spec = _spec(tmp_path, b"#!/bin/bash\n")
    collision = replace(spec, stderr_path=spec.stdout_path)

    with pytest.raises(ValueError, match="distinct"):
        collision.validate()


@pytest.mark.parametrize(
    "reserved_name",
    (
        ".controller.lock",
        "attempt.json",
        "submission.json",
        "identity.json",
        "rollback.json",
        "rollback-confirmed.json",
        "terminal.json",
        "failure.json",
        "outcome.json",
    ),
)
def test_spec_keeps_job_outputs_off_controller_artifacts(tmp_path: Path, reserved_name: str) -> None:
    spec = _spec(tmp_path, b"#!/bin/bash\n")
    collision = replace(spec, result_path=spec.campaign_dir / reserved_name)

    with pytest.raises(ValueError, match="reserved controller artifact"):
        collision.validate()


def test_spec_reports_total_cpu_allocation_across_tasks(tmp_path: Path) -> None:
    spec = replace(_spec(tmp_path, b"#!/bin/bash\n"), tasks=3, cpus=4)

    assert spec.total_cpus == 12
