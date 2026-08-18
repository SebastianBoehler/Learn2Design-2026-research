"""Build the repository's no-GPU transfer and checkpoint-geometry report."""

from __future__ import annotations

import argparse
from io import BytesIO
import json
from pathlib import Path
import statistics
import zipfile

import numpy as np

from .geometry import checkpoint_geometry
from .transfer import summarize_transfer


CONTROL = "plain-strict-clock-adam-0.2"
CANDIDATE = "submission-archive20-archive60-adam-0.2"


def _paired_curves_from_rows(rows: list[dict]) -> list[dict]:
    grouped: dict[int, dict[str, dict]] = {}
    for row in rows:
        arm = row.get("arm")
        if arm in (CONTROL, CANDIDATE):
            grouped.setdefault(int(row["topology_seed"]), {})[arm] = row["feasible_loss_curve"]
    pairs = []
    for seed, rows in sorted(grouped.items()):
        if set(rows) != {CONTROL, CANDIDATE}:
            raise ValueError(f"topology {seed} is missing a paired EXP-051 arm")
        pairs.append(
            {"topology_seed": seed, "control": rows[CONTROL], "candidate": rows[CANDIDATE]}
        )
    return pairs


def _paired_curves(results: Path) -> list[dict]:
    rows = [json.loads(path.read_text(encoding="utf-8")) for path in results.rglob("arm-*.json")]
    return _paired_curves_from_rows(rows)


def _topology_seed(path: Path) -> int:
    for part in reversed(path.parts):
        if part.startswith("topology"):
            return int(part.removeprefix("topology"))
    raise ValueError(f"checkpoint path has no topology seed: {path}")


def _geometry_summary(checkpoints: list[dict]) -> dict:
    distances = [row["archive_displacement_l2"] for row in checkpoints]
    return {
        "analysis_class": "checkpoint-only diagnostic",
        "checkpoint_count": len(checkpoints),
        "mean_archive_displacement_l2": statistics.fmean(distances) if distances else None,
        "loss_connectivity_measured": False,
        "checkpoints": checkpoints,
    }


def _geometry(results: Path) -> dict:
    checkpoints: list[dict] = []
    for directory in sorted(results.rglob("fork_state")):
        required = (
            directory / "params.npy",
            directory / "incumbent_params.npy",
            directory / "grad.npy",
        )
        if not all(path.is_file() for path in required):
            continue
        metrics = checkpoint_geometry(
            current=np.load(required[0], allow_pickle=False),
            archive=np.load(required[1], allow_pickle=False),
            gradient=np.load(required[2], allow_pickle=False),
        )
        checkpoints.append({"topology_seed": _topology_seed(directory)} | metrics)
    return _geometry_summary(checkpoints)


def _archive_rows(archive: zipfile.ZipFile, fragment: str) -> list[dict]:
    return [
        json.loads(archive.read(name))
        for name in sorted(archive.namelist())
        if fragment in name and name.endswith(".json") and "/arm-" in name
    ]


def _archive_geometry(archive: zipfile.ZipFile) -> dict:
    marker = "/exp052_reset_mechanism_fork/results/"
    members = set(archive.namelist())
    directories = sorted(
        name.removesuffix("/params.npy")
        for name in members
        if marker in name and name.endswith("/fork_state/params.npy")
    )
    checkpoints = []
    for directory in directories:
        required = [
            f"{directory}/{name}"
            for name in ("params.npy", "incumbent_params.npy", "grad.npy")
        ]
        if not all(name in members for name in required):
            continue
        arrays = [
            np.load(BytesIO(archive.read(name)), allow_pickle=False) for name in required
        ]
        metrics = checkpoint_geometry(
            current=arrays[0], archive=arrays[1], gradient=arrays[2]
        )
        checkpoints.append({"topology_seed": _topology_seed(Path(directory))} | metrics)
    return _geometry_summary(checkpoints)


def build_report(exp051_results: Path, exp052_results: Path) -> dict:
    pairs = _paired_curves(exp051_results)
    if not pairs:
        raise ValueError("no EXP-051 paired curves found")
    fractions = tuple(sorted(set(pairs[0]["control"]) & set(pairs[0]["candidate"])))
    return {
        "schema_version": 1,
        "scope": "offline public-topology diagnostics; no four-hour hidden-score prediction",
        "transfer": summarize_transfer(pairs, fractions=fractions),
        "geometry": _geometry(exp052_results),
        "exp054_geometry_available": False,
        "exp054_geometry_reason": "fork checkpoint arrays were not synchronized locally",
    }


def build_report_from_archive(snapshot: Path) -> dict:
    with zipfile.ZipFile(snapshot) as archive:
        pairs = _paired_curves_from_rows(
            _archive_rows(archive, "/exp051_submission_vs_adam/results/")
        )
        if not pairs:
            raise ValueError("no EXP-051 paired curves found in raw snapshot")
        fractions = tuple(sorted(set(pairs[0]["control"]) & set(pairs[0]["candidate"])))
        geometry = _archive_geometry(archive)
    return {
        "schema_version": 1,
        "scope": "offline public-topology diagnostics; no four-hour hidden-score prediction",
        "transfer": summarize_transfer(pairs, fractions=fractions),
        "geometry": geometry,
        "exp054_geometry_available": False,
        "exp054_geometry_reason": "fork checkpoint arrays were not synchronized locally",
    }


def _markdown(report: dict) -> str:
    lines = [
        "# Offline analysis summary",
        "",
        report["scope"].capitalize() + ".",
        "",
        "## EXP-051 short-clock sign stability",
        "",
        "| Fraction | Pairs | Sign agreement | Mean candidate-control delta |",
        "|---:|---:|---:|---:|",
    ]
    for fraction, row in report["transfer"]["fractions"].items():
        lines.append(
            f"| {fraction} | {row['pair_count']} | {row['sign_agreement_with_final']:.0%} | "
            f"{row['mean_delta']:+.6f} |"
        )
    geometry = report["geometry"]
    lines += [
        "",
        "## EXP-052 checkpoint geometry",
        "",
        f"Local checkpoint sets: {geometry['checkpoint_count']}.",
        f"Mean current-to-archive parameter distance: {geometry['mean_archive_displacement_l2']:.6f}."
        if geometry["mean_archive_displacement_l2"] is not None
        else "No complete local checkpoint sets were found.",
        "Loss connectivity was not evaluated; that requires simulator calls.",
        "EXP-054 geometry is unavailable because its fork arrays were not synchronized locally.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("raw_snapshot", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    report = build_report_from_archive(args.raw_snapshot)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "offline_analysis_summary.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (args.output_dir / "offline_analysis_summary.md").write_text(
        _markdown(report), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
