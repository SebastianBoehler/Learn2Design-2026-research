from __future__ import annotations

import math
import json
from io import BytesIO
from pathlib import Path
import zipfile

import numpy as np

from lab.analysis.geometry import checkpoint_geometry
from lab.analysis.offline_report import build_report, build_report_from_archive
from lab.analysis.transfer import summarize_transfer


def test_transfer_summary_reports_prefix_sign_agreement_without_extrapolation() -> None:
    pairs = [
        {
            "topology_seed": 1,
            "control": {"0.25": 2.0, "1.00": 1.0},
            "candidate": {"0.25": 1.0, "1.00": 0.5},
        },
        {
            "topology_seed": 2,
            "control": {"0.25": 1.0, "1.00": 0.5},
            "candidate": {"0.25": 2.0, "1.00": 0.4},
        },
    ]
    summary = summarize_transfer(pairs, fractions=("0.25", "1.00"))
    assert summary["analysis_class"] == "short-clock diagnostic"
    assert summary["four_hour_prediction"] is None
    assert summary["fractions"]["0.25"] == {
        "pair_count": 2,
        "sign_agreement_with_final": 0.5,
        "mean_delta": 0.0,
    }
    assert summary["fractions"]["1.00"]["sign_agreement_with_final"] == 1.0


def test_checkpoint_geometry_measures_displacement_and_gradient_alignment() -> None:
    metrics = checkpoint_geometry(
        current=np.array([3.0, 4.0]),
        archive=np.array([0.0, 0.0]),
        gradient=np.array([3.0, 4.0]),
    )
    assert metrics["parameter_count"] == 2
    assert metrics["archive_displacement_l2"] == 5.0
    assert metrics["relative_displacement"] == 1.0
    assert math.isclose(metrics["gradient_archive_displacement_cosine"], -1.0)


def test_checkpoint_geometry_handles_zero_norm_without_nan() -> None:
    metrics = checkpoint_geometry(
        current=np.zeros(2), archive=np.zeros(2), gradient=np.ones(2)
    )
    assert metrics["relative_displacement"] is None
    assert metrics["gradient_archive_displacement_cosine"] is None


def test_offline_report_loads_paired_curves_and_available_checkpoints(tmp_path: Path) -> None:
    exp051 = tmp_path / "exp051"
    pair = exp051 / "topology1/optimizer1"
    pair.mkdir(parents=True)
    for arm, curve in (
        ("plain-strict-clock-adam-0.2", {"0.50": 2.0, "1.00": 1.0}),
        ("submission-archive20-archive60-adam-0.2", {"0.50": 1.5, "1.00": 0.8}),
    ):
        (pair / f"arm-{arm}.json").write_text(
            json.dumps({"topology_seed": 1, "arm": arm, "feasible_loss_curve": curve})
        )
    fork = tmp_path / "exp052/topology2/optimizer2/fork_state"
    fork.mkdir(parents=True)
    np.save(fork / "params.npy", np.array([1.0, 0.0]))
    np.save(fork / "incumbent_params.npy", np.array([0.0, 0.0]))
    np.save(fork / "grad.npy", np.array([1.0, 0.0]))

    report = build_report(exp051, tmp_path / "exp052")
    assert report["transfer"]["pair_count"] == 1
    assert report["geometry"]["checkpoint_count"] == 1
    assert report["geometry"]["checkpoints"][0]["topology_seed"] == 2


def test_offline_report_loads_from_frozen_archive(tmp_path: Path) -> None:
    snapshot = tmp_path / "raw_snapshot.zip"
    prefix051 = ".weco/overnight_a100/exp051_submission_vs_adam/results/topology1/optimizer1"
    prefix052 = ".weco/overnight_a100/exp052_reset_mechanism_fork/results/topology2/optimizer2/fork_state"
    with zipfile.ZipFile(snapshot, "w") as archive:
        for arm, curve in (
            ("plain-strict-clock-adam-0.2", {"0.50": 2.0, "1.00": 1.0}),
            ("submission-archive20-archive60-adam-0.2", {"0.50": 1.5, "1.00": 0.8}),
        ):
            archive.writestr(
                f"{prefix051}/arm-{arm}.json",
                json.dumps({"topology_seed": 1, "arm": arm, "feasible_loss_curve": curve}),
            )
        for name, values in (
            ("params.npy", np.array([1.0, 0.0])),
            ("incumbent_params.npy", np.array([0.0, 0.0])),
            ("grad.npy", np.array([1.0, 0.0])),
        ):
            payload = BytesIO()
            np.save(payload, values)
            archive.writestr(f"{prefix052}/{name}", payload.getvalue())

    report = build_report_from_archive(snapshot)
    assert report["transfer"]["pair_count"] == 1
    assert report["geometry"]["checkpoint_count"] == 1
    assert report["geometry"]["checkpoints"][0]["topology_seed"] == 2
